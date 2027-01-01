"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


d = obj("two.json")
threshold = 42.704824790876586
assert len(d) == 16
for k in range(16):
    r = d[str(k)]
    assert sum((m >= threshold) << i for i, m in enumerate(r["mass"])) == k
assert len({(v["dx"], v["dy"]) for v in d.values()}) == 16
c = obj("controls.json")
assert [m >= threshold for m in c["actual"]] == [False, True, True, False]
assert all(m >= threshold for m in c["independent"])
assert obj("fft-check.json")["pass_at_302"] == 64
assert sum(map(sum, obj("vary.json")["correct"])) == 1118
print("PASS  lenia-logic")
