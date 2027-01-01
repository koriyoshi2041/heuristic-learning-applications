"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


for k in [1, 2, 4, 8]:
    r = obj(f"results{k}.json")
    assert len(r["mass"]) == 256 and not r["errors"] and not r["memoryIssues"]
    for i, z in enumerate(r["mass"]):
        assert sum(int(m > 42.70482479) << j for j, m in enumerate(z)) == (i >> 4) + (
            i % 16
        )
a = obj("audit.json")
assert any(r["flipped"] == 1 and r["readings"] == [15, 16] for r in a)
print("PASS  lenia-circulating-memory")
