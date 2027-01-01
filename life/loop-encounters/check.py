"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import csv
import json
from itertools import groupby, product
from collections import Counter


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


d = rows("相遇/meet-results.csv")
for k, expected in [
    ("44", {"11": 203}),
    ("46", {"01": 199, "00": 4}),
    ("64", {"10": 199, "00": 4}),
    ("66", {"00": 203}),
]:
    assert (
        Counter(
            r["pass_lower_upper_each_round"][-2:]
            for r in d
            if r["lower"] + r["upper"] == k and r["edit"] == "0"
        )
        == expected
    )
pairs = [
    r
    for r in obj("相遇/results.json")["cases"]
    if r["lower"] == r["upper"] == 6 and all(x[0] == 144 for x in r["erase"])
]
assert {tuple(r["matching_cells_lower_upper"][-1]) for r in pairs} == set(
    product([64, 150], repeat=2)
)
print("PASS  loop-encounters")
