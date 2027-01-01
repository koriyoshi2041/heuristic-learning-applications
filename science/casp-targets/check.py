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


for k, v in [
    ("max_budget", 0.731572),
    ("max_two", 0.728468),
    ("full", 0.70810),
    ("one_m3", 0.44503),
]:
    d = [r for r in rows("scores") if r["method"] == k and r["mode"] == "whole"]
    assert len(d) == 9
    verify(k, avg(d, "score"), v)
    if k == "max_budget":
        verify("TM", avg(d, "tm"), 0.704185)
        verify("CASP16", avg([r for r in d if r["casp"] == "16"], "score"), 0.805943)
d = [r for r in rows("head_to_head") if r["AF3_score"]]
assert len(d) == 6
verify("AF3", avg(d, "AF3_score"), 0.882902)
