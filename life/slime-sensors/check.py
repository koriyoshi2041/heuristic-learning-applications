"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json
from statistics import median


def records(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line]


for lift, n in [(0, 37), (0.02, 203)]:
    d = [
        r
        for r in records("sparse/held.jsonl")
        if r["mode"] == "shorter" and r["lift"] == lift
    ]
    assert len(d) == 53 and sum(r["targets"] for r in d) == 203
    assert sum(r["separable"] for r in d) == n
assert all(r["k"] == len(r["chosen"]) == r["lower"] for r in d)
assert median(r["k"] for r in d) == 2
assert sum(r["largest"] for r in d) == 44
print("PASS  slime-sensors")
