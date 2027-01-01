"""Offline verification using the recorded evaluation units."""
from pathlib import Path
from math import isclose, sqrt
from statistics import mean
import csv

def rows(filename):
    with (Path(__file__).resolve().parent / filename).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def close(x, ref, tol=0.000001):
    if not isclose(x, ref, rel_tol=0, abs_tol=tol):
        raise ValueError((x, ref))

from predict import forecast
close(forecast(3.5, [2] * 56), 3.7)
for y, refs in [(2018,[4.953962,4.951964,5.254152,5.597526]),(2020,[4.959819,4.956001,5.161442,5.502088]),(2022,[4.936732,4.929045,5.193527,5.538832])]:
    d = rows(f"{y}.csv")
    assert len(set(r['utc'] for r in d)) == len(d)
    for key, ref in zip(['season','rule','graphcast','pangu'], refs):
        v = sqrt(mean(float(r[key]) for r in d))
        close(v, ref)
        print(y, key, len(d), round(v, 6))
