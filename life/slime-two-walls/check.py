"""Recheck the released measurements with Python 3, from this directory."""

import csv


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


for policy, hits in [
    ("keep", [12, 125]),
    ("patch", [131, 175]),
    ("all", [71, 183]),
    ("informed", [134, 183]),
]:
    d = [r for r in rows("paired.csv") if r["policy"] == policy]
    assert len(d) == 183
    assert [sum(r[k] == r["opt"] for r in d) for k in ("s2", "s12")] == hits
print("PASS  slime-two-walls")
