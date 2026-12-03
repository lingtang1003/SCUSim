/**
 * 核心引擎（负责人 A）。编排 state / economy / academy / eventManager / ending。
 *
 * 所有函数就地修改传入的 state，并返回统一结果对象：
 *   成功 { ok:true, state?, data?, message? }
 *   失败 { ok:false, reason:string, data? }
 *
 * 除 newGame 外不新建 GameState；UI 绝不直接改 state。
 *
 * ── W1→W3 能力（见 docs/CONTRACT.md §2.4 / §4.5）──────────────
 *  - W1：三档加成、健康<3 行动白名单（D-03）、健康<5 学习惩罚（配置驱动）、
 *        待处理事件阻断（§11.1#9）、月初结算/负债/期末接线、结算后 clampAttrs。
 *  - W2：`drawTagCandidates`（随机刷 6）、`newGame` 应用标签修正、`buildViewModel`、
 *        事件队列（固定 > 负债 > 随机，同刻至多 1 个）。
 *  - W3：结局条件引擎（all/any/7 类）+ 主/副结局 + 优先级方向（D-02）。
 *  - B 的 v2 规则函数（settleMonthly/checkDebt/runFinalExam/gradePoint/checkWarning/
 *    rollEvent/buildPending）已合并，本文件直接调用；过渡适配层已删除。
 */

import { createGameState, clampAttrs, pushHistory, pushLog, isValidName } from './state.js';
import * as economy from './economy.js';
import * as academy from './academy.js';
import * as eventManager from '../events/eventManager.js';
import * as relation from './relation.js';
import * as storyline from './storyline.js';
import * as rhythm from './rhythm.js';
import { judgeEnding, evaluateEnding } from './ending.js';

const MAX_TURN_DEFAULT = 40;
const AP_DEFAULT = 4;
const MONTHS_PER_SEMESTER_DEFAULT = 5;
const HEALTH_RESTRICT_DEFAULT = 3;
/** 健康 < 阈值时仍可执行的行动（D-03：锻炼 + 休息） */
const LOW_HEALTH_ALLOWED = ['exercise', 'rest'];
const TAG_CANDIDATE_COUNT = 6;

const num = (v, fallback) => (Number.isFinite(Number(v)) ? Number(v) : fallback);

export const ENGINE_DEFAULTS = {
  MAX_TURN_DEFAULT,
  AP_DEFAULT,
  MONTHS_PER_SEMESTER_DEFAULT,
  HEALTH_RESTRICT_DEFAULT,
  TAG_CANDIDATE_COUNT,
};

function getBalance(config) {
  return (config && config.balance) || {};
}

function getActions(config) {
  const actions = (config && config.actions && Array.isArray(config.actions.list))
    ? config.actions.list
    : [];
  return actions;
}

function findAction(config, actionId) {
  return getActions(config).find((a) => a.id === actionId) || null;
}

function findEvent(config, eventId) {
  const events = (config && config.events) || {};
  const fixed = Array.isArray(events.fixed) ? events.fixed : [];
  const random = Array.isArray(events.random) ? events.random : [];
  return fixed.find((e) => e.id === eventId)
    || random.find((e) => e.id === eventId)
    || null;
}

/** 按 code 找固定事件（CLUB / THESIS / DEBT） */
function findFixedByCode(config, code) {
  const fixed = (config && config.events && Array.isArray(config.events.fixed))
    ? config.events.fixed
    : [];
  return fixed.find((e) => e && e.code === code) || null;
}

/**
 * RTM-4.5：毕业论文判定（学识 + 绩点）。
 * 由「毕业论文」事件结算后触发；若事件被跳过，则终局回合兜底判定一次。
 * @returns {{ok:boolean, score:number, level:string}|null}
 */
function judgeThesisOnce(state, config) {
  if (!state || !state.academics) return null;
  if (state.academics.thesis) return state.academics.thesis;
  if (typeof academy.judgeThesis !== 'function') return null;
  const r = academy.judgeThesis(state, config);
  pushLog(state, `毕业论文判定：${r.level}（综合 ${r.score}）`, config);
  pushHistory(state, { type: 'thesis', text: `毕业论文${r.level}（综合 ${r.score}）` }, config);
  return r;
}

// ═══════════════ 规则辅助 ═══════════════

/**
 * 三档加成（D-04）：取已命中的最高档对应加成。
 * 支持两种配置写法：
 *   threeTierBonus: { thresholds:[10,20], bonus:{ low:0, mid:1, high:2 }, tiers:['low','mid','high'] }
 *   threeTierBonus: { thresholds:[10,20], bonuses:[1,2] }
 * @param {number} value 行动前的属性值
 * @param {object} balance
 * @returns {number}
 */
function tierBonus(value, balance) {
  const t = (balance && (balance.threeTierBonus || balance.tierBonus)) || null;
  if (!t) return 0;
  const thresholds = Array.isArray(t.thresholds) ? t.thresholds : [];
  let hit = -1;
  for (let i = 0; i < thresholds.length; i += 1) {
    if (Number(value) >= Number(thresholds[i])) hit = i;
  }
  if (hit < 0) return 0;
  if (Array.isArray(t.bonuses)) return num(t.bonuses[hit], 0);
  if (t.bonus && typeof t.bonus === 'object') {
    const tiers = Array.isArray(t.tiers) && t.tiers.length
      ? t.tiers
      : ['low', 'mid', 'high'];
    const key = tiers[Math.min(hit + 1, tiers.length - 1)];
    return num(t.bonus[key], 0);
  }
  return 0;
}

/** 当前配置下的档位信息（供 buildViewModel / UI 提示） */
function tierInfo(balance) {
  const t = (balance && (balance.threeTierBonus || balance.tierBonus)) || null;
  if (!t || !Array.isArray(t.thresholds)) return null;
  const thresholds = t.thresholds.map((x) => Number(x));
  const tiers = Array.isArray(t.tiers) ? t.tiers : [];
  const bonuses = [];
  for (let i = 0; i < thresholds.length; i += 1) {
    if (Array.isArray(t.bonuses)) bonuses.push(num(t.bonuses[i], 0));
    else if (t.bonus && typeof t.bonus === 'object') {
      const key = tiers.length ? tiers[Math.min(i + 1, tiers.length - 1)] : ['low', 'mid', 'high'][Math.min(i + 1, 2)];
      bonuses.push(num(t.bonus[key], 0));
    } else bonuses.push(0);
  }
  return { thresholds, bonuses };
}

/** 三标签修正叠加（SRS 1.4：叠加后属性不得低于 0） */
function applyTagModifiers(state, config) {
  const list = (config && config.tags && Array.isArray(config.tags.list))
    ? config.tags.list
    : [];
  const attrs = state.player.attributes;
  const mods = {};
  for (const id of state.player.tags || []) {
    const tag = list.find((t) => t.id === id);
    if (!tag || !tag.modifiers) continue;
    const m = (tag.modifiers.attributes && typeof tag.modifiers.attributes === 'object')
      ? tag.modifiers.attributes
      : tag.modifiers;
    for (const key of Object.keys(m)) {
      if (!Object.prototype.hasOwnProperty.call(attrs, key)) continue;
      const d = Number(m[key]);
      if (Number.isFinite(d)) mods[key] = (mods[key] || 0) + d;
    }
  }
  for (const key of Object.keys(mods)) attrs[key] += mods[key];
  // 叠加后不得低于 0（money 允许为负）
  for (const key of Object.keys(attrs)) {
    if (key !== 'money' && attrs[key] < 0) attrs[key] = 0;
  }
  return mods;
}

/** 健康 < healthStudyPenaltyBelow 时学习不增长（并有概率倒扣），D-03。 */
function applyStudyPenalty(state, action, config, rng, healthBefore) {
  const balance = getBalance(config);
  const penalty = balance.studyPenalty;
  if (!penalty || action.id !== 'study') return;
  if (healthBefore >= num(balance.healthStudyPenaltyBelow, 5)) return;
  const attrs = state.player.attributes;
  const gain = Number(action.effects && action.effects.attributes && action.effects.attributes.knowledge) || 0;
  if (gain > 0) attrs.knowledge -= gain;
  const dropChance = num(penalty.dropChance, 0);
  if (dropChance > 0 && rng && typeof rng.chance === 'function' && rng.chance(dropChance)) {
    attrs.knowledge -= num(penalty.dropAmount, 1);
  }
}

/** 期末考试（4 门 + 绩点 + 警告 + 学习计数重置）：返回给 UI 的 settlement。 */
function finishExam(state, config, rng, semester) {
  const exam = (typeof academy.runFinalExam === 'function')
    ? academy.runFinalExam(state, config, rng)
    : { ok: false, subjects: [], semesterGpa: 0, totalGpa: 0, failedThisSemester: 0 };
  if (typeof academy.checkWarning === 'function') academy.checkWarning(state, config);
  if (state.academics.studyActions > 0) {
    state.academics.studyActionsBySemester = Number(state.academics.studyActions) || 0;
  }
  state.academics.studyActions = 0;
  const settlement = {
    semester,
    turn: state.turn,
    subjects: (exam && exam.subjects) || [],
    semesterGpa: exam && exam.semesterGpa != null ? exam.semesterGpa : null,
    totalGpa: state.academics.totalGpa,
    failedCourses: state.academics.failedCourses,
    failedThisSemester: (exam && exam.failedThisSemester) || 0,
    warning: !!state.academics.warning,
  };
  pushLog(state, `学期 ${semester} 结算：总绩点 ${state.academics.totalGpa}，累计挂科 ${state.academics.failedCourses} 门`, config);
  pushHistory(state, { type: 'exam', text: `学期 ${semester} 期末：绩点 ${state.academics.totalGpa}` }, config);
  return settlement;
}

/** 组装待处理事件（B 的 buildPending 会带上 enabled/reason）。 */
function buildPendingEvent(ev, state, config) {
  const pending = (typeof eventManager.buildPending === 'function')
    ? eventManager.buildPending(ev, state, config)
    : { eventId: ev.id, options: (ev.options || []).map((o) => ({ id: o.id, label: o.label })), resolved: false };
  if (!Array.isArray(pending.options)) pending.options = [];
  pending.createdTurn = state.turn;
  return pending;
}

/** 进入某回合：固定事件 > 负债事件 > 剧情线 > 随机事件，同刻至多一个 pendingEvent（D-10）。 */
function enterTurn(state, config, rng, priorityEventId) {
  if (state.pendingEvent && state.pendingEvent.eventId) return;
  const fixedIds = (typeof eventManager.checkFixedEvents === 'function')
    ? eventManager.checkFixedEvents(state, config, priorityEventId ? { skipStoryline: true } : {})
    : [];
  let eventId = (Array.isArray(fixedIds) && fixedIds[0]) || priorityEventId || null;
  // 负债事件只有在真正胜出并成功弹出后才记账；被固定事件抢先时不消耗冷却
  const debtWon = !!priorityEventId
    && !(Array.isArray(fixedIds) && fixedIds.length > 0)
    && eventId === priorityEventId;
  let forcedLine = null;
  if (!eventId && typeof eventManager.dueStorylineEvent === 'function') {
    const due = eventManager.dueStorylineEvent(state, config, rng);
    if (due && due.eventId) {
      eventId = due.eventId;
      forcedLine = due.lineId;
    }
  }
  if (!eventId) {
    const roll = (typeof eventManager.rollEvent === 'function')
      ? eventManager.rollEvent(state, config, rng)
      : { eventId: null };
    eventId = (roll && roll.eventId) || null;
  }
  if (!eventId) return;
  const ev = findEvent(config, eventId);
  if (!ev) {
    if (forcedLine) storyline.markBroken(state, forcedLine, config);
    return;
  }
  // 剧情线事件写明了地点：把玩家带过去，避免「人在宿舍、剧情在图书馆」的错位（只对强制剧情线生效）
  if ((forcedLine || ev.storylineOnly) && Array.isArray(ev.place) && ev.place.length && state.player) {
    const locs = (config.locations && Array.isArray(config.locations.list)) ? config.locations.list : [];
    const lastMove = Array.isArray(state.history)
      ? [...state.history].reverse().find((x) => x && x.type === 'move' && x.location)
      : null;
    const hereId = state.player.location || (lastMove && lastMove.location) || null;
    const here = locs.find((l) => l.id === hereId) || null;
    const target = (hereId && ev.place.includes(hereId))
      ? hereId
      : (ev.place.find((id) => {
        const l = locs.find((x) => x.id === id);
        return !!(l && here && l.campus && here.campus && l.campus === here.campus);
      }) || ev.place[0]);
    const targetLoc = locs.find((l) => l.id === target);
    if (target && target !== state.player.location) {
      state.player.location = target;
      pushHistory(state, {
        type: 'move',
        location: target,
        text: `剧情把你带到了${targetLoc ? targetLoc.name : target}`,
      }, config);
    }
  }
  // 防卡：一个选项都点不了的事件不弹（剧情线步骤则直接判定中断，避免每回合重复派发）
  const available = (typeof eventManager.availableOptions === 'function')
    ? eventManager.availableOptions(ev, state, config)
    : [];
  if (Array.isArray(available) && available.length && !available.some((a) => a.enabled)) {
    pushLog(state, `事件「${ev.name || ev.id}」没有可用的选项，跳过`, config);
    if (forcedLine) storyline.markBroken(state, forcedLine, config);
    return;
  }
  state.pendingEvent = buildPendingEvent(ev, state, config);
  if (debtWon && typeof economy.markDebtTriggered === 'function') {
    economy.markDebtTriggered(state);
  }
  // 事件带角色 → 标记已遇见（关系面板从剪影变成彩色）
  if (ev.charId) relation.markMet(state, ev.charId, config);
  pushLog(state, `触发事件：${ev.name || ev.id}`, config);
  pushHistory(state, { type: 'event', eventId: ev.id, text: `触发事件：${ev.name || ev.id}` }, config);
}

/**
 * 随机抽取 6 个候选标签（W2）。同一 rng 状态 → 同一批，保证可复现。
 * @param {object} config
 * @param {object} rng
 * @param {number} [count]
 * @returns {string[]}
 */
export function drawTagCandidates(config, rng, count = TAG_CANDIDATE_COUNT) {
  const pool = ((config && config.tags && Array.isArray(config.tags.list))
    ? config.tags.list
    : []).map((t) => t.id);
  const n = Math.max(0, Math.min(count, pool.length));
  for (let i = pool.length - 1; i > 0; i -= 1) {
    const j = rng.int(0, i);
    const tmp = pool[i];
    pool[i] = pool[j];
    pool[j] = tmp;
  }
  return pool.slice(0, n);
}

/**
 * 给表现层的只读视图（W2）。UI 仍只读 state；这里把可用性/档位/flags 一次性算好。
 * @param {object} state
 * @param {object} config
 * @returns {object}
 */
export function buildViewModel(state, config) {
  const balance = getBalance(config);
  // 旧存档没有 relations/storylines：读取视图前幂等补全（不改变已有数据）
  relation.ensureRelations(state, config);
  storyline.ensureStorylines(state, config);
  const availability = {};
  const actions = getActions(config).map((a) => {
    const av = actionAvailability(state, a.id, config);
    availability[a.id] = av.ok ? { ok: true } : { ok: false, reason: av.reason };
    return {
      id: a.id,
      name: a.name || a.id,
      cost: a.cost ?? 0,
      enabled: av.ok,
      reason: av.reason || '',
    };
  });
  return {
    availability,
    actions,
    tierInfo: tierInfo(balance),
    flags: Object.assign({}, (state.player && state.player.flags) || {}),
    monthly: null,
    debtThreshold: num(balance.debtThreshold, -3000),
    seed: state.seed,
    relations: relation.listRelations(state, config),
    line: storyline.activeLineSummary(state, config),
  };
}

/**
 * 新建一局游戏。
 * @param {object} options { name, gender, collegeId, attributes, tags, appearance?, seed? }
 * @param {object} config loadConfig 的结果
 * @param {object} rng createRng(seed)
 * @returns {{ ok: boolean, state?: object, message?: string, reason?: string }}
 */
export function newGame(options, config, rng) {
  if (!options || typeof options !== 'object') return { ok: false, reason: 'options' };
  const balance = getBalance(config);

  // D-17：姓名只允许汉字/英文字母（1–12 字），数字与符号一律拒绝
  if (!isValidName(options.name)) return { ok: false, reason: 'name' };

  // 属性四项之和严格 === attributePointTotal（默认 20）
  const attrs = options.attributes || {};
  const sum = (Number(attrs.knowledge) || 0)
    + (Number(attrs.social) || 0)
    + (Number(attrs.health) || 0)
    + (Number(attrs.money) || 0);
  const expectedTotal = Number.isFinite(balance.attributePointTotal)
    ? balance.attributePointTotal
    : 20;
  if (sum !== expectedTotal) return { ok: false, reason: 'attributes' };

  // 学院必须存在
  if (!options.collegeId) return { ok: false, reason: 'collegeId' };
  const colleges = (config && config.colleges && Array.isArray(config.colleges.list))
    ? config.colleges.list
    : [];
  if (!colleges.some((c) => c.id === options.collegeId)) {
    return { ok: false, reason: 'collegeId' };
  }

  // 标签严格 3 个且都存在
  if (!Array.isArray(options.tags) || options.tags.length !== 3) {
    return { ok: false, reason: 'tags' };
  }
  const tagIds = new Set(
    (config && config.tags && Array.isArray(config.tags.list))
      ? config.tags.list.map((t) => t.id)
      : []
  );
  for (const t of options.tags) {
    if (!tagIds.has(t)) return { ok: false, reason: 'tags' };
  }

  const state = createGameState(options);
  // 开局先让玩家在地图上选地点
  state.player.location = null;

  // D-01：把「金钱点数」按 walletPerMoneyPoint 兑换为初始资金；配置缺席则保持点数语义
  const perPoint = num(balance.walletPerMoneyPoint, 0);

  // W2：应用三标签修正（叠加、下限 0）
  const tagMods = applyTagModifiers(state, config);
  if (Object.keys(tagMods).length) {
    pushHistory(state, { type: 'tags', text: '标签修正', modifiers: tagMods }, config);
  }

  if (perPoint > 0) {
    state.player.attributes.money = (Number(options.attributes.money) || 0) * perPoint;
    pushHistory(state, { type: 'wallet', text: `初始资金 ${state.player.attributes.money}` }, config);
  }

  state.seed = Number.isFinite(options.seed) ? options.seed : rng.getState();
  clampAttrs(state, config);

  // v2.1：初始化角色好感与剧情线（缺配置时各自为空操作）
  relation.initRelations(state, config);
  storyline.initStorylines(state, config);
  // 每周固定规则：从第 1 回合开始记「吃饭 / 涨属性」的时钟
  if (typeof rhythm.ensureWeekly === 'function') rhythm.ensureWeekly(state, config);
  // 相识圈候选：开局先记 3 个眼熟的人，迎新晚会选完主角后再收口成「主角 + 2 位」
  const sideCast = eventManager.assignSideCast(state, config, state.seed);
  if (sideCast && sideCast.length) {
    const names = sideCast.map((id) => {
      const c = relation.findCharacter(config, id);
      return c ? c.name : id;
    });
    pushHistory(state, { type: 'side_cast', text: `同届常碰到的人：${names.join('、')}（晚会之后才定下谁真正常联系）`, ids: sideCast }, config);
  }

  pushHistory(state, {
    type: 'creation',
    text: `角色创建：${state.player.name} · ${state.player.collegeId}`,
  }, config);
  pushLog(state, `角色创建成功：${state.player.name}`, config);

  enterTurn(state, config, rng); // 回合 1 的固定/随机事件（社团招新）
  state.rngState = rng.getState();
  return { ok: true, state, message: '新游戏已创建' };
}

/**
 * 判断某行动当前是否可用（不修改 state）。
 * 顺序：存在性 → 行动点 → 健康白名单（D-03）→ 行动自身健康要求。
 * @returns {{ ok: boolean, reason?: string }}
 */
// ═══════════════ 地点（config/locations.json）═══════════════

function getLocations(config) {
  const list = (config && config.locations && Array.isArray(config.locations.list))
    ? config.locations.list
    : [];
  return list;
}

/** 当前地点对象（缺配置时返回 null）。 */
export function currentLocation(state, config) {
  const id = (state && state.player && state.player.location) || '';
  const list = getLocations(config);
  if (!id) return null;                       // 还没选地点：停在地图界面
  return list.find((l) => l.id === id) || list.find((l) => l.id === 'dorm') || null;
}

/** 地点是否可进入：健康达到 requiresHealth 即可。 */
export function canEnterLocation(state, locationId, config) {
  const list = getLocations(config);
  const loc = list.find((l) => l.id === locationId);
  if (!loc) return { ok: false, reason: 'unknown_location' };
  const health = Number(state && state.player && state.player.attributes
    ? state.player.attributes.health : 0) || 0;
  const need = num(loc.requiresHealth, 0);
  if (health < need) return { ok: false, reason: 'health', need, health };
  return { ok: true, location: loc };
}

/**
 * 移动到一个地点（不消耗行动点）。
 * @returns {{ok:boolean, reason?:string, location?:object}}
 */
export function moveToLocation(state, locationId, config) {
  if (!state || !state.player) return { ok: false, reason: 'state' };
  const check = canEnterLocation(state, locationId, config);
  if (!check.ok) return check;
  state.player.location = locationId;
  pushHistory(state, { type: 'move', location: locationId, text: '前往' + (check.location.name || locationId) }, config);
  return { ok: true, location: check.location };
}

/** 当前地点可做的行动 id 列表（没有配置时返回 null 表示“不限制”）。 */
export function availableActivities(state, config) {
  const loc = currentLocation(state, config);
  if (!loc) return [];                       // 还在地图上：哪也去不了
  if (!Array.isArray(loc.activities)) return null;
  return loc.activities.slice();
}

export function actionAvailability(state, actionId, config) {
  const action = findAction(config, actionId);
  if (!action) return { ok: false, reason: 'unknown_action' };
  // 钱包为负：只能做允许的行动（默认兼职 / 休息），其余锁死
  const broke = (typeof rhythm.brokeCheck === 'function') ? rhythm.brokeCheck(state, actionId, config) : null;
  if (broke && broke.blocked) return { ok: false, reason: 'broke' };
  // 健康归零：只能做「能加健康」的活动（默认休息 / 吃饭这类）
  if (typeof rhythm.blockedByZeroHealth === 'function'
    && rhythm.blockedByZeroHealth(state, action, config)) {
    return { ok: false, reason: 'zero_health' };
  }
  if (state.actionPoints < (action.cost ?? 0)) return { ok: false, reason: 'AP' };

  const activities = availableActivities(state, config);
  if (activities && activities.indexOf(action.id) < 0) {
    return { ok: false, reason: 'not_here' };
  }

  const health = Number(state.player.attributes.health) || 0;
  const restrict = num(getBalance(config).healthRestrictThreshold, HEALTH_RESTRICT_DEFAULT);
  // 低健康时只允许「能加健康」的活动（休息 / 吃饭 / 锻炼都算），而不是写死的白名单
  const heals = Number(action.effects && action.effects.attributes && action.effects.attributes.health) > 0;
  if (health < restrict && LOW_HEALTH_ALLOWED.indexOf(action.id) < 0 && !heals) {
    return { ok: false, reason: 'health' };
  }
  if (health < (action.requiresHealth ?? 0)) return { ok: false, reason: 'health' };
  return { ok: true };
}

/**
 * 执行一个行动（就地改 state：扣 AP、应用 effects + 三档加成 + 低健康惩罚）。
 * @returns {{ ok: boolean, state: object, message?: string, reason?: string }}
 */
export function doAction(state, actionId, config, rng) {
  const avail = actionAvailability(state, actionId, config);
  if (!avail.ok) {
    return { ok: false, state, reason: avail.reason, message: `无法执行「${actionId}」：${avail.reason}` };
  }
  // 设计 §11.1#9：存在待处理事件时必须先结算事件
  if (state.pendingEvent && state.pendingEvent.eventId) {
    return { ok: false, state, reason: 'pending_event', message: '请先处理当前事件' };
  }

  const action = findAction(config, actionId);
  const attrs = state.player.attributes;
  const healthBefore = Number(attrs.health) || 0;
  const mainAttr = action.mainAttr;
  const mainBefore = mainAttr ? Number(attrs[mainAttr]) || 0 : 0;
  // 每周固定规则：结算前的属性快照（用于判断这周涨了哪些属性）
  const attrsBefore = {
    knowledge: Number(attrs.knowledge) || 0,
    social: Number(attrs.social) || 0,
    health: Number(attrs.health) || 0,
  };

  state.actionPoints -= (action.cost ?? 0);

  // B 的规则入口：应用 effects（含 money/flags/club）并记录 log/history
  if (typeof economy.applyActionEconomy === 'function') {
    economy.applyActionEconomy(state, action, config, rng);
  }

  // D-04：三档加成只作用于 mainAttr，按行动前属性值判档
  if (mainAttr && typeof attrs[mainAttr] === 'number') {
    const bonus = tierBonus(mainBefore, getBalance(config));
    if (bonus > 0) attrs[mainAttr] += bonus;
  }
  // D-03：低健康学习惩罚
  applyStudyPenalty(state, action, config, rng, healthBefore);

  if (actionId === 'study') state.academics.studyActions = (Number(state.academics.studyActions) || 0) + 1;

  // D-18：标记本回合做过「学识 / 健康」类行动，advance 时据此重置连续空窗计数
  const idleCfg = getBalance(config).idleDecay;
  if (idleCfg) {
    if (!state.__turnFlags || typeof state.__turnFlags !== 'object') state.__turnFlags = {};
    if (idleCfg.knowledge && Array.isArray(idleCfg.knowledge.actions)
      && idleCfg.knowledge.actions.indexOf(actionId) >= 0) {
      state.__turnFlags.knowledge = true;
    }
    if (idleCfg.health && Array.isArray(idleCfg.health.actions)
      && idleCfg.health.actions.indexOf(actionId) >= 0) {
      state.__turnFlags.health = true;
    }
  }

  clampAttrs(state, config);
  // 每周固定规则：这一周吃过饭了吗 / 哪些属性涨了（供 advance 时结算）
  if (typeof rhythm.markEat === 'function') rhythm.markEat(state, actionId, config);
  if (typeof rhythm.markGains === 'function') rhythm.markGains(state, attrsBefore, config);
  pushLog(state, `行动：${action.name || actionId}`, config);
  pushHistory(state, { type: 'action', actionId, text: `行动：${action.name || actionId}` }, config);
  state.rngState = rng.getState();
  return { ok: true, state, message: `执行了「${action.name || actionId}」` };
}

/**
 * D-18：连续 N 周没有对应行动 → 扣属性（配置见 balance.idleDecay）。
 * - knowledge：本周没有任何 `knowledge.actions`（默认 study）→ 计数 +1
 * - health：本周没有任何 `health.actions`（默认 exercise/rest）→ 计数 +1
 * - 计数每到 `everyTurns` 的整数倍扣一次 amount，属性下限 0
 * - `resetPerYear` 为真时，每学年（monthsPerSemester×2 回合）重新计数
 */
function applyIdleDecay(state, config) {
  const balance = getBalance(config);
  const cfg = balance.idleDecay;
  if (!cfg) return;
  if (!state.player.idle || typeof state.player.idle !== 'object') {
    state.player.idle = { knowledge: 0, health: 0 };
  }
  const monthsPerSemester = num(balance.monthsPerSemester, MONTHS_PER_SEMESTER_DEFAULT);
  const monthsPerYear = monthsPerSemester * 2;
  const year = Math.max(1, Math.ceil(state.turn / monthsPerYear));
  if (cfg.resetPerYear && state.player.idleYear !== year) {
    state.player.idleYear = year;
    state.player.idle = { knowledge: 0, health: 0 };
  }
  const flags = (state.__turnFlags && typeof state.__turnFlags === 'object') ? state.__turnFlags : {};
  const every = Math.max(1, num(cfg.everyTurns, 4));
  const LABEL = { knowledge: '学识', health: '健康' };
  const WHY = { knowledge: '学习', health: '锻炼/休息' };
  for (const attr of ['knowledge', 'health']) {
    const rule = cfg[attr];
    if (!rule) continue;
    const amount = num(rule.amount, 0);
    if (amount <= 0) continue;
    if (flags[attr]) {
      state.player.idle[attr] = 0;
      continue;
    }
    const n = (Number(state.player.idle[attr]) || 0) + 1;
    state.player.idle[attr] = n;
    if (n % every !== 0) continue;
    const attrs = state.player.attributes;
    const before = Number(attrs[attr]) || 0;
    const after = Math.max(0, before - amount);
    attrs[attr] = after;
    const applied = before - after;
    pushLog(state, `连续 ${every} 周没有${WHY[attr]}：${LABEL[attr]} −${applied}`, config);
    pushHistory(state, {
      type: 'decay',
      attribute: attr,
      delta: -applied,
      text: `${LABEL[attr]} −${applied}（连续 ${every} 周未安排${WHY[attr]}）`,
    }, config);
  }
  state.__turnFlags = {};
}

/**
 * 推进一个回合（就地改 state）。
 * 顺序（D-10）：回合+1/AP 重置 → 月初结算 → 连续空窗扣减 → 负债判定 → 期末成绩/绩点/警告 →
 *              学期学习计数重置 → 固定/负债/随机事件 → 终局结局判定。
 * @returns {{ ok, state, monthly?, settlement?, pendingEvent?, endingId?, endingSubs?, message?, reason? }}
 */
export function advance(state, config, rng) {
  if (state.endingId) return { ok: false, reason: 'ended', state };
  const balance = getBalance(config);
  const maxTurn = num(balance.turns, MAX_TURN_DEFAULT);
  const apPerTurn = num(balance.actionPointsPerTurn, AP_DEFAULT);
  const monthsPerSemester = num(balance.monthsPerSemester, MONTHS_PER_SEMESTER_DEFAULT);
  const examTurns = Array.isArray(balance.examTurns) ? balance.examTurns : [];

  // 进入新回合
  state.turn += 1;
  state.actionPoints = apPerTurn;
  // 新回合先回到校园地图，由玩家重新选地点
  if (state.player) state.player.location = null;

  // 月初收支结算（SRS 3.3.1）
  const monthly = (typeof economy.settleMonthly === 'function')
    ? economy.settleMonthly(state, config)
    : { ok: true, income: 0, expense: 0, net: 0 };
  if (monthly && Number(monthly.net) !== 0) {
    pushLog(state, `月度收支：+${monthly.income} / −${monthly.expense}（净 ${monthly.net > 0 ? '+' : ''}${monthly.net}）`, config);
  }

  // D-18：连续空窗扣减（学识 / 健康）—— 默认配置已交给 weeklyRules.neglect，配置缺失时不生效
  applyIdleDecay(state, config);

  // 每周固定规则：这一周没吃饭扣健康 / 固定开销 / 每 N 周发生活费 / 连续 N 周没涨的属性掉点
  const weekly = (typeof rhythm.applyWeeklyRules === 'function')
    ? rhythm.applyWeeklyRules(state, config, state.turn - 1)
    : { notices: [] };
  for (const n of (weekly.notices || [])) {
    pushLog(state, `每周结算：${n.text}`, config);
    pushHistory(state, { type: 'weekly', kind: n.type, text: n.text }, config);
  }

  // 社交太低：已遇见角色好感 −20（掉线触发一次，配置见 balance.socialRules）
  const socialRes = (typeof rhythm.applySocialRules === 'function')
    ? rhythm.applySocialRules(state, config)
    : { notices: [] };
  for (const n of (socialRes.notices || [])) {
    weekly.notices.push(n);
    pushLog(state, `社交：${n.text}`, config);
    pushHistory(state, { type: 'social', text: n.text }, config);
  }

  // 学识归零 = 退学：本局直接结束，不再往下跑事件 / 考试
  const dropout = (typeof rhythm.checkDropout === 'function')
    ? rhythm.checkDropout(state, config)
    : { ended: false };
  if (dropout.ended) {
    const id = dropout.endingId || 'ending_expelled';
    // 给结局判定留痕：endings.json 里 ending_expelled 的条件就是读这个 flag
    if (!state.player.flags) state.player.flags = {};
    state.player.flags.expelled = 'true';
    if (dropout.message) {
      pushLog(state, `退学：${dropout.message}`, config);
      pushHistory(state, { type: 'dropout', text: dropout.message }, config);
    }
    clampAttrs(state, config);
    state.rngState = rng.getState();
    return {
      ok: true,
      state,
      monthly,
      weekly,
      settlement: null,
      pendingEvent: null,
      endingId: id,
      endingSubs: [],
      brokenLines: [],
      notices: (weekly && weekly.notices) || [],
      message: `学识归零，退学：${id}`,
    };
  }

  // v2.1：好感跌破底线 → 剧情线中断（本局错过这条线）
  const brokenLines = storyline.checkBreak(state, config);
  for (const id of brokenLines) {
    pushLog(state, `剧情线中断：${id}`, config);
    pushHistory(state, { type: 'storyline', lineId: id, text: `剧情线中断：${id}` }, config);
  }

  const semester = Math.ceil(state.turn / monthsPerSemester);

  // 负债判定（SRS 3.3.3）：触发则作为本回合优先事件
  const debt = (typeof economy.checkDebt === 'function')
    ? economy.checkDebt(state, config)
    : { triggered: false, eventId: null };
  if (debt && debt.triggered) {
    pushHistory(state, { type: 'debt', text: `负债触发：金钱 ${state.player.attributes.money}` }, config);
  }

  // 上一回合遗留的待考（UI 未结算事件就推进）：先补算，避免成绩被吞
  let settlement = null;
  if (state.academics.pendingExam && state.academics.pendingExam.turn < state.turn) {
    const stale = state.academics.pendingExam;
    settlement = finishExam(state, config, rng, stale.semester);
    delete state.academics.pendingExam;
  }

  // 事件（固定 > 负债 > 随机）；终局回合不再触发事件
  const isFinalTurn = state.turn >= maxTurn;
  if (isFinalTurn) {
    state.pendingEvent = null;
  } else {
    enterTurn(state, config, rng, debt && debt.triggered ? debt.eventId : null);
  }

  // 学期考试：先弹「期末考试周」事件（全力复习 / 佛系应考），成绩延后到事件结算后
  const isExamTurn = examTurns.indexOf(state.turn) >= 0;
  if (isExamTurn) {
    if (!isFinalTurn && state.pendingEvent && state.pendingEvent.eventId) {
      state.academics.pendingExam = { semester, turn: state.turn };
      pushLog(state, `学期 ${semester} 期末考试周：先做复习安排`, config);
    } else {
      settlement = finishExam(state, config, rng, semester);
    }
  }

  // 终局：主结局 + 副结局（SRS 6.1）
  let endingId = null;
  let endingSubs = [];
  if (isFinalTurn) {
    if (state.academics.pendingExam) delete state.academics.pendingExam;
    // RTM-4.5 兜底：若论文事件被跳过（旧存档/异常路径），毕业前必须判定一次
    judgeThesisOnce(state, config);
    const judged = judgeEnding(state, config);
    endingId = judged.main;
    endingSubs = judged.subs || [];
    state.endingId = endingId;
    pushHistory(state, { type: 'ending', text: `结局：${endingId || '无'}` }, config);
  }

  clampAttrs(state, config);
  state.rngState = rng.getState();
  return {
    ok: true,
    state,
    monthly,
    weekly,
    settlement,
    pendingEvent: state.pendingEvent,
    endingId,
    endingSubs,
    brokenLines,
    notices: (weekly && weekly.notices) || [],
    message: `推进至第 ${state.turn} 回合（学期 ${semester}）`,
  };
}

/**
 * 结算当前待处理事件的一个选项（就地改 state）。
 * @returns {{ ok: boolean, state: object, result?: object, message?: string, reason?: string }}
 */
export function resolvePendingEvent(state, choiceId, config, rng) {
  if (!state.pendingEvent || !state.pendingEvent.eventId) {
    return { ok: false, state, reason: 'no_pending' };
  }
  const eventId = state.pendingEvent.eventId;
  if (typeof eventManager.resolveEvent !== 'function') {
    return { ok: false, state, reason: 'event_manager_unavailable' };
  }
  const attrsPre = {
    knowledge: Number(state.player.attributes.knowledge) || 0,
    social: Number(state.player.attributes.social) || 0,
    health: Number(state.player.attributes.health) || 0,
  };
  const res = eventManager.resolveEvent(state, eventId, choiceId, config, rng);
  if (!res.ok) {
    return { ok: false, state, reason: res.reason, message: res.message };
  }
  state.pendingEvent = null;
  clampAttrs(state, config);
  // 事件也会涨属性：算进「这周涨了什么」，避免被当成荒废
  if (typeof rhythm.markGains === 'function') rhythm.markGains(state, attrsPre, config);

  // 迎新晚会选完主角：相识圈收口为「主角 + 2 位」，一局最多只跟 3 个 NPC 有交集
  if (eventId === 'ev_fixed_welcome' && typeof eventManager.finalizeSideCast === 'function') {
    const ids = (config.characters && Array.isArray(config.characters.list))
      ? config.characters.list.filter((c) => c && c.id && c.lineId).map((c) => c.id)
      : [];
    const routeId = ids.find((id) => state.player.flags && state.player.flags[`route_${id}`]) || null;
    const kept = eventManager.finalizeSideCast(state, config, routeId);
    if (routeId && state.player.flags) delete state.player.flags[`side_${routeId}`];
    if (kept.length) {
      const names = kept.map((id) => {
        const c = relation.findCharacter(config, id);
        return c ? c.name : id;
      });
      pushHistory(state, {
        type: 'side_cast',
        text: `这一届真正说得上话的人：${names.join('、')}（加上晚会选的那位，一局最多三位）`,
        ids: kept,
      }, config);
    }
  }

  // v2.1：推进剧情线（选择的 next 分支 / 步进 / 收束），并同步恋爱状态
  const line = storyline.onEventResolved(state, eventId, choiceId, config);
  if (line) {
    pushHistory(state, {
      type: 'storyline',
      lineId: line.lineId,
      status: line.status,
      text: line.finished
        ? `剧情线「${line.lineId}」${line.status === 'done' ? '走完了' : '中断了'}`
        : `剧情线「${line.lineId}」推进到第 ${line.stepIndex + 2} 步`,
    }, config);
  }
  relation.syncRomance(state, config);
  const brokenLines = storyline.checkBreak(state, config);

  pushHistory(state, { type: 'choice', eventId, text: res.message || `事件选择：${choiceId}` }, config);

  // 期末考试周事件已结算：此刻再算成绩，让「全力复习 / 佛系应考」真正影响本学期结果
  let settlement = null;
  const pendingExam = state.academics && state.academics.pendingExam;
  if (pendingExam && pendingExam.turn === state.turn) {
    settlement = finishExam(state, config, rng, pendingExam.semester);
    delete state.academics.pendingExam;
    clampAttrs(state, config);
  }

  // RTM-4.5：毕业论文事件结算后做「学识 + 绩点」判定
  let thesis = null;
  const thesisEvent = findFixedByCode(config, 'THESIS');
  if (thesisEvent && thesisEvent.id === eventId) {
    thesis = judgeThesisOnce(state, config);
  }

  state.rngState = rng.getState();
  return {
    ok: true, state, result: res.result, message: res.message,
    settlement, thesis, line, brokenLines, endingId: null, endingSubs: [],
  };
}

/**
 * 按优先级判定当前应命中结局（不修改 state）。
 * @returns {{ ok: boolean, endingId: string|null, subEndings: string[] }}
 */
export function getEnding(state, config) {
  const judged = judgeEnding(state, config);
  return { ok: true, endingId: judged.main, subEndings: judged.subs };
}

export { evaluateEnding };
