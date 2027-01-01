"""Independent impossibility test. Add one flexible rectangle strictly above the claim."""

import csv, json
from pathlib import Path
from functools import lru_cache
from itertools import combinations

ROOT = Path(__file__).resolve().parent


def possible(job, kerf, target):
    W, H = (v - 2 * job["trim"] for v in job["stock"])
    sizes = job["pieces"]
    types = tuple(i for i, s in enumerate(sizes) for _ in range(s["quantity"]))

    @lru_cache(None)
    def splits(parts):
        # enumerate proper left children including the empty left group for a labeled leaf
        results = set()
        for n in range(len(parts)):
            for seq in combinations(range(len(parts)), n):
                left = tuple(parts[i] for i in seq)
                right = tuple(p for i, p in enumerate(parts) if i not in seq)
                results.add((left, right))
        return sorted(results)

    @lru_cache(None)
    def boxes(parts, special):
        # A positive integer pair means this whole set fits a box of that size.
        # The reserved leaf, if present, is on the left side of each split.
        area = sum(sizes[i]["w"] * sizes[i]["h"] for i in parts) + target * special
        if area > W * H:
            return ()
        if not parts:
            if not special:
                return ((0, 0),)
            return tuple((w, (target + w - 1) // w) for w in range((target + H - 1) // H, W + 1))
        if len(parts) == 1 and not special:
            p = sizes[parts[0]]
            a, b = p["w"], p["h"]
            return tuple(
                (x, y) for x, y in [(a, b)] + ([(b, a)] if p["turn"] else []) if x <= W and y <= H
            )
        width_to_height = {}
        for first, second in splits(parts):
            if not special and (not first or first > second):
                continue
            r = boxes(second, False)
            if not r:
                continue
            for a, b in boxes(first, special):
                for u, v in r:
                    x = a + kerf + u
                    if x <= W and max(b, v) < width_to_height.get(x, H + 1):
                        width_to_height[x] = max(b, v)
                    x = max(a, u)
                    if b + kerf + v < width_to_height.get(x, H + 1):
                        width_to_height[x] = b + kerf + v
        best = H + 1
        retained = []
        for w, h in sorted(width_to_height.items()):
            if h < best:
                retained.append((w, h))
                best = h
        return tuple(retained)

    assignments = [(types, ())]
    if job["sheets"] == 2:
        assignments += splits(types)
    found = any(boxes(b, False) and boxes(a, True) for a, b in assignments)
    boxes.cache_clear()
    splits.cache_clear()
    return found


def main():
    certs = json.loads((ROOT / "witness.json").read_text())
    out = []
    for key, case in certs.items():
        if case["status"] != "optimal":
            continue
        x, y = case["size"]
        a = x * y
        if a:
            assert possible(case["job"], case["kerf"], a), key
        feasible = possible(case["job"], case["kerf"], a + 1)
        assert not feasible, key
        out.append(
            dict(
                key=key,
                optimum_units2=a,
                tested_units2=a + 1,
                can_fit_claim=bool(a),
                can_fit_larger=feasible,
            )
        )
    with (ROOT / "upper.csv").open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=out[0].keys())
        wr.writeheader()
        wr.writerows(out)
    print("Rejected all", len(out), "strictly larger flexible rectangles.")


if __name__ == "__main__":
    main()
