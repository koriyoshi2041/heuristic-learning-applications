"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


from fanout import layout

assert len(layout(4)) == 13
q = obj("four-probes.json")["data"]
assert len({(r["x"], r["mask"]) for r in q}) == 32
for r in q:
    x = r["x"]
    y = [(r["mask"] >> i) & 1 for i in range(4)]
    p = [v > 42.70482479 for v in r["signals"][4:]]
    assert p == [x and not a for a in y] + [a and not x for a in y]
    assert abs(sum(r["signals"][4:]) - r["total"]) < 1e-8
print("PASS  lenia-fanout")
