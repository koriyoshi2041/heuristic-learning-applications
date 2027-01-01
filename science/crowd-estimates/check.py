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


d = rows("test_predictions")
assert len(d) == 50
for m, v in [("best5", 0.3070), ("stable", 0.2807), ("always_correct", 0.3078)]:
    verify(m, mean(abs(math.log(float(r[m]) / float(r["truth"]))) for r in d), v)

from statistics import median


def estimate(r):
    if float(r["spread"]) <= 0.10:
        return float(r["top1"]) / float(r["factor"])
    return median(float(r[k]) for k in ("top1", "top2", "top3"))


d = rows("trace")
assert len(d) == 50 and all(math.isclose(estimate(r), float(r["estimate"])) for r in d)
verify(
    "replayed rule",
    mean(abs(math.log(estimate(r) / float(r["reference"]))) for r in d),
    0.2807,
)
