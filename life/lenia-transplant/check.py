"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


d = obj("transplant-results.json")
assert len({tuple(r["recipient"] + r["donor"]) for r in d}) == 64
for r in d:
    assert r["sum"] == sum(r["donor"][:2]) + r["recipient"][2]
    assert r["changed"] == (sum(r["recipient"]) != r["sum"])
assert sum(r["changed"] for r in d) == 40
print("PASS  lenia-transplant")
