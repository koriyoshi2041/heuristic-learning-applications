"""Recheck the released measurements with Python 3, from this directory."""

import csv


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


import runpy

runpy.run_path("certificate.py", run_name="__main__")
s = {float(r["d"]): float(r["actual_100"]) for r in rows("sweep.csv")}
assert s[0.00919] > 1 > s[0.0092]
assert abs(s[0.01] - 0.47650669) < 1e-6
for r in rows("repeat.csv"):
    assert int(r["bits"][int(r["round"]) - 1]) == int(r["decoded"])
print("PASS  lenia-stability")
