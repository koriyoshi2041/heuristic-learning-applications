"""Compile two independent seats from the unmodified Fortran participants."""

import re, pathlib, subprocess

p = pathlib.Path(".build/rules")
allfiles = {f.stem.lower(): f for f in p.glob("*.c")}
names = ["grasr"] + ["k" + str(x) + "r" for x in range(31, 94)]
out = [
    "#include <string.h>",
    '#include "f2c.h"',
    "typedef integer (*rule)(integer*,integer*,integer*,integer*,real*,integer*);",
]
for side in ["a", "b"]:
    for n in names:
        s = allfiles[n].read_text()
        s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
        s = s.replace('#include "f2c.h"', "")
        s = re.sub(r"\b(k\d\dr|grasr)_\b", side + r"_\1_", s)
        s = s.replace("c_b7", side + "_c_b7").replace("c_b8", side + "_c_b8")
        turn = re.search(r"integer \w+_\(integer \*\w+, integer \*(\w+)", s).group(1)
        # Start every match with a fresh block of zero-initialized variables.
        resets = []
        st = list(re.finditer(r"    static (?:integer|real|logical) ([^;]+);", s))
        for m in st:
            if "=" in m[1]:
                continue
            for v in m[1].split(","):
                var = v.strip().split("[")[0]
                assert var.isidentifier(), repr(var)
                resets.append(f"memset(&{var},0,sizeof({var}));")
        if resets:
            end = st[-1].end()
            s = s[:end] + f"\nif (*{turn}==1){{" + "".join(resets) + "}\n" + s[end:]
        out.append(s)
    out.append(
        f"rule {side}_table[]={{"
        + ",".join(f"{side}_{name}_" for name in names[1:])
        + "};"
    )
pathlib.Path(".build/bridge.c").write_text("\n".join(out))
subprocess.run(
    "clang -std=gnu99 -I.build/lib -O2 -fPIC -c .build/bridge.c -o .build/bridge.o".split(),
    check=True,
)
