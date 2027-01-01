"""Recheck the released measurements with Python 3, from this directory."""

import csv


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


d = rows("measurements.csv")
assert [
    sum(r[k + "_first"] == r[k + "_bfs"] for r in d) for k in ["cut", "resetBlocked"]
] == [92, 60]
for name, expected in [("wide", [78, 197]), ("even", [146, 196])]:
    q = [
        r
        for r in rows("change-study/held.csv")
        if r["kind"] == "shortcut" and r["method"] == name + "_1.8_1"
    ]
    assert len(q) == 197 and all(int(r["detected"]) for r in q)
    assert [sum(r[k] == r["bfs"] for r in q) for k in ("s2", "s12")] == expected
assert [sum(int(r[k]) for r in q) for k in ["touched", "live"]] == [8252, 78763]
print("PASS  slime-routing")
