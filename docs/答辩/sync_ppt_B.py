# -*- coding: utf-8 -*-
"""第二批：P09 七层架构、P12 存储、P15 类图加 audio、P16 ER 面板、P17 数据字典。"""
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

sys.path.insert(0, r"D:\My_projects\SCUSim\docs\答辩")
from _pptlib import (RED, RED_D, RED_SOFT, RED_LINE, INK, INK2, INK3, PAPER, CARD, BORDER, GOLD, BLUE,
                     text, rect, link, add_table, clear_content, set_tf)

TARGET = r"D:\My_projects\SCUSim\docs\答辩\SCUSim_小组汇报_v2.pptx"


def p09(prs):
    s = prs.slides[8]
    set_tf(s.shapes[3].text_frame, '总体架构：七层 CSCI，单向依赖')
    set_tf(s.shapes[4].text_frame, 'B/S 架构 · 纯静态 · 全部计算在浏览器页面进程内完成（CSCI-1 ~ CSCI-7）')
    clear_content(s)
    layers = [
        ('CSCI-5', '表现层', 'index.html · css/style.css · ui/ui.js（只读 ViewModel，渲染与交互）', RED_SOFT),
        ('CSCI-6', '协调层', 'src/main.js（启动引导、弹窗队列、落盘调度、音频切换调度）', CARD),
        ('CSCI-1', '核心逻辑层', 'core/{engine,state,rng,economy,academy,ending,rhythm,relation,storyline}', RED_SOFT),
        ('CSCI-2', '事件层', 'events/eventManager.js（权重计算、随机抽取、选项结算、剧情分片）', CARD),
        ('CSCI-3', '配置驱动层', 'config/{loader,schema}.js + config/*.json（11 张表 + 9 张索引 Map）', RED_SOFT),
        ('CSCI-4', '存储层', 'storage/storage.js（IndexedDB + LocalStorage 降级 + .scusim 导入导出）', CARD),
        ('CSCI-7', '音频服务层', 'audio/audio.js + assets/audio/（BGM 8 首 + 音效 5 个，缺失静默降级）', RED_SOFT),
    ]
    y0, h, gap = 1.64, 0.58, 0.07
    for i, (csci, name, desc, fill) in enumerate(layers):
        y = y0 + i * (h + gap)
        rect(s, 0.85, y, 11.70, h, fill=fill, line=BORDER)
        rect(s, 0.85, y, 1.05, h, fill=RED if i % 2 == 0 else RED_D, line=None, radius=0.05)
        text(s, 0.85, y + h / 2 - 0.13, 1.05, 0.26, csci, size=10.5, bold=True, color=PAPER, align=PP_ALIGN.CENTER)
        text(s, 2.02, y + 0.05, 2.35, 0.26, name, size=12.5, bold=True, color=INK)
        text(s, 2.02, y + 0.31, 10.35, 0.24, desc, size=9.4, color=INK2)
    bar_y = y0 + 7 * (h + gap) + 0.02
    rect(s, 0.85, bar_y, 11.70, 0.62, fill=INK, line=None)
    text(s, 1.05, bar_y + 0.06, 2.0, 0.22, '依赖约束', size=9.5, bold=True, color=RED_SOFT)
    text(s, 2.55, bar_y + 0.06, 9.9, 0.50,
         'CSCI-5 → CSCI-6 → CSCI-1／CSCI-2 → CSCI-3、CSCI-4，严禁逆向与循环；'
         'CSCI-1／CSCI-2 禁止引用 DOM、LocalStorage、IndexedDB；随机数唯一入口 rng.js。',
         size=9.2, color=PAPER, line=1.2)


def p12(prs):
    s = prs.slides[11]
    set_tf(s.shapes[3].text_frame, '技术栈实现（二）：存储分层与存档格式')
    set_tf(s.shapes[4].text_frame, '文档存储策略：IndexedDB 主存储 + LocalStorage 轻量数据 + .scusim 导入导出')
    clear_content(s)
    items = [('IndexedDB', 'SCUSimDB / 对象仓库 scusim/saves，主键 id="current"：自动存档', RED_SOFT),
             ('LocalStorage', 'scusim:save:1 ~ scusim:save:6：6 个手动存档位', CARD),
             ('LocalStorage', 'scusim.gallery（结局图鉴）· scusim.settings（音量/动效/立绘）', CARD),
             ('LocalStorage', 'scusim.save.fallback：IndexedDB 不可用时的降级存档', RED_SOFT)]
    for i, (k, desc, fill) in enumerate(items):
        y = 1.66 + i * 0.84
        rect(s, 0.85, y, 6.10, 0.72, fill=fill, line=BORDER)
        text(s, 1.02, y + 0.10, 1.65, 0.26, k, size=10.5, bold=True, color=INK)
        text(s, 2.72, y + 0.12, 4.10, 0.50, desc, size=9.2, color=INK2, line=1.15)
    # 右上：.scusim 结构
    rect(s, 7.20, 1.66, 5.55, 2.30, fill=PAPER, line=BORDER)
    text(s, 7.42, 1.76, 5.1, 0.28, '.scusim 存档文件（SaveObject）', size=12.5, bold=True, color=RED)
    text(s, 7.42, 2.12, 5.1, 1.70,
         '{\n  "format": "scusim",\n  "version": 1,\n  "savedAt": 1764700000000,\n  "state": { …完整 GameState… }\n}',
         size=9.6, color=INK, font='Consolas', line=1.35)
    # 右下：三条保护
    rect(s, 7.20, 4.10, 5.55, 2.34, fill=RED_SOFT, line=RED_LINE)
    text(s, 7.42, 4.20, 5.1, 0.28, '写入 / 降级 / 恢复', size=12.5, bold=True, color=RED)
    text(s, 7.42, 4.56, 5.1, 1.80,
         '① IndexedDB 打开失败 → 静默改写 scusim.save.fallback\n'
         '② 两者都不可用 → 单局不可存档，但流程与结局完整\n'
         '③ 配额超限（QuotaExceededError）→ 提示改用导出备份\n'
         '④ 导入校验 format === "scusim" 且 state 存在，失败不覆盖当前局',
         size=9.4, color=INK2, line=1.32)
    text(s, 0.85, 5.10, 6.10, 0.28, '为什么用 IndexedDB 做主存储？', size=12.5, bold=True, color=RED)
    text(s, 0.85, 5.46, 6.10, 0.98,
         '容量数百 MB（LocalStorage 仅约 5MB）；写操作异步事务，不阻塞渲染线程；'
         '单条存档数 KB，序列化/反序列化远低于 500ms 指标。',
         size=9.6, color=INK2, line=1.35)


def p15(prs):
    s = prs.slides[14]
    clear_content(s)
    def uml(x, y, w, h, name, fields, methods, fill=PAPER):
        rect(s, x, y, w, h, fill=fill, line=RED, radius=0.03, lw=1.3)
        text(s, x + 0.08, y + 0.06, w - 0.16, 0.28, name, size=12, bold=True, color=INK, align=PP_ALIGN.CENTER)
        link(s, x, y + 0.38, x + w, y + 0.38, color=RED_LINE, lw=1.0, arrow=False)
        yy = y + 0.42
        for f in fields:
            text(s, x + 0.10, yy, w - 0.20, 0.24, f, size=9.4, color=INK2)
            yy += 0.23
        link(s, x, yy + 0.02, x + w, yy + 0.02, color=RED_LINE, lw=1.0, arrow=False)
        yy += 0.06
        for m in methods:
            text(s, x + 0.10, yy, w - 0.20, 0.24, m, size=9.4, color=BLUE)
            yy += 0.23
    x0, w, gapx = 0.85, 2.85, 0.12
    xs = [x0 + i * (w + gapx) for i in range(4)]
    uml(xs[0], 1.62, w, 1.95, 'engine.js（CSCI-1-3）',
        ['+ state: GameState', '+ config: Configs'],
        ['+ newGame(opts, cfg, rng)', '+ doAction(state, id, cfg)', '+ advance(state, cfg, rng)'])
    uml(xs[1], 1.62, w, 1.95, 'rhythm.js（CSCI-1）',
        ['- weekly: { lastEatTurn }'],
        ['+ applyWeeklyRules()', '+ applySocialRules()', '+ checkDropout()'])
    uml(xs[2], 1.62, w, 1.95, 'eventManager.js（CSCI-2）',
        ['- pool: Event[]'],
        ['+ computeWeight(ev, st, cfg)', '+ roll(state, cfg, rng)', '+ resolveEvent(...)'])
    uml(xs[3], 1.62, w, 1.95, 'academy.js（CSCI-1-5）',
        ['- exam: ExamConfig'],
        ['+ runFinalExam(state)', '+ subjectsFor(state)', '+ gradePoint(score)'])
    uml(xs[0], 3.86, w, 1.95, 'state.js / rng.js（1-1/1-2）',
        ['+ rngState: uint32', '- attrs: knowledge…'],
        ['+ computeTime(turn)', '+ clampAttrs(state)', '+ createRng(seed).next()'], fill=RED_SOFT)
    uml(xs[1], 3.86, w, 1.95, 'storage.js（CSCI-4）',
        ['- db: SCUSimDB / scusim/saves'],
        ['+ saveGame / loadGame()', '+ saveGameSlot(slot)', '+ exportSaveFile / import'], fill=RED_SOFT)
    uml(xs[2], 3.86, w, 1.95, 'audio.js（CSCI-7）',
        ['- bgm: 8 首 / sfx: 5 个'],
        ['+ playBgm(name)', '+ playSfx(name)', '+ setBgmVolume / setMuted'], fill=RED_SOFT)
    uml(xs[3], 3.86, w, 1.95, 'ending.js / relation.js',
        ['- endings[]: 19 条'],
        ['+ evaluateCondition()', '+ judgeEnding(state)', '+ changeAffinity(...)'], fill=RED_SOFT)
    link(s, xs[0] + w, 2.55, xs[1], 2.55, color=INK2, lw=1.4)
    link(s, xs[1] + w, 2.55, xs[2], 2.55, color=INK2, lw=1.4)
    link(s, xs[2] + w, 2.55, xs[3], 2.55, color=INK2, lw=1.4)
    text(s, 0.85, 5.96, 12.0, 0.30, '约定：除 newGame 外不新建 state；所有函数返回 { ok, state?, message?, reason? }；config 由 CSCI-6 注入。',
         size=10.5, color=INK3)
    text(s, 0.85, 6.30, 12.0, 0.28, '未列出的模块（economy / effects / storyline）见上一页 CSCI 划分表。', size=10, color=INK3)


def p16(prs):
    s = prs.slides[15]
    # 根实体字段：log → history[60]
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip() == 'endingId · log[]':
            set_tf(sh.text_frame, 'endingId · history[60]')
    # 清掉右侧配置面板与图例（x>8.0 或 y>6.4）
    for sh in list(s.shapes):
        if sh.left is None:
            continue
        if sh.left >= Inches(8.0) and sh.top >= Inches(1.5):
            sh._element.getparent().remove(sh._element)
    # 右侧面板重画
    rect(s, 8.05, 1.84, 4.55, 4.60, fill=CARD, line=RED, radius=0.04)
    text(s, 8.25, 1.92, 4.2, 0.26, 'config/*.json（11 张 · 两级校验）', size=11, bold=True, color=INK)
    link(s, 8.25, 2.22, 12.40, 2.22, color=RED_LINE, lw=1.0, arrow=False)
    text(s, 8.25, 2.28, 4.2, 0.22, '必修 7 张', size=9.5, bold=True, color=RED)
    text(s, 8.25, 2.50, 4.2, 0.42,
         'balance · colleges · tags · actions\n'
         'events · endings · locations', size=8.6, color=INK2, line=1.25)
    text(s, 8.25, 2.98, 4.2, 0.22, '可选 4 张（缺失即关闭对应子系统）', size=9.5, bold=True, color=RED)
    text(s, 8.25, 3.20, 4.2, 0.42,
         'characters · storylines\n'
         'events-characters · courses', size=8.6, color=INK2, line=1.25)
    text(s, 8.25, 3.68, 4.2, 0.22, '启动时构建 9 张索引 Map（O(1) 查找）', size=9.5, bold=True, color=RED)
    text(s, 8.25, 3.90, 4.2, 0.60,
         'collegesMap · tagsMap · actionsMap · eventsMap\n'
         'endingsMap · locationsMap · charactersMap\n'
         'storylinesMap · coursesMap', size=8.4, color=INK2, line=1.22)
    text(s, 8.25, 4.58, 4.2, 0.22, '两级校验', size=9.5, bold=True, color=RED)
    text(s, 8.25, 4.80, 4.2, 0.80,
         '致命：缺必修表 / 非法 JSON / 缺固定事件\n'
         '→ 全屏错误页，阻断启动\n'
         '非致命：选项不足、结局缺 priority\n'
         '→ 汇总 issues，toast 提示不阻断', size=8.4, color=INK2, line=1.22)
    text(s, 8.25, 5.68, 4.2, 0.22, '— 只读；存档只存 id，改配置不改存档 —', size=8.6, color=INK3, align=PP_ALIGN.CENTER)


def p17(prs):
    s = prs.slides[16]
    clear_content(s)
    rows = [
        ['字段', '类型 / 取值', '说明'],
        ['角色信息', '姓名 ≤12 字符；性别【男｜女】；collegeId', '开局六步确定，一局内不可修改'],
        ['attrs 四属性', '学识/社交/健康 [0,99]；金钱可为负', '每次结算后 clampAttrs 钳制'],
        ['时间 turn', '回合号 1~40', 'computeTime 换算学年 1~4、学期 1~2'],
        ['actionPoints', '0~4（整数）', '每回合重置为 4'],
        ['tags', 'string[3]', '属性修正叠加 + 事件权重影响'],
        ['绩点 / 挂科数', '绩点 0~4.0 保留 2 位；挂科 ≥0', '期末结算产生，累计挂科 ≥3 学业警告'],
        ['pendingEvent / flags', '对象 / 键值对', '待处理事件；剧情标记供条件求值'],
        ['history', '数组，环形缓冲 ≤60 条', '行动/考试/事件履历，随存档持久化'],
        ['relations / storylines', 'charId / lineId → 状态对象', '6 名角色好感 4 阶段；12 条线 status'],
    ]
    add_table(s, 0.85, 1.64, 8.55, rows, [2.4, 3.0, 3.15], size=9.6, head=10.2, row_h=0.40, max_h=4.30)
    # 右侧不变量
    rect(s, 9.65, 1.64, 3.20, 2.55, fill=RED_SOFT, line=RED_LINE)
    text(s, 9.86, 1.74, 2.8, 0.26, '四条不变量', size=11.5, bold=True, color=RED)
    text(s, 9.86, 2.08, 2.85, 2.00,
         '① 属性 ∈ [0,99]，金钱可为负\n\n'
         '② 回合 ∈ [1,40]，AP ∈ [0,4]\n\n'
         '③ 履历 ≤60 条（环形缓冲）\n\n'
         '④ 结局按 priority 严格判优', size=9.4, color=INK2, line=1.3)
    # 右侧存储介质
    rect(s, 9.65, 4.36, 3.20, 2.10, fill=CARD, line=BORDER)
    text(s, 9.86, 4.46, 2.8, 0.26, '存储介质（文档表 7-2）', size=10.5, bold=True, color=RED)
    text(s, 9.86, 4.80, 2.85, 1.60,
         '· IndexedDB：scusim/saves → current\n'
         '· LocalStorage：save:1~6 / gallery\n'
         '   / settings / save.fallback\n'
         '· 文件：*.scusim（format/version/state）',
         size=8.8, color=INK2, line=1.3)
    text(s, 0.85, 6.34, 12.0, 0.28,
         '不变量由 state.clampAttrs 钳制、tests/smoke.mjs 与 verify_* 断言守住。', size=10, color=INK3)


def main():
    prs = Presentation(TARGET)
    p09(prs)
    p12(prs)
    p15(prs)
    p16(prs)
    p17(prs)
    prs.save(TARGET)
    print('saved B')


if __name__ == '__main__':
    main()
