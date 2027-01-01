"""Recompute the reported comparisons from saved data. Only Python standard library."""

import csv, json, math, statistics as st
from pathlib import Path
from fractions import Fraction

root = Path(__file__).resolve().parent


def table(path):
    with (root / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def obj(path):
    return json.loads((root / path).read_text(encoding="utf-8"))


def chk(label, data, expected, tol):
    print(label, *[f"{x:.6f}" for x in data])
    assert len(data) == len(expected) and all(abs(a - b) < tol for a, b in zip(data, expected)), (
        data,
        expected,
    )


assert Fraction(63, 20) * (1 + Fraction(89 * 37 * 103, 27 * 75 * 20)) == Fraction(2657753, 90000)
for path, n, target in [
    ("future", 3711, [488.29, 9.26, 8.81]),
    ("past", 4947, [488.42, 9.37, 8.93]),
]:
    a = table("" + path + ".csv")
    assert len(a) == n
    chk(
        "Moon " + path + ", min",
        [st.mean(abs(float(r[k])) for r in a) for k in ("mean", "series5", "five")],
        target,
        0.006,
    )

from datetime import datetime

models = obj("revised.json")


def phase(t, model):
    weight = iter(model["weights"])
    angle = 360 * t * 90000 / 2657753 + next(weight)
    for cam in model["cams"]:
        for k in range(1, cam["order"] + 1):
            x = math.tau * t * k * cam["f"]
            angle += next(weight) * math.sin(x) + next(weight) * math.cos(x)
    return angle


epoch = datetime(2000, 1, 1, 12)
for file in ("future.csv", "past.csv"):
    for row in table(file):
        day = (datetime.fromisoformat(row["NASA_UT"]) - epoch).total_seconds() / 86400
        for key in ("mean", "series5", "five"):
            crossing = day + float(row[key]) / 1440
            residual = math.remainder(phase(crossing, models[key]) - 90 * int(row["quarter"]), 360)
            assert abs(residual) < 2e-8, (row, key, residual)
print("Cross-checked all modeled event times against the fitted Fourier coefficients.")

print("OK")
