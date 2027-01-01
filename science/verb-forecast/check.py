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


d = [r for y in range(1859, 1980, 30) for r in rows(f"w{y}")]
assert all(
    abs(float(r["rareGLM"]) - (float(r["rare"]) + float(r["reg4_0.5"])) / 2) < 1e-8
    for r in d
)
for k, v in [("rareGLM", 0.03650187), ("GB", 0.04256589), ("BwSmc", 0.0431153)]:
    errors = {}
    for r in d:
        errors.setdefault(r["word"], []).append((float(r[k]) - float(r["target"])) ** 2)
    assert len(errors) == 49
    verify(k, math.sqrt(mean(mean(x) for x in errors.values())), v)
