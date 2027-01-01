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


d = rows("predictions")
assert len(d) == 9920
for name, hits, brier in [
    ("compact_fixed", 6981, 0.193964),
    ("compact", 7098, 0.187835),
    ("logistic", 6971, 0.195094),
    ("logistic_online", 7084, 0.188621),
    ("rl", 6933, 0.199470),
    ("rl_online", 7068, 0.190232),
]:
    correct = sum((float(r[name]) >= 0.5) == bool(int(r["stayed"])) for r in d)
    verify(name + " accuracy", correct / len(d), hits / 9920)
    verify(
        name + " Brier",
        mean((float(r[name]) - int(r["stayed"])) ** 2 for r in d),
        brier,
    )

updates = rows("updates")
assert sum(int(x["reset"]) for x in updates) == 31
for base, online in [
    ("compact_fixed", "compact"), ("logistic", "logistic_online"), ("rl", "rl_online")
]:
    bias = {-1: 0.0, 1: 0.0}
    for x, r in zip(updates, d, strict=True):
        if int(x["reset"]):
            bias = {-1: 0.0, 1: 0.0}
        side = int(x["side"])
        p = float(r[base])
        odds = p / (1 - p) * math.exp(bias[side])
        estimate = odds / (1 + odds)
        assert abs(estimate - float(r[online])) < 1e-6
        bias[side] += 0.2 * (int(r["stayed"]) - estimate)
    print("Sequential bias updates verified", online)
