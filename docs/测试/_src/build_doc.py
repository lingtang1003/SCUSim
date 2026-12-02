# -*- coding: utf-8 -*-
"""
生成《川大校园模拟器项目系统测试用例及记录表》.docx
严格套用参考文档 4小组_系统测试用例与记录.doc 的版式：
  文档编号段 → 标题页 → 每个模块 Heading 1 → 每个用例 Heading 2 → 7 行 x 4 列记录表
"""
import copy
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = r"D:\My_projects\SCUSim\docs\测试\川大校园模拟器_系统测试用例与记录表.docx"

DOC_NO = "SCU-JS-001"
TITLE = "川大校园模拟器项目系统测试用例及记录表"
TESTER = "4小组"
TEST_DATE = "26.12.1"
ENV_WEB = "Windows 11 + Microsoft Edge（Chromium）+ Node.js 24.15.0"
ENV_NODE = "Windows 11 + Node.js 24.15.0（自动化脚本驱动）"
BLUE = "99CCFF"

# ---------------------------------------------------------------------------
# 用例数据：模块 → [用例]
# 每个用例：(编号, 名称, 用例描述, 环境, 步骤[], 期望[], 备注)
# ---------------------------------------------------------------------------
MODULES = []

MODULES.append(("启动与存档", [
    ("1.1", "启动界面",
     "启动本地服务，在浏览器中打开系统，查看启动界面",
     ENV_WEB,
     ["运行 node server.js 启动本地静态服务",
      "浏览器访问 http://127.0.0.1:5173/"],
     ["（1）终端提示服务已启动（端口 5173）",
      "（2）浏览器显示标题页：SCUSim 徽记、主标题、「开始新游戏 / 继续游戏 / 图鉴 / 设置」菜单"],
     "无存档时「继续游戏」显示为「暂无存档」灰态。自动化：verify_ui 16 条（mount / 标题页渲染）。"),

    ("1.2", "刷新页面续玩",
     "局内刷新浏览器，验证是否回到当前画面；主动回主页后刷新，验证是否停在标题页",
     ENV_WEB,
     ["开局并推进到第 5 周",
      "浏览器按 F5 刷新",
      "点菜单【返回主页】后再按 F5"],
     ["（1）正常进入第 5 周画面",
      "（2）直接回到第 5 周画面，不回到标题页；存档里未结算的事件会重新弹出",
      "（3）刷新后停在标题页，不再自动读档"],
     "自动化：verify_resume 11 条（自动续玩 / 事件恢复 / 回主页后不续玩 / autoResume=false 不续玩）。"),

    ("1.3", "保存与读取存档",
     "局内保存进度、读取存档、使用手动存档位并删除",
     ENV_WEB,
     ["局内点右上角 💾 保存进度",
      "点 ☰ →【保存进度】→ 选「存档 1」→ 保存",
      "点 ☰ →【读取进度】→ 点「自动存档」",
      "在读取面板里删除「存档 1」"],
     ["（1）提示「进度已保存」",
      "（2）存档位显示当前回合（第 N 周），并记录保存时间",
      "（3）读档后回到该回合，属性、好感、剧情线进度与保存时一致",
      "（4）该位变回「空存档」"],
     "自动化：verify_panels 32 条 D 组（存档位固定 7 个：自动 + 1~6、自动存档显示回合、空位占位）。"),

    ("1.4", "存档导出与导入",
     "把存档导出为文件，再在另一浏览器导入，验证跨设备迁移与损坏文件处理",
     ENV_WEB,
     ["菜单/设置里点【导出存档】",
      "把下载到的 scusim-save.scusim 在另一浏览器点【导入存档】",
      "导入一个被篡改的存档文件"],
     ["（1）浏览器下载 scusim-save.scusim",
      "（2）导入后回合、属性、好感、剧情线完全一致，可直接续玩",
      "（3）提示导入失败，当前进度不被覆盖"],
     "自动化：verify_panels I 组（导出→文本→导入往返一致；损坏文件返回 ok:false 并给出原因）、verify_ui G。"),

    ("1.5", "设置与音频",
     "在设置面板调整音量、关闭动效、更换立绘，验证设置持久化",
     ENV_WEB,
     ["标题页点【设置】",
      "拖动「背景音乐 / 音效」音量到 0 和 100",
      "关闭「减少动效」开关",
      "换一张立绘后点【保存】",
      "按 F5 刷新页面"],
     ["（1）打开设置面板（音量、动效、立绘、字体说明）",
      "（2）音量条随之变化并即时生效，0 时静音、100 时最大",
      "（3）打字机与过渡动画关闭（不再逐字显示）",
      "（4）立绘更新，提示保存成功",
      "（5）刷新后设置仍然生效"],
     "音频文件缺失时静默降级、不报错。自动化：verify_settings 8 条、verify_audio 37 条。"),
]))

MODULES.append(("角色创建", [
    ("2.1", "姓名输入（含输入法）",
     "在创建页第 1 步输入姓名，验证字符过滤、长度上限与中文输入法体验",
     ENV_WEB,
     ["点【开始新游戏】进入创建页",
      "输入「林夕」",
      "清空后输入「abc」",
      "输入「林1！」（含数字与符号）",
      "连续输入 13 个字母",
      "用拼音输入法输入「张」并选字"],
     ["（1）进入创建页，顶部步骤条显示「1 名字 / 2 性别 / 3 学院 / 4 属性 / 5 标签 / 6 立绘」",
      "（2）输入框显示「林夕」，右侧预览姓名同步",
      "（3）英文字母可正常输入",
      "（4）数字与符号被过滤，只剩「林」",
      "（5）只保留前 12 个字符",
      "（6）拼音阶段不吞字、不打断输入法，选字后正常落地"],
     "回归项：曾出现「打几个字母后打不进字」（组合输入期间回写 value 打断输入法），已修复。自动化：verify_creation 44 条 A/B 组。"),

    ("2.2", "属性分配",
     "在创建页第 4 步分配 20 点属性，验证剩余点数提示与「下一步」可用性",
     ENV_WEB,
     ["第 4 步默认 5 / 5 / 5 / 5",
      "点某一项的「−」一次",
      "再点「+」补回",
      "观察「剩余 N 点」与【下一步】按钮"],
     ["（1）「剩余 0 点」显示为完成态（红底），【下一步】可点",
      "（2）「剩余 1 点」回到普通态，【下一步】禁用",
      "（3）恢复「剩余 0 点」，按钮重新可点",
      "（4）提示与按钮状态随数值实时变化"],
     "回归项：计数器「完成态」判断曾写反（0 剩余红、分满反灰），已修复。自动化：verify_creation H 组 10 条。"),

    ("2.3", "标签选择与属性加成",
     "在创建页第 5 步选择 3 个性格标签，验证加成展示、数量上限与预览联动",
     ENV_WEB,
     ["点【吃货】",
      "再点【学霸】【游戏宅】",
      "尝试点第 4 个标签",
      "观察「已选 N / 3」与右侧预览"],
     ["（1）卡片显示「社交+2 健康+1 金钱−2」并进入选中态",
      "（2）已选 3 / 3，计数变完成态并显示「可以继续」",
      "（3）提示「最多选择 3 个标签」，第 4 个不被选中",
      "（4）右侧属性按「分配值 + 标签修正」实时变化，「属性合计」同步"],
     "回归项：标签属性修正曾全是死配置（三标签净收益恒为 0），已补齐并加校验。自动化：verify_tags 14 条、verify_creation H 组。"),

    ("2.4", "选择立绘并开始游戏",
     "选择立绘后提交创建，验证进入第 1 周与开局固定事件",
     ENV_WEB,
     ["第 6 步选一张立绘",
      "点【开始游戏】"],
     ["（1）立绘预览跟随切换",
      "（2）进入第 1 周校园地图（行动点 4 / 4），并弹出开局固定事件「社团招新」"],
     "自动化：verify_characters 63 条 B 组（新局写入 6 条关系 / 12 条剧情线）、verify_locations 21 条。"),

    ("2.5", "创建失败校验",
     "用非法输入尝试提交创建，验证拦截与提示，且不产生半成品存档",
     ENV_WEB,
     ["姓名留空点【下一步】",
      "姓名填「test123」",
      "属性只分配 18 点就点【下一步】",
      "只选 2 个标签就点【开始游戏】"],
     ["（1）提示「请输入姓名」，停在当前步骤",
      "（2）数字被过滤，实际只接受字母",
      "（3）【下一步】禁用，无法进入标签页",
      "（4）提示标签数量不符，不进入游戏、不写入存档"],
     "自动化：verify_ui 16 条 G 组（引擎拒绝 → UI showError，state 不变）、verify_tags 校验 3 条。"),
]))

MODULES.append(("一周行动", [
    ("3.1", "打开地图并切换校区",
     "通过 HUD 地点胶囊打开校园地图，切换江安 / 望江两个校区并选择地点",
     ENV_WEB,
     ["点 HUD 上的「◈ 宿舍」胶囊",
      "点弹窗顶部「望江」页签",
      "点「教学楼」图钉",
      "点需要健康 5 点的「体育馆」图钉（当前健康不足）"],
     ["（1）弹出地图：江安地图 + 「江安 / 望江」页签 + 「行动点 4 / 4 · 换地点不消耗行动点」提示",
      "（2）地图换成望江校区，图钉换成望江的地点",
      "（3）进入望江教学楼，右侧出现该地点可做的行动",
      "（4）该图钉灰显并提示「健康 N 点，进这里需要 5 点」"],
     "回归项：早先「点望江页签没反应」（选址优先级被当前地点盖回），已修复。自动化：verify_locations 21 条、verify_creation C/D 组。"),

    ("3.2", "执行行动",
     "在宿舍执行「休息放松」，验证行动点消耗、属性变化与对白更新",
     ENV_WEB,
     ["在宿舍点【休息放松】",
      "观察 HUD、对话框与属性面板"],
     ["（1）行动点 4 → 3",
      "（2）健康 +3",
      "（3）对话框换成该场景旁白，日志记录一条「影响：健康 +3」"],
     "自动化：verify_locations（doAction / AP / 效果）、verify_panels（行动后对白与选项）。"),

    ("3.3", "一周内换地点（含跨校区）",
     "行动点未用完时切换地点与校区，验证不扣行动点；用完后再换地点应被拒绝",
     ENV_WEB,
     ["行动点剩 3 时点「◈ 宿舍」→ 地图 → 换到「图书馆」",
      "再打开地图换到「望江 · 教学楼」",
      "把行动点用完，再点地图图钉"],
     ["（1）地点变为图书馆，行动点仍为 3",
      "（2）跨校区同样不扣行动点，地点变为望江教学楼",
      "（3）图钉灰显并提示「行动点用完了，这周不能再换地点」"],
     "自动化：verify_creation 44 条 C/D/E 组（换地点不扣 AP、AP=0 拒绝、跨校区 12 条断言）。"),

    ("3.4", "行动点用完进入下一周",
     "连续行动耗尽 4 个行动点，验证自动推进与手动推进两种方式",
     ENV_WEB,
     ["在同一地点连续执行 4 次行动",
      "等待约 1 秒，观察是否自动推进",
      "重开一局，行动点用完后手动点【进入下一周】"],
     ["（1）行动点 0 / 4，行动选项替换为「进入下一周」",
      "（2）约 1.1 秒后自动进入下一周，回到校园地图",
      "（3）手动点击同样进入下一周"],
     "自动化：verify_panels 32 条 F 组（AP=0 出「进入下一周」并触发 onAdvance）、verify_locations。"),

    ("3.5", "负债时只能兼职",
     "把金钱变成负数，验证行动被限制为兼职 / 休息，并给出提示",
     ENV_WEB,
     ["通过事件把金钱压到负数",
      "在宿舍 / 图书馆查看可选行动",
      "去望江校门执行【兼职赚钱】"],
     ["（1）除【兼职赚钱】【休息放松】外全部灰显，卡片提示「钱包见底了，只能去兼职」",
      "（2）HUD 出现「💰 钱包见底 · 这周只能兼职」",
      "（3）兼职可以正常执行，金钱增加"],
     "自动化：verify_rules 39 条 C 组 6 条、verify_panels E 组。"),

    ("3.6", "健康为 0 时只能做加健康的行动",
     "把健康降到 0，验证只放行「能加健康」的活动",
     ENV_WEB,
     ["把健康降到 0",
      "点【上课学习】",
      "点【休息放松】",
      "去食堂点【吃饭】"],
     ["（1）健康显示 0，HUD 提示「💔 健康 0 · 只能做加健康的活动」",
      "（2）学习被拦下，提示「健康 0，只能做加健康的活动」",
      "（3）休息可执行（健康 +3）",
      "（4）吃饭可执行（健康 +3，消耗金钱）"],
     "自动化：verify_rules 39 条 F 组 3 条。"),
]))

MODULES.append(("事件与剧情", [
    ("4.1", "固定事件按时触发",
     "按回合推进，验证四个固定事件在约定回合弹出",
     ENV_WEB,
     ["第 1 周结算「社团招新」",
      "推进到第 2 周",
      "推进到第 5 周（考试周）",
      "推进到第 38 周"],
     ["（1）弹出「社团招新」，选项结算后关闭",
      "（2）弹出「迎新晚会」，7 个选项（6 名可攻略角色 + 一个人待着）",
      "（3）先弹「期末考试周」复习事件，结算后才出成绩",
      "（4）弹出「毕业论文」事件"],
     "自动化：verify_characters（固定事件 / 剧情线）、verify_courses（考试周）、tests/unit/a-engine（论文判定）。"),

    ("4.2", "事件结算表现",
     "在迎新晚会选一名角色，验证结果对白、立绘与好感标签",
     ENV_WEB,
     ["在迎新晚会点「林予 · 举着相机拍舞台」",
      "观察弹层关闭后的对话框与左侧立绘"],
     ["（1）弹层关闭，对话框显示结果正文（不再拼接「｜ 效果：…」）",
      "（2）左侧立绘换成林予，说话人变成「林予」",
      "（3）对话框下方出现「♡ 林予 +6」标签"],
     "回归项：结果正文曾与标签重复、属性变化没有标签（delta 死代码），已修复。自动化：verify_creation I 组、verify_characters H 组。"),

    ("4.3", "迎新晚会选人（一局一线）",
     "验证悬停预览、选定后进入该角色剧情线、其余线不再触发",
     ENV_WEB,
     ["第 2 周迎新晚会里把鼠标移到 6 个角色选项上",
      "点「江叙 · 靠在音响旁看手机」",
      "继续推进几周，打开关系面板查看"],
     ["（1）悬停时右侧立刻预览该角色立绘",
      "（2）选定后好感 +6、写入 route_jiangxu，本局只走江叙线",
      "（3）关系面板只把江叙标为「已遇见」，其余显示「？？？」"],
     "自动化：verify_characters 63 条 A/H 组（6 个选项都带 charId、route_* 写入、立绘与说话人切换）。"),

    ("4.4", "剧情线推进与断线",
     "验证剧情线在时间窗口内推进、门槛拦截与两种断线方式",
     ENV_WEB,
     ["沿江叙线连续推进 4 步",
      "另开一局，第 3–9 周故意不触发初遇",
      "另开一局，把好感压到 6 以下并保持 5 周"],
     ["（1）4 步在各自窗口内依次触发，第 4 步完成后线状态为 done",
      "（2）窗口（3–9 周）过后线状态变 broken，本局错过这条线",
      "（3）连续 5 周好感过低 → 线中断，并提示「有一条剧情线断在这里了」"],
     "自动化：verify_characters 63 条 C/D/G 组（含 `@done` / `@break` 分支）。"),

    ("4.5", "好感阶段",
     "把好感推到各档阈值，验证阶段名与进度条同步",
     ENV_WEB,
     ["打开关系面板（HUD ♡）",
      "用剧情把好感依次推到 12 / 28 / 45 / 60 各看一次"],
     ["（1）关系面板显示 6 张人物卡，未遇见显示「？？？」",
      "（2）阶段依次为 熟人 / 朋友 / 亲近 / 恋人，进度条与阶段名同步"],
     "自动化：verify_characters B/H 组（阶段表首档 at=0、跨档判定）。"),
]))

MODULES.append(("学业与考试", [
    ("5.1", "期末考试出题与算分",
     "推进到考试周并完成复习，验证科目来源、分数区间与「永不挂科」",
     ENV_NODE,
     ["推进到第 5 周",
      "在复习事件里选一项",
      "查看结算的科目清单与分数"],
     ["（1）先弹复习事件，结算后出成绩",
      "（2）科目 = 该学期公共课 + 该学院专业课（计算机学院第 1 学期共 8 门）",
      "（3）分数落在 [60, 100]，不会挂科；分数随分科学习进度提高"],
     "自动化：verify_courses 19 条（科目=课表、分数区间、分科进度加成生效）。"),

    ("5.2", "学期结算弹窗",
     "查看期末考试结算弹窗的内容与关闭行为",
     ENV_WEB,
     ["考试周结算后查看弹窗",
      "点【继续】关闭弹窗"],
     ["（1）逐科列出「课程名 / 分数 / 绩点」，底部显示学期绩点、总绩点、本学期挂科、累计挂科",
      "（2）关闭后回到舞台，继续后续剧情"],
     "自动化：verify_panels 32 条 G 组（逐科行 / 绩点 / 挂科）、verify_courses。"),

    ("5.3", "角色信息与成绩单",
     "打开角色信息面板，查看属性、绩点，并展开逐学期成绩",
     ENV_WEB,
     ["点 HUD 上的人物胶囊",
      "查看属性条 / 标签 / 绩点 / 挂科",
      "点「各学期成绩和绩点」",
      "点「第 1 学期」再点一次"],
     ["（1）打开「角色信息」弹窗",
      "（2）显示四项属性条、3 个标签、学年学期、回合、行动点、总绩点、考试均分、挂科",
      "（3）展开学期列表",
      "（4）展开该学期逐科成绩（课程名 / 分数 / 绩点），再点收起"],
     "回归项：计数器、逐科展开均为后加功能；难度「难 N」标注按需求移除。自动化：verify_profile 26 条（含空成绩、老存档）。"),

    ("5.4", "毕业论文与结局",
     "推进到第 38 周与第 40 周，验证论文判定与结局弹窗",
     ENV_WEB,
     ["推进到第 38 周",
      "结算毕业论文事件",
      "推进到第 40 周"],
     ["（1）弹出毕业论文事件",
      "（2）给出论文等级（优秀 / 良好 / 未通过）并写入履历",
      "（3）第 40 周弹出结局（主结局 + 副结局），可选【返回主页】/【再玩一次】"],
     "自动化：tests/unit/a-engine 83 条（论文 / 结局判定）、verify_ui D（跑到结局且 showEnding 被调用）、verify_panels H。"),

    ("5.5", "学识归零退学",
     "把学识压到 0，验证立即退学并触发「学业警示」结局",
     ENV_WEB,
     ["把学识压到 0（属性荒废或事件）",
      "推进一周"],
     ["（1）本局立即结束，直接弹出「学业警示」结局",
      "（2）不再生成事件与考试；此前 HUD 显示「📖 学识 N · 归零即退学」"],
     "自动化：verify_rules 39 条 G 组 6 条（立即结束 / endingId=ending_warning / 不再出事件 / 写履历 / 未配规则不退学）。"),
]))

MODULES.append(("每周固定规则", [
    ("6.1", "每周必须吃一次饭",
     "一周内不去食堂 / 商业街，验证健康惩罚；当周吃过则不罚",
     ENV_NODE,
     ["一周内不去任何食堂与商业街",
      "推进到下一周",
      "另测：当周在食堂点【吃饭】后推进"],
     ["（1）健康 −15，提示「这周一顿正经饭都没吃，身体垮了：健康 −15」",
      "（2）当周 HUD 显示「🍚 这周还没吃饭」",
      "（3）吃过饭后不再扣健康，提示消失"],
     "自动化：verify_rules 39 条 A 组（未吃不扣 / 吃了不扣 / 商业街也算）、verify_panels E。"),

    ("6.2", "每周开销 / 生活费 / 账单提示窗",
     "逐周推进，验证每周扣费、每 4 周生活费与每周末的账单提示窗",
     ENV_WEB,
     ["从第 1 周逐周推进到第 8 周",
      "每周末观察顶部提示窗",
      "第 4、8 周再核对一次金额"],
     ["（1）每周固定开销 −15",
      "（2）每周末弹账单提示窗：「💸 本周固定开销 −15 / 第 N 周 · 固定开销 −15 · 当前金钱 X」，3.5 秒自动消失或点 ×",
      "（3）第 4 / 8 周合并成「💰 生活费到账 +80 / 第 N 周 · 固定开销 −15 · 生活费 +80 · 当前金钱 Y」"],
     "自动化：verify_notice 28 条（周期 / 金额 / 两种标题 / 关闭 / 自动消失）、verify_rules B 组 8 周进出账。"),

    ("6.3", "属性荒废扣点",
     "连续两周冷落某一属性，验证扣点与计时重置",
     ENV_NODE,
     ["连续两周不学习",
      "连续两周不社交",
      "其中一周去学习一次后再观察"],
     ["（1）学识 −5 并提示「两周没碰学识，手生了：学识 −5」",
      "（2）社交 −10 并提示",
      "（3）涨过的那一周计时清零，不会扣"],
     "自动化：verify_rules 39 条 D 组 8 条（只隔一周不扣 / 连两周扣 / 掉完重新计时 / 涨过清零）。"),

    ("6.4", "社交过低的两条后果",
     "把社交压到 30 与 20 以下，验证好感惩罚与「见不到人」",
     ENV_NODE,
     ["把社交压到 29",
      "推进一周",
      "把社交压到 19 后连续推进 6 周",
      "观察人物剧情是否登场"],
     ["（1）已遇见的角色好感 −20，提示「社交只有 25（低于 30）：林予 −20（好感）」",
      "（2）继续低于 30 不重复扣；回到 30 以上再跌破才会再扣",
      "（3）社交 < 20 时人物剧情只有约 25% 概率登场（75% 空过），角色日常事件权重 ×0.25",
      "（4）HUD 显示「💬 社交 N · 见不到可攻略角色」"],
     "自动化：verify_social 18 条（掉线触发 / 未遇见不扣 / 登场概率 / rng 边界 / 权重系数）。"),
]))

MODULES.append(("角色信息与交互面板", [
    ("7.1", "关系面板",
     "打开关系面板，查看 6 名可攻略角色的阶段与进度",
     ENV_WEB,
     ["点 HUD ♡ 按钮"],
     ["（1）打开「角色关系」面板，6 张人物卡",
      "（2）未遇见显示「？？？」，已遇见显示名字、阶段、好感进度条"],
     "自动化：verify_characters 63 条 H 组。"),

    ("7.2", "剧情回放",
     "打开剧情回放，验证最近对话与行动记录",
     ENV_WEB,
     ["点 HUD 📖 按钮",
      "翻看对话与「行动记录」"],
     ["（1）打开回放面板",
      "（2）按时间倒序显示最近 80 条对话，并附「行动记录」小节"],
     "自动化：verify_panels 32 条 B 组。"),

    ("7.3", "结局图鉴",
     "通关一次后查看图鉴，验证已达成 / 未达成的展示",
     ENV_WEB,
     ["通关一次得到结局",
      "在标题页点【图鉴】"],
     ["（1）顶部显示「已达成 N / 19 个结局」",
      "（2）已达成显示结局名与描述，未达成显示「？？？」与「未达成」"],
     "自动化：verify_panels 32 条 C 组、smoke（图鉴去重）。"),
]))

MODULES.append(("交互与适配", [
    ("8.1", "键盘操作",
     "验证空格 / 回车能否替代鼠标推进，且不误触、不抢输入框",
     ENV_WEB,
     ["事件弹层里连按空格",
      "结算对白时按空格",
      "有行动卡时按空格",
      "创建页姓名输入框里按空格",
      "事件分支选项出现后按空格"],
     ["（1）台词逐句推进，播完后放出选项",
      "（2）结算对白被关闭",
      "（3）执行第一张行动卡（选项刚出现 350ms 内只吃掉按键、不执行，防连按）",
      "（4）正常输入空格，不触发推进",
      "（5）事件分支选项不会被空格误选（需点击或 Tab 后按空格）"],
     "自动化：verify_keyboard 22 条（逐句推进 / 防连按 / 事件分支不响应 / 输入框不拦截 / 回车同义）。"),

    ("8.2", "响应式布局",
     "改变浏览器窗口宽度，验证布局在窄窗口下不塌",
     ENV_WEB,
     ["在 1600 × 900 下观察",
      "拖窄到约 1100",
      "拖窄到约 805（截图问题宽度）",
      "拖窄到 560 以下"],
     ["（1）桌面布局：选项在对话框上方居中",
      "（2）尺寸收缩，布局不变",
      "（3）HUD 压成一行，行动选项仍停在对话框上方靠右，不压 HUD、不盖立绘",
      "（4）切换到手机排版（选项置顶 88vw，隐藏立绘占位）"],
     "回归项：曾出现「805 宽时选项条压住 HUD」（980 断点误用手机排版），已修复。自动化：verify_layout 15 条（断点规则断言）、人工在浏览器核对像素效果。"),

    ("8.3", "菜单与占位功能",
     "打开菜单抽屉，验证入口齐全与占位项提示",
     ENV_WEB,
     ["点 HUD ☰ 打开菜单",
      "点【商城】"],
     ["（1）抽屉列出保存进度 / 读取进度 / 剧情回放 / 设置 / 商城",
      "（2）商城为锁定项，提示「商城还没开门呢」"],
     "自动化：verify_panels 32 条 A 组。"),
]))

# ---------------------------------------------------------------------------
# 缺陷记录（附录）
# ---------------------------------------------------------------------------
DEFECTS = [
    ("D-01", "3.3 / 8.2", "805px 宽窗口下行动选项条压住 HUD，布局错位",
     "`max-width:980px` 把行动选项改成 top:96px / 92vw，正好落在 HUD 第二行",
     "新增 561–980px 专用断点：仍在对话框上方、靠右让开立绘；HUD 压成一行",
     "verify_layout 15 条"),
    ("D-02", "5.3", "角色信息里「已选 0/3」是红底、「已选 3/3」反而变灰",
     "计数器完成态条件写反（<3 与 >0 时加 is-ok）",
     "改为满额 / 剩余 0 时才加 is-ok", "verify_creation 10 条"),
    ("D-03", "2.1", "创建页输入姓名时，打几个字母后打不进字",
     "输入法组合阶段回写 value，打断组字；另有 maxlength 卡住组合缓冲",
     "组合期不改 value（compositionstart/end + isComposing），去掉 maxlength",
     "verify_creation 6 条"),
    ("D-04", "2.3", "选 3 个标签后属性没有加成",
     "标签 modifiers 只写进 UI 展示，engine 侧净收益恒为 0（旧值互相抵消）",
     "重排 12 个标签的加成/代价并加断言（净收益 −1~+3、单项 ≤3）",
     "verify_tags 14 条"),
    ("D-05", "5.1", "在图书馆刷分对期末成绩毫无影响（分科进度失效）",
     "考试科目改为真实课程名后，topicMap 只认 4 个旧标签，查不到进度",
     "课程名 → 学习方向统一走 courseProfile()/resolveTopic()，单一数据源",
     "verify_courses 19 条"),
    ("D-06", "1.3 / 4.2", "读档后舞台上残留上一局的立绘与好感标签",
     "syncDialogue 只在换回合/行动/换地点时重置，同回合读档不重置",
     "render() 以 state 变了对象为「新局/读档」信号，统一清场并补旁白",
     "verify_creation 5 条"),
    ("D-07", "6.2", "生活费到账没有任何可见提示",
     "只有 toast，且信息与兼职流水混在一起",
     "新增非阻塞提示窗 .vn-notice / showWeeklyBill，每周末弹账单，金额分项列出",
     "verify_notice 28 条"),
]

# ---------------------------------------------------------------------------
# docx 构建工具
# ---------------------------------------------------------------------------
W = qn('w:val')


def number_lines(lines):
    """给操作步骤 / 期望输出自动加（1）（2）… 编号，与参考文档一致。"""
    out = []
    for i, line in enumerate(lines, start=1):
        text = str(line)
        if text.startswith('（') or text.startswith('(') or text.startswith('·'):
            out.append(text)
        else:
            out.append('（%d）%s' % (i, text))
    return out


def set_run_font(run, east='宋体', ascii_f='Times New Roman', size=None, bold=None):
    run.font.name = ascii_f
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), ascii_f)
    rFonts.set(qn('w:hAnsi'), ascii_f)
    rFonts.set(qn('w:eastAsia'), east)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold


def shade(cell, color=BLUE):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    tcPr.append(shd)


def set_cell_text(cell, lines, align=None, bold=False, size=10.0):
    cell.text = ''
    first = True
    for line in lines:
        p = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        if align is not None:
            p.alignment = align
        r = p.add_run(str(line))
        set_run_font(r, size=size, bold=bold)


def set_table_borders(table, sz='4'):
    tblPr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement('w:' + edge)
        e.set(qn('w:val'), 'single')
        e.set(qn('w:sz'), sz)
        e.set(qn('w:space'), '0')
        e.set(qn('w:color'), '000000')
        borders.append(e)
    tblPr.append(borders)


def set_row_height(row, twips, rule='atLeast'):
    trPr = row._tr.get_or_add_trPr()
    h = OxmlElement('w:trHeight')
    h.set(qn('w:val'), str(twips))
    h.set(qn('w:hRule'), rule)
    trPr.append(h)
    # 禁止行内跨页断开：放不下就整行挪到下一页，避免文字被页边裁掉
    cant = OxmlElement('w:cantSplit')
    trPr.append(cant)


def set_col_widths(table, widths_cm):
    table.autofit = False
    tblPr = table._tbl.tblPr
    layout = OxmlElement('w:tblLayout')
    layout.set(qn('w:type'), 'fixed')
    tblPr.append(layout)
    # tblW 100%
    tblW = tblPr.find(qn('w:tblW'))
    if tblW is None:
        tblW = OxmlElement('w:tblW')
        tblPr.append(tblW)
    tblW.set(qn('w:w'), '5000')
    tblW.set(qn('w:type'), 'pct')
    for row in table.rows:
        for idx, w in enumerate(widths_cm):
            if idx < len(row.cells):
                row.cells[idx].width = Cm(w)
    for idx, w in enumerate(widths_cm):
        table.columns[idx].width = Cm(w)


def add_case_table(doc, cid, desc, env, steps, expects, note):
    table = doc.add_table(rows=7, cols=4)
    set_col_widths(table, [2.45, 5.55, 6.30, 1.70])
    set_table_borders(table)
    # 固定高度的只给短内容行；操作步骤 / 备注 这两行让内容自己撑开，避免最后一行压到边框
    for ri in range(7):
        if ri in (4, 6):
            continue
        set_row_height(table.rows[ri], 90 if ri == 5 else 300)

    # R0 用例唯一标识
    set_cell_text(table.cell(0, 0), ['用例唯一标识'])
    merged = table.cell(0, 1).merge(table.cell(0, 3))
    set_cell_text(merged, [f'SCU_TEST{cid}'], align=WD_ALIGN_PARAGRAPH.CENTER)

    # R1 用例描述
    set_cell_text(table.cell(1, 0), ['用例描述（功能描述）'])
    merged = table.cell(1, 1).merge(table.cell(1, 3))
    set_cell_text(merged, [desc])

    # R2 环境描述
    set_cell_text(table.cell(2, 0), ['环境描述'])
    merged = table.cell(2, 1).merge(table.cell(2, 3))
    set_cell_text(merged, [env])

    # R3 表头
    for ci, t in enumerate(['实例编号', '操作步骤', '期望输出', '测试记录']):
        set_cell_text(table.cell(3, ci), [t])

    # R4 数据行
    set_cell_text(table.cell(4, 0), [cid], align=WD_ALIGN_PARAGRAPH.CENTER)
    set_cell_text(table.cell(4, 1), number_lines(steps))
    set_cell_text(table.cell(4, 2), number_lines(expects))
    set_cell_text(table.cell(4, 3), ['与期望相符'])

    # R5 测试人员 / 时间
    c01 = table.cell(5, 0).merge(table.cell(5, 1))
    set_cell_text(c01, [f'测试人员：{TESTER}'])
    c23 = table.cell(5, 2).merge(table.cell(5, 3))
    set_cell_text(c23, [f'测试时间：{TEST_DATE}'])

    # R6 备注
    set_cell_text(table.cell(6, 0), ['备注'])
    merged = table.cell(6, 1).merge(table.cell(6, 3))
    set_cell_text(merged, [note])

    # 蓝底：0/1/2/3/6 行
    for ri in (0, 1, 2, 3, 6):
        for cell in table.rows[ri].cells:
            shade(cell)

    # 整张用例表不跨页：7 行段落全部设「与下段同页」，行本身也禁止断开
    for ri in range(7):
        for cell in table.rows[ri].cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = True
    return table


def style_named(document):
    st = document.styles['Normal']
    st.font.name = 'Times New Roman'
    st.font.size = Pt(10.5)
    rPr = st.element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), 'Times New Roman')
    rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    rFonts.set(qn('w:eastAsia'), '宋体')
    st.paragraph_format.space_before = Pt(0)
    st.paragraph_format.space_after = Pt(0)

    h1 = document.styles['Heading 1']
    h1.font.size = Pt(22)
    h1.font.bold = True
    h1.font.color.rgb = RGBColor(0, 0, 0)
    h1.paragraph_format.space_before = Pt(12)
    h1.paragraph_format.space_after = Pt(10)
    rPr = h1.element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), '宋体')
    rFonts.set(qn('w:ascii'), 'Times New Roman')

    h2 = document.styles['Heading 2']
    h2.font.size = Pt(16)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor(0, 0, 0)
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after = Pt(8)
    rPr = h2.element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), '黑体')
    rFonts.set(qn('w:ascii'), 'Arial')
    rFonts.set(qn('w:hAnsi'), 'Arial')


def build():
    doc = Document()
    style_named(doc)

    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.5)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)

    # 文档编号
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(0.74)
    r = p.add_run('文档编号：')
    set_run_font(r, east='黑体', size=12)
    r2 = p.add_run(DOC_NO)
    set_run_font(r2, east='宋体', size=12)

    # 标题页
    for _ in range(3):
        ep = doc.add_paragraph()
        ep.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rr = ep.add_run('')
        rr.font.size = Pt(18)
    tp = doc.add_paragraph()
    tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tr = tp.add_run(TITLE)
    set_run_font(tr, east='宋体', size=18)
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # 模块 + 用例
    for mi, (mod_title, cases) in enumerate(MODULES, start=1):
        h1 = doc.add_heading(f'{mi}. {mod_title}', level=1)
        h1.paragraph_format.keep_with_next = True
        for cid, name, desc, env, steps, expects, note in cases:
            h2 = doc.add_heading(f'{cid} {name}', level=2)
            h2.paragraph_format.keep_with_next = True
            gap = doc.add_paragraph()
            gap.paragraph_format.space_before = Pt(0)
            gap.paragraph_format.space_after = Pt(6)
            gap.paragraph_format.keep_with_next = True
            add_case_table(doc, cid, desc, env, steps, expects, note)
            tail = doc.add_paragraph()
            tail.paragraph_format.space_before = Pt(0)
            tail.paragraph_format.space_after = Pt(0)

    # 附录：缺陷记录
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    doc.add_heading('附录 缺陷记录（测试过程中发现并已修复）', level=1)
    t = doc.add_table(rows=1 + len(DEFECTS), cols=6)
    set_col_widths(t, [1.35, 1.85, 3.35, 3.85, 3.60, 2.00])
    set_table_borders(t)
    heads = ['编号', '关联用例', '现象', '原因', '处理', '回归结果']
    for ci, h in enumerate(heads):
        set_cell_text(t.cell(0, ci), [h])
        shade(t.cell(0, ci))
    for ri, row in enumerate(DEFECTS, start=1):
        for ci, val in enumerate(row):
            set_cell_text(t.cell(ri, ci), [val], size=9.5)

    doc.save(OUT)
    print('saved', OUT)


if __name__ == '__main__':
    build()
