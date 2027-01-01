"""Audit recorded results using the Python standard library."""

from pathlib import Path
import json
from collections import Counter

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "tables" / "records.json").read_text())

assert len(d) == 1 and d[0]["w"] == 12


def score(row):
    assert len(row["hits"]) == 24 and all(len(a) == 4 for a in row["hits"])
    return sum(t[-1] for t in row["hits"])


a, b = [{k: score(r) for k, r in d[0][key].items()} for key in ["repairs", "transfers"]]
assert [
    a[k]
    for k in [
        "old",
        "new",
        "restore2",
        "restore3",
        "restore4",
        "restore5",
        "restore6",
        "equiv",
        "decoy",
    ]
] == [23, 0, 23, 0, 0, 0, 0, 23, 0]
assert [
    b[k]
    for k in ["original", "altered", "parent", "child", "child_alt", "decoy", "shuffle"]
] == [23, 0, 0, 23, 23, 0, 0]
assert [b["child" + str(i)] for i in range(5)] == [0, 0, 0, 23, 23]
print("Restoration", a)
print("Transfer", b)
