# -*- coding: utf-8 -*-
"""
SCUSim 答辩 PPT v2（37 页，16:9）
改动：① 字号整体放大（正文 15pt、标题 31pt、节点 13pt）② 增加技术栈/实现细节 6 页
③ 增加 ER 图、类图、两张时序图、泳道图、活动图、状态机图、3 张算法页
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

OUT = r"D:\My_projects\SCUSim\docs\答辩\SCUSim_小组汇报_v3.pptx"
os.makedirs(os.path.dirname(OUT), exist_ok=True)

RED = RGBColor(0xB3, 0x12, 0x1A)
RED_D = RGBColor(0x7E, 0x0C, 0x12)
RED_SOFT = RGBColor(0xFC, 0xF3, 0xF2)
RED_LINE = RGBColor(0xE2, 0xB8, 0xB4)
INK = RGBColor(0x1A, 0x14, 0x14)
INK2 = RGBColor(0x4A, 0x40, 0x3C)
INK3 = RGBColor(0x7A, 0x6E, 0x68)
PAPER = RGBColor(0xFF, 0xFF, 0xFF)
CARD = RGBColor(0xF8, 0xF4, 0xF2)
BORDER = RGBColor(0xE9, 0xDF, 0xD9)
GOLD = RGBColor(0xA8, 0x63, 0x0F)
GREEN = RGBColor(0x2F, 0x4A, 0x28)
BLUE = RGBColor(0x1F, 0x4E, 0x79)

W, H = 13.333, 7.5
FONT = "微软雅黑"
FONT_EN = "Segoe UI"

# 字号体系（全部上调，投屏可读）
FS_H1 = 31
FS_SUB = 15
FS_CARD_T = 18
FS_BODY = 15
FS_SMALL = 13
FS_TABLE = 13.5
FS_NODE = 13
FS_NODE_S = 12
FS_LBL = 12
FS_KPI = 46
FS_KPI_L = 14
FS_FOOT = 10.5


def rgb(h):
    h = h.lstrip('#')
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# ---------------------------------------------------------------------------
# 基础
# ---------------------------------------------------------------------------
def set_run(run, size=None, bold=None, color=None, font=FONT, italic=None):
    f = run.font
    if size is not None:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    if color is not None:
        f.color.rgb = color
    f.name = font
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = etree.SubElement(rPr, qn('a:ea'))
    ea.set('typeface', font)


def text(slide, x, y, w, h, s, size=FS_BODY, bold=False, color=INK, align=PP_ALIGN.LEFT,
         font=FONT, anchor=MSO_ANCHOR.TOP, line=1.2, after=2):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line_s in enumerate(str(s).split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        p.space_after = Pt(after)
        r = p.add_run()
        r.text = line_s
        set_run(r, size=size, bold=bold, color=color, font=font)
    return box


def rich(slide, x, y, w, h, parts, align=PP_ALIGN.LEFT, line=1.2):
    """parts: [(text, dict(size,bold,color,font))]"""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line
    for s, st in parts:
        r = p.add_run()
        r.text = s
        set_run(r, size=st.get('size', FS_BODY), bold=st.get('bold', False),
                color=st.get('color', INK), font=st.get('font', FONT))
    return box


def rect(slide, x, y, w, h, fill=CARD, line=BORDER, radius=0.06, lw=1.2):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    try:
        sh.adjustments[0] = radius
    except Exception:
        pass
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(lw)
    sh.shadow.inherit = False
    return sh


def diamond(slide, x, y, w, h, s, size=FS_NODE_S, fill=RGBColor(0xFF, 0xFB, 0xEA), line=GOLD):
    sh = slide.shapes.add_shape(MSO_SHAPE.DIAMOND, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.color.rgb = line
    sh.line.width = Pt(1.2)
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 1.05
    r = p.add_run()
    r.text = s
    set_run(r, size=size, bold=False, color=INK2)
    return sh


def circle(slide, cx, cy, d, fill=INK, line=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - d / 2), Inches(cy - d / 2), Inches(d), Inches(d))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1.2)
    sh.shadow.inherit = False
    return sh


def link(slide, x1, y1, x2, y2, color=INK2, lw=1.6, dash=False, arrow=True):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(lw)
    ln = c.line._get_or_add_ln()
    if dash:
        etree.SubElement(ln, qn('a:prstDash')).set('val', 'dash')
    if arrow:
        tail = etree.SubElement(ln, qn('a:tailEnd'))
        tail.set('type', 'triangle')
        tail.set('w', 'med')
        tail.set('len', 'med')
    return c


def poly_arrow(slide, pts, color=INK2, lw=1.6, dash=False):
    """折线箭头：pts = [(x,y), ...]"""
    for i in range(len(pts) - 1):
        last = i == len(pts) - 2
        link(slide, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
             color=color, lw=lw, dash=dash, arrow=last)


def node(slide, x, y, w, h, title, lines=None, fill=PAPER, line=RED, tsize=FS_NODE,
         lsize=FS_NODE_S, tcolor=INK, radius=0.10, bold=True):
    rect(slide, x, y, w, h, fill=fill, line=line, radius=radius, lw=1.3)
    body = title if not lines else title + '\n' + '\n'.join(lines)
    text(slide, x + 0.10, y + 0.06, w - 0.20, h - 0.12, body, size=tsize if not lines else tsize,
         bold=bold, color=tcolor, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line=1.15, after=1)
    if lines:
        # 副行小字：重画一遍（标题加粗、说明常规）
        for sh in slide.shapes:
            pass
    return


def node2(slide, x, y, w, h, title, subs, fill=PAPER, line=RED, tsize=FS_NODE, ssize=FS_NODE_S,
          tcolor=INK, scolor=INK3):
    """标题加粗 + 若干行说明（小一号）"""
    rect(slide, x, y, w, h, fill=fill, line=line, radius=0.10, lw=1.3)
    box = slide.shapes.add_textbox(Inches(x + 0.08), Inches(y + 0.05), Inches(w - 0.16), Inches(h - 0.10))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 1.1
    r = p.add_run()
    r.text = title
    set_run(r, size=tsize, bold=True, color=tcolor)
    for s in subs:
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.line_spacing = 1.05
        p2.space_before = Pt(1)
        r2 = p2.add_run()
        r2.text = s
        set_run(r2, size=ssize, bold=False, color=scolor)
    return


def card_title(slide, x, y, w, title, size=FS_CARD_T, color=INK):
    text(slide, x, y, w, 0.32, title, size=size, bold=True, color=color)


def bullets(slide, x, y, w, items, size=FS_BODY, color=INK2, gap=0.42, marker='·'):
    for i, it in enumerate(items):
        text(slide, x, y + i * gap, 0.2, 0.3, marker, size=size, bold=True, color=RED)
        text(slide, x + 0.24, y + i * gap - 0.02, w - 0.24, 0.34, it, size=size, color=color)


def kpi(slide, x, y, w, value, label, num=FS_KPI, lab=FS_KPI_L):
    text(slide, x, y, w, 0.8, value, size=num, bold=True, color=RED, align=PP_ALIGN.CENTER)
    text(slide, x, y + 0.84, w, 0.34, label, size=lab, color=INK3, align=PP_ALIGN.CENTER)


def table(slide, x, y, w, rows, ratios, size=FS_TABLE, head=FS_TABLE, row_min=0.42, max_h=4.85):
    widths = [w * r / sum(ratios) for r in ratios]
    heights = []
    for ri, row in enumerate(rows):
        lines = 1
        for ci, cell in enumerate(row):
            cpl = max(4.0, widths[ci] * (58.0 / (head if ri == 0 else size)))
            lines = max(lines, max(1, math.ceil(len(str(cell)) / cpl)))
        heights.append(max(row_min, lines * ((size if ri else head) * 1.5 / 72.0) + 0.18))
    total = sum(heights)
    if total > max_h:
        heights = [h * max_h / total for h in heights]
        total = max_h
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(total))
    tb = shape.table
    for ci, cw in enumerate(widths):
        tb.columns[ci].width = Emu(int(Inches(cw)))
    for ri, row in enumerate(rows):
        tb.rows[ri].height = Inches(heights[ri])
        for ci, val in enumerate(row):
            cell = tb.cell(ri, ci)
            cell.margin_left = Inches(0.09)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.line_spacing = 1.08
            r = p.add_run()
            r.text = str(val)
            set_run(r, size=head if ri == 0 else size, bold=(ri == 0),
                    color=PAPER if ri == 0 else INK2)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RED if ri == 0 else (CARD if ri % 2 == 0 else PAPER)
    return total


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(W)
        self.prs.slide_height = Inches(H)
        self.blank = self.prs.slide_layouts[6]
        self.n = 0
        self.total = 37

    def new(self, section, title, subtitle=None):
        s = self.prs.slides.add_slide(self.blank)
        self.n += 1
        rect(s, 0, 0, W, H, fill=PAPER, line=None, radius=0)
        rect(s, 0.50, 0.34, 0.10, 0.74, fill=RED, line=None, radius=0)
        text(s, 0.74, 0.28, 7.6, 0.30, section, size=13, bold=True, color=RED)
        text(s, 0.74, 0.60, 12.0, 0.60, title, size=FS_H1, bold=True, color=INK)
        if subtitle:
            text(s, 0.74, 1.20, 12.0, 0.30, subtitle, size=FS_SUB, color=INK3)
        link(s, 0.50, 1.56, 12.83, 1.56, color=BORDER, lw=1.0, arrow=False)
        text(s, 0.50, 7.08, 7.0, 0.28, 'SCUSim · 川大校园模拟器 · 4 小组', size=FS_FOOT, color=INK3)
        text(s, 11.5, 7.06, 1.33, 0.30, '%02d / %d' % (self.n, self.total), size=FS_FOOT,
             color=INK3, align=PP_ALIGN.RIGHT)
        return s

    def save(self, path=OUT):
        self.prs.save(path)
        print('saved', path, '| slides =', len(self.prs.slides))


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s


# =====================================================================
def build():
    d = Deck()

    # ---------------- 01 封面 ----------------
    s = d.prs.slides.add_slide(d.blank)
    d.n += 1
    rect(s, 0, 0, W, H, fill=PAPER, line=None, radius=0)
    rect(s, 0, 0, W, 0.18, fill=RED, line=None, radius=0)
    rect(s, 0.85, 1.10, 0.13, 2.30, fill=RED, line=None, radius=0)
    text(s, 1.15, 1.04, 9.4, 0.36, '软件工程 · 课程设计项目汇报', size=16, bold=True, color=RED)
    text(s, 1.15, 1.44, 11.4, 1.10, '川大校园模拟器 SCUSim', size=54, bold=True, color=INK)
    text(s, 1.15, 2.62, 11.4, 0.46, '一个链接，过完四年川大 —— 四十个回合的校园人生模拟', size=20, color=INK2)
    text(s, 1.15, 3.18, 11.4, 0.34, '原生 ES Modules · 零运行时依赖 · 配置驱动 · 确定性随机 · 439 条自动化断言',
         size=15, color=INK3)
    info = [
        ('项目名称', 'SCUSim · 基于配置驱动的川大校园生活模拟器'),
        ('课程名称', '软件工程（课程设计）'),
        ('小组名称', '4 小组'),
        ('组员名单', '【A 姓名】（学号）　【B 姓名】（学号）　【C 姓名】（学号）　【D 姓名】（学号）'),
        ('指导老师', '【指导老师姓名】'),
        ('汇报日期', '2026 年 12 月 2 日'),
    ]
    y = 3.98
    for k, v in info:
        text(s, 1.15, y + 0.02, 1.5, 0.32, k, size=13.5, bold=True, color=INK3)
        text(s, 2.70, y, 10.2, 0.32, v, size=15, color=INK)
        y += 0.46
    text(s, 1.15, 6.96, 9.6, 0.30, '演示地址：随课堂投屏直接打开（浏览器即玩，无需注册与安装）', size=12, color=INK3)
    notes(s, '开场 20 秒：各位老师好，我们是 4 小组，项目是《川大校园模拟器》。'
             '一句话：把“川大四年”做成一款点着玩、刷新不断档、还能复盘的回合制模拟器。'
             '稍后直接打开链接演示，先讲为什么做、怎么设计、怎么测。')

    # ---------------- 02 目录 ----------------
    s = d.new('CONTENTS', '汇报目录', '十个部分：需求 → 设计 → 实现 → 测试 → 团队反思')
    toc = [('01', '项目背景与需求分析'), ('02', '可行性分析'), ('03', '系统总体设计'),
           ('04', '详细设计：模型 / 接口 / 图'), ('05', '核心算法与实现细节'),
           ('06', '功能演示与完成度'), ('07', '测试方案与结果'),
           ('08', '小组分工与进度'), ('09', '难点、创新点与反思'), ('10', '致谢与 Q&A')]
    for i, (no, name) in enumerate(toc):
        col, row = i % 2, i // 2
        x, y = 0.85 + col * 6.10, 1.70 + row * 0.98
        rect(s, x, y, 0.80, 0.66, fill=RED if i < 5 else CARD, line=None if i < 5 else BORDER, radius=0.14)
        text(s, x, y + 0.14, 0.80, 0.38, no, size=17, bold=True,
             color=PAPER if i < 5 else INK3, align=PP_ALIGN.CENTER)
        text(s, x + 0.98, y + 0.14, 4.9, 0.38, name, size=18, bold=i < 5, color=INK)
    text(s, 0.85, 6.62, 11.9, 0.30, '讲法：前半段讲“为什么这么做”，后半段讲“做成了什么、怎么验证”。',
         size=13, color=INK3)
    notes(s, '十个部分。重点三块：第 4 部分（图 + 接口）、第 5 部分（算法与实现细节）、第 7 部分（测试）。')

    # ---------------- 03 项目速览 ----------------
    s = d.new('PROJECT AT A GLANCE', '项目速览：一局游戏的全部要素', '把一局 40 回合的模拟拆成“可数”的六个维度')
    items = [('40', '回合 / 一局', '8 学期 × 5 周'), ('4', '行动点 / 每月', '7 种行动、17 个地点'),
             ('241', '事件（4 固定 + 237 随机）', '85 条为角色剧情步骤'), ('6', '可攻略角色 / 12 条线', '好感 5 档，窗口内推进'),
             ('212', '课程 / 19 个结局', '8 次期末考，按优先级判定'), ('439', '自动化断言', '17 套回归 + 5 套单测')]
    for i, (v, l, sub) in enumerate(items):
        col, row = i % 3, i // 3
        x, y = 0.85 + col * 4.05, 1.74 + row * 1.90
        rect(s, x, y, 3.85, 1.66, fill=CARD, line=BORDER)
        text(s, x + 0.24, y + 0.10, 3.3, 0.80, v, size=44, bold=True, color=RED)
        text(s, x + 0.24, y + 0.92, 3.4, 0.30, l, size=15, bold=True, color=INK)
        text(s, x + 0.24, y + 1.24, 3.4, 0.30, sub, size=12.5, color=INK3)
    text(s, 0.85, 5.74, 11.8, 0.34, '形态：纯静态单页应用（无后端、无账号、无构建），打开浏览器即玩，存档在本地。',
         size=15, bold=True, color=INK)
    text(s, 0.85, 6.14, 11.8, 0.34, '技术底座：原生 ES Modules + 原生 CSS + localStorage/IndexedDB + 自研确定性 PRNG。',
         size=15, color=INK2)
    notes(s, '先用一页把规模说清楚：40 回合、241 事件、212 门课、19 结局、439 条断言。'
             '这些数字都在 JSON 配置里，可以继续长。')

    # ---------------- 04 痛点 ----------------
    s = d.new('01 项目背景与需求分析', '现实痛点：校园题材“有共鸣、难做好”', '为什么做一款校园模拟器，而不是又一个刷题小程序')
    cards = [('内容一次读完就枯竭', ['传统文字冒险：剧情写死，', '分支有限；读完一遍，', '就没有再玩的理由。']),
             ('只有剧情、没有系统', ['同类作品往往是“看故事”，', '学业、开销、身体、人际', '之间没有相互牵制。']),
             ('想玩却没时间没设备', ['客户端安装、注册打卡、', '单局时间长，碎片时间', '根本进不去。'])]
    for i, (t, lines) in enumerate(cards):
        x = 0.85 + i * 4.05
        rect(s, x, 1.74, 3.85, 2.50, fill=CARD, line=BORDER)
        rect(s, x, 1.74, 3.85, 0.09, fill=RED, line=None, radius=0)
        text(s, x + 0.24, 1.98, 3.4, 0.36, '痛点 %d' % (i + 1), size=13, bold=True, color=RED)
        text(s, x + 0.24, 2.34, 3.4, 0.40, t, size=18, bold=True, color=INK)
        text(s, x + 0.24, 2.86, 3.4, 1.20, '\n'.join(lines), size=15, color=INK2, line=1.35)
    rect(s, 0.85, 4.48, 12.0, 1.05, fill=RED_SOFT, line=BORDER)
    text(s, 1.10, 4.60, 2.0, 0.32, '我们的回答', size=15, bold=True, color=RED)
    text(s, 3.05, 4.60, 9.5, 0.82,
         '用「配置驱动的回合制模拟」承载校园生活：40 回合、每月 4 个行动点，学业 / 金钱 / 健康 / 社交互相咬合，'
         '剧情由 6 名角色、12 条线驱动。', size=15, color=INK2, line=1.35)
    text(s, 0.85, 5.72, 12.0, 0.80,
         '设计落点：系统负责“每局都有取舍”，内容负责“有代入感”。两条腿都要 —— 只有系统是数值模拟器，只有内容是小说。',
         size=15, color=INK)
    notes(s, '三个痛点：内容枯竭、缺少系统联动、进入门槛高。回答是“系统 + 内容”双轮，'
             '这两点在后面的需求与架构里都能对上。')

    # ---------------- 05 用户与场景 ----------------
    s = d.new('01 项目背景与需求分析', '面向谁：三类用户、三个真实场景', '用户定位直接决定两条硬约束：轻量进入、随时退出')
    users = [('在校生（新生为主）', ['想知道大学四年大概长什么样', '对绩点、社团、健康、花销没概念', '希望 10 分钟体验一轮']),
             ('文字模拟 / 养成玩家', ['喜欢选择带来的后果', '在意数值与剧情的联动', '会反复重开比较结局']),
             ('校友 / 准新生', ['对校园地标、季节、专业有情感', '愿意为“熟悉感”停留几分钟', '顺手分享给同学'])]
    for i, (t, lines) in enumerate(users):
        x = 0.85 + i * 4.05
        rect(s, x, 1.74, 3.85, 2.44, fill=PAPER, line=BORDER)
        text(s, x + 0.24, 1.90, 3.4, 0.36, t, size=17, bold=True, color=RED)
        text(s, x + 0.24, 2.40, 3.4, 1.60, '\n'.join('· ' + l for l in lines), size=14.5, color=INK2, line=1.45)
    rect(s, 0.85, 4.36, 12.0, 1.10, fill=CARD, line=BORDER)
    text(s, 1.10, 4.48, 1.9, 0.32, '使用场景', size=14.5, bold=True, color=RED)
    text(s, 3.00, 4.48, 9.6, 0.86,
         '课间 10 分钟 / 宿舍睡前：打开链接 → 继续上次进度 → 做 2~3 个行动 → 看一次结算；'
         '课堂演示：40 个回合可从开局一路走到结局。', size=14.5, color=INK2, line=1.35)
    text(s, 0.85, 5.66, 12.0, 0.80,
         '→ 由此确定两条硬约束：零依赖静态部署（打开就能玩）、自动存档 + 刷新续玩（随时进出）。',
         size=16, bold=True, color=RED)
    notes(s, '三类用户 + 三个场景，落成两条硬约束：零依赖静态部署、自动存档刷新续玩。')

    # ---------------- 06 功能需求 ----------------
    s = d.new('01 项目背景与需求分析', '功能性需求：玩家能做的 7 类操作', '设计说明书 18 条功能需求（RTM-1.1.0 ~ RTM-6.2.0）全部落地')
    rows = [
        ['#', '功能', '玩家可以做什么', '实现要点'],
        ['1', '开局创建', '姓名 / 性别 / 学院 / 20 点属性 / 3 个标签 / 立绘', '六步向导，标签带属性加成与事件权重'],
        ['2', '回合行动', '17 个地点（江安 + 望江）、7 种行动、每月 4 个行动点', '地点限制行动，跨校区换点不耗行动点'],
        ['3', '事件与选择', '241 条事件（4 固定 + 237 随机），选项带前置条件', '权重池抽取 + 冷却，结果立即反馈'],
        ['4', '剧情与好感', '6 名可攻略角色、12 条剧情线、好感 5 档', '窗口内推进，错过即断线，一局一条主线'],
        ['5', '学业与结局', '8 次期末考、212 门课、19 种结局', '公共课 + 专业课算分，按优先级判定'],
        ['6', '存档与图鉴', '自动存档 + 6 个手动位、导出 .scusim、结局图鉴', 'localStorage + 版本校验，跨周目保留'],
        ['7', '体验层', '键盘操作、剧情回放、设置（音量/动效/立绘）、窄窗口', '空格推进、HUD 状态提醒、响应式'],
    ]
    table(s, 0.85, 1.72, 12.0, rows, [0.5, 1.6, 5.6, 4.3], size=13.2, head=13.5, row_min=0.50, max_h=4.60)
    notes(s, '功能全景：18 条 RTM 全部实现。注意第 7 类“体验层”也是需求的一部分，不是附加项。')

    # ---------------- 07 规模与约束 ----------------
    s = d.new('01 项目背景与需求分析', '需求规模与四条硬约束', '规模决定“内容要外置”，约束决定“架构不能花哨”')
    stats = [('12', '性格标签'), ('7', '行动'), ('17', '地点'), ('241', '事件'), ('19', '结局'), ('212', '课程')]
    for i, (v, l) in enumerate(stats):
        kpi(s, 0.85 + i * 2.0, 1.66, 1.85, v, l, num=40, lab=13.5)
    text(s, 0.85, 2.92, 12.0, 0.30, '内容量全部写在 JSON 里（10 份配置、13,593 行），代码只负责规则 —— 这是它能继续长大的前提。',
         size=14, color=INK3)
    rules = [('① 纯前端 · 零运行时依赖', '不引入框架与构建工具；Cloudflare Pages 选 None 预设'),
             ('② 随机数唯一入口', '禁止 Math.random 散落；rngState 进存档，同种子可复现'),
             ('③ 内容全部外置', '剧情 / 数值 / 课程写进 config，代码不写死内容'),
             ('④ 4 人 5 周交付', '契约先行 + 文件白名单 + 每周可复跑验收')]
    for i, (t, sub) in enumerate(rules):
        col, row = i % 2, i // 2
        x, y = 0.85 + col * 6.10, 3.34 + row * 1.44
        rect(s, x, y, 5.95, 1.28, fill=RED_SOFT, line=RED_LINE)
        text(s, x + 0.24, y + 0.14, 5.5, 0.34, t, size=16, bold=True, color=RED)
        text(s, x + 0.24, y + 0.58, 5.5, 0.60, sub, size=13.5, color=INK2, line=1.3)
    notes(s, '规模：12 标签、241 事件、212 课。四条硬约束：零依赖、单一 RNG、内容外置、5 周交付。')

    # ---------------- 08 可行性 ----------------
    s = d.new('02 可行性分析', '可行性分析与主要风险', '技术、成本、操作三条都成立；真正的风险是协作与内容')
    feas = [('技术可行', '浏览器原生能力足够：ES Modules + CSS 变量 + localStorage；难点不在技术栈，而在内容量与数值平衡'),
            ('经济可行', 'Cloudflare Pages 免费托管静态站；无服务器、无数据库，边际成本 = 0'),
            ('操作可行', '双击 index.html 或打开链接即可；零注册、零安装，手机浏览器也能打开')]
    for i, (t, desc) in enumerate(feas):
        y = 1.74 + i * 1.28
        rect(s, 0.85, y, 6.05, 1.12, fill=CARD, line=BORDER)
        rect(s, 0.85, y + 0.14, 0.07, 0.84, fill=RED, line=None, radius=0)
        text(s, 1.10, y + 0.12, 5.5, 0.32, t, size=16, bold=True, color=INK)
        text(s, 1.10, y + 0.52, 5.6, 0.54, desc, size=13, color=INK2, line=1.28)
    rect(s, 7.15, 1.74, 5.70, 3.46, fill=RED_SOFT, line=RED_LINE)
    text(s, 7.40, 1.90, 5.2, 0.34, '结论', size=16, bold=True, color=RED)
    text(s, 7.40, 2.32, 5.2, 2.70,
         '技术、成本、操作三条都成立。\n\n真正需要防的只有两件事：\n① 四个人并行改同一份配置会不会打架；\n② 13,593 行内容会不会写错。\n\n'
         '所以工程手段几乎都押在这两处：契约冻结、配置校验、每周可复跑的验收脚本。',
         size=14, color=INK2, line=1.5)
    text(s, 0.85, 5.42, 12.0, 0.32, '主要风险与对策', size=15, bold=True, color=RED)
    rows = [['风险', '对策'],
            ['4 人并行改同一份配置 → 冲突', 'W0 契约冻结 + 文件白名单 + 每周验收门禁'],
            ['数值不平衡（挂科率 / 结局分布）', '阈值全部外置 balance.json，用模拟脚本回归'],
            ['无后端却要“续玩”体验', '自动存档 + 路由记忆 + 启动续玩开关']]
    table(s, 0.85, 5.78, 12.0, rows, [5.6, 6.4], size=13.2, head=13.5, row_min=0.40)
    notes(s, '结论：方案成立。风险集中在协作与内容，因此工程手段都用来解决这两件事。')

    # ---------------- 09 总体架构 ----------------
    s = d.new('03 系统总体设计', '总体架构：六层 CSCI，单向依赖', 'B/S 架构 · 纯静态 · 全部计算在浏览器内完成')
    bands = [('表现层　UI（CSCI-5）', 'index.html · css/style.css · src/ui/ui.js（零 import，只读 ViewModel）', RED_SOFT),
             ('协调层　Main（CSCI-6）', 'src/main.js（唯一同时接触 engine / storage / ui 的编排层）', CARD),
             ('领域层　Core / Events（CSCI-1 / 2）',
              'engine · state · rng · ending · storyline · relation · rhythm · economy · academy · effects · eventManager', RED_SOFT),
             ('支撑层　Config / Storage（CSCI-3 / 4）',
              'loader.js + schema.js ← config/*.json（10 份）　｜　storage.js → localStorage / IndexedDB', CARD)]
    for i, (name, desc, fill) in enumerate(bands):
        y = 1.72 + i * 1.10
        rect(s, 0.85, y, 11.9, 0.94, fill=fill, line=BORDER)
        text(s, 1.10, y + 0.10, 5.2, 0.32, name, size=15.5, bold=True, color=RED)
        text(s, 1.10, y + 0.46, 11.2, 0.40, desc, size=12.5, color=INK2, line=1.15)
    for i in range(3):
        link(s, 6.80, 2.66 + i * 1.10, 6.80, 2.82 + i * 1.10, color=RED, lw=1.8)
    rect(s, 0.85, 6.24, 11.9, 0.72, fill=INK, line=None)
    text(s, 1.10, 6.34, 2.0, 0.26, '依赖红线', size=11.5, bold=True, color=rgb('FFD9D6'))
    text(s, 3.00, 6.34, 9.6, 0.52,
         'core / events / config 不得 import storage 或 ui；随机数唯一入口 rng.js；只有 main.js 能同时触达三端。',
         size=12, color=rgb('F2ECE8'), line=1.2)
    notes(s, '一句话：浏览器里跑的分层单体。红线的价值是能被机器检查 —— core 不碰 DOM，所以能直接在 Node 里跑测试。')

    # ---------------- 10 技术栈总览 ----------------
    s = d.new('03 系统总体设计', '技术栈总览：六层选型与理由', '选型原则：课程约束 + 演示稳定 + 可测试')
    rows = [['层', '选型', '为什么'],
            ['表现层', '原生 ES2020 Modules + 原生 CSS（188 个设计令牌）', '无构建、改完刷新即生效；静态托管零配置'],
            ['逻辑层', '纯函数模块 + 单一 GameState（显式传参）', '状态可序列化即存档；可在 Node 直接断言'],
            ['内容层', 'JSON 配置 10 份 + schema 校验 + 内容 lint', '内容与代码分离；格式错误启动即报'],
            ['数据层', 'localStorage（主）+ IndexedDB（降级）+ .scusim 文件', '无后端也能存档、导出、跨浏览器迁移'],
            ['随机', '自研 mulberry32 类 PRNG，种子与状态入存档', '同种子复现整局：测试可断言、缺陷可复现'],
            ['工程', 'Node 原生 http 静态服务 + 自研断言脚本 + GitHub/Cloudflare', '零依赖；17 套回归 + 5 套单测；PR 预览']]
    table(s, 0.85, 1.72, 12.0, rows, [1.5, 5.4, 5.1], size=13.2, head=13.5, row_min=0.54, max_h=4.10)
    text(s, 0.85, 6.06, 12.0, 0.34, '为什么不用 React / Vue / Vite？', size=15, bold=True, color=RED)
    text(s, 0.85, 6.42, 12.0, 0.60,
         '① 课程硬约束：零运行时依赖、Cloudflare Pages 选 None 预设；② 演示风险：构建失败会在现场变成事故；③ 学习目标：亲手写状态机 + 渲染。',
         size=13, color=INK2, line=1.25)
    notes(s, '六层各选一个技术，右侧是理由。核心是减法：不用框架不是不会，而是约束下最稳。')

    # ---------------- 11 技术栈·前端实现 ----------------
    s = d.new('03 系统总体设计', '技术栈实现（一）：渲染管线与样式系统', '没有虚拟 DOM，用“整页重建 + 覆盖层”换来的确定性')
    steps = [('① 状态', 'GameState', '单一真相'), ('② 视图模型', 'buildViewModel()', '只读快照'),
             ('③ 渲染', 'render(vm)', '整页重建'), ('④ DOM', 'h(tag, attrs, kids)', '约 6.9k 行 UI')]
    for i, (t, main, sub) in enumerate(steps):
        x = 0.85 + i * 3.10
        node2(s, x, 1.74, 2.80, 1.10, t + '　' + main, [sub], fill=RED_SOFT if i == 2 else PAPER, line=RED)
        if i < 3:
            link(s, x + 2.82, 2.28, x + 3.06, 2.28, color=RED, lw=1.8)
    rect(s, 0.85, 3.02, 5.90, 2.10, fill=CARD, line=BORDER)
    text(s, 1.08, 3.14, 5.4, 0.32, '样式系统', size=15.5, bold=True, color=RED)
    bullets(s, 1.08, 3.56, 5.4, ['188 个 CSS 变量（颜色/字号/间距/层级）',
                                 'data-season 切季节皮肤；双校区两套色调',
                                 '断点 1440 / 1200–1439 / 561–980 / ≤560'], size=13.5, gap=0.40)
    rect(s, 7.00, 3.02, 5.85, 2.10, fill=CARD, line=BORDER)
    text(s, 7.23, 3.14, 5.3, 0.32, '交互与可访问性', size=15.5, bold=True, color=RED)
    bullets(s, 7.23, 3.56, 5.3, ['空格/回车推进对白，350ms 防连按',
                                 '输入法组合期不回写 value（compositionstart）',
                                 '减少动效开关 + aria-live 状态播报'], size=13.5, gap=0.40)
    text(s, 0.85, 5.36, 12.0, 0.34, '为什么整页重建？', size=15, bold=True, color=RED)
    text(s, 0.85, 5.70, 12.0, 0.78,
         'UI 只读 ViewModel、不可变快照 → 不存在“局部状态和真实状态不一致”；代价是每次重建约 3–5 ms，实测在 60fps 预算内。'
         '覆盖层（事件/结算/设置）单独挂载，避免整页重建打断弹窗队列。',
         size=13.5, color=INK2, line=1.35)
    notes(s, '渲染四步：状态→视图模型→渲染→DOM。整页重建看似笨，但换来“不可能不一致”，3–5ms 完全够用。')

    # ---------------- 12 技术栈·数据与存储 ----------------
    s = d.new('03 系统总体设计', '技术栈实现（二）：存储、存档格式与迁移', '无后端如何做到“刷新不断档、换浏览器也能带走”')
    keys = [('scusim.save', '自动存档（每次 advance 后写）'), ('scusim.slots', '6 个手动存档位 + 元信息'),
            ('scusim.gallery', '结局图鉴（跨周目保留）'), ('scusim:route', '上次所在页面（刷新续玩）')]
    for i, (k, desc) in enumerate(keys):
        y = 1.74 + i * 0.86
        rect(s, 0.85, y, 5.85, 0.74, fill=CARD, line=BORDER)
        text(s, 1.05, y + 0.10, 2.4, 0.30, k, size=13.5, bold=True, color=INK, font=FONT_EN)
        text(s, 3.35, y + 0.12, 3.2, 0.30, desc, size=12.5, color=INK2)
    rect(s, 7.00, 1.74, 5.85, 2.60, fill=PAPER, line=BORDER)
    text(s, 7.22, 1.86, 5.4, 0.32, '.scusim 存档文件结构', size=15.5, bold=True, color=RED)
    text(s, 7.22, 2.26, 5.4, 1.96,
         '{\n  "format": "scusim",\n  "version": 1,\n  "savedAt": 1764700000000,\n  "state": { …完整 GameState… }\n}',
         size=13, color=INK, font=FONT_EN, line=1.35)
    rect(s, 7.00, 4.50, 5.85, 1.86, fill=RED_SOFT, line=RED_LINE)
    text(s, 7.22, 4.62, 5.4, 0.32, '三条保护', size=15.5, bold=True, color=RED)
    bullets(s, 7.22, 5.02, 5.4, ['format / version 校验，不兼容直接拒绝',
                                 '导入失败不覆盖当前进度（先解析后替换）',
                                 '容量不足捕获 QuotaExceededError → 提示'], size=13, gap=0.40)
    text(s, 0.85, 5.42, 5.85, 0.34, '为什么不用 IndexedDB 做主存？', size=15, bold=True, color=RED)
    text(s, 0.85, 5.78, 5.85, 1.00,
         '存档是几十 KB 的 JSON，localStorage 同步读写更简单；IndexedDB 只在容量不足时降级兜底，避免异步时序带来的“保存一半”风险。',
         size=13, color=INK2, line=1.35)
    notes(s, '四个 key + 一个文件格式。三保护：版本校验、失败不覆盖、容量兜底。')

    # ---------------- 13 技术栈·测试工程 ----------------
    s = d.new('03 系统总体设计', '技术栈实现（三）：测试与工程工具链', '没有浏览器可用，怎么把界面也测了？')
    rect(s, 0.85, 1.74, 5.90, 2.34, fill=CARD, line=BORDER)
    text(s, 1.08, 1.86, 5.4, 0.32, '三层测试栈', size=15.5, bold=True, color=RED)
    bullets(s, 1.08, 2.30, 5.4, ['逻辑层：Node 直接 import core/events，固定种子断言',
                                 '界面层：controller + DOM 桩，驱动真实渲染函数',
                                 '人工层：断点拖动、像素观感、动效核对'], size=13, gap=0.52)
    rect(s, 7.00, 1.74, 5.85, 2.34, fill=CARD, line=BORDER)
    text(s, 7.22, 1.86, 5.4, 0.32, '工具链', size=15.5, bold=True, color=RED)
    bullets(s, 7.22, 2.30, 5.4, ['Node 原生 http 静态服务（57 行，零依赖）',
                                 '自研断言脚本 + 退出码驱动 npm test',
                                 'GitHub 分支/PR → Cloudflare Pages 自动预览'], size=13, gap=0.52)
    text(s, 0.85, 4.34, 12.0, 0.34, 'DOM 桩长什么样（verify_panels 实际用法）', size=15, bold=True, color=RED)
    text(s, 0.85, 4.70, 12.0, 1.00,
         'const rootEl = makeEl("div");  const app = createApp({ config, doc, callbacks });\n'
         'app.mount(rootEl);  app.showWeeklyBill({ turn: 4, fee: 15, allowance: 80, money: 35 });\n'
         'expect(rootEl.querySelectorAll(".vn-notice").length === 1 && 文案包含「生活费到账 +80」)',
         size=12.5, color=INK, font=FONT_EN, line=1.45)
    text(s, 0.85, 6.02, 12.0, 0.60,
         '→ 439 条断言里约 1/3 是这类界面断言：结构、类名、文案、开关状态，都能在没有浏览器的情况下被守住。',
         size=13.5, color=INK2, line=1.3)
    notes(s, '三层测试栈：逻辑、界面（DOM 桩）、人工。这页放一段真实代码，说明界面测试不是假的。')

    # ---------------- 14 模块划分 ----------------
    s = d.new('03 系统总体设计', '模块划分：6 个 CSCI 与负责人', '每个 CSCI 有唯一负责人，跨模块只走契约')
    rows = [['CSCI', '模块（代码位置）', '负责人', '关键职责'],
            ['CSCI-1', 'GameCore：core/{rng,state,engine,ending,storyline,relation,rhythm}', 'A', '状态机、回合推进、行动校验、结局判定、剧情线、每周规则'],
            ['CSCI-2', 'EventSystem：events/eventManager.js', 'B', '事件权重池、抽取与冷却、选项可用性与结算'],
            ['CSCI-3', 'ConfigLoader：config/{loader,schema}.js + config/*.json', 'D / B', '10 份配置加载、结构校验、内容与数值维护'],
            ['CSCI-4', 'StorageService：storage/storage.js', 'D', '自动/手动存档、图鉴、设置、.scusim 导入导出'],
            ['CSCI-5', 'UI：ui/ui.js + index.html + css', 'C', '渲染、动效、键盘、响应式、文案'],
            ['CSCI-6', 'Boot：main.js', 'A', '编排三端、弹窗队列、续玩与路由记忆']]
    table(s, 0.85, 1.72, 12.0, rows, [1.2, 4.9, 1.2, 4.7], size=12.8, head=13.2, row_min=0.50, max_h=3.85)
    text(s, 0.85, 5.74, 12.0, 0.30, '调用关系：ui → main → engine → 规则模块 → config；main 虚线连 storage（core 层不碰存储）',
         size=13.5, color=INK3)
    notes(s, '六个 CSCI 对应四个人，边界清晰。任何一个人卡住，其他人还能按契约往下做。')

    # ---------------- 15 类图 ----------------
    s = d.new('04 详细设计', '核心类图：模块与关键函数', '没有类继承 —— 用“模块 + 显式 state”组织，等价类图如下')
    def uml(x, y, w, h, name, fields, methods, fill=PAPER):
        rect(s, x, y, w, h, fill=fill, line=RED, radius=0.03, lw=1.4)
        text(s, x + 0.10, y + 0.08, w - 0.20, 0.34, name, size=14, bold=True, color=INK, align=PP_ALIGN.CENTER)
        link(s, x, y + 0.46, x + w, y + 0.46, color=RED_LINE, lw=1.0, arrow=False)
        yy = y + 0.52
        for f in fields:
            text(s, x + 0.12, yy, w - 0.24, 0.28, f, size=11, color=INK2, font=FONT_EN)
            yy += 0.28
        link(s, x, yy + 0.02, x + w, yy + 0.02, color=RED_LINE, lw=1.0, arrow=False)
        yy += 0.08
        for m in methods:
            text(s, x + 0.12, yy, w - 0.24, 0.28, m, size=11, color=BLUE, font=FONT_EN)
            yy += 0.28
    uml(0.85, 1.70, 3.85, 2.06, 'engine.js',
        ['+ state: GameState', '+ config: Configs'],
        ['+ newGame(opts, cfg, rng)', '+ doAction(state, id, cfg)', '+ advance(state, cfg, rng)'])
    uml(4.95, 1.70, 3.85, 2.06, 'rhythm.js',
        ['- weekly: { lastEatTurn, miss }'],
        ['+ applyWeeklyRules(state)', '+ applySocialRules(state)', '+ checkDropout(state)'])
    uml(9.05, 1.70, 3.85, 2.06, 'eventManager.js',
        ['- pool: Event[]'],
        ['+ computeWeight(ev, st, cfg)', '+ roll(state, cfg, rng)', '+ resolveEvent(...)'])
    uml(0.85, 4.06, 3.85, 2.06, 'state.js / rng.js',
        ['+ rngState: uint32', '- attrs: knowledge…'],
        ['+ createGameState(opts)', '+ clampAttrs(state)', '+ createRng(seed).next()'], fill=RED_SOFT)
    uml(4.95, 4.06, 3.85, 2.06, 'academy.js',
        ['- exam: ExamConfig'],
        ['+ runFinalExam(state)', '+ courseProfile(name)', '+ gradePoint(score)'], fill=RED_SOFT)
    uml(9.05, 4.06, 3.85, 2.06, 'storage.js',
        ['- KEYS: { save, slots, gallery }'],
        ['+ saveGame(state)', '+ loadGame()', '+ exportSaveFile / importSaveFile'], fill=RED_SOFT)
    link(s, 4.72, 2.73, 4.93, 2.73, color=INK2, lw=1.6)
    link(s, 8.82, 2.73, 9.03, 2.73, color=INK2, lw=1.6)
    link(s, 2.77, 4.04, 2.77, 3.78, color=INK2, lw=1.6)
    link(s, 6.87, 4.04, 6.87, 3.78, color=INK2, lw=1.6)
    link(s, 10.97, 4.04, 10.97, 3.78, color=INK2, lw=1.6)
    text(s, 0.85, 6.34, 12.0, 0.32, '约定：除 newGame 外不新建 state；所有函数返回 { ok, state?, message?, reason? }；config 由 main 注入。',
         size=12.5, color=INK3)
    notes(s, '等价类图：每个模块是命名空间，state 用参数显式传递。engine 依赖三个规则模块，storage 只被 main 调用。')

    # ---------------- 16 ER 图 ----------------
    s = d.new('04 详细设计', '数据模型：实体关系图（ER）', '三层结构：存档（根）→ 子实体（1 : N）→ 配置表（外键引用，只读）')

    def crow(x, y, color=RED):
        """实体端的鸦爪标记（表示“多”）。"""
        for dy in (-0.10, 0.0, 0.10):
            link(s, x, y, x - 0.13, y + dy, color=color, lw=1.3, arrow=False)

    def entity(x, y, w, h, title, rows, fill=PAPER, head_fill=CARD):
        rect(s, x, y, w, h, fill=fill, line=RED, radius=0.03, lw=1.4)
        rect(s, x, y, w, 0.34, fill=head_fill, line=None, radius=0.03)
        text(s, x + 0.10, y + 0.05, w - 0.20, 0.26, title, size=12.5, bold=True, color=INK, align=PP_ALIGN.CENTER)
        link(s, x, y + 0.34, x + w, y + 0.34, color=RED, lw=1.2, arrow=False)
        for k, r in enumerate(rows):
            text(s, x + 0.12, y + 0.40 + k * 0.19, w - 0.24, 0.19, r, size=9.5, color=INK2, font=FONT_EN)

    text(s, 0.95, 1.58, 3.4, 0.22, '① 存档（根 · 一局一份）', size=11, bold=True, color=RED)
    text(s, 4.32, 1.58, 3.4, 0.22, '② 子实体（1 : N / 0..1）', size=11, bold=True, color=RED)
    text(s, 8.05, 1.58, 4.4, 0.22, '③ 配置表（只读 · 外键引用）', size=11, bold=True, color=RED)

    # ① 根实体
    entity(0.95, 2.97, 2.45, 1.26, '存档 GameState',
           ['PK  turn · actionPoints', 'seed · rngState', 'endingId · log[]'],
           fill=RED_SOFT, head_fill=RED_SOFT)
    text(s, 0.95, 4.38, 2.45, 0.52, '一局 = 40 回合\n每回合 4 个行动点', size=10, color=INK3, line=1.3)

    # 主干 + 分支
    link(s, 3.42, 3.60, 3.74, 3.60, color=RED, lw=2.0, arrow=False)
    link(s, 3.74, 2.24, 3.74, 6.24, color=RED, lw=2.0, arrow=False)
    text(s, 3.44, 3.30, 0.26, 0.24, '1', size=10.5, bold=True, color=RED)
    kids = [
        ('玩家 player', ['PK  name · gender', 'FK  collegeId · tags[3]'], '1', 2.24, False),
        ('学业档案 academics', ['semesters[] · gpa', 'thesis · failedCourses'], '1', 3.24, False),
        ('角色关系 relations', ['PK  charId → 角色', 'affinity · stage · met'], 'N', 4.24, True),
        ('剧情线 storylines', ['PK  lineId → 剧情', 'step · status'], 'N', 5.24, True),
        ('待结算事件 pendingEvent', ['FK  eventId → 事件', 'options[] · resolved'], '0..1', 6.24, False),
    ]
    for title, rows, card, cy, many in kids:
        y = cy - 0.42
        link(s, 3.74, cy, 4.28, cy, color=RED, lw=1.6)
        if many:
            crow(4.30, cy)
        entity(4.32, y, 2.80, 0.84, title, rows)
        text(s, 3.86, cy - 0.24, 0.40, 0.22, card, size=10.5, bold=True, color=RED, align=PP_ALIGN.CENTER)

    # 外键总线 → ③
    for cy in (2.24, 3.24, 4.24, 5.24, 6.24):
        link(s, 7.14, cy, 7.38, cy, color=INK3, lw=1.1, dash=True)
    link(s, 7.38, 2.24, 7.38, 6.24, color=INK3, lw=1.1, dash=True)
    link(s, 7.38, 4.24, 8.02, 4.24, color=INK3, lw=1.3, dash=True)
    text(s, 7.44, 3.96, 0.56, 0.22, 'FK', size=10, bold=True, color=INK3)

    # ③ 配置表面板
    rect(s, 8.05, 1.84, 4.55, 3.94, fill=CARD, line=RED, radius=0.04)
    text(s, 8.25, 1.94, 4.2, 0.28, 'config/*.json（10 份 · 13,593 行）', size=12.5, bold=True, color=INK)
    link(s, 8.25, 2.30, 12.40, 2.30, color=RED_LINE, lw=1.0, arrow=False)
    cfg = [('events.json', '241 条事件（4 固定 + 237 随机）'),
           ('courses.json', '212 门课（8 学期 · 公共 + 专业）'),
           ('characters.json', '6 角色 · 12 条剧情线'),
           ('colleges.json', '8 个学院 · 事件偏置'),
           ('tags.json', '12 个性格标签 · 权重修正'),
           ('endings.json', '19 个结局 · 判定条件')]
    for k, (fname, desc) in enumerate(cfg):
        y = 2.42 + k * 0.54
        text(s, 8.25, y, 1.60, 0.26, fname, size=10.2, bold=True, color=BLUE, font=FONT_EN)
        text(s, 9.95, y, 2.55, 0.26, desc, size=10, color=INK2)
    text(s, 8.25, 5.56, 4.2, 0.22, '— 只读；存档只存 id，改配置不改存档 —', size=9.8, color=INK3, align=PP_ALIGN.CENTER)

    # 图例 + 脚注
    rect(s, 0.95, 6.86, 0.34, 0.20, fill=RED_SOFT, line=RED, radius=0.05, lw=1.0)
    text(s, 1.36, 6.86, 0.8, 0.20, '实体', size=10, color=INK2)
    text(s, 2.06, 6.84, 0.24, 0.22, '1', size=10.5, bold=True, color=RED)
    text(s, 2.28, 6.86, 0.24, 0.20, '/', size=10, color=INK3)
    text(s, 2.40, 6.84, 0.28, 0.22, 'N', size=10.5, bold=True, color=RED)
    text(s, 2.72, 6.86, 0.8, 0.20, '基数', size=10, color=INK2)
    link(s, 3.30, 6.96, 3.66, 6.96, color=INK3, lw=1.1, dash=True, arrow=False)
    text(s, 3.72, 6.86, 1.5, 0.20, '外键引用', size=10, color=INK2)
    text(s, 5.30, 6.86, 6.2, 0.20, 'PK 主键 · FK 外键 · 图鉴与 .scusim 是存档的序列化产物（不在 ER 内）',
         size=9.5, color=INK3)
    notes(s, 'ER 图分三层：存档是根（一局一份）；玩家 / 学业档案 / 角色关系 / 剧情线 / 待结算事件是子实体（1:N 或 0..1）；'
             '右侧是只读配置表，通过外键 id 引用。图鉴与 .scusim 是序列化产物，不画进 ER。')

    # ---------------- 17 存档结构 ----------------
    s = d.new('04 详细设计', '数据字典：存档关键字段与不变量', '12 个核心字段撑起整局；其中 4 个不变量由校验和测试守住')
    rows = [['字段', '类型', '说明'],
            ['turn / actionPoints', 'int 1..40 / int 0..4', '回合与行动点，每回合开始重置 4 点'],
            ['seed / rngState', 'uint32 / uint32', '随机种子与 RNG 内部状态：同种子复现整局'],
            ['player.attributes', '{knowledge, social, health, money}', '四项属性；属性总和开局 = 20'],
            ['player.weekly', '{lastEatTurn, gainedTurn, miss}', '每周规则状态：吃饭、涨点、荒废计时'],
            ['academics.semesters', 'array<{subjects[], gpa}>', '逐学期成绩；绩点按课程难度加权'],
            ['relations[charId]', '{affinity, stage, met}', '好感 0..100；阶段：陌生/熟识/朋友/知己/恋人'],
            ['storylines[lineId]', '{step, status, since}', '12 条线；status ∈ idle/active/done/broken'],
            ['pendingEvent', 'object|null', '待结算事件（刷新可恢复，不进 eventHistory）']]
    table(s, 0.85, 1.72, 8.55, rows, [2.5, 3.0, 4.6], size=12.4, head=12.8, row_min=0.42, max_h=4.18)
    rect(s, 9.65, 1.72, 3.20, 4.30, fill=RED_SOFT, line=RED_LINE)
    text(s, 9.88, 1.84, 2.8, 0.32, '四条不变量', size=15, bold=True, color=RED)
    text(s, 9.88, 2.26, 2.85, 3.60,
         '① turn ∈ [1,40]，actionPoints ∈ [0,4]\n\n② 属性 ∈ [0,99]，金钱可为负\n\n'
         '③ pendingEvent 结算后才进 eventHistory\n\n④ 好感 0..100，阶段由阈值推导（非独立写入）',
         size=12.5, color=INK2, line=1.4)
    text(s, 0.85, 6.34, 12.0, 0.30,
         '不变量不是文档承诺：state.clampAttrs 负责钳制，tests/unit/a-engine 与 verify_rules 负责断言。',
         size=13, color=INK2)
    notes(s, '数据字典只讲关键字段。右侧四条不变量都有代码与测试守：钳制在 state.js，断言在单测。')

    # ---------------- 18 时序图·行动 ----------------
    s = d.new('04 详细设计', '时序图（一）：一次行动的执行链路', '从点击行动卡到舞台刷新：8 个消息、4 个对象处于激活状态')
    lanes = [('玩家', 0.55), ('ui.js', 2.50), ('main.js', 4.45), ('engine.js', 6.40), ('规则模块', 8.60), ('storage.js', 10.80)]
    for name, x in lanes:
        node2(s, x, 1.68, 1.78, 0.50, name, [], fill=CARD, line=BORDER, tsize=12)
        link(s, x + 0.89, 2.18, x + 0.89, 6.22, color=BORDER, lw=1.2, arrow=False, dash=True)
    def LX(i):
        return lanes[i][1] + 0.89
    def bar(i, y, h):
        rect(s, LX(i) - 0.08, y, 0.16, h, fill=RED_SOFT, line=RED, radius=0.02, lw=0.8)
    bar(1, 2.52, 2.42)
    bar(2, 2.86, 2.08)
    bar(3, 3.20, 1.28)
    bar(4, 3.54, 0.50)
    msgs = [('m1 点击行动卡', 0, 1, 2.52, False),
            ('m2 onAction(id)', 1, 2, 2.86, False),
            ('m3 doAction(state, id)', 2, 3, 3.20, False),
            ('m4 校验 AP / 健康 / 负债', 3, 4, 3.54, False),
            ('m5 结算 effects + markGain', 3, 4, 3.88, False),
            ('m6 返回 { ok, state }', 3, 1, 4.24, True),
            ('m7 ViewModel → 渲染', 2, 1, 4.60, True),
            ('m8 saveGame(state)（异步）', 2, 5, 4.98, False)]
    for label, a, b, y, rev in msgs:
        x1, x2 = LX(a), LX(b)
        link(s, x1, y, x2, y, color=INK3 if rev else RED, lw=1.5, dash=rev)
        mid = (x1 + x2) / 2
        text(s, mid - 1.45, y - 0.27, 2.9, 0.24, label, size=10.5, color=INK2, align=PP_ALIGN.CENTER)
    text(s, 0.55, 5.42, 6.0, 0.30, '异常分支：AP 不足 / 健康 0 / 负债 / 有待结算事件', size=12.5, bold=True, color=RED)
    text(s, 0.55, 5.76, 12.0, 0.62,
         '→ engine 不抛异常，直接返回 reason（m3 短路，不进入 m4）；ui 拿 reason 置灰卡片并提示，状态不变。\n'
         '→ m8 的存档是异步且不阻塞渲染：先刷新舞台，再落盘，避免“卡一下”。',
         size=12, color=INK2, line=1.35)
    notes(s, '一次行动 8 个消息。异常在 engine 内翻译成 reason，不进规则层；存档异步不阻塞渲染。')

    # ---------------- 19 时序图·存档续玩 ----------------
    s = d.new('04 详细设计', '时序图（二）：存档、刷新与续玩', '刷新后回到同一回合，靠的是“存档 + 路由记忆 + 启动开关”三件套')
    lanes2 = [('玩家', 0.55), ('main.js', 2.65), ('storage.js', 4.75), ('localStorage', 6.85), ('engine.js', 9.05)]
    for name, x in lanes2:
        node2(s, x, 1.68, 1.85, 0.50, name, [], fill=CARD, line=BORDER, tsize=12)
        link(s, x + 0.92, 2.18, x + 0.92, 6.20, color=BORDER, lw=1.2, arrow=False, dash=True)
    def LY(i):
        return lanes2[i][1] + 0.92
    steps = [('① advance 结束', 4, 1, 2.52, False),
             ('② saveGame(state)', 1, 2, 2.86, False),
             ('③ JSON.stringify(state)', 2, 3, 3.20, False),
             ('④ setItem("scusim.save")', 2, 3, 3.52, False),
             ('⑤ 记录 scusim:route', 1, 3, 3.86, False),
             ('⑥ 玩家按 F5 刷新', 0, 1, 4.28, False),
             ('⑦ start()：读 route 判断是否续玩', 1, 3, 4.62, False),
             ('⑧ loadGame()：解析 + 版本校验', 1, 2, 4.96, False),
             ('⑨ 恢复 state（含未结算事件）', 1, 4, 5.30, True)]
    for label, a, b, y, rev in steps:
        x1, x2 = LY(a), LY(b)
        link(s, x1, y, x2, y, color=INK3 if rev else RED, lw=1.5, dash=rev)
        mid = (x1 + x2) / 2
        text(s, mid - 1.55, y - 0.26, 3.1, 0.24, label, size=10.5, color=INK2, align=PP_ALIGN.CENTER)
    text(s, 0.55, 5.68, 6.0, 0.28, '⑩ render(vm) 回到该回合画面', size=11.5, color=INK2)
    text(s, 0.55, 6.02, 12.0, 0.34,
         '兜底：① 存档损坏 / 版本不符 → 回标题页并提示；② 玩家已回主页 → 不自动续玩（autoResume=false）；③ 事件未结算 → 重弹同一事件。',
         size=12, color=INK2)
    notes(s, '刷新续玩三步：写存档、写 route、启动读 route 再读档；三个兜底保证不会卡在坏档。')

    # ---------------- 20 泳道图 ----------------
    s = d.new('04 详细设计', '泳道图：一周的行动与结算循环', '三条泳道：玩家操作 / 系统编排 / 规则结算；每个回合跑一遍这个循环')
    rect(s, 0.70, 1.66, 12.10, 1.40, fill=RED_SOFT, line=BORDER, radius=0.02)
    rect(s, 0.70, 3.14, 12.10, 1.40, fill=CARD, line=BORDER, radius=0.02)
    rect(s, 0.70, 4.62, 12.10, 2.02, fill=RED_SOFT, line=BORDER, radius=0.02)
    heads = [('玩家', 1.66, 1.40, RED), ('系统\nui + main', 3.14, 1.40, INK2), ('规则\nengine\nrhythm', 4.62, 2.02, RED_D)]
    for name, y, h, color in heads:
        rect(s, 0.70, y, 1.10, h, fill=color, line=None, radius=0.02)
        text(s, 0.72, y + h / 2 - 0.40, 1.06, 0.80, name, size=10, bold=True, color=PAPER,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line=1.2)
    def lane_box(x, y, w, t, sub=None, fill=PAPER, line=RED):
        node2(s, x, y, w, 0.78, t, [sub] if sub else [], fill=fill, line=line, tsize=12.3, ssize=10.2)
    lane_box(1.92, 1.96, 1.95, '选地点', '地图图钉 / 双校区')
    lane_box(4.17, 1.96, 1.95, '点行动卡', '7 种行动')
    lane_box(6.42, 1.96, 2.10, '点「进入下一周」', '或 AP 耗尽自动')
    lane_box(1.92, 3.44, 1.95, 'onAction', 'main 编排')
    lane_box(4.17, 3.44, 1.95, 'doAction 校验', 'AP/健康/负债')
    lane_box(6.42, 3.44, 2.10, '结算 + 渲染', 'effects + ViewModel')
    lane_box(1.92, 4.82, 1.95, 'advance()', '回合 +1')
    lane_box(4.17, 4.82, 2.10, 'rhythm 六步结算', '吃饭/开销/荒废/社交')
    lane_box(6.57, 4.82, 2.05, '事件判定', '固定 > 剧情 > 随机')
    lane_box(10.55, 4.82, 2.15, '成绩结算 / 存档', 'GPA + saveGame')
    diamond(s, 8.85, 3.32, 1.85, 0.90, 'AP > 0 ?')
    diamond(s, 8.62, 4.72, 1.70, 0.92, '考试周?')
    link(s, 3.89, 2.35, 4.15, 2.35, color=INK2, lw=1.6)
    link(s, 6.14, 2.35, 6.40, 2.35, color=INK2, lw=1.6)
    link(s, 3.89, 3.83, 4.15, 3.83, color=INK2, lw=1.6)
    link(s, 6.14, 3.83, 6.40, 3.83, color=INK2, lw=1.6)
    link(s, 8.54, 3.83, 8.80, 3.74, color=INK2, lw=1.6)
    link(s, 3.89, 5.21, 4.15, 5.21, color=INK2, lw=1.6)
    link(s, 6.29, 5.21, 6.55, 5.21, color=INK2, lw=1.6)
    link(s, 8.64, 5.21, 8.80, 5.21, color=INK2, lw=1.6)
    link(s, 9.74, 5.21, 10.53, 5.21, color=INK2, lw=1.6)
    # 跨泳道
    poly_arrow(s, [(5.14, 2.76), (5.14, 3.42)], color=RED, lw=1.6)
    text(s, 5.22, 2.94, 1.0, 0.22, '触发', size=10, color=RED)
    poly_arrow(s, [(9.78, 3.32), (11.55, 3.32), (11.55, 2.35), (8.54, 2.35)], color=INK3, lw=1.3)
    text(s, 9.86, 2.98, 2.2, 0.22, '是：还能行动，继续', size=10, color=INK3)
    poly_arrow(s, [(8.85, 4.24), (8.85, 4.70)], color=RED, lw=1.6)
    text(s, 8.93, 4.32, 1.4, 0.22, '否：进入下周', size=10, color=RED)
    poly_arrow(s, [(9.36, 5.62), (9.36, 6.26), (12.0, 6.26), (12.0, 5.62)], color=INK3, lw=1.3)
    text(s, 9.70, 6.28, 2.4, 0.22, '否：普通周，直接存档', size=10, color=INK3)
    poly_arrow(s, [(10.34, 5.18), (10.53, 5.18)], color=GREEN, lw=1.4)
    text(s, 9.42, 4.80, 1.4, 0.22, '是：出成绩', size=10, color=GREEN)
    text(s, 0.70, 6.76, 12.1, 0.30, '判定只有两个：AP 是否耗尽、本周是否考试周。其余都是顺序执行，所以一回合路径可穷举。',
         size=11.5, color=INK3)
    notes(s, '泳道图：三个泳道、两个判定。玩家点两次，系统编排，规则结算；AP 耗尽才进入下一周。')

    # ---------------- 21 活动图 ----------------
    s = d.new('04 详细设计', '活动图：行动可用性判定链', '五道门禁依次短路，任一失败只返回 reason，状态不变')
    circle(s, 0.95, 1.98, 0.24)
    text(s, 1.24, 1.86, 1.4, 0.26, '开始', size=12, bold=True, color=INK2)
    gates = [(1.74, '有待结算事件?', 'pending_event'),
             (2.86, '行动点 AP > 0 ?', 'ap'),
             (3.98, '金钱 < 0 ?', 'broke（仅放行兼职/休息）'),
             (5.10, '健康 ≤ 0 ?', 'zero_health（仅放行加健康）')]
    for y, label, reason in gates:
        diamond(s, 2.35, y, 2.10, 0.90, label)
        link(s, 4.47, y + 0.45, 11.28, y + 0.45, color=INK3, lw=1.2, dash=True)
        text(s, 4.55, y + 0.10, 5.8, 0.26, 'reason = "' + reason.split('（')[0] + '"', size=11, color=RED)
        if '（' in reason:
            text(s, 4.55, y + 0.54, 6.6, 0.24, '（' + reason.split('（')[1], size=10, color=INK3)
    link(s, 1.07, 2.08, 2.33, 2.19, color=INK2, lw=1.5)
    for i in range(3):
        link(s, 3.40, 2.64 + i * 1.12, 3.40, 2.84 + i * 1.12, color=INK2, lw=1.5)
    node2(s, 2.40, 6.10, 2.00, 0.64, '地点校验', ['此处能做吗'], fill=CARD, line=RED, tsize=12.5, ssize=10.2)
    link(s, 3.40, 6.02, 3.40, 6.08, color=INK2, lw=1.5)
    link(s, 3.40, 5.60, 3.40, 6.08, color=INK2, lw=1.5)
    node2(s, 4.90, 6.10, 2.55, 0.64, '执行 → 结算 effects', ['扣 AP · 写日志 · 返回 ok'], fill=RED_SOFT, line=RED,
          tsize=12.5, ssize=10.2)
    link(s, 4.42, 6.42, 4.88, 6.42, color=RED, lw=1.6)
    text(s, 7.70, 6.26, 4.2, 0.26, '通过 → { ok: true, state }', size=12, bold=True, color=GREEN)
    node2(s, 11.28, 1.74, 1.57, 4.28, '返回失败', ['reason:', 'pending_event', 'ap', 'broke', 'zero_health', 'not_here'],
          fill=PAPER, line=INK3, tsize=12.5, ssize=10.2)
    text(s, 0.85, 6.86, 9.6, 0.26, 'UI 拿到 reason → 卡片置灰 + 一句提示；引擎侧状态不变，不抛异常。', size=11.5, color=INK3)
    notes(s, '五道门禁顺序固定：事件未结算、AP、负债、健康、地点。任一失败只返回 reason。')

    # ---------------- 22 状态机 ----------------
    s = d.new('04 详细设计', '状态机：剧情线与好感阶段', '12 条线各跑一个 4 态状态机；好感阶段由阈值推导，不单独存')
    text(s, 0.85, 1.68, 5.4, 0.30, '剧情线状态机（每条线一份）', size=15, bold=True, color=RED)
    node2(s, 0.85, 2.16, 1.70, 0.80, 'idle', ['未触发'], fill=CARD, line=INK3, tsize=13.5, ssize=10.5)
    node2(s, 3.05, 2.16, 1.70, 0.80, 'active', ['窗口内推进'], fill=RED_SOFT, line=RED, tsize=13.5, ssize=10.5)
    node2(s, 5.25, 2.02, 1.70, 0.80, 'done', ['4 步走完'], fill=PAPER, line=GREEN, tsize=13.5, ssize=10.5)
    node2(s, 5.25, 3.30, 1.70, 0.80, 'broken', ['窗口过期 / 断线'], fill=PAPER, line=INK3, tsize=13.5, ssize=10.5)
    link(s, 2.57, 2.56, 3.03, 2.56, color=RED, lw=1.8)
    text(s, 2.64, 2.20, 0.66, 0.24, '开始', size=10.5, bold=True, color=RED)
    link(s, 4.77, 2.42, 5.23, 2.42, color=GREEN, lw=1.8)
    text(s, 4.80, 2.02, 0.66, 0.24, '完成', size=10.5, bold=True, color=GREEN)
    poly_arrow(s, [(3.90, 2.98), (3.90, 3.70), (5.23, 3.70)], color=INK3, lw=1.4, dash=True)
    text(s, 3.98, 3.74, 1.2, 0.24, '窗口/好感失效', size=10.5, color=INK3)
    text(s, 0.85, 4.42, 6.4, 0.30, '好感阶段（0–100，5 档）', size=15, bold=True, color=RED)
    stages = [('陌生', '0'), ('熟识', '12'), ('朋友', '28'), ('知己', '45'), ('恋人', '60')]
    for i, (name, at) in enumerate(stages):
        x = 0.85 + i * 1.26
        rect(s, x, 4.82, 1.16, 0.78, fill=RED_SOFT if i == 4 else CARD, line=RED if i == 4 else BORDER, radius=0.12)
        text(s, x, 4.92, 1.16, 0.30, name, size=13, bold=True, color=INK, align=PP_ALIGN.CENTER)
        text(s, x, 5.24, 1.16, 0.26, '≥ ' + at, size=11, color=INK3, align=PP_ALIGN.CENTER)
        if i < 4:
            link(s, x + 1.16, 5.21, x + 1.24, 5.21, color=RED, lw=1.4)
    rect(s, 7.15, 1.68, 5.70, 3.42, fill=CARD, line=BORDER)
    text(s, 7.40, 1.80, 5.2, 0.32, '为什么这么设计', size=15, bold=True, color=RED)
    bullets(s, 7.40, 2.22, 5.1, ['状态由数据推导（step / affinity），不存冗余字段',
                                  '窗口写在配置里：错过即 broken，一局只走一条主线',
                                  'gate 用“好感 + flag”表达，不写代码分支',
                                  '好感阶段只影响文案与选项，不反向改数值'], size=12.5, gap=0.62)
    rect(s, 7.15, 5.32, 5.70, 1.42, fill=RED_SOFT, line=RED_LINE)
    text(s, 7.40, 5.44, 5.2, 0.30, '代价与兜底', size=14.5, bold=True, color=RED)
    text(s, 7.40, 5.80, 5.2, 0.86,
         '断线会让本局少一条线 → 断线时给明确提示（“有一条剧情线断在这里了”），并允许重开换线。',
         size=12, color=INK2, line=1.3)
    notes(s, '剧情线 4 态：idle→active→done，另有 broken；好感 5 档只影响展示与选项。')

    # ---------------- 23 算法·事件权重 ----------------
    s = d.new('05 核心算法与实现细节', '算法（一）：事件权重与抽取', '不是均匀随机，而是 6 个因子相乘后按权重轮盘抽取')
    rect(s, 0.85, 1.72, 12.0, 1.18, fill=RED_SOFT, line=RED_LINE)
    text(s, 1.10, 1.84, 11.6, 0.94,
         'w(e) = w₀(e) × Π 标签权重 × 学院偏置 × 好感系数 × 社交稀缺系数 × 喜欢的主题\n'
         'P(e) = w(e) / Σ w  ；抽取前再过 学期区间 / 一次性 / 冷却（5 回合）三道过滤',
         size=15, color=INK, line=1.6)
    rows = [['因子', '取值', '作用'],
            ['基础权重 w₀', '3.5 / 2.5 / 1.5 / 1.2 / 0.6（按地点匹配度）', '“就在这个地点的事件”最容易触发'],
            ['标签权重', 'tags[].eventWeights[e.id]（12 个标签）', '性格决定你更容易遇到什么'],
            ['学院偏置', 'colleges[].eventBias[e.id]', '计算机学院更容易遇到编程相关事件'],
            ['好感系数', '1 + affinity / 100（0→×1，满→×2）', '熟悉的人更容易再出现'],
            ['社交稀缺', '社交 < 20 时 ×0.25', '社交过低就“见不到人”'],
            ['过滤器', 'termRange / once / 冷却 5 回合', '防止刷屏与重复']]
    table(s, 0.85, 3.08, 12.0, rows, [2.3, 5.6, 4.1], size=12.4, head=13, row_min=0.42, max_h=2.86)
    text(s, 0.85, 6.18, 12.0, 0.32, '实现位置：src/events/eventManager.js · computeWeight() / roll()；单测 b-events 覆盖。',
         size=12.5, color=INK3)
    notes(s, '权重是 6 个因子相乘，再按轮盘抽。三个过滤器保证不会刷屏。')

    # ---------------- 24 算法·考试 ----------------
    s = d.new('05 核心算法与实现细节', '算法（二）：期末考试的分数与绩点', '每门课独立算分：底子 + 学习进度 + 学识 + 健康 − 课程难度 + 随机')
    rect(s, 0.85, 1.72, 12.0, 1.22, fill=RED_SOFT, line=RED_LINE)
    text(s, 1.10, 1.84, 11.6, 1.00,
         'score = clamp( round( 46 + 32×√min(进度/12, 2) + 0.30×学识 + clamp(0.15×(健康−60), ±12) − 难度 + 随机(±8) ), 60, 100 )\n'
         'GPA = 按课程难度加权（难度 9 的课权重更高）；学期 GPA = Σ(课绩点×难度权重) / Σ权重',
         size=14, color=INK, line=1.55)
    rows = [['变量', '含义', '示例（高数，难度 9）'],
            ['base 46', '及格线附近的基准分', '46'],
            ['32×√min(进度/12,2)', '该学习方向刷够 12 次为一个档，最多 2 档', '刷 12 次 → +32'],
            ['0.30×学识', '学识是通用底子', '学识 40 → +12'],
            ['健康修正', '健康 60 为基准，最多 ±12', '健康 80 → +3'],
            ['− 难度', '课程本身难度（2–9）', '−9'],
            ['±8 随机', '同一条件下也有波动', '取 0（期望）']]
    table(s, 0.85, 3.14, 7.55, rows, [2.3, 4.0, 2.8], size=12.2, head=12.8, row_min=0.40, max_h=2.68)
    rect(s, 8.70, 3.14, 4.15, 2.72, fill=CARD, line=BORDER)
    text(s, 8.93, 3.26, 3.7, 0.30, '算一遍：46+32+12+3−9 = 84', size=14.5, bold=True, color=RED)
    text(s, 8.93, 3.66, 3.7, 2.10,
         '84 分 → GPA 3.4（B+）\n\n结论：\n· 刷分有上限（√ 递减）\n· 学识是“底盘”，不能只靠刷课\n· 健康低于 60 会直接扣分',
         size=12.5, color=INK2, line=1.45)
    text(s, 0.85, 6.06, 12.0, 0.60,
         '“永不挂科”是明确决议：分数低于 60 也钳到 60，避免一门课毁掉整局；学业压力交给“累计挂科 3 门 → 学业警告”的规则表达。',
         size=13, color=INK2, line=1.3)
    notes(s, '考试公式：底子 46 + 进度最多 32 + 学识 0.3/点 + 健康修正 − 难度 + 随机 ±8，下限 60。'
             '算一遍 84 分，说明刷分递减、学识是底盘。')

    # ---------------- 25 算法·每周结算 ----------------
    s = d.new('05 核心算法与实现细节', '算法（三）：每周结算流水线', '顺序固定：先吃饭 → 再扣费 → 再发钱 → 再荒废 → 再社交 → 最后判退学')
    steps = [('1', '吃饭检查', '本周没吃 → 健康 −15', 'eat'),
             ('2', '固定开销', '金钱 −15（每周）', 'fee'),
             ('3', '生活费', '每 4 周 +80（净 +65）', 'allowance'),
             ('4', '属性荒废', '两周没涨：学识 −5 / 社交·健康 −10', 'neglect'),
             ('5', '社交惩罚', '<30 好感 −20（掉线触发一次）', 'social'),
             ('6', '退学判定', '学识 = 0 → 立即结束，学业警示', 'dropout')]
    for i, (no, t, desc, key) in enumerate(steps):
        y = 1.72 + i * 0.80
        rect(s, 0.85, y, 0.56, 0.62, fill=RED, line=None, radius=0.16)
        text(s, 0.85, y + 0.14, 0.56, 0.30, no, size=15, bold=True, color=PAPER, align=PP_ALIGN.CENTER)
        text(s, 1.60, y + 0.06, 2.4, 0.30, t, size=15, bold=True, color=INK)
        text(s, 4.05, y + 0.08, 5.6, 0.30, desc, size=13.5, color=INK2)
        text(s, 9.85, y + 0.10, 1.5, 0.26, key, size=11.5, color=INK3, font=FONT_EN)
        if i < 5:
            link(s, 1.13, y + 0.62, 1.13, y + 0.78, color=RED, lw=1.4)
    rect(s, 11.30, 1.72, 1.55, 4.30, fill=RED_SOFT, line=RED_LINE)
    text(s, 11.44, 1.84, 1.3, 0.30, '为什么', size=13, bold=True, color=RED)
    text(s, 11.40, 2.16, 1.42, 3.70,
         '先扣费\n\n再发钱\n\n能对账\n\n退学最后算\n才不白算',
         size=10.5, color=INK2, line=1.35)
    text(s, 0.85, 6.24, 10.2, 0.52,
         '每条规则都返回结构化 notice（type/tone/text），main 只负责展示：账单走提示窗，其余走 toast。',
         size=13, color=INK2, line=1.3)
    notes(s, '每周结算六步，顺序固定。最后两步是本项目特有：社交惩罚与退学判定。')

    # ---------------- 26 开发环境与 Git ----------------
    s = d.new('06 系统实现与功能演示', '开发环境、版本控制与质量门禁', '零构建：改文件 → 刷新页面，所见即所得')
    cols = [('开发环境', ['VS Code + Node.js 24', 'Chrome / Edge（Chromium）', '无打包、无构建、无运行时依赖']),
            ('仓库与分支', ['GitHub：lingtang1003/SCUSim', 'main 永远可演示；feat/<角色>-w<N> → dev', '每周合并打 tag w<N>']),
            ('部署与预览', ['Cloudflare Pages 静态托管', 'Production = main，PR 自动预览', '合并前须 npm test 全绿'])]
    for i, (t, items) in enumerate(cols):
        x = 0.85 + i * 4.05
        rect(s, x, 1.72, 3.85, 2.00, fill=CARD, line=BORDER)
        text(s, x + 0.22, 1.84, 3.4, 0.32, t, size=15.5, bold=True, color=RED)
        text(s, x + 0.22, 2.24, 3.5, 1.40, '\n'.join(items), size=12.5, color=INK2, line=1.4)
    text(s, 0.85, 3.96, 12.0, 0.32, '三道质量门禁', size=15, bold=True, color=RED)
    rows = [['关卡', '检查内容', '不通过的后果'],
            ['① 契约', '跨模块字段 / 签名与 docs/CONTRACT.md 一致', '退回重写，禁止“先改再补文档”'],
            ['② 配置', 'schema 校验 + 固定事件（社团 / 论文）存在性', '启动即全屏报错，CI 直接红'],
            ['③ 测试', 'npm test 全绿 + 本周验收脚本', '周日不合入 main']]
    table(s, 0.85, 4.32, 7.55, rows, [1.1, 4.2, 3.9], size=12.2, head=12.8, row_min=0.40, max_h=1.86)
    rect(s, 8.70, 4.32, 4.15, 1.86, fill=CARD, line=BORDER)
    text(s, 8.93, 4.44, 3.7, 0.30, '代码规模', size=14, bold=True, color=RED)
    text(s, 8.93, 4.82, 3.7, 1.26,
         'src/*.js　7,844 行（17 个模块）\nconfig/*.json　13,593 行（10 份）\ncss/style.css　4,956 行\ntests/*.mjs　17 套 + 5 套单测',
         size=12, color=INK2, line=1.5)
    text(s, 0.85, 6.34, 12.0, 0.30, '所有改动在 Git 可追溯：分支、PR、每周验收记录（docs/验收/W<N>-<角色>.md）。',
         size=12.5, color=INK3)
    notes(s, '工程两件事：零构建、每周门禁。main 永远可演示。')

    # ---------------- 27 关键实现细节 ----------------
    s = d.new('06 系统实现与功能演示', '关键实现细节：五个“看起来小、实际最容易翻车”的点', '每一条都对应一个真实缺陷与一条回归用例')
    items = [('标签加成真正进引擎', 'UI 只做展示；修正值在 newGame 时写进 attributes，单测断言“净收益 −1~+3”', 'D-04'),
             ('跨校区换点不扣 AP', '地点只改 player.location；AP 只在 doAction 里扣，图钉按 AP 置灰', '—'),
             ('输入法不打断（IME）', 'compositionstart/end + isComposing：组字期间不回写 value、不提交', 'D-03'),
             ('学识归零立即退学', 'rhythm.checkDropout 在 advance 里提前返回 endingId，跳过事件与考试', '—'),
             ('刷新续玩的路由记忆', 'scusim:route 记录页面 + autoResume 开关；读档时清场重建舞台', 'D-06')]
    for i, (t, desc, bug) in enumerate(items):
        y = 1.72 + i * 0.98
        rect(s, 0.85, y, 12.0, 0.86, fill=CARD if i % 2 == 0 else PAPER, line=BORDER)
        text(s, 1.06, y + 0.10, 3.7, 0.30, t, size=14.5, bold=True, color=RED)
        text(s, 4.85, y + 0.12, 6.6, 0.62, desc, size=12.5, color=INK2, line=1.25)
        if bug != '—':
            text(s, 11.55, y + 0.12, 1.2, 0.26, bug, size=11, color=INK3, font=FONT_EN)
    text(s, 0.85, 6.70, 12.0, 0.30, '→ 五个点里三个来自真实用户反馈（输入法、读档残留、换地点），不是“想到了才写”。',
         size=12.5, color=INK3)
    notes(s, '这页讲“细节”：标签加成、换点不扣 AP、输入法、退学、路由记忆。每条都有缺陷或测试对应。')

    # ---------------- 28 演示路径 ----------------
    s = d.new('06 系统实现与功能演示', '现场演示路径：3 分钟走完一局的关键帧', '按“开局 → 主流程 → 核心操作 → 结果反馈”设计，每帧配一个技术点')
    demo = [('1', '标题页 → 新游戏（六步）', '输入法过滤、20 点计数器、3 个标签实时加成', 'UI + 标签修正'),
            ('2', '第 1 周：地图换点 + 行动', '江安/望江切换、跨校区不耗 AP、HUD「还没吃饭」', '地点规则 + 每周规则'),
            ('3', '迎新晚会选人', '6 名角色立绘预览、选定开线、其余线收口', '剧情线状态机 + 好感'),
            ('4', '考试周结算 + 成绩单', '8 门课逐科分数、点学期展开逐科成绩', '考试算分 + 视图模型'),
            ('5', '学识归零 → 学业警示结局', '立即结束、图鉴解锁、返回主页再开一局', '结局优先级 + 存储'),
            ('6', 'F5 刷新 / 导出存档', '直接回到当前周；.scusim 可迁到另一浏览器', '路由记忆 + 导入导出')]
    for i, (no, t, desc, tag) in enumerate(demo):
        col, row = i % 2, i // 2
        x, y = 0.85 + col * 6.10, 1.72 + row * 1.46
        rect(s, x, y, 5.85, 1.24, fill=CARD, line=BORDER)
        rect(s, x + 0.16, y + 0.16, 0.44, 0.44, fill=RED, line=None, radius=0.35)
        text(s, x + 0.16, y + 0.22, 0.44, 0.30, no, size=14, bold=True, color=PAPER, align=PP_ALIGN.CENTER)
        text(s, x + 0.72, y + 0.12, 5.0, 0.32, t, size=14.5, bold=True, color=INK)
        text(s, x + 0.72, y + 0.48, 5.0, 0.34, desc, size=12, color=INK2, line=1.2)
        text(s, x + 0.72, y + 0.92, 5.0, 0.26, '技术点：' + tag, size=11.5, color=RED)
    text(s, 0.85, 6.24, 12.0, 0.30, '演示说明：全程浏览器完成，不登录、不安装；每一步都能看到数值与剧情同时变化。',
         size=12.5, color=INK3)
    notes(s, '演示六帧，每帧一个技术点。重点第 2、3、5 帧。')

    # ---------------- 29 完成度 ----------------
    s = d.new('06 系统实现与功能演示', '完成度如实说明', '完成 / 简化 / 未实现，三栏一次讲清')
    cols = [('✅ 已完成（可演示可验证）', GREEN, [
        '40 回合完整闭环（开局 → 毕业 / 退学）', '6 角色 / 12 条剧情线 / 19 结局',
        '学业：8 次考试、212 门课、绩点与挂科', '系统：每周开销、生活费、荒废、社交惩罚',
        '双校区 17 地点、7 行动、241 事件', '存档：自动 + 6 手动 + 导入导出 + 图鉴',
        '体验：键盘、回放、设置、响应式', '测试：439 条自动化断言全绿']),
        ('🔸 简化实现', GOLD, ['无后端 / 无账号：存档在浏览器本地', '商城为占位（“敬请期待”）',
                            '社交是单机数值模拟，非联网', '美术用实景照片 + 立绘剪影',
                            '数值靠手动 + 脚本调参，非全自动']),
        ('⛔ 未实现（已知边界）', INK3, ['云存档 / 跨设备同步', '移动端专门布局（仅响应式兜底）',
                                    '成就系统、多周目继承', '无障碍（读屏 / 键盘全链路）',
                                    '真浏览器 E2E 截图回归'])]
    for i, (t, color, items) in enumerate(cols):
        x = 0.85 + i * 4.05
        rect(s, x, 1.72, 3.85, 4.10, fill=CARD if i != 2 else PAPER, line=BORDER)
        text(s, x + 0.22, 1.86, 3.5, 0.32, t, size=13.5, bold=True, color=color)
        text(s, x + 0.22, 2.28, 3.5, 3.40, '\n'.join('· ' + i2 for i2 in items), size=12.2, color=INK2, line=1.7)
    text(s, 0.85, 5.98, 12.0, 0.30, '边界说明：以上“未实现”均在需求文档中列为 v2 规划，不在本次课程验收范围内。',
         size=12.5, color=INK3)
    notes(s, '这一页照实讲：完成度、简化点、未实现。')

    # ---------------- 30 测试方案 ----------------
    s = d.new('07 测试方案与结果', '测试方案：黑盒功能为主 + 三层验证', '测试文档《SCU-JS-001》：8 个模块、36 条用例')
    cards = [('测试类型', ['黑盒功能（主）：按步骤验证可见结果', '边界：属性 0/上限、AP 耗尽、健康 0', '异常：坏档导入、配置缺失、事件缺失']),
             ('三层执行', ['逻辑层：Node 直接跑 core / events', '界面层：controller + DOM 桩', '人工：像素观感、断点拖动']),
             ('回归入口', ['npm test → 17 套（439 条断言）', 'node tests/unit/*.mjs → 5 套', 'CI 与 PR 预览联动，红灯不合入'])]
    for i, (t, items) in enumerate(cards):
        x = 0.85 + i * 4.05
        rect(s, x, 1.72, 3.85, 2.10, fill=CARD, line=BORDER)
        text(s, x + 0.22, 1.84, 3.4, 0.32, t, size=15.5, bold=True, color=RED)
        text(s, x + 0.22, 2.24, 3.5, 1.50, '\n'.join(items), size=12.2, color=INK2, line=1.4)
    text(s, 0.85, 4.02, 12.0, 0.30, '典型用例（摘自测试记录表）', size=14.5, bold=True, color=RED)
    rows = [['用例', '操作 / 输入', '期望结果', '实际'],
            ['姓名输入（含输入法）', '输入「林1！」后连打 13 个字母；拼音输入「张」', '过滤数字符号、截断 12 字、输入法不被打断', '与期望相符'],
            ['社交过低惩罚', '社交压到 29 → 推进一周；再压到 19 连续 6 周', '好感 −20 且只触发一次；人物剧情约 25% 登场', '与期望相符'],
            ['学识归零退学', '学识压到 0 → 推进一周', '立即结束本局并触发「学业警示」结局', '与期望相符']]
    table(s, 0.85, 4.38, 12.0, rows, [2.6, 4.4, 3.6, 1.4], size=12, head=12.5, row_min=0.48, max_h=2.10)
    notes(s, '测试三类：功能、边界、异常；三层执行：逻辑、界面、人工。')

    # ---------------- 31 测试结果 ----------------
    s = d.new('07 测试方案与结果', '测试结果与缺陷修复', '439 条断言全绿；过程中发现并修复 7 个真实缺陷')
    for i, (v, l) in enumerate([('439', '自动化断言（17 套）'), ('36', '用例 / 8 模块'), ('0', '遗留 P0'), ('7', '已修复缺陷')]):
        kpi(s, 0.85 + i * 3.05, 1.62, 2.5, v, l, num=44, lab=13)
    rows = [['缺陷', '现象', '根因', '回归'],
            ['D-01', '805px 窗口下行动条遮住 HUD', '980px 断点误用手机排版', 'verify_layout 15 条'],
            ['D-02', '属性计数器“0 剩余红 / 满格灰”反了', '完成态判断写反', 'verify_creation 10 条'],
            ['D-03', '输入姓名时打几个字母后打不进字', '输入法组合期回写 value', 'verify_creation 6 条'],
            ['D-04', '选满 3 个标签属性没有加成', '标签修正未进引擎（净收益恒 0）', 'verify_tags 14 条'],
            ['D-05', '在图书馆刷分对成绩无影响', '课程名与学习方向映射表过期', 'verify_courses 19 条'],
            ['D-06', '读档后残留上一局立绘与好感标签', '同回合读档不重置舞台', 'verify_creation 5 条'],
            ['D-07', '生活费到账没有任何提示', '只有 toast 且与兼职流水混在一起', 'verify_notice 28 条']]
    table(s, 0.85, 2.78, 12.0, rows, [0.9, 4.4, 4.4, 2.4], size=11.8, head=12.5, row_min=0.38, max_h=3.62)
    text(s, 0.85, 6.60, 12.0, 0.30, '结论：功能 / 边界 / 异常三类用例通过率 100%，遗留项均为 v2 规划，不阻塞验收。',
         size=12.5, color=INK2)
    notes(s, '439 条断言全绿，7 个缺陷全部修复并有回归守护。D-03 输入法那个最有代表性。')

    # ---------------- 32 分工与进度 ----------------
    s = d.new('08 小组分工与进度', '分工与进度：四个人、五周、六个里程碑', '明确到文件与模块，不写“一起开发”')
    rows = [['角色', '负责模块（文件白名单）', '交付物'],
            ['A 组长', 'core 引擎（rng/state/engine/ending/storyline/relation/rhythm）+ main.js + 契约', '40 回合引擎、CONTRACT、周验收'],
            ['B 规则与内容', 'economy / academy / effects / eventManager + 事件、课程、数值', '规则模块、单测、241 条事件'],
            ['C 界面与交互', 'ui/ui.js + index.html + css/style.css + 立绘与动效', '可点界面、响应式、设计令牌'],
            ['D 配置存储工程', 'loader / schema / storage + config 结构 + 测试与部署', '校验器、存档、CI、测试文档']]
    table(s, 0.85, 1.72, 12.0, rows, [1.5, 6.6, 3.9], size=12.4, head=13, row_min=0.46, max_h=2.16)
    text(s, 0.85, 4.02, 12.0, 0.30, '里程碑（W0–W5）', size=14, bold=True, color=RED)
    ms = [('W0', '契约冻结'), ('W1', '引擎+规则'), ('W2', '开局/事件'), ('W3', '结局/内容'), ('W4', '集成/存档'), ('W5', '测试/部署')]
    ty = 4.92
    link(s, 1.30, ty, 12.10, ty, color=BORDER, lw=2)
    for i, (w, name) in enumerate(ms):
        x = 1.30 + i * 2.15
        circle(s, x, ty, 0.26, fill=RED if i == 5 else PAPER, line=RED)
        text(s, x - 0.55, ty - 0.56, 1.1, 0.28, w, size=13, bold=True, color=RED, align=PP_ALIGN.CENTER)
        text(s, x - 0.72, ty + 0.24, 1.45, 0.28, name, size=11.5, color=INK2, align=PP_ALIGN.CENTER)
    rect(s, 0.85, 5.62, 12.0, 0.94, fill=CARD, line=BORDER)
    text(s, 1.08, 5.74, 2.0, 0.30, '协作方式', size=13.5, bold=True, color=RED)
    text(s, 3.00, 5.74, 9.6, 0.72,
         'GitHub 分支 + PR（含自测输出与预览链接）· 每天 3 行异步同步 · 周五预验收 + 周六正式验收 · 周日合并部署。',
         size=12.5, color=INK2, line=1.35)
    notes(s, '分工按 CSCI 落到文件和交付物，节奏固定：周一提任务、周四提 PR、周六验收、周日合并。')

    # ---------------- 33 难点 ----------------
    s = d.new('09 难点、创新点与反思', '四个真实难点与解法', '每个难点都留下了机制，而不是“改到能跑”')
    pains = [('无后端还要“刷新不断档”', '纯静态不登录，刷新就丢状态，演示中途刷新就是事故。',
              '状态即快照 + scusim:route 记页面 + autoResume 开关；读档清场重建舞台。'),
             ('UI 与引擎强耦合', '早期 UI 直接读 state 改 state，出现“卡面显示与实际结算不一致”。',
              'UI 零 import，只拿 ViewModel + 回调；状态只能由 main 交给 engine 改。'),
             ('同种子必须复现', 'Math.random 散落各处，同种子两次结果不同，测试无法断言。',
              '唯一 RNG 入口 rng.js，rngState 进存档；红线扫描禁止 core 出现 Math.random。'),
             ('没有浏览器怎么测界面', '沙箱内 headless 浏览器被系统终止，无法截图回归。',
              'controller + DOM 桩驱动真实渲染函数，断言 DOM 结构与文案（约 1/3 断言）。')]
    for i, (t, prob, sol) in enumerate(pains):
        col, row = i % 2, i // 2
        x, y = 0.85 + col * 6.10, 1.72 + row * 2.24
        rect(s, x, y, 5.85, 2.06, fill=CARD, line=BORDER)
        text(s, x + 0.24, y + 0.12, 5.3, 0.32, t, size=15, bold=True, color=RED)
        text(s, x + 0.24, y + 0.52, 5.3, 0.56, prob, size=12.2, color=INK3, line=1.3)
        text(s, x + 0.24, y + 1.16, 5.3, 0.80, '✅ ' + sol, size=12.2, color=INK2, line=1.3)
    notes(s, '四个难点：续玩、耦合、复现、界面测试。每个都留下机制。')

    # ---------------- 34 创新点 ----------------
    s = d.new('09 难点、创新点与反思', '五个“比别人多做一步”的设计', '对照同类课程项目：多数是单机小游戏或 CRUD 系统')
    rows = [['创新点', '具体是什么', '带来的差异'],
            ['剧情化而非随机刷文本', '6 名角色 / 12 条剧情线 / 85 条剧情事件，窗口内推进、错过即断线', '一局一条主线，重玩动机强'],
            ['系统真正咬合', '学业×经济×时间×社交互相牵制：不吃饭掉血、两周不学掉学识、社交低见不到人', '每个行动都有代价，逼玩家取舍'],
            ['配置驱动 + 校验', '241 事件 / 212 课 / 19 结局全在 JSON，schema 校验 + 内容 lint', '加内容不改代码，非程序员也能扩'],
            ['确定性随机', '单一 RNG 入口，种子可复现整局并写入存档', '测试可断言、玩家可分享种子'],
            ['零依赖静态部署', '一个链接即玩，无构建、无服务器、无账号', '演示零风险、边际成本为 0']]
    table(s, 0.85, 1.72, 12.0, rows, [2.6, 6.7, 2.7], size=12.6, head=13.2, row_min=0.64, max_h=4.30)
    text(s, 0.85, 6.28, 12.0, 0.30, '一句话：我们把“文字冒险”做成了有系统的模拟器 —— 内容决定好不好看，系统决定好不好玩。',
         size=13.5, bold=True, color=RED)
    notes(s, '五个创新点，最能打的是“系统咬合”和“确定性随机”。')

    # ---------------- 35 不足与反思 ----------------
    s = d.new('09 难点、创新点与反思', '不足与反思', '这些问题我们自己先讲，比被问出来好')
    blocks = [('架构层面', ['单机架构，无云存档与账号，换设备要手动导 .scusim', 'ui.js 约 3.4k 行偏大，可再拆组件', '无 TypeScript，跨模块字段靠契约 + 测试兜底']),
              ('工程层面', ['数值阈值靠手动调参，缺自动化平衡回归', '真浏览器 E2E 未落地（仅 DOM 桩 + 人工核对）', 'CI 只跑单测，未含浏览器端冒烟'])]
    for i, (t, items) in enumerate(blocks):
        y = 1.72 + i * 2.06
        rect(s, 0.85, y, 5.85, 1.86, fill=CARD, line=BORDER)
        text(s, 1.08, y + 0.12, 5.3, 0.32, t, size=15, bold=True, color=RED)
        text(s, 1.08, y + 0.52, 5.4, 1.24, '\n'.join('· ' + x for x in items), size=12.2, color=INK2, line=1.5)
    rect(s, 6.95, 1.72, 5.90, 3.92, fill=RED_SOFT, line=RED_LINE)
    text(s, 7.18, 1.84, 5.4, 0.32, '三条反思（如果重来会怎么做）', size=15, bold=True, color=RED)
    text(s, 7.18, 2.26, 5.4, 3.20,
         '① 契约先行是对的，但要更早冻结 —— 前期返工主要在“字段名对不对”。\n\n'
         '② 内容膨胀会超过测试速度 —— 后来才补 schema 与固定事件存在性校验。\n\n'
         '③ 先做可演示的最小闭环再扩内容 —— 我们是先扩内容后补闭环，导致两次返工。',
         size=12.5, color=INK2, line=1.5)
    notes(s, '三条反思都落到做法。')

    # ---------------- 36 改进 ----------------
    s = d.new('09 难点、创新点与反思', '后续迭代：短、中、长三档计划', '按投入产出比排序，先补影响体验的短板')
    plans = [('短期（1~2 周）', RED, ['云存档：轻量接口 / Gist，跨设备续玩', '商城落地（已在菜单占位）', '数值自动回归：批量种子跑 200 局']),
             ('中期（1 个月）', GOLD, ['移动端专门布局 + 手势', '成就系统（复用图鉴存储）', '真浏览器 E2E（Playwright）纳入 CI']),
             ('长期（1 学期）', INK3, ['多周目继承：上局成就带进新局', 'AI 生成事件草稿 + 人工审核', '可访问性：读屏、全键盘、对比度'])]
    for i, (t, color, items) in enumerate(plans):
        x = 0.85 + i * 4.05
        rect(s, x, 1.72, 3.85, 3.90, fill=CARD, line=BORDER)
        rect(s, x, 1.72, 3.85, 0.10, fill=color, line=None, radius=0)
        text(s, x + 0.22, 1.94, 3.4, 0.32, t, size=14.5, bold=True, color=color)
        text(s, x + 0.22, 2.38, 3.5, 3.00, '\n\n'.join('· ' + i2 for i2 in items), size=12.5, color=INK2, line=1.5)
    notes(s, '短期补跨设备续玩与商城，中期移动端与 E2E，长期多周目与 AI 内容。')

    # ---------------- 37 致谢 ----------------
    s = d.prs.slides.add_slide(d.blank)
    d.n += 1
    rect(s, 0, 0, W, H, fill=INK, line=None, radius=0)
    rect(s, 0, 0, W, 0.18, fill=RED, line=None, radius=0)
    text(s, 0.95, 1.44, 11.4, 0.36, 'THANKS · Q & A', size=14, bold=True, color=rgb('E8B4AE'))
    text(s, 0.95, 1.92, 11.4, 0.92, '感谢老师聆听，恳请各位老师批评指正', size=38, bold=True, color=PAPER)
    text(s, 0.95, 3.00, 11.4, 0.36, '川大校园模拟器 SCUSim · 4 小组 · 2026.12.02', size=14, color=rgb('D9CEC8'))
    tips = [('演示', '链接已在投屏，可直接打开试玩'), ('代码', 'GitHub：lingtang1003/SCUSim'), ('文档', '需求 / 设计 / 测试 / 验收在 docs/')]
    for i, (k, v) in enumerate(tips):
        x = 0.95 + i * 4.00
        rect(s, x, 4.30, 3.70, 0.88, fill=rgb('2A2220'), line=None, radius=0.10)
        text(s, x + 0.22, 4.44, 3.3, 0.28, k, size=11, bold=True, color=rgb('E8B4AE'))
        text(s, x + 0.22, 4.72, 3.3, 0.30, v, size=12, color=rgb('D9CEC8'))
    text(s, 0.95, 6.40, 11.4, 0.40, '谢谢！欢迎提问。', size=16, color=rgb('B9ADA6'))
    notes(s, '收尾 + 三连回答：最难的地方 → P33；测了什么 → P30-31；还能怎么改 → P36。')

    d.save()


if __name__ == '__main__':
    build()
