# -*- coding: utf-8 -*-
import glob, io, json
from pptx import Presentation
p = glob.glob(r"D:\My_projects\SCUSim\docs\答辩\*.pptx")[0]
prs = Presentation(p)
out = []
for i, s in enumerate(prs.slides, 1):
    blocks = []
    for sh in s.shapes:
        kind = sh.shape_type
        if sh.has_text_frame and sh.text_frame.text.strip():
            txt = sh.text_frame.text.strip()
            blocks.append(txt)
        elif getattr(sh, "has_table", False) and sh.has_table:
            rows = []
            for r in sh.table.rows:
                rows.append(" | ".join(c.text.strip().replace("\n", " / ") for c in r.cells))
            blocks.append("[表格]\n" + "\n".join(rows))
    note = s.notes_slide.notes_text_frame.text.strip() if s.has_notes_slide else ""
    out.append({"page": i, "blocks": blocks, "notes": note})
io.open(r"D:\My_projects\SCUSim\docs\答辩\_extract.json", "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
print("slides:", len(out))
