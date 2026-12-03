# -*- coding: utf-8 -*-
"""
只替换 docs/答辩/SCUSim_小组汇报_v2.pptx 第 16 页（ER 图）的内容，
其它页（含用户填的姓名、删掉的段落）原样保留。
"""
import io
import shutil

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
from lxml import etree

TARGET = r"D:\My_projects\SCUSim\docs\答辩\SCUSim_小组汇报_v2.pptx"
BACKUP = r"D:\My_projects\SCUSim\docs\答辩\_v2_backup_before_ER.pptx"

RED = RGBColor(0xB3, 0x12, 0x1A)
RED_SOFT = RGBColor(0xFC, 0xF3, 0xF2)
RED_LINE = RGBColor(0xE2, 0xB8, 0xB4)
INK = RGBColor(0x1A, 0x14, 0x14)
INK2 = RGBColor(0x4A, 0x40, 0x3C)
INK3 = RGBColor(0x7A, 0x6E, 0x68)
PAPER = RGBColor(0xFF, 0xFF, 0xFF)
CARD = RGBColor(0xF8, 0xF4, 0xF2)
BORDER = RGBColor(0xE9, 0xDF, 0xD9)
BLUE = RGBColor(0x1F, 0x4E, 0x79)
FONT = "微软雅黑"
FONT_EN = "Segoe UI"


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
         font=FONT, anchor=MSO_ANCHOR.TOP, line=1.2):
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
        set_run(r, size=size, bold=bold, color=color, font=font)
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


def link(slide, x1, y1, x2, y2, color=INK2, lw=1.6, dash=False, arrow=False):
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


def solve_or_copy():
    import os
    if not os.path.exists(BACKUP):
        shutil.copyfile(TARGET, BACKUP)
    prs = Presentation(BACKUP)
    slide = prs.slides[15]
    # 确认是 ER 页
    title = " ".join(sh.text_frame.text for sh in slide.shapes if sh.has_text_frame)
    assert '实体关系图' in title, '第 16 页不是 ER 页：' + title[:80]

    # 副标题改成与新图一致
    for sh in slide.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().startswith('存档是'):
            sh.text_frame.paragraphs[0].runs[0].text = '三层结构：存档（根）→ 子实体（1 : N）→ 配置表（外键引用，只读）'

    # 删掉内容区（top >= 1.60in）的形状，保留页眉与页脚
    removed = 0
    for sh in list(slide.shapes):
        top = sh.top if sh.top is not None else 0
        if top >= Inches(1.60):
            sh._element.getparent().remove(sh._element)
            removed += 1
    print('removed shapes:', removed)

    # ---------------- 三层 ER ----------------
    def crow(x, y, color=RED):
        for dy in (-0.10, 0.0, 0.10):
            link(slide, x, y, x - 0.13, y + dy, color=color, lw=1.3)

    def entity(x, y, w, h, name, rows, fill=PAPER, head_fill=CARD):
        rect(slide, x, y, w, h, fill=fill, line=RED, radius=0.03, lw=1.4)
        rect(slide, x, y, w, 0.34, fill=head_fill, line=None, radius=0.03)
        text(slide, x + 0.10, y + 0.05, w - 0.20, 0.26, name, size=12.5, bold=True, color=INK, align=PP_ALIGN.CENTER)
        link(slide, x, y + 0.34, x + w, y + 0.34, color=RED, lw=1.2)
        for k, r in enumerate(rows):
            text(slide, x + 0.12, y + 0.40 + k * 0.19, w - 0.24, 0.19, r, size=9.5, color=INK2, font=FONT_EN)

    # 三层标签
    text(slide, 0.95, 1.60, 3.4, 0.22, '① 存档（根 · 一局一份）', size=11, bold=True, color=RED)
    text(slide, 4.32, 1.60, 3.4, 0.22, '② 子实体（1 : N / 0..1）', size=11, bold=True, color=RED)
    text(slide, 8.05, 1.60, 4.4, 0.22, '③ 配置表（只读 · 外键引用）', size=11, bold=True, color=RED)

    # ① 根
    entity(0.95, 2.97, 2.45, 1.26, '存档 GameState',
           ['PK  turn · actionPoints', 'seed · rngState', 'endingId · log[]'],
           fill=RED_SOFT, head_fill=RED_SOFT)
    text(slide, 0.95, 4.38, 2.45, 0.52, '一局 = 40 回合\n每回合 4 个行动点', size=10, color=INK3, line=1.3)

    # 主干 + 分支
    link(slide, 3.42, 3.60, 3.74, 3.60, color=RED, lw=2.0)
    link(slide, 3.74, 2.24, 3.74, 6.24, color=RED, lw=2.0)
    text(slide, 3.44, 3.30, 0.26, 0.24, '1', size=10.5, bold=True, color=RED)
    kids = [
        ('玩家 player', ['PK  name · gender', 'FK  collegeId · tags[3]'], '1', 2.24, False),
        ('学业档案 academics', ['semesters[] · gpa', 'thesis · failedCourses'], '1', 3.24, False),
        ('角色关系 relations', ['PK  charId → 角色', 'affinity · stage · met'], 'N', 4.24, True),
        ('剧情线 storylines', ['PK  lineId → 剧情', 'step · status'], 'N', 5.24, True),
        ('待结算事件 pendingEvent', ['FK  eventId → 事件', 'options[] · resolved'], '0..1', 6.24, False),
    ]
    for name, rows, card, cy, many in kids:
        entity(4.32, cy - 0.42, 2.80, 0.84, name, rows)
        link(slide, 3.74, cy, 4.28, cy, color=RED, lw=1.6)
        if many:
            crow(4.30, cy)
        text(slide, 3.86, cy - 0.24, 0.40, 0.22, card, size=10.5, bold=True, color=RED, align=PP_ALIGN.CENTER)

    # 外键总线
    for cy in (2.24, 3.24, 4.24, 5.24, 6.24):
        link(slide, 7.14, cy, 7.38, cy, color=INK3, lw=1.1, dash=True)
    link(slide, 7.38, 2.24, 7.38, 6.24, color=INK3, lw=1.1, dash=True)
    link(slide, 7.38, 4.24, 8.02, 4.24, color=INK3, lw=1.3, dash=True, arrow=True)
    text(slide, 7.44, 3.96, 0.56, 0.22, 'FK', size=10, bold=True, color=INK3)

    # ③ 配置面板
    rect(slide, 8.05, 1.84, 4.55, 3.94, fill=CARD, line=RED, radius=0.04)
    text(slide, 8.25, 1.94, 4.2, 0.28, 'config/*.json（10 份 · 13,593 行）', size=12.5, bold=True, color=INK)
    link(slide, 8.25, 2.30, 12.40, 2.30, color=RED_LINE, lw=1.0)
    cfg = [('events.json', '241 条事件（4 固定 + 237 随机）'),
           ('courses.json', '212 门课（8 学期 · 公共 + 专业）'),
           ('characters.json', '6 角色 · 12 条剧情线'),
           ('colleges.json', '8 个学院 · 事件偏置'),
           ('tags.json', '12 个性格标签 · 权重修正'),
           ('endings.json', '19 个结局 · 判定条件')]
    for k, (fname, desc) in enumerate(cfg):
        y = 2.42 + k * 0.54
        text(slide, 8.25, y, 1.60, 0.26, fname, size=10.2, bold=True, color=BLUE, font=FONT_EN)
        text(slide, 9.95, y, 2.55, 0.26, desc, size=10, color=INK2)
    text(slide, 8.25, 5.56, 4.2, 0.22, '— 只读；存档只存 id，改配置不改存档 —', size=9.8, color=INK3, align=PP_ALIGN.CENTER)

    # 图例 + 脚注
    rect(slide, 0.95, 6.86, 0.34, 0.20, fill=RED_SOFT, line=RED, radius=0.05, lw=1.0)
    text(slide, 1.36, 6.86, 0.8, 0.20, '实体', size=10, color=INK2)
    text(slide, 2.06, 6.84, 0.24, 0.22, '1', size=10.5, bold=True, color=RED)
    text(slide, 2.28, 6.86, 0.24, 0.20, '/', size=10, color=INK3)
    text(slide, 2.40, 6.84, 0.28, 0.22, 'N', size=10.5, bold=True, color=RED)
    text(slide, 2.72, 6.86, 0.8, 0.20, '基数', size=10, color=INK2)
    link(slide, 3.30, 6.96, 3.66, 6.96, color=INK3, lw=1.1, dash=True)
    text(slide, 3.72, 6.86, 1.5, 0.20, '外键引用', size=10, color=INK2)
    text(slide, 5.30, 6.86, 6.2, 0.20, 'PK 主键 · FK 外键 · 图鉴与 .scusim 是存档的序列化产物（不在 ER 内）',
         size=9.5, color=INK3)

    # 备注同步更新
    slide.notes_slide.notes_text_frame.text = (
        'ER 图分三层：存档是根（一局一份）；玩家 / 学业档案 / 角色关系 / 剧情线 / 待结算事件是子实体（1:N 或 0..1）；'
        '右侧是只读配置表，通过外键 id 引用。图鉴与 .scusim 是序列化产物，不画进 ER。')

    try:
        prs.save(TARGET)
        print('saved in place:', TARGET)
    except PermissionError:
        alt = TARGET.replace('.pptx', '_ERfix.pptx')
        prs.save(alt)
        print('目标被占用，已另存:', alt)


if __name__ == '__main__':
    solve_or_copy()
