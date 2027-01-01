"""Recheck the released measurements with Python 3, from this directory."""

import csv
from statistics import median


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


q = {
    (float(r["rest"]), float(r["run"])): float(r["distance"])
    for r in rows("surface_swap.csv")
    if r["hz"] == "180"
}
assert [
    round(q[k], 2) for k in [(0.09, 0.09), (0.9, 0.9), (0.21, 0.21), (0.2, 0.21)]
] == [5.75, 6.95, -0.09, 6.95]
for mode in ["min", "alternating"]:
    group = {}
    for r in rows("dense.csv"):
        if (
            r["hz"] == "180"
            and r["mode"] == mode
            and 0.09 < float(r["friction"]) < 0.90
        ):
            group.setdefault(r["seed"], []).append(float(r["distance"]))
    assert len(group) == 8 and all(len(z) == 80 for z in group.values())
    print(mode, median(min(z) for z in group.values()))
print("PASS  surface-transfer")
