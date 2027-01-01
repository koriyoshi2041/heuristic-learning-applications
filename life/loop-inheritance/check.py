"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import csv
import json


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


d = obj("spacing-results.json")
assert len({r["g"] for r in d}) == 330 and sum(151 in r["match"] for r in d) == 5
for m, n in [(8, 249), (4, 14), (6, 1)]:
    with open(f"lin-{m}.csv") as f:
        z = list(csv.reader(f))
    assert len(z) == 1964 and all(r[4] == "150" for r in z[::151])
    assert int(z[-1][2]) == n
print("PASS  loop-inheritance")
