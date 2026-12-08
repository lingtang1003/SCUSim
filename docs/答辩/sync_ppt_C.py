# -*- coding: utf-8 -*-
"""第三批：P19 时序（IndexedDB）、P22 状态机、P23 权重、P24 考试、P26 环境、P28 演示、P29 完成度、P30/P32/P33。"""
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

sys.path.insert(0, r"D:\My_projects\SCUSim\docs\答辩")
from _pptlib import (RED, RED_D, RED_SOFT, RED_LINE, INK, INK2, INK3, PAPER, CARD, BORDER, GOLD, BLUE,
                     GREEN, text, rect, link, add_table, clear_content, set_tf, set_run_font)

TARGET = r"D:\My_projects\SCUSim\docs\答辩\SCUSim_小组汇报_v2.pptx"


def fix_small(prs):
    # P09 底部依赖约束条加高
    s = prs.slides[8]
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip() == '依赖约束':
            pass
    # 找那条深色背景条（最靠下、大宽度）
    bars = [sh for sh in s.shapes if sh.top is not None and sh.top > Inches(6.2) and sh.width > Inches(10)]
    for b in bars:
        b.height = Inches(0.80)
    s17 = prs.slides[16]
    set_tf(s17.shapes[4].text_frame, '9 类核心字段撑起整局；其中 4 条不变量由钳制与测试守住')


def p19(prs):
    s = prs.slides[18]
    set_tf(s.shapes[4].text_frame, '文档 6.3.4：写档 → 降级 → 断点续玩，三个分支都有明确兜底')
    clear_content(s)
    lanes = [('玩家', 0.55), ('CSCI-6 main', 2.70), ('CSCI-4 storage', 4.95), ('IndexedDB / LS', 7.40), ('CSCI-1 engine', 9.85)]
    for name, x in lanes:
        rect(s, x, 1.66, 1.95, 0.50, fill=CARD, line=BORDER, radius=0.10, lw=1.2)
        text(s, x, 1.78, 1.95, 0.28, name, size=10, bold=True, color=INK2, align=PP_ALIGN.CENTER)
        link(s, x + 0.98, 2.16, x + 0.98, 6.10, color=BORDER, lw=1.1, dash=True, arrow=False)
    def X(i):
        return lanes[i][1] + 0.98
    steps = [('① advance 结算完成', 4, 1, 2.48, False),
             ('② saveGame(saveObject)', 1, 2, 2.80, False),
             ('③ 序列化 SaveObject', 2, 3, 3.12, False),
             ('④ put(scusim/saves, id=current)', 2, 3, 3.44, False),
             ('⑤ 记 scusim:route（实现补充）', 1, 3, 3.76, False),
             ('⑥ 玩家按 F5 刷新', 0, 1, 4.16, False),
             ('⑦ start()：读 route 判断续玩', 1, 3, 4.48, False),
             ('⑧ loadGame()：校验 format/version', 1, 2, 4.80, False),
             ('⑨ 恢复 state（含 pendingEvent + rngState）', 1, 4, 5.12, True)]
    for label, a, b, y, rev in steps:
        x1, x2 = X(a), X(b)
        link(s, x1, y, x2, y, color=INK3 if rev else RED, lw=1.5, dash=rev)
        mid = (x1 + x2) / 2
        text(s, mid - 1.75, y - 0.26, 3.5, 0.22, label, size=9.2, color=INK2, align=PP_ALIGN.CENTER)
    text(s, 0.55, 5.42, 12.0, 0.24, '⑩ render(vm) 回到该回合画面', size=9.5, color=INK2)
    # 兜底三行
    rect(s, 0.55, 5.72, 12.0, 0.86, fill=RED_SOFT, line=RED_LINE)
    text(s, 0.75, 5.80, 11.6, 0.72,
         '兜底：① IndexedDB 打开失败 → 静默写法 scusim.save.fallback；② 存档损坏 / 版本不符 → 回标题页；'
         '③ 玩家已回主页 → 不自动续玩；④ pendingEvent 未结算 → 重弹同一事件。',
         size=9.2, color=INK2, line=1.35)


def p22(prs):
    s = prs.slides[21]
    set_tf(s.shapes[4].text_frame, '12 条剧情线（6 主线 + 6 支线）；好感 0–100 分四阶段，由阈值推导')
    clear_content(s)
    text(s, 0.85, 1.62, 6.0, 0.26, '剧情线状态机（每条线一份，SRS-SRS-8.2）', size=12, bold=True, color=RED)
    def state(x, y, name, sub, fill=PAPER, line=RED):
        rect(s, x, y, 1.85, 0.80, fill=fill, line=line, radius=0.10, lw=1.3)
        text(s, x, y + 0.12, 1.85, 0.28, name, size=12, bold=True, color=INK, align=PP_ALIGN.CENTER)
        text(s, x, y + 0.44, 1.85, 0.24, sub, size=9.2, color=INK3, align=PP_ALIGN.CENTER)
    state(0.85, 2.00, 'active', '窗口内推进', fill=RED_SOFT, line=RED)
    state(3.35, 2.00, 'done', '4 段走完', fill=PAPER, line=GREEN)
    state(3.35, 3.10, 'broken', '窗口过期 / 断线', fill=PAPER, line=INK3)
    link(s, 2.72, 2.40, 3.33, 2.40, color=GREEN, lw=1.8)
    text(s, 2.80, 2.06, 0.70, 0.22, '完成', size=9.5, bold=True, color=GREEN)
    link(s, 4.28, 2.82, 4.28, 3.08, color=INK3, lw=1.5, dash=True)
    text(s, 4.36, 2.86, 1.30, 0.22, '窗口过期', size=9.5, color=INK3)
    link(s, 2.00, 2.82, 2.00, 3.50, color=INK3, lw=1.5, dash=True)
    link(s, 2.00, 3.50, 3.33, 3.50, color=INK3, lw=1.5, dash=True)
    text(s, 0.85, 3.54, 1.10, 0.22, '好感 < 门槛', size=9.2, color=INK3)
    # 好感 4 阶段
    text(s, 0.85, 4.02, 6.4, 0.26, '好感阶段（0–100，四阶段）', size=12, bold=True, color=RED)
    stages = [('陌生', ''), ('认识', ''), ('熟悉', ''), ('心动', '恋人线')]
    for i, (n, tag) in enumerate(stages):
        x = 0.85 + i * 1.45
        rect(s, x, 4.38, 1.30, 0.76, fill=RED_SOFT if i == 3 else CARD, line=RED if i == 3 else BORDER, radius=0.10)
        text(s, x, 4.48, 1.30, 0.28, n, size=12, bold=True, color=INK, align=PP_ALIGN.CENTER)
        text(s, x, 4.76, 1.30, 0.24, tag or '—', size=9, color=INK3, align=PP_ALIGN.CENTER)
        if i < 3:
            link(s, x + 1.30, 4.76, x + 1.42, 4.76, color=RED, lw=1.3)
    text(s, 0.85, 5.30, 6.4, 0.26, '阶段阈值写在 characters.json 的 stages 中，改配置即可调档。',
         size=9.2, color=INK3)
    # 右侧说明
    rect(s, 7.10, 1.62, 5.65, 3.10, fill=CARD, line=BORDER)
    text(s, 7.32, 1.72, 5.2, 0.26, '为什么这么设计', size=12, bold=True, color=RED)
    text(s, 7.32, 2.08, 5.2, 2.50,
         '· 状态由数据推导（step / affinity），不存冗余字段\n\n'
         '· 窗口写在 storylines.json：错过即 broken，一局只走一条主线\n\n'
         '· gate 用“好感 + flag”表达，不写代码分支\n\n'
         '· 阶段只影响文案与选项，不反向改数值', size=9.6, color=INK2, line=1.25)
    rect(s, 7.10, 4.86, 5.65, 1.36, fill=RED_SOFT, line=RED_LINE)
    text(s, 7.32, 4.96, 5.2, 0.26, '代价与兜底', size=11.5, bold=True, color=RED)
    text(s, 7.32, 5.28, 5.2, 0.86,
         '断线会让本局少一条线 → 断线时给出提示，并允许重开换线。', size=9.6, color=INK2, line=1.3)


def p23(prs):
    s = prs.slides[22]
    set_tf(s.shapes[4].text_frame, '文档 5.2：基础概率 85%，再按“标签 × 学院”权重轮盘抽取')
    set_tf(s.shapes[9].text_frame,
           'w(e) = w₀(e) × Π 标签系数 × 学院事件偏向\n'
           '先按 学年区间 [minTerm, maxTerm] 与选项前置条件过滤；P(e) = w(e) / Σw；w = 0 不参与抽取')
    clear_content(s, y_min=3.0)
    rows = [
        ['因子', '取值 / 来源', '作用'],
        ['基础触发概率', 'balance.randomEventBaseChance = 85%', '每回合先掷一次“有没有事件”'],
        ['基础权重 w₀', 'events.json 的 weight（按地点/主题分级）', '地点专属事件权重最高'],
        ['标签系数', 'tags[].eventWeights[e.id]（12 个标签）', '性格决定更容易遇到什么'],
        ['学院偏向', 'colleges[].eventBias[e.id]（8 个学院）', '学院改变事件池比例'],
        ['学年区间', 'events.json 的 minTerm / maxTerm', '只在指定学期参与抽取'],
        ['过滤器', '前置条件不满足 → 选项置灰；w = 0 不抽取', '避免误选与重复刷屏'],
    ]
    add_table(s, 0.85, 3.02, 12.0, rows, [2.2, 6.0, 3.8], size=10.4, head=11, row_h=0.38, max_h=2.95)
    text(s, 0.85, 6.14, 12.0, 0.28,
         '实现位置：src/events/eventManager.js · computeWeight() / roll() / availableOptions()。',
         size=9.8, color=INK3)


def p24(prs):
    s = prs.slides[23]
    set_tf(s.shapes[4].text_frame, '科目取自课程表；分数 = 底子 + 进度 + 学识 + 健康 − 难度，再按 ±10% 波动（SRS 5.1）')
    set_tf(s.shapes[9].text_frame,
           'score = clamp( round( (46 + 32×√min(进度/12, 2) + 0.30×学识 + clamp(0.15×(健康−60), ±12) − 难度) × (1 ± 10%) ), 60, 100 )\n'
           '科目 = 该学期全部公共课 + 该学院该学期专业课（大四只考公共课）；学期 GPA 按课程难度加权')
    # 表格里“±8 随机”一行改口径
    for sh in s.shapes:
        if getattr(sh, "has_table", False) and sh.has_table:
            t = sh.table
            for r in range(len(t.rows)):
                if '±8' in t.cell(r, 0).text:
                    t.cell(r, 0).text = '±10% 波动'
                    t.cell(r, 1).text = '成绩随机波动，SRS 5.1 限定 ±10%'
                    t.cell(r, 2).text = '取中值（期望）'
                    for c in t.cell(r, 0), t.cell(r, 1), t.cell(r, 2):
                        for p in c.text_frame.paragraphs:
                            for run in p.runs:
                                set_run_font(run, size=9.8, color=INK2)
    set_tf(s.shapes[14].text_frame,
           '分数下限 60（SRS 4.1）；成绩按 ±10% 波动（SRS 5.1）；累计挂科 ≥3 门触发学业警告（SRS 4.2）。')


def p26(prs):
    s = prs.slides[25]
    set_tf(s.shapes[10].text_frame, 'VS Code + Node.js ≥ 16\nEdge / Chrome（Chromium）\n无打包、无构建、无运行时依赖')
    set_tf(s.shapes[13].text_frame,
           'GitHub：lingtang1003/SCUSim\nmain 稳定、dev 集成、feat/<模块> 提 PR\n合并前须 npm test（17 套件 413 断言）')
    set_tf(s.shapes[16].text_frame,
           'Cloudflare Pages：https://scusim.pages.dev/\n本地演示：npm run dev → 127.0.0.1:5173\n禁止 file:// 直接打开（ES Module 被拦截）')


def p28(prs):
    s = prs.slides[27]
    set_tf(s.shapes[12].text_frame, '输入法过滤、20 点计数器、3 个标签实时加成、9 张立绘')
    set_tf(s.shapes[18].text_frame, '江安 12 / 望江 5 切换、跨校区不耗 AP、HUD「还没吃饭」')
    set_tf(s.shapes[30].text_frame, '8 门课逐科分数、点学期展开逐科成绩（SRS 4.6）')


def p29(prs):
    s = prs.slides[28]
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().startswith('· 40 回合完整闭环'):
            set_tf(sh.text_frame,
                   '· 40 回合完整闭环（开局 → 毕业 / 退学）\n'
                   '· 6 角色 / 12 条剧情线（6+6）/ 19 结局（12+7）\n'
                   '· 学业：8 次考试、212 门课、绩点与挂科\n'
                   '· 系统：每周 −15 / 每 4 周 +80、荒废、社交惩罚\n'
                   '· 双校区 17 地点（江安 12 + 望江 5）、7 行动、241 事件\n'
                   '· 存档：IndexedDB + 6 手动位 + .scusim + 图鉴\n'
                   '· 表现：9 张主角立绘 + 6 张角色立绘、BGM 8 首 + 音效 5 个\n'
                   '· 测试：413 条自动化断言全绿')


def p30(prs):
    s = prs.slides[29]
    set_tf(s.shapes[4].text_frame, '覆盖 SRS 9 部分 28 条需求；测试文档《SCU-JS-001》8 模块 36 条用例')
    set_tf(s.shapes[16].text_frame,
           'npm test → 17 套件（413 条断言）\nnode tests/unit/*.mjs → 5 套单测\nCI 与 PR 预览联动，红灯不合入')


def p32(prs):
    s = prs.slides[31]
    clear_content(s, y_min=1.55)
    text(s, 0.85, 1.58, 6.0, 0.24, '角色 → CSCI 归属（与概要设计 7 个 CSCI 对齐）', size=11, bold=True, color=RED)
    rows = [
        ['角色', '负责 CSCI / 模块', '交付物'],
        ['张婧钰（A 组长）', 'CSCI-1 核心引擎、CSCI-6 启动协调、契约与集成',
         '40 回合引擎、CONTRACT、白皮书'],
        ['王伊童（B 规则内容）', 'CSCI-2 事件系统 + 事件/课程/数值内容',
         '权重与抽取、241 条事件、模拟脚本'],
        ['黎筱钰（C 界面音频）', 'CSCI-5 界面 + CSCI-7 音频服务',
         '可点界面、响应式、BGM 8 + 音效 5'],
        ['刘亦含（D 配置存储）', 'CSCI-3 配置驱动 + CSCI-4 存储服务 + 测试',
         '11 张配置、9 张索引表、存档与测试文档'],
    ]
    add_table(s, 0.85, 1.86, 12.0, rows, [2.5, 5.6, 3.9], size=10.2, head=10.8, row_h=0.44, max_h=2.55)
    # 里程碑
    text(s, 0.85, 4.62, 12.0, 0.26, '里程碑（W0–W5）', size=11, bold=True, color=RED)
    ms = [('W0', '契约冻结'), ('W1', '引擎+规则'), ('W2', '开局/事件'), ('W3', '结局/内容'), ('W4', '集成/存档'), ('W5', '测试/部署')]
    ty = 5.30
    link(s, 1.30, ty, 12.10, ty, color=BORDER, lw=2, arrow=False)
    for i, (w, name) in enumerate(ms):
        x = 1.30 + i * 2.15
        c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x - 0.13), Inches(ty - 0.13), Inches(0.26), Inches(0.26))
        c.fill.solid()
        c.fill.fore_color.rgb = RED if i == 5 else PAPER
        c.line.color.rgb = RED
        c.line.width = Pt(1.2)
        c.shadow.inherit = False
        text(s, x - 0.55, ty - 0.50, 1.1, 0.24, w, size=10, bold=True, color=RED, align=PP_ALIGN.CENTER)
        text(s, x - 0.72, ty + 0.20, 1.45, 0.24, name, size=9, color=INK2, align=PP_ALIGN.CENTER)
    rect(s, 0.85, 5.98, 12.0, 0.72, fill=CARD, line=BORDER)
    text(s, 1.05, 6.08, 11.6, 0.54,
         'GitHub 分支 + PR（模板含自测输出与预览）· 每日 3 行异步同步 · 周五预验收 + 周六正式验收 · 周日合并部署。',
         size=9.6, color=INK2, line=1.25)


def p33(prs):
    s = prs.slides[32]
    set_tf(s.shapes[3].text_frame, '创新点：需求文档点名的三处 + 两处工程支撑')
    set_tf(s.shapes[4].text_frame, '对应 SRS §2.1“系统创新性功能”')
    clear_content(s, y_min=1.55)
    rows = [
        ['创新点', '具体是什么', '带来的差异'],
        ['① 标签叠加机制\n（SRS 2.1）', '12 个标签同时带属性修正与事件权重修正，选 3 个叠加', '“选择—剧情—养成”联动'],
        ['② 动态事件权重\n（SRS 2.1）', '标签系数 × 学院偏向 × 学年区间三重影响触发概率', '不同角色遇到不同事件'],
        ['③ 多结局 + 图鉴\n（SRS 2.1）', '19 个结局按 priority 严格判定，图鉴跨周目保留', '多周目可玩性'],
        ['④ 配置驱动 + 两级校验', '11 张 JSON + 9 张索引 Map；致命报错 / 非致命 toast', '加内容不改代码'],
        ['⑤ 确定性随机', 'mulberry32 唯一入口，rngState 随存档序列化', '测试可断言、结局可复现'],
    ]
    add_table(s, 0.85, 1.72, 12.0, rows, [2.6, 6.4, 3.0], size=10.6, head=11.2, row_h=0.62, max_h=4.20)
    text(s, 0.85, 6.24, 12.0, 0.28,
         '一句话：内容决定好不好看，系统决定好不好玩 —— 两者都靠“配置 + 规则”分离来实现。',
         size=11, bold=True, color=RED)


def main():
    prs = Presentation(TARGET)
    fix_small(prs)
    p19(prs)
    p22(prs)
    p23(prs)
    p24(prs)
    p26(prs)
    p28(prs)
    p29(prs)
    p30(prs)
    p32(prs)
    p33(prs)
    prs.save(TARGET)
    print('saved C')


if __name__ == '__main__':
    main()
