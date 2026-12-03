# -*- coding: utf-8 -*-
import io
p = r"D:\My_projects\SCUSim\tests\verify_rules.mjs"
s = io.open(p, encoding="utf-8").read()
start = s.index("// ---------------------------------------------------------------------------\n// A) 连续两周")
end = s.index("// ---------------------------------------------------------------------------\n// B) 每周固定扣费")
block = """// ---------------------------------------------------------------------------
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

"""
s = s[:start] + block + s[end:]
io.open(p, "w", encoding="utf-8").write(s)
print("A block rewritten")
