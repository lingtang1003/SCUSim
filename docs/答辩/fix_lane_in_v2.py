# -*- coding: utf-8 -*-
"""
重画 docs/答辩/SCUSim_小组汇报_v2.pptx 第 20 页（泳道图）。
只动这一页的内容区，页眉/页脚与其它页保持原样。
"""
import shutil

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
from lxml import etree

TARGET = r"D:\My_projects\SCUSim\docs\答辩\SCUSim_小组汇报_v2.pptx"
BACKUP = r"D:\My_projects\SCUSim\docs\答辩\_v2_backup_before_lane.pptx"

RED = RGBColor(0xB3, 0x12, 0x1A)
RED_D = RGBColor(0x7E, 0x0C, 0x12)
RED_SOFT = RGBColor(0xFC, 0xF3, 0xF2)
INK = RGBColor(0x1A, 0x14, 0x14)
INK2 = RGBColor(0x4A, 0x40, 0x3C)
INK3 = RGBColor(0x7A, 0x6E, 0x68)
PAPER = RGBColor(0xFF, 0xFF, 0xFF)
CARD = RGBColor(0xF8, 0xF4, 0xF2)
BORDER = RGBColor(0xE9, 0xDF, 0xD9)
GOLD = RGBColor(0xA8, 0x63, 0x0F)
FONT = "微软雅黑"


def set_run(run, size=None, bold=None, color=None, font=FONT):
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


def text(slide, x, y, w, h, s, size=12, bold=False, color=INK, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, line=1.18):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line_s in enumerate(str(s).split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        p.space_after = Pt(0)
        r = p.add_run()
        r.text = line_s
        set_run(r, size=size, bold=bold, color=color)
    return box


def rect(slide, x, y, w, h, fill=CARD, line=BORDER, radius=0.05, lw=1.2):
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


def link(slide, x1, y1, x2, y2, color=INK2, lw=1.5, dash=False, arrow=True):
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


def poly(slide, pts, color=INK2, lw=1.5, dash=False):
    for i in range(len(pts) - 1):
        link(slide, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
             color=color, lw=lw, dash=dash, arrow=(i == len(pts) - 2))


def step(slide, x, y, w, no, title, sub, fill=PAPER, line=RED, h=0.80):
    rect(slide, x, y, w, h, fill=fill, line=line, radius=0.08, lw=1.3)
    text(slide, x + 0.10, y + 0.07, 0.34, 0.26, no, size=11, bold=True, color=RED)
    text(slide, x + 0.44, y + 0.07, w - 0.52, 0.28, title, size=12.5, bold=True, color=INK)
    text(slide, x + 0.44, y + 0.40, w - 0.52, 0.34, sub, size=9.8, color=INK3, line=1.15)


def build():
    import os
    if not os.path.exists(BACKUP):
        shutil.copyfile(TARGET, BACKUP)
    prs = Presentation(TARGET)
    slide = prs.slides[19]
    head = " ".join(s.text_frame.text for s in slide.shapes if s.has_text_frame)
    assert '泳道图' in head, '第 20 页不是泳道图：' + head[:60]

    removed = 0
    for s in list(slide.shapes):
        if s.top is not None and s.top >= Inches(1.60):
            s._element.getparent().remove(s._element)
            removed += 1
    print('removed:', removed)

    # ---- 泳道底 ----
    lanes = [('玩家\n操作', 1.70, 1.36, RED),
             ('系统\nui + main', 3.06, 1.36, INK2),
             ('规则\nengine + rhythm', 4.42, 2.06, RED_D)]
    for name, y, h, color in lanes:
        rect(slide, 0.70, y, 11.95, h, fill=RED_SOFT if color is not INK2 else CARD, line=BORDER, radius=0.01)
        rect(slide, 0.70, y, 1.00, h, fill=color, line=None, radius=0.01)
        text(slide, 0.72, y + h / 2 - 0.34, 0.96, 0.68, name, size=10.5, bold=True, color=PAPER,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line=1.15)

    # ---- 泳道 1：玩家 ----
    step(slide, 1.86, 1.96, 1.95, '①', '选地点', '地图图钉 · 双校区')
    step(slide, 4.00, 1.96, 1.95, '②', '点行动卡', '7 种行动')
    text(slide, 6.20, 2.10, 3.60, 0.62,
         'AP 用完 → 点「进入下一周」\n（或 4 个行动点耗尽后自动）',
         size=10, color=INK2, line=1.35)

    # ---- 泳道 2：系统 ----
    step(slide, 4.00, 3.30, 1.95, '③', 'onAction', 'main 编排')
    step(slide, 6.14, 3.30, 2.05, '④', 'doAction 校验', 'AP / 健康 / 负债')
    step(slide, 8.42, 3.30, 2.00, '⑤', '结算 + 渲染', 'effects + ViewModel')
    # 判定菱形
    dm = slide.shapes.add_shape(MSO_SHAPE.DIAMOND, Inches(10.62), Inches(3.24), Inches(1.80), Inches(0.92))
    dm.fill.solid()
    dm.fill.fore_color.rgb = RGBColor(0xFF, 0xFB, 0xEA)
    dm.line.color.rgb = GOLD
    dm.line.width = Pt(1.3)
    dm.shadow.inherit = False
    tf = dm.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = 'AP > 0 ?'
    set_run(r, size=11, bold=True, color=INK2)

    # ---- 泳道 3：规则 ----
    step(slide, 1.86, 4.70, 1.86, '⑥', 'advance()', '回合 +1', fill=RED_SOFT)
    step(slide, 3.96, 4.70, 2.10, '⑦', 'rhythm 六步', '吃饭/开销/荒废/社交', fill=RED_SOFT)
    step(slide, 6.30, 4.70, 1.96, '⑧', '事件判定', '固定 > 剧情 > 随机', fill=RED_SOFT)
    step(slide, 8.50, 4.70, 1.96, '⑨', '成绩结算', '仅考试周（8 门课）', fill=PAPER)
    step(slide, 8.50, 5.66, 1.96, '⑩', 'saveGame', '存档 + route')
    step(slide, 5.90, 5.66, 1.96, '⑪', 'render 回地图', '下一回合从 ① 开始')

    # ---- 连线：泳道内 ----
    link(slide, 3.83, 2.36, 3.98, 2.36)                  # ①→②
    link(slide, 5.40, 2.78, 5.40, 3.28)                  # ②→③
    text(slide, 5.48, 2.86, 1.2, 0.22, '点击', size=9.5, color=INK3)
    link(slide, 5.97, 3.70, 6.12, 3.70)                  # ③→④
    link(slide, 8.21, 3.70, 8.40, 3.70)                  # ④→⑤
    link(slide, 10.44, 3.70, 10.60, 3.70)                # ⑤→◇
    link(slide, 3.74, 5.10, 3.94, 5.10)                  # ⑥→⑦
    link(slide, 6.08, 5.10, 6.28, 5.10)                  # ⑦→⑧
    link(slide, 8.28, 5.10, 8.48, 5.10)                  # ⑧→⑨
    link(slide, 9.48, 5.52, 9.48, 5.64)                  # ⑨→⑩
    link(slide, 8.48, 6.06, 7.88, 6.06)                  # ⑩→⑪（向左）

    # ---- 是：回到 ② ----
    poly(slide, [(11.52, 3.24), (11.52, 2.92), (5.60, 2.92), (5.60, 2.80)], color=RED, lw=1.7)
    text(slide, 7.30, 2.66, 3.4, 0.22, '是：还能行动 → 回到 ②', size=9.5, bold=True, color=RED)

    # ---- 否：进入规则泳道 ⑥ ----
    poly(slide, [(11.52, 4.16), (11.52, 4.30), (2.79, 4.30), (2.79, 4.68)], color=RED, lw=1.7)
    text(slide, 6.10, 4.38, 4.8, 0.20, '否：AP 耗尽 → 进入下周结算 ⑥', size=9.5, bold=True, color=RED)

    # ---- 图例与说明 ----
    link(slide, 0.70, 6.62, 1.10, 6.62, color=RED, lw=1.7)
    text(slide, 1.16, 6.52, 2.4, 0.22, '同回合内流程', size=9.5, color=INK2)
    rect(slide, 3.30, 6.52, 0.30, 0.20, fill=RGBColor(0xFF, 0xFB, 0xEA), line=GOLD, radius=0.05, lw=1.0)
    text(slide, 3.66, 6.52, 2.6, 0.22, '判定（唯一分支）', size=9.5, color=INK2)
    text(slide, 6.10, 6.52, 6.6, 0.22,
         'AP 是否耗尽决定“继续行动 / 进入下周”；考试周只决定“要不要出成绩”',
         size=9.5, color=INK3)

    slide.notes_slide.notes_text_frame.text = (
        '泳道图：玩家点两次（选地点、点行动卡），系统校验与结算；唯一分支是 AP 是否耗尽——'
        '还有行动就回到②，否则进入下周结算；考试周只决定要不要出成绩。')

    try:
        prs.save(TARGET)
        print('saved in place')
    except PermissionError:
        alt = TARGET.replace('.pptx', '_lanefix.pptx')
        prs.save(alt)
        print('目标被占用，已另存:', alt)


if __name__ == '__main__':
    build()
