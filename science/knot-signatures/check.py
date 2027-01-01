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


d = rows("pnam_results")
assert len(d) == 10 and all(int(r["ntest"]) == 48750 for r in d)
verify("PNAM splits", mean(int(r["correct"]) / int(r["ntest"]) for r in d), 0.982006)
g = next(r for r in rows("agreement") if r["group"] == "new_train_or_val")
for k, v in [("plain", 0.91086), ("PNAM8", 0.85958)]:
    verify("unseen " + k, float(g[k]) / 100, v)
for k, v in [("candidate", 0.9154), ("old_tree", 0.8918), ("prediction", 0.8822)]:
    d = rows(("local64_" if k == "prediction" else "") + "group4_727")
    assert len(d) == 8838
    verify(k, mean(float(r["target"]) == float(r[k]) for r in d), v)
