# -*- coding: utf-8 -*-
"""生成 A 分工详细设计说明书插图（fig 3-1 ~ 4-2）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib_a import Fig, uml_class, caption, GRAY  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "详细设计-A", "figs")
os.makedirs(OUT, exist_ok=True)


def p(name):
    return os.path.join(OUT, name)


# ══════════════ 图 3-1  A 分工模块结构（类图） ══════════════
def fig_3_1():
    f = Fig(2150, 1120)
    # 顶部协调层
    uml_class(f, 770, 30, 600, "AppCoordinator（CSCI-6）", owner="A",
              methods="start() · callbacks.* · queueModal()", header_h=52, meth_h=64)
    # 核心引擎
    uml_class(f, 770, 240, 600, "GameCore（CSCI-1 主干）", owner="A",
              methods="newGame() · doAction() · advance()\nresolvePendingEvent() · getEnding()",
              header_h=52, meth_h=84)
    # 协调层 → 引擎
    f.arrow(1070, 158, 1070, 240, dash=(9, 6), open_=True, size=15)
    f.label(1148, 200, "engine.*", size=22)

    # 组合菱形
    f.compose_diamond(1070, 420, 14)
    f.line(1070, 388, 1070, 406, width=2)

    # A 内部模块行
    xs = [40, 460, 880, 1300, 1720]
    names = [
        ("GameStateRecord", "state.js", "createGameState()\nclampAttrs() · pushHistory()"),
        ("RandomService", "rng.js", "createRng()\nnext() · int() · getState()"),
        ("EndingJudge", "ending.js", "judgeEnding()\nevaluateCondition()"),
        ("Relation", "relation.js", "changeAffinity()\nstageAt() · checkBreak 辅助"),
        ("Storyline", "storyline.js", "dueEvent()\nonEventResolved()"),
    ]
    for x, (n, fn, m) in zip(xs, names):
        uml_class(f, x, 520, 390, "%s\n%s" % (n, fn), owner="A",
                  methods=m, header_h=78, meth_h=78)
        f.line(1070, 434, x + 195, 520, width=2)
        f.label(x + 195, 496, "1", size=20)
    # 组合说明
    f.label(1150, 466, "组合", size=19, fill=GRAY)

    # B 规则模块（依赖）
    bnames = [
        ("EventSystem", "eventManager.js", "rollEvent()\nresolveEvent()"),
        ("EconomyRules", "economy.js", "settleMonthly()\ncheckDebt()"),
        ("Academy", "academy.js", "runFinalExam()\njudgeThesis()"),
        ("Rhythm", "rhythm.js", "applyWeeklyRules()\ncheckDropout()"),
        ("Effects", "effects.js", "applyEffects()"),
    ]
    by = 830
    for x, (n, fn, m) in zip(xs, bnames):
        uml_class(f, x, by, 390, "%s\n%s" % (n, fn), owner="B",
                  methods=m, header_h=78, meth_h=64, dashed=False)
    # 依赖总线：从 GameCore 下沿经 A 行间隙下到 B 行
    f.line(865, 388, 865, 790, dash=(9, 6))
    f.line(235, 790, 1915, 790, dash=(9, 6))
    for x in xs:
        f.arrow(x + 195, 790, x + 195, by, dash=(9, 6), open_=True, size=14)
    f.label(620, 792, "依赖：调用 B 的规则接口（单向）", size=21)

    f.note(40, 1070, "说明：实心菱形为组合（GameCore 持有并驱动 A 的内部模块）；虚线为依赖调用；A 负责 CSCI-1 主干与 CSCI-6，B 负责五个规则/事件模块。")
    return f.save(p("fig3-1.png"))


# ══════════════ 图 3-2  接口关系（组件图） ══════════════
def component(f, x, y, w, h, title, sub, bold=False, sub_size=21):
    f.rect(x, y, w, h, width=3 if bold else 2)
    # 组件图标（左上角双矩形）
    f.rect(x - 12, y - 10, 46, 20)
    f.rect(x - 12, y - 10, 22, 20)
    f.text(x + w / 2, y + h * 0.36, title, size=27, bold=bold)
    f.text(x + w / 2, y + h * 0.72, sub, size=sub_size, fill=GRAY)


def fig_3_2():
    f = Fig(1720, 1000)
    component(f, 560, 60, 520, 92, "7 宿主", "index.html · server.js")
    component(f, 560, 210, 520, 92, "1 界面包（CSCI-5）", "ui.js · screens · CSS")
    component(f, 480, 360, 680, 100, "2 应用协调包（CSCI-6）", "main.js（A）", bold=True)
    component(f, 440, 520, 760, 100, "3 游戏核心包（CSCI-1）", "rng · state · engine · ending · relation · storyline")
    component(f, 1320, 470, 360, 92, "6 存储包（CSCI-4）", "storage.js")
    component(f, 1320, 660, 360, 92, "8 音频包（CSCI-7）", "audio.js")
    component(f, 960, 800, 380, 92, "5 配置包（CSCI-3）", "loader + 11 张 JSON")
    component(f, 40, 800, 380, 92, "4 事件包（CSCI-2）", "eventManager.js")

    # 依赖箭头
    f.arrow(820, 152, 820, 210, dash=(9, 6), open_=True, size=15)
    f.label(912, 181, "ES Module", size=21)
    f.arrow(820, 302, 820, 360, dash=(9, 6), open_=True, size=15)
    f.label(918, 331, "callbacks（IF-UI）", size=21)
    f.arrow(820, 460, 820, 520, dash=(9, 6), open_=True, size=15)
    f.label(930, 490, "engine.*（IF-ENG）", size=21)
    # 2 → 6
    f.arrow(1160, 388, 1320, 502, dash=(9, 6), open_=True, size=14)
    f.label(1248, 425, "IF-STO", size=21)
    # 2 → 8（绕存储包左侧）
    f.line(1160, 428, 1300, 428, dash=(9, 6))
    f.line(1300, 428, 1300, 706, dash=(9, 6))
    f.arrow(1300, 706, 1320, 706, dash=(9, 6), open_=True, size=14)
    f.label(1300, 600, "IF-AUD", size=20)
    # 3 → 4
    f.arrow(540, 620, 260, 800, dash=(9, 6), open_=True, size=14)
    f.label(372, 692, "IF-EVT", size=21)
    # 3 → 5
    f.arrow(1010, 620, 1120, 800, dash=(9, 6), open_=True, size=14)
    f.label(1088, 692, "IF-CFG", size=21)

    f.note(40, 918, "说明：带组件图标的矩形为 CSCI 组件；粗框为 A 负责的核心编排组件（CSCI-6、CSCI-1 主干）；虚线箭头为单向依赖/接口调用。")
    f.note(40, 950, "依赖方向严格自上而下（CSCI-5 → CSCI-6 → CSCI-1/CSCI-2 → CSCI-3、CSCI-4），不得逆向依赖与循环依赖。")
    f.note(40, 978, "IF-UI：callbacks 回调集    IF-ENG：engine.* 函数    IF-EVT：事件接口    IF-CFG：配置对象    IF-STO：存档接口    IF-AUD：音频接口")
    return f.save(p("fig3-2.png"))


# ══════════════ 图 3-3  启动与自动续玩（顺序图） ══════════════
def lifeline(f, x, y, w, title, sub, bottom):
    f.rect(x, y, w, 92)
    f.text(x + w / 2, y + 34, title, size=27)
    f.text(x + w / 2, y + 68, sub, size=22, fill=GRAY)
    f.line(x + w / 2, y + 92, x + w / 2, bottom, dash=(8, 6))
    return x + w / 2


def fig_3_3():
    f = Fig(2280, 1260)
    bottom = 1140
    xs = [
        lifeline(f, 40, 40, 300, "1 浏览器宿主", "index.html", bottom),
        lifeline(f, 400, 40, 320, "2 AppCoordinator", "main.js（A）", bottom),
        lifeline(f, 780, 40, 320, "3 ConfigLoader", "config/*.json", bottom),
        lifeline(f, 1160, 40, 300, "4 Storage", "storage.js", bottom),
        lifeline(f, 1520, 40, 300, "5 UI", "createApp / ui.js", bottom),
        lifeline(f, 1880, 40, 300, "6 Audio", "audio.js", bottom),
    ]
    Y = [200, 280, 360, 440, 520, 600, 690, 780, 870, 960, 1050]
    # 消息
    f.arrow(xs[0], Y[0], xs[1], Y[0], size=14)
    f.label((xs[0] + xs[1]) / 2, Y[0] - 22, "start()", size=21)
    f.arrow(xs[1], Y[1], xs[2], Y[1], size=14)
    f.label((xs[1] + xs[2]) / 2, Y[1] - 22, "loadConfig()：并行加载 11 张配置表", size=21)
    f.arrow(xs[2], Y[2], xs[1], Y[2], dash=(8, 6), open_=True, size=14)
    f.label((xs[1] + xs[2]) / 2, Y[2] - 22, "config（已索引）", size=21)
    f.arrow(xs[1], Y[3], xs[3], Y[3], size=14)
    f.label((xs[1] + xs[3]) / 2, Y[3] - 22, "getSettings() / loadGame()", size=21)
    f.arrow(xs[3], Y[4], xs[1], Y[4], dash=(8, 6), open_=True, size=14)
    f.label((xs[1] + xs[3]) / 2, Y[4] - 22, "settings / SaveObject", size=21)
    f.arrow(xs[1], Y[5], xs[4], Y[5], size=14)
    f.label((xs[1] + xs[4]) / 2, Y[5] - 22, "createApp({config, callbacks, appearance})", size=21)
    f.arrow(xs[4], Y[6], xs[1], Y[6], dash=(8, 6), open_=True, size=14)
    f.label((xs[1] + xs[4]) / 2, Y[6] - 22, "app（渲染句柄）", size=21)
    # 自调用：恢复存档
    f.rect(xs[1] + 10, Y[7] - 38, 540, 76)
    f.text(xs[1] + 280, Y[7], ["rng.setState(state.rngState)", "恢复存档并续玩"], size=20)
    f.arrow(xs[1] + 550, Y[7] + 20, xs[4], Y[8], size=14)
    f.label((xs[1] + 550 + xs[4]) / 2, Y[8] - 24, "renderMenu() / renderState()", size=21)
    f.arrow(xs[1], Y[9], xs[5], Y[9], size=14)
    f.label((xs[1] + xs[5]) / 2, Y[9] - 22, "onAudioChange(settings) · playBgm(season)", size=21)
    f.arrow(xs[4], Y[10], xs[0], Y[10], dash=(8, 6), open_=True, size=14)
    f.label((xs[4] + xs[0]) / 2, Y[10] - 24, "主菜单就绪（可继续 / 新游戏 / 图鉴 / 设置）", size=21)
    f.note(40, 1190, "图：启动与自动续玩顺序图（main.start）— 配置加载 → 偏好读取 → UI 装配 → 存档恢复 → 主菜单就绪")
    return f.save(p("fig3-3.png"))


if __name__ == "__main__":
    print(fig_3_1())
    print(fig_3_2())
    print(fig_3_3())
