# -*- coding: utf-8 -*-
"""生成 A 分工详细设计说明书插图（fig 3-4 ~ 4-2）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib_a import Fig, GRAY  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "详细设计-A", "figs")


def p(name):
    return os.path.join(OUT, name)


def act(f, cx, cy, w, h, lines, size=24):
    f.action(cx, cy, w, h, lines, size=size)


def yes_no(f, x, y, s):
    f.label(x, y, s, size=20)


# ══════════════ 图 3-4  回合推进活动图（advance） ══════════════
def fig_3_4():
    f = Fig(1320, 2030)
    x = 520
    f.start(x, 46)
    act(f, x, 120, 470, 62, "advance(state, config, rng) 被调用")
    act(f, x, 220, 470, 62, "① turn+1 · AP=4 · location=null")
    act(f, x, 320, 470, 62, "② economy.settleMonthly() 月度收支")
    act(f, x, 420, 470, 62, "③ applyIdleDecay() 连续空窗扣减")
    act(f, x, 520, 470, 62, "④ rhythm.applyWeeklyRules() 每周规则")
    act(f, x, 620, 470, 62, "⑤ rhythm.applySocialRules() 社交衰减")
    f.diamond(x, 730, 300, 110)
    f.text(x, 730, "学识 ≤ 0 ？", size=24)
    f.arrow(x + 150, 730, 840, 730, size=15)
    yes_no(f, x + 210, 704, "是")
    act(f, 1030, 730, 380, 96, ["endingId = ending_warning", "记录退学履历后立即返回"], size=21)
    f.arrow(1030, 778, 1030, 828, size=14)
    f.end(1030, 852)
    f.arrow(x, 785, x, 858, size=15)
    yes_no(f, x + 14, 820, "否")
    act(f, x, 890, 470, 62, "⑥ storyline.checkBreak() 剧情线断线")
    act(f, x, 990, 470, 62, "⑦ economy.checkDebt() 负债判定")
    act(f, x, 1090, 470, 62, "⑧ 补算遗留的 pendingExam")
    act(f, x, 1190, 500, 62, "⑨ enterTurn() 事件派发（图 3-5）", size=23)
    f.diamond(x, 1310, 320, 110)
    f.text(x, 1310, "考试回合？", size=24)
    f.arrow(x + 160, 1310, 830, 1310, size=15)
    yes_no(f, x + 220, 1284, "是")
    act(f, 1010, 1310, 420, 130, ["有 pendingEvent → 挂起 pendingExam", "否则 runFinalExam()", "+ checkWarning()"], size=18)
    # 考试分支回到主线（终局判定之前）
    f.line(1020, 1375, 1020, 1470)
    f.line(1020, 1470, x, 1470)
    f.arrow(x, 1470, x, 1505, size=14)
    f.arrow(x, 1365, x, 1505, size=15)
    yes_no(f, x + 14, 1420, "否")
    f.diamond(x, 1560, 300, 110)
    f.text(x, 1560, "终局回合？", size=24)
    f.arrow(x + 150, 1560, 830, 1560, size=15)
    yes_no(f, x + 205, 1534, "是")
    act(f, 1020, 1560, 380, 120, ["judgeThesisOnce() + judgeEnding()", "写 endingId / 结算 + 副结局"], size=20)
    f.arrow(1020, 1620, 1020, 1700, size=14)
    f.end(1030, 1724)
    f.arrow(x, 1615, x, 1690, size=15)
    yes_no(f, x + 14, 1650, "否")
    act(f, x, 1725, 500, 70, ["clampAttrs() · rng.getState() 写回", "返回 {settlement, pendingEvent, endingId}"], size=20)
    f.arrow(x, 1760, x, 1820, size=14)
    f.end(x, 1844)
    f.note(40, 1898, "图：回合推进活动图（advance）— 顺序固定：回合自增 → 月度结算 → 空窗扣减 → 每周规则 → \n社交衰减 → 退学 → 断线 → 负债 → 补考 → 事件 → 考试 → 终局判定。")
    
    return f.save(p("fig3-4.png"))


# ══════════════ 图 3-5  事件派发优先级活动图（enterTurn） ══════════════
def fig_3_5():
    f = Fig(1300, 1870)
    x = 480
    f.start(x, 46)
    act(f, x, 118, 540, 60, "enterTurn(state, config, rng, debtEventId)")
    f.diamond(x, 240, 340, 104)
    f.text(x, 240, "已有 pendingEvent？", size=22)
    f.arrow(x + 170, 240, 840, 240, size=14)
    yes_no(f, x + 228, 214, "是")
    act(f, 1020, 240, 260, 70, ["直接返回（同刻至多 1 个）"], size=20)
    f.arrow(1020, 275, 1020, 315, size=12)
    f.end(1020, 338)
    f.arrow(x, 292, x, 366, size=14)
    yes_no(f, x + 12, 330, "否")
    act(f, x, 398, 540, 60, "checkFixedEvents()（skipStoryline）")
    f.diamond(x, 516, 340, 104)
    f.text(x, 516, "固定事件命中？", size=22)
    f.arrow(x + 170, 516, 840, 516, size=14)
    yes_no(f, x + 220, 490, "是")
    act(f, 1020, 516, 260, 64, ["eventId = 固定事件 id"], size=20)
    f.arrow(1020, 548, 1020, 620, size=12)
    f.line(1020, 620, x, 620)
    f.arrow(x, 568, x, 620, size=13)
    yes_no(f, x + 12, 596, "否")
    f.diamond(x, 690, 340, 104)
    f.text(x, 690, "负债事件命中？", size=22)
    f.arrow(x + 170, 690, 840, 690, size=14)
    yes_no(f, x + 220, 664, "是")
    act(f, 1020, 690, 260, 84, ["eventId = debtEventId", "（胜出后才记冷却）"], size=19)
    f.arrow(1020, 732, 1020, 800, size=12)
    f.line(1020, 800, x, 800)
    f.arrow(x, 742, x, 800, size=13)
    yes_no(f, x + 12, 776, "否")
    f.diamond(x, 870, 360, 110)
    f.text(x, 870, "剧情线命中？", size=22)
    f.arrow(x + 180, 870, 840, 870, size=14)
    yes_no(f, x + 226, 844, "是")
    act(f, 1020, 870, 260, 84, ["eventId = 剧情线事件", "记录 lineId"], size=20)
    f.arrow(1020, 912, 1020, 980, size=12)
    f.line(1020, 980, x, 980)
    f.arrow(x, 925, x, 980, size=13)
    yes_no(f, x + 12, 952, "否")
    act(f, x, 1020, 560, 60, "rollEvent() 随机抽取（轮盘赌 + 去重）")
    f.diamond(x, 1140, 300, 104)
    f.text(x, 1140, "随机命中？", size=22)
    f.arrow(x - 150, 1140, 280, 1140, size=14)
    yes_no(f, x - 150, 1114, "否")
    act(f, 160, 1140, 230, 70, ["本回合无事件"], size=20)
    f.arrow(160, 1175, 160, 1218, size=12)
    f.end(160, 1242)
    f.arrow(x, 1192, x, 1266, size=14)
    yes_no(f, x + 12, 1230, "是")
    act(f, x, 1300, 580, 60, "findEvent + 剧情地点迁移（place）")
    f.diamond(x, 1420, 380, 104)
    f.text(x, 1420, "选项全部禁用？", size=22)
    f.arrow(x + 190, 1420, 840, 1420, size=14)
    yes_no(f, x + 240, 1394, "是")
    act(f, 1020, 1420, 260, 84, ["跳过事件；", "剧情线 markBroken"], size=20)
    f.arrow(1020, 1462, 1020, 1505, size=12)
    f.end(1020, 1528)
    f.arrow(x, 1472, x, 1548, size=14)
    yes_no(f, x + 12, 1510, "否")
    act(f, x, 1584, 640, 76, ["buildPending() 生成 pendingEvent", "charId → relation.markMet()；写 log / history"], size=20)
    f.arrow(x, 1622, x, 1680, size=14)
    f.end(x, 1704)
    f.note(30, 1752, "图：事件派发优先级活动图（enterTurn）— 固定事件 > 负债事件 > 剧情线强制事件 > 随机事件；")
    f.note(30, 1786, "同一时刻至多产生 1 个 pendingEvent，选项全部禁用则跳过该事件（剧情线步骤直接判定中断）。")
    return f.save(p("fig3-5.png"))


# ══════════════ 图 3-6  选项结算顺序图 ══════════════
def fig_3_6():
    f = Fig(2400, 1320)
    bottom = 1220
    boxes = [
        (20, 300, "1 UI（CSCI-5）", "ui.js"),
        (360, 300, "2 AppCoordinator", "main.js（A）"),
        (700, 320, "3 GameCore", "engine.js（A）"),
        (1060, 300, "4 EventSystem", "eventManager.js（B）"),
        (1400, 300, "5 Effects", "effects.js（B）"),
        (1740, 340, "6 Relation / Storyline", "relation.js · storyline.js（A）"),
        (2120, 260, "7 Storage", "storage.js（D）"),
    ]
    xs = []
    for (x, w, t, s) in boxes:
        f.rect(x, 40, w, 92)
        f.text(x + w / 2, 74, t, size=25)
        f.text(x + w / 2, 108, s, size=20, fill=GRAY)
        f.line(x + w / 2, 132, x + w / 2, bottom, dash=(8, 6))
        xs.append(x + w / 2)
    M = [
        (0, 1, "onResolveEvent(choiceId)", 210, False),
        (1, 2, "resolvePendingEvent(state, choiceId, config, rng)", 290, False),
        (2, 3, "resolveEvent(state, eventId, choiceId, config, rng)", 370, False),
        (3, 4, "applyEffects(state, effects, ctx)", 470, False),
        (4, 5, "changeAffinity(state, charId, Δ, config)", 550, False),
        (3, 2, "{ ok, result, message }", 640, True),
        (2, 5, "storyline.onEventResolved() · checkBreak() · syncRomance()", 720, False),
        (5, 2, "{ line, brokenLines }", 810, True),
        (2, 1, "{ result, settlement?, thesis?, line, brokenLines }", 890, True),
        (1, 6, "saveGame(state)（落盘）", 970, False),
        (1, 0, "renderState({ eventResult, relationDelta })", 1050, True),
        (1, 0, "queueModal(showExam) / toast(论文等级)", 1130, True),
    ]
    for (a, b, label, y, dashed) in M:
        x1, x2 = xs[a], xs[b]
        if dashed:
            f.arrow(x1, y, x2, y, dash=(8, 6), open_=True, size=13)
        else:
            f.arrow(x1, y, x2, y, size=13)
        f.label((x1 + x2) / 2, y - 20, label, size=19)
    f.note(20, 1265, "图：选项结算顺序图（resolvePendingEvent）— 前置复核 → 效果统一结算 → 关系与剧情线推进 → 成绩/论文延迟结算 → 落盘与渲染")
    return f.save(p("fig3-6.png"))


# ══════════════ 图 3-7  弹窗队列调度活动图 ══════════════
def fig_3_7():
    f = Fig(1240, 1270)
    x = 440
    f.start(x, 46)
    act(f, x, 120, 440, 60, "queueModal(show) 入队")
    act(f, x, 216, 440, 60, "pumpModalQueue()")
    f.diamond(x, 330, 300, 104)
    f.text(x, 330, "modalBusy ？", size=22)
    f.arrow(x + 150, 330, 790, 330, size=14)
    yes_no(f, x + 205, 304, "是")
    act(f, 960, 330, 260, 70, ["留在队列中等待"], size=20)
    f.arrow(960, 365, 960, 402, size=12)
    f.end(960, 426)
    f.arrow(x, 382, x, 452, size=14)
    yes_no(f, x + 12, 420, "否")
    f.diamond(x, 508, 300, 104)
    f.text(x, 508, "队列为空？", size=22)
    f.arrow(x + 150, 508, 790, 508, size=14)
    yes_no(f, x + 205, 482, "是")
    act(f, 960, 508, 260, 70, ["无弹窗，返回"], size=20)
    f.arrow(960, 543, 960, 578, size=12)
    f.end(960, 602)
    f.arrow(x, 560, x, 630, size=14)
    yes_no(f, x + 12, 598, "否")
    act(f, x, 664, 480, 62, "shift() 取队首；modalBusy = true", size=21)
    act(f, x, 762, 480, 62, "show(done) —— UI 弹出面板")
    f.diamond(x, 876, 400, 110)
    f.text(x, 876, "收到关闭信号？", size=21)
    f.arrow(x + 200, 876, 780, 876, size=14)
    yes_no(f, x + 240, 850, "否")
    act(f, 950, 876, 300, 110, ["等待 done() / onModalClosed", "/ Promise；", "下一次交互隐式关闭"], size=17)
    f.arrow(950, 931, 950, 980, size=12)
    f.line(950, 980, x, 980)
    f.arrow(x, 980, x, 1015, size=12)
    f.arrow(x, 931, x, 1015, size=14)
    yes_no(f, x + 12, 962, "是")
    act(f, x, 1056, 520, 72, ["modalBusy = false", "回到 pumpModalQueue() 处理下一个"], size=20)
    # 循环回到 pump
    f.line(x, 1092, 120, 1092)
    f.line(120, 1092, 120, 216)
    f.arrow(120, 216, x - 225, 216, size=13)
    f.label(132, 700, "循环", size=18, fill=GRAY)
    f.note(30, 1180, "图：弹窗队列调度活动图（main.queueModal）— 串行弹出：学期结算先于事件、结局最后，避免相互覆盖")
    f.note(30, 1214, "注：UI 未回调 done 时，main 在下一次交互（行动 / 推进 / 结算）前隐式关闭，保证队列不会永久卡住。")
    return f.save(p("fig3-7.png"))


# ══════════════ 图 3-8  结局判定活动图 ══════════════
def fig_3_8():
    f = Fig(1180, 1300)
    x = 470
    f.start(x, 46)
    act(f, x, 118, 540, 60, "judgeEnding(state, config)")
    act(f, x, 214, 560, 60, "list = config.endings.list（当前 19 条）")
    act(f, x, 310, 600, 60, "sorted = sortByPriority(list, endingPriorityOrder)")
    act(f, x, 418, 640, 76, ["for each e in sorted：", "if evaluateCondition(e.condition, state) → hits.push(e.id)"], size=20)
    f.diamond(x, 550, 320, 104)
    f.text(x, 550, "hits 非空？", size=23)
    # 是 → 取主/副结局
    f.arrow(x + 160, 550, 800, 550, size=14)
    yes_no(f, x + 210, 524, "是")
    act(f, 970, 550, 300, 76, ["main = hits[0]", "subs = hits[1..]"], size=20)
    f.arrow(970, 588, 970, 800, size=13)
    f.line(970, 800, x + 8, 800)
    f.arrow(x + 8, 800, x + 8, 828, size=12)
    # 否 → 无命中
    f.arrow(x - 160, 550, 150, 550, size=14)
    yes_no(f, x - 160, 524, "否")
    f.line(150, 550, 150, 700)
    act(f, 150, 740, 260, 76, ["main = null", "subs = []"], size=20)
    f.arrow(150, 778, 150, 806, size=12)
    f.line(150, 806, x - 8, 806)
    f.arrow(x - 8, 806, x - 8, 828, size=12)
    # 汇合点
    f.d.ellipse([(x - 8) * 2, 836 * 2, (x + 8) * 2, 852 * 2], fill=(0, 0, 0))
    f.arrow(x, 852, x, 892, size=13)
    act(f, x, 936, 540, 62, "终局：state.endingId = main", size=21)
    act(f, x, 1046, 600, 76, ["main 层：主/副结局逐个 unlockEnding()", "再 showEnding(主结局 + 副结局)"], size=20)
    f.arrow(x, 1084, x, 1130, size=13)
    f.end(x, 1154)
    f.note(30, 1206, "图：结局判定活动图（judgeEnding）— 按优先级遍历全部结局，首个命中为主结局，其余为副结局。")
    f.note(30, 1240, "注：evaluateCondition 支持 all / any 递归与 11 类原子条件；优先级方向由 balance.endingPriorityOrder")
    f.note(30, 1272, "控制（当前 asc，数值越小越优先）。命中集合为空时 main = null。")
    return f.save(p("fig3-8.png"))


# ══════════════ 图 4-1  好感阶段状态图 ══════════════
def fig_4_1():
    f = Fig(1680, 520)
    labels = [
        ("stranger", "陌生", "0 ≤ affinity < 12"),
        ("acquaintance", "认识", "12 ≤ affinity < 28"),
        ("friend", "熟悉", "28 ≤ affinity < 45"),
        ("close", "知交", "45 ≤ affinity < 60"),
        ("lover", "恋人", "affinity ≥ 60"),
    ]
    w, h, y = 210, 130, 110
    xs = [50, 380, 710, 1040, 1370]
    for (sid, name, rng), cx in zip(labels, xs):
        f.rect(cx, y, w, h, radius=24)
        f.text(cx + w / 2, y + 38, name, size=30, bold=True)
        f.text(cx + w / 2, y + 74, sid, size=21, fill=GRAY)
        f.text(cx + w / 2, y + 104, rng, size=19)
    for i in range(len(xs) - 1):
        x1 = xs[i] + w
        x2 = xs[i + 1]
        f.arrow(x1, y + 52, x2, y + 52, size=13)
        f.label((x1 + x2) / 2, y + 32, "好感 +Δ", size=18)
        f.arrow(x2 - 6, y + 96, x1 + 6, y + 96, dash=(8, 6), open_=True, size=12)
    f.label(330, y + 140, "好感 −Δ（事件代价 / 社交衰减）→ 阶段回退", size=18, fill=GRAY)
    f.start(24, y + 60, r=11)
    f.arrow(36, y + 60, xs[0], y + 60, size=12)
    f.note(30, 380, "图：好感度阶段状态图（relation.js）— 阶段阈值来自 config/characters.json 的 stages；存档只保存 affinity，阶段由阈值实时推导。")
    f.note(30, 414, "说明：changeAffinity(state, charId, Δ, config) 把好感钳制在 [0, affinityMax=100]，并回写 stage / lastTurn / met；")
    f.note(30, 448, "任一角色进入 lover（≥60）时，syncRomance() 把 player.romance 置为 dating，供恋爱结局判定。")
    return f.save(p("fig4-1.png"))


def fig_4_2():
    f = Fig(1560, 830)
    f.rect(120, 300, 250, 120, radius=24)
    f.text(245, 334, "idle", size=26, bold=True)
    f.text(245, 372, "未开启", size=19, fill=GRAY)
    f.rect(600, 300, 280, 120, radius=24)
    f.text(740, 334, "active", size=26, bold=True)
    f.text(740, 372, "推进中（step）", size=19, fill=GRAY)
    f.rect(1080, 150, 250, 120, radius=24)
    f.text(1205, 184, "done", size=26, bold=True)
    f.text(1205, 222, "本局走完", size=19, fill=GRAY)
    f.rect(1080, 470, 250, 120, radius=24)
    f.text(1205, 504, "broken", size=26, bold=True)
    f.text(1205, 542, "本局错过", size=19, fill=GRAY)
    f.start(60, 360, r=12)
    f.arrow(74, 360, 120, 360, size=12)
    f.arrow(370, 360, 600, 360, size=14)
    f.label(485, 334, "startIf 满足 且到达窗口", size=17)
    f.arrow(880, 340, 1080, 220, size=14)
    f.label(985, 258, "最后一步结算", size=17)
    f.arrow(880, 390, 1080, 500, size=14)
    f.label(990, 452, ["窗口过期 / 好感跌破", "无可选选项"], size=16)
    # active 自循环（上方）
    f.line(700, 300, 700, 252)
    f.line(700, 252, 780, 252)
    f.line(780, 252, 780, 300)
    f.arrow(780, 252, 780, 300, size=11)
    f.label(740, 232, "等待下一步（每回合 dueEvent 检查）", size=16)
    f.arrow(1205, 270, 1205, 330, size=12)
    f.end(1205, 352)
    f.arrow(1205, 590, 1205, 620, size=12)
    f.end(1205, 642)
    f.note(30, 690, "图：剧情线状态机（storyline.js）— 一条线 = 11 步（主线）或 3 步（支线）剧情事件；状态写入 state.storylines[lineId]。")
    f.note(30, 724, "说明：dueEvent() 按 priority 升序找第一条可推进的线；每步 window=[minTurn, maxTurn]、gate 校验好感/标记；")
    f.note(30, 758, "窗口过期、好感跌破 onBreak 阈值或无可选选项时置为 broken；走完最后一步置为 done。")
    return f.save(p("fig4-2.png"))


if __name__ == "__main__":
    for fn in [fig_3_4, fig_3_5, fig_3_6, fig_3_7, fig_3_8, fig_4_1, fig_4_2]:
        print(fn())
