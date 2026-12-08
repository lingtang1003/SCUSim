# -*- coding: utf-8 -*-
"""第五批：修 P31 KPI 与表格重叠、P26 套件数、P30 回归入口文案。"""
import sys
from pptx import Presentation
from pptx.util import Inches, Pt

sys.path.insert(0, r"D:\My_projects\SCUSim\docs\答辩")
from _pptlib import text, set_tf, clear_content, add_table, INK2, RED

TARGET = r"D:\My_projects\SCUSim\docs\答辩\SCUSim_小组汇报_v2.pptx"


def main():
    prs = Presentation(TARGET)

    # P26：代码规模里的套件数
    s26 = prs.slides[25]
    for sh in s26.shapes:
        if sh.has_text_frame and 'tests/*.mjs' in sh.text_frame.text:
            set_tf(sh.text_frame,
                   'src/*.js　7,844 行（17 个模块）\n'
                   'config/*.json　13,593 行（11 张）\n'
                   'css/style.css　4,956 行\n'
                   'tests/*.mjs　16 套件 + 冒烟 + 5 套单测', size=9.4, color=INK2)

    # P30：回归入口文案改短，避免换行溢出
    s30 = prs.slides[29]
    for sh in s30.shapes:
        if sh.has_text_frame and 'npm test' in sh.text_frame.text:
            set_tf(sh.text_frame,
                   'npm test → 16 套件 + 冒烟（439 项断言）\n'
                   '单测 5 套（含 b-events 52 项）\n'
                   'CI 与 PR 预览联动，红灯不合入', size=11.4, color=INK2)

    # P31：KPI 上移、表格下移、修 typo（按文本定位，避免索引漂移）
    s31 = prs.slides[30]
    kpi_num = {'439': None, '36': None, '29': None, '0': None}
    kpi_lab = {}
    for sh in s31.shapes:
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text.strip()
        if t in kpi_num and sh.top is not None and sh.top < Inches(2.6):
            kpi_num[t] = sh
        for key in ('自动化断言', '用例 / 8 模块', '缺陷记录', '遗留 P0'):
            if t.startswith(key):
                kpi_lab[key] = sh
    for t, sh in kpi_num.items():
        if sh is not None:
            sh.top = Inches(1.52)
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(42)
    for key, sh in kpi_lab.items():
        if sh is not None:
            sh.top = Inches(2.14)
            sh.left = Inches(0.85 + list(kpi_lab.keys()).index(key) * 3.05)
            sh.width = Inches(2.6)
            for p in sh.text_frame.paragraphs:
                p.alignment = 2  # CENTER
                for r in p.runs:
                    r.font.size = Pt(11)

    clear_content(s31, y_min=2.60)
    rows = [
        ['缺陷', '现象', '根因', '回归 / 结论'],
        ['D-03', '创建页输入姓名，打几个字母后打不进字', '输入法组合期回写 value', 'verify_creation 6 项'],
        ['D-09', '新剧情文本字形与原文不同，一屏两种字体', '字体子集只收录 1512 字', 'npm run fonts:check 无缺字'],
        ['D-11', '各学院专业课没进游戏，期末只考公共课', '只维护公共课表，未按学院 × 学期录入', 'verify_courses 19 项'],
        ['D-20', '铃声 / 烟花一响近 30 秒，与 BGM 叠成一片', '音效素材本身 29 秒', '换 0.75s / 0.95s'],
        ['D-21', '食堂显示图书馆大厅、体育馆出现跑道', '场景池复用同一批背景键', 'verify_locations 21 项'],
        ['D-24', '第 13 回合就刷出秋招宣讲会', 'ev_r79 termRange 为 [5,14]', 'b-events 52 项'],
        ['D-25', '表白段落在第 3 回合即可触发', '74 条剧情事件与剧情线窗口不一致', 'verify_characters 63 项'],
    ]
    add_table(s31, 0.85, 2.62, 12.0, rows, [0.9, 4.2, 4.1, 2.8], size=9.6, head=10.2, row_h=0.40, max_h=3.30)
    text(s31, 0.85, 6.18, 12.0, 0.30,
         '29 条缺陷中 28 条已修复并有回归用例；D-29（健康被每周结算清零）核对为规则叠加的设计内行为，未改代码。',
         size=10.2, color=INK2)

    prs.save(TARGET)
    print('saved F')


if __name__ == '__main__':
    main()
