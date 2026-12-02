# -*- coding: utf-8 -*-
"""校验生成的测试文档：包完整性、表格结构、文字是否真的写进去了。"""
import glob
import io
import json
import re
import sys
import zipfile
from xml.etree import ElementTree as ET

from docx import Document

sys.path.insert(0, r"D:\My_projects\SCUSim\docs\测试\_src")
import build_doc as B

DOC = glob.glob(r"D:\My_projects\SCUSim\docs\测试\*.docx")[0]
out = []


def say(line):
    out.append(line)
    print(line)


# 1) 包完整性
with zipfile.ZipFile(DOC) as z:
    bad = z.testzip()
    say("ZIP 完整性: " + ("OK" if bad is None else "损坏: " + bad))
    parts = [n for n in z.namelist() if n.endswith('.xml') or n.endswith('.rels')]
    failed = []
    for name in parts:
        try:
            ET.fromstring(z.read(name))
        except Exception as e:  # noqa
            failed.append(name + ': ' + str(e))
    say("XML 部件解析: %d 个部件，%s" % (len(parts), "全部通过" if not failed else "失败 " + "; ".join(failed)))

d = Document(DOC)
case_tables = [t for t in d.tables if len(t.rows) == 7 and len(t.columns) == 4]
appendix = [t for t in d.tables if len(t.rows) == 8]
say("用例表数量: %d（应为 %d）" % (len(case_tables), sum(len(c[1]) for c in B.MODULES)))
say("附录表数量: %d" % len(appendix))

full_text = "\n".join(p.text for p in d.paragraphs)
for t in d.tables:
    for row in t.rows:
        for cell in row.cells:
            full_text += "\n" + cell.text

# 2) 用例标识与内容
missing = []
for mod_title, cases in B.MODULES:
    for cid, name, desc, env, steps, expects, note in cases:
        tid = "SCU_TEST" + cid
        if full_text.count(tid) < 1:
            missing.append(tid)
        if name not in full_text:
            missing.append('标题:' + name)
        for s in B.number_lines(expects):
            if s not in full_text:
                missing.append('期望:' + s[:16])
say("用例标识 / 标题 / 期望输出抽查: " + ("全部存在" if not missing else "缺失 " + ", ".join(missing[:8])))

# 3) 空单元格检查（数据行）
empties = 0
for t in case_tables:
    for ci in range(4):
        if not t.rows[4].cells[ci].text.strip():
            empties += 1
say("数据行空单元格: %d（应为 0）" % empties)

# 4) 版式参数
sec = d.sections[0]
say("页面: %.1f x %.1f cm，页边距 %.1f/%.1f/%.1f/%.1f cm" % (
    sec.page_width.cm, sec.page_height.cm,
    sec.left_margin.cm, sec.right_margin.cm, sec.top_margin.cm, sec.bottom_margin.cm))

# 5) 关键文字
for key in ["文档编号：SCU-JS-001", "川大校园模拟器项目系统测试用例及记录表",
            "用例唯一标识", "用例描述（功能描述）", "环境描述", "实例编号",
            "操作步骤", "期望输出", "测试记录", "与期望相符",
            "测试人员：4小组", "测试时间：26.12.1", "附录 缺陷记录"]:
    if key not in full_text:
        say("缺少关键文字: " + key)
say("关键文字检查: 完成")

io.open(r"D:\My_projects\SCUSim\docs\测试\_src\validate.txt", 'w', encoding='utf-8').write("\n".join(out))
