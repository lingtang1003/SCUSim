/**
 * 每周固定规则（B · 纯函数，被 engine 调用；不碰 DOM / 存储 / 原生随机）。
 *
 * 四条规则全部由 config/balance.json 的 `weeklyRules` 驱动：
 *  1. eat       —— 这一周必须吃一次饭（食堂 / 商业街），否则扣健康（默认 −15）；
 *  2. allowance —— 每 N 周固定发一笔生活费（默认每 2 周 +80）；
 *  3. broke     —— 金钱为负时只能做允许的行动（默认兼职 / 休息），其余全部锁死；
 *  4. neglect   —— 某个属性连着 N 周都没涨过，就掉一截（默认 2 周 −10），掉完重新计数。
 *
 * 状态挂在 `state.player.weekly`：
 *   { lastEatTurn, gainedTurn: { 属性: 回合 }, miss: { 属性: 连续几周没涨 } }
 * 老存档没有这个字段时懒初始化，不破坏兼容。
 */

const DEFAULT_ATTRS = ['knowledge', 'social', 'health'];
const LABELS = { knowledge: '学识', social: '社交', health: '健康', money: '金钱' };

import * as relation from './relation.js';

function getRules(config) {
  const b = (config && config.balance) || {};
  const r = b.weeklyRules;
  return (r && typeof r === 'object') ? r : null;
}

function num(v, fallback) {
  return Number.isFinite(Number(v)) ? Number(v) : fallback;
}

function trackedAttrs(config) {
  const rules = getRules(config);
  const list = rules && rules.neglect && Array.isArray(rules.neglect.attributes)
    ? rules.neglect.attributes
    : null;
  return (list && list.length) ? list : DEFAULT_ATTRS;
}

/** 取/建每周追踪状态（就地改 state）。 */
export function ensureWeekly(state, config) {
  if (!state || !state.player) return null;
  if (!state.player.weekly || typeof state.player.weekly !== 'object') {
    state.player.weekly = { lastEatTurn: 0, gainedTurn: {}, miss: {} };
  }
  const w = state.player.weekly;
  if (!Number.isFinite(Number(w.lastEatTurn))) w.lastEatTurn = 0;
  if (!w.gainedTurn || typeof w.gainedTurn !== 'object') w.gainedTurn = {};
  if (!w.miss || typeof w.miss !== 'object') w.miss = {};
  for (const k of trackedAttrs(config)) {
    if (!Number.isFinite(Number(w.gainedTurn[k]))) w.gainedTurn[k] = -1;
    if (!Number.isFinite(Number(w.miss[k]))) w.miss[k] = 0;
  }
  return w;
}

/**
 * 记录"这一周吃过饭了"。满足任一条件即算：
 *  - 执行的行动在 `weeklyRules.eat.actions` 里（默认 eat）；
 *  - 当前地点在 `weeklyRules.eat.locations` 里（默认两个食堂 + 商业街）。
 * @param {object} state
 * @param {string} actionId
 * @param {object} config
 */
export function markEat(state, actionId, config) {
  const rules = getRules(config);
  if (!rules || !rules.eat) return;
  const w = ensureWeekly(state, config);
  if (!w) return;
  const eat = rules.eat;
  const actions = Array.isArray(eat.actions) ? eat.actions : [];
  const locations = Array.isArray(eat.locations) ? eat.locations : [];
  const loc = state.player && state.player.location;
  if (actions.indexOf(actionId) >= 0 || (loc && locations.indexOf(loc) >= 0)) {
    w.lastEatTurn = Number(state.turn) || 1;
  }
}

/**
 * 记录"这一周涨过哪些属性"：before 是行动/事件结算前的属性快照。
 * @param {object} state
 * @param {object} before { knowledge, social, health, money }
 * @param {object} config
 */
export function markGains(state, before, config) {
  const rules = getRules(config);
  if (!rules || !rules.neglect) return;
  const w = ensureWeekly(state, config);
  if (!w) return;
  const now = state.player.attributes || {};
  const prev = before || {};
  const turn = Number(state.turn) || 1;
  for (const k of trackedAttrs(config)) {
    const delta = (Number(now[k]) || 0) - (Number(prev[k]) || 0);
    if (delta > 0) w.gainedTurn[k] = turn;
  }
}

/**
 * 金钱为负时，这个行动还能不能做。
 * @returns {{ blocked: boolean, allowed: string[] }}
 */
export function brokeCheck(state, actionId, config) {
  const rules = getRules(config);
  if (!rules || !rules.broke) return { blocked: false, allowed: [] };
  const money = Number(state.player && state.player.attributes && state.player.attributes.money) || 0;
  const allowed = Array.isArray(rules.broke.allowedActions) ? rules.broke.allowedActions.slice() : [];
  if (money >= 0) return { blocked: false, allowed };
  return { blocked: allowed.indexOf(actionId) < 0, allowed };
}

/**
 * 回合结束时结算"周期性"规则（固定开销 / 吃饭 / 生活费 / 属性荒废）。
 * 由 engine.advance 在进入新回合后调用，endedTurn 为刚结束的那一回合。
 * @param {object} state
 * @param {object} config
 * @param {number} endedTurn
 * @returns {{ notices: Array<{type:string, text:string, tone?:string}>, eatPenalty:number, allowance:number, fee:number, neglect:Array }}
 */
export function applyWeeklyRules(state, config, endedTurn) {
  const rules = getRules(config);
  const out = { notices: [], eatPenalty: 0, allowance: 0, fee: 0, neglect: [] };
  if (!rules || !state || !state.player) return out;
  const attrs = state.player.attributes || {};
  const w = ensureWeekly(state, config);
  const ended = Number(endedTurn) || 0;

  // 1) 连续 graceTurns 周（默认 2 周 = 8 个行动点）没吃饭 → 扣健康；扣完重新计时
  const eat = rules.eat;
  if (eat) {
    const penalty = num(eat.healthPenalty, 15);
    const grace = Math.max(1, num(eat.graceTurns, 2));
    const last = Number(w.lastEatTurn) || 0;
    const idle = ended - last;
    if (penalty > 0 && idle >= grace) {
      const before = Number(attrs.health) || 0;
      attrs.health = Math.max(0, before - penalty);
      const applied = before - attrs.health;
      out.eatPenalty = applied;
      // 重新计时：从这次结算开始算下一轮窗口，避免之后每周都扣
      w.lastEatTurn = ended;
      if (applied > 0) {
        out.notices.push({
          type: 'eat',
          tone: 'warning',
          text: `${eat.message || '连续两周没好好吃饭'}（${idle} 周 / ${idle * 4} 个行动点）：健康 −${applied}`,
        });
      }
    }
  }

  // 2) 每周固定开销（先扣固定开销，再发生活费，顺序固定便于对账）
  const fee = rules.fee;
  if (fee) {
    const amount = num(fee.amount, 0);
    if (amount > 0) {
      attrs.money = (Number(attrs.money) || 0) - amount;
      out.fee = amount;
      out.notices.push({
        type: 'fee',
        tone: 'info',
        text: `${fee.message || '本周固定开销'}：金钱 −${amount}`,
      });
    }
  }

  // 3) 生活费：每 everyTurns 周发一次
  const allowance = rules.allowance;
  if (allowance) {
    const every = Math.max(1, num(allowance.everyTurns, 2));
    const amount = num(allowance.amount, 0);
    const turn = Number(state.turn) || 1;
    if (amount > 0 && turn % every === 0) {
      attrs.money = (Number(attrs.money) || 0) + amount;
      out.allowance = amount;
      out.notices.push({
        type: 'allowance',
        tone: 'success',
        text: `${allowance.message || '生活费到账'}：+${amount}`,
      });
    }
  }

  // 4) 连着 N 周没涨过的属性 → 掉一截（掉完清零重算，不会每周连扣）
  const neglect = rules.neglect;
  if (neglect) {
    const after = Math.max(1, num(neglect.afterTurns, 2));
    const baseAmount = num(neglect.amount, 10);
    const perAttr = (neglect.amounts && typeof neglect.amounts === 'object') ? neglect.amounts : {};
    for (const k of trackedAttrs(config)) {
      const gained = Number(w.gainedTurn[k]);
      if (Number.isFinite(gained) && gained === ended) {
        w.miss[k] = 0;              // 这一周涨过，重新计时
        continue;
      }
      const miss = (Number(w.miss[k]) || 0) + 1;
      w.miss[k] = miss;
      if (miss < after) continue;
      const amount = Number.isFinite(Number(perAttr[k])) ? Number(perAttr[k]) : baseAmount;
      const before = Number(attrs[k]) || 0;
      attrs[k] = Math.max(0, before - amount);
      const applied = before - attrs[k];
      w.miss[k] = 0;                // 掉完重新计时
      if (applied > 0) {
        const label = (neglect.labels && neglect.labels[k]) || LABELS[k] || k;
        out.neglect.push({ attribute: k, amount: -applied });
        out.notices.push({
          type: 'neglect',
          tone: 'warning',
          text: `${(neglect.message || '两周没碰{direction}，手生了').replace('{direction}', label)}：${label} −${applied}`,
        });
      }
    }
  }

  return out;
}

/**
 * 健康归零时，这个行动还允不允许做（默认只允许「效果里加健康」的活动）。
 * @returns {boolean} true = 被拦下
 */
export function blockedByZeroHealth(state, action, config) {
  const rules = getRules(config);
  const cfg = (config && config.balance && config.balance.healthZeroRule) || null;
  if (!cfg || cfg.onlyPositiveHealthActions === false) return false;
  const health = Number(state.player && state.player.attributes && state.player.attributes.health) || 0;
  if (health > 0) return false;
  const gain = Number(action && action.effects && action.effects.attributes && action.effects.attributes.health) || 0;
  return !(gain > 0);
}

/**
 * 学识归零 = 未读满四年就被退学（触发「学业警示」）：直接把结局定死。
 * 读满四年（state.turn > balance.turns）后不再按退学处理，交给正常的期末结算。
 * @returns {{ ended: boolean, endingId?: string, message?: string }}
 */
export function checkDropout(state, config) {
  const cfg = (config && config.balance && config.balance.dropout) || null;
  if (!cfg || !state || !state.player) return { ended: false };
  if (state.endingId) return { ended: false };
  const maxTurn = Number(config && config.balance && config.balance.turns) || 40;
  const turn = Number(state.turn) || 1;
  if (turn > maxTurn) return { ended: false };
  const attr = cfg.attribute || 'knowledge';
  const value = Number(state.player.attributes && state.player.attributes[attr]) || 0;
  const atMost = Number.isFinite(Number(cfg.atMost)) ? Number(cfg.atMost) : 0;
  if (value > atMost) return { ended: false };
  const endingId = cfg.endingId || 'ending_warning';
  state.endingId = endingId;
  return { ended: true, endingId, message: cfg.message || '学识归零，被退学' };
}

/**
 * 社交太低的两条后果（由 engine.advance 每个回合结算一次）：
 *  - 社交 < `affinity.below`（默认 30）：已经遇见过的可攻略角色好感 −`affinity.penalty`（默认 20）。
 *    这是**掉线触发**：跌破 30 的那一刻扣一次，之后继续低于 30 不会每周连扣，
 *    回到 30 以上再跌破才会再扣一次（避免一次失误直接把人扣没）。
 *  - 社交 < `scarcity.below`（默认 20）的影响在别处：
 *    `eventManager.computeWeight` 降低角色事件权重、`storyline.dueEvent` 按 `skipChance`
 *    让「见人」这一步有概率不登场（等于降低人物对话的触发概率）。
 * @returns {{ notices: Array<{type:string,text:string,tone?:string}>, penalized: Array<{charId:string,affinity:number,delta:number}>, low: boolean }}
 */
export function applySocialRules(state, config) {
  const out = { notices: [], penalized: [], low: false };
  const cfg = (config && config.balance && config.balance.socialRules) || null;
  if (!cfg || !state || !state.player) return out;
  const social = Number(state.player.attributes && state.player.attributes.social) || 0;
  const penaltyCfg = cfg.affinity || {};
  const below = Number.isFinite(Number(penaltyCfg.below)) ? Number(penaltyCfg.below) : 30;
  const penalty = Number.isFinite(Number(penaltyCfg.penalty)) ? Number(penaltyCfg.penalty) : 20;
  const scarcity = cfg.scarcity || {};
  const scarcityBelow = Number.isFinite(Number(scarcity.below)) ? Number(scarcity.below) : 20;

  out.low = social < scarcityBelow;
  if (!state.player.socialWarn) state.player.socialWarn = { penalized: false };

  if (social >= below) {
    // 回到安全线以上：下次再跌破还能再扣一次
    if (state.player.socialWarn.penalized) state.player.socialWarn.penalized = false;
    return out;
  }

  // 已经在低位扣过：不重复扣
  if (state.player.socialWarn.penalized) return out;

  state.player.socialWarn.penalized = true;
  const rels = (state.player && state.player.relations) || {};
  const hits = [];
  for (const charId of Object.keys(rels)) {
    const rel = rels[charId];
    // 只惩罚「已经遇见过」的角色（未遇见的角色还没见过你，谈不上好感下降）
    if (!rel || rel.met !== true) continue;
    const res = relation.changeAffinity(state, charId, -penalty, config);
    if (res && res.changed) {
      hits.push({ charId, affinity: res.after, delta: res.applied });
      out.penalized.push({ charId, affinity: res.after, delta: res.applied });
    }
  }
  if (hits.length) {
    const names = hits.map((h) => {
      const c = relation.findCharacter(config, h.charId);
      return (c ? c.name : h.charId) + ' −' + Math.abs(h.delta);
    });
    out.notices.push({
      type: 'social',
      tone: 'warning',
      text: `社交只有 ${social}（低于 ${below}）：${names.join('、')}（好感）`,
    });
  }
  return out;
}

