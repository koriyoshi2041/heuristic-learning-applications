"""Rebuild mixtures and check matching linear bounds without an LP solver."""

from pathlib import Path
import csv, gzip, json, statistics
from itertools import combinations

root = Path(__file__).resolve().parent


def table(name):
    with (root / name).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def read(name):
    return json.loads((root / name).read_text(encoding="utf-8"))


with gzip.open(root / "bands.csv.gz", "rt", encoding="utf-8") as stream:
    records = csv.reader(stream)
    grid = list(map(int, next(records)[1:]))
    spectra = {name: list(map(float, values)) for name, *values in records}
assert grid == list(range(450, 1001, 10)) and len(spectra) == 2862
assert all(
    len(row) == len(grid) and min(row) >= 0 and max(row) <= 1.00000001 for row in spectra.values()
)
eps = 0.005
geo = [k for k in spectra if k[:2] in ("UM", "EM", "ER")]
plants = [k for k in spectra if k[:2] in ("UV", "EV")]
coarse = [k for k in geo if ".ts-10a." in k and ".coarse." in k]
limited = [k for k in geo if ".ts-10a." not in k]
assert (len(geo), len(plants), len(coarse), len(limited)) == (2083, 740, 2, 2077)
maple = "UV|Maple_Leaves_DW92-1_BECKa"


def mix(weights, allowed, amount=1):
    assert set(weights) <= set(allowed) and all(w >= 0 for w in weights.values())
    assert abs(sum(weights.values()) - amount) < 1e-7
    return [sum(spectra[key][i] * w for key, w in weights.items()) for i in range(len(grid))]


def distance(a, b):
    return max(abs(x - y) for x, y in zip(a, b, strict=True))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def select(values, channels):
    return [values[grid.index(b)] for b in channels]


checks = read("audit.json")
assert len(checks) == 26
for name, trial in checks.items():
    library = [k for k in geo if k.startswith("UM")] if name.startswith("original_") else geo
    w = trial["weights"]
    channels = trial["channels"]
    f = trial["maple"]
    left = mix(trial["left"], library)
    right = mix(trial["right"], library, 1 - f)
    right = [x + f * y for x, y in zip(right, spectra[maple])]
    assert distance(left, trial["fake"]) < 1e-7 and distance(right, trial["true"]) < 1e-7
    assert distance(select(left, channels), select(right, channels)) <= eps + 1e-7
    scores = [dot(w, select(spectra[k], channels)) for k in library]
    low, high = min(scores), max(scores)
    plant = dot(w, select(spectra[maple], channels))
    assert plant > low
    upper = (high - low + eps * sum(map(abs, w))) / (plant - low)
    assert abs(f - upper) < 1e-6
pairs = table("pairs.csv")
best = min(pairs, key=lambda r: float(r["hidden"]))
assert len(pairs) == 1178 and (best["nm1"], best["nm2"]) == ("690", "720")
f = [checks["extended_" + k]["maple"] for k in ("anchors", "690", "720", "pair")]
assert [round(100 * x, 1) for x in f] == [95.9, 95.9, 74.3, 43.4]
print("Maximum maple fractions, anchors / +690 / +720 / both", *f)
proofs = read("minimum_proof.json")
assert len(proofs) == 4
for proof in proofs:
    name = proof["instrument"]
    target = next(k for k in coarse if name.lower() in k)
    channels = proof["bands"]
    w = proof["weights"]
    offset = proof["intercept"]
    library = limited + plants
    measured = select(spectra[target], channels)
    fit = select(mix(proof["recipe"], library), channels)
    assert distance(fit, measured) <= eps + 1e-7 and distance(fit, proof["fit"]) < 1e-7
    for key in library:
        assert offset + dot(w, select(spectra[key], channels)) <= int(key in plants) + 1e-7
    minimum = offset + dot(w, measured) - eps * sum(map(abs, w))
    fraction = sum(v for k, v in proof["recipe"].items() if k in plants)
    assert abs(minimum - fraction) < 1e-7 and abs(minimum - proof["fraction"]) < 1e-7
    assert (
        abs(
            minimum
            - float(
                next(
                    r["minimum_plant_at_005"]
                    for r in table("grain.csv")
                    if r["instrument"] == name
                    and r["library"] == "no TS-10A"
                    and r["added_nm"] == ("" if len(w) == 4 else "450+480")
                )
            )
        )
        < 1e-7
    )
    print("TS-10A minimum plant fraction", name, len(channels), "bands", fraction)
assert [round(100 * p["fraction"], 2) for p in proofs] == [3.22, 27.17, 3.17, 23.17]
for r in table("grain.csv"):
    if r["library"].startswith("other coarse") and r["added_nm"] == "450+480":
        assert float(r["geology_only"]) < eps and float(r["minimum_plant_at_005"]) == 0
# A feasible mixture suffices to rule out most wavelength triples.
base = [670, 850, 700, 730]
valid = [nm for nm in grid if all(abs(nm - b) >= 20 for b in base)]
triples = {t for t in combinations(valid, 3) if t[1] - t[0] >= 20 and t[2] - t[1] >= 20}
assert len(triples) == 11560
witnesses = read("triple_witnesses.json")
for which, indices, weights, _ in witnesses["fits"]:
    candidate = mix({library[i]: w for i, w in zip(indices, weights, strict=True)}, library)
    hits = {
        nm for nm, x, y in zip(grid, candidate, spectra[coarse[which]]) if abs(x - y) <= eps + 1e-8
    }
    assert set(base) <= hits
    triples = {t for t in triples if not hits.issuperset(t)}
assert triples == {(450, 480, nm) for nm in (770, 780, 790)}
assert triples == set(map(tuple, witnesses["both_excluded"]))
outcomes = table("heldout_pairs.csv")
assert len(outcomes) == 4436
assert [sum(int(row[k]) for row in outcomes) for k in ("fixed", "adaptive")] == [1743, 1767]
assert abs(statistics.median(float(r["pair"]) for r in table("transfer.csv")) - 0.507847) < 1e-6
print("OK")
