"""Recompute the reported comparisons from the included evaluation tables."""

import csv
import math
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE / "tables" / (name + ".csv")).open(
        encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


def avg(data, field):
    return mean(float(r[field]) for r in data)


def verify(label, value, reference, tol=0.000051):
    assert math.isfinite(value) and abs(value - reference) <= tol, (
        label,
        value,
        reference,
    )
    print(f"{label}  {value:.6f}")


d = rows("pnam_results")
assert len(d) == 10 and all(int(r["ntest"]) == 48750 for r in d)
verify("PNAM splits", mean(int(r["correct"]) / int(r["ntest"]) for r in d), 0.982006)
g = next(r for r in rows("agreement") if r["group"] == "new_train_or_val")
for k, v in [("plain", 0.91086), ("PNAM8", 0.85958)]:
    verify("unseen " + k, float(g[k]) / 100, v)
for k, v in [("candidate", 0.9154), ("old_tree", 0.8918), ("prediction", 0.8822)]:
    d = rows(("local64_" if k == "prediction" else "") + "group4_727")
    assert len(d) == 8838
    verify(k, mean(float(r["target"]) == float(r[k]) for r in d), v)


# The notebook cells share a test set. Each row counts one pattern of correct answers.
counts = rows("notebook-hits")
total = sum(int(r["n"]) for r in counts)
assert total == 30469 and all(int(r["n"]) > 0 for r in counts)
for key, expected in [
    ("same_features", 23218), ("unseen_volume", 3490),
    ("notebook7_0", 24879), ("notebook7_1", 24743), ("notebook7_2", 24705),
    ("long0", 28589), ("long1", 28535), ("long2", 28663),
    ("rule", 26978), ("tree_with_rule", 29255),
]:
    assert all(r[key] in ("0", "1") for r in counts)
    n = sum(int(r["n"]) * int(r[key]) for r in counts)
    assert n == expected
    print(f"Notebook split, {key}  {n}/{total} ({n/total:.2%})")

# One fixed test set, ten training/validation splits. Compare paired hits per run.
paired = rows("pnam-paired")
runs = {r["fold"]: r for r in rows("pnam_results")}
assert len(paired) == 20 and len(runs) == 10
for subset, size, ref, rule in [
    ("all", 48750, 0.936443, 0.982006), ("unseen", 5821, 0.859577, 0.910857)
]:
    scores = [r for r in paired if r["subset"] == subset]
    assert len(scores) == 10 and {r["fold"] for r in scores} == set(runs)
    for r in scores:
        bins = [int(r[key]) for key in ("both", "pnam8_only", "rule_only", "neither")]
        assert min(bins) >= 0 and sum(bins) == size == int(r["n"])
        if subset == "all":
            assert bins[0] + bins[2] == int(runs[r["fold"]]["correct"])
    for name, key, target in [("PNAM8", "pnam8_only", ref), ("rule", "rule_only", rule)]:
        acc = mean((int(r["both"]) + int(r[key])) / size for r in scores)
        verify(f"{subset} paired {name}", acc, target, 0.000001)
