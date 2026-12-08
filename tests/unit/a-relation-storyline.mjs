/**
 * A · Relation / Storyline 单元测试（纯 Node，无浏览器）。
 * 覆盖：好感钳制与阶段推导、关系视图排序、恋爱状态同步、剧情线窗口/门槛/断线。
 * 运行：node tests/unit/a-relation-storyline.mjs
 */
import { readFile } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadConfig } from '../../src/config/loader.js';
import { createRng } from '../../src/core/rng.js';
import { createGameState } from '../../src/core/state.js';
import * as relation from '../../src/core/relation.js';
import * as storyline from '../../src/core/storyline.js';

let pass = 0;
const failures = [];
function check(name, cond, extra) {
  if (cond) {
    pass += 1;
    console.log('  PASS  ' + name);
  } else {
    failures.push(name + (extra ? '  ' + extra : ''));
    console.log('  FAIL  ' + name + (extra ? '  ' + extra : ''));
  }
}

const root = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const reader = { read: (path) => readFile(join(root, 'config', `${path}.json`), 'utf8') };
const config = await loadConfig(reader);
const OPTS = {
  name: '关系生',
  gender: '女',
  collegeId: 'cs',
  attributes: { knowledge: 5, social: 5, health: 5, money: 5 },
  tags: config.tags.list.slice(0, 3).map((t) => t.id),
  seed: 2024,
};

function newState(turn = 1) {
  const s = createGameState(OPTS);
  s.turn = turn;
  relation.initRelations(s, config);
  storyline.initStorylines(s, config);
  return s;
}

// ───────── Relation ─────────
{
  const s = newState();
  const chars = relation.charactersOf(config);
  check('R1 角色表非空（6 名）', chars.length === 6, String(chars.length));
  check('R2 初始化后每名角色都有关系条目',
    chars.every((c) => s.player.relations[c.id]), JSON.stringify(Object.keys(s.player.relations)));
  check('R3 ensureRelations 幂等（重复调用新增 0）', relation.ensureRelations(s, config) === 0);

  const c0 = chars[0];
  const r = relation.changeAffinity(s, c0.id, 15, config);
  check('R4 changeAffinity 生效并跨越阶段（0 → 15，认识）',
    r.changed && r.after === 15 && r.stageChanged && r.stage.id === 'acquaintance',
    JSON.stringify({ after: r.after, stage: r.stage.id }));
  check('R5 affinityOf / stageOf 读取一致',
    relation.affinityOf(s, c0.id) === 15 && relation.stageOf(s, config, c0.id).id === 'acquaintance');
  check('R6 未遇见 → 遇见标记（met）', relation.hasMet(s, c0.id) === true);

  const r2 = relation.changeAffinity(s, c0.id, 999, config);
  check('R7 好感钳制到上限 100，阶段为 lover',
    r2.after === relation.affinityMax(config) && r2.stage.id === 'lover',
    JSON.stringify({ after: r2.after, max: relation.affinityMax(config) }));
  check('R8 负向好感不会低于 0',
    relation.changeAffinity(s, chars[1].id, -50, config).after === 0);
  check('R9 syncRomance：有 lover 时 romance = dating',
    relation.syncRomance(s, config) === true && s.player.romance === 'dating');

  const rows = relation.listRelations(s, config);
  check('R10 listRelations 覆盖全部角色且好感降序',
    rows.length === chars.length && rows[0].id === c0.id && rows[1].affinity <= rows[0].affinity,
    JSON.stringify(rows.slice(0, 3).map((x) => [x.id, x.affinity])));
  check('R11 listRelations 带阶段名与上限', typeof rows[0].stageName === 'string' && rows[0].max === 100);

  const snap = relation.snapshotAffinity(s);
  relation.changeAffinity(s, chars[2].id, 7, config);
  const diff = relation.diffAffinity(snap, s, config);
  check('R12 diffAffinity 只统计变化项', diff.length === 1 && diff[0].charId === chars[2].id && diff[0].delta === 7,
    JSON.stringify(diff));

  const sOld = createGameState(OPTS);
  delete sOld.player.relations;
  check('R13 旧存档缺 relations 时 ensureRelations 能补全（幂等兼容）',
    relation.ensureRelations(sOld, config) === 6 && !!sOld.player.relations[chars[0].id]);
  check('R14 缺角色配置时降级为空（不抛错）',
    relation.listRelations(newState(), {}) .length === 0);
}

// ───────── Storyline ─────────
{
  const lines = storyline.linesOf(config);
  check('S1 剧情线共 12 条（6 主线 + 6 支线）', lines.length === 12, String(lines.length));

  const s = newState(4);
  check('S2 初始化后 12 条线均为 idle',
    Object.keys(s.storylines).length === 12
    && Object.values(s.storylines).every((x) => x.status === 'idle'));
  check('S3 ensureStorylines 幂等', storyline.ensureStorylines(s, config) === 0);

  const line = storyline.findLine(config, 'line_linyu');
  check('S4 主线 11 步、支线 3 步',
    line.steps.length === 11
    && storyline.findLine(config, 'line_linyu_side').steps.length === 3);

  check('S5 startIf 未满足 → 不派发', storyline.dueEvent(s, config, createRng(1)) === null);

  s.player.flags.route_linyu = true;
  s.player.attributes.social = 99; // 社交过低会按 skipChance 概率跳过本周，这里排除该因素
  s.turn = 4;
  const due = storyline.dueEvent(s, config, createRng(2));
  check('S6 满足 startIf 且进入窗口 → 派发首步事件',
    !!due && due.lineId === 'line_linyu' && due.stepIndex === 0 && due.eventId === 'ev_r23',
    JSON.stringify(due));

  const res = storyline.onEventResolved(s, 'ev_r23', 'ok', config);
  check('S7 事件结算后推进到第 2 步且 active',
    !!res && res.status === 'active' && s.storylines.line_linyu.step === 1,
    JSON.stringify(res));
  check('S8 progressOf 返回进度', storyline.progressOf(s, config, 'line_linyu').step === 1);

  s.turn = 9;
  check('S9 门槛不满足（好感 < 8）时不派发',
    storyline.dueEvent(s, config, createRng(3)) === null);
  relation.changeAffinity(s, 'linyu', 10, config);
  const due2 = storyline.dueEvent(s, config, createRng(4));
  check('S10 好感达标后派发第 2 步事件',
    !!due2 && due2.eventId === 'ev_story_linyu_5' && due2.stepIndex === 1,
    JSON.stringify(due2));

  const sLate = newState(20);
  sLate.player.flags.route_linyu = true;
  storyline.dueEvent(sLate, config, createRng(5));
  check('S11 窗口过期 → 本局错过（broken）',
    storyline.statusOf(sLate, 'line_linyu') === 'broken');

  const sBreak = newState(5);
  sBreak.player.flags.route_linyu = true;
  sBreak.turn = 5;
  storyline.onEventResolved(sBreak, 'ev_r23', 'ok', config); // 置为 active
  let broken = [];
  for (let i = 0; i < 5; i += 1) broken = storyline.checkBreak(sBreak, config);
  check('S12 好感连续 5 回合低于 6 → checkBreak 断线',
    storyline.statusOf(sBreak, 'line_linyu') === 'broken' && broken.includes('line_linyu'),
    JSON.stringify(broken));

  check('S13 markBroken 只能作用于未完成/未断线的线',
    storyline.markBroken(sBreak, 'line_linyu', config) === false);

  const s2 = newState(2);
  check('S14 gateOk 支持 flag / notFlag / relationAtLeast / minTurn',
    storyline.gateOk(s2, { flag: { key: 'route_linyu', value: true } }, config) === false
    && storyline.gateOk(s2, { minTurn: 1 }, config) === true
    && storyline.gateOk(s2, { relationAtLeast: { charId: 'linyu', value: 0 } }, config) === true);

  const s3 = newState(3);
  s3.player.attributes.social = 0;
  check('S15 社交过低时 meetingSkipChance > 0',
    storyline.meetingSkipChance(s3, config) > 0);
  s3.player.attributes.social = 99;
  check('S16 社交正常时 meetingSkipChance = 0',
    storyline.meetingSkipChance(s3, config) === 0);

  const s4 = newState(6);
  s4.player.flags.route_linyu = true;
  s4.turn = 6;
  storyline.onEventResolved(s4, 'ev_r23', 'ok', config);
  check('S17 activeLineSummary 返回进行中的线',
    !!storyline.activeLineSummary(s4, config)
    && storyline.activeLineSummary(s4, config).id === 'line_linyu');
  check('S18 空配置降级（不抛错）', storyline.linesOf({}).length === 0
    && storyline.dueEvent(newState(3), {}, createRng(6)) === null);
}

const total = pass + failures.length;
console.log('\n== a-relation-storyline 结果 ==');
console.log(`总计 ${total} 项，PASS ${pass}，FAIL ${failures.length}`);
if (failures.length) console.error('失败用例: ' + failures.join(' | '));
process.exit(failures.length === 0 ? 0 : 1);
