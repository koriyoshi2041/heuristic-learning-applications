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


tri = obj("show.json")
stats = {t["instance_uid"]: t for t in table("results.csv")}
official = {t["instance_uid"]: int(t["eth_lower"]) for t in table("sources/contest_bounds.csv")}
assert all(r["eth_lower"] == r["eth_upper"] for r in table("sources/contest_bounds.csv"))
assert len(official) == 52 and len(tri) == len(stats)
assert set(official) <= set(stats)
nflips = n1 = nr = 0
for x in tri:
    tag = x["instance_uid"]
    q = stats[tag]
    paths = x["paths"]
    assert len(paths) == len(x["triangulations"]) == int(q["k"])
    score = sum(map(len, paths))
    ops = sum(len(z) for p in paths for z in p)
    assert score == int(q["rounds"]) and ops == int(q["flips"]) <= int(q["first"])
    assert all(len(r) == len(set(map(tuple, r))) and len(r) > 0 for p in paths for r in p)
    if tag in official:
        assert score == official[tag]
        nr += score
        nflips += ops
        n1 += int(q["first"])
print(
    "Contest: official inputs, rounds, first and revised operations", len(official), nr, n1, nflips
)
a = table("allocation/schedule.csv")
assert len(a) == 102 and sorted(int(q["minimum_flips"]) for q in a if q["status"] == "SAT") == [
    263,
    267,
    268,
]
assert all(int(q["sum"]) == 26 for q in a if q["status"] == "SAT")
for t in table("check/results.csv"):
    assert t["status"] == "OK" and int(t["rounds"]) == int(t["initial_rounds"])
new = table("check/retest.csv")
assert len(new) == 48 and all(
    q["rounds"] == q["bfs_rounds"] and q["reassigned"] == q["bfs_flips"] for q in new
)
chk(
    "Retest rounds and flips",
    [sum(int(x[k]) for x in new) for k in ["rounds", "first", "fixed", "reassigned"]],
    [323, 533, 486, 466],
    0.01,
)
old = {q["instance_uid"]: q["best_all_depth_flips"] for q in table("check/unseen.csv")}
assert len(old) == 32 and all(
    old[q["uid"]] == q["reassigned"] for q in table("allocation/original.csv")
)

import runpy

handle = runpy.run_path(str(root / "check/verify.py"))["handle"]
show = {t["instance_uid"]: t for t in tri}
assert (nr, n1, nflips) == (1356, 15526, 11739)
assert sum(int(stats[key]["k"]) for key in official) == 438
for uid, entry in show.items():
    report = handle(root / "solutions" / (uid + ".solution.json"), show, {})
    assert report["status"] == "OK", report
    assert int(stats[uid]["first"]) == report["initial_flips"]
    assert int(stats[uid]["flips"]) == report["flips"]
print("Replayed all initial and final paths using integer geometry.")

print("OK")
