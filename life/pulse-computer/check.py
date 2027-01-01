"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import csv
import json


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


from quick_test import verify

verify()
data = rows("check/period.csv")
assert len(data) == 385
a, b = 0, 1
for i, r in enumerate(data):
    assert (int(r["A"]), int(r["B"])) == (a, b)
    assert (int(r["different_cells"]) == 0) == (i in [0, 384])
    a, b = b, (a + b) % 256
assert int(data[-1]["step"]) == 21989376
audit = obj("check/audit.json")
assert audit["cells"] == 285945 and audit["final_changed_cells"] == 0
for probe in audit["proper_period_exclusion"]:
    assert probe["different_cells"] > 0 and probe["step"] * probe["prime"] == 21989376
control = {
    r["mode"]: (r["A"], r["B"])
    for r in rows("check/controls.csv")
    if r["round_boundary"] == "2"
}
assert control["ordinary"] == ("1", "2") and control["ordinaryNoK"] == ("1", "0")
wide = rows("check/wide/words.csv")
assert len(wide) == 25 and [int(wide[-1][k]) for k in ("A", "B", "nextPC")] == [
    1568,
    2225,
    0,
]
cycle = obj("cycle16x8.json")
a, b = 0, 1
for i in range(1, 98305):
    a, b = b, (a + b) % 65536
    assert ((a, b, i % 8) == (0, 1, 0)) == (i == 98304)
assert cycle["instructions"] == 98304 and cycle["differences"] == 0
print("PASS  pulse-computer")

# A second, cell-by-cell replay uses FIB in every instruction slot.
snap = rows("fibonacci/snapshot.csv")
assert len(snap) == len({(v["x"], v["y"], v["z"]) for v in snap}) == 73
assert all(int(v["step"]) == 11190912 and v["state"] != v["baseline"] for v in snap)
trace = rows("fibonacci/raw.csv")
assert len(trace) == 385
a, b = 0, 1
for i, v in enumerate(trace[::16]):
    assert (int(v["A"]), int(v["B"]), int(v["PC"])) == (a, b, i % 8)
    a, b = b, (a + b) % 65536
assert int(trace[-1]["B"]) == 9489
assert cycle["cells"] == 2890403 and cycle["steps"] == 47789899776
