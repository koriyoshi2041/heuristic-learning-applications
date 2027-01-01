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


d = rows("v3_scores")
groups = {}
for r in d:
    groups.setdefault(r["seed"], {})[r["id"]] = float(r["augmented"])
assert len(groups) == 100
assert all(g["94"] > max(x for k, x in g.items() if k != "94") for g in groups.values())
for k, v in [("94", 2.9098334), ("92", 2.88063369)]:
    verify(k, mean(g[k] for g in groups.values()), v)
