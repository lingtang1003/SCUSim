import io
p = r"D:\My_projects\SCUSim\docs\答辩\build_doc.py"
s = io.open(p, encoding="utf-8").read()
old = """        add_table(doc, rows, [3.6, 12.8], font=8.6, head_font=8.8, first_col_bold=True)
        para(doc, '', size=4)"""
new = """        add_table(doc, rows, [3.6, 12.8], font=8.6, head_font=8.8, first_col_bold=True)"""
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("patched2")
