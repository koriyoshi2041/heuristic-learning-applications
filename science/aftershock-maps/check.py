"""Recompute the reported comparisons from the included evaluation tables."""

import csv
import math
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE / "tables" / (name + ".csv")).open(
        encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


def avg(data, field):
    return mean(float(r[field]) for r in data)


def verify(label, value, reference, tol=0.000051):
    assert math.isfinite(value) and abs(value - reference) <= tol, (
        label,
        value,
        reference,
    )
    print(f"{label}  {value:.6f}")


a = {}
for name, v, w in [("rule", 0.820374, 0.54078), ("tree_map", 0.786478, 0.45153)]:
    d = [r for r in rows("new_maps") if r["method"] == name]
    a[name] = {r["map"]: float(r["auc"]) for r in d}
    assert len(d) == 37 and sum(int(r["positive"]) for r in d) == 8575
    verify(name, avg(d, "auc"), v)
    verify(name + " recall", avg(d, "recall10"), w)
assert sum(x > a["tree_map"][k] for k, x in a["rule"].items()) == 29
