"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


q = obj("results.json")
assert len(q["settings"]) == 4
codes = ["00", "01", "11", "10"]
for i, r in enumerate(q["settings"]):
    assert r["first_observed_states"] == [codes[(i + k) % 4] for k in range(5)]
    assert r["changes"] == 4096 and r["samples"] == 4097 and not r["errors"]
control = q["controls"]
assert control["one"]["first_error"] == 120
assert control["main"]["first_error"] == -1
print("PASS  lenia-clock")
