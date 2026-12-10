/**
 * SCUSim · 协调层（负责人 A · 寇豆码）
 *
 * 职责：装配 engine + storage + ui，路由（新游戏/继续/图鉴/设置/导入导出），
 * 并持有【单一 rng 实例】透传给引擎以保证随机复现。
 *
 * 设计红线：
 *  - 仅本模块同时接触 engine + storage + ui。
 *  - 模块顶层【不访问 DOM】（保证 Node import 不抛错）；DOM 仅在函数内部使用。
 *  - rng 由本层持有并在 newGame/doAction/advance/resolvePendingEvent 全程复用同一实例；
 *    读档时用 rng.setState(state.rngState) 还原随机序列。
 *
 * 与 UI 的契约：
 *  - render(state, view)：view = { availability, actionId?, actionSeq? }
 *      actionId/actionSeq 用于让表现层切换到对应场景（每个本周行动一张背景）。
 *  - 立绘偏好存在 state.player.appearance，随存档走；设置面板改立绘走 onChangeAppearance。
 */

import { loadConfig } from './config/loader.js';
import { createStorage } from './storage/storage.js';
import * as engine from './core/engine.js';
import { createRng } from './core/rng.js';
import { createApp } from './ui/ui.js';
import { createAudio, bgmForLocation } from './audio/audio.js';

/**
 * 创建控制器（依赖注入）。
 * @param {object} deps { loader, storage, engine, createRng, createApp, doc, rootEl }
 * @returns {{ callbacks, start, _getState, _getConfig, _hasSave, _getApp, _getRng }}
 */
export function createController(deps) {
  const { loader, storage, engine: engineMod, createRng: makeRng, createApp: makeApp, doc, rootEl } = deps;
  // 浏览器入口传 true：刷新后自动回到上次的画面；测试默认 false，避免影响用例
  const autoResume = !!(deps && deps.autoResume);

  // 允许直接传入 engine 模块，或回退到本地导入
  const eng = engineMod || engine;

  let rng = null;
  let state = null;
  let config = null;
  let hasSave = false;
  let app = null;
  let appearanceId = '';
  const audio = createAudio({ doc });

/**
 * 局内 BGM 按【地点】走：映射写在 config/locations.json 每个地点的 bgm 字段，
 * 没配的地点（宿舍、商业街等）落到默认曲 winter；与季节无关。
 */
function bgmForState(st, cfg) {
  const id = st && st.player ? st.player.location : null;
  return bgmForLocation(cfg && cfg.locations, id);
}
  let actionSeq = 0;

  // ---------------- 刷新后回到原画面 ----------------
  // 只记录「上次停在哪个画面」：主页写 'title'，开局/读档后写 'game'。
  // 存 localStorage（和存档同域），隐私模式写不进去就退化成「不记忆」。
  const ROUTE_KEY = 'scusim:route';
  function readRoute() {
    try {
      return (typeof localStorage !== 'undefined' && localStorage.getItem(ROUTE_KEY)) || '';
    } catch (_) {
      return '';
    }
  }
  function writeRoute(v) {
    try {
      if (typeof localStorage !== 'undefined') localStorage.setItem(ROUTE_KEY, String(v));
    } catch (_) {
      /* 忽略：写不进去就不记忆 */
    }
  }

  // ---------------- 弹窗队列（D-13：学期结算先、事件后） ----------------
  // 约定：UI 的 showExam / showEvent 收第二个参数 done，关闭时调用它；
  //      或调用 callbacks.onModalClosed()；或返回 Promise。三者任一即可。
  const modalQueue = [];
  let modalBusy = false;

  function notifyModalClosed() {
    if (!modalBusy) return;
    modalBusy = false;
    pumpModalQueue();
  }

  function pumpModalQueue() {
    if (modalBusy || modalQueue.length === 0) return;
    const show = modalQueue.shift();
    modalBusy = true;
    let finished = false;
    const done = () => {
      if (finished) return;
      finished = true;
      modalBusy = false;
      pumpModalQueue();
    };
    try {
      const ret = show(done);
      if (ret && typeof ret.then === 'function') ret.then(done, done);
    } catch (_) {
      done();
    }
  }

  function queueModal(show) {
    modalQueue.push(show);
    pumpModalQueue();
  }

  /** 新局/读档/回主菜单时清空队列，避免上一局的弹窗残留 */
  function resetModals() {
    modalQueue.length = 0;
    modalBusy = false;
  }

  // 对每项行动计算可用性，作为 render 的输入
  function computeAvailability(s) {
    const availability = {};
    const actions = (config && config.actions && config.actions.list) || [];
    for (const a of actions) {
      availability[a.id] = eng.actionAvailability(s, a.id, config);
    }
    return availability;
  }

  // 行动点耗尽后的「自动进入下一周」定时器：任何新操作都会取消它，避免重复推进
  let autoAdvanceTimer = null;
  function clearAutoAdvance() {
    if (autoAdvanceTimer && typeof clearTimeout === 'function') {
      clearTimeout(autoAdvanceTimer);
    }
    autoAdvanceTimer = null;
  }

  function renderState(view) {
    if (!state) return;
    const vm = (typeof eng.buildViewModel === 'function')
      ? eng.buildViewModel(state, config)
      : { availability: computeAvailability(state) };
    const payload = Object.assign({}, vm);
    if (view && view.actionId) {
      payload.actionId = view.actionId;
      payload.actionSeq = view.actionSeq;
    }
    if (view && view.eventResult) {
      payload.eventResult = view.eventResult;
    }
    app.render(state, payload);
    audio.playBgm(bgmForState(state, config));
    mountDevPanel();
  }

  // ---------------- 开发调试面板（仅 URL 带 ?dev=1 时出现，正式访问不可见） ----------------
  function devModeEnabled() {
    try {
      return typeof location !== 'undefined'
        && typeof location.search === 'string'
        && /(^|[?&])dev=1(&|$)/.test(location.search);
    } catch (_) {
      return false;
    }
  }

  function mountDevPanel() {
    if (!devModeEnabled()) return;
    if (!doc || typeof doc.createElement !== 'function' || !rootEl) return;
    if (typeof doc.getElementById === 'function' && doc.getElementById('scusim-devpanel')) return;
    const bar = doc.createElement('div');
    bar.id = 'scusim-devpanel';
    bar.setAttribute(
      'style',
      'position:fixed;left:8px;bottom:8px;z-index:99999;display:flex;gap:4px;flex-wrap:wrap;max-width:340px;'
      + 'padding:6px;border-radius:8px;background:rgba(10,10,10,.82);color:#fff;font:12px/1.4 monospace'
    );
    const mk = (label, fn) => {
      const b = doc.createElement('button');
      b.textContent = label;
      b.setAttribute('style', 'cursor:pointer;border:0;border-radius:4px;padding:3px 6px;background:#b3121a;color:#fff;font:inherit');
      b.addEventListener('click', fn);
      return b;
    };
    const bump = (key, delta) => {
      if (!state) return;
      const attrs = state.player.attributes;
      attrs[key] = (Number(attrs[key]) || 0) + delta;
      if (key !== 'money' && attrs[key] < 0) attrs[key] = 0;
      storage.saveGame(state);
      renderState();
    };
    bar.appendChild(mk('学识+10', () => bump('knowledge', 10)));
    bar.appendChild(mk('社交+10', () => bump('social', 10)));
    bar.appendChild(mk('健康+10', () => bump('health', 10)));
    bar.appendChild(mk('钱+1000', () => bump('money', 1000)));
    bar.appendChild(mk('钱-5000', () => bump('money', -5000)));
    bar.appendChild(mk('AP 清零', () => {
      if (!state) return;
      state.actionPoints = 0;
      storage.saveGame(state);
      renderState();
    }));
    bar.appendChild(mk('结算事件', () => {
      if (!state || !state.pendingEvent) return;
      const first = state.pendingEvent.options && state.pendingEvent.options[0];
      if (first) onResolveEvent(first.id);
    }));
    bar.appendChild(mk('结束回合', () => onAdvance()));
    bar.appendChild(mk('清档', () => onClearSave()));
    rootEl.appendChild(bar);
  }

  function endingOf(id) {
    const list = config && config.endings && config.endings.list;
    return (list || []).find((e) => e.id === id) || { id, name: id, desc: '' };
  }

  function endingPayloadOf(mainId, subs) {
    return Object.assign({}, endingOf(mainId), {
      subs: (subs || []).map((id) => endingOf(id)),
    });
  }

  /** 统一收尾：结局入图鉴 → 渲染 → 弹结局 */
  async function showEndingFor(mainId, subs) {
    if (!mainId) return;
    await storage.unlockEnding(mainId);
    for (const id of subs || []) await storage.unlockEnding(id);
    renderState();
    app.showEnding(endingPayloadOf(mainId, subs));
  }

  /**
   * 已有结局的存档/重复推进：
   * - state.endingId 已被人为定死（例如学识归零退学）时以它为准，不能再按属性重算，
   *   否则退学会被「养生达人」「学术之星」这类属性结局盖掉；
   * - 未定死时才让引擎重算。
   */
  function judgedEndingOf(s) {
    const pinned = (s && s.endingId) || null;
    const fallback = { endingId: pinned, subEndings: [] };
    if (!s || typeof eng.getEnding !== 'function') return fallback;
    try {
      const r = eng.getEnding(s, config);
      // 学识归零 = 退学：旧存档里即便写死过别的结局，也以退学结局为准
      const dropout = config && config.balance && config.balance.dropout;
      let zeroed = false;
      if (dropout) {
        const attr = dropout.attribute || 'knowledge';
        const value = Number(s.player && s.player.attributes ? s.player.attributes[attr] : NaN);
        const atMost = Number.isFinite(Number(dropout.atMost)) ? Number(dropout.atMost) : 0;
        zeroed = Number.isFinite(value) && value <= atMost;
      }
      const dropoutId = (dropout && dropout.endingId) || 'ending_warning';
      return {
        endingId: zeroed ? dropoutId : (pinned || (r && r.endingId) || null),
        subEndings: (r && r.subEndings) || [],
      };
    } catch (_) {
      return fallback;
    }
  }

  function toast(msg, kind) {
    if (app && typeof app.showToast === 'function') {
      audio.playSfx('toast');
      app.showToast(msg, kind);
    } else if (app && typeof app.showError === 'function' && kind === 'danger') app.showError(msg);
  }

  // ---------------- 回调：新游戏 ----------------
  async function onNewGame(opts) {
    resetModals();
    if (!opts || typeof opts !== 'object') {
      app.showError('创建数据无效');
      return;
    }
    if (typeof opts.appearance === 'string' && opts.appearance) {
      appearanceId = opts.appearance;
    }
    const seedNum = Number.isFinite(opts.seed)
      ? opts.seed
      : typeof Math !== 'undefined' && Math.random
      ? Math.floor(Math.random() * 4294967296)
      : 20241022;
    rng = makeRng(seedNum >>> 0);
    const res = eng.newGame(opts, config, rng);
    if (!res.ok) {
      const why = res.reason === 'name'
        ? '姓名只能使用汉字或英文字母（1–12 个字符，不能包含数字）'
        : res.reason === 'attributes'
        ? '属性点必须正好分配完 20 点'
        : res.reason === 'collegeId'
        ? '请选择学院'
        : res.reason === 'tags'
        ? '请选择 3 个标签'
        : '创建失败：' + (res.reason || '未知错误');
      app.showError(why);
      return;
    }
    state = res.state;
    if (!state.player.appearance && appearanceId) {
      state.player.appearance = appearanceId;
    }
    await storage.saveGame(state);
    await storage.saveSettings({ appearance: state.player.appearance || appearanceId });
    hasSave = true;
    writeRoute('game');
    actionSeq = 0;
    renderState();
    // 回合 1 可能已生成固定事件（社团招新），在场景之上弹事件
    if (state.pendingEvent) app.showEvent(state.pendingEvent);
  }

  // ---------------- 回调：继续游戏 ----------------
  async function onLoadGame() {
    resetModals();
    const r = await storage.loadGame();
    if (!r.ok) {
      app.showError('没有可用的存档');
      return;
    }
    state = r.state;
    rng = makeRng((state.rngState != null ? state.rngState : 0) >>> 0);
    if (state.player && state.player.appearance) {
      appearanceId = state.player.appearance;
    }
    hasSave = true;
    writeRoute('game');
    actionSeq = 0;
    renderState();
    // 存档已经判过结局（最后一回合的自动存档）：读档后直接把结局放出来
    if (state.endingId) {
      const judged = judgedEndingOf(state);
      await showEndingFor(judged.endingId || state.endingId, judged.subEndings);
      return;
    }
    // 断点续玩（设计 §11.2）：存档里若还有未结算事件，读档后立刻恢复弹窗
    if (state.pendingEvent) {
      const ev = state.pendingEvent;
      queueModal((done) => {
        if (typeof app.showEvent === 'function') app.showEvent(ev, done);
        else done();
      });
    }
  }

  // ---------------- 回调：手动存档 ----------------
  async function onSave() {
    if (!state) {
      toast('还没有可保存的进度', 'danger');
      return;
    }
    await storage.saveGame(state);
    toast('进度已保存', 'success');
  }

  // ---------------- 回调：存档位（保存 / 读取 / 删除） ----------------
  async function openSlots(mode) {
    const r = await storage.listSlots();
    const slots = r && r.ok ? r.slots : [];
    const cbs = callbacks || {};
    app.showSlots(mode, slots, cbs);
    return slots;
  }

  async function onOpenSaveSlots() {
    if (!state) {
      toast('还没有可保存的进度', 'danger');
      return;
    }
    await openSlots('save');
  }

  async function onOpenLoadSlots() {
    await openSlots('load');
  }

  async function onSaveSlot(slot) {
    if (!state) return;
    const r = await storage.saveGameSlot(state, slot);
    if (!r || !r.ok) {
      toast('保存失败', 'danger');
      return;
    }
    hasSave = true;
    await openSlots('save');
    toast('已保存到「' + (Number(slot) === 0 ? '自动存档' : '存档 ' + slot) + '」', 'success');
  }

  async function onLoadSlot(slot) {
    const r = await storage.loadGameSlot(slot);
    if (!r || !r.ok) {
      app.showError('这个存档位读取失败');
      return;
    }
    resetModals();
    state = r.state;
    rng = makeRng((state.rngState != null ? state.rngState : 0) >>> 0);
    if (state.player && state.player.appearance) {
      appearanceId = state.player.appearance;
    }
    hasSave = true;
    writeRoute('game');
    actionSeq = 0;
    app.closeOverlay();
    renderState();
    if (state.pendingEvent && typeof app.showEvent === 'function') {
      queueModal((done) => app.showEvent(state.pendingEvent, done));
    }
  }

  async function onDeleteSlot(slot) {
    await storage.clearSlot(slot);
    const r = await storage.listSlots();
    const anyLeft = r && r.ok && r.slots.some((s) => s && s.slot >= 0);
    hasSave = !!anyLeft;
    await openSlots('load');
    toast('已删除存档 ' + slot, 'info');
  }

  // ---------------- 回调：执行行动 ----------------
  async function onAction(actionId) {
    clearAutoAdvance();
    if (!state) return;
    audio.playSfx('choice');
    // 弹窗未关时先让队列前进（UI 未必回调 done，这里给一个隐式关闭兜底）
    if (modalBusy) notifyModalClosed();
    // 设计 §11.1#9：存在待处理事件时先结算事件（引擎侧同样兜底拦截）
    if (state.pendingEvent) {
      toast('先处理当前事件，再安排这周的行动', 'warning');
      return;
    }
    const res = eng.doAction(state, actionId, config, rng);
    if (!res.ok) {
      const why = res.reason === 'AP'
        ? '行动点不够了，先结束这一周吧'
        : res.reason === 'health'
        ? '身体状况不支持这个行动（健康 < 3 时只能锻炼/休息）'
        : res.reason === 'pending_event'
        ? '先处理当前事件'
        : '这一步现在做不了';
      toast(why, 'danger');
      return;
    }
    actionSeq += 1;
    await storage.saveGame(state);
    renderState({ actionId, actionSeq });
  }

  // ---------------- 回调：对话框点掉之后 ----------------
  // 行动结果先以对话框呈现；玩家点一下关掉后，才出现选项（或自动进入下一周）
  function onDialogueDone() {
    if (!state) return;
    if (!state.endingId && !state.pendingEvent && state.actionPoints <= 0) {
      clearAutoAdvance();
      toast('行动点用完了，进入下一周', 'info');
      onAdvance();
      return;
    }
    renderState({});
  }

  // ---------------- 回调：推进回合 ----------------
  async function onAdvance() {
    clearAutoAdvance();
    if (!state) return;
    audio.playSfx('click');
    // 已经到终局（读档回到最后一回合的存档）：直接给结局，而不是报 "无法推进：ended"
    if (state.endingId) {
      const judged = judgedEndingOf(state);
      await showEndingFor(judged.endingId || state.endingId, judged.subEndings);
      return;
    }
    const maxTurn = Number(config && config.balance && config.balance.turns) || 40;
    if (state.turn >= maxTurn) {
      const judged = judgedEndingOf(state);
      if (!state.endingId && judged.endingId) {
        state.endingId = judged.endingId;
        await storage.saveGame(state);
      }
      await showEndingFor(judged.endingId, judged.subEndings);
      return;
    }
    // 事件未结算时不允许跳周（考试周尤其重要：先选复习方式，再出成绩）
    if (state.pendingEvent) {
      toast('先处理当前事件，再进入下一周', 'warning');
      return;
    }
    const res = eng.advance(state, config, rng);
    if (!res.ok) {
      app.showError('无法推进：' + (res.reason || ''));
      return;
    }
    await storage.saveGame(state);
    audio.playSfx('bell');

    if (Array.isArray(res.brokenLines) && res.brokenLines.length) {
      toast('有一条剧情线断在这里了', 'warning');
    }

    // 每周固定规则（没吃饭 / 固定开销 / 生活费到账 / 属性荒废）的提示
    // 固定开销与生活费合成一张「每周账单」提示窗（每周末必弹一次），其余走轻量 toast
    const weeklyNotes = Array.isArray(res.notices) ? res.notices : [];
    const weeklyBill = res.weekly || {};
    for (const n of weeklyNotes.filter((x) => x && x.type !== 'allowance' && x.type !== 'fee').slice(0, 3)) {
      toast(n.text || '', n.tone || 'warning');
    }

    // 学识归零 → 退学：直接放结局（不走学期的期末考试）
    if (res.endingId) {
      const judged = (typeof judgedEndingOf === 'function') ? judgedEndingOf(state) : { endingId: res.endingId, subEndings: res.endingSubs || [] };
      await showEndingFor(judged.endingId || res.endingId, judged.subEndings || res.endingSubs || []);
      return;
    }

    // 生活费 / 开销反馈（每次结算都提示，并带上当前金钱）
    // 兼职/消费流水与固定生活费分开显示，避免把兼职收入误报为「生活费已发放」。
    if (res.monthly && (Number(res.monthly.income) > 0 || Number(res.monthly.net) !== 0)) {
      const money = Number((state.player && state.player.attributes && state.player.attributes.money) || 0);
      const monthly = res.monthly;
      // 缺省回退到合计字段，兼容任何未走 economy.settleMonthly 的调用方。
      const fixedIncome = Number.isFinite(monthly.fixedIncome) ? monthly.fixedIncome : (Number(monthly.income) || 0);
      const fixedExpense = Number.isFinite(monthly.fixedExpense) ? monthly.fixedExpense : (Number(monthly.expense) || 0);
      const flowIncome = Number(monthly.flowIncome) || 0;
      const flowExpense = Number(monthly.flowExpense) || 0;
      const parts = [];
      if (fixedIncome > 0) parts.push(`生活费已发放 +${fixedIncome}`);
      if (fixedExpense > 0) parts.push(`开销 -${fixedExpense}`);
      const flowNet = flowIncome - flowExpense;
      if (flowNet !== 0) parts.push(`兼职/消费净 ${flowNet > 0 ? '+' : ''}${flowNet}`);
      parts.push(`当前金钱 ${money}`);
      toast(parts.join(' · '), 'info');
    }

    if (res.endingId) {
      await storage.unlockEnding(res.endingId);
      const subs = Array.isArray(res.endingSubs) ? res.endingSubs : [];
      for (const id of subs) await storage.unlockEnding(id);
      renderState();
      const endingPayload = Object.assign({}, endingOf(res.endingId), {
        subs: subs.map((id) => endingOf(id)),
      });
      // 终局若同时有学期结算：先弹结算，关闭后再弹结局（否则第 40 回合成绩看不到）
      if (res.settlement) {
        const settlement = res.settlement;
        queueModal((done) => {
          if (typeof app.showExam === 'function') app.showExam(settlement, done);
          else done();
        });
      }
      queueModal((done) => {
        app.showEnding(endingPayload);
        if (typeof done === 'function') done();
      });
      return;
    }

    // 结算与事件同回合时：学期结算先、事件后（D-13），由弹窗队列串行弹出
    renderState();
    // 每周末账单提示窗：固定开销必弹；有生活费的那周合并成一张「生活费到账」卡
    const feeCharged = Number(weeklyBill.fee) || 0;
    const allowancePaid = Number(weeklyBill.allowance) || 0;
    // 到账有生活费时播到账音（主事件），否则播扣费音；只在弹窗真的出现时响
    const billSound = allowancePaid > 0 ? 'income' : 'expense';
    if ((feeCharged > 0 || allowancePaid > 0) && typeof app.showWeeklyBill === 'function') {
      const moneyNow = Number((state.player && state.player.attributes && state.player.attributes.money) || 0);
      app.showWeeklyBill({ turn: state.turn, fee: feeCharged, allowance: allowancePaid, money: moneyNow });
      audio.playSfx(billSound);
    } else if ((feeCharged > 0 || allowancePaid > 0) && typeof app.showNotice === 'function') {
      const moneyNow = Number((state.player && state.player.attributes && state.player.attributes.money) || 0);
      app.showNotice({
        icon: allowancePaid > 0 ? '💰' : '💸',
        tone: allowancePaid > 0 ? 'success' : 'info',
        title: allowancePaid > 0 ? ('生活费到账 +' + allowancePaid) : ('本周固定开销 −' + feeCharged),
        text: '第 ' + state.turn + ' 周 · 当前金钱 ' + moneyNow,
      });
      audio.playSfx(billSound);
    }
    const settlement = res.settlement;
    const pendingEvent = state.pendingEvent;
    if (settlement) {
      queueModal((done) => {
        if (typeof app.showExam === 'function') {
          app.showExam(settlement, done);
        } else {
          toast(
            `学期 ${settlement.semester} 结算：总绩点 ${settlement.totalGpa}`,
            'info'
          );
          done();
        }
      });
    }
    if (pendingEvent) {
      queueModal((done) => {
        if (typeof app.showEvent === 'function') app.showEvent(pendingEvent, done);
        else done();
      });
    }
  }

  // ---------------- 事件选项：前置不足时的说明文案 ----------------
  const ATTR_NAME = { knowledge: '学识', social: '社交', health: '健康', money: '金钱' };

  /** 好感快照（结算前后对比，UI 用它显示「▲ 江叙 好感 +8」）。 */
  function snapshotRelations(s) {
    const out = {};
    const rels = (s && s.player && s.player.relations) || {};
    for (const id of Object.keys(rels)) out[id] = Number(rels[id].affinity) || 0;
    return out;
  }

  function diffRelations(before, s) {
    const rels = (s && s.player && s.player.relations) || {};
    const chars = (config && config.characters && config.characters.list) || [];
    const nameOf = (id) => {
      const c = chars.find((x) => x.id === id);
      return c ? c.name : id;
    };
    const out = [];
    for (const id of Object.keys(rels)) {
      const prev = Number.isFinite(Number(before[id])) ? Number(before[id]) : 0;
      const now = Number(rels[id].affinity) || 0;
      if (now !== prev) out.push({ charId: id, name: nameOf(id), delta: now - prev });
    }
    return out;
  }

  function findEventOption(eventId, choiceId) {
    const ev = config && config.events;
    const all = [].concat(
      Array.isArray(ev && ev.fixed) ? ev.fixed : [],
      Array.isArray(ev && ev.random) ? ev.random : []
    );
    const def = all.find((e) => e && e.id === eventId);
    const list = (def && Array.isArray(def.options)) ? def.options : [];
    return list.find((o) => o && o.id === choiceId) || null;
  }

  /** 拼出「选择无效的原因，可能带来的后果」 */
  function denyMessage(option, s) {
    const req = (option && option.requires) || null;
    const reasons = [];
    if (req) {
      const attrs = (s.player && s.player.attributes) || {};
      if (req.attribute && req.attribute.key) {
        const cur = Number(attrs[req.attribute.key]) || 0;
        const min = Number(req.attribute.min);
        if (Number.isFinite(min) && cur < min) {
          reasons.push(`${ATTR_NAME[req.attribute.key] || req.attribute.key}不足（需要 ${min}，现在 ${cur}）`);
        }
      }
      if (req.moneyAtLeast != null) {
        const cur = Number(attrs.money) || 0;
        const min = Number(req.moneyAtLeast);
        if (Number.isFinite(min) && cur < min) {
          reasons.push(`金钱不足（需要 ${min}，现在 ${cur}）`);
        }
      }
      if (req.gpaAtLeast != null) {
        const cur = Number(s.academics && s.academics.totalGpa) || 0;
        const min = Number(req.gpaAtLeast);
        if (Number.isFinite(min) && cur < min) {
          reasons.push(`总绩点不够（需要 ${min}，现在 ${cur.toFixed(2)}）`);
        }
      }
      if (req.flag) {
        const flags = (s.player && s.player.flags) || {};
        if (String(flags[req.flag.key]) !== String(req.flag.value)) {
          reasons.push('前置剧情还没走到');
        }
      }
    }
    const tail = (option && option.denyText) || '这个选择现在行不通。';
    return (reasons.length ? `${reasons.join('、')}，` : '') + tail;
  }

  // ---------------- 回调：结算事件 ----------------
  async function onResolveEvent(choiceId) {
    if (!state || !state.pendingEvent) return;
    const eventId = state.pendingEvent.eventId;
    const before = Object.assign({}, (state.player && state.player.attributes) || {});
    const relBefore = snapshotRelations(state);
    const res = eng.resolvePendingEvent(state, choiceId, config, rng);
    if (!res.ok) {
      // 不满足前置：把原因和可能的后果说清楚，而不是一句「选择无效」
      const option = findEventOption(eventId, choiceId);
      const msg = denyMessage(option, state);
      if (typeof app.showHint === 'function') app.showHint(msg);
      else if (typeof app.showError === 'function') app.showError(msg);
      return;
    }
    // 实际变化量（含 clamp 后的结果），交给表现层在对话框里展示
    const after = (state.player && state.player.attributes) || {};
    const delta = {};
    for (const k of Object.keys(after)) {
      const d = (Number(after[k]) || 0) - (Number(before[k]) || 0);
      if (d !== 0) delta[k] = d;
    }
    const relationDelta = diffRelations(relBefore, state);
    await storage.saveGame(state);
    renderState({
      eventResult: {
        eventId: eventId,
        text: res.message || '',
        delta: delta,
        relationDelta: relationDelta,
        // 选项带角色（迎新晚会选人）时，用它把左侧立绘换成对方
        charId: (res.result && res.result.charId) || '',
      },
    });
    notifyModalClosed();
    // 剧情线状态变化给个明确反馈（走完 / 中断）
    if (res.line && res.line.finished) {
      toast(res.line.status === 'done' ? '这条线走完了' : '这条线断在这里了',
        res.line.status === 'done' ? 'success' : 'warning');
    }
    // 期末考试周：事件（复习/佛系）结算后才出成绩，这里补弹结算面板
    if (res.settlement) {
      const settlement = res.settlement;
      queueModal((done) => {
        if (typeof app.showExam === 'function') app.showExam(settlement, done);
        else done();
      });
    }
    // 毕业论文判定（RTM-4.5）：学识 + 绩点综合结果
    if (res.thesis) {
      const th = res.thesis;
      toast(`毕业论文：${th.level}（综合 ${th.score}）`, th.level === '未通过' ? 'danger' : 'success');
    }
  }

  // ---------------- 回调：换立绘 ----------------
  async function onChangeAppearance(id) {
    if (!state || typeof id !== 'string' || !id) return;
    appearanceId = id;
    // 外观是纯展示字段：只写入存档，不参与任何结算
    state.player.appearance = id;
    await storage.saveGame(state);
    await storage.saveSettings({ appearance: id });
    if (app && typeof app.setAppearance === 'function') app.setAppearance(id);
  }

  // ---------------- 回调：导出存档 ----------------
  async function onExport() {
    if (!state) {
      app.showError('暂无可导出的存档');
      return;
    }
    try {
      const blob = await storage.exportSaveFile(state);
      if (!doc || typeof doc.createElement !== 'function') return;
      const a = doc.createElement('a');
      let url = null;
      if (typeof URL !== 'undefined' && typeof URL.createObjectURL === 'function') {
        url = URL.createObjectURL(blob);
      }
      a.href = url || '#';
      a.download = 'scusim-save.scusim';
      if (typeof a.click === 'function') a.click();
      if (url && typeof URL.revokeObjectURL === 'function') {
        URL.revokeObjectURL(url);
      }
      toast('存档已导出', 'success');
    } catch (_) {
      app.showError('导出失败');
    }
  }

  // ---------------- 回调：导入存档 ----------------
  async function onImport(file) {
    if (!file) return;
    resetModals();
    const r = await storage.importSaveFile(file);
    if (!r.ok) {
      app.showError('导入失败：' + (r.reason || ''));
      return;
    }
    state = r.state;
    rng = makeRng((state.rngState != null ? state.rngState : 0) >>> 0);
    if (state.player && state.player.appearance) {
      appearanceId = state.player.appearance;
    }
    hasSave = true;
    writeRoute('game');
    actionSeq = 0;
    await storage.saveGame(state);
    renderState();
  }

  // ---------------- 回调：清除存档（回主菜单） ----------------
  async function onClearSave() {
    resetModals();
    await storage.clearSave();
    state = null;
    hasSave = false;
    writeRoute('title');
    if (app.mount) app.mount(rootEl, { hasSave: false });
    audio.playBgm('title');
  }

  // ---------------- 回调：校园地图 ----------------
  function onOpenMap() {
    if (!state) return;
    app.showMap();
  }

  async function onMoveLocation(id) {
    if (!state) return;
    // 换地点不消耗行动点，但只能在「本周还有行动点」的窗口里换：
    // 4 个行动点就是这一周的行动周期，用完了就得等下一周（也避免把自动推进的定时器顶掉）
    if ((Number(state.actionPoints) || 0) <= 0) {
      toast('行动点用完了，这周不能再换地点', 'warning');
      return;
    }
    if (state.pendingEvent) {
      toast('先处理当前事件，再换地点', 'warning');
      return;
    }
    clearAutoAdvance();
    const r = eng.moveToLocation(state, id, config);
    if (!r.ok) {
      if (r.reason === 'health') {
        toast('健康 ' + r.health + ' 点，进这里需要 ' + r.need + ' 点', 'warning');
      } else {
        toast('去不了这个地方', 'warning');
      }
      return;
    }
    // 移动不消耗行动点，刷新舞台与旁白；顺手存盘，刷新后还停在这个地点
    state.rngState = rng.getState();
    audio.playSfx('click');
    // 换地点立刻换曲子：体育场/体育馆 spring、校门/食堂/社团 summer、不高山/长桥 autumn、教学区 campus，其余 winter
    audio.playBgm(bgmForState(state, config));
    await storage.saveGame(state);
    app.render(state, { moved: { name: r.location.name, line: r.location.line } });
  }

  // ---------------- 回调：打开图鉴 ----------------
  async function onOpenGallery() {
    const r = await storage.getGallery();
    if (!r.ok) {
      app.showError('图鉴加载失败');
      return;
    }
    app.showGallery(r.gallery);
  }

  // ---------------- 回调：打开设置 ----------------
  async function onOpenSettings() {
    const r = await storage.getSettings();
    const settings =
      r && r.ok
        ? { ...r.settings, appearance: appearanceId || r.settings.appearance || '' }
        : { seedDisplay: false, reduceMotion: false, lastSaveAt: 0, appearance: appearanceId };
    if (doc && doc.documentElement && doc.documentElement.classList) {
      doc.documentElement.classList.toggle('reduce-motion', !!settings.reduceMotion);
    }
    audio.apply(settings);
    app.showSettings(settings, async (newSettings) => {
      const merged = newSettings || {};
      audio.apply(merged);
      await storage.saveSettings(merged);
      if (doc && doc.documentElement && doc.documentElement.classList) {
        doc.documentElement.classList.toggle('reduce-motion', !!merged.reduceMotion);
      }
      if (typeof merged.appearance === 'string' && merged.appearance) {
        appearanceId = merged.appearance;
      }
    });
  }

  // ---------------- 回调：返回主菜单 ----------------
  function onOpenMenu() {
    clearAutoAdvance();
    resetModals();
    writeRoute('title');   // 主动回主页：刷新后也留在主页
    if (app.mount) app.mount(rootEl, { hasSave });
    audio.playBgm('title');
  }

  const callbacks = {
    onNewGame,
    onLoadGame,
    onSave,
    onOpenSaveSlots,
    onOpenLoadSlots,
    onSaveSlot,
    onLoadSlot,
    onDeleteSlot,
    onAction,
    onDialogueDone,
    onAdvance,
    onResolveEvent,
    onChangeAppearance,
    onExport,
    onImport,
    onClearSave,
    onOpenGallery,
    onOpenMap,
    onMoveLocation,
    onOpenSettings,
    onAudioChange(settings) { audio.apply(settings || {}); },
    onOpenMenu,
    onModalClosed: notifyModalClosed,
  };

  // 启动时加载配置 → 读取偏好 → 创建 UI → 挂载主菜单
  async function start() {
    config = await loader.loadConfig();
    const pref = await storage.getSettings();
    appearanceId = (pref && pref.ok && pref.settings && pref.settings.appearance) || '';
    if (doc && doc.documentElement && doc.documentElement.classList && pref && pref.ok) {
      doc.documentElement.classList.toggle('reduce-motion', !!pref.settings.reduceMotion);
    }
    if (pref && pref.ok && pref.settings) audio.apply(pref.settings);
    app = makeApp({ config, callbacks, doc, appearance: appearanceId });
    // 考试弹窗用 exam 曲，关掉回到当前季节；结局用 ending 曲 + 烟花音效
    if (typeof app.showExam === 'function') {
      const showExamRaw = app.showExam.bind(app);
      app.showExam = (settlement, done) => {
        audio.playBgm('exam');
        showExamRaw(settlement, () => {
          audio.playBgm(bgmForState(state, config));
          if (typeof done === 'function') done();
        });
      };
    }
    if (typeof app.showEnding === 'function') {
      const showEndingRaw = app.showEnding.bind(app);
      app.showEnding = (payload) => {
        audio.playBgm('ending');
        audio.playSfx('firework');
        showEndingRaw(payload);
      };
    }
    const r = await storage.loadGame();
    hasSave = r.ok;
    app.mount(rootEl, { hasSave });
    audio.playBgm('title');
    mountDevPanel();
    // 刷新页面后停在原画面：有存档 + 上次不是主动回主页 → 直接续玩（含未结算事件的弹窗恢复）
    if (hasSave && autoResume && readRoute() !== 'title') {
      await onLoadGame();
    }
    // 仅 ?dev=1：暴露只读调试句柄，供浏览器 E2E / 手工调试驱动（正式访问不存在）
    if (devModeEnabled() && typeof globalThis !== 'undefined') {
      globalThis.__scusim = {
        get state() { return state; },
        get config() { return config; },
        get app() { return app; },
        callbacks,
        controller,
        audio,
        _setState(s) { state = s; },
      };
    }
    return controller;
  }

  const controller = {
    callbacks,
    start,
    _getState: () => state,
    _getConfig: () => config,
    _hasSave: () => hasSave,
    _getApp: () => app,
    _getRng: () => rng,
  };
  return controller;
}

// ---------------- 浏览器入口（仅在浏览器环境执行，Node import 不会触发） ----------------
if (typeof document !== 'undefined' && typeof document.getElementById === 'function') {
  const el = document.getElementById('app');
  if (el) {
    const controller = createController({
      loader: { loadConfig },
      storage: createStorage(),
      engine,
      createRng,
      createApp,
      doc: document,
      rootEl: el,
      autoResume: true,
    });
    controller.start().catch((e) => {
      el.innerHTML =
        '<div style="padding:48px 24px;text-align:center;color:#3c5c8c;font-family:PingFang SC,Microsoft YaHei,sans-serif">' +
        '<h1 style="font-size:22px;letter-spacing:.1em">加载失败</h1>' +
        '<p style="opacity:.75">' +
        (e && e.message ? e.message : String(e)) +
        '</p></div>';
    });
  }
}
