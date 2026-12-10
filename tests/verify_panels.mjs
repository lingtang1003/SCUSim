/**
 * 界面面板回归：菜单 / 回放 / 图鉴 / 存档位 / HUD 提醒 / 学期结算 / 结局 / 导出导入
 * 运行：node tests/verify_panels.mjs
 *
 * 这些是"玩家一定能看到"的界面，但之前的自动化用例没覆盖到，
 * 补上后测试文档里的 UI 用例才有真凭实据（DOM 桩驱动，走的是真实渲染函数）。
 */
import { readFile } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

import { createRng } from '../src/core/rng.js';
import * as engine from '../src/core/engine.js';
import { createApp } from '../src/ui/ui.js';
import { createStorage } from '../src/storage/storage.js';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
let pass = 0;
const failures = [];
function check(name, cond, detail = '') {
  if (cond) { pass++; console.log(`  PASS  ${name}`); }
  else { failures.push(name); console.error(`  FAIL  ${name}  ${detail}`); }
}

// ---------------- 最小 DOM 桩 ----------------
function makeEl(tag = 'div') {
  const children = [];
  const listeners = {};
  const el = {
    tagName: tag, nodeType: 1, className: '', _text: '', style: {}, dataset: {},
    children, parentNode: null, value: '', disabled: false,
    classList: {
      add: (...c) => {
        const set = new Set(String(el.className || '').split(/\s+/).filter(Boolean));
        c.forEach((x) => set.add(x));
        el.className = Array.from(set).join(' ');
      },
      remove: () => {},
      contains: (c) => String(el.className || '').split(/\s+/).includes(c),
      toggle: () => false,
    },
    appendChild(c) { c.parentNode = el; children.push(c); return c; },
    removeChild(c) { const i = children.indexOf(c); if (i >= 0) children.splice(i, 1); c.parentNode = null; return c; },
    addEventListener(t, fn) { (listeners[t] = listeners[t] || []).push(fn); },
    removeEventListener() {},
    setAttribute(k, v) { el['attr_' + k] = v; },
    getAttribute(k) { return el['attr_' + k]; },
    click() { fire(el, 'click'); },
    querySelector(sel) { return queryAll(el, sel)[0] || null; },
    querySelectorAll(sel) { return queryAll(el, sel); },
    get textContent() {
      if (el._text) return el._text;
      return children.map((c) => (c && c.textContent != null ? String(c.textContent) : '')).join('');
    },
    set textContent(v) { el._text = String(v); },
  };
  Object.defineProperty(el, 'innerHTML', {
    get() { return el._html || ''; },
    set(v) { el._html = v; if (v === '') { children.length = 0; el._text = ''; } },
  });
  el._listeners = listeners;
  return el;
}

function fire(el, type) {
  for (const fn of (el._listeners && el._listeners[type]) || []) {
    fn({ type, target: el, currentTarget: el, preventDefault() {} });
  }
}

function matchesToken(el, token) {
  return String(token).split('.').filter(Boolean)
    .every((cls) => String(el.className || '').split(/\s+/).includes(cls));
}
function collect(node, token, out) {
  for (const c of node.children || []) {
    if (c && c.nodeType === 1) {
      if (matchesToken(c, token)) out.push(c);
      collect(c, token, out);
    }
  }
}
function queryAll(node, selector) {
  let pool = [node];
  for (const part of String(selector).trim().split(/\s+/)) {
    const next = [];
    for (const p of pool) collect(p, part, next);
    pool = next;
  }
  return pool;
}

const doc = {
  createElement: (t) => makeEl(t),
  createTextNode: (t) => ({ nodeType: 3, textContent: String(t) }),
  getElementById: () => makeEl(),
  querySelector: () => null,
  body: makeEl('body'),
  documentElement: makeEl('html'),
  addEventListener() {},
  removeEventListener() {},
};

const config = await (await import('../src/config/loader.js')).loadConfig({
  read: (n) => readFile(join(root, 'config', `${n}.json`), 'utf8'),
});

const OPTIONS = {
  name: '面板生', gender: '男', collegeId: 'cs',
  attributes: { knowledge: 8, social: 6, health: 6, money: 0 },
  tags: ['study_hard', 'gamer', 'chill'], seed: 31,
};

const calls = [];
const mkApp = (rootEl) => createApp({
  config,
  callbacks: {
    onAdvance: () => calls.push('advance'),
    onOpenMenu: () => calls.push('menu'),
    onOpenSettings: () => calls.push('settings'),
    onSave: () => calls.push('save'),
  },
  doc,
  appearance: 'm_short1',
});

console.log('== SCUSim 界面面板自检 ==');

const rootEl = makeEl('div');
const app = mkApp(rootEl);
app.mount(rootEl, { hasSave: false });
const state = engine.newGame(OPTIONS, config, createRng(31)).state;
state.pendingEvent = null;
state.player.location = 'dorm';
app.render(state, {});

// ---------------------------------------------------------------------------
// A) 菜单抽屉
// ---------------------------------------------------------------------------
{
  app.openMenu();
  const items = rootEl.querySelectorAll('.vn-menu-btn');
  const text = items.map((b) => String(b.textContent)).join(' | ');
  check('A: 菜单有 5 个入口', items.length === 5, String(items.length));
  check('A: 含保存/读取/回放/设置/商城',
    ['保存进度', '读取进度', '剧情回放', '设置', '商城'].every((k) => text.includes(k)), text);
  check('A: 商城是「敬请期待」的锁定项',
    items.some((b) => String(b.textContent).includes('商城') && String(b.className).includes('is-locked')));
  app.closeOverlay();
}

// ---------------------------------------------------------------------------
// B) 剧情回放
// ---------------------------------------------------------------------------
{
  app.render(state, { actionId: 'study', actionSeq: 1 });
  const before = rootEl.querySelector('.vn-dialogue');
  check('B: 准备：舞台上有一段对白', !!before);
  app.showBacklog();
  const lines = rootEl.querySelectorAll('.vn-backlog__item');
  check('B: 回放里出现了刚发生的对话', lines.length >= 1, String(lines.length));
  const pageText = String(rootEl.textContent || '');
  check('B: 回放带「行动记录」小节', pageText.includes('行动记录'), pageText.slice(0, 120));
  app.closeOverlay();
}

// ---------------------------------------------------------------------------
// C) 结局图鉴
// ---------------------------------------------------------------------------
{
  const endings = (config.endings && config.endings.list) || [];
  app.showGallery({ unlocked: [endings[0].id] });
  const cards = rootEl.querySelectorAll('.vn-gallery__item');
  check('C: 图鉴为每个结局出一张卡', cards.length === endings.length, cards.length + '/' + endings.length);
  const text = cards.map((c) => String(c.textContent)).join(' ');
  check('C: 已解锁的显示名字、未解锁的显示？？？',
    text.includes(String(endings[0].name)) && text.includes('？？？'), text.slice(0, 100));
  check('C: 顶部统计「已达成 1 / N」',
    String(rootEl.textContent).includes('已达成 1 / ' + endings.length));
  app.closeOverlay();
}

// ---------------------------------------------------------------------------
// D) 存档位面板
// ---------------------------------------------------------------------------
{
  app.showSlots('save', [{ slot: 0, turn: 7, savedAt: Date.now(), name: '面板生' }]);
  const slots = rootEl.querySelectorAll('.vn-slot');
  check('D: 存档位固定 7 个（自动 + 1~6）', slots.length === 7, String(slots.length));
  check('D: 自动存档显示当前回合',
    slots.some((s) => String(s.textContent).includes('自动存档') && String(s.textContent).includes('第 7 周')));
  check('D: 空存档位显示「空存档」',
    slots.some((s) => String(s.textContent).includes('空存档')));
  app.closeOverlay();
}

// ---------------------------------------------------------------------------
// E) HUD 状态提醒（按优先级）
// ---------------------------------------------------------------------------
{
  const chipOf = (patch) => {
    const s = JSON.parse(JSON.stringify(state));
    Object.assign(s.player.attributes, patch.attrs || {});
    if (patch.weekly) s.player.weekly = patch.weekly;
    app.render(s, {});
    const chip = rootEl.querySelector('.vn-chip--warn');
    return chip ? String(chip.textContent) : '';
  };
  check('E: 学识 ≤5 → 归零即退学提醒',
    chipOf({ attrs: { knowledge: 4 } }).includes('归零即退学'));
  check('E: 健康 0 → 只能做加健康的活动',
    chipOf({ attrs: { knowledge: 40, health: 0 } }).includes('只能做加健康的活动'));
  check('E: 社交 <20 → 见不到可攻略角色',
    chipOf({ attrs: { knowledge: 40, health: 40, social: 10 } }).includes('见不到可攻略角色'));
  check('E: 负债 → 钱包见底只能兼职',
    chipOf({ attrs: { knowledge: 40, health: 40, social: 40, money: -20 } }).includes('钱包见底'));
  check('E: 社交 <30 → 好感 −20 提醒',
    chipOf({ attrs: { knowledge: 40, health: 40, social: 25, money: 100 } }).includes('角色好感'));
  // 吃饭提示已下线：HUD 不再常驻「这周还没吃饭」，改由两周结算后的 toast 提示
  check('E: HUD 不再常驻「这周还没吃饭」提醒',
    !chipOf({ attrs: { knowledge: 40, health: 40, social: 40, money: 100 }, weekly: { lastEatTurn: 0 } })
      .includes('还没吃饭'));
  check('E: 状态都好时不显示提醒',
    (() => {
      const s = JSON.parse(JSON.stringify(state));
      s.player.attributes = { knowledge: 40, social: 40, health: 40, money: 100 };
      s.player.weekly = { lastEatTurn: s.turn };
      app.render(s, {});
      return rootEl.querySelector('.vn-chip--warn') === null;
    })());
}

// ---------------------------------------------------------------------------
// F) 行动点用完 → 出现「进入下一周」按钮并能推进
// ---------------------------------------------------------------------------
{
  const s = JSON.parse(JSON.stringify(state));
  s.actionPoints = 0;
  app.render(s, {});
  // 对白还在时选项是被压住的（真实行为）：先把对白点掉
  const dlg = rootEl.querySelector('.vn-dialogue');
  if (dlg) fire(dlg, 'click');
  const choiceList = rootEl.querySelectorAll('.vn-choice');
  const text = choiceList.map((c) => String(c.textContent)).join(' | ');
  check('F: AP=0 时行动选项变成「进入下一周」',
    choiceList.length === 1 && text.includes('进入下一周'), text);
  calls.length = 0;
  if (choiceList[0]) fire(choiceList[0], 'click');
  check('F: 点击后触发 onAdvance', calls.includes('advance'), JSON.stringify(calls));
}

// ---------------------------------------------------------------------------
// G) 学期结算弹窗
// ---------------------------------------------------------------------------
{
  const subjects = [
    { name: '大学英语（综合）', score: 72, gpa: 2.3, passed: true, topic: 'basics', difficulty: 5, weight: 1.5 },
    { name: '数据结构与算法分析', score: 88, gpa: 3.7, passed: true, topic: 'major', difficulty: 8, weight: 1.8 },
  ];
  app.showExam({
    semester: 1, turn: 5, subjects, semesterGpa: 3.11, totalGpa: 3.11,
    failedThisSemester: 0, failedCourses: 0, warning: false,
  });
  const rows = rootEl.querySelectorAll('.vn-score__row');
  check('G: 结算弹窗逐科一行（2 门）', rows.length === 2, String(rows.length));
  const text = String(rootEl.textContent);
  check('G: 显示科目名与分数', text.includes('数据结构与算法分析') && text.includes('88 分'), text.slice(0, 120));
  check('G: 显示学期绩点 / 总绩点 / 考试科目（不设挂科线）',
    text.includes('学期绩点') && text.includes('3.11') && text.includes('考试科目')
      && !text.includes('挂科'), text.slice(0, 200));
  app.closeOverlay();
}

// ---------------------------------------------------------------------------
// H) 结局弹窗
// ---------------------------------------------------------------------------
{
  const ending = ((config.endings && config.endings.list) || [])[0];
  app.showEnding({ name: ending.name, desc: ending.desc });
  const card = rootEl.querySelector('.vn-ending__card');
  check('H: 结局弹窗出现', !!card);
  const text = String(card ? card.textContent : '');
  check('H: 显示结局名与描述', text.includes(String(ending.name)) && text.includes(String(ending.desc).slice(0, 8)), text.slice(0, 60));
  check('H: 显示四项属性统计', text.includes('学识') && text.includes('社交') && text.includes('健康') && text.includes('金钱'));
  check('H: 有「返回主页 / 再玩一次」', text.includes('返回主页') && text.includes('再玩一次'));
  app.closeOverlay();
}

// ---------------------------------------------------------------------------
// I) 存档导出 / 导入（存储层往返）
// ---------------------------------------------------------------------------
{
  const storage = createStorage();
  const blob = await storage.exportSaveFile(state);
  check('I: 导出得到一个存档文件对象', !!blob && typeof blob.text === 'function');
  const text = await blob.text();
  check('I: 导出内容是可解析的 JSON（含 format/version/state）',
    (() => { try { const j = JSON.parse(text); return j.format && j.version && j.state; } catch { return false; } })());
  const imported = await storage.importSaveFile({ text: async () => text });
  check('I: 导入后回合与属性与导出前一致',
    imported.ok && imported.state.turn === state.turn
    && JSON.stringify(imported.state.player.attributes) === JSON.stringify(state.player.attributes),
    imported.ok ? '' : imported.reason);
  const bad = await storage.importSaveFile({ text: async () => '{"format":"other"}' });
  check('I: 导入损坏文件 → 失败且给出原因', bad.ok === false && !!bad.reason, String(bad.reason));
}

// ---------------------------------------------------------------------------
// J) 事件选择期间不锁面板：事件层保留，存档 / 关系 / 菜单可以叠在上面
//    （需求：选事件时仍能存档、点 HUD 面板，选完接着选）
// ---------------------------------------------------------------------------
{
  const ev = ((config.events && config.events.random) || [])[0];
  const s = JSON.parse(JSON.stringify(state));
  s.pendingEvent = { eventId: ev.id, options: (ev.options || []).map((o) => ({ id: o.id, label: o.label })) };
  s.pendingEvent.options = s.pendingEvent.options.length
    ? s.pendingEvent.options
    : [{ id: 'ok', label: '知道了' }];
  app.render(s, {});
  app.showEvent(s.pendingEvent);
  const evNodes = () => rootEl.querySelectorAll('.vn-event');
  check('J: 事件弹层出现', evNodes().length === 1, String(evNodes().length));

  const evNode = evNodes()[0];
  const stage = rootEl.querySelector('.vn-stage');
  check('J: 事件层挂在舞台内（HUD 才能压在它上面）', !!stage && evNode.parentNode === stage);

  // 打开关系面板：事件层不能被拆掉
  app.showRelations();
  check('J: 打开关系面板后事件层仍在', evNodes().length === 1, String(evNodes().length));
  const relPanel = rootEl.querySelector('.vn-modal-scrim');
  check('J: 关系面板挂在 rootEl 上（盖在事件层之上）',
    !!relPanel && relPanel.parentNode === rootEl
    && evNodes()[0].parentNode === stage
    && rootEl.children.indexOf(evNodes()[0]) === -1, String(relPanel && relPanel.className));

  // 关掉面板 → 回到事件，事件层还是同一个节点
  app.closeOverlay();
  check('J: 关闭面板后事件层原样保留', evNodes().length === 1 && evNodes()[0] === evNode);
  check('J: 关闭面板后舞台仍是事件态', !!stage && stage.classList.contains('is-event'));

  // 事件期间存档：面板照常打开，事件不丢
  app.showSlots('save', []);
  check('J: 事件期间能打开存档位面板', rootEl.querySelectorAll('.vn-slot').length >= 1
    || String(rootEl.textContent).includes('存档'), '没有存档位内容');
  check('J: 存档位面板打开时事件层仍在', evNodes().length === 1);
  app.closeOverlay();

  // 菜单抽屉同理
  app.openMenu();
  check('J: 事件期间能打开菜单抽屉', rootEl.querySelectorAll('.vn-menu-btn').length >= 3);
  check('J: 菜单打开时事件层仍在', evNodes().length === 1 && evNodes()[0] === evNode);
  app.closeOverlay();
  check('J: 关掉菜单后回到同一事件层', evNodes().length === 1 && evNodes()[0] === evNode);

  // 事件期间点 HUD 的 💾：直接存档，事件不关
  calls.length = 0;
  const saveBtn = rootEl.querySelector('.vn-icon--save');
  check('J: 事件期间 HUD 上有存档按钮', !!saveBtn);
  if (saveBtn) fire(saveBtn, 'click');
  check('J: 事件期间点存档 → 触发 onSave', calls.includes('save'), JSON.stringify(calls));
  check('J: 存档后事件层仍在（存档不打断选择）', evNodes().length === 1 && evNodes()[0] === evNode);

  // 事件层不能被 Esc / 点空白误关（关闭钩子为 null，且不可 dismiss）
  app.closeOverlay();
  check('J: 显式 closeOverlay 才关闭事件层', evNodes().length === 0, String(evNodes().length));
}

console.log(`\n总计 ${pass + failures.length} 项，PASS ${pass}，FAIL ${failures.length}`);
if (failures.length) console.error('失败用例: ' + failures.join(' | '));
process.exit(failures.length === 0 ? 0 : 1);
