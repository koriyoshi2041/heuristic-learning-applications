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


from itertools import groupby


def average_precision(data, k):
    n = hits = 0
    out = 0.0
    for _, items in groupby(
        sorted(data, key=lambda r: -float(r[k])), key=lambda r: float(r[k])
    ):
        labels = [int(r["label"]) for r in items]
        n += len(labels)
        hits += sum(labels)
        out += sum(labels) * hits / n
    assert hits == 5 and n == 570
    return out / hits


for k, v in [
    ("fourier_RF", 0.942857),
    ("fourier_max", 0.063220),
    ("repeat", 0.239935),
    ("opposite", 0.410379),
    ("XGB", 0.425065),
]:
    verify(k, average_precision(rows("kepler_predictions"), k), v)
controls = {r["condition"]: float(r["ap"]) for r in rows("ablation_kepler")}
verify("AP drop", controls["intact"] - controls["period_12"], 0.659573)
r = max(rows("harmonics"), key=lambda r: float(r["train_ap"]))
assert r["rule"] == "mean_3_6"
verify("six bands", float(r["test_ap"]), 0.858333)
