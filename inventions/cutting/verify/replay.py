"""Check slicing trees without importing the optimizer or its frontier logic."""

import json, csv
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent


def inspect(case):
    job = case["job"]
    W, H = [z - 2 * job["trim"] for z in job["stock"]]
    k = case["kerf"]
    expected = {p["id"]: p for p in job["pieces"]}
    demand = Counter({label: p["quantity"] for label, p in expected.items()})
    seen = Counter()
    stats = Counter()
    scraps = []

    def visit(t, w, h):
        assert w > 0 and h > 0
        if t == "offcut":
            stats["scrap"] += w * h
            scraps.append((w, h))
        elif isinstance(t, str):
            item = expected[t]
            assert (w, h) == (item["w"], item["h"]) or (
                item["turn"] and (h, w) == (item["w"], item["h"])
            )
            stats["area"] += w * h
            seen[t] += 1
        else:
            axis, pos, a, b = t
            assert axis in ("X", "Y") and isinstance(pos, int)
            total, length = (w, h) if axis == "X" else (h, w)
            assert 0 < pos < total
            kerf = min(k, total - pos)
            stats["travel"] += length
            stats["cuts"] += 1
            stats["dust"] += length * kerf
            stats["thin"] += int(kerf < k)
            remain = total - pos - kerf
            visit(a, pos if axis == "X" else w, pos if axis == "Y" else h)
            if remain == 0:
                assert b is None
            else:
                visit(b, remain if axis == "X" else w, remain if axis == "Y" else h)

    assert len(case["forest"]) == job["sheets"]
    for tree in case["forest"]:
        visit(tree, W, H)
    assert seen == demand
    assert stats["dust"] + stats["area"] + stats["scrap"] == job["sheets"] * W * H
    x, y = case["size"]
    assert (x, y) in scraps or (x == y == 0 and not scraps)
    assert x * y == max((w * h for w, h in scraps), default=0)
    return stats


if __name__ == "__main__":
    a = json.loads((ROOT / "witness.json").read_text())
    for r in csv.DictReader((ROOT / "limits.csv").open()):
        key = r["case"] + "_" + r["kerf_32"]
        case = a[key]
        assert case["status"] == r["status"]
        if r["status"] != "optimal":
            continue
        stats = inspect(case)
        x, y = case["size"]
        assert x * y == float(r["max_in2"]) * 1024 and stats["cuts"] == int(r["cuts"])
        assert stats["travel"] == float(r["travel_in"]) * 32
        print(key, "verified")
