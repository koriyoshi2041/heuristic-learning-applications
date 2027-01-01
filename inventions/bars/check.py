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


b = table("score/scores.csv")
assert len(b) == 26
for key, expected, count in [
    ("CD", [0.02793317, 0.01185356], 24),
    ("OD", [0.04305395, 0.00191232], 25),
    ("eq13", [0.02069961, 0.00126985], 25),
]:
    chk(
        "Linkage " + key,
        [st.mean(float(v[which + "_" + key]) for v in b) for which in ("official", "novel")],
        expected,
        1e-7,
    )
    assert sum(float(v["novel_" + key]) < float(v["official_" + key]) - 1e-10 for v in b) == count
for name, n in (("old", 26), ("novel", 26), ("tiny", 1)):
    cert = table("audit/" + name + "_certificate.csv")
    assert len(cert) == n and all(int(q["proved"]) == 1 and float(q["lower_deg"]) > 0 for q in cert)
v = table("dense.csv")
chk(
    "K, mm",
    [float(r["ordered_RMS_mm"]) for r in v if r["letter"] == "K"],
    [3.5585622, 0.26650085, 0.31958218],
    1e-6,
)

reports = []
for version in ("public", "main"):
    z = [float(r["ordered_RMS_mm"]) for r in v if r["version"] == version]
    assert len(z) == 25
    reports.append(st.mean(z))
chk("25 continuous strokes, mean millimetres", reports, [0.60010041, 0.100128865], 1e-6)
chk(
    "Mean OD and CD reductions in percent",
    [
        100
        * (1 - sum(float(r["novel_" + m]) for r in b) / sum(float(r["official_" + m]) for r in b))
        for m in ("OD", "CD")
    ],
    [95.56, 57.56],
    0.006,
)
assert all(row["official_nodes"] == row["novel_nodes"] for row in b)

print("OK")
