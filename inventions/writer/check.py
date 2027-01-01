"""Recompute the reported comparisons from saved data. Only Python standard library."""

import csv, statistics as st
from pathlib import Path

root = Path(__file__).resolve().parent


def table(path):
    with (root / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def chk(label, data, expected, tol):
    print(label, *[f"{x:.6f}" for x in data])
    assert len(data) == len(expected) and all(abs(a - b) < tol for a, b in zip(data, expected)), (
        data,
        expected,
    )


w = table("isolate.csv")
assert len(w) == 208
chk(
    "Writer, mm",
    [
        st.mean(float(r["rms"]) for r in w if (r["slow"] + r["smoothing"] + r["envelope"]) == k)
        for k in ["000", "011", "111", "101"]
    ],
    [0.127908, 0.006893, 0.003339, 0.000509],
    1e-6,
)
v = table("sources/replay.csv")
chk(
    "Writer, aligned mm",
    [
        st.mean(float(r["ordered_RMS_mm"]) for r in v if r["letter"] != "E" and r["method"] == k)
        for k in ["LInK", "base", "new"]
    ],
    [0.600107, 0.059223, 0.016110],
    1e-6,
)

aligned_scores = {
    (q["letter"], q["method"]): float(q["ordered_RMS_mm"]) for q in v if q["letter"] != "E"
}
keys = [letter for letter, method in aligned_scores if method == "new"]
assert len(keys) == 25
assert sum(aligned_scores[l, "new"] < aligned_scores[l, "base"] - 1e-10 for l in keys) == 24
assert max(float(row["max_position_diff_mm"]) for row in table("js_check.csv")) < 1e-8

print("OK")
