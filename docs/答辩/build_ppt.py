# -*- coding: utf-8 -*-
"""
生成《川大校园模拟器 SCUSim · 小组汇报》PPTX（16:9，25 页）
覆盖：封面 / 目录 / 背景需求 / 可行性 / 总体设计 / 详细设计 / 实现与演示 / 测试 / 分工 / 难点创新反思 / 改进 / 致谢
"""
import math
import os

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
from lxml import etree

OUT = r"D:\My_projects\SCUSim\docs\答辩\SCUSim_小组汇报.pptx"
os.makedirs(os.path.dirname(OUT), exist_ok=True)

# ---------------- 视觉令牌 ----------------
RED = RGBColor(0xB3, 0x12, 0x1A)
RED_SOFT = RGBColor(0xFC, 0xF3, 0xF2)
INK = RGBColor(0x1A, 0x14, 0x14)
INK2 = RGBColor(0x4A, 0x40, 0x3C)
INK3 = RGBColor(0x8A, 0x7D, 0x76)
PAPER = RGBColor(0xFF, 0xFF, 0xFF)
CARD = RGBColor(0xF8, 0xF4, 0xF2)
BORDER = RGBColor(0xE9, 0xDF, 0xD9)
GOLD = RGBColor(0xA8, 0x63, 0x0F)
GREEN = RGBColor(0x2F, 0x4A, 0x28)

W, H = 13.333, 7.5
FONT = "微软雅黑"
FONT_EN = "Segoe UI"


def rgb(h):
    h = h.lstrip('#')
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def set_run_font(run, size=None, bold=None, color=None, font=FONT):
    f = run.font
    if size is not None:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if color is not None:
        f.color.rgb = color
    f.name = font
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = etree.SubElement(rPr, qn('a:ea'))
    ea.set('typeface', font)


def add_text(slide, x, y, w, h, text, size=15, bold=False, color=INK, align=PP_ALIGN.LEFT,
             font=FONT, anchor=MSO_ANCHOR.TOP, line_spacing=1.18, space_after=3):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, line in enumerate(str(text).split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        run = p.add_run()
        run.text = line
        set_run_font(run, size=size, bold=bold, color=color, font=font)
    return box


def add_runs_line(slide, x, y, w, h, parts, size=15, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.18):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    for text, style in parts:
        run = p.add_run()
        run.text = text
        set_run_font(run, size=style.get('size', size), bold=style.get('bold', False),
                     color=style.get('color', INK), font=style.get('font', FONT))
    return box


def add_rect(slide, x, y, w, h, fill=CARD, line=BORDER, radius=0.06, line_w=1.0):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    try:
        shape.adjustments[0] = radius
    except Exception:
        pass
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w)
    shape.shadow.inherit = False
    return shape


def add_arrow(slide, x1, y1, x2, y2, color=RED, width=1.4, dash=False):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    ln = conn.line._get_or_add_ln()
    if dash:
        etree.SubElement(ln, qn('a:prstDash')).set('val', 'dash')
    tail = etree.SubElement(ln, qn('a:tailEnd'))
    tail.set('type', 'triangle')
    tail.set('w', 'med')
    tail.set('len', 'med')
    return conn


def hline(slide, x1, x2, y, color=BORDER, width=1.0):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y), Inches(x2), Inches(y))
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    return conn


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(W)
        self.prs.slide_height = Inches(H)
        self.blank = self.prs.slide_layouts[6]
        self.n = 0

    def new(self, section, title, subtitle=None):
        slide = self.prs.slides.add_slide(self.blank)
        self.n += 1
        add_rect(slide, 0, 0, W, H, fill=PAPER, line=None, radius=0)
        add_rect(slide, 0.52, 0.40, 0.075, 0.62, fill=RED, line=None, radius=0)
        add_text(slide, 0.72, 0.32, 8.0, 0.28, section, size=10.5, color=RED, bold=True)
        add_text(slide, 0.72, 0.60, 11.9, 0.56, title, size=25, bold=True, color=INK)
        if subtitle:
            add_text(slide, 0.72, 1.14, 11.9, 0.28, subtitle, size=10.5, color=INK3)
        hline(slide, 0.52, 12.81, 1.48)
        add_text(slide, 0.52, 7.10, 6.0, 0.26, 'SCUSim · 川大校园模拟器 · 4 小组', size=9, color=INK3)
        add_text(slide, 11.6, 7.08, 1.2, 0.3, '%02d / 25' % self.n, size=9.5, color=INK3, align=PP_ALIGN.RIGHT)
        return slide

    def save(self, path):
        self.prs.save(path)
        print('saved', path, '| slides =', len(self.prs.slides))
        return path


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def card(slide, x, y, w, h, title, lines, accent=RED, title_size=13.5, body_size=11.0, num=None):
    add_rect(slide, x, y, w, h, fill=CARD, line=BORDER)
    add_rect(slide, x, y + 0.14, 0.055, h - 0.28, fill=accent, line=None, radius=0)
    tx = x + 0.22
    if num is not None:
        add_text(slide, tx, y + 0.14, 0.4, 0.3, str(num), size=14, bold=True, color=accent)
        add_text(slide, tx + 0.38, y + 0.15, w - 0.66, 0.3, title, size=title_size, bold=True, color=INK)
    else:
        add_text(slide, tx, y + 0.15, w - 0.42, 0.3, title, size=title_size, bold=True, color=INK)
    if lines:
        add_text(slide, tx, y + 0.56, w - 0.42, h - 0.66, '\n'.join(lines), size=body_size,
                 color=INK2, line_spacing=1.3, space_after=2)


def kpi(slide, x, y, w, value, label):
    add_text(slide, x, y, w, 0.58, value, size=28, bold=True, color=RED, align=PP_ALIGN.CENTER)
    add_text(slide, x, y + 0.60, w, 0.3, label, size=10.5, color=INK3, align=PP_ALIGN.CENTER)


def text_lines(text, width_in, font_size, cpi_factor=66.0):
    """粗算一段文字在给定宽度内要占几行（中文按 66/字号 字/英寸估算）。"""
    cpi = cpi_factor / max(font_size, 6)
    per_line = max(4.0, width_in * cpi)
    total = 0
    for line in str(text).split('\n'):
        total += max(1, math.ceil(len(line) / per_line))
    return total


def table(slide, x, y, w, rows, col_ratio, font_size=10.5, head_size=10.5, head_fill=RED,
          pad=0.16, line_factor=1.42, max_h=5.2, row_min=0.34):
    n_rows, n_cols = len(rows), len(rows[0])
    widths = [w * r / sum(col_ratio) for r in col_ratio]
    heights = []
    for ri, row in enumerate(rows):
        lines = max(text_lines(cell, widths[ci] - 0.16, head_size if ri == 0 else font_size)
                    for ci, cell in enumerate(row))
        heights.append(max(row_min, lines * (font_size * line_factor / 72.0) + pad))
    total = sum(heights)
    if total > max_h:
        scale = max_h / total
        heights = [h * scale for h in heights]
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(total))
    tbl = shape.table
    for ci, cw in enumerate(widths):
        tbl.columns[ci].width = Emu(int(Inches(cw)))
    for ri, row in enumerate(rows):
        tbl.rows[ri].height = Inches(heights[ri])
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            p.line_spacing = 1.1
            run = p.add_run()
            run.text = str(val)
            is_head = ri == 0
            set_run_font(run, size=head_size if is_head else font_size, bold=is_head,
                         color=PAPER if is_head else INK2)
            cell.fill.solid()
            cell.fill.fore_color.rgb = head_fill if is_head else (CARD if ri % 2 == 0 else PAPER)
    return tbl, total


# =====================================================================
def build():
    d = Deck()

    # ---------------- 01 封面 ----------------
    s = d.prs.slides.add_slide(d.blank)
    d.n += 1
    add_rect(s, 0, 0, W, H, fill=PAPER, line=None, radius=0)
    add_rect(s, 0, 0, W, 0.16, fill=RED, line=None, radius=0)
    add_rect(s, 0.9, 1.25, 0.10, 1.86, fill=RED, line=None, radius=0)
    add_text(s, 1.16, 1.20, 9.0, 0.32, '软件工程 · 课程设计项目汇报', size=13, color=RED, bold=True)
    add_text(s, 1.16, 1.60, 11.2, 0.95, '川大校园模拟器 SCUSim', size=50, bold=True, color=INK)
    add_text(s, 1.16, 2.70, 11.2, 0.4, '一个链接，过完四年川大 —— 四十个回合的校园人生模拟', size=16.5, color=INK2)
    add_text(s, 1.16, 3.22, 11.2, 0.3, '原生 ES Modules · 零运行时依赖 · 配置驱动 · 确定性随机', size=11, color=INK3)
    info = [
        ('项目名称', 'SCUSim · 基于配置驱动的川大校园生活模拟器'),
        ('课程名称', '软件工程（课程设计）'),
        ('小组名称', '4 小组'),
        ('组员名单', '【A 姓名】（学号）　【B 姓名】（学号）　【C 姓名】（学号）　【D 姓名】（学号）'),
        ('指导老师', '【指导老师姓名】'),
        ('汇报日期', '2026 年 12 月 2 日'),
    ]
    y = 4.18
    for k, v in info:
        add_text(s, 1.16, y + 0.02, 1.3, 0.3, k, size=10.5, color=INK3, bold=True)
        add_text(s, 2.50, y, 10.0, 0.3, v, size=12, color=INK)
        y += 0.42
    add_text(s, 1.16, 7.02, 8.6, 0.28, '演示地址：随课堂投屏直接打开（浏览器即玩，无需注册与安装）', size=9.5, color=INK3)
    notes(s, '开场 20 秒：各位老师好，我们是 4 小组，项目是《川大校园模拟器》。'
             '一句话概括：把"川大四年"做成一款点着玩、刷新不断档、还能复盘的回合制模拟器。'
             '稍后直接打开链接演示，先讲为什么做、怎么设计、怎么测。')

    # ---------------- 02 目录 ----------------
    s = d.new('CONTENTS', '汇报目录', '10 个部分：从需求到实现、测试与团队反思')
    toc = [
        ('01', '项目背景 & 需求分析'), ('02', '可行性分析'), ('03', '系统总体设计'),
        ('04', '详细设计'), ('05', '系统实现 & 功能演示'), ('06', '测试方案与结果'),
        ('07', '小组分工 & 进度管理'), ('08', '难点、创新点 & 反思'),
        ('09', '后续改进方向'), ('10', '致谢 & Q&A'),
    ]
    for i, (no, name) in enumerate(toc):
        col, row = i % 2, i // 2
        x, y = 0.75 + col * 6.15, 1.72 + row * 0.90
        add_rect(s, x, y, 0.70, 0.60, fill=RED if i < 5 else CARD, line=None if i < 5 else BORDER, radius=0.14)
        add_text(s, x, y + 0.13, 0.70, 0.34, no, size=14, bold=True,
                 color=PAPER if i < 5 else INK3, align=PP_ALIGN.CENTER)
        add_text(s, x + 0.88, y + 0.14, 4.9, 0.34, name, size=15, bold=i < 5, color=INK)
    add_text(s, 0.75, 6.42, 11.9, 0.3, '讲述顺序：为什么做 → 怎么建 → 做成什么样 → 怎么验证 → 团队与反思。', size=10.5, color=INK3)
    notes(s, '10 个部分，重点在第 5 部分（实现与演示）和第 6 部分（测试）——'
             '这是我们投入最多、也最能说明工程能力的地方。')

    # ---------------- 03 痛点 ----------------
    s = d.new('01 项目背景 & 需求分析', '现实痛点：校园题材"有共鸣、难做好"', '为什么做一款校园模拟器，而不是又一个刷题小程序')
    card(s, 0.75, 1.68, 3.90, 2.30, '内容一次读完就枯竭', [
        '传统文字冒险：剧情写死、分支有限，',
        '读完一遍就没有再玩的理由。',
    ], num=1)
    card(s, 4.85, 1.68, 3.90, 2.30, '只有剧情、没有系统', [
        '同类作品往往是"看故事"，学业、开销、',
        '身体、人际之间没有相互牵制，玩不出取舍。',
    ], num=2)
    card(s, 8.95, 1.68, 3.85, 2.30, '想玩却没时间没设备', [
        '客户端安装、注册打卡、长对局，',
        '碎片时间根本进不去。',
    ], num=3)
    add_rect(s, 0.75, 4.24, 12.05, 1.34, fill=RED_SOFT, line=BORDER)
    add_text(s, 1.00, 4.40, 2.0, 0.3, '我们的回答', size=11.5, bold=True, color=RED)
    add_text(s, 1.00, 4.76, 11.5, 0.66,
             '用「配置驱动的回合制模拟」承载校园生活：40 个回合、每月 4 个行动点，学业 / 金钱 / 健康 / 社交互相咬合，'
             '剧情由 6 名角色、12 条线驱动 —— 打开浏览器就能玩，刷新不丢档，每局都不一样。', size=12, color=INK2)
    add_text(s, 0.75, 5.86, 12.05, 0.7,
             '设计落点：系统负责"每局都有取舍"，内容负责"有代入感"；两条腿都要，缺一条就会变成玩具或小说。',
             size=11, color=INK3)
    notes(s, '三个痛点：内容枯竭、缺少系统联动、进入门槛高。我们的答案是"系统 + 内容"双轮，'
             '这两点在后面的需求和架构里都能对上。')

    # ---------------- 04 目标用户 ----------------
    s = d.new('01 项目背景 & 需求分析', '面向谁：三类用户、三个真实场景', '')
    users = [
        ('在校生（新生为主）', ['想知道"大学四年大概长什么样"', '对绩点、社团、健康、花销没概念', '希望 10 分钟就能体验一轮']),
        ('文字模拟 / 养成玩家', ['喜欢选择带来的后果', '在意数值与剧情的联动', '会反复重开、比较不同结局']),
        ('校友 / 准新生', ['对校园地标、季节、专业有情感', '愿意为"熟悉感"停留几分钟', '顺手分享给同学']),
    ]
    for i, (name, lines) in enumerate(users):
        card(s, 0.75 + i * 4.10, 1.68, 3.80, 2.55, name, lines, title_size=12.5, body_size=10.8)
    add_rect(s, 0.75, 4.46, 12.05, 1.10, fill=CARD, line=BORDER)
    add_text(s, 1.00, 4.60, 2.2, 0.3, '使用场景', size=11, bold=True, color=RED)
    add_text(s, 1.00, 4.94, 11.4, 0.55,
             '课间 10 分钟 / 宿舍睡前：打开链接 → 继续上次进度 → 做 2~3 个行动 → 看一次结算；'
             '课堂演示：40 个回合可以从开局一路走到结局。', size=11.2, color=INK2)
    add_text(s, 0.75, 5.82, 12.05, 0.8,
             '由此确定两条硬约束：零依赖静态部署（打开就能玩）、自动存档 + 刷新续玩（随时进出）。',
             size=11.5, color=RED, bold=True)
    notes(s, '用户定位决定产品形态：轻量、可随时进出。所以技术上坚持纯静态零依赖，'
             '交互上做自动存档 + 刷新续玩。')

    # ---------------- 05 功能需求 ----------------
    s = d.new('01 项目背景 & 需求分析', '功能性需求：玩家能做的 7 类操作', '对应设计说明书 18 条功能需求（RTM-1.1.0 ~ RTM-6.2.0），全部落地')
    rows = [
        ['#', '功能', '玩家可以做什么', '实现要点'],
        ['1', '开局创建', '姓名 / 性别 / 学院 / 20 点属性 / 3 个标签 / 立绘', '六步向导，标签带属性加成与事件权重'],
        ['2', '回合行动', '17 个地点（江安 + 望江）、7 种行动、每月 4 个行动点', '地点限制行动，跨校区换点不耗行动点'],
        ['3', '事件与选择', '241 条事件（4 固定 + 237 随机），选项带前置条件', '权重池抽取 + 冷却，结果立即反馈'],
        ['4', '剧情与好感', '6 名可攻略角色、12 条剧情线、好感 5 档', '窗口内推进，错过即断线，一局一条主线'],
        ['5', '学业与结局', '8 次期末考、212 门课、19 种结局', '公共课 + 专业课算分，按优先级判定'],
        ['6', '存档与图鉴', '自动存档 + 6 个手动位、导出 .scusim、结局图鉴', 'localStorage + 版本校验，跨周目保留'],
    ]
    _, p5h = table(s, 0.75, 1.66, 12.05, rows, [0.5, 1.7, 5.5, 4.4], font_size=10.2, head_size=10.2, row_min=0.50)
    y5 = 1.66 + p5h + 0.16
    add_text(s, 0.75, y5, 12.05, 0.28, '第 7 类"体验层"：键盘操作、剧情回放、设置（音量 / 动效 / 立绘）、窄窗口适配、HUD 状态提醒',
             size=9.8, color=INK3)
    add_text(s, 0.75, y5 + 0.36, 6.0, 0.26, '内容规模（全部为 JSON 配置，可继续增长）', size=10, color=INK3, bold=True)
    stats = [('12', '性格标签'), ('7', '行动'), ('17', '地点'), ('241', '事件'),
             ('19', '结局'), ('212', '课程'), ('6', '角色'), ('40', '回合')]
    for i, (v, l) in enumerate(stats):
        kpi(s, 0.75 + i * 1.50, y5 + 0.66, 1.40, v, l)
    notes(s, '功能全景：18 条 RTM 全部实现。规模数字说明不是 demo 级别：'
             '241 条事件、212 门课、19 个结局，而且都在 JSON 里，可以继续加。')

    # ---------------- 06 非功能需求 ----------------
    s = d.new('01 项目背景 & 需求分析', '非功能性需求与需求约束', '约束不是"限制"，而是架构取舍的依据')
    card(s, 0.75, 1.64, 5.95, 1.62, '性能与体积', ['纯静态、无构建：首屏只有 1 个 HTML + 4 个模块请求；',
                                             '配置 13.6k 行 JSON 一次加载后常驻内存。'], body_size=10.4)
    card(s, 6.85, 1.64, 5.95, 1.62, '易用性', ['零注册、零安装；键盘可玩；刷新回到当前周；',
                                           'HUD 用一句话提示"现在最该处理什么"。'], body_size=10.4)
    card(s, 0.75, 3.42, 5.95, 1.62, '可扩展性', ['内容与代码分离：新增事件 / 结局只改 config/*.json；',
                                            'schema 校验 + 内容 lint 兜住格式错误。'], body_size=10.4)
    card(s, 6.85, 3.42, 5.95, 1.62, '安全性', ['无后端、无账号、不采集任何数据；',
                                           '导入时校验 format/version，坏档不覆盖。'], body_size=10.4)
    add_rect(s, 0.75, 5.22, 12.05, 1.42, fill=RED_SOFT, line=BORDER)
    add_text(s, 1.00, 5.36, 3.2, 0.3, '需求约束（硬红线）', size=11, bold=True, color=RED)
    add_text(s, 1.00, 5.70, 11.4, 0.86,
             '① 纯前端、零运行时依赖、不得引入构建工具　② 4 人 5 周完成（课程周期）\n'
             '③ 随机数唯一入口 + 确定性可复现　④ 内容必须外置为配置，代码里不写死剧情与数值',
             size=11.2, color=INK2, line_spacing=1.4)
    notes(s, '四条硬约束每一条都影响了架构：零依赖 → 原生模块；5 周 → 契约先行；'
             '确定性 → 单一 RNG 入口；内容外置 → 配置驱动。')

    # ---------------- 07 可行性 ----------------
    s = d.new('02 可行性分析', '可行性与风险：为什么这个方案能落地', '')
    feas = [
        ('技术可行', ['浏览器原生能力足够：ES Modules + CSS 变量 + localStorage',
                    '难点不在技术栈，而在内容量与数值平衡']),
        ('经济可行', ['Cloudflare Pages 免费额度托管静态站，',
                    '无服务器、无数据库，边际成本 = 0']),
        ('操作可行', ['双击 index.html 或打开链接即可，',
                    '零注册、零安装，手机浏览器也能打开']),
    ]
    for i, (name, lines) in enumerate(feas):
        card(s, 0.75, 1.64 + i * 1.18, 5.95, 1.10, name, lines, title_size=12, body_size=9.4)
    add_text(s, 0.75, 5.16, 5.95, 0.28, '主要风险与对策', size=11, bold=True, color=RED)
    rows = [
        ['风险', '对策'],
        ['4 人并行改同一份配置 → 冲突', 'W0 契约冻结 + 文件白名单 + 每周验收门禁'],
        ['数值不平衡（挂科率 / 结局分布）', '阈值外置 balance.json，用模拟脚本回归'],
        ['无后端却要"续玩"体验', '自动存档 + 路由记忆 + 启动续玩开关'],
    ]
    table(s, 0.75, 5.46, 12.05, rows, [4.6, 7.4], font_size=9.6, head_size=9.8, row_min=0.36)
    add_rect(s, 6.95, 1.64, 5.85, 3.32, fill=RED_SOFT, line=BORDER)
    add_text(s, 7.20, 1.86, 5.4, 0.3, '结论', size=11.5, bold=True, color=RED)
    add_text(s, 7.20, 2.22, 5.4, 2.4,
             '技术、成本、操作三条都成立。\n\n真正的风险只有两件事：协作会不会打架、内容会不会出错。\n\n'
             '所以我们的工程手段几乎都押在这两处：契约先行、配置校验、每周可复跑的验收脚本。',
             size=10.8, color=INK2, line_spacing=1.45)
    notes(s, '可行性结论：方案成立。风险集中在协作与内容，'
             '这也解释了为什么我们的工程实践都在解决"并行不打架"和"内容不出错"。')

    # ---------------- 08 总体架构 ----------------
    s = d.new('03 系统总体设计', '总体架构：六层 CSCI + 单向依赖', 'B/S 架构 · 纯静态 · 浏览器内完成全部计算')
    bands = [
        ('表现层　UI（CSCI-5）', 'index.html · css/style.css · src/ui/ui.js（零 import，只读 ViewModel）', 1.66, 0.80),
        ('协调层　Main（CSCI-6）', 'src/main.js（唯一同时接触 engine / storage / ui 的编排层）', 2.70, 0.80),
        ('领域层　Core / Events（CSCI-1 / 2）',
         'engine · state · rng · ending · storyline · relation · rhythm · economy · academy · effects · eventManager', 3.74, 0.95),
        ('支撑层　Config / Storage（CSCI-3 / 4）',
         'loader.js + schema.js ← config/*.json（10 份）　｜　storage.js → localStorage / IndexedDB', 4.93, 0.95),
    ]
    for i, (name, desc, y, h) in enumerate(bands):
        add_rect(s, 0.75, y, 12.05, h, fill=CARD if i % 2 == 0 else RED_SOFT, line=BORDER)
        add_text(s, 1.00, y + 0.10, 4.6, 0.3, name, size=11.5, bold=True, color=RED)
        add_text(s, 1.00, y + 0.42, 11.6, 0.46, desc, size=9.8, color=INK2, line_spacing=1.2)
    add_arrow(s, 6.77, 2.46, 6.77, 2.68, width=1.6)
    add_arrow(s, 6.77, 3.50, 6.77, 3.72, width=1.6)
    add_arrow(s, 6.77, 4.69, 6.77, 4.91, width=1.6)
    add_rect(s, 0.75, 6.02, 12.05, 0.86, fill=INK, line=None)
    add_text(s, 0.98, 6.13, 1.6, 0.28, '依赖红线', size=10, bold=True, color=rgb('FFD9D6'))
    add_text(s, 0.98, 6.42, 11.6, 0.42,
             'core / events / config 不得 import storage 或 ui，不得访问 window/document/localStorage；随机数唯一入口 rng.js；仅 main.js 可同时触达三端。',
             size=10, color=rgb('F2ECE8'))
    notes(s, '架构一句话：浏览器里跑的分层单体。UI 零 import 只读视图模型，main 编排，'
             '下面是可测的纯逻辑层和配置/存储层。红线的价值是"能被机器检查"——core 层不碰 DOM，所以能直接在 Node 里跑测试。')

    # ---------------- 09 模块划分 ----------------
    s = d.new('03 系统总体设计', '模块划分：6 个 CSCI 与对应负责人', '每个 CSCI 有唯一负责人，跨模块只走契约')
    rows = [
        ['CSCI', '模块（代码位置）', '负责人', '关键职责'],
        ['CSCI-1', 'GameCore：core/{rng,state,engine,ending,storyline,relation,rhythm}', 'A', '状态机、回合推进、行动校验、结局判定、剧情线、每周规则'],
        ['CSCI-2', 'EventSystem：events/eventManager.js', 'B', '事件权重池、抽取与冷却、选项可用性与结算'],
        ['CSCI-3', 'ConfigLoader：config/{loader,schema}.js + config/*.json', 'D / B', '10 份配置加载、结构校验、内容与数值维护'],
        ['CSCI-4', 'StorageService：storage/storage.js', 'D', '自动 / 手动存档、图鉴、设置、.scusim 导入导出'],
        ['CSCI-5', 'UI：ui/ui.js + index.html + css', 'C', '渲染、动效、键盘、响应式、文案'],
        ['CSCI-6', 'Boot：main.js', 'A', '编排三端、弹窗队列、续玩与路由记忆'],
    ]
    _, th = table(s, 0.75, 1.66, 12.05, rows, [1.15, 4.6, 1.05, 5.15], font_size=9.6, head_size=9.8)
    y0 = 1.66 + th + 0.28
    add_text(s, 0.75, y0, 12.05, 0.28, '模块交互（谁调谁）', size=10, color=INK3, bold=True)
    chain = [('ui', 0.75), ('main', 2.55), ('engine', 4.35), ('规则模块', 6.35), ('config', 8.55)]
    for name, x in chain:
        add_rect(s, x, y0 + 0.34, 1.55, 0.50, fill=CARD, line=BORDER, radius=0.14)
        add_text(s, x, y0 + 0.45, 1.55, 0.28, name, size=10.2, bold=True, color=INK, align=PP_ALIGN.CENTER)
    for i in range(len(chain) - 1):
        x1 = chain[i][1] + 1.57
        x2 = chain[i + 1][1] - 0.02
        add_arrow(s, x1, y0 + 0.59, x2, y0 + 0.59, width=1.2)
    add_rect(s, 10.70, y0 + 0.34, 1.60, 0.50, fill=PAPER, line=BORDER, radius=0.14)
    add_text(s, 10.70, y0 + 0.45, 1.60, 0.28, 'storage', size=10.2, bold=True, color=INK2, align=PP_ALIGN.CENTER)
    add_arrow(s, 3.33, y0 + 0.86, 11.46, y0 + 0.86, color=INK3, width=1.0, dash=True)
    add_text(s, 4.6, y0 + 0.90, 5.6, 0.24, 'main 负责读写存档（core 层不碰存储）', size=8.4, color=INK3)
    notes(s, '六个 CSCI 对应四个人，边界清晰：A 引擎与集成、B 规则与内容、C 界面、D 配置存储与测试。'
             '任何一个人卡住，其他人还能按契约往下做。')

    # ---------------- 10 技术栈 ----------------
    s = d.new('03 系统总体设计', '技术选型：为什么"什么都不用"', '选型原则：课程约束 + 演示稳定 + 可测试')
    rows = [
        ['层', '选型', '为什么'],
        ['前端框架', '原生 ES2020 Modules（无框架、无构建）', '改一行刷新即生效；静态托管零配置；包体最小'],
        ['样式', '原生 CSS + CSS 变量（188 个设计令牌）', '一套变量做季节皮肤与双校区色调，断点可控'],
        ['状态管理', '单一 GameState + 显式传参', '可序列化即存档；可在 Node 里直接断言'],
        ['存储', 'localStorage + IndexedDB（降级）', '无后端也能存档；容量不足自动降级不报错'],
        ['随机', '自研 PRNG（种子可序列化）', '同种子复现整局：测试可断言、缺陷可复现'],
        ['服务 / 测试', 'Node 原生 http + 自研断言脚本', '零依赖；17 套回归 + 5 套单测'],
    ]
    table(s, 0.75, 1.68, 12.05, rows, [1.6, 5.1, 5.35], font_size=10.2, head_size=10.2)
    add_text(s, 0.75, 4.36, 12.05, 0.28, '为什么不用 React / Vue / Vite？', size=11, bold=True, color=RED)
    add_text(s, 0.75, 4.70, 12.05, 1.30,
             '① 课程硬约束：零运行时依赖，Cloudflare Pages 选 None 预设、Build 留空；\n'
             '② 演示风险：任何构建失败都会在答辩现场变成事故；\n'
             '③ 学习目标：把"状态机 + 渲染"亲手写一遍，比调框架更清楚为什么要有框架。',
             size=10.8, color=INK2, line_spacing=1.4)
    add_text(s, 0.75, 5.72, 12.05, 0.3,
             '结果：整站 0 个第三方运行时依赖，部署只需上传静态文件 —— 这也让"一个链接就能玩"成立。',
             size=10, color=RED, bold=True)
    notes(s, '技术选型的核心是减法：不用框架不是不会用，而是课程约束下最稳的方案。'
             '省下的复杂度投入到内容、测试和体验上。')

    # ---------------- 11 数据设计 ----------------
    s = d.new('04 详细设计', '数据设计：一份可序列化的 GameState', '没有数据库 —— 存档即状态快照；跨表关系用配置 id 关联')
    rows = [
        ['字段', '类型', '说明'],
        ['version · seed · rngState', 'string / uint32', '存档版本（拒绝不兼容）+ 随机种子与 RNG 内部状态'],
        ['turn · actionPoints', 'int 1..40 / 0..4', '回合与行动点，每回合重置 4 点'],
        ['player', 'object', '姓名 / 性别 / 学院 / 立绘 / 四项属性 / 3 标签 / 地点 / 每周状态'],
        ['academics', 'object', '学期成绩、绩点、挂科数、论文等级、履历'],
        ['relations · storylines', 'object', '6 名角色好感与阶段 · 12 条线的步进与状态'],
        ['pendingEvent · eventHistory', 'object|null / array', '待结算事件（刷新可恢复）· 已发生事件（防重复）'],
        ['log · endingId', 'array / string|null', '玩家可见流水（回放用）· 命中结局'],
    ]
    table(s, 0.75, 1.66, 7.25, rows, [2.9, 2.1, 6.0], font_size=9.2, head_size=9.6)
    add_text(s, 8.30, 1.64, 4.5, 0.28, '持久化结构（浏览器侧 4 个 key）', size=10.5, bold=True, color=RED)
    keys = [('scusim.save', '自动存档（快照）'), ('scusim.slots', '6 个手动存档位'),
            ('scusim.gallery', '结局图鉴（跨周目）'), ('scusim:route', '上次所在页面（刷新续玩）')]
    for i, (k, desc) in enumerate(keys):
        y = 1.98 + i * 0.62
        add_rect(s, 8.30, y, 4.48, 0.52, fill=CARD, line=BORDER, radius=0.12)
        add_text(s, 8.44, y + 0.13, 1.9, 0.28, k, size=9.8, bold=True, color=INK, font=FONT_EN)
        add_text(s, 10.36, y + 0.14, 2.3, 0.28, desc, size=9.2, color=INK2)
    add_rect(s, 8.30, 4.64, 4.48, 1.94, fill=RED_SOFT, line=BORDER)
    add_text(s, 8.50, 4.78, 4.0, 0.28, '"外键"：与配置文件的 id 关联', size=10, bold=True, color=RED)
    add_text(s, 8.50, 5.10, 4.0, 1.36,
             'player.collegeId → colleges.json\nplayer.tags[]   → tags.json\n'
             'relations[charId] → characters.json\npendingEvent.eventId → events.json',
             size=9.2, color=INK2, line_spacing=1.5)
    notes(s, '纯前端项目，"数据库"就是一份可序列化的状态对象。'
             '好处：存档、导入导出、测试复现都变成同一件事 —— 把对象存下来、读回来。')

    # ---------------- 12 核心模块 ----------------
    s = d.new('04 详细设计', '核心模块设计：函数式模块 + 单一状态', '不用继承体系 —— 用"纯模块 + 显式 state"换取可测试性')
    core = ['rng', 'state', 'engine', 'ending', 'storyline', 'relation', 'rhythm']
    add_text(s, 0.75, 1.58, 6.0, 0.28, '核心引擎（CSCI-1 · A）', size=10, bold=True, color=RED)
    for i, m in enumerate(core):
        x = 0.75 + i * 1.26
        add_rect(s, x, 1.90, 1.16, 0.56, fill=RED_SOFT, line=BORDER, radius=0.14)
        add_text(s, x, 2.03, 1.16, 0.28, m, size=10, bold=True, color=INK, align=PP_ALIGN.CENTER, font=FONT_EN)
    add_text(s, 0.75, 2.62, 6.0, 0.28, '规则与内容（CSCI-2 · B）', size=10, bold=True, color=RED)
    rules = ['economy', 'academy', 'effects', 'eventManager']
    for i, m in enumerate(rules):
        x = 0.75 + i * 2.15
        add_rect(s, x, 2.94, 2.0, 0.56, fill=CARD, line=BORDER, radius=0.14)
        add_text(s, x, 3.07, 2.0, 0.28, m, size=10, bold=True, color=INK, align=PP_ALIGN.CENTER, font=FONT_EN)
    add_text(s, 0.75, 3.64, 6.0, 0.28, '支撑层（CSCI-3/4/5/6）', size=10, bold=True, color=RED)
    side = [('loader / schema', 0.75, 2.0), ('storage', 3.10, 2.0), ('ui', 5.30, 1.6), ('main', 7.30, 1.9)]
    for name, x, w in side:
        add_rect(s, x, 3.96, w, 0.56, fill=PAPER, line=BORDER, radius=0.14)
        add_text(s, x, 4.09, w, 0.28, name, size=10, bold=True, color=INK2, align=PP_ALIGN.CENTER, font=FONT_EN)
    add_arrow(s, 6.77, 2.46, 6.77, 2.80, width=1.2)
    add_text(s, 6.92, 2.52, 3.4, 0.22, 'engine 调用规则模块', size=8.2, color=INK3)
    add_arrow(s, 6.77, 3.50, 6.77, 3.82, width=1.2)
    add_text(s, 6.92, 3.56, 4.4, 0.22, 'main 加载配置、读写存档、驱动 UI', size=8.2, color=INK3)
    rows = [
        ['设计约定', '具体做法', '带来的好处'],
        ['状态所有权', '除 newGame 外不新建 state，函数就地修改并返回结果', '存档一致，避免"双份真相"'],
        ['统一返回', '所有 API 返回 { ok, state?, message?, reason? }', 'UI 只判断 ok/reason，不靠异常猜'],
        ['依赖注入', 'config 由 main 加载后注入，模块不 import 配置', 'Node 测试可直接注入夹具'],
        ['副作用隔离', '只有 main 碰 storage / ui；core 不碰 DOM 与计时器', '核心逻辑 100% 可在 Node 断言'],
    ]
    table(s, 0.75, 4.78, 12.05, rows, [2.1, 6.4, 3.55], font_size=9.6, head_size=10)
    notes(s, '四条约定是团队能并行的关键：统一返回结构、配置注入、副作用隔离、状态单一所有者。')

    # ---------------- 13 接口设计 ----------------
    s = d.new('04 详细设计', '接口设计：8 个核心 API + 一层回调契约', '同源静态部署，但"层与层"之间仍是严格接口')
    add_rect(s, 0.75, 1.64, 12.05, 0.56, fill=INK, line=None)
    add_runs_line(s, 0.98, 1.76, 11.6, 0.3, [
        ('统一返回：', {'size': 10, 'bold': True, 'color': rgb('FFD9D6')}),
        ('{ ok: boolean, state?: GameState, message?: string, reason?: string }',
         {'size': 10, 'color': rgb('F2ECE8'), 'font': FONT_EN}),
    ])
    rows = [
        ['API', '入参', '出参 / 说明'],
        ['newGame(options, config, rng)', '姓名 / 性别 / 学院 / 属性 / 标签 / 种子', '创建首局；属性总和必须 = 20'],
        ['doAction(state, actionId, config, rng)', '行动 id（7 种）', '扣行动点、结算属性与金钱、写日志'],
        ['advance(state, config, rng)', '—', '每周规则 → 事件 / 考试 → 结局判定'],
        ['resolveEvent(state, eventId, choiceId, …)', '事件 id + 选项 id', '结算选项效果、推进剧情线、写好题'],
        ['saveGame / loadGame(state)', '—', 'Promise；坏档或版本不兼容返回 reason'],
        ['exportSaveFile / importSaveFile', 'state / File', '产出 .scusim；导入校验失败不覆盖'],
    ]
    _, th = table(s, 0.75, 2.38, 12.05, rows, [4.2, 3.5, 4.35], font_size=9.6, head_size=10)
    y0 = 2.38 + th + 0.24
    add_text(s, 0.75, y0, 12.05, 0.26, 'UI 层回调契约（main → ui；UI 从不直接改 state）', size=10, bold=True, color=RED)
    add_text(s, 0.75, y0 + 0.32, 12.05, 0.8,
             'onNewGame(options) · onLoadGame() · onAction(actionId) · onAdvance() · onResolveEvent(choiceId)\n'
             'onMoveLocation(id) · onOpenSaveSlots() / onSaveSlot(n) / onLoadSlot(n) · onExport() / onImport(file)',
             size=9.4, color=INK2, line_spacing=1.45, font=FONT_EN)
    notes(s, '接口设计的重点不是 REST，而是层间契约：8 个核心函数 + 一组 UI 回调。'
             '所有函数统一返回 ok/reason，UI 不需要猜异常；UI 也从不直接改状态，只能回调。')

    # ---------------- 14 时序 ----------------
    s = d.new('04 详细设计', '核心流程时序：一周是怎么走完的', '主线一：执行行动 / 换地点；主线二：推进到下一周（含结算、事件、考试）')
    lanes = [('玩家', 0.80), ('UI（ui.js）', 2.95), ('Main', 5.10), ('Engine', 7.25), ('规则 / 事件', 9.40), ('Storage', 11.45)]
    for name, x in lanes:
        add_text(s, x, 1.56, 2.0, 0.28, name, size=9.6, bold=True,
                 color=RED if name in ('Main', 'Engine') else INK2)
        conn = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x + 0.62), Inches(1.90), Inches(x + 0.62), Inches(6.28))
        conn.line.color.rgb = BORDER
        conn.line.width = Pt(1)
    steps = [
        ('点击行动卡 / 地图图钉', 0, 1),
        ('onAction / onMoveLocation', 1, 2),
        ('doAction 校验 AP · 健康 · 负债', 2, 3),
        ('结算 effects + 每周规则', 3, 4),
        ('返回 { ok, state } → 重新渲染', 3, 1),
        ('点「进入下一周」/ AP 耗尽', 0, 2),
        ('advance：规则 → 事件 → 考试 → 结局', 2, 3),
        ('saveGame(state) 自动存档', 2, 5),
    ]
    xs = [x + 0.62 for _, x in lanes]
    for i, (text, a, b) in enumerate(steps):
        y = 2.20 + i * 0.50
        x1, x2 = xs[a], xs[b]
        add_arrow(s, x1, y, x2, y, color=RED, width=1.25)
        center = (x1 + x2) / 2
        wid = abs(x2 - x1) + 1.7
        left = max(0.55, min(center - wid / 2, 12.7 - wid))
        add_text(s, left, y - 0.30, wid, 0.26, text, size=8.2, color=INK2, align=PP_ALIGN.CENTER)
    add_text(s, 0.80, 6.40, 6.4, 0.62,
             '关键点：引擎不碰 DOM、不自己存盘；存盘与渲染都由 main 触发 —— '
             '所以"刷新续玩"只需在 main 加一条路由记忆。',
             size=8.8, color=INK3, line_spacing=1.3)
    add_text(s, 7.55, 6.40, 5.2, 0.62,
             '异常路径：AP 不足 / 健康 0 / 负债 / 有待结算事件，一律返回 reason，UI 置灰提示，不抛异常。',
             size=8.8, color=INK3, line_spacing=1.3)
    notes(s, '两条主线：行动与推进。注意 Engine 不碰 DOM 也不存盘，'
             '所以刷新续玩只要在 main 层加一条路由记忆，不用改引擎 —— 这是分层带来的实际收益。')

    # ---------------- 15 开发环境 ----------------
    s = d.new('05 系统实现 & 功能演示', '开发环境与版本控制', '零构建：改文件 → 刷新页面，所见即所得')
    card(s, 0.75, 1.68, 3.85, 1.86, '开发环境', ['VS Code + Node.js 24', 'Chrome / Edge（Chromium）', '无打包、无构建、无运行时依赖'],
         title_size=12, body_size=10.2)
    card(s, 4.85, 1.68, 3.85, 1.86, '仓库与分支', ['GitHub：lingtang1003/SCUSim', 'main 永远可演示；feat/<角色>-w<N> → dev → main', '每周合并打 tag w<N>'],
         title_size=12, body_size=10.2)
    card(s, 8.95, 1.68, 3.85, 1.86, '部署与门禁', ['Cloudflare Pages 静态托管（Production = main）', 'PR 自动生成预览链接', '合并前须 npm test 全绿'],
         title_size=12, body_size=10.2)
    add_text(s, 0.75, 3.74, 12.05, 0.28, '质量门禁：每个 PR 必须通过的三个关卡', size=11, bold=True, color=RED)
    gates = [
        ['关卡', '检查内容', '不通过的后果'],
        ['① 契约', '跨模块字段 / 签名与 docs/CONTRACT.md 一致', '退回重写，禁止"先改再补文档"'],
        ['② 配置', 'schema 校验 + 固定事件（社团 / 论文）存在性', '启动即全屏报错，CI 直接红'],
        ['③ 测试', 'npm test 全绿 + 本周验收脚本', '周日不合入 main'],
    ]
    table(s, 0.75, 4.08, 7.55, gates, [1.05, 4.3, 3.9], font_size=9.8, head_size=10)
    add_rect(s, 8.62, 4.08, 4.18, 1.80, fill=CARD, line=BORDER)
    add_text(s, 8.84, 4.22, 3.8, 0.28, '代码规模', size=10.5, bold=True, color=RED)
    add_text(s, 8.84, 4.54, 3.8, 1.24,
             'src/*.js　　　7,844 行（17 个模块）\nconfig/*.json　13,593 行（10 份）\n'
             'css/style.css　4,956 行\ntests/*.mjs　　17 套回归 + 5 套单测',
             size=9.4, color=INK2, line_spacing=1.5)
    add_text(s, 0.75, 6.24, 12.05, 0.4,
             '所有改动都在 Git 里有痕迹：分支、PR、验收记录（docs/验收/W<N>-<角色>.md）可逐周追溯。',
             size=10, color=INK3)
    notes(s, '工程侧两件事：零构建，改完刷新就能看；每周门禁，契约/配置/测试三关不过就不合并到 main，'
             '保证答辩前一天 main 也是能演示的。')

    # ---------------- 16 演示路径 ----------------
    s = d.new('05 系统实现 & 功能演示', '现场演示路径：3 分钟走完一局的关键帧', '按"开局 → 主流程 → 核心操作 → 结果反馈"设计，每帧对应一个技术点')
    demo = [
        ('1', '标题页 → 新游戏（六步）', '输入法过滤、属性 20 点计数器、3 个标签实时加成', 'UI + 标签修正'),
        ('2', '第 1 周：地图换点 + 行动', '江安 / 望江切换、跨校区不耗行动点、HUD「这周还没吃饭」', '地点规则 + 每周规则'),
        ('3', '迎新晚会选人', '6 名角色立绘预览、选定开线、其余线收口', '剧情线状态机 + 好感'),
        ('4', '考试周结算 + 成绩单', '8 门课逐科分数、点学期展开逐科成绩', '学业算分 + 视图模型'),
        ('5', '学识归零 → 学业警示结局', '立即结束、图鉴解锁、返回主页再开一局', '结局优先级 + 存储'),
        ('6', 'F5 刷新 / 导出存档', '直接回到当前周；.scusim 可迁到另一浏览器', '路由记忆 + 导入导出'),
    ]
    for i, (no, title, desc, tag) in enumerate(demo):
        col, row = i % 2, i // 2
        x, y = 0.75 + col * 6.15, 1.66 + row * 1.54
        add_rect(s, x, y, 5.90, 1.34, fill=CARD, line=BORDER)
        add_rect(s, x + 0.16, y + 0.16, 0.40, 0.40, fill=RED, line=None, radius=0.35)
        add_text(s, x + 0.16, y + 0.22, 0.40, 0.28, no, size=12, bold=True, color=PAPER, align=PP_ALIGN.CENTER)
        add_text(s, x + 0.66, y + 0.14, 5.1, 0.28, title, size=12, bold=True, color=INK)
        add_text(s, x + 0.66, y + 0.48, 5.1, 0.42, desc, size=9.8, color=INK2, line_spacing=1.25)
        add_text(s, x + 0.66, y + 1.00, 5.1, 0.24, '技术点：' + tag, size=8.8, color=RED)
    add_text(s, 0.75, 6.34, 12.05, 0.3,
             '演示说明：全程浏览器完成，不登录、不安装；每一步都能看到数值与剧情同时变化，方便边点边讲。',
             size=10, color=INK3)
    notes(s, '演示按六个关键帧走，每帧配一个技术点，方便老师随时打断提问。'
             '重点演示第 2、3、5 帧：系统联动、剧情线、结局判定。')

    # ---------------- 17 完成度 ----------------
    s = d.new('05 系统实现 & 功能演示', '完成度如实说明：做完什么、简化什么', '课程项目不回避取舍，讲清边界比堆功能更加分')
    cols = [
        ('✅ 已完成（可演示可验证）', GREEN, [
            '· 40 回合完整闭环（开局 → 毕业 / 退学）', '· 6 角色 / 12 条剧情线 / 19 结局',
            '· 学业：8 次考试、212 门课、绩点与挂科', '· 系统：每周开销、生活费、荒废、社交惩罚',
            '· 双校区 17 地点、7 行动、241 事件', '· 存档：自动 + 6 手动 + 导入导出 + 图鉴',
            '· 体验：键盘、回放、设置、响应式', '· 测试：439 条自动化断言全绿']),
        ('🔸 简化实现', GOLD, [
            '· 无后端 / 无账号：存档在浏览器本地', '· 商城为占位（显示"敬请期待"）',
            '· 社交是单机数值模拟，非联网', '· 美术用实景照片 + 立绘剪影',
            '· 数值靠手动 + 脚本调参，非全自动']),
        ('⛔ 未实现（已知边界）', INK3, [
            '· 云存档 / 跨设备同步', '· 移动端专门布局（仅响应式兜底）',
            '· 成就系统、多周目继承', '· 无障碍（读屏 / 键盘全链路）', '· 真浏览器 E2E 截图回归']),
    ]
    for i, (name, color, items) in enumerate(cols):
        x = 0.75 + i * 4.10
        add_rect(s, x, 1.66, 3.85, 3.72, fill=CARD if i != 2 else PAPER, line=BORDER)
        add_text(s, x + 0.20, 1.80, 3.5, 0.28, name, size=10.5, bold=True, color=color)
        add_text(s, x + 0.20, 2.16, 3.5, 3.1, '\n'.join(items), size=9.4, color=INK2, line_spacing=1.58)
    add_text(s, 0.75, 5.58, 12.05, 0.3,
             '边界说明：以上"未实现"均在需求文档中列为 v2 规划，不在本次课程验收范围内。', size=10, color=INK3)
    notes(s, '这一页照实讲：完成度、简化点、未实现。老师最反感"什么都说做完了"。')

    # ---------------- 18 测试方案 ----------------
    s = d.new('06 测试方案与结果', '测试方案：黑盒功能为主 + 三层验证', '测试文档《SCU-JS-001》：8 个模块、36 条用例')
    card(s, 0.75, 1.66, 3.85, 2.34, '测试类型', [
        '· 黑盒功能（主）：按步骤验证可见结果',
        '· 边界：属性 0 / 上限、行动点耗尽、健康 0',
        '· 异常：坏档导入、配置缺失、事件缺失',
    ], title_size=12, body_size=10.0)
    card(s, 4.85, 1.66, 3.85, 2.34, '三层执行方式', [
        '① 逻辑层：Node 直接跑 core / events',
        '② 界面层：controller + DOM 桩，驱动真实渲染函数',
        '③ 人工核对：像素观感、断点拖动',
    ], title_size=12, body_size=10.0)
    card(s, 8.95, 1.66, 3.85, 2.34, '回归入口', [
        'npm test → 17 套回归（439 条断言）',
        'node tests/unit/*.mjs → 5 套单测',
        'CI 与 PR 预览联动，红灯不合入',
    ], title_size=12, body_size=10.0)
    add_text(s, 0.75, 4.16, 12.05, 0.28, '典型用例（摘自测试记录表）', size=10.5, bold=True, color=RED)
    rows = [
        ['用例', '操作 / 输入', '期望结果', '实际'],
        ['姓名输入（含输入法）', '输入「林1！」后连打 13 个字母；拼音输入「张」', '过滤数字符号、截断 12 字、输入法不被打断', '与期望相符'],
        ['社交过低惩罚', '社交压到 29 → 推进一周；再压到 19 连续 6 周', '好感 −20 且只触发一次；人物剧情约 25% 概率登场', '与期望相符'],
        ['学识归零退学', '学识压到 0 → 推进一周', '立即结束本局并触发「学业警示」结局', '与期望相符'],
    ]
    table(s, 0.75, 4.48, 12.05, rows, [2.7, 4.5, 3.6, 1.5], font_size=9.4, head_size=9.8)
    notes(s, '测试分三层：逻辑、界面、人工。界面层用 controller + DOM 桩，驱动的仍是生产代码的渲染函数。')

    # ---------------- 19 测试结果 ----------------
    s = d.new('06 测试方案与结果', '测试结果与缺陷修复', '439 条断言全绿；过程中发现并修复 7 个真实缺陷')
    for i, (v, l) in enumerate([('439', '自动化断言（17 套）'), ('36', '用例 / 8 个模块'),
                                ('0', '遗留 P0 缺陷'), ('7', '已修复缺陷')]):
        kpi(s, 0.75 + i * 3.15, 1.62, 2.6, v, l)
    rows = [
        ['缺陷', '现象', '根因', '回归'],
        ['D-01', '805px 窗口下行动条遮住 HUD', '980px 断点误用手机排版', 'verify_layout 15 条'],
        ['D-02', '属性计数器"0 剩余红 / 满格灰"反了', '完成态判断写反', 'verify_creation 10 条'],
        ['D-03', '输入姓名时打几个字母后打不进字', '输入法组合期回写 value', 'verify_creation 6 条'],
        ['D-04', '选满 3 个标签属性没有加成', '标签修正未进引擎（净收益恒 0）', 'verify_tags 14 条'],
        ['D-05', '在图书馆刷分对成绩无影响', '课程名与学习方向映射表过期', 'verify_courses 19 条'],
        ['D-06', '读档后残留上一局立绘与好感标签', '同回合读档不重置舞台', 'verify_creation 5 条'],
        ['D-07', '生活费到账没有任何提示', '只有 toast 且与兼职流水混在一起', 'verify_notice 28 条'],
    ]
    _, p19h = table(s, 0.75, 2.80, 12.05, rows, [0.9, 4.3, 4.35, 2.5],
                    font_size=8.6, head_size=9.4, row_min=0.38)
    add_text(s, 0.75, max(2.80 + p19h + 0.16, 6.40), 12.05, 0.28,
             '结论：功能 / 边界 / 异常三类用例通过率 100%，遗留项均为 v2 规划，不阻塞验收。',
             size=9.4, color=INK2)
    notes(s, '439 条断言全绿，7 个缺陷全部修复并有回归用例守护。'
             '特别说 D-03 输入法那个 bug：只有真实用户视角才能发现，最后靠 compositionstart/end 解决。')

    # ---------------- 20 分工与进度 ----------------
    s = d.new('07 小组分工 & 进度管理', '分工与进度：四个人、五周、六个里程碑', '明确到文件与模块，不写"一起开发"')
    rows = [
        ['角色', '负责模块（文件白名单）', '交付物'],
        ['A 组长', 'core 引擎（rng/state/engine/ending/storyline/relation/rhythm）+ main.js + 契约', '40 回合引擎、CONTRACT、周验收'],
        ['B 规则与内容', 'economy / academy / effects / eventManager + 事件、课程、数值', '规则模块、单测、241 条事件'],
        ['C 界面与交互', 'ui/ui.js + index.html + css/style.css + 立绘与动效', '可点界面、响应式、设计令牌'],
        ['D 配置存储工程', 'loader / schema / storage + config 结构 + 测试与部署', '校验器、存档、CI、测试文档'],
    ]
    table(s, 0.75, 1.66, 12.05, rows, [1.5, 6.7, 3.85], font_size=9.6, head_size=10)
    add_text(s, 0.75, 4.18, 12.05, 0.28, '里程碑（W0–W5）', size=10.5, bold=True, color=RED)
    ms = [('W0', '契约冻结'), ('W1', '引擎+规则'), ('W2', '开局/事件'), ('W3', '结局/内容'), ('W4', '集成/存档'), ('W5', '测试/部署')]
    ty = 5.02
    hline(s, 1.2, 11.9, ty, color=BORDER, width=2)
    for i, (w, name) in enumerate(ms):
        x = 1.2 + i * 2.14
        add_rect(s, x - 0.12, ty - 0.13, 0.26, 0.26, fill=RED if i == 5 else PAPER, line=RED, radius=0.5, line_w=1.4)
        add_text(s, x - 0.55, ty - 0.52, 1.2, 0.26, w, size=10.2, bold=True, color=RED, align=PP_ALIGN.CENTER)
        add_text(s, x - 0.62, ty + 0.18, 1.45, 0.26, name, size=9, color=INK2, align=PP_ALIGN.CENTER)
    add_rect(s, 0.75, 5.66, 12.05, 0.92, fill=CARD, line=BORDER)
    add_text(s, 0.98, 5.78, 2.2, 0.28, '协作方式', size=10, bold=True, color=RED)
    add_text(s, 0.98, 6.08, 11.5, 0.44,
             'GitHub 分支 + PR（模板含自测输出与预览链接）· 每天 3 行异步同步 · 周五预验收 + 周六正式验收（docs/验收/W<N>-<角色>.md）· 周日合并部署。',
             size=9.4, color=INK2)
    notes(s, '分工按 CSCI 落到文件和交付物，每周有验收记录可查。'
             '节奏：周一提任务、周四提 PR、周六验收、周日合并上线，main 永远可演示。')

    # ---------------- 21 难点 ----------------
    s = d.new('08 难点、创新点 & 反思', '四个真实难点与我们的解法', '每个难点都留下了机制，而不是"改到能跑"')
    pains = [
        ('难点一 · 无后端还要"刷新不断档"',
         '问题：纯静态、不登录，刷新就丢状态，演示中途刷新就是事故。',
         '解法：状态即快照（localStorage）+ scusim:route 记住页面 + autoResume 开关；读档时清场重建舞台。'),
        ('难点二 · UI 与引擎强耦合',
         '问题：早期 UI 直接读 state 改 state，导致"卡面显示与实际结算不一致"。',
         '解法：UI 零 import，只拿 ViewModel + 回调；状态只能由 main 交给 engine 改。'),
        ('难点三 · 同种子必须复现',
         '问题：Math.random 散落各处，同种子两次结果不同，测试无法断言。',
         '解法：唯一 RNG 入口 rng.js，rngState 进存档；红线扫描禁止 core 层出现 Math.random。'),
        ('难点四 · 没有浏览器可用时怎么测界面',
         '问题：沙箱内 headless 浏览器被系统终止，无法做截图回归。',
         '解法：controller + DOM 桩驱动真实渲染函数，断言 DOM 结构与文案（439 条中约 1/3 是界面）。'),
    ]
    for i, (title, prob, sol) in enumerate(pains):
        col, row = i % 2, i // 2
        x, y = 0.75 + col * 6.15, 1.66 + row * 2.36
        add_rect(s, x, y, 5.90, 2.16, fill=CARD, line=BORDER)
        add_text(s, x + 0.22, y + 0.14, 5.4, 0.28, title, size=11, bold=True, color=RED)
        add_text(s, x + 0.22, y + 0.50, 5.4, 0.5, prob, size=9.2, color=INK3, line_spacing=1.3)
        add_text(s, x + 0.22, y + 1.02, 5.4, 1.0, '✅ ' + sol, size=9.2, color=INK2, line_spacing=1.35)
    notes(s, '四个难点都是真实踩过的坑。评委爱听"留下了什么机制"，'
             '所以每个解法都对应到文件或红线：rng.js、scusim:route、UI 零 import、DOM 桩。')

    # ---------------- 22 创新点 ----------------
    s = d.new('08 难点、创新点 & 反思', '创新点：五个"比别人多做一步"的设计', '对照同类课程项目：多数是单机小游戏或 CRUD 系统')
    rows = [
        ['创新点', '具体是什么', '带来的差异'],
        ['剧情化而非随机刷文本', '6 名角色 / 12 条剧情线 / 85 条剧情事件，窗口内推进、错过即断线', '一局一条主线，重玩动机强'],
        ['系统真正咬合', '学业×经济×时间×社交互相牵制：不吃饭掉血、两周不学掉学识、社交低见不到人', '每个行动都有代价，逼玩家取舍'],
        ['配置驱动 + 校验', '241 事件 / 212 课 / 19 结局全在 JSON，schema 校验 + 内容 lint', '加内容不改代码，非程序员也能扩'],
        ['确定性随机', '单一 RNG 入口，种子可复现整局并写入存档', '测试可断言、玩家可分享种子'],
        ['零依赖静态部署', '一个链接即玩，无构建、无服务器、无账号', '演示零风险、边际成本为 0'],
    ]
    table(s, 0.75, 1.68, 12.05, rows, [2.6, 6.7, 2.75], font_size=10.0, head_size=10.2, row_min=0.70)
    add_text(s, 0.75, 6.34, 12.05, 0.3,
             '一句话总结：我们把"文字冒险"做成了有系统的模拟器 —— 内容决定好不好看，系统决定好不好玩。',
             size=10.5, color=RED, bold=True)
    notes(s, '五个创新点里最能打的是"系统咬合"和"确定性随机"：前者是设计能力，后者是工程能力。')

    # ---------------- 23 不足与反思 ----------------
    s = d.new('08 难点、创新点 & 反思', '不足与反思', '这些问题我们自己先讲，比被问出来好')
    blocks = [
        ('架构层面', ['单机架构，无云存档与账号，换设备要手动导 .scusim', 'ui.js 约 3.4k 行偏大，可再拆组件', '无 TypeScript，跨模块字段靠契约 + 测试兜底']),
        ('工程层面', ['数值阈值靠手动调参，缺自动化平衡回归', '真浏览器 E2E 未落地（仅 DOM 桩 + 人工核对）', 'CI 只跑单测，未含浏览器端冒烟']),
    ]
    for i, (t, items) in enumerate(blocks):
        y = 1.66 + i * 2.06
        add_rect(s, 0.75, y, 5.90, 1.86, fill=CARD, line=BORDER)
        add_text(s, 0.98, y + 0.14, 5.4, 0.28, t, size=11, bold=True, color=RED)
        add_text(s, 0.98, y + 0.52, 5.4, 1.4, '\n'.join('· ' + x for x in items), size=9.6, color=INK2, line_spacing=1.5)
    add_rect(s, 6.15, 1.66, 6.65, 3.92, fill=RED_SOFT, line=BORDER)
    add_text(s, 6.40, 1.82, 6.2, 0.28, '三条反思（如果重来会怎么做）', size=11, bold=True, color=RED)
    add_text(s, 6.40, 2.22, 6.15, 3.5,
             '① 契约先行是对的，但要更早冻结 —— 前期返工主要发生在"字段名对不对"上。\n\n'
             '② 内容膨胀速度会超过测试速度 —— 后来才补上 schema 与"固定事件存在性"校验。\n\n'
             '③ 先做可演示的最小闭环再扩内容 —— 我们是先扩内容后补闭环，导致两次集中返工。',
             size=10.2, color=INK2, line_spacing=1.6)
    notes(s, '三条反思都落到做法：契约更早冻结、内容也要自动校验、先闭环再扩内容。')

    # ---------------- 24 改进 ----------------
    s = d.new('09 后续改进方向', '后续迭代：短中长期三档计划', '按投入产出比排序，先补影响体验的短板')
    plans = [
        ('短期（1~2 周）', RED, ['云存档：轻量接口 / Gist，跨设备续玩', '商城落地（已在菜单占位）',
                             '数值自动回归：批量种子跑 200 局看结局分布']),
        ('中期（1 个月）', GOLD, ['移动端专门布局 + 手势', '成就系统（复用图鉴的跨周目存储）',
                              '真浏览器 E2E（Playwright）纳入 CI']),
        ('长期（1 学期）', INK3, ['多周目继承：上局成就带进新局', 'AI 生成事件草稿 + 人工审核入库',
                              '可访问性：读屏、全键盘、对比度']),
    ]
    for i, (name, color, items) in enumerate(plans):
        x = 0.75 + i * 4.10
        add_rect(s, x, 1.68, 3.85, 3.50, fill=CARD, line=BORDER)
        add_rect(s, x, 1.68, 3.85, 0.07, fill=color, line=None, radius=0)
        add_text(s, x + 0.22, 1.88, 3.4, 0.28, name, size=11.5, bold=True, color=color)
        add_text(s, x + 0.22, 2.34, 3.45, 3.3, '\n\n'.join('· ' + t for t in items), size=10, color=INK2, line_spacing=1.55)
    notes(s, '改进按优先级排：短期补"跨设备续玩"和商城这两个最影响体验的点，'
             '中期做移动端与 E2E，长期才是多周目与 AI 生成内容。')

    # ---------------- 25 致谢 ----------------
    s = d.prs.slides.add_slide(d.blank)
    d.n += 1
    add_rect(s, 0, 0, W, H, fill=INK, line=None, radius=0)
    add_rect(s, 0, 0, W, 0.16, fill=RED, line=None, radius=0)
    add_text(s, 0.95, 1.50, 11.4, 0.34, 'THANKS · Q & A', size=12.5, bold=True, color=rgb('E8B4AE'))
    add_text(s, 0.95, 1.96, 11.4, 0.86, '感谢老师聆听，恳请各位老师批评指正', size=36, bold=True, color=PAPER)
    add_text(s, 0.95, 3.00, 11.4, 0.36, '川大校园模拟器 SCUSim · 4 小组 · 2026.12.02', size=12, color=rgb('D9CEC8'))
    tips = [('演示', '链接已在投屏，可直接打开试玩'), ('代码', 'GitHub：lingtang1003/SCUSim'), ('文档', '需求 / 设计 / 测试 / 验收在 docs/')]
    for i, (k, v) in enumerate(tips):
        x = 0.95 + i * 4.0
        add_rect(s, x, 4.66, 3.70, 0.86, fill=rgb('2A2220'), line=None, radius=0.10)
        add_text(s, x + 0.22, 4.80, 3.3, 0.26, k, size=9.5, bold=True, color=rgb('E8B4AE'))
        add_text(s, x + 0.22, 5.08, 3.3, 0.28, v, size=9.8, color=rgb('D9CEC8'))
    add_text(s, 0.95, 6.36, 11.4, 0.4, '谢谢！欢迎提问。', size=14, color=rgb('B9ADA6'))
    notes(s, '收尾：感谢聆听，欢迎提问。若问"最难的地方"答第 21 页四个难点；'
             '问"测了什么"答 439 条断言 + 36 条用例 + 7 个缺陷；问"还能怎么改"答第 24 页三档计划。')

    d.save(OUT)


if __name__ == '__main__':
    build()
