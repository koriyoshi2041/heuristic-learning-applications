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


d = rows("apple_per_person")
assert len(d) == 65
verify("apple", avg(d, "calibrated"), 0.353950)
verify("apple count", avg(d, "count1"), 0.369498)
for name, model, v in [("game", "grouped", 0.520366), ("maze", "mixed", 0.861261)]:
    r = next(r for r in rows(name) if r["model"] == model)
    verify(name, float(r["test"]), v)
d = rows("second_loss")
assert len(d) == 2681
for k, v in [("main", 0.450052), ("dynamic", 0.444891)]:
    verify(k, avg(d, k), v)
for r in rows("threshold"):
    print(r["study"], r["model"], r["core"], r["ours"])
