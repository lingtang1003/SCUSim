/**
 * 每周固定规则自检（core/rhythm.js + engine 接线）
 * 运行：node tests/verify_rules.mjs
 *
 * 覆盖四条：
 *  A) 连续两周（8 个行动点）没吃饭 → 扣健康（默认 −15），且只在结算后提示；吃过饭就重置窗口
 *  B) 每两周固定发生活费 +80（第 2 / 4 / 6 周）
 *  C) 金钱为负 → 只能兼职 / 休息，其余行动返回 reason=broke
 *  D) 属性连续两周没涨 → 掉 10 点，掉完重新计时（不会每周连扣）
 *  E) 没配 weeklyRules 的老配置 → 一条都不生效（向后兼容）
 *
 * 属性点合计必须 = 20（引擎校验），money 是"金钱点"，会按 walletPerMoneyPoint 换成元。
 */
import { readFile } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

import { loadConfig } from '../src/config/loader.js';
import { createRng } from '../src/core/rng.js';
import {
  newGame, advance, doAction, moveToLocation, actionAvailability, resolvePendingEvent,
} from '../src/core/engine.js';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
let pass = 0;
const failures = [];
function check(name, cond, detail = '') {
  if (cond) { pass++; console.log(`  PASS  ${name}`); }
  else { failures.push(name); console.error(`  FAIL  ${name}  ${detail}`); }
}

const baseConfig = await loadConfig({ read: (p) => readFile(join(root, 'config', `${p}.json`), 'utf8') });
const RULES = baseConfig.balance.weeklyRules;
const clone = (o) => JSON.parse(JSON.stringify(o));

// 三套开局属性（合计都是 20 点）；学识一律 > 0，否则第一次推进就触发「退学」
const A_NO_MONEY = { knowledge: 5, social: 0, health: 15, money: 0 };
const A_WITH_MONEY = { knowledge: 4, social: 0, health: 11, money: 5 };
const A_RICH = { knowledge: 4, social: 0, health: 10, money: 6 };
const D_NOBLE = { knowledge: 18, social: 1, health: 1, money: 0 };

/** 开一局并把开局固定事件结算掉，返回 { state, rng } */
function boot(attrs, config) {
  const cfg = config || baseConfig;
  const rng = createRng(7);
  const ng = newGame({
    name: '规则生', gender: '男', collegeId: 'cs',
    attributes: attrs || A_NO_MONEY,
    tags: ['study_hard', 'gamer', 'chill'],
    seed: 7,
  }, cfg, rng);
  if (!ng.ok) throw new Error('newGame 失败: ' + ng.reason);
  const s = ng.state;
  if (s.pendingEvent) {
    const opt = (s.pendingEvent.options || []).find((o) => o.enabled !== false) || s.pendingEvent.options[0];
    resolvePendingEvent(s, opt.id, cfg, rng);
  }
  return { s, rng };
}

console.log('== SCUSim 每周固定规则自检 ==');

// ---------------------------------------------------------------------------
// A) 连续两周（8 个行动点）没吃饭 → 扣健康，且只在结算后提示
//    这段只测吃饭窗口：把荒废 / 社交 / 退学关掉，避免别的规则改健康干扰判断
// ---------------------------------------------------------------------------
const cfgEat = clone(baseConfig);
cfgEat.balance.weeklyRules.neglect = null;
cfgEat.balance.socialRules = null;
cfgEat.balance.dropout = null;
{
  const hp = RULES.eat.healthPenalty;
  const grace = Math.max(1, Number(RULES.eat.graceTurns) || 2);
  const { s, rng } = boot(A_NO_MONEY, cfgEat);
  Object.assign(s.player.attributes, { knowledge: 40, social: 40, health: 40, money: 200 });
  s.player.weekly.lastEatTurn = 0;                 // 一局都没吃过
  const h0 = s.player.attributes.health;

  const r1 = advance(s, cfgEat, rng);              // 只过 1 周（4 个行动点）
  check(`A: 只过 1 周不扣健康（窗口 = ${grace} 周 = ${grace * 4} 个行动点）`,
    s.player.attributes.health === h0, `${h0} → ${s.player.attributes.health}`);
  check('A: 窗口没到之前不提示吃饭',
    !(r1.notices || []).some((n) => n.type === 'eat'), JSON.stringify(r1.notices || []));

  const r2 = advance(s, cfgEat, rng);              // 满 2 周（8 个行动点）
  check(`A: 连续 ${grace} 周没吃饭 → 健康 −${hp}`,
    s.player.attributes.health === h0 - hp, `${h0} → ${s.player.attributes.health}`);
  check('A: 扣血在结算后才提示（第 2 次推进）',
    (r2.notices || []).some((n) => n.type === 'eat'), JSON.stringify(r2.notices || []));
  check('A: 提示里写明是 8 个行动点',
    (r2.notices || []).some((n) => n.type === 'eat' && String(n.text).includes(String(grace * 4))),
    JSON.stringify(r2.notices || []));

  const h2 = s.player.attributes.health;
  const r3 = advance(s, cfgEat, rng);
  check('A: 扣完重新计时，不会每周连扣',
    s.player.attributes.health === h2, `${h2} → ${s.player.attributes.health}`);
  check('A: 重新计时的那一周没有 eat 提示',
    !(r3.notices || []).some((n) => n.type === 'eat'));
}
{
  // 第 1 周吃过饭 → 窗口从第 1 周开始算，第 3 次推进（满 2 周）才扣
  const hp = RULES.eat.healthPenalty;
  const { s, rng } = boot(A_WITH_MONEY, cfgEat);
  Object.assign(s.player.attributes, { knowledge: 40, social: 40, health: 40, money: 200 });
  moveToLocation(s, 'canteen', cfgEat);
  const eat = doAction(s, 'eat', cfgEat, rng);
  check('A: 在食堂能吃到饭', eat.ok === true, eat.reason || '');
  const h0 = s.player.attributes.health;
  advance(s, cfgEat, rng);
  advance(s, cfgEat, rng);
  check('A: 第 1 周吃过饭后，接下来两周内不扣血',
    s.player.attributes.health === h0, `${h0} → ${s.player.attributes.health}`);
  const r = advance(s, cfgEat, rng);
  check('A: 隔满两周才扣（−' + hp + '）',
    s.player.attributes.health === h0 - hp, `${h0} → ${s.player.attributes.health}`);
  check('A: 这次才出现 eat 提示',
    (r.notices || []).some((n) => n.type === 'eat'));
}
{
  // 商业街吃饭也算（在 street 上做 socialize）
  const { s, rng } = boot(A_RICH, cfgEat);
  Object.assign(s.player.attributes, { knowledge: 40, social: 40, health: 40, money: 200 });
  moveToLocation(s, 'street', cfgEat);
  const act = doAction(s, 'socialize', cfgEat, rng);
  check('A: 商业街的社交能执行', act.ok === true, act.reason || '');
  const h = s.player.attributes.health;
  advance(s, cfgEat, rng);
  advance(s, cfgEat, rng);
  check('A: 商业街也算吃过饭（窗口被重置）',
    s.player.attributes.health === h, h + ' → ' + s.player.attributes.health);
}

// ---------------------------------------------------------------------------
// B) 每周固定扣费 −15；每 4 周发一次生活费 +80
// ---------------------------------------------------------------------------
{
  // 这一段跑 8 周只看钱的进出：把吃饭扣血 / 属性荒废 / 退学关掉，
  // 否则学识先归零、提前退学，就没法验证第 8 周那次发薪
  const cfgMoney = clone(baseConfig);
  cfgMoney.balance.dropout = null;
  cfgMoney.balance.weeklyRules.eat = null;
  cfgMoney.balance.weeklyRules.neglect = null;

  const { s, rng } = boot(A_NO_MONEY, cfgMoney);
  const amount = RULES.allowance.amount;
  const every = RULES.allowance.everyTurns;
  const fee = RULES.fee.amount;
  const rows = [];
  for (let i = 0; i < 8; i += 1) {
    const before = s.player.attributes.money;
    const r = advance(s, cfgMoney, rng);
    rows.push({
      turn: s.turn,
      before,
      after: s.player.attributes.money,
      allow: (r.notices || []).some((n) => n.type === 'allowance' && n.tone === 'success'),
      fee: (r.notices || []).some((n) => n.type === 'fee' && String(n.text).includes(String(fee))),
    });
  }
  const at = (t) => rows.find((x) => x.turn === t);
  check('B: 生活费配置为每 ' + every + ' 周一次', Number(every) === 4, String(every));
  check(`B: 第 2 周只扣固定开销 ${fee}`,
    at(2) && at(2).after === at(2).before - fee && !at(2).allow && at(2).fee,
    JSON.stringify(at(2)));
  check(`B: 第 3 周只扣固定开销 ${fee}`,
    at(3) && at(3).after === at(3).before - fee && !at(3).allow, JSON.stringify(at(3)));
  check(`B: 第 4 周 = 生活费 +${amount} − 固定开销 ${fee}（带 success 提示）`,
    at(4) && at(4).after === at(4).before + amount - fee && at(4).allow,
    JSON.stringify(at(4)));
  check('B: 第 5~7 周都不发生活费',
    [5, 6, 7].every((t) => at(t) && !at(t).allow && at(t).after === at(t).before - fee),
    JSON.stringify([5, 6, 7].map(at)));
  check(`B: 第 8 周再发一次 +${amount} − ${fee}`,
    at(8) && at(8).after === at(8).before + amount - fee && at(8).allow,
    JSON.stringify(at(8)));
}

// ---------------------------------------------------------------------------
// C) 金钱为负 → 只能兼职 / 休息
// ---------------------------------------------------------------------------
{
  const { s } = boot(A_NO_MONEY);
  s.player.attributes.money = -1;
  moveToLocation(s, 'dorm', baseConfig);
  const rest = actionAvailability(s, 'rest', baseConfig);
  check('C: 没钱也能休息（防止死锁）', rest.ok === true, JSON.stringify(rest));
  moveToLocation(s, 'library', baseConfig);
  const study = actionAvailability(s, 'study', baseConfig);
  check('C: 没钱不能学习（reason=broke）',
    study.ok === false && study.reason === 'broke', JSON.stringify(study));
  moveToLocation(s, 'wj_gate', baseConfig);
  const part = actionAvailability(s, 'parttime', baseConfig);
  check('C: 没钱可以兼职', part.ok === true, JSON.stringify(part));
  const doIt = doAction(s, 'parttime', baseConfig, createRng(3));
  check('C: 兼职真的能执行', doIt.ok === true, doIt.reason || '');
}
{
  const { s } = boot(A_NO_MONEY);
  s.player.attributes.money = 0;
  moveToLocation(s, 'library', baseConfig);
  check('C: 金钱 ≥ 0 时不锁行动',
    actionAvailability(s, 'study', baseConfig).ok === true);
}

// ---------------------------------------------------------------------------
// D) 连续两周属性没涨 → 学识 −5 / 其他 −10
// ---------------------------------------------------------------------------
const KNEG = Number.isFinite(Number(RULES.neglect.amounts && RULES.neglect.amounts.knowledge))
  ? Number(RULES.neglect.amounts.knowledge)
  : RULES.neglect.amount;
{
  const { s, rng } = boot(D_NOBLE);
  const k0 = s.player.attributes.knowledge;
  const s0 = s.player.attributes.social;   // 开局社团事件会给一点社交，这里取"结算后的值"
  advance(s, baseConfig, rng);   // → 第 2 周（只过了一周）
  check('D: 只过一周不扣（还没满两周）',
    s.player.attributes.knowledge === k0, k0 + ' → ' + s.player.attributes.knowledge);
  const r2 = advance(s, baseConfig, rng);   // → 第 3 周（两周没涨）
  check(`D: 连续两周没涨学识 → 扣 ${KNEG}（比社交/健康轻）`,
    s.player.attributes.knowledge === k0 - KNEG,
    k0 + ' → ' + s.player.attributes.knowledge);
  check('D: 扣属性会给出提示',
    (r2.notices || []).some((n) => n.type === 'neglect' && String(n.text).includes('学识')));
  const k2 = s.player.attributes.knowledge;
  advance(s, baseConfig, rng);   // → 第 4 周（学识刚扣过，重新计时；社交这时才满两周）
  check('D: 扣完重新计时，不会每周连扣',
    s.player.attributes.knowledge === k2, k2 + ' → ' + s.player.attributes.knowledge);
  check('D: 社交没涨掉 ' + RULES.neglect.amount + '（用基础值，不受学识覆盖影响）',
    s.player.attributes.social === Math.max(0, s0 - RULES.neglect.amount),
    s0 + ' → ' + s.player.attributes.social);
}
{
  // 这一周涨过 → 计时重置
  const { s, rng } = boot(A_NO_MONEY);
  moveToLocation(s, 'library', baseConfig);
  const st = doAction(s, 'study', baseConfig, rng);   // 第 1 周涨学识
  check('D: 准备：学习能涨学识', st.ok === true, st.reason || '');
  const k1 = s.player.attributes.knowledge;
  advance(s, baseConfig, rng);                 // → 第 2 周
  check('D: 这周涨过学识 → 不扣', s.player.attributes.knowledge === k1,
    k1 + ' → ' + s.player.attributes.knowledge);
  advance(s, baseConfig, rng);                 // → 第 3 周（第 2 周没涨，仅一周）
  check('D: 第 2 周没涨但只隔一周 → 仍不扣',
    s.player.attributes.knowledge === k1, k1 + ' → ' + s.player.attributes.knowledge);
  advance(s, baseConfig, rng);                 // → 第 4 周（第 2、3 周都没涨）
  check(`D: 连着两周没涨 → 扣 ${KNEG}（不够扣就到 0）`,
    s.player.attributes.knowledge === Math.max(0, k1 - KNEG),
    k1 + ' → ' + s.player.attributes.knowledge);
}

// ---------------------------------------------------------------------------
// F) 健康 0 → 只能做「加健康」的活动
// ---------------------------------------------------------------------------
{
  const { s } = boot(A_WITH_MONEY);
  s.player.attributes.health = 0;
  moveToLocation(s, 'library', baseConfig);
  const study = actionAvailability(s, 'study', baseConfig);
  check('F: 健康 0 不能学习（reason=zero_health）',
    study.ok === false && study.reason === 'zero_health', JSON.stringify(study));
  moveToLocation(s, 'dorm', baseConfig);
  const rest = actionAvailability(s, 'rest', baseConfig);
  check('F: 健康 0 可以休息（+3 健康）', rest.ok === true, JSON.stringify(rest));
  moveToLocation(s, 'canteen', baseConfig);
  const eat = actionAvailability(s, 'eat', baseConfig);
  check('F: 健康 0 可以吃饭（+3 健康，但要钱）', eat.ok === true, JSON.stringify(eat));
}

// ---------------------------------------------------------------------------
// G) 学识归零 = 中途退学：未读满四年直接触发「中途退学」结局
// ---------------------------------------------------------------------------
{
  const { s, rng } = boot({ knowledge: 4, social: 8, health: 8, money: 0 });
  s.player.attributes.knowledge = 0;
  const r = advance(s, baseConfig, rng);
  const want = (baseConfig.balance.dropout && baseConfig.balance.dropout.endingId) || 'ending_expelled';
  check('G: 学识归零 → 立即结束本局', r.ok === true && r.endingId === want,
    JSON.stringify({ ok: r.ok, endingId: r.endingId }));
  check('G: state.endingId 被写成「中途退学」', s.endingId === 'ending_expelled', String(s.endingId));
  check('G: 退学这一步不再生成事件', !s.pendingEvent, JSON.stringify(s.pendingEvent));
  check('G: 退学写进履历', (s.history || []).some((h) => h.type === 'dropout'));
  check('G: 置位 expelled flag（结局条件靠它）', s.player.flags && s.player.flags.expelled === 'true',
    JSON.stringify(s.player && s.player.flags));
}
{
  // 结局图鉴里确实有这条，且格式与其它结局一致
  const list = (baseConfig.endings && baseConfig.endings.list) || [];
  const expelled = list.find((e) => e.id === 'ending_expelled');
  check('G: 图鉴里有「中途退学」结局', !!expelled && expelled.name === '中途退学',
    expelled ? expelled.name : 'missing');
  check('G: 它有和别的结局一样的字段（name/priority/desc/condition）',
    !!expelled && Number.isFinite(expelled.priority) && !!expelled.desc && !!expelled.condition,
    JSON.stringify(expelled));
  check('G: priority 排在「学业警示」之后、「平凡四年」之前',
    !!expelled && expelled.priority > 18 && expelled.priority < 99, expelled ? String(expelled.priority) : '');
  check('G: 「学业警示」仍在图鉴里（没被顶掉）',
    list.some((e) => e.id === 'ending_warning' && e.name === '学业警示'));
}
{
  // 只有「未读满四年」才按退学处理：读满四年后的结算不再触发中途退学
  const { s, rng } = boot({ knowledge: 8, social: 6, health: 6, money: 0 });
  s.player.attributes.knowledge = 0;
  s.turn = (baseConfig.balance.turns || 40) + 1;
  const r = advance(s, baseConfig, rng);
  check('G: 读满四年后学识归零不再判退学',
    r.endingId !== 'ending_expelled' && s.endingId !== 'ending_expelled',
    JSON.stringify({ endingId: r.endingId, stateEnding: s.endingId }));
}
{
  const { s, rng } = boot({ knowledge: 8, social: 6, health: 6, money: 0 });
  const r = advance(s, baseConfig, rng);
  check('G: 学识 > 0 时不会退学', !r.endingId && !s.endingId,
    JSON.stringify({ endingId: r.endingId, stateEnding: s.endingId }));
}
{
  // 没配 dropout 的旧配置：学识 0 也不退学
  const cfg = clone(baseConfig);
  delete cfg.balance.dropout;
  const { s, rng } = boot({ knowledge: 4, social: 8, health: 8, money: 0 }, cfg);
  s.player.attributes.knowledge = 0;
  const r = advance(s, cfg, rng);
  check('G: 没配 dropout 时不退学（向后兼容）', !r.endingId && !s.endingId);
}

// ---------------------------------------------------------------------------
// E) 老配置（没有 weeklyRules）→ 全部不生效
// ---------------------------------------------------------------------------
{
  const cfg = clone(baseConfig);
  delete cfg.balance.weeklyRules;
  const { s, rng } = boot(A_NO_MONEY, cfg);
  const h0 = s.player.attributes.health;
  const m0 = s.player.attributes.money;
  advance(s, cfg, rng);
  check('E: 没配规则时不扣饭钱', s.player.attributes.health === h0,
    h0 + ' → ' + s.player.attributes.health);
  check('E: 没配规则时不发生活费', s.player.attributes.money === m0,
    m0 + ' → ' + s.player.attributes.money);
  s.player.attributes.money = -5;
  moveToLocation(s, 'library', cfg);
  check('E: 没配规则时没钱也不锁行动',
    actionAvailability(s, 'study', cfg).ok === true);
}

console.log(`\n总计 ${pass + failures.length} 项，PASS ${pass}，FAIL ${failures.length}`);
if (failures.length) console.error('失败用例: ' + failures.join(' | '));
process.exit(failures.length === 0 ? 0 : 1);
