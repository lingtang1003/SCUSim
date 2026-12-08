# -*- coding: utf-8 -*-
"""详细设计说明书 A：第 4~6 章与附录。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_helpers_a import (  # noqa: E402
    body, bullet, heading, table, table_caption, figure,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "docs", "详细设计-A", "figs")


def fp(name):
    return os.path.join(FIG, name)


def ch4(doc):
    heading(doc, "4 CSCI 类详细设计", 1)

    # ── 4.1 RandomService ─────────────────────────────
    heading(doc, "4.1 RandomService（唯一标识符：src/core/rng.js）", 2)
    heading(doc, "4.1.1 RandomService 接口和环境", 3)
    body(doc, "RandomService 是全系统唯一的随机数入口，被 TurnEngine（行动浮动、事件抽取、考试波动）、EventSystem（权重轮盘赌、"
              "相识圈洗牌）与 Academy（分数波动）调用。它不依赖任何其它模块，也不访问宿主环境；rng 实例由协调层创建并持有，"
              "在 newGame / doAction / advance / resolvePendingEvent 全过程复用同一实例，读档时用 setState 还原内部状态。")
    heading(doc, "4.1.2 RandomService 设计规格", 3)
    heading(doc, "4.1.2.1 public 数据成员", 4)
    body(doc, "本模块为函数式模块，无实例数据成员；对外导出的 createRng 即 public 接口。")
    heading(doc, "4.1.2.2 protected 数据成员", 4)
    body(doc, "无。")
    heading(doc, "4.1.2.3 private 数据成员", 4)
    table(doc, ["名称", "类型", "说明"],
          [["state", "uint32", "mulberry32 的内部状态，闭包私有，只能经 getState / setState 访问"]],
          [3.0, 3.0, 9.6], font_size=10)
    heading(doc, "4.1.2.4 数据结构", 4)
    body(doc, "RNG 对象为普通对象，字段均为函数：next / int / chance / pick / getState / setState / fork。"
              "内部状态是单个 32 位无符号整数，可直接写入 GameState.rngState 随存档持久化。")
    heading(doc, "4.1.2.5 接口规格详细设计", 4)
    table(doc, ["接口", "说明"],
          [["createRng(seed)", "用 uint32 种子创建发生器，返回 RNG 对象"],
           ["next()", "返回 [0,1) 浮点数，并推进内部状态"],
           ["int(min, max)", "返回闭区间 [min,max] 的整数；min>max 时返回 min"],
           ["chance(p)", "以概率 p 返回 true；p≤0 恒 false，p≥1 恒 true"],
           ["pick(arr)", "等概率返回数组一项；空数组返回 undefined"],
           ["getState()", "返回当前 32 位状态（序列化用）"],
           ["setState(s)", "还原内部状态（读档用），入参按 uint32 处理"],
           ["fork()", "用当前序列派生一个独立子发生器（测试与洗牌用）"]],
          [5.0, 10.6], font_size=9.5)
    heading(doc, "4.1.2.6 RandomService 方法", 4)
    heading(doc, "4.1.2.6.1 next()", 4)
    body(doc, "【功能说明】生成 [0,1) 均匀分布浮点数，并推进内部状态。")
    body(doc, "【算法】state ← state + 0x6D2B79F5（按 uint32 回绕）；t ← state；t ← imul(t ⊕ (t >>> 15), t | 1)；"
              "t ← t ⊕ (t + imul(t ⊕ (t >>> 7), t | 61))；返回 ((t ⊕ (t >>> 14)) >>> 0) / 4294967296。")
    body(doc, "【错误处理】无入参；状态始终按 32 位无符号整数处理，不会产生 NaN 或越界。")
    heading(doc, "4.1.2.6.2 int(min, max) / chance(p) / pick(arr)", 4)
    body(doc, "【算法】int 先对上下界取整，若 hi < lo 返回 lo，否则返回 lo + floor(next() × (hi − lo + 1))；"
              "chance 对 p 做边界短路（p ≤ 0 → false，p ≥ 1 → true），否则 next() < p；pick 对非数组或空数组返回 undefined，"
              "否则返回 arr[floor(next() × length)]。")
    body(doc, "【错误处理】参数非数值时按 0 处理；数组越界不会发生（floor 结果必落在 [0, length−1]）。")
    heading(doc, "4.1.2.6.3 getState() / setState(s) / fork()", 4)
    body(doc, "getState 返回 state >>> 0；setState 把入参按 >>> 0 写回；fork 先取一次 next() 乘以 2^32 作为子种子，再 createRng 派生新实例。"
              "引擎在每次成功操作后写回 state.rngState，读档时 setState 还原，从而保证“同存档 → 同后续随机序列”。")

    # ── 4.2 GameStateRecord ───────────────────────────
    heading(doc, "4.2 GameStateRecord（唯一标识符：src/core/state.js）", 2)
    heading(doc, "4.2.1 GameStateRecord 接口和环境", 3)
    body(doc, "GameStateRecord 定义游戏运行时唯一的可变状态对象 GameState，并提供属性钳制、履历/日志写入、状态克隆与姓名合法性校验。"
              "它被 TurnEngine、Relation、Storyline 与 B 的规则模块共同读写，是模块间数据交换的载体；本模块不依赖任何其它 core 模块，避免循环依赖。")
    heading(doc, "4.2.2 GameStateRecord 设计规格", 3)
    heading(doc, "4.2.2.1 public 数据成员", 4)
    body(doc, "无实例成员；导出常量 STATE_VERSION、DEFAULT_HISTORY_LIMIT、DEFAULT_LOG_LIMIT、NAME_MAX_LENGTH、NAME_PATTERN 与相关函数。")
    heading(doc, "4.2.2.2 protected 数据成员", 4)
    body(doc, "无。")
    heading(doc, "4.2.2.3 private 数据成员", 4)
    table(doc, ["名称", "类型", "说明"],
          [["DEFAULT_CLAMP", "object", "缺省钳制表：学识/社交/健康 [0,99]，金钱不钳制"],
           ["DEFAULT_MIN / DEFAULT_MAX", "number", "全局钳制缺省值 0 / 99"]],
          [3.4, 2.6, 9.6], font_size=10)
    heading(doc, "4.2.2.4 数据结构", 4)
    body(doc, "GameState 的完整字段见第 5.1 节。顶层字段包括：version、seed、rngState、turn、actionPoints、player、academics、"
              "pendingEvent、eventHistory、storylines、history、log、endingId；另有运行期辅助字段 __turnFlags（本回合行动标记）与 __monthFlow（当月流水）。"
              "player 下的 relations 由 relation.js 维护，storylines 由 storyline.js 维护，其余字段由 engine 写入。")
    heading(doc, "4.2.2.5 接口规格详细设计", 4)
    table(doc, ["接口", "说明"],
          [["createGameState(options)", "按 options 构造初始状态（不校验、不结算）"],
           ["clampAttrs(state, config)", "按配置钳制四项属性，返回 state"],
           ["pushHistory(state, entry, config)", "写结构化履历，环形上限 historyLimit（默认 60）"],
           ["pushLog(state, text, config)", "写玩家可见日志，环形上限 logLimit（默认 60）"],
           ["clone(state)", "深拷贝（structuredClone 优先，降级 JSON）"],
           ["isValidName(name)", "姓名合法性：1–12 字符，仅汉字或英文字母"]],
          [5.4, 10.2], font_size=9.5)
    heading(doc, "4.2.2.6 GameStateRecord 方法", 4)
    heading(doc, "4.2.2.6.1 clampAttrs(state, config)", 4)
    body(doc, "【功能说明】把属性钳制到配置区间并取整，避免任何结算把属性写成越界值。")
    body(doc, "【算法】读取 balance.attributeClamp；对 knowledge / social / health / money 逐项处理：先取整（Math.round），"
              "若该项配置为 [min,max] 数组则钳到区间；若配置为全局 {min,max} 则用全局区间；money 在未显式配置数组时不钳制（可为负）。"
              "非有限值按 0 处理。")
    body(doc, "【错误处理】config 缺失时使用 DEFAULT_CLAMP；属性键不存在则跳过，保证旧存档兼容。")
    heading(doc, "4.2.2.6.2 pushHistory / pushLog", 4)
    body(doc, "【功能说明】追加履历与日志，并做环形截断。")
    body(doc, "【算法】条目自动补 turn 字段后 push；若长度超过配置上限，从头部 splice 掉多余项。"
              "【错误处理】state 为空或 text 非字符串时直接返回。")
    heading(doc, "4.2.2.6.3 isValidName(name)", 4)
    body(doc, "【功能说明】校验角色姓名。规则为：去首尾空白后长度 1–12，且只允许汉字（\\u4e00–\\u9fa5）或英文字母。")
    body(doc, "【错误处理】非字符串按空串处理；数字、符号、空格与超长姓名均返回 false，由 newGame 返回 reason:'name'。")

    # ── 4.3 TurnEngine ────────────────────────────────
    heading(doc, "4.3 TurnEngine（唯一标识符：src/core/engine.js）", 2)
    heading(doc, "4.3.1 TurnEngine 接口和环境", 3)
    body(doc, "TurnEngine 是 CSCI-1 的编排核心：它不实现具体规则，而是按固定顺序调用 B 的规则模块与 A 的 state / ending / relation / storyline，"
              "把一次“玩家操作”或“进入下一周”翻译成对 GameState 的一系列修改，并把需要界面反馈的数据（月结、结算、待处理事件、结局）返回给协调层。"
              "所有函数就地修改 state，不新建状态对象（newGame 除外）。")
    heading(doc, "4.3.2 TurnEngine 设计规格", 3)
    heading(doc, "4.3.2.1 public 数据成员", 4)
    body(doc, "无实例成员；导出 ENGINE_DEFAULTS（默认回合数、行动点、每学期回合数、健康阈值、候选标签数）与 14 个函数。")
    heading(doc, "4.3.2.2 protected 数据成员", 4)
    body(doc, "无。")
    heading(doc, "4.3.2.3 private 数据成员", 4)
    table(doc, ["名称", "说明"],
          [["getBalance / getActions / findAction / findEvent / findFixedByCode", "从 config 取规则、行动与事件"],
           ["tierBonus / tierInfo", "三档加成的计算与展示信息"],
           ["applyTagModifiers", "开局叠加 3 个标签的属性修正"],
           ["applyStudyPenalty", "低健康学习惩罚（配置驱动）"],
           ["finishExam", "期末考试结算：runFinalExam + checkWarning + 组装 settlement"],
           ["buildPendingEvent", "调用事件系统生成 pendingEvent 并补 createdTurn"],
           ["enterTurn", "事件派发（固定 > 负债 > 剧情线 > 随机）"],
           ["applyIdleDecay", "连续 N 周未做对应行动时的属性扣减（配置缺省时为空操作）"],
           ["judgeThesisOnce", "毕业论文判定（幂等，事件跳过时终局兜底）"],
           ["getLocations", "读取地点表"]],
          [6.4, 9.2], font_size=9)
    heading(doc, "4.3.2.4 数据结构", 4)
    body(doc, "【输入】options = { name, gender, collegeId, attributes:{knowledge,social,health,money}, tags:string[3], appearance?, seed? }；"
              "config 为 11 张配置合并后的对象；rng 为 RandomService 实例。")
    body(doc, "【输出】统一结果对象：成功为 { ok:true, state, ...payload }，失败为 { ok:false, reason, message? }。"
              "advance 额外返回 monthly、weekly、settlement、pendingEvent、endingId、endingSubs、brokenLines、notices；"
              "resolvePendingEvent 额外返回 result、settlement、thesis、line、brokenLines。")
    heading(doc, "4.3.2.5 接口规格详细设计", 4)
    table(doc, ["接口", "说明"],
          [["newGame(options, config, rng)", "校验开局参数并创建对局，返回 { ok, state }"],
           ["actionAvailability(state, actionId, config)", "判定行动是否可执行，返回 { ok, reason? }"],
           ["doAction(state, actionId, config, rng)", "执行行动：扣 AP、效果、三档、惩罚、记录"],
           ["advance(state, config, rng)", "推进一个回合（顺序见表 3-5）"],
           ["resolvePendingEvent(state, choiceId, config, rng)", "结算当前事件的选项"],
           ["buildViewModel(state, config)", "生成只读视图（可用性、行动、档位、关系、剧情线）"],
           ["drawTagCandidates(config, rng, count=6)", "随机抽 6 个候选标签"],
           ["currentLocation / canEnterLocation / moveToLocation / availableActivities", "地点查询、进入校验、移动与可做行动"],
           ["getEnding(state, config)", "返回 { endingId, subEndings }"],
           ["evaluateEnding(state, config)", "兼容包装：只返回主结局 id"]],
          [6.4, 9.2], font_size=9)
    heading(doc, "4.3.2.6 TurnEngine 方法", 4)
    heading(doc, "4.3.2.6.1 newGame(options, config, rng)", 4)
    body(doc, "【功能说明】校验开局参数、构造 GameState、应用标签修正、初始化关系与剧情线，并派发第 1 回合的固定事件（社团招新）。")
    body(doc, "【算法】1) options 非对象 → reason:'options'；2) isValidName 失败 → reason:'name'；3) 四项属性之和必须等于 balance.attributePointTotal（20），"
              "否则 reason:'attributes'；4) collegeId 必须存在于 colleges.list；5) tags 必须恰好 3 个且都存在；6) createGameState；"
              "7) player.location = null（开局先在地图选地点）；8) 若配置 walletPerMoneyPoint 则把金钱点数兑换为初始资金；"
              "9) applyTagModifiers 叠加三标签修正并 clamp；10) relation.initRelations / storyline.initStorylines / rhythm.ensureWeekly；"
              "11) assignSideCast 记录 3 名“同届常碰到的人”；12) 写 creation / tags / side_cast 履历；13) enterTurn 派发第 1 回合事件；"
              "14) 写回 rngState，返回 { ok:true, state }。")
    body(doc, "【错误处理】全部校验失败均返回 reason，不抛异常；UI 依据 reason 给出可读提示（姓名、属性点、学院、标签）。")
    heading(doc, "4.3.2.6.2 actionAvailability(state, actionId, config)", 4)
    body(doc, "【功能说明】在不修改 state 的前提下判定某行动当前能否执行，UI 用它对按钮置灰并给出原因。")
    body(doc, "【算法】按表 4-4 顺序短路判定；任一条不满足即返回对应 reason。")
    table_caption(doc, "表 4-4  行动可用性判定顺序")
    table(doc, ["顺序", "判定", "reason"],
          [["1", "行动 id 是否存在于 actions.list", "unknown_action"],
           ["2", "钱包为负时只能做允许的行动（rhythm.brokeCheck）", "broke"],
           ["3", "健康为 0 时只能做能回健康的行动（rhythm.blockedByZeroHealth）", "zero_health"],
           ["4", "行动点是否足够（actionPoints ≥ cost）", "AP"],
           ["5", "当前地点是否允许该行动（locations.activities）", "not_here"],
           ["6", "健康 < healthRestrictThreshold(3) 时只允许锻炼/休息或能回健康的行动", "health"],
           ["7", "行动自身的 requiresHealth 门槛", "health"]],
          [1.4, 9.4, 4.8], font_size=9)
    body(doc, "【错误处理】config 中 action 不存在返回 unknown_action；地点未选（location=null）时 availableActivities 返回空数组，所有行动置灰为 not_here。")
    heading(doc, "4.3.2.6.3 doAction(state, actionId, config, rng)", 4)
    body(doc, "【功能说明】执行一次行动，就地修改 AP、属性、金钱、标记与履历。")
    body(doc, "【算法】1) actionAvailability 校验；2) 存在 pendingEvent 时返回 reason:'pending_event'（必须先结算事件）；"
              "3) 记录行动前属性快照；4) 扣 AP；5) economy.applyActionEconomy 应用行动效果与行动经济；"
              "6) 三档加成：按行动前 mainAttr 值取最高命中档的加成并加到 mainAttr；7) applyStudyPenalty 处理低健康学习惩罚；"
              "8) study 行动累加 studyActions；9) 标记本回合做过“学识/健康类”行动（供空窗扣减重置计数）；"
              "10) clampAttrs；11) rhythm.markEat / markGains 记录每周规则所需的“吃饭/涨属性”时钟；12) 写 log / history；13) 写回 rngState。")
    body(doc, "【错误处理】失败返回 { ok:false, reason, message } 且 state 不变（校验在所有修改之前完成）。")
    heading(doc, "4.3.2.6.4 advance(state, config, rng)", 4)
    body(doc, "【功能说明】推进一个回合，是游戏时间前进的唯一入口。")
    body(doc, "【算法】严格按表 3-5 的 14 步执行；其中第 11 步事件派发调用 enterTurn（见 4.3.2.6.5），"
              "第 12 步考试周先派发“期末考试周”事件，若产生 pendingEvent 则只记录 academics.pendingExam = {semester, turn}，"
              "成绩延后到事件结算时计算；若没有事件则立即 finishExam。终局回合（turn ≥ 40）不派发事件，直接 judgeThesisOnce + judgeEnding。")
    body(doc, "【错误处理】endingId 已存在时返回 reason:'ended'；规则模块缺失时按降级路径执行（如 settleMonthly 缺失按 0 净额）；"
              "始终 clampAttrs 后返回，保证不把越界值带给 UI。")
    heading(doc, "4.3.2.6.5 enterTurn(state, config, rng, priorityEventId)", 4)
    body(doc, "【功能说明】决定本回合的事件并生成 pendingEvent，同刻至多 1 个。")
    body(doc, "【算法】1) 若已有 pendingEvent 直接返回；2) checkFixedEvents（负债优先时 skipStoryline）取固定事件 id；"
              "3) 无固定事件则用 priorityEventId（负债）；4) 仍无则 dueStorylineEvent；5) 仍无则 rollEvent 随机抽取；"
              "6) 查事件定义，若事件写明地点且为强制剧情线，则把玩家移动到同校区的地点；7) availableOptions 若全部禁用则跳过（剧情线 markBroken）；"
              "8) buildPendingEvent 生成 pendingEvent；9) 负债事件胜出时 markDebtTriggered；10) 事件带 charId 则 relation.markMet；11) 写 log / history。")
    body(doc, "【错误处理】事件 id 在配置中找不到时直接返回（剧情线则 markBroken），不产生半成品 pendingEvent。")
    heading(doc, "4.3.2.6.6 resolvePendingEvent(state, choiceId, config, rng)", 4)
    body(doc, "【功能说明】结算当前 pendingEvent 的选项，并触发依赖本事件的延迟结算（考试、论文）与关系/剧情线推进。")
    body(doc, "【算法】1) 无 pendingEvent → reason:'no_pending'；2) eventManager.resolveEvent 复核选项并应用效果（失败不修改 state）；"
              "3) 清空 pendingEvent、clampAttrs、写 choice 履历；4) 若 academics.pendingExam 属于本回合，则 finishExam 计算成绩并删除标记；"
              "5) 若当前事件是毕业论文事件，则 judgeThesisOnce；6) relation.syncRomance、storyline.onEventResolved、storyline.checkBreak；"
              "7) 写回 rngState，返回 result / settlement / thesis / line / brokenLines。")
    body(doc, "【错误处理】选项不存在或前置不满足时返回 reason，不改变 state；事件系统缺失返回 event_manager_unavailable。")
    heading(doc, "4.3.2.6.7 buildViewModel / drawTagCandidates", 4)
    body(doc, "【功能说明】buildViewModel 为表现层生成只读快照：可用性 availability、行动列表 actions（带 enabled/reason）、三档信息 tierInfo、"
              "负债阈值 debtThreshold、关系列表 relations、当前剧情线摘要 line、种子 seed；读取前会幂等补全 relations / storylines（旧存档兼容）。"
              "drawTagCandidates 用 Fisher–Yates 洗牌从 tags.list 抽 6 个候选，同一 rng 状态得到同一批，保证“换一批”可复现。")
    heading(doc, "4.3.2.6.8 地点接口", 4)
    body(doc, "currentLocation 返回当前地点对象（未选地点返回 null）；canEnterLocation 校验地点存在与 requiresHealth；moveToLocation 不消耗行动点，"
              "写入 player.location 与 move 履历；availableActivities 返回当前地点允许的行动 id 列表（地点未配置 activities 时返回 null 表示不限制）。")

    # ── 4.4 EndingJudge ───────────────────────────────
    heading(doc, "4.4 EndingJudge（唯一标识符：src/core/ending.js）", 2)
    heading(doc, "4.4.1 EndingJudge 接口和环境", 3)
    body(doc, "EndingJudge 只读 state，不修改任何字段；被 TurnEngine 在终局回合调用，也被 main 在“读档已判结局”时调用以重建主/副结局。"
              "结局条件全部来自 config/endings.json，代码中不写死任何阈值。")
    heading(doc, "4.4.2 EndingJudge 设计规格", 3)
    heading(doc, "4.4.2.1 public 数据成员", 4)
    body(doc, "无实例成员；导出 sortByPriority、evaluateCondition、judgeEnding、evaluateEnding。")
    heading(doc, "4.4.2.2 protected 数据成员", 4)
    body(doc, "无。")
    heading(doc, "4.4.2.3 private 数据成员", 4)
    table(doc, ["名称", "说明"],
          [["ctxOf(state)", "把 state 投影为条件求值上下文（attrs/player/academics/tags/flags/history/relations/storylines）"],
           ["num(v, d)", "数值兜底"]],
          [4.0, 11.6], font_size=10)
    heading(doc, "4.4.2.4 数据结构", 4)
    body(doc, "Ending { id, name, priority, condition }；condition 支持 all / any 递归与 negate 取反。"
              "judgeEnding 返回 { main: string|null, subs: string[] }。")
    heading(doc, "4.4.2.5 接口规格详细设计", 4)
    table(doc, ["接口", "说明"],
          [["sortByPriority(list, config)", "按 endingPriorityOrder（asc/desc）返回排序副本，不改原数组"],
           ["evaluateCondition(cond, state, config)", "递归求值单个条件，未知类型 console.warn 后返回 false"],
           ["judgeEnding(state, config)", "返回 { main, subs }"],
           ["evaluateEnding(state, config)", "只返回主结局 id"]],
          [6.0, 9.6], font_size=9.5)
    heading(doc, "4.4.2.6 EndingJudge 方法", 4)
    table_caption(doc, "表 4-5  结局条件类型")
    table(doc, ["type", "含义", "命中规则"],
          [["attributeAtLeast", "属性下限", "attrs[key] ≥ value"],
           ["gpaAtLeast", "总绩点下限", "academics.totalGpa ≥ value"],
           ["warningTrue", "学业警告", "academics.warning 为真（可 negate）"],
           ["flagEquals", "标记相等", "String(flags[key]) === String(value)"],
           ["tagIncludes", "包含标签", "player.tags 含 tagId"],
           ["collegeIs", "学院", "player.collegeId === collegeId"],
           ["eventDone", "事件已发生", "eventHistory 含 eventId"],
           ["relationAtLeast", "好感下限", "relations[charId].affinity ≥ value"],
           ["lineStatus", "剧情线状态", "storylines[lineId].status === status"],
           ["lineDone", "剧情线走完", "storylines[lineId].status === 'done'"],
           ["default", "兜底", "恒真（普通毕业）"],
           ["all / any", "组合", "全部满足 / 任一满足（可递归）"]],
          [3.6, 3.6, 8.4], font_size=9)
    body(doc, "judgeEnding 的算法：取 endings.list → sortByPriority → 逐个 evaluateCondition，命中者按顺序入 hits → main = hits[0]，subs = hits[1..]。"
              "优先级方向为 asc 时数值越小越优先；未配置时按 desc 兼容旧配置。")

    # ── 4.5 Relation ──────────────────────────────────
    heading(doc, "4.5 Relation（唯一标识符：src/core/relation.js）", 2)
    heading(doc, "4.5.1 Relation 接口和环境", 3)
    body(doc, "Relation 负责 6 名可攻略角色的好感度、关系阶段与关系面板数据。静态角色数据来自 config/characters.json（D 校验结构、B 负责内容），"
              "运行时状态写入 state.player.relations。本模块不 import 其它 core 模块，避免与 effects / eventManager 形成环依赖。")
    heading(doc, "4.5.2 Relation 设计规格", 3)
    heading(doc, "4.5.2.1 public 数据成员", 4)
    body(doc, "无实例成员；导出 DEFAULT_AFFINITY_MAX、DEFAULT_STAGE 与 16 个函数。")
    heading(doc, "4.5.2.2 protected 数据成员", 4)
    body(doc, "无。")
    heading(doc, "4.5.2.3 private 数据成员", 4)
    table(doc, ["名称", "说明"],
          [["ensureEntry(state, charId)", "取或补全某角色的关系条目（affinity / stage / met / lastTurn）"],
           ["charactersOf(config)", "读取并过滤 characters.list"]],
          [5.4, 10.2], font_size=10)
    heading(doc, "4.5.2.4 数据结构", 4)
    body(doc, "state.player.relations[charId] = { affinity:number, stage:string, met:boolean, lastTurn:number }；"
              "阶段不写入存档的展示字段，而是由 characters.json 的 stages 阈值实时推导（改配置后旧档自动重算）。"
              "当前 6 名角色的阶段阈值为：陌生 0、认识 12、熟悉 28、知交 45、恋人 60（上限 100）。")
    heading(doc, "4.5.2.5 接口规格详细设计", 4)
    table(doc, ["接口", "说明"],
          [["charactersOf / findCharacter / affinityMax", "角色表、按 id 查找、好感上限（balance.affinityMax）"],
           ["stagesOf / stageAt", "阶段表（按 at 升序）与“好感 → 阶段”映射"],
           ["ensureRelations / initRelations", "幂等补全 / 新局重置关系表"],
           ["affinityOf / stageOf", "读取好感与阶段"],
           ["changeAffinity(state, charId, delta, config)", "好感增减并回写 stage / met / lastTurn"],
           ["hasMet / markMet", "是否遇见 / 标记已遇见"],
           ["syncRomance(state, config)", "任一角色到 lover 时把 player.romance 置为 dating"],
           ["listRelations(state, config)", "关系面板列表（见过的在前，按好感降序）"],
           ["snapshotAffinity / diffAffinity", "结算前后的好感快照与差分（main 用于显示 +8 之类的提示）"]],
          [6.6, 9.0], font_size=9)
    heading(doc, "4.5.2.6 Relation 方法", 4)
    body(doc, "changeAffinity 的算法：查角色 → 取上限 max → 取 or 建条目 → before = affinity → delta 取整 → "
              "after = clamp(before + delta, 0, max) → 写回 affinity → 计算阶段迁移（stageChanged）→ 标记 met 与 lastTurn → "
              "返回 { changed, applied, before, after, stage, stageChanged, char }。")
    body(doc, "listRelations 按“见过的在前、好感降序、id 升序”排序，返回字段含 id / name / gender / role / title / intro / college / affinity / max / "
              "stage / stageName / met / portrait / silhouette / lineId / likedEvents，UI 直接用其渲染关系面板，不需要二次加工。")
    body(doc, "syncRomance 遍历全部角色，若任一阶段 id 为 lover 且 player.romance 不是 dating，则置为 dating 并返回 true；只写不撤，"
              "兼容旧事件直接写 romance 的写法。")
    figure(doc, fp("fig4-1.png"), 14.6, "图 4-1  好感度阶段状态图（relation.js）", max_height_cm=8)

    # ── 4.6 Storyline ─────────────────────────────────
    heading(doc, "4.6 Storyline（唯一标识符：src/core/storyline.js）", 2)
    heading(doc, "4.6.1 Storyline 接口和环境", 3)
    body(doc, "Storyline 是剧情线状态机：每条线是一串带回合窗口与前置条件的剧情步骤，每步绑定一个事件；玩家的选项可以改变下一步走向，"
              "走完最后一步为 done，窗口过期 / 好感跌破 / 无可选选项为 broken。它被 TurnEngine 在 enterTurn（派发）与 resolvePendingEvent（推进）中调用，"
              "通过 config/storylines.json 配置，12 条线（6 条主线各 11 步、6 条支线各 3 步）。")
    heading(doc, "4.6.2 Storyline 设计规格", 3)
    heading(doc, "4.6.2.1 public 数据成员", 4)
    body(doc, "无实例成员；导出 STATUS（idle / active / done / broken）与 15 个函数。")
    heading(doc, "4.6.2.2 protected 数据成员", 4)
    body(doc, "无。")
    heading(doc, "4.6.2.3 private 数据成员", 4)
    table(doc, ["名称", "说明"],
          [["linesOf / findLine / stepsOf", "剧情线表、按 id 查找、步骤表"],
           ["entryOf(state, lineId)", "取线状态条目"]],
          [5.6, 10.0], font_size=10)
    heading(doc, "4.6.2.4 数据结构", 4)
    body(doc, "配置：Line { id, charId, name, priority, startIf, onBreak, steps[] }；Step { id, eventId, window:[min,max], gate, next }。"
              "状态：state.storylines[lineId] = { step, status, since, lastTurn, lowTurns }。"
              "gate 支持 flag / notFlag / relationAtLeast / college / minTurn / maxTurn。")
    heading(doc, "4.6.2.5 接口规格详细设计", 4)
    table(doc, ["接口", "说明"],
          [["linesOf / findLine / statusOf / currentStep", "读取线与当前步骤"],
           ["initStorylines / ensureStorylines", "新局初始化 / 幂等补全（旧存档迁移）"],
           ["meetingSkipChance", "社交过低时“本周见不到人”的概率"],
           ["gateOk", "前置条件求值"],
           ["dueEvent(state, config, rng)", "本回合是否有剧情线要强制触发"],
           ["onEventResolved(state, eventId, choiceId, config)", "事件结算后推进步骤（含 next 分支）"],
           ["checkBreak(state, config)", "好感跌破底线时断线"],
           ["markBroken(state, lineId, config)", "主动标记断线"],
           ["activeLineSummary / progressOf", "UI 摘要 / 单线进度"]],
          [6.4, 9.2], font_size=9)
    heading(doc, "4.6.2.6 Storyline 方法", 4)
    body(doc, "dueEvent 的算法：按 priority 升序遍历 12 条线；对每条线按需初始化条目；跳过 done / broken；startIf 不满足则跳过；"
              "取当前步骤，若步骤窗口未到则跳过，若窗口已过则置 broken；gate 不满足则跳过；若步骤未绑定事件则直接 step+1；"
              "社交低于阈值时按 skipChance 概率跳过本周；命中则返回 { eventId, lineId, stepIndex }，同一时刻只返回一条。")
    body(doc, "onEventResolved 的算法：若事件属于某条线，则按 choiceId 查 next 分支（@break / @done / stepId）；"
              "推进 step，若已到末尾则 status=done；若命中 @break 则 status=broken；返回 { lineId, step, status, finished }。")
    body(doc, "checkBreak 的算法：对每条 active 线，若 affinity < onBreak.affinityBelow 连续 onBreak.forTurns 回合，则置 broken；返回断线的 id 列表。")
    figure(doc, fp("fig4-2.png"), 13.0, "图 4-2  剧情线状态机（storyline.js）", max_height_cm=12)

    # ── 4.7 AppCoordinator ────────────────────────────
    heading(doc, "4.7 AppCoordinator（唯一标识符：src/main.js，CSCI-6）", 2)
    heading(doc, "4.7.1 AppCoordinator 接口和环境", 3)
    body(doc, "AppCoordinator 是协调层唯一同时接触 engine、storage 与 ui 的模块。它由 createController(deps) 工厂创建，"
              "deps 注入 loader / storage / engine / createRng / createApp / doc / rootEl / autoResume；模块顶层不访问 DOM，"
              "因此 Node 可直接 import 做单元测试。浏览器入口在文件末尾检测 document，存在则创建控制器并 start()。")
    heading(doc, "4.7.2 AppCoordinator 设计规格", 3)
    heading(doc, "4.7.2.1 public 数据成员", 4)
    body(doc, "返回的 controller 暴露：callbacks（22 个回调 + onModalClosed）、start()、_getState()、_getConfig()、_hasSave()、_getApp()、_getRng()。"
              "下划线开头的 getter 仅供调试面板与测试使用。")
    heading(doc, "4.7.2.2 protected 数据成员", 4)
    body(doc, "无。")
    heading(doc, "4.7.2.3 private 数据成员", 4)
    table(doc, ["名称", "类型", "说明"],
          [["state", "GameState|null", "当前对局状态"],
           ["config", "object|null", "启动时加载的配置"],
           ["rng", "RNG|null", "本局唯一的随机数实例"],
           ["hasSave", "boolean", "是否存在可继续的存档"],
           ["app", "object|null", "UI 句柄（createApp 返回值）"],
           ["modalQueue / modalBusy", "Array<function> / boolean", "串行弹窗队列"],
           ["actionSeq", "number", "行动序号，供 UI 切换场景背景"],
           ["appearanceId", "string", "当前立绘 id（纯展示）"],
           ["audio", "object", "音频服务实例"]],
          [4.2, 4.6, 6.8], font_size=9)
    heading(doc, "4.7.2.4 数据结构", 4)
    body(doc, "回调契约（表 4-8）是 CSCI-5 与 CSCI-6 之间唯一的数据通道。UI 不直接调用 engine / storage，"
              "所有游戏操作都通过 callbacks 进入 main，再由 main 调用引擎与存储。")
    table_caption(doc, "表 4-8  回调契约（callbacks）")
    table(doc, ["回调", "触发时机", "参数 / 返回"],
          [["onNewGame(opts)", "六步向导完成", "name/gender/collegeId/attributes/tags/appearance/seed"],
           ["onLoadGame / onLoadSlot(slot)", "继续游戏 / 读取存档位", "无 / slot"],
           ["onSave / onSaveSlot(slot)", "手动保存", "无 / slot"],
           ["onOpenSaveSlots / onOpenLoadSlots", "打开存/读档面板", "无"],
           ["onDeleteSlot(slot)", "删除存档位", "slot"],
           ["onAction(actionId)", "点击行动", "actionId"],
           ["onAdvance()", "进入下一周", "无"],
           ["onResolveEvent(choiceId)", "选择事件选项", "choiceId"],
           ["onMoveLocation(id)", "地图上点地点", "locationId"],
           ["onDialogueDone()", "台词播放完毕", "无"],
           ["onChangeAppearance(id)", "换立绘", "appearanceId"],
           ["onExport / onImport(file)", "导出 / 导入 .scusim", "无 / File"],
           ["onOpenGallery / onOpenSettings / onOpenMap / onOpenMenu", "打开图鉴 / 设置 / 地图 / 菜单", "无"],
           ["onAudioChange(settings)", "音量或开关变化", "{bgm, sfx, muted}"],
           ["onModalClosed()", "UI 关闭弹窗", "无（通知队列前进）"]],
          [6.0, 4.6, 5.0], font_size=8.5)
    heading(doc, "4.7.2.5 接口规格详细设计", 4)
    table(doc, ["接口", "说明"],
          [["createController(deps)", "依赖注入工厂，返回 controller"],
           ["start()", "加载配置与设置、装配 UI、恢复路由与存档、挂载主菜单"],
           ["onNewGame(opts)", "创建对局、落盘、渲染并弹出首回合事件"],
           ["onLoadGame() / onLoadSlot(slot)", "读档、还原 rng、处理已判结局与未结算事件"],
           ["onAction(actionId)", "调用 engine.doAction，落盘并渲染"],
           ["onAdvance()", "调用 engine.advance，处理结算/事件/结局"],
           ["onResolveEvent(choiceId)", "调用 engine.resolvePendingEvent，渲染结果并排队结算"],
           ["onMoveLocation(id)", "调用 engine.moveToLocation"],
           ["onExport / onImport", "导出 / 导入 .scusim 存档"],
           ["onOpenGallery / onOpenSettings", "图鉴与设置面板"]],
          [6.2, 9.4], font_size=9)
    heading(doc, "4.7.2.6 AppCoordinator 方法", 4)
    body(doc, "start()：loadConfig → getSettings → 音频应用 → createApp({config, callbacks, appearance}) → 读取路由（title/game）→ "
              "若 autoResume 且存在存档则 onLoadGame，否则 renderMenu。同时劫持 app.showExam 注入考试 BGM 与结束后恢复季节曲，"
              "劫持 app.showEnding 播放结局曲与烟花音效。")
    body(doc, "onNewGame(opts)：engine.newGame 校验失败时按 reason 给出可读提示（姓名 / 属性点 / 学院 / 标签）；成功后写存档与设置、"
              "记录路由为 game、渲染界面，若第 1 回合已生成固定事件则立即弹出。")
    body(doc, "onLoadGame()：loadGame → 还原 rng（state.rngState）→ renderState → 若 state.endingId 非空则用 judgedEndingOf 重建主/副结局并直接展示（读档回到终局存档）；"
              "否则若有 pendingEvent 则入队恢复事件弹窗。")
    body(doc, "onAdvance()：若已终局则直接展示结局；若未选地点、存在未结算事件或回合已到上限，给出提示或兜底；否则调用 eng.advance，"
              "落盘后按返回值依次排队：结算（若有）→ 事件（若有）→ 结局（若终局）。")
    body(doc, "onResolveEvent(choiceId)：引擎结算成功后计算属性差分与好感差分，渲染事件结果，通知队列关闭，"
              "随后按返回值排队 showExam（考试周）、toast（论文等级）与剧情线状态提示；结算失败时用 requires 生成可读原因。")
    body(doc, "onAction(actionId)：先让弹窗队列前进（隐式关闭），存在 pendingEvent 时提示先处理事件，再调用 doAction；"
              "失败按 reason 给出提示（AP 不够 / 健康限制 / 需先处理事件）。")
    body(doc, "存档与导入导出：onExport 生成 .scusim JSON 并通过临时 <a download> 下载；onImport 校验 format 与 state 字段后写回并渲染；"
              "onOpenSaveSlots / onOpenLoadSlots 通过 storage.listSlots 展示 6 个手动槽位 + 自动存档。")
    body(doc, "错误处理：所有回调都先判空（state / app），失败以 showError 或 toast 反馈；存储写入异常时提示改用导出备份；"
              "启动失败在 #app 内渲染错误页而不是白屏。")


def ch5(doc):
    heading(doc, "5 数据说明", 1)
    heading(doc, "5.1 内部数据元素", 2)
    body(doc, "表 5-1 列出 A 分工模块读写的内部数据元素。所有字段均可 JSON 序列化，随存档持久化。")
    table_caption(doc, "表 5-1  内部数据元素")
    table(doc, ["数据元素", "类型", "初始值", "说明"],
          [["state.version", "string", "'1.0.0'", "状态结构版本"],
           ["state.seed", "number", "开局种子", "随机种子；同种子可复现"],
           ["state.rngState", "uint32", "首回合 rng 状态", "每次操作后写回，读档还原"],
           ["state.turn", "number", "1", "当前回合（1–40）"],
           ["state.actionPoints", "number", "4", "本回合剩余行动点"],
           ["state.player.name / gender / collegeId", "string", "创建参数", "角色基本信息"],
           ["state.player.attributes", "{knowledge,social,health,money}", "按分配", "四项属性；金钱可为负"],
           ["state.player.tags", "string[3]", "创建参数", "三个标签"],
           ["state.player.location", "string|null", "null", "当前地点 id；null 表示停在地图"],
           ["state.player.appearance", "string", "''", "立绘 id（纯展示）"],
           ["state.player.club / romance / flags", "string|null / string / object", "null / 'none' / {}", "社团、恋爱状态、剧情标记"],
           ["state.player.idle / idleYear", "{knowledge,health} / number", "{0,0} / 1", "连续空窗计数（D-18）"],
           ["state.player.relations", "object", "{}", "好感表，由 relation.js 维护"],
           ["state.academics", "object", "见 4.2", "学期成绩、绩点、论文、学习计数、挂科"],
           ["state.pendingEvent", "object|null", "null", "待处理事件 { eventId, options, resolved, createdTurn }"],
           ["state.eventHistory", "string[]", "[]", "已发生事件 id，供“已发生”条件与去重"],
           ["state.storylines", "object", "{}", "剧情线状态，由 storyline.js 维护"],
           ["state.history / log", "object[] / string[]", "[]", "结构化履历 / 玩家日志（各 ≤60）"],
           ["state.endingId", "string|null", "null", "已判定的主结局"],
           ["state.__turnFlags", "object", "{}", "本回合是否做过学识/健康类行动"],
           ["state.__monthFlow", "object", "{}", "当月收支流水（由 economy 维护）"]],
          [5.4, 4.4, 3.2, 5.6], font_size=8.5)
    heading(doc, "5.2 外部接口的数据元素", 2)
    body(doc, "【SaveObject】storage 持久化的对象：{ version: SAVE_VERSION, savedAt, state, gallery }；读档时校验 version 并迁移。"
              "【ViewModel】buildViewModel 的返回：{ availability, actions, tierInfo, flags, monthly, debtThreshold, seed, relations, line }。"
              "【统一结果对象】{ ok, state?, reason?, message?, ...payload }，所有引擎函数遵循同一约定。")
    table_caption(doc, "表 5-2  配置表统计（当前仓库）")
    table(doc, ["配置", "内容"],
          [["balance.json", "回合数 40、行动点 4、学期 5 回合、考试回合 8 次、随机事件基础概率 0.85、去重窗口 5、三档加成、"
                           "每周规则、社交规则、结局优先级 asc 等"],
           ["actions.json", "7 类行动（学习/社团/锻炼/兼职/社交/休息/吃饭）"],
           ["events.json", "固定事件 3 + 随机事件 156"],
           ["events-characters.json", "固定事件 1 + 角色剧情事件 81"],
           ["endings.json", "19 个结局（6 真 + 6 温暖 + 7 其他）"],
           ["characters.json", "6 名可攻略角色，阶段阈值 0/12/28/45/60"],
           ["storylines.json", "12 条剧情线（6 主线 × 11 步 + 6 支线 × 3 步）"],
           ["locations.json", "17 个地点（江安 / 望江）"],
           ["courses.json", "公共课 + 各学院专业课"],
           ["colleges.json", "8 个学院及事件偏向"],
           ["tags.json", "12 个标签及属性修正"]],
          [4.6, 11.0], font_size=9)
    heading(doc, "5.3 版本与迁移", 2)
    body(doc, "state.version 当前为 1.0.0，SAVE_VERSION 由存储层独立维护；新增字段均要求“可缺省 + 幂等补全”："
              "relation.ensureRelations 与 storyline.ensureStorylines 会在读取视图或读档时补齐缺失条目，"
              "不会覆盖已有数据，因此旧存档读入后可直接继续。跨版本迁移（版本号递增与 migrateSave）由 D 在存储层实现，A 侧只保证字段缺省安全。")


def ch6(doc):
    heading(doc, "6 需求可追踪性", 1)
    body(doc, "使用表 6-1 的格式建立需求与软件单元/接口的映射。主责单元为直接实现该需求的单元，参与单元为在本需求中被调用或提供数据的单元。")
    table_caption(doc, "表 6-1  需求、接口规格映像表")
    table(doc, ["需求标识", "需求名称", "主责软件单元", "参与软件单元"],
          [["SRS 1.1–1.4", "角色创建（姓名/性别/学院/属性/标签）", "TurnEngine、GameStateRecord、AppCoordinator", "Relation、Storyline、RandomService"],
           ["SRS 2.1", "回合推进（40 回合）", "TurnEngine、AppCoordinator", "RandomService"],
           ["SRS 2.2", "行动执行与三档加成", "TurnEngine", "GameStateRecord、RandomService、AppCoordinator"],
           ["SRS 3.1 / 3.2", "日常收支与额外收支", "TurnEngine（编排）、AppCoordinator（落盘）", "GameStateRecord"],
           ["SRS 3.3", "负债事件处理", "TurnEngine（优先事件派发）", "—"],
           ["SRS 4.1 / 4.3", "期末考试与绩点结算", "TurnEngine（延迟结算）", "RandomService、AppCoordinator"],
           ["SRS 4.2", "挂科判定与学业警告", "TurnEngine（接线 checkWarning）", "—"],
           ["SRS 4.5", "毕业论文判定", "TurnEngine（事件后判定 + 终局兜底）", "AppCoordinator"],
           ["SRS 5.1 / 5.2", "随机事件与选项结算", "TurnEngine（派发与编排）", "GameStateRecord、RandomService、Storyline、AppCoordinator"],
           ["SRS 5.3", "剧情线事件置入", "Storyline、TurnEngine", "Relation"],
           ["SRS 6.1", "结局判定", "EndingJudge", "TurnEngine、GameStateRecord、AppCoordinator"],
           ["SRS 6.2", "可复现随机", "RandomService", "TurnEngine、AppCoordinator"],
           ["SRS 7.2", "地点移动与地点行动", "TurnEngine", "GameStateRecord、AppCoordinator"],
           ["SRS 8.1", "好感度与关系阶段", "Relation", "GameStateRecord、AppCoordinator"],
           ["SRS 8.2", "剧情线推进与关系面板", "Storyline、Relation、AppCoordinator", "TurnEngine"],
           ["SRS 9.1", "背景音乐与季节切换", "AppCoordinator", "—"],
           ["SRS 9.3", "存档位、设置与剧情回放", "AppCoordinator", "GameStateRecord"],
           ["SRS 11.2", "断点续玩与弹窗恢复", "AppCoordinator", "RandomService、Storyline、TurnEngine"]],
          [2.6, 5.0, 4.6, 2.2], font_size=9)


def appendix(doc):
    heading(doc, "附录", 1)
    heading(doc, "附录 A 术语、缩略语", 2)
    for line in [
        "CSCI：Computer Software Configuration Item，计算机软件配置项。",
        "AP：Action Point，行动点，每回合 4 点。",
        "GPA：Grade Point Average，平均绩点。",
        "RNG：Random Number Generator，随机数发生器；本项目使用 mulberry32。",
        "GameState：运行时唯一的可变游戏状态对象。",
        "ViewModel：引擎提供给表现层的只读视图快照。",
        "pendingEvent：已派发、等待玩家选择的事件；同一时刻至多 1 个。",
        "剧情线（Storyline）：一条由多个带窗口的剧情事件组成的推进链，状态为 idle / active / done / broken。",
        "好感阶段：陌生 / 认识 / 熟悉 / 知交 / 恋人，阈值 0 / 12 / 28 / 45 / 60。",
        "空窗扣减：连续 N 周未做学识/健康类行动时的属性扣减（D-18，当前由每周规则的 neglect 承担）。",
        "弹窗队列：main 中串行展示弹窗的队列，避免结算、事件与结局互相覆盖。",
        ".scusim：玩家导出的 JSON 存档文件，用于跨机迁移与人工备份。",
    ]:
        bullet(doc, line, size=11)
    heading(doc, "附录 B 配置 Schema（关键键）", 2)
    body(doc, "【balance.json】turns、actionPointsPerTurn、monthsPerSemester、examTurns、randomEventBaseChance、recentEventCooldown、"
              "attributePointTotal、healthRestrictThreshold、affinityMax、endingPriorityOrder、monthlyIncome、monthlyExpense、"
              "debtThreshold、debtCooldownTurns、attributeClamp、exam、gpaTable、thesis、threeTierBonus、weeklyRules、socialRules、"
              "dropout、healthZeroRule、idleDecay。")
    body(doc, "【characters.json】{ list: [{ id, name, gender, role, college, title, intro, portrait, initialAffinity, "
              "stages:[{at,id,name}], likedEvents, lineId }] }。")
    body(doc, "【storylines.json】{ lines: [{ id, charId, name, priority, startIf, onBreak, steps:[{ id, eventId, window, gate, next }] }] }。")
    body(doc, "【endings.json】{ list: [{ id, name, priority, condition }] }；condition 支持 all / any 与 11 类原子条件。")
    heading(doc, "附录 C 单元测试覆盖", 2)
    table(doc, ["测试文件", "覆盖内容"],
          [["tests/unit/a-engine.mjs（83 条）", "newGame 校验与标签修正、行动可用性与三档加成、低健康/破产/零健康约束、"
                                                "回合推进顺序、考试延迟结算、负债/论文/学院偏向、结局判定、关系与剧情线、空窗扣减"],
           ["tests/unit/a-main.mjs（15 条）", "弹窗队列顺序与不叠窗、隐式关闭、事件恢复、读档结局、终局 onAdvance 兜底"],
           ["tests/unit/a-relation-storyline.mjs（32 条）", "好感钳制与阶段推导、关系视图排序、恋爱状态同步、剧情线窗口/门槛/断线/幂等补全"],
           ["tests/unit/a-browser-e2e.mjs（26 项）", "真实浏览器 40 回合通关、考试周先事件后成绩、结局页、读档、图鉴"],
           ["tests/unit/a-browser-characters.mjs", "迎新晚会、台词逐段播放、好感提示、关系面板"],
           ["tests/smoke.mjs（22 项）", "Node 端完整对局回归，脱离浏览器"],
           ["tests/verify_ui.mjs（14 项）", "UI 渲染接口与事件契约"]],
          [6.4, 9.2], font_size=9)
    heading(doc, "附录 D 维护文档", 2)
    body(doc, "docs/CONTRACT.md：接口契约与决策记录（D-01～D-19），签名变更必须同步更新。")
    body(doc, "docs/DESIGN.md：模块职责与数据流设计说明；docs/角色系统.md 与 docs/恋爱线剧情总表.md：角色、好感与 12 条剧情线的设计依据。")
    body(doc, "docs/随机事件总表.md：事件清单与触发份额配平；docs/学业算分公式.md：期末算分与绩点公式。")
    body(doc, "docs/验收/：A 的周验收记录、RTM 对照表与截图证据。")
    p = body(doc, "—— 本文档为 A 分工范围详细设计说明书，完 ——", indent=False)
    p.alignment = 1
