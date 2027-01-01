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
for year, n, refs in [(2020,732,dict(no_leader=4.196007,C=4.234055)),(2022,727,dict(no_leader=4.227109,A=4.503726,F=4.107158))]:
    d = rows(f"{year}.csv")
    assert len(d) == n
    for key, ref in refs.items():
        v = sqrt(mean(float(r[key]) for r in d))
        close(v,ref)
        print(year,key,v)
    fields = dict.fromkeys('I I12 G P H V B N rotation W'.split(),0)
    close(forecast(dict(fields,climate=2,I=1),year),2.49)
