"""Recompute the reported comparisons from saved data. Only Python standard library."""

import csv, json
from pathlib import Path

root = Path(__file__).resolve().parent


def table(path):
    with (root / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def obj(path):
    return json.loads((root / path).read_text(encoding="utf-8"))


def chk(label, data, expected, tol):
    print(label, *[f"{x:.6f}" for x in data])
    assert len(data) == len(expected) and all(abs(a - b) < tol for a, b in zip(data, expected)), (
        data,
        expected,
    )


a = table("verify/limits.csv")
v = {(r["case"], r["kerf_32"]): r for r in table("results.csv")}
for r in a:
    s = v[r["case"], r["kerf_32"]]
    assert s["sheets"] == r["sheets"] and float(s["area"]) == float(r["max_in2"]) > float(
        r["baseline_in2"]
    )
assert len(a) == 18 and all(
    r["can_fit_claim"] == "True" and r["can_fit_larger"] == "False"
    for r in table("verify/upper.csv")
)
w = table("doors.csv")
pilot = next(r for r in w if int(r["pilot"]))
assert len(w) == 150 and pilot["before"] == "2" and pilot["after"] == "1"
chk(
    "Additional orders, sheets",
    [sum(int(r[k]) for r in w if int(r["pilot"]) == 0) for k in ("before", "after")],
    [211, 201],
    0.1,
)
assert sum(int(r["saved"]) == 1 and int(r["pilot"]) == 0 for r in w) == 10

from verify.replay import inspect
from sources import baseline

jobs = baseline.cases()
witness = obj("verify/witness.json")
for r in a:
    k = int(r["kerf_32"])
    tag = r["case"]
    layout = witness[f"{tag}_{k}"]
    x, y = layout["size"]
    stats = inspect(layout)
    assert x * y / 1024 == float(r["max_in2"]) and stats["cuts"] == int(r["cuts"])
    j = jobs[tag]
    reference, _, _ = baseline.solve(dict(j, stock=dict(j["stock"], kerf=k / 32)))
    assert len(reference) == int(r["sheets"])
    assert max(w * h for sheet in reference for _, _, w, h in sheet.free) == float(
        r["baseline_in2"]
    )
b = next(q for q in a if q["case"] == "B01" and q["kerf_32"] == "4")
chk(
    "B01 retained rectangle, square inches",
    [float(b["baseline_in2"]), float(b["max_in2"])],
    [424.6875, 611.078125],
    1e-6,
)
assert int(b["cuts"]) == 10 and int(table("sources/baseline.csv")[0]["cuts"]) == 12

print("OK")
