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


chk(
    "MBB half-beam",
    [
        float(q["objective"])
        for q in table("calibrate.csv")
        if q["filter"] == "1" and q["iter"] == "106" or q["filter"] == "2" and q["iter"] == "144"
    ],
    [216.813663, 233.714573],
    0.000001,
)
bridge = obj("show.json")
assert len(bridge) == 7
for name, info in bridge.items():
    m = info["mask"]
    with (root / "layouts" / (name + ".csv")).open() as stream:
        assert m == [list(map(int, row)) for row in csv.reader(stream)]
    assert sum(map(sum, m)) == 1382 and all(row == row[::-1] for row in m)
    assert len(info["c"]) == 145 and len(info["c2"]) == 289
    assert all(abs(x - y) < 1e-5 for x, y in zip(info["c2"], reversed(info["c2"])))
    for k, p in enumerate(info["u"]):
        assert abs(p[0][k][1] - info["c"][4 * k]) < 0.00001
for name, ref in [("repair", "guarded"), ("firm", "repair"), ("balanced", "mean")]:
    current = [r[:] for r in bridge[ref]["mask"]]
    with (root / "layouts" / (name + "_path.csv")).open() as f:
        for q in csv.DictReader(f):
            for op, val in [("add", 1), ("drop", 0)]:
                y, x = int(q[op + "_y"]), int(q[op + "_x"])
                assert current[y][x] != val and current[y][-x - 1] != val
                current[y][x] = current[y][-x - 1] = val
    assert current == bridge[name]["mask"]
chk(
    "Bridge peak, initial and refined",
    [max(bridge[n][z]) for z in ("c", "c2") for n in ["guarded", "repair", "firm"]],
    [130.71458, 123.426509, 123.552608, 137.781063, 155.553222, 131.183741],
    0.000001,
)
fine = {(q["layout"], q["load"]): q for q in table("check/fine_summary.csv") if q["refine"] == "4"}
chk(
    "Bridge x4, pad and axles",
    [float(fine[n, k]["continuous_peak"]) for k in ["pad", "axles"] for n in ["guarded", "firm"]],
    [140.139842, 133.91843, 134.516459, 127.804051],
    0.000001,
)
for q in table("model/audit.csv"):
    assert float(q["volume_mm3"]) == 10796.875 and int(q["faces"]) * 3 == 2 * int(q["edges"])

samples = table("check/fine_positions.csv")
for key, row in fine.items():
    trace = [
        float(r["compliance"])
        for r in samples
        if r["refine"] == "4" and (r["layout"], r["load"]) == key
    ]
    assert abs(max(trace) - float(row["peak"])) < 1e-6
    assert max(trace) <= float(row["continuous_peak"]) + 1e-6
chk(
    "Mean pad compliance",
    [float(fine[name, "pad"]["continuous_mean"]) for name in ("mean", "balanced")],
    [107.21, 101.40],
    0.006,
)

print("OK")
