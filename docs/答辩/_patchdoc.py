import io
p = r"D:\My_projects\SCUSim\docs\答辩\build_doc.py"
s = io.open(p, encoding="utf-8").read()

old = """def add_table(doc, rows, widths, font=9.0, head_font=9.0, first_col_bold=False):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = 'Table Grid'
    t.autofit = False"""
new = """def _no_split(t):
    \"\"\"行不跨页 + 表头在新页重复。\"\"\"
    from docx.oxml import OxmlElement as OE
    for ri, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OE('w:cantSplit'))
        if ri == 0:
            trPr.append(OE('w:tblHeader'))


def add_table(doc, rows, widths, font=9.0, head_font=9.0, first_col_bold=False):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = 'Table Grid'
    t.autofit = False
    _no_split(t)"""
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("patched")
