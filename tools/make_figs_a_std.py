# -*- coding: utf-8 -*-
"""按教科书/模板 UML 规范重绘 A 分工详细设计说明书的 10 张插图。

风格约定（与 5CSCI 详细设计说明书模板中的 Rational Rose 风格一致）：
  · 白底黑线；类图中所有类框尺寸一致，三栏式（类名/属性/操作）
  · 包图采用模板中的文件夹标签 + 中心包加粗的放射状布局，依赖为虚线开放箭头
  · 顺序图每条消息的起点和终点均落在激活条上；同步调用实线实心箭头，返回虚线开放箭头
  · 活动图所有相邻活动节点之间必须有流向箭头；判定分支带 [守卫条件]
  · 状态图为圆角状态框 + 初始/终止标记，转换标注为 事件 [守卫] / 动作
  · 图内不再重复图题（图题由 Word 正文的题注给出）
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib_a import Fig, BLACK, GRAY, WHITE, YAHEI, YAHEI_B, SS  # noqa: E402
from PIL import ImageFont  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "详细设计-A", "figs_std")
os.makedirs(OUT, exist_ok=True)


def path(name):
    return os.path.join(OUT, name)


def font(size, bold=False):
    return ImageFont.truetype(YAHEI_B if bold else YAHEI, int(size * SS))


def txt(f, x, y, s, size=20, bold=False, fill=BLACK, anchor="mm", spacing=4):
    if isinstance(s, (list, tuple)):
        s = "\n".join(s)
    f.d.multiline_text((x * SS, y * SS), s, font=font(size, bold), fill=fill,
                       anchor=anchor, align="center", spacing=spacing * SS)


def left_txt(f, x, y, s, size=17, fill=BLACK, spacing=3):
    if isinstance(s, (list, tuple)):
        s = "\n".join(s)
    f.d.multiline_text((x * SS, y * SS), s, font=font(size), fill=fill,
                       anchor="lm", align="left", spacing=spacing * SS)


def left_block(f, x, ytop, s, size=12, spacing=1):
    """多行文本：以第一行为基准放在 ytop，避免压在分隔线上。"""
    if isinstance(s, (list, tuple)):
        s = "\n".join(s)
    n = s.count("\n") + 1 if isinstance(s, str) else 1
    lh = size + spacing + 3
    left_txt(f, x, ytop + (n - 1) * lh / 2, s, size, spacing=spacing)


# ---------------- UML 基本图元 ----------------
def klass(f, x, y, w, h, name, src, attrs, ops, bold=False):
    """尺寸统一的三栏式 UML 类框。"""
    h1, h2 = 60, 58
    h3 = h - h1 - h2
    f.rect(x, y, w, h, width=3 if bold else 2)
    f.line(x, y + h1, x + w, y + h1, width=2)
    f.line(x, y + h1 + h2, x + w, y + h1 + h2, width=2)
    txt(f, x + w / 2, y + 22, name, 19, bold=True)
    txt(f, x + w / 2, y + 46, src, 12, fill=GRAY)
    left_block(f, x + 10, y + h1 + 10, attrs, 12, 1)
    left_block(f, x + 10, y + h1 + h2 + 10, ops, 12, 1)
    return x + w / 2, y, x + w / 2, y + h


def pkg(f, x, y, w, h, label, bold=False, fs=18, tabw=54, tabh=20,
        label_in_tab=False):
    """模板风格包：左上角文件夹标签 + 主体框，包内仅写编号与名称。"""
    f.rect(x + 2, y - tabh, tabw, tabh, width=3 if bold else 2)
    f.rect(x, y, w, h, width=4 if bold else 2)
    if label_in_tab:
        txt(f, x + 2 + tabw / 2, y - tabh / 2, label, fs, bold=bold)
    else:
        txt(f, x + w / 2, y + h / 2, label, fs, bold=bold, spacing=2)


def dep(f, x1, y1, x2, y2):
    """模板风格依赖：虚线 + 开放箭头，不附带文字标签。"""
    f.arrow(x1, y1, x2, y2, dash=(8, 6), open_=True, size=12, width=2)


def poly_dep(f, pts, open_=True):
    for i in range(len(pts) - 2):
        f.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], dash=(8, 6))
    f.arrow(pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1],
            dash=(8, 6), open_=open_, size=12)


def act(f, cx, cy, w, h, s, size=19):
    f.action(cx, cy, w, h, s, size=size)


def decision(f, cx, cy, s, w=300, h=104, size=19):
    f.diamond(cx, cy, w, h)
    txt(f, cx, cy, s, size)


def merge(f, cx, cy, w=34, h=26):
    f.diamond(cx, cy, w, h, width=2)


def guard(f, x, y, s="是", size=16):
    f.label(x, y, "[%s]" % s, size=size)


def vflow(f, x, ya, yb, label=None, lx=None):
    """活动图主干上的竖向流向箭头。"""
    f.arrow(x, ya, x, yb, size=13)
    if label:
        guard(f, x + 22 if lx is None else lx, (ya + yb) / 2, label)


def hflow(f, xa, xb, y, label=None, ly=None):
    f.arrow(xa, y, xb, y, size=13)
    if label:
        guard(f, (xa + xb) / 2, y - 28 if ly is None else ly, label)


def activation(f, x, y1, y2, w=16):
    f.rect(x - w / 2, y1, w, y2 - y1, width=2, fill=WHITE)


def msg(f, x1, x2, y, label, num="", ret=False):
    f.arrow(x1, y, x2, y, dash=(8, 6) if ret else None,
            open_=ret, size=13)
    f.label((x1 + x2) / 2, y - 19, (num + "  " if num else "") + label, size=15)


def selfmsg(f, x, y1, y2, label, num=""):
    """自调用：终点必须回到该生命线的激活条边界。"""
    w = 74
    f.line(x + 8, y1, x + w, y1)
    f.line(x + w, y1, x + w, y2)
    f.arrow(x + w, y2, x + 8, y2, size=12)
    f.label(x + w + 128, (y1 + y2) / 2, (num + "  " if num else "") + label, size=14)


def state_node(f, x, y, w, h, name, sub):
    f.rect(x, y, w, h, radius=18, width=2)
    f.line(x + 14, y + 56, x + w - 14, y + 56, width=2)
    txt(f, x + w / 2, y + 28, name, 22, bold=True)
    txt(f, x + w / 2, y + 100, sub, 16, spacing=2)


def transition(f, x1, y1, x2, y2, label, lx, ly, dashed=False):
    f.arrow(x1, y1, x2, y2, dash=(8, 6) if dashed else None,
            open_=dashed, size=13)
    f.label(lx, ly, label, size=14)


# ============================================================
# 图 3-1  A 分工 CSCI 类结构图（所有类框统一尺寸）
# ============================================================
def fig_3_1():
    f = Fig(2200, 1180)
    W, H = 376, 186

    klass(f, 912, 30, W, H, "AppCoordinator", "«CSCI-6 · src/main.js»",
          "-config: Config\n-rng: RNG\n-modalQueue: Queue",
          "+start(): void\n+queueModal(show): void\n+callbacks: CallbackSet", bold=True)
    klass(f, 912, 300, W, H, "GameCore", "«CSCI-1 主干 · engine.js»",
          "-state: GameState\n-config: Config\n-rng: RNG",
          "+newGame(): void\n+advance(): Result\n+resolvePendingEvent(): Result", bold=True)
    f.arrow(1100, 216, 1100, 300, size=13)
    f.label(1270, 258, "«call» engine.*", size=16)

    # 组合关系：GameCore ◆—— A 内部五个模块
    f.line(1100, 486, 1100, 524, width=2)
    f.compose_diamond(1100, 540, 17)
    xs = [40, 460, 880, 1300, 1720]
    mods = [
        ("GameStateRecord", "«state.js»", "-state: GameState",
         "+createGameState()\n+clampAttrs()\n+pushHistory()"),
        ("RandomService", "«rng.js»", "-seed: number",
         "+createRng()\n+next()\n+getState()"),
        ("EndingJudge", "«ending.js»", "-config: Config",
         "+judgeEnding()\n+evaluateCondition()\n+sortByPriority()"),
        ("Relation", "«relation.js»", "-relations: Map",
         "+changeAffinity()\n+stageAt()\n+listRelations()"),
        ("Storyline", "«storyline.js»", "-lines: Map",
         "+dueEvent()\n+onEventResolved()\n+checkBreak()"),
    ]
    for x, m in zip(xs, mods):
        cx = x + W / 2
        f.arrow(1100, 557, cx, 650, size=12)
        f.line(1100, 557, 1100, 570, width=2)
        f.label(cx, 614, "1", size=16)
        klass(f, x, 650, W, H, *m)
    f.label(1600, 588, "组合：GameCore 持有并驱动", size=15, fill=GRAY)

    # B 规则模块：以包容纳五个同尺寸类框，GameCore 单向依赖该包
    pkg(f, 40, 890, 2050, 270, "B 规则模块（CSCI-2 / CSCI-1）",
        bold=False, fs=18, tabw=600, tabh=34, label_in_tab=True)
    bmods = [
        ("EventSystem", "«eventManager.js»", "-config: Config",
         "+rollEvent()\n+resolveEvent()"),
        ("EconomyRules", "«economy.js»", "-config: Config",
         "+settleMonthly()\n+checkDebt()"),
        ("Academy", "«academy.js»", "-config: Config",
         "+runFinalExam()\n+judgeThesis()"),
        ("Rhythm", "«rhythm.js»", "-config: Config",
         "+applyWeeklyRules()\n+checkDropout()"),
        ("Effects", "«effects.js»", "-config: Config",
         "+applyEffects()"),
    ]
    for x, m in zip(xs, bmods):
        klass(f, x, 930, W, H, *m)
    poly_dep(f, [(1288, 400), (2140, 400), (2140, 860), (2030, 890)])
    f.label(1900, 838, "«use» 规则接口（单向）", size=16)
    return f.save(path("fig3-1.png"))


# ============================================================
# 图 3-2  CSCI-6 与相邻 CSCI 的接口关系图
#         严格参照模板同位置的包图：文件夹标签、中心包加粗、放射状虚线依赖
# ============================================================
def fig_3_2():
    f = Fig(1800, 1040)
    # 中心包（被围绕者，粗框强调）
    pkg(f, 700, 445, 340, 100, "2 应用协调包\n（CSCI-6）", bold=True, fs=20, tabw=64, tabh=22)
    # 相邻包（模板风格：小标签 + 主体框，包内不画子类、不写副标题）
    pkg(f, 760, 60, 250, 80, "7 宿主\nindex.html · server.js", fs=16)
    pkg(f, 500, 190, 270, 80, "1 界面包\n（CSCI-5）", fs=17)
    pkg(f, 1300, 180, 260, 80, "6 存储包\n（CSCI-4）", fs=17)
    pkg(f, 1180, 430, 300, 90, "3 游戏核心包\n（CSCI-1）", fs=17)
    pkg(f, 1300, 700, 260, 80, "8 音频包\n（CSCI-7）", fs=17)
    pkg(f, 760, 880, 270, 80, "5 配置包\n（CSCI-3）", fs=17)
    pkg(f, 220, 700, 270, 80, "4 事件包\n（CSCI-2）", fs=17)

    # 依赖方向：使用者 → 被使用者，与模板一致
    dep(f, 810, 140, 740, 190)          # 7 宿主 → 1 界面
    dep(f, 635, 270, 780, 445)          # 1 界面 → 2 协调
    dep(f, 1040, 480, 1180, 480)        # 2 协调 → 3 核心
    dep(f, 1040, 455, 1300, 255)        # 2 协调 → 6 存储
    dep(f, 1040, 515, 1300, 735)        # 2 协调 → 8 音频
    dep(f, 1180, 505, 490, 715)         # 3 核心 → 4 事件
    dep(f, 1310, 520, 900, 880)         # 3 核心 → 5 配置
    return f.save(path("fig3-2.png"))


# ============================================================
# 图 3-3  启动与自动续玩顺序图
#         每条消息的起点/终点均落在激活条（矩形框）上
# ============================================================
def fig_3_3():
    f = Fig(2280, 1260)
    bottom = 1170
    boxes = [
        (40, 280, "1 浏览器宿主", "index.html"),
        (360, 320, "2 AppCoordinator", "main.js"),
        (740, 300, "3 ConfigLoader", "config/*.json"),
        (1100, 300, "4 Storage", "storage.js"),
        (1520, 260, "5 UI", "createApp / ui.js"),
        (1900, 260, "6 Audio", "audio.js"),
    ]
    xs = []
    for x, w, t, s in boxes:
        f.rect(x, 30, w, 92, width=2)
        txt(f, x + w / 2, 62, t, 21, bold=True)
        txt(f, x + w / 2, 96, s, 16, fill=GRAY)
        f.line(x + w / 2, 122, x + w / 2, bottom, dash=(8, 6))
        xs.append(x + w / 2)

    # 激活条：覆盖每条消息的到达时刻
    activation(f, xs[0], 160, 950)        # 宿主发起并在最后接收返回
    activation(f, xs[1], 185, 920)        # 协调者全程活动
    activation(f, xs[2], 250, 320)
    activation(f, xs[3], 360, 430)
    activation(f, xs[4], 470, 540)
    activation(f, xs[4], 725, 795)        # renderMenu() / renderState()
    activation(f, xs[5], 805, 870)        # playBgm()

    msg(f, xs[0], xs[1], 185, "start()", "1")
    msg(f, xs[1], xs[2], 250, "loadConfig()（并行加载 11 张配置表）", "1.1")
    msg(f, xs[2], xs[1], 320, "config（已冻结）", "1.2", ret=True)
    msg(f, xs[1], xs[3], 360, "getSettings() / loadGame()", "1.3")
    msg(f, xs[3], xs[1], 430, "settings / saveObject", "1.4", ret=True)
    msg(f, xs[1], xs[4], 470, "createApp(config, callbacks, appearance)", "1.5")
    msg(f, xs[4], xs[1], 540, "app（渲染句柄）", "1.6", ret=True)

    # opt 组合片段：自动续玩（自调用终点落在 AppCoordinator 激活条上）
    f.rect(330, 570, 760, 125, width=2)
    f.rect(330, 570, 330, 34, width=2)
    txt(f, 495, 588, "opt [autoResume ∧ hasSave]", 14)
    selfmsg(f, xs[1], 620, 660, "rng.setState(state.rngState)", "1.7")

    msg(f, xs[1], xs[4], 725, "renderMenu() / renderState()", "1.8")
    msg(f, xs[1], xs[5], 805, "onAudioChange(settings) → playBgm(season)", "1.9")
    msg(f, xs[1], xs[0], 875, "主菜单就绪（继续 / 新游戏 / 图鉴 / 设置）", "1.10", ret=True)
    return f.save(path("fig3-3.png"))


# ============================================================
# 图 3-4  回合推进活动图（advance）
# ============================================================
def fig_3_4():
    f = Fig(1400, 1980)
    x = 560
    f.start(x, 46)
    vflow(f, x, 60, 94)
    acts = [
        (126, 520, "advance(state, config, rng) 被调用"),
        (226, 520, "① turn + 1；AP = 4；location = null"),
        (326, 520, "② economy.settleMonthly() 月度收支"),
        (426, 520, "③ applyIdleDecay() 连续空窗扣减"),
        (526, 520, "④ rhythm.applyWeeklyRules() 每周规则"),
        (626, 520, "⑤ rhythm.applySocialRules() 社交衰减"),
    ]
    for i, (cy, w, s) in enumerate(acts):
        act(f, x, cy, w, 64, s, 19)
        if i < len(acts) - 1:
            vflow(f, x, cy + 32, acts[i + 1][0] - 32)
    vflow(f, x, 658, 686)

    decision(f, x, 738, "学识 ≤ 0 ?", 300, 104)
    act(f, 1120, 738, 400, 100, ["endingId = ending_warning", "记录退学履历后立即返回"], 18)
    hflow(f, 710, 920, 738, "是")
    vflow(f, 1120, 788, 830)
    f.end(1120, 845)

    vflow(f, x, 790, 852, "否")
    acts2 = [
        (884, 520, "⑥ storyline.checkBreak() 剧情线断线"),
        (984, 520, "⑦ economy.checkDebt() 负债判定"),
        (1084, 520, "⑧ 补算遗留的 pendingExam"),
        (1184, 520, "⑨ enterTurn() 事件派发（图 3-5）"),
    ]
    for i, (cy, w, s) in enumerate(acts2):
        act(f, x, cy, w, 64, s, 19)
        if i < len(acts2) - 1:
            vflow(f, x, cy + 32, acts2[i + 1][0] - 32)
    vflow(f, x, 1216, 1254)

    decision(f, x, 1306, "考试回合 ?", 300, 104)
    act(f, 1120, 1306, 420, 126,
        ["有 pendingEvent → 挂起 pendingExam", "否则 runFinalExam() + checkWarning()"], 17)
    hflow(f, 710, 910, 1306, "是")
    merge(f, x, 1480)
    f.line(1120, 1369, 1120, 1480)
    f.arrow(1120, 1480, 577, 1480, size=13)
    vflow(f, x, 1358, 1466, "否")

    vflow(f, x, 1494, 1534)
    decision(f, x, 1586, "终局回合 ?", 300, 104)
    act(f, 1120, 1586, 420, 126,
        ["judgeThesisOnce() + judgeEnding()", "写 endingId / 结算与副结局"], 18)
    hflow(f, 710, 910, 1586, "是")
    vflow(f, 1120, 1649, 1695)
    f.end(1120, 1710)

    vflow(f, x, 1638, 1704, "否")
    act(f, x, 1746, 640, 84,
        ["clampAttrs() · rng.getState() 写回", "返回 { settlement, pendingEvent, endingId }"], 18)
    vflow(f, x, 1788, 1845)
    f.end(x, 1860)
    return f.save(path("fig3-4.png"))


# ============================================================
# 图 3-5  事件派发优先级活动图（enterTurn）
# ============================================================
def fig_3_5():
    f = Fig(1360, 1840)
    x = 500
    f.start(x, 46)
    vflow(f, x, 60, 94)
    act(f, x, 126, 560, 64, "enterTurn(state, config, rng, debtEventId)", 19)
    vflow(f, x, 158, 198)

    decision(f, x, 250, "已有 pendingEvent ?", 340, 104)
    act(f, 1130, 250, 240, 70, "直接返回（同刻至多 1 个）", 17)
    hflow(f, 670, 1010, 250, "是")
    vflow(f, 1130, 285, 350)
    f.end(1130, 365)
    vflow(f, x, 302, 366, "否")

    act(f, x, 398, 560, 64, "checkFixedEvents()（skipStoryline）", 19)
    vflow(f, x, 430, 464)
    decision(f, x, 516, "固定事件命中 ?", 340, 104)
    act(f, 1130, 516, 240, 70, "eventId = 固定事件 id", 17)
    hflow(f, 670, 1010, 516, "是")
    merge(f, x, 620)
    f.line(1130, 551, 1130, 620)
    f.arrow(1130, 620, 517, 620, size=13)
    vflow(f, x, 568, 606, "否")

    vflow(f, x, 634, 658)
    decision(f, x, 710, "负债事件命中 ?", 340, 104)
    act(f, 1130, 710, 240, 84, ["eventId = debtEventId", "（胜出后才记冷却）"], 17)
    hflow(f, 670, 1010, 710, "是")
    merge(f, x, 820)
    f.line(1130, 752, 1130, 820)
    f.arrow(1130, 820, 517, 820, size=13)
    vflow(f, x, 762, 806, "否")

    vflow(f, x, 834, 858)
    decision(f, x, 910, "剧情线命中 ?", 360, 104)
    act(f, 1130, 910, 240, 84, ["eventId = 剧情线事件", "记录 lineId"], 17)
    hflow(f, 680, 1010, 910, "是")
    merge(f, x, 1020)
    f.line(1130, 952, 1130, 1020)
    f.arrow(1130, 1020, 517, 1020, size=13)
    vflow(f, x, 962, 1006, "否")

    vflow(f, x, 1034, 1068)
    act(f, x, 1100, 560, 64, "rollEvent() 随机抽取（轮盘赌 + 去重）", 19)
    vflow(f, x, 1132, 1158)
    decision(f, x, 1210, "随机命中 ?", 300, 104)
    act(f, 160, 1210, 240, 70, "本回合无事件", 18)
    hflow(f, 350, 280, 1210, "否")
    vflow(f, 160, 1245, 1325)
    f.end(160, 1340)
    vflow(f, x, 1262, 1308, "是")

    act(f, x, 1340, 580, 64, "findEvent + 剧情地点迁移（place）", 19)
    vflow(f, x, 1372, 1398)
    decision(f, x, 1450, "选项全部禁用 ?", 380, 104)
    act(f, 1130, 1450, 240, 84, ["跳过事件；", "剧情线 markBroken"], 17)
    hflow(f, 690, 1010, 1450, "是")
    vflow(f, 1130, 1492, 1555)
    f.end(1130, 1570)
    vflow(f, x, 1502, 1558, "否")

    act(f, x, 1600, 660, 84,
        ["buildPending() 生成 pendingEvent", "charId → relation.markMet()；写 log / history"], 18)
    vflow(f, x, 1642, 1730)
    f.end(x, 1745)
    return f.save(path("fig3-5.png"))


# ============================================================
# 图 3-6  选项结算顺序图
# ============================================================
def fig_3_6():
    f = Fig(2400, 1320)
    bottom = 1210
    boxes = [
        (20, 300, "1 UI（CSCI-5）", "ui.js"),
        (360, 300, "2 AppCoordinator", "main.js"),
        (700, 320, "3 GameCore", "engine.js"),
        (1060, 300, "4 EventSystem", "eventManager.js"),
        (1400, 300, "5 Effects", "effects.js"),
        (1740, 340, "6 Relation / Storyline", "relation.js · storyline.js"),
        (2120, 260, "7 Storage", "storage.js"),
    ]
    xs = []
    for x, w, t, s in boxes:
        f.rect(x, 30, w, 96, width=2)
        txt(f, x + w / 2, 62, t, 19, bold=True)
        txt(f, x + w / 2, 98, s, 15, fill=GRAY)
        f.line(x + w / 2, 126, x + w / 2, bottom, dash=(8, 6))
        xs.append(x + w / 2)

    # 激活条覆盖全部消息端点（含发送端与返回端）
    for i, y1, y2 in [(0, 200, 240), (0, 1045, 1170),
                      (1, 200, 1170), (2, 285, 900),
                      (3, 365, 650), (4, 465, 555),
                      (5, 545, 820), (6, 965, 1020)]:
        activation(f, xs[i], y1, y2)

    msgs = [
        (0, 1, "onResolveEvent(choiceId)", "1", False),
        (1, 2, "resolvePendingEvent(state, choiceId, config, rng)", "2", False),
        (2, 3, "resolveEvent(state, eventId, choiceId, config, rng)", "3", False),
        (3, 4, "applyEffects(state, effects, ctx)", "3.1", False),
        (4, 5, "changeAffinity(state, charId, Δ, config)", "3.1.1", False),
        (3, 2, "{ ok, result, message }", "3.2", True),
        (2, 5, "onEventResolved() · checkBreak() · syncRomance()", "4", False),
        (5, 2, "{ line, brokenLines }", "4.1", True),
        (2, 1, "{ result, settlement?, thesis?, line, brokenLines }", "5", True),
        (1, 6, "saveGame(state)（落盘）", "6", False),
        (1, 0, "renderState({ eventResult, relationDelta })", "7", True),
        (1, 0, "[考试 / 论文] queueModal(showExam) / toast(等级)", "8", True),
    ]
    ys = [200, 285, 365, 465, 545, 650, 730, 815, 895, 965, 1045, 1140]
    for (a, b, label, num, ret), y in zip(msgs, ys):
        msg(f, xs[a], xs[b], y, label, num, ret)
    return f.save(path("fig3-6.png"))


# ============================================================
# 图 3-7  弹窗队列调度活动图（main.queueModal）
# ============================================================
def fig_3_7():
    f = Fig(1300, 1300)
    x = 460
    f.start(x, 46)
    vflow(f, x, 60, 94)
    act(f, x, 126, 460, 64, "queueModal(show) 入队", 19)
    vflow(f, x, 158, 194)
    act(f, x, 226, 460, 64, "pumpModalQueue()", 19)
    vflow(f, x, 258, 288)

    decision(f, x, 340, "modalBusy ?", 300, 104)
    act(f, 1010, 340, 230, 70, "留在队列中等待", 18)
    hflow(f, 610, 895, 340, "是")
    vflow(f, 1010, 375, 440)
    f.end(1010, 455)
    vflow(f, x, 392, 468, "否")

    decision(f, x, 520, "队列为空 ?", 300, 104)
    act(f, 1010, 520, 230, 70, "无弹窗，返回", 18)
    hflow(f, 610, 895, 520, "是")
    vflow(f, 1010, 555, 620)
    f.end(1010, 635)
    vflow(f, x, 572, 632, "否")

    act(f, x, 664, 480, 64, "shift() 取队首；modalBusy = true", 18)
    vflow(f, x, 696, 730)
    act(f, x, 762, 480, 64, "show(done)：UI 弹出面板", 19)
    vflow(f, x, 794, 824)

    decision(f, x, 876, "收到关闭信号 ?", 380, 104)
    act(f, 980, 876, 300, 110,
        ["等待 done() / onModalClosed", "/ Promise；下次交互隐式关闭"], 15)
    hflow(f, 650, 830, 876, "否")
    merge(f, x, 1010)
    f.line(980, 931, 980, 1010)
    f.arrow(980, 1010, 477, 1010, size=13)
    vflow(f, x, 928, 996, "是")

    act(f, x, 1080, 540, 72,
        ["modalBusy = false", "回到 pumpModalQueue() 处理下一个"], 18)
    vflow(f, x, 1024, 1044)
    # 循环回边
    f.line(x, 1116, x, 1150)
    f.line(x, 1150, 90, 1150)
    f.line(90, 1150, 90, 226)
    f.arrow(90, 226, 220, 226, size=13)
    f.label(120, 700, "[循环]", size=16, fill=GRAY)
    return f.save(path("fig3-7.png"))


# ============================================================
# 图 3-8  结局判定活动图（judgeEnding）
# ============================================================
def fig_3_8():
    f = Fig(1260, 1360)
    x = 520
    f.start(x, 46)
    vflow(f, x, 60, 94)
    seq = [
        (126, 540, "judgeEnding(state, config)"),
        (222, 560, "list = config.endings.list（当前 19 条）"),
        (318, 620, "sorted = sortByPriority(list, endingPriorityOrder)"),
    ]
    for i, (cy, w, s) in enumerate(seq):
        act(f, x, cy, w, 64, s, 19)
        vflow(f, x, cy + 32, seq[i + 1][0] - 32 if i + 1 < len(seq) else 382)
    act(f, x, 424, 660, 84,
        ["for each e in sorted：", "if evaluateCondition(e.condition, state) → hits.push(e.id)"], 18)
    vflow(f, x, 466, 508)

    decision(f, x, 560, "hits 非空 ?", 320, 104)
    act(f, 1030, 560, 260, 76, ["main = hits[0]", "subs = hits[1..]"], 18)
    act(f, 140, 560, 260, 76, ["main = null", "subs = []"], 18)
    hflow(f, 680, 900, 560, "是")
    hflow(f, 360, 270, 560, "否")
    merge(f, x, 820, 34, 26)
    f.line(1030, 598, 1030, 820)
    f.arrow(1030, 820, 537, 820, size=13)
    f.line(140, 598, 140, 820)
    f.arrow(140, 820, 503, 820, size=13)  # 左分支框中心 140
    vflow(f, x, 833, 904)

    act(f, x, 936, 540, 64, "终局：state.endingId = main", 19)
    vflow(f, x, 968, 1004)
    act(f, x, 1046, 620, 84,
        ["main 层：主 / 副结局逐个 unlockEnding()", "再 showEnding(主结局 + 副结局)"], 18)
    vflow(f, x, 1088, 1155)
    f.end(x, 1170)
    return f.save(path("fig3-8.png"))


# ============================================================
# 图 4-1  好感度阶段状态图（relation.js）
# ============================================================
def fig_4_1():
    f = Fig(1800, 540)
    states = [
        ("陌生 stranger", "affinity ∈ [0, 12)"),
        ("认识 acquaintance", "affinity ∈ [12, 28)"),
        ("熟悉 friend", "affinity ∈ [28, 45)"),
        ("知交 close", "affinity ∈ [45, 60)"),
        ("恋人 lover", "affinity ∈ [60, 100]"),
    ]
    w, h, y = 280, 150, 160
    xs = [40, 390, 740, 1090, 1440]
    for (name, sub), x in zip(states, xs):
        state_node(f, x, y, w, h, name, sub)
    f.start(12, y + h / 2, r=11)
    f.arrow(23, y + h / 2, xs[0], y + h / 2, size=12)
    for i in range(4):
        x1, x2 = xs[i] + w, xs[i + 1]
        f.arrow(x1, y + 52, x2, y + 52, size=12)
        f.label((x1 + x2) / 2, y - 34, "好感 +Δ / 重算 stage", size=14)
        f.arrow(x2, y + 104, x1, y + 104, size=12)
        f.label((x1 + x2) / 2, y + 190, "好感 −Δ / 阶段回退", size=14)
    return f.save(path("fig4-1.png"))


# ============================================================
# 图 4-2  剧情线状态机（storyline.js）
#         严格按现代 UML 状态机图：
#           · 开始：实心圆；结束：UML 终止状态（双圈/靶心圆）
#           · 节点：圆角矩形状态框（状态名 + status 说明）
#           · 箭头：实心三角箭头，方向明确，自转换为闭合回边
#           · 文字：事件 [守卫] / 动作，统一放在箭头上方且不与节点重叠
# ============================================================
def fig_4_2():
    f = Fig(2000, 900)

    # ---- 状态节点 ----
    state_node(f, 150, 375, 300, 150, "空闲 idle", "status = idle")
    state_node(f, 650, 375, 340, 150, "推进中 active", "status = active / step")
    state_node(f, 1250, 180, 300, 150, "完成 done", "status = done")
    state_node(f, 1250, 570, 300, 150, "断线 broken", "status = broken")

    # ---- 开始与结束标记 ----
    f.start(70, 450, r=14)                      # 初态：实心圆
    f.arrow(84, 450, 150, 450, size=14)         # 初态 → idle
    FX, FY = 1800, 450
    f.end(FX, FY, r=18)                         # 终态：双圈靶心圆
    left_txt(f, FX + 34, FY, ["结束 end"], 17)

    # ---- idle → active ----
    f.arrow(450, 450, 650, 450, size=14)
    f.label(550, 335,
            "dueEvent() [startIf ∧ 窗口到达] / 创建 line，status=active", size=14)

    # ---- active 自转换 ----
    f.line(820, 375, 820, 250)
    f.line(820, 250, 960, 250)
    f.arrow(960, 250, 960, 375, size=14)
    f.label(890, 225, "onEventResolved() [next=stepId] / step++", size=14)

    # ---- active → done ----
    f.arrow(990, 410, 1250, 270, size=14)
    f.label(1060, 320,
            "onEventResolved() [next=@done ∨ 末步] / status=done", size=14)

    # ---- active → broken ----
    f.arrow(990, 490, 1250, 630, size=14)
    f.label(1060, 600,
            "checkBreak() [affinity < 阈值 连续 N 回合] / status=broken", size=14)

    # ---- done / broken → 结束（终态）----
    f.arrow(1550, 280, 1782, 438, size=14)
    f.arrow(1550, 620, 1818, 462, size=14)
    return f.save(path("fig4-2.png"))


if __name__ == "__main__":
    for fn in [fig_3_1, fig_3_2, fig_3_3, fig_3_4, fig_3_5,
               fig_3_6, fig_3_7, fig_3_8, fig_4_1, fig_4_2]:
        print(fn())
