# -*- coding: utf-8 -*-
import glob, io
from docx import Document
p = glob.glob(r"D:\My_projects\SCUSim\docs\答辩\SCUSim_答辩PPT_文字设计框架与内容.docx")[0]
d = Document(p)
txt = "\n".join(x.text for x in d.paragraphs)
for t in d.tables:
    for r in t.rows:
        for c in r.cells:
            txt += "\n" + c.text
checks = ["文档编号：SCU-JS-002", "一、设计框架", "二、逐页内容（25 页）", "三、讲稿时间轴", "四、需要替换的占位", "五、数据口径",
          "P01", "P13", "P25", "架构红线", "依赖红线", "439", "13,593", "W0 契约冻结"]
missing = [c for c in checks if c not in txt]
print("段落数:", len(d.paragraphs), "表格数:", len(d.tables))
print("H2 小标题数:", sum(1 for x in d.paragraphs if x.style.name == 'Heading 2'))
print("P0x 页标题:", sum(1 for x in d.paragraphs if x.style.name == 'Heading 2' and x.text.startswith('P')))
print("缺失关键串:", missing if missing else "无")
