# -*- coding: utf-8 -*-
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
import io, json

src = r"D:\My_projects\SCUSim\docs\测试\_src\ref.docx"
out = r"D:\My_projects\SCUSim\docs\测试\_src\ref_dump.md"
d = Document(src)

def iter_block(doc):
    body = doc.element.body
    for child in body.iterchildren():
        tag = child.tag.split('}')[-1]
        if tag == 'p':
            yield Paragraph(child, doc)
        elif tag == 'tbl':
            yield Table(child, doc)

lines = []
lines.append(f"# 参考文档结构\n段落 {len(d.paragraphs)} / 表格 {len(d.tables)} / 节 {len(d.sections)}\n")
ti = 0
for blk in iter_block(d):
    if isinstance(blk, Paragraph):
        t = blk.text.strip()
        if t:
            lines.append(f"P<{blk.style.name}> {t}")
    else:
        ti += 1
        lines.append(f"\n## 表 {ti}  ({len(blk.rows)} 行 x {len(blk.columns)} 列)")
        for ri, row in enumerate(blk.rows):
            cells, seen = [], set()
            for c in row.cells:
                key = id(c._tc)
                if key in seen: continue
                seen.add(key)
                cells.append(c.text.replace('\n', ' / ').strip())
            lines.append(f"R{ri}: " + " | ".join(cells))
        lines.append("")
io.open(out, 'w', encoding='utf-8').write("\n".join(lines))
print("written", out, len(lines), "lines")
