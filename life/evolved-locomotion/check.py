"""Recheck the released measurements with Python 3, from this directory."""

import csv
from statistics import median


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


d = rows("control.csv")
assert len(d) == 8
for k, x, y in [("ice", 1.22, 5.70), ("land", 9.64, 4.17)]:
    a, b = ([float(r[f"gen{n}_" + k]) for r in d] for n in [60, 120])
    print(k, median(a), median(b))
    assert (round(median(a), 2), round(median(b), 2)) == (x, y)
    assert all((v > u) == (k == "ice") for u, v in zip(a, b))
print("PASS  evolved-locomotion")
