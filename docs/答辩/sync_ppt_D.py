# -*- coding: utf-8 -*-
"""第四批：修排版（P09 底条、P22 笔误、P26 部署卡、P29 完成度溢出、P32 里程碑标题）。"""
import sys
from pptx import Presentation
from pptx.util import Inches, Pt

sys.path.insert(0, r"D:\My_projects\SCUSim\docs\答辩")
from _pptlib import text, set_tf, INK2, RED, INK3

TARGET = r"D:\My_projects\SCUSim\docs\答辩\SCUSim_小组汇报_v2.pptx"


def fix_p09(prs):
    s = prs.slides[8]
    # 加高底部深色条并缩小字号重写
    bars = [sh for sh in s.shapes if sh.top is not None and sh.top > Inches(6.0) and sh.width > Inches(10)]
    for b in bars:
        b.height = Inches(0.86)
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().startswith('CSCI-5 → CSCI-6'):
            sh.width = Inches(9.9)
            sh.height = Inches(0.74)
            sh.left = Inches(2.55)
            sh.top = Inches(6.30)
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(8.6)


def fix_p22(prs):
    s = prs.slides[21]
    for sh in s.shapes:
        if sh.has_text_frame and 'SRS-SRS' in sh.text_frame.text:
            set_tf(sh.text_frame, '剧情线状态机（每条线一份，SRS 8.2）', size=12, bold=True, color=RED)


def fix_p26(prs):
    s = prs.slides[25]
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().startswith('Cloudflare Pages'):
            set_tf(sh.text_frame,
                   'Cloudflare Pages:\nhttps://scusim.pages.dev/\n本地：npm run dev\n→ 127.0.0.1:5173', size=9.4, color=INK2)


def fix_p29(prs):
    s = prs.slides[28]
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().startswith('· 40 回合完整闭环'):
            tf = sh.text_frame
            sh.height = Inches(3.30)
            for p in tf.paragraphs:
                p.line_spacing = 1.30
                for r in p.runs:
                    r.font.size = Pt(8.8)


def fix_p32(prs):
    s = prs.slides[31]
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().startswith('里程碑（W0–W5）'):
            sh.top = Inches(4.38)


def main():
    prs = Presentation(TARGET)
    fix_p09(prs)
    fix_p22(prs)
    fix_p26(prs)
    fix_p29(prs)
    fix_p32(prs)
    prs.save(TARGET)
    print('saved D')


if __name__ == '__main__':
    main()
