# -*- coding: utf-8 -*-
import io
p = r"D:\My_projects\SCUSim\src\ui\ui.js"
s = io.open(p, encoding="utf-8").read().split("\n")
i = next(k for k, l in enumerate(s) if "weeklyWarn" in l)
out = ["%4d| %s" % (k + 1, s[k]) for k in range(max(0, i - 12), i + 22)]
io.open(r"D:\My_projects\SCUSim\docs\_warn_block.txt", "w", encoding="utf-8").write("\n".join(out))
print("ok", i + 1)
