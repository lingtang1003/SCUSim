# -*- coding: utf-8 -*-
import io
s = io.open(r"D:\My_projects\SCUSim\src\core\rhythm.js", encoding="utf-8").read().split("\n")
i = next(k for k, l in enumerate(s) if "1) 这一周没吃饭" in l)
out = ["%4d| %s" % (k + 1, s[k]) for k in range(max(0, i - 4), i + 30)]
io.open(r"D:\My_projects\SCUSim\docs\_eat_block.txt", "w", encoding="utf-8").write("\n".join(out))
print("ok", i + 1)
