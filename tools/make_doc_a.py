# -*- coding: utf-8 -*-
"""生成《核心引擎与集成——SCUSim 系统详细设计说明书（A 分工）》。"""
import os
import sys

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_helpers_a import (  # noqa: E402
    setup_styles, page_setup, add_page_number_footer, body, bullet, heading,
    caption, table, table_caption, figure, page_break, set_update_fields,
    add_toc_field, set_run_font,
)
from doc_a_part2 import ch4, ch5, ch6, appendix  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "docs", "详细设计-A", "figs")
OUT = os.path.join(ROOT, "docs", "详细设计-A", "核心引擎与集成-张婧钰.docx")


def fig_path(name):
    return os.path.join(FIG, name)


# ════════════════════════ 封面 ════════════════════════
def cover(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(20)
    r = p.add_run("文档编号：SCUSim-DD-A-001")
    set_run_font(r, size=12)

    for _ in range(4):
        doc.add_paragraph()

    def c(text, size, bold=True, cn="黑体", before=0, after=0):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.3
        r = p.add_run(text)
        set_run_font(r, cn, "Times New Roman", size, bold=bold)

    c("SCUSim 校园生活模拟器", 22, after=6)
    c("系统详细设计说明书", 36, before=10, after=10)
    c("（CSCI-1 主干 · CSCI-6 启动协调 · 整体集成）", 14)
    c("核心引擎与集成", 20, before=24, after=24)

    for _ in range(5):
        doc.add_paragraph()

    def rl(label, value):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.5
        r1 = p.add_run(label)
        set_run_font(r1, "宋体", size=12)
        r2 = p.add_run(value)
        set_run_font(r2, "宋体", size=12)

    rl("编制单位：", "四川大学计算机学院 2024 级《问题实战求解》课程小组")
    rl("编制人：", "张婧钰（成员 A）")
    rl("小组成员：", "张婧钰、黎筱钰、王伊童、刘亦含")
    rl("指导老师：", "刘宇")
    rl("版本：", "V1.0")
    rl("日期：", "2026 年 12 月")


# ════════════════════════ 修改记录 ════════════════════════
def mod_log(doc):
    heading(doc, "修改记录", 1)
    table(doc,
          ["版本", "日期", "编制人", "说明"],
          [["V1.0", "2026-12-04", "张婧钰",
            "首次编制。覆盖 A 分工的 CSCI-1 主干（rng / state / engine / ending / relation / storyline）、"
            "CSCI-6 启动协调（main.js）以及跨 CSCI 的整体集成；含接口关系、运行组织、类级详细设计、"
            "数据说明与需求可追踪性。"]],
          [2.0, 3.0, 2.6, 8.4], font_size=10)


# ════════════════════════ 目录 ════════════════════════
def toc(doc):
    heading(doc, "目  录", 1)
    outline = [
        (1, "1 范围"), (2, "1.1 标识"), (2, "1.2 CSCI 概述"), (2, "1.3 文档概述"),
        (1, "2 引用的文档"),
        (1, "3 CSCI 详细设计"),
        (2, "3.1 结构"), (3, "3.1.1 详细结构"), (3, "3.1.2 接口关系"), (3, "3.1.3 内部接口"),
        (2, "3.2 CSCI 运行组织"), (3, "3.2.1 启动与自动续玩"), (3, "3.2.2 回合推进"),
        (3, "3.2.3 事件派发"), (3, "3.2.4 选项结算"), (3, "3.2.5 弹窗队列与落盘时机"),
        (3, "3.2.6 结局判定"), (3, "3.2.7 整体集成与联调"),
        (2, "3.3 性能要求"), (2, "3.4 设计限制和约束"),
        (1, "4 CSCI 类详细设计"),
        (2, "4.1 RandomService"), (2, "4.2 GameStateRecord"), (2, "4.3 TurnEngine"),
        (2, "4.4 EndingJudge"), (2, "4.5 Relation"), (2, "4.6 Storyline"),
        (2, "4.7 AppCoordinator"),
        (1, "5 数据说明"), (2, "5.1 内部数据元素"), (2, "5.2 外部接口的数据元素"), (2, "5.3 版本与迁移"),
        (1, "6 需求可追踪性"),
        (1, "附录"), (2, "附录 A 术语、缩略语"), (2, "附录 B 配置 Schema（关键键）"),
        (2, "附录 C 单元测试覆盖"), (2, "附录 D 维护文档"),
    ]
    for level, text in outline:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Cm(0.0 + 0.62 * (level - 1))
        r = p.add_run(text)
        set_run_font(r, "黑体" if level == 1 else "宋体", "Times New Roman",
                     11.5 if level == 1 else 10.5, bold=(level == 1))
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    r = p.add_run("说明：本目录为章节大纲；页码可在 Word 中通过“引用 → 目录 → 自动目录”重新生成。")
    set_run_font(r, size=10.5)


# ════════════════════════ 第 1 章 ════════════════════════
def ch1(doc):
    heading(doc, "1 范围", 1)
    heading(doc, "1.1 标识", 2)
    body(doc, "【系统背景】SCUSim（SiChuan University Simulation）是一个“配置驱动、纯静态、无构建步骤”的回合制校园养成网页游戏。"
              "一局共 40 回合（1 回合 = 1 个月 = 1/5 学期，共 8 学期），每回合 4 点行动点；玩家在 17 个校园地点之间移动并执行 7 类行动，"
              "积累学识 / 社交 / 健康 / 金钱，经历固定事件、剧情线事件与随机事件，最终在 19 个结局中达成一种归宿。"
              "系统全部游戏数值与剧情内容来自 11 张 JSON 配置表，运行期间不访问网络、不使用数据库。")
    body(doc, "【适用的 CSCI】本说明书覆盖成员 A 负责的软件配置项及其软件单元，见表 1-1。")
    table_caption(doc, "表 1-1  本文档覆盖的 CSCI 与软件单元")
    table(doc,
          ["CSCI", "软件单元", "对应代码", "说明"],
          [["CSCI-1（主干）", "GameStateRecord 游戏状态数据记录", "src/core/state.js", "A 全权负责：状态结构、属性钳制、履历与日志"],
           ["CSCI-1（主干）", "RandomService 随机数服务", "src/core/rng.js", "A 全权负责：全系统唯一随机入口，可序列化"],
           ["CSCI-1（主干）", "TurnEngine 回合与行动引擎", "src/core/engine.js", "A 全权负责：回合推进、行动、地点、事件调度、考试与终局编排"],
           ["CSCI-1（主干）", "EndingJudge 结局判定", "src/core/ending.js", "A 全权负责：结局条件求值与优先级判定"],
           ["CSCI-1（主干）", "Relation 角色关系", "src/core/relation.js", "A 全权负责：好感、阶段、关系面板视图"],
           ["CSCI-1（主干）", "Storyline 剧情线状态机", "src/core/storyline.js", "A 全权负责：剧情线推进、断线与进度"],
           ["CSCI-6", "AppCoordinator 启动协调", "src/main.js", "A 全权负责：装配、路由、弹窗队列、落盘时机、音频调度"],
           ["整体集成", "接口契约与联调", "docs/CONTRACT.md、tests/", "A 负责契约冻结、跨模块接口核对、E2E 联调与门禁"]],
          [2.6, 4.6, 3.6, 5.2], font_size=9)
    body(doc, "配套的测试与文档同属 A 的分工范围：单元测试 tests/unit/a-engine.mjs（83 条断言）、tests/unit/a-main.mjs（15 条断言）、tests/unit/a-relation-storyline.mjs（32 条断言），"
              "真实浏览器 E2E tests/unit/a-browser-e2e.mjs（26 项）与 tests/unit/a-browser-characters.mjs；"
              "设计文档 docs/CONTRACT.md、docs/DESIGN.md、docs/角色系统.md、docs/恋爱线剧情总表.md 等。")

    heading(doc, "1.2 CSCI 概述", 2)
    body(doc, "【系统功能概述】SCUSim 的运行时由七个 CSCI 组成：CSCI-5 界面包负责全部人机界面，CSCI-6 启动协调负责装配与调度，"
              "CSCI-1 核心引擎承载全部游戏规则，CSCI-2 事件系统负责事件抽取与结算，CSCI-3 配置驱动负责 11 张配置表的加载与校验，"
              "CSCI-4 存储服务负责存档、图鉴与设置，CSCI-7 音频服务负责背景音乐与音效。")
    body(doc, "A 负责的两大功能域如下：")
    bullet(doc, "核心引擎编排（CSCI-1 主干）：负责“游戏时间怎么走、一次操作改变什么、什么时候弹出事件、什么时候结算考试、最后落到哪个结局”。"
                "具体包括回合推进与行动点管理、地点移动与地点行动约束、三档属性加成、低健康/破产/零健康等行动约束、"
                "月度收支与负债事件的优先派发、期末考试与论文判定的延迟结算、结局优先级判定，以及角色好感与剧情线状态机的推进。")
    bullet(doc, "启动协调（CSCI-6）：负责“把配置、状态、存储、界面、音频装到一起”。包括配置加载与 UI 装配、路由（主菜单 / 新游戏 / 继续 / 存档位 / 导入导出 / 设置）、"
                "弹窗串行队列（结算先、事件后、结局最后）、落盘时机控制、背景音乐随季节切换，以及刷新后的自动续玩。")
    body(doc, "两条功能域之外，A 还负责整体集成：冻结 CSCI 之间的接口契约（函数签名、返回结构、职责边界），"
              "统一弹窗关闭协议（done 回调 / onModalClosed / Promise 三选一），定义存档落盘时机，并以 E2E 用例锁定跨模块行为。")
    body(doc, "【CSCI 层次】A 负责的部分处在协调层与核心逻辑层：上层是 CSCI-5 界面包（通过 callbacks 调用 main），"
              "下层依赖 CSCI-2 事件系统与 B 负责的经济 / 学业 / 每周规则 / 效果模块，并读取 CSCI-3 配置、写入 CSCI-4 存储。"
              "依赖方向严格单向：CSCI-5 → CSCI-6 → CSCI-1／CSCI-2 → CSCI-3、CSCI-4（组件关系见图 3-2）。"
              "CSCI-1 全层禁止引用 DOM、LocalStorage、IndexedDB 与原生随机数，因此可在 Node 中脱离浏览器跑完整对局回归。")

    heading(doc, "1.3 文档概述", 2)
    body(doc, "【用途】本说明书用于描述 SCUSim 项目 A 分工模块的详细设计，作为代码实现、单元测试、集成联调与后续维护的设计基准。"
              "文档以《系统需求分析》（SCUSim-JS-0001）、《系统概要设计说明书》（SCUSim-JS-0003，V1.4）与《需求追踪与分工矩阵》为依据，"
              "CSCI 划分、软件单元编号与需求编号均对齐概要设计 V1.4。")
    body(doc, "【内容】本文档依次给出：模块结构与接口关系（第 3.1 节）；启动、回合推进、事件派发、选项结算、弹窗调度与结局判定的运行组织（第 3.2 节）；"
              "性能指标与设计约束（第 3.3、3.4 节）；七个软件单元的类级详细设计，含数据成员、数据结构、接口方法与算法（第 4 章）；"
              "内部与外部数据元素（第 5 章）；需求可追踪性（第 6 章）以及术语、配置 Schema、测试覆盖与维护文档（附录）。")


# ════════════════════════ 第 2 章 ════════════════════════
def ch2(doc):
    heading(doc, "2 引用的文档", 1)
    body(doc, "本文档引用下列文件：")
    table_caption(doc, "表 2-1  引用文档")
    table(doc,
          ["序号", "文档编号", "文档名称"],
          [["1", "SCUSim-JS-0001", "《我的大学四年，果然有 or 没问题！系统需求分析》（V3）"],
           ["2", "SCUSim-JS-0003", "《系统概要设计说明书》（V1.4，本文档的上级设计）"],
           ["3", "SCUSim-JS-0004", "《系统设计说明书》"],
           ["4", "SCUSim-DD-A-001", "本说明书（A 分工详细设计）"],
           ["5", "—", "《需求追踪与分工矩阵》（docs/需求追踪与分工矩阵.md）"],
           ["6", "—", "《架构任务分解》（docs/架构任务分解.md）"],
           ["7", "—", "A 分工任务书（docs/分工/A-核心引擎与集成.md）"],
           ["8", "—", "接口契约（docs/CONTRACT.md）"],
           ["9", "—", "角色系统设计（docs/角色系统.md）"],
           ["10", "—", "恋爱线剧情总表（docs/恋爱线剧情总表.md）"],
           ["11", "—", "随机事件总表（docs/随机事件总表.md）"],
           ["12", "—", "学业算分公式（docs/学业算分公式.md）"]],
          [1.4, 4.4, 9.6], font_size=9.5)


# ════════════════════════ 第 3 章 ════════════════════════
def ch3(doc):
    heading(doc, "3 CSCI 详细设计", 1)
    heading(doc, "3.1 结构", 2)
    heading(doc, "3.1.1 详细结构", 3)
    body(doc, "A 分工由七个软件单元组成。各单元均以 ES Module 组织，无类继承体系，采用“纯函数 + 共享 state”的函数式风格："
              "函数就地修改传入的 GameState 并返回统一结果对象，模块之间只通过显式 import 与参数传递协作，不持有全局可变状态"
              "（唯一的可变状态是 main.js 中持有的 rng 实例与弹窗队列）。")
    table_caption(doc, "表 3-1  A 分工模块结构")
    table(doc,
          ["模块", "源文件", "职责", "对外导出"],
          [["GameStateRecord", "src/core/state.js", "状态工厂、属性钳制、履历与日志、姓名校验",
            "createGameState / clampAttrs / pushHistory / pushLog / isValidName / clone"],
           ["RandomService", "src/core/rng.js", "可序列化 mulberry32 随机数发生器",
            "createRng(seed) → RNG"],
           ["TurnEngine", "src/core/engine.js", "回合推进、行动、地点、事件调度、考试与终局编排",
            "newGame / doAction / advance / resolvePendingEvent / buildViewModel / getEnding（共 14 个）"],
           ["EndingJudge", "src/core/ending.js", "结局条件求值与优先级判定",
            "sortByPriority / evaluateCondition / judgeEnding / evaluateEnding"],
           ["Relation", "src/core/relation.js", "角色好感、阶段推导、关系视图",
            "changeAffinity / stageAt / listRelations / ensureRelations 等 16 个（见 4.5）"],
           ["Storyline", "src/core/storyline.js", "剧情线状态机、断线判定、进度摘要",
            "dueEvent / onEventResolved / checkBreak / gateOk 等 15 个（见 4.6）"],
           ["AppCoordinator", "src/main.js", "装配、路由、弹窗队列、落盘时机、音频调度",
            "createController(deps) → { callbacks, start, … }"]],
          [3.0, 3.4, 4.4, 3.6], font_size=8.5)
    body(doc, "【类-需求分配表】表 3-2 给出各软件单元与需求条目的对应关系。")
    table_caption(doc, "表 3-2  类-需求分配表")
    table(doc,
          ["软件单元", "需求标识", "需求描述"],
          [["RandomService", "SRS 2.1 / 6.2", "回合推进中的随机判定；同种子可复现"],
           ["GameStateRecord", "SRS 1.1–1.4 / 7.2", "角色创建状态、属性与地点、履历与日志"],
           ["TurnEngine", "SRS 2.1 / 2.2 / 3.3 / 4.1 / 5.3 / 7.2", "回合与行动、三档加成与健康约束、负债优先事件、考试编排、剧情事件置入、地点移动"],
           ["EndingJudge", "SRS 6.1", "结局优先级判定与主/副结局"],
           ["Relation", "SRS 8.1", "好感度与关系阶段"],
           ["Storyline", "SRS 8.2 / 5.3", "剧情线推进、断线与进度"],
           ["AppCoordinator", "SRS 9.1 / 9.3 / 6.2 / 11.2", "启动、路由、弹窗调度、落盘、音频切换、读档续玩"]],
          [3.4, 5.0, 6.6], font_size=9)
    figure(doc, fig_path("fig3-1.png"), 14.6, "图 3-1  A 分工 CSCI 类结构图", max_height_cm=17)

    heading(doc, "3.1.2 接口关系", 3)
    body(doc, "A 分工模块与外部 CSCI 的接口关系见表 3-3。依赖方向严格单向：协调层只能向下调用核心层，核心层不得反向持有 UI / 存储对象；"
              "核心层与事件层之间只通过函数参数与 state 传递数据。")
    table_caption(doc, "表 3-3  外部接口关系")
    table(doc,
          ["名称", "标识符", "接口类型", "传送的数据", "来源 CSCI"],
          [["配置对象", "config", "共享数据结构", "11 张配置表合并后的索引对象（balance / actions / events / endings / characters / storylines / locations / courses 等）", "CSCI-3（D）"],
           ["存档服务", "storage", "异步函数调用", "saveGame(state)、loadGame()、saveGameSlot / loadGameSlot、listSlots、clearSlot、exportSaveFile、getSettings / saveSettings", "CSCI-4（D）"],
           ["界面回调", "callbacks", "回调集合", "onNewGame、onAction、onAdvance、onResolveEvent、onMoveLocation 等 22 个回调与 onModalClosed", "CSCI-5（C）"],
           ["音频服务", "audio", "函数调用", "playBgm(season)、playSfx(name)、apply(settings)", "CSCI-7"],
           ["随机数", "rng", "对象实例", "next()、int(min,max)、chance(p)、pick(arr)、getState()、setState(s)", "CSCI-1（A）"],
           ["事件系统", "eventManager.*", "函数调用", "checkFixedEvents、dueStorylineEvent、rollEvent、availableOptions、buildPending、resolveEvent、assignSideCast", "CSCI-2（B）"],
           ["经济规则", "economy.*", "函数调用", "settleMonthly、checkDebt、markDebtTriggered、applyActionEconomy", "CSCI-1（B）"],
           ["学业规则", "academy.*", "函数调用", "runFinalExam、checkWarning、judgeThesis、gradePoint", "CSCI-1（B）"],
           ["每周规则", "rhythm.*", "函数调用", "ensureWeekly、markEat、markGains、applyWeeklyRules、applySocialRules、checkDropout、brokeCheck、blockedByZeroHealth", "CSCI-1（B）"],
           ["效果结算", "effects.*", "间接调用（经事件/经济）", "applyEffects(state, effects, ctx) → { applied, changes }", "CSCI-1（B）"]],
          [2.4, 3.0, 2.6, 6.4, 2.2], font_size=8.5)
    figure(doc, fig_path("fig3-2.png"), 14.6, "图 3-2  CSCI-6 与相邻 CSCI 的接口关系图", max_height_cm=17)

    heading(doc, "3.1.3 内部接口", 3)
    body(doc, "A 分工模块内部的方法调用关系见表 3-4。所有函数均以 state 作为第一个显式参数，返回统一结果对象，"
              "失败时以 reason 字段说明原因；不使用异常控制流程（唯一例外是 JSON 解析等宿主 API 抛错，由调用方捕获）。")
    table_caption(doc, "表 3-4  内部接口")
    table(doc,
          ["名称", "标识符", "类/模块", "接口类型", "传送的数据"],
          [["新建对局", "newGame", "TurnEngine", "方法调用", "options, config, rng → { ok, state, message }"],
           ["行动可用性", "actionAvailability", "TurnEngine", "方法调用", "state, actionId, config → { ok, reason? }"],
           ["执行行动", "doAction", "TurnEngine", "方法调用", "state, actionId, config, rng → { ok, state, message }"],
           ["推进回合", "advance", "TurnEngine", "方法调用", "state, config, rng → { ok, state, monthly, settlement, pendingEvent, endingId, endingSubs }"],
           ["结算事件", "resolvePendingEvent", "TurnEngine", "方法调用", "state, choiceId, config, rng → { ok, result, settlement, thesis, line, brokenLines }"],
           ["视图构建", "buildViewModel", "TurnEngine", "方法调用", "state, config → { availability, actions, tierInfo, debtThreshold, relations, line, seed }"],
           ["结局查询", "getEnding", "TurnEngine", "方法调用", "state, config → { ok, endingId, subEndings }"],
           ["条件求值", "evaluateCondition", "EndingJudge", "方法调用", "cond, state, config → boolean"],
           ["结局判定", "judgeEnding", "EndingJudge", "方法调用", "state, config → { main, subs }"],
           ["好感变更", "changeAffinity", "Relation", "方法调用", "state, charId, delta, config → { changed, applied, before, after, stage, stageChanged }"],
           ["关系视图", "listRelations", "Relation", "方法调用", "state, config → RelationRow[]"],
           ["剧情线到期", "dueEvent", "Storyline", "方法调用", "state, config, rng → { eventId, lineId, stepIndex } | null"],
           ["事件后推进", "onEventResolved", "Storyline", "方法调用", "state, eventId, choiceId, config → { lineId, step, status, finished }"],
           ["断线检查", "checkBreak", "Storyline", "方法调用", "state, config → lineId[]"],
           ["界面装配", "createController", "AppCoordinator", "工厂函数", "deps → controller（callbacks / start / 调试句柄）"]],
          [2.6, 3.4, 3.0, 2.2, 5.6], font_size=8.5)

    heading(doc, "3.2 CSCI 运行组织", 2)
    heading(doc, "3.2.1 启动与自动续玩", 3)
    body(doc, "启动由 main.start() 编排，顺序为：并行加载 11 张配置表 → 读取本地设置（立绘、音量、减少动画）→ 创建音频服务并应用设置 → "
              "createApp 装配界面并挂载到 #app → 读取“上次停留画面”路由（title / game）→ 若配置 autoResume 且存在存档，则自动恢复对局。"
              "恢复时使用 state.rngState 调用 rng.setState()，保证读档后的随机序列与存档时完全一致。任一环节失败都会在 #app 内渲染错误页，而不是白屏。")
    figure(doc, fig_path("fig3-3.png"), 14.6, "图 3-3  启动与自动续玩顺序图（main.start）", max_height_cm=13)
    body(doc, "配置对象在启动时一次性加载并冻结；对局期间不再重新读盘，避免回合中途配置变化导致数值漂移。"
              "开发模式（URL 带 ?dev=1）会额外挂载调试面板并暴露 window.__scusim，正式访问不暴露该句柄。")

    heading(doc, "3.2.2 回合推进", 3)
    body(doc, "回合推进由 engine.advance(state, config, rng) 编排，调用顺序不可调换（表 3-5）。advance 就地修改 state，并把本回合产生的"
              "结算数据、待处理事件与结局 id 一并返回给协调层。")
    table_caption(doc, "表 3-5  回合推进顺序（advance）")
    table(doc,
          ["序号", "步骤", "调用/动作", "失败或提前返回"],
          [["1", "终局校验", "state.endingId 非空 → 返回 { ok:false, reason:'ended' }", "已终局不再推进"],
           ["2", "进入新回合", "turn+1；actionPoints = balance.actionPointsPerTurn；player.location = null（回地图）", "—"],
           ["3", "月度收支", "economy.settleMonthly(state, config)", "规则函数缺失时按 0 净额降级"],
           ["4", "空窗扣减", "applyIdleDecay()（balance.idleDecay 缺省时为空操作）", "—"],
           ["5", "每周规则", "rhythm.applyWeeklyRules(state, config, turn-1)：吃饭/固定开销/生活费/荒废", "—"],
           ["6", "社交衰减", "rhythm.applySocialRules(state, config)", "—"],
           ["7", "退学判定", "rhythm.checkDropout()：学识 ≤ 0 → ending_warning 并立即返回", "直接结束本局"],
           ["8", "剧情线断线", "storyline.checkBreak() → brokenLines", "—"],
           ["9", "负债判定", "economy.checkDebt()：触发则把事件 id 作为本回合优先事件", "—"],
           ["10", "补考", "若 academics.pendingExam 的上回合未结算则先 finishExam()", "—"],
           ["11", "事件派发", "enterTurn()（终局回合不派发）→ pendingEvent", "同刻至多 1 个"],
           ["12", "考试周", "若本回合为考试回合：有事件则挂起 pendingExam，否则 runFinalExam + checkWarning", "成绩延迟到事件结算后"],
           ["13", "终局", "若 turn ≥ 40：judgeThesisOnce + judgeEnding，写 endingId 与副结局", "—"],
           ["14", "收尾", "clampAttrs()、state.rngState = rng.getState()，返回汇总对象", "—"]],
          [1.2, 2.4, 7.6, 4.4], font_size=8.5)
    figure(doc, fig_path("fig3-4.png"), 12.2, "图 3-4  回合推进活动图（advance）", max_height_cm=19)
    body(doc, "推进过程中任何属性变化都立即经过 clampAttrs 钳制：学识 / 社交 / 健康落在 [0, 99]，金钱不设上下限但取整。"
              "advance 返回的 settlement 只在考试回合或补考时非空，main 负责把它排进弹窗队列。")

    heading(doc, "3.2.3 事件派发", 3)
    body(doc, "enterTurn(state, config, rng, debtEventId) 负责决定“本回合发生什么”。同一时刻至多产生 1 个 pendingEvent，优先级见表 3-6。"
              "若已有未结算事件则直接返回，避免覆盖玩家尚未处理的面板。")
    table_caption(doc, "表 3-6  事件派发优先级（enterTurn）")
    table(doc,
          ["优先级", "来源", "判定", "说明"],
          [["1", "固定事件", "eventManager.checkFixedEvents(state, config, { skipStoryline })",
            "社团招新、毕业论文、期末考试周等；命中即返回首个 id"],
           ["2", "负债事件", "economy.checkDebt() 返回的 eventId",
            "仅在无固定事件时胜出；胜出后才记录冷却，避免被固定事件抢占后白扣冷却"],
           ["3", "剧情线强制事件", "storyline.dueEvent(state, config, rng)",
            "按 priority 升序找第一条可推进的线；社交过低时按 skipChance 概率跳过本周"],
           ["4", "随机事件", "eventManager.rollEvent(state, config, rng)",
            "先判 randomEventBaseChance（0.85），再做地点/主题分层的轮盘赌抽取"],
           ["—", "无事件", "以上均未命中", "本回合不产生 pendingEvent"]],
          [1.6, 3.0, 6.2, 4.8], font_size=9)
    body(doc, "派发时还处理三件事：① 强制剧情线事件若写明了地点，会把玩家移动到对应地点，避免“人在宿舍、剧情在图书馆”的错位；"
              "② 若事件的选项全部被前置条件禁用，则跳过该事件（剧情线步骤直接判定 broken，避免每回合重复派发）；"
              "③ 事件带 charId 时调用 relation.markMet 把关系面板中的剪影点亮。")
    figure(doc, fig_path("fig3-5.png"), 12.0, "图 3-5  事件派发优先级活动图（enterTurn）", max_height_cm=19)

    heading(doc, "3.2.4 选项结算", 3)
    body(doc, "玩家点击选项后，main.onResolveEvent(choiceId) 调用 engine.resolvePendingEvent(state, choiceId, config, rng)。结算顺序为："
              "先令 eventManager.resolveEvent 复核选项并应用效果（effects.applyEffects 统一处理属性、金钱、标记、社团、好感与课程进度），"
              "随后由 engine 推进剧情线（storyline.onEventResolved）、同步恋爱状态（relation.syncRomance）、检查断线（storyline.checkBreak）；"
              "若当前是期末考试周事件，则在此刻调用 finishExam 计算成绩；若当前是毕业论文事件，则调用 judgeThesis 判定论文等级。")
    table_caption(doc, "表 3-7  resolvePendingEvent 返回字段")
    table(doc,
          ["字段", "类型", "含义", "使用方"],
          [["ok", "boolean", "是否结算成功", "main 判断是否渲染结果"],
           ["result", "object", "事件选项的结算结果（实际效果、角色 id 等）", "main 渲染事件结果与立绘"],
           ["message", "string", "给玩家看的结果文本", "main 显示在对话框"],
           ["settlement", "object|null", "期末考试结算（成绩、绩点、挂科）", "main 排入 showExam 弹窗"],
           ["thesis", "{score, level}|null", "毕业论文判定结果", "main 以 toast 提示等级"],
           ["line", "object|null", "剧情线推进结果（step / status / finished）", "main 提示“这条线走完了 / 断在这里”"],
           ["brokenLines", "string[]", "本次结算后中断的剧情线", "main 记录日志"]],
          [2.2, 3.0, 6.4, 4.0], font_size=9)
    figure(doc, fig_path("fig3-6.png"), 14.6, "图 3-6  选项结算顺序图（resolvePendingEvent）", max_height_cm=13)
    body(doc, "结算失败（如选项前置不满足）时不修改 state，main 依据 requires 生成可读原因（“学识不足（需要 12，现在 9）”），"
              "而不是笼统提示“选择无效”。结算成功后 main 立即 saveGame 落盘，保证崩溃或刷新后最多丢失一次未落盘操作。")

    heading(doc, "3.2.5 弹窗队列与落盘时机", 3)
    body(doc, "同一回合可能同时需要弹出“学期结算”与“事件”，终局还需要再弹“结局”。为保证不互相覆盖，main 实现串行弹窗队列："
              "queueModal(show) 入队，pumpModalQueue() 一次只展示队首，UI 通过 done 回调、callbacks.onModalClosed() 或返回 Promise 三者任一通知关闭；"
              "若 UI 忘记通知，main 在下一次交互前隐式关闭，保证队列不会永久卡住。")
    figure(doc, fig_path("fig3-7.png"), 11.0, "图 3-7  弹窗队列调度活动图（main.queueModal）", max_height_cm=16)
    body(doc, "落盘时机同样由协调层统一控制，避免各模块各自写盘造成状态不一致（表 3-8）。")
    table_caption(doc, "表 3-8  落盘与音频调度时机")
    table(doc,
          ["时机", "动作", "说明"],
          [["新游戏创建成功", "saveGame(state) + saveSettings({appearance})", "立即建立自动存档"],
           ["每次行动成功", "saveGame(state)", "行动结果落盘后再渲染"],
           ["每次事件结算成功", "saveGame(state)", "包含属性/好感/剧情线变化"],
           ["每次推进回合", "saveGame(state)", "考试结算与事件派发后落盘"],
           ["手动存档位", "saveGameSlot(state, slot)", "6 个手动槽位，槽 0 为自动存档"],
           ["导入存档", "saveGame(state)", "校验 format 与 state 字段后落盘"],
           ["换立绘 / 设置变更", "saveGame + saveSettings", "外观是纯展示字段，不参与结算"],
           ["进入考试弹窗", "audio.playBgm('exam')", "关闭后回到当前季节曲"],
           ["进入结局", "audio.playBgm('ending') + 烟花音效", "结局页展示主/副结局与图鉴"]],
          [2.8, 6.0, 6.8], font_size=9)

    heading(doc, "3.2.6 结局判定", 3)
    body(doc, "终局回合由 engine.advance 调用 ending.judgeEnding(state, config)：先按 balance.endingPriorityOrder 对 19 个结局排序"
              "（当前为 asc，数值越小越优先），再逐个求值条件，首个命中项为主结局，其余命中项为副结局。"
              "advance 只把 main 与 subs 写入返回值与 state.endingId；真正的图鉴解锁与结局页展示由 main.showEndingFor 完成。")
    table_caption(doc, "表 3-9  结局类别（当前 19 个）")
    table(doc,
          ["类别", "数量", "判定要点"],
          [["角色真结局", "6", "对应剧情线走完 + 好感达到 lover（≥60）"],
           ["角色温暖结局", "6", "好感达到 close（≥45）但未到 lover，或剧情线未完全走完"],
           ["保研", "1", "总绩点 ≥ 阈值 + 学识 ≥ 阈值（见 endings.json）"],
           ["学术之星 / 社交之星 / 富裕 / 健康", "4", "对应单项属性或绩点达到阈值"],
           ["退学警告", "1", "学识归零触发的 ending_warning（正常流程不出现，见 3.4 约束）"],
           ["普通毕业", "1", "default 兜底"]],
          [4.0, 1.6, 9.8], font_size=9)
    figure(doc, fig_path("fig3-8.png"), 11.5, "图 3-8  结局判定活动图（judgeEnding）", max_height_cm=17)

    heading(doc, "3.2.7 整体集成与联调", 3)
    body(doc, "A 作为集成负责人，按“契约冻结 → 接口核对 → 联调 → 门禁”四步推进：")
    bullet(doc, "契约冻结：在 docs/CONTRACT.md 中固定 config 结构、GameState 字段、引擎 API、回调签名与决策记录（D-01～D-19）。"
                "任何签名变更必须同 PR 更新契约，禁止“先改代码后补文档”。")
    bullet(doc, "接口核对：逐项核对 B 的 economy / academy / rhythm / effects / eventManager 与 C 的 showExam / showEvent 是否按契约交付；"
                "删除过渡适配层，engine 直接调用 B 的函数，避免双轨实现。")
    bullet(doc, "联调：以真实浏览器 E2E 覆盖“新建 → 行动 → 事件 → 考试 → 结局 → 读档 → 图鉴”的完整链路，"
                "并把跨模块问题固化为回归断言（如考试周先事件后成绩、读档后直接出结局）。")
    bullet(doc, "门禁：单元测试 + E2E + 配置校验全部通过才允许合并；A 的验收记录见 docs/验收/。")
    table_caption(doc, "表 3-10  集成门禁")
    table(doc,
          ["门禁", "命令", "当前结果"],
          [["引擎单元测试", "node tests/unit/a-engine.mjs", "83 / 83 通过"],
           ["协调层单元测试", "node tests/unit/a-main.mjs", "15 / 15 通过"],
           ["关系/剧情线单元测试", "node tests/unit/a-relation-storyline.mjs", "32 / 32 通过"],
           ["浏览器 E2E（主流程）", "node tests/unit/a-browser-e2e.mjs", "26 / 26 通过（含 9 张截图）"],
           ["浏览器 E2E（角色/剧情线）", "node tests/unit/a-browser-characters.mjs", "通过（迎新晚会、台词、好感、关系面板）"],
           ["冒烟与界面校验", "node tests/smoke.mjs / tests/verify_ui.mjs", "22 + 14 通过"],
           ["配置校验", "node tests/verify_rules.mjs 等 17 个 verify_* 脚本", "全部通过"]],
          [4.0, 6.4, 5.2], font_size=9)
    body(doc, "联调中修复的典型问题（已固化为回归）：① 考试周顺序错误（先出成绩后问复习）——advance 改为只记 pendingExam，成绩延后到事件结算；"
              "② 终局存档读档后只弹“无法推进：ended”——onLoadGame 检测 endingId 后直接展示结局；"
              "③ 本地静态服务器漏写 Content-Type 导致 ES Module 被拒绝加载；④ 考试弹窗与事件弹窗互相覆盖——引入弹窗队列。")

    heading(doc, "3.3 性能要求", 2)
    body(doc, "系统为单机网页游戏，性能瓶颈集中在启动加载与每回合结算。A 负责的模块均为纯计算，不涉及网络 IO；"
              "表 3-11 给出设计指标与实测结果（本地 Chrome / Edge，i5 级 CPU）。")
    table_caption(doc, "表 3-11  性能指标与实测")
    table(doc,
          ["指标", "设计目标", "实测/说明"],
          [["冷启动到主菜单", "≤ 3 s", "本地约 1.2 s（11 张配置表并行加载 + UI 装配）"],
           ["配置加载与校验", "≤ 800 ms", "11 张 JSON 合计约 400 KB，并行 fetch 后同步索引"],
           ["单回合引擎结算", "≤ 20 ms", "40 回合完整对局（含考试、事件）在 Node 中 < 1 s"],
           ["单次事件结算", "≤ 10 ms", "效果结算 + 好感/剧情线推进 + 履历写入"],
           ["界面渲染（单帧）", "≤ 200 ms", "renderState 只重建变化区域，列表使用文档片段"],
           ["自动存档写入", "≤ 300 ms", "IndexedDB 单条写入；LocalStorage 降级路径约 50 ms"],
           ["单局内存占用", "≤ 80 MB", "state 中履历/日志环形截断（各 60 条）"]],
          [4.6, 3.4, 7.6], font_size=9)

    heading(doc, "3.4 设计限制和约束", 2)
    body(doc, "A 分工模块的设计受以下约束，违者视为缺陷：")
    bullet(doc, "纯逻辑约束：CSCI-1 各单元禁止引用 DOM、LocalStorage、IndexedDB、window、document；因此可直接在 Node 中运行。")
    bullet(doc, "随机数唯一入口：全系统只能用 rng.js 的 createRng，core / events 中不得出现 Math.random；随机状态必须随存档序列化。")
    bullet(doc, "配置驱动：所有数值（回合数、行动点、阈值、倍率、结局条件）取自 config，代码中不得硬编码游戏数值。")
    bullet(doc, "状态单写者：GameState 只允许 core 模块写；main 只写 player.appearance（纯展示）与调用 API；UI 只读。")
    bullet(doc, "事件节流：同一时刻至多 1 个 pendingEvent；存在未结算事件时禁止行动与推进，避免状态分叉。")
    bullet(doc, "结算顺序固定：回合自增 → 月度收支 → 每周规则 → 退学 → 断线 → 负债 → 事件 → 考试 → 终局，顺序不可调换。")
    bullet(doc, "延迟结算：考试回合先派发“期末考试周”事件，成绩在事件结算后计算，保证“全力复习 / 佛系应考”真正影响成绩。")
    bullet(doc, "存档兼容：新增字段必须可缺省（ensureRelations / ensureStorylines 幂等补全），旧存档读入后不得崩溃。")
    bullet(doc, "ES Module 与零依赖：不使用打包器与第三方运行时库，node 与浏览器共用同一套源码。")
    bullet(doc, "可测试性：任何规则改动必须补充或更新单元测试；单元测试不得依赖浏览器环境。")


if __name__ == "__main__":
    doc = Document()
    setup_styles(doc)
    page_setup(doc)
    add_page_number_footer(doc)
    cover(doc)
    page_break(doc)
    mod_log(doc)
    page_break(doc)
    toc(doc)
    page_break(doc)
    ch1(doc)
    ch2(doc)
    ch3(doc)
    page_break(doc)
    ch4(doc)
    page_break(doc)
    ch5(doc)
    ch6(doc)
    page_break(doc)
    appendix(doc)
    set_update_fields(doc)
    doc.save(OUT)
    print("saved", OUT)
