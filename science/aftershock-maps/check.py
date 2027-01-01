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


a = {}
for name, v, w in [("rule", 0.820374, 0.54078), ("tree_map", 0.786478, 0.45153)]:
    d = [r for r in rows("new_maps") if r["method"] == name]
    a[name] = {r["map"]: float(r["auc"]) for r in d}
    assert len(d) == 37 and sum(int(r["positive"]) for r in d) == 8575
    verify(name, avg(d, "auc"), v)
    verify(name + " recall", avg(d, "recall10"), w)
assert sum(x > a["tree_map"][k] for k, x in a["rule"].items()) == 29


# This 37-map comparison uses equal map weights and a matched three-feature control.
linear = [r for r in rows("new_compact") if r["method"] == "linear"]
assert len(linear) == 37 and {r["map"] for r in linear} == set(a["rule"])
verify("three-feature logistic regression", avg(linear, "auc"), 0.820168, 1e-6)

# For the original 57 maps, compare every positive to the full pool of negatives.
pairs = rows("pooled-pairs")
assert len(pairs) == 57 and [int(r["map"]) for r in pairs] == list(range(1, 58))
total = sum(int(r["cells"]) for r in pairs)
pos = sum(int(r["positives"]) for r in pairs)
assert total == 1378120 and pos == 15472
neg = total - pos
for model, expected in [("network", 0.8485678931), ("rule", 0.8719797887)]:
    twice_credit = 0
    for r in pairs:
        wins, ties = int(r[model + "_wins"]), int(r[model + "_ties"])
        assert 0 <= int(r["positives"]) <= int(r["cells"])
        assert min(wins, ties) >= 0 and wins + ties <= int(r["positives"]) * neg
        twice_credit += 2 * wins + ties
    auc = twice_credit / (2 * pos * neg)
    verify("57 maps pooled " + model, auc, expected, 1e-9)
    if model == "rule":
        record = next(r for r in rows("Testing_summary") if r["method"] == model)
        verify("pooled summary", auc, float(record["pooled"]), 1e-12)
