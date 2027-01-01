"""Recompute the reported comparisons from saved data. Only Python standard library."""

import csv, json, math
from pathlib import Path
from fractions import Fraction
from cmath import exp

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


d = table("nominal.csv")
for m in ("symmetric", "free"):
    a = next(r for r in d if r["method"] == m)
    w = list(map(int, a["weights"].split()))
    q = math.pi * math.sin(math.radians(float(a["peak_deg"])))
    assert "".join(map(str, w)) in obj("certificate.json")["winners"][m]
    chk(
        "Array " + m + ", dB",
        [20 * math.log10(abs(sum(x * exp(1j * j * q) for j, x in enumerate(w))) / sum(w))],
        [float(a["peak_dB"])],
        1e-6,
    )

results = {r["method"]: r for r in d}
chk(
    "Nominal peak, dB",
    [float(results[m]["peak_dB"]) for m in ("rounded", "symmetric", "free")],
    [-24.393326, -30.480438, -32.888092],
    1e-6,
)
pair = table("paired.csv")
assert len(pair) == 512 and sum(float(r["free"]) < float(r["symmetric"]) for r in pair) == 376
# Check certified intervals for every surviving rival.
cert = obj("certificate.json")
for method in ("free", "symmetric"):
    members = cert["winners"][method]
    rivals = {
        key: entry
        for key, entry in cert["survivors"].items()
        if method == "free" or key == key[::-1]
    }
    limit = max(Fraction(rivals[key]["upper"]) for key in members)
    assert all(
        Fraction(entry["lower"]) > limit for key, entry in rivals.items() if key not in members
    )
    assert abs(10 * math.log10(float(limit)) - float(results[method]["peak_dB"])) < 1e-6

print("OK")
