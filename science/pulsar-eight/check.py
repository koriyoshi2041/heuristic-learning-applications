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

d=rows("decisions.csv")
assert len(d)==len({r["row"] for r in d})==17898
for k,tp,fp,v in [('keras',1406,137,.88372093),('matched_trim',1423,116,.89553178)]:
    t=sum(int(r[k])*int(r['label']) for r in d)
    f=sum(int(r[k]) for r in d)-t
    n=sum(int(r['label']) for r in d)-t
    assert (t,f)==(tp,fp)
    close(2*t/(2*t+f+n),v)
    print(k,t,f,n,2*t/(2*t+f+n))
