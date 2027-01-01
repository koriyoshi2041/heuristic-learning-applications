"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


d = obj("wave.json")
arr = d["arrival"]
assert len(arr) == 100 and (arr[0], arr[-1]) == (26, 7945)
assert all(74 <= b - a <= 83 for a, b in zip(arr, arr[1:]))
assert sum(d["final_record"]) == 100 and sum(d["final_pulse"]) == 0
cases = obj("test-results.json")["sequences"]
cases = {k: v for k, v in cases.items() if "-" not in k}
assert len(cases) == 24
for code, values in cases.items():
    progress = 0
    for key, v in zip(code, values):
        progress += int(key) == progress + 1
        assert v == "1" * progress + "0" * (4 - progress)
assert [k for k, v in cases.items() if v[-1] == "1111"] == ["1234"]
print("PASS  lenia-lock")
