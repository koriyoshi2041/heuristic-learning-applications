"""Recompute the reported comparisons from saved data. Only Python standard library."""

import csv
from pathlib import Path
from fractions import Fraction

root = Path(__file__).resolve().parent


def table(path):
    with (root / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def chk(label, data, expected, tol):
    print(label, *[f"{x:.6f}" for x in data])
    assert len(data) == len(expected) and all(abs(a - b) < tol for a, b in zip(data, expected)), (
        data,
        expected,
    )


num = {s["name"]: s for s in table("cert/bounds.csv")}
assert len(num) == 16
for k in range(7, 11):
    for p, q in [("ref", "fit"), ("binaryRef", "rounded")]:
        assert Fraction(num[p + str(k)]["lower"]) > Fraction(num[q + str(k)]["upper"])
chk(
    "Ten operations, MRE times 1e15",
    [float(num[i + "10"]["upper"]) * 1e15 for i in ("ref", "fit", "binaryRef", "rounded")],
    [3.52, 2.191777686, 3.552713679, 2.227929195],
    1e-7,
)
times = {s["program"]: s for s in table("machine/summary.csv")}
chk(
    "Sampled binary64 MRE times 1e15",
    [float(times[k]["sampled_max_relative"]) * 1e15 for k in ("ref10", "rounded10")],
    [4.91504377, 3.7310858],
    1e-6,
)

import subprocess, sys

subprocess.run([sys.executable, "-B", str(root / "cert" / "check.py")], check=True, cwd=root)


def ratio(metric):
    return float(times["rounded10"][metric]) / float(times["ref10"][metric])


chk(
    "Sampled changes, relative and absolute peaks in percent",
    [100 * (ratio(k) - 1) for k in ["sampled_max_relative", "sampled_max_absolute"]],
    [-24.1, 14.9],
    0.06,
)

print("OK")
