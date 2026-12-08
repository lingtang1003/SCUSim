# -*- coding: utf-8 -*-
"""按最新测试文档（SCUSim-JS-0004 / 36 用例 / 29 条缺陷 / 439 项断言）修正 PPT。"""
import sys
from pptx import Presentation
from pptx.util import Inches, Pt

sys.path.insert(0, r"D:\My_projects\SCUSim\docs\答辩")
from _pptlib import (RED, RED_SOFT, INK, INK2, INK3, PAPER, CARD, BORDER, GOLD, GREEN,
                     text, rect, add_table, clear_content, set_tf, replace_in_slide)

TARGET = r"D:\My_projects\SCUSim\docs\答辩\SCUSim_小组汇报_v2.pptx"

GLOBAL = [
    ("413 条自动化断言（17 套件）", "439 项自动化断言（16 套件 + 冒烟）"),
    ("413 条自动化断言全绿", "439 项自动化断言全绿"),
    ("413 条断言全绿", "439 项断言全绿"),
    ("17 套回归（413 断言）+ 5 套单测", "16 套件 + 冒烟（439 项断言）+ 5 套单测"),
    ("17 套回归 + 5 套单测", "16 套件 + 冒烟 + 5 套单测"),
    ("17 套件（413 条断言）", "16 套件 + 冒烟（439 项断言）"),
    ("17 套件 413 断言", "16 套件 + 冒烟 439 项断言"),
    ("17 套件 413 断言", "16 套件 + 冒烟 439 项断言"),
    ("413 条断言", "439 项断言"),
    ("413", "439"),
    ("SCU-JS-001", "SCUSim-JS-0004"),
    ("《SCU-JS-001》", "《SCUSim-JS-0004》"),
]


def p30(prs):
    s = prs.slides[29]
    set_tf(s.shapes[4].text_frame,
           '覆盖 SRS 9 部分 28 条需求；测试文档《SCUSim-JS-0004》8 模块 36 条用例')
    for sh in s.shapes:
        if sh.has_text_frame and 'npm test' in sh.text_frame.text:
            set_tf(sh.text_frame,
                   'npm test → 16 套件 + 冒烟（439 项断言）\nnode tests/unit/*.mjs → 5 套单测（含 b-events 52 项）\nCI 与 PR 预览联动，红灯不合入')


def p31(prs):
    s = prs.slides[30]
    set_tf(s.shapes[4].text_frame, '439 项断言全绿；测试过程共记录 29 条缺陷（28 条修复 / 1 条认定设计内）')
    # KPI 四连：439 / 36 / 29 / 0
    kv = [(8, '439', 9, '自动化断言（16 套件 + 冒烟）'),
          (10, '36', 11, '用例 / 8 模块'),
          (12, '29', 13, '缺陷记录（28 修复 / 1 设计内）'),
          (14, '0', 15, '遗留 P0')]
    for vi, v, li, l in kv:
        set_tf(s.shapes[vi].text_frame, v)
        set_tf(s.shapes[li].text_frame, l)
    clear_content(s, y_min=2.55)
    rows = [
        ['缺陷', '现象', '根因', '回归 / 结论'],
        ['D-03', '创建页输入姓名，打几个字母后打不进字', '输入法组合期回写 value', 'verify_creation 6 项'],
        ['D-09', '新剧情文本字形与原文不同，一屏两种字体', '字体子集只收录 1512 字', 'nm run fonts:check 无缺字'],
        ['D-11', '各学院专业课没进游戏，期末只考公共课', '只维护公共课表，未按学院×学期录入', 'verify_courses 19 项'],
        ['D-20', '铃声/烟花一响近 30 秒，与 BGM 叠成一片', '音效素材本身 29 秒', '换 0.75s / 0.95s'],
        ['D-21', '食堂显示图书馆大厅、体育馆出现跑道', '场景池复用同一批背景键', 'verify_locations 21 项'],
        ['D-24', '第 13 回合就刷出秋招宣讲会', 'ev_r79 termRange 为 [5,14]', 'b-events 52 项'],
        ['D-25', '表白段落在第 3 回合即可触发', '74 条剧情事件与剧情线窗口不一致', 'verify_characters 63 项'],
    ]
    add_table(s, 0.85, 2.64, 12.0, rows, [0.9, 4.2, 4.1, 2.8], size=9.8, head=10.4, row_h=0.40, max_h=3.40)
    text(s, 0.85, 6.24, 12.0, 0.30,
         '29 条缺陷中 28 条已修复并有回归用例；D-29（健康被每周结算清零）核对为规则叠加的设计内行为，未改代码。',
         size=10.5, color=INK2)


def main():
    prs = Presentation(TARGET)
    log = []
    for s in prs.slides:
        replace_in_slide(s, GLOBAL, log)
    print('global:', len(log))
    p30(prs)
    p31(prs)
    prs.save(TARGET)
    print('saved')


if __name__ == '__main__':
    main()
