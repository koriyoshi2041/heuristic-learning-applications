"""Compile the exported functions and verify kernel witness outputs bit for bit."""

from pathlib import Path
import json, csv, subprocess, tempfile

root = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
    s = '#include "exp2_short.hpp"\n#include <cassert>\n#include <cmath>\nint main(){\n'
    n = 0
    for row in csv.DictReader(open(root / "machine/witness.csv")):
        name = row["program"]
        if not name.startswith(("ref", "rounded")):
            continue
        s += f"assert(short_exp2::{name}({row['x_hex']}) == {row['y_hex']});\n"
        n += 1
    for name in ["ref10", "balanced10", "rounded10"]:
        s += f"assert(short_exp2::{name}(0) == short_exp2::{name}(0x1p-1074));\n"
    for row in csv.DictReader(open(root / "stress.csv")):
        if row["program"] != "3-0.82":
            continue
        from mpmath import mp

        mp.dps = 65
        for j in ("rel", "abs"):
            x = float(row["x_" + j])
            a, b, d, f, g = json.loads((root / "sweep.json").read_text())["3-0.82"]
            t = x + a / x
            z = g + f / (d + (t + b / t))
            for _ in range(3):
                z *= z
            truth = mp.power(2, x)
            err = abs(z - truth) / (truth if j == "rel" else 1)
            assert abs(err / float(row[j]) - 1) < 1e-12
            s += f"assert(short_exp2::balanced10({x.hex()}) == {z.hex()});\n"
            n += 1
    s += "}\n"
    dest = Path(tmp) / "program"
    subprocess.run(
        [
            "c++",
            "-O2",
            "-std=c++17",
            "-fno-fast-math",
            "-ffp-contract=off",
            "-I",
            str(root),
            "-x",
            "c++",
            "-",
            "-o",
            str(dest),
        ],
        input=s,
        text=True,
        check=True,
    )
    subprocess.run([dest], check=True, cwd=tmp)
    print("Header checks:", n)
