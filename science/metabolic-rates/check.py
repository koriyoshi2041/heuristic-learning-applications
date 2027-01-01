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


d = [r for r in rows("kin-scores") if r["split"].isdigit()]
for k, v in [("hybrid", 0.13957), ("paperMix", 0.14030), ("paper", 0.14182)]:
    s = [r for r in d if r["model"] == k]
    assert len(s) == 6
    verify(k, avg(s, "rmse"), v)
for k, v in [("mixed", 0.134857), ("Nature", 0.171168), ("traits/10/0", 0.137855)]:
    r = next(
        r
        for r in rows("mix-results")
        if (r["temp"], r["axis"], r["model"]) == ("0", "order", k)
    )
    verify(k, float(r["rmse"]), v)
