# -*- coding: utf-8 -*-
"""改 PPT 用的小工具库（供 sync 脚本共用）。"""
import shutil
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
from lxml import etree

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
BLUE = RGBColor(0x1F, 0x4E, 0x79)
GREEN = RGBColor(0x2F, 0x4A, 0x28)
FONT = "微软雅黑"
FONT_EN = "Segoe UI"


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


def set_tf(tf, text, size=None, bold=None, color=None, align=None, font=None, line=None):
    """清空并写入文本，保留原有首段格式（若未指定 size/color）。"""
    ref = None
    for p in tf.paragraphs:
        for r in p.runs:
            ref = r
            break
        if ref is not None:
            break
    size = size if size is not None else (ref.font.size if ref is not None else None)
    bold = bold if bold is not None else (ref.font.bold if ref is not None else None)
    color = color if color is not None else (ref.font.color.rgb if ref is not None and ref.font.color and ref.font.color.type is not None else None)
    font = font or (ref.font.name if ref is not None else FONT)
    # 清空
    for p in list(tf.paragraphs)[1:]:
        p._p.getparent().remove(p._p)
    p0 = tf.paragraphs[0]
    for r in list(p0.runs):
        r._r.getparent().remove(r._r)
    lines = str(text).split('\n')
    for i, line_s in enumerate(lines):
        p = p0 if i == 0 else tf.add_paragraph()
        if align is not None:
            p.alignment = align
        if line is not None:
            p.line_spacing = line
        r = p.add_run()
        r.text = line_s
        set_run_font(r, size=(size.pt if hasattr(size, 'pt') else size), bold=bold, color=color, font=font)


def iter_text_frames(shape):
    if shape.has_text_frame:
        yield shape.text_frame
    if getattr(shape, "has_table", False) and shape.has_table:
        for row in shape.table.rows:
            for cell in row.cells:
                yield cell.text_frame


def replace_in_slide(slide, pairs, log=None):
    """pairs: [(old, new)]；先整段精确匹配，再 run 级子串替换。"""
    done = set()
    for shape in slide.shapes:
        for tf in iter_text_frames(shape):
            whole = tf.text.strip()
            for old, new in pairs:
                if whole == old and old not in done:
                    set_tf(tf, new)
                    done.add(old)
                    if log is not None:
                        log.append((old, new))
                    break
    for shape in slide.shapes:
        for tf in iter_text_frames(shape):
            for p in tf.paragraphs:
                for r in p.runs:
                    for old, new in pairs:
                        if old in r.text:
                            r.text = r.text.replace(old, new)
                            if log is not None:
                                log.append((old, new))


def clear_content(slide, y_min=1.60):
    removed = 0
    for s in list(slide.shapes):
        if s.top is not None and s.top >= Inches(y_min):
            s._element.getparent().remove(s._element)
            removed += 1
    return removed


def text(slide, x, y, w, h, s, size=12, bold=False, color=INK, align=PP_ALIGN.LEFT,
         font=FONT, anchor=MSO_ANCHOR.TOP, line=1.18):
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
        set_run_font(r, size=size, bold=bold, color=color, font=font)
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


def add_table(slide, x, y, w, rows, ratios, size=11.5, head=12, row_h=0.42, max_h=4.6):
    import math
    widths = [w * r / sum(ratios) for r in ratios]
    heights = []
    for ri, row in enumerate(rows):
        lines = 1
        for ci, cell in enumerate(row):
            cpl = max(4.0, widths[ci] * (62.0 / (head if ri == 0 else size)))
            lines = max(lines, max(1, math.ceil(len(str(cell)) / cpl)))
        heights.append(max(row_h, lines * ((size if ri else head) * 1.45 / 72.0) + 0.12))
    total = sum(heights)
    if total > max_h:
        heights = [h * max_h / total for h in heights]
        total = max_h
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(total))
    tb = shape.table
    for ci, cw in enumerate(widths):
        tb.columns[ci].width = Inches(cw)
    for ri, row in enumerate(rows):
        tb.rows[ri].height = Inches(heights[ri])
        for ci, val in enumerate(row):
            cell = tb.cell(ri, ci)
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.line_spacing = 1.05
            r = p.add_run()
            r.text = str(val)
            set_run_font(r, size=head if ri == 0 else size, bold=(ri == 0),
                         color=PAPER if ri == 0 else INK2)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RED if ri == 0 else (CARD if ri % 2 == 0 else PAPER)
    return total


def backup(path, backup_path):
    import os
    if not os.path.exists(backup_path):
        shutil.copyfile(path, backup_path)
        print('backup ->', backup_path)
