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


def weighted(d, k):
    return sum(int(r["n"]) * float(r[k]) for r in d) / sum(int(r["n"]) for r in d)


for s, n, v, w in [
    ("prefix", 385173, 0.377263, 0.397928),
    ("suffix", 310627, 0.353905, 0.371494),
]:
    d = [r for r in rows("late_person") if r["seg"] == s and r["stage"] == "all"]
    assert sum(int(r["n"]) for r in d) == n
    verify(s, weighted(d, "main"), v)
    verify(s + " former", weighted(d, "former"), w)
    if s == "prefix":
        assert (
            len(d) == 497
            and sum(float(r["main"]) < float(r["Centaur"]) for r in d) == 467
        )
        verify("Centaur", weighted(d, "Centaur"), 0.412860)
