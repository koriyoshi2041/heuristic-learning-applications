"""Exact guillotine offcut frontier for the six SawNest orders. Integer 1/32 inch."""

from itertools import product
from pathlib import Path
import csv, json, sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "sources"
SCALE = 32
NAMES = ("B01", "P01", "P02", "P03", "P04", "P05")
GAUGES = (3, 4, 5)


def units(x):
    assert int(x * SCALE) == x * SCALE
    return int(x * SCALE)


def read_jobs():
    fixtures = json.loads((ROOT.parent / "jobs.json").read_text())
    jobs = {}
    for name in NAMES:
        case = fixtures[name]
        stock = case["stock"]
        jobs[name] = dict(
            stock=[units(stock["width"]), units(stock["height"])],
            trim=units(stock["edgeTrim"]),
            sheets=case["expected"]["sheets"],
            pieces=[
                dict(
                    id=m["id"],
                    quantity=m["quantity"],
                    w=units(m["width"]),
                    h=units(m["height"]),
                    turn=m["canRotate"],
                )
                for m in case["parts"]
            ],
        )
    return jobs


def partitions(state):
    for a in product(*(range(c + 1) for c in state)):
        if any(a):
            yield a, tuple(i - j for i, j in zip(state, a))


def front(d, maximize=False):
    # Sort by width, keep only record heights. Retain one witness per point.
    best = None
    out = {}
    for pt in sorted(d, reverse=maximize):
        h = pt[1]
        if best is None or (h > best if maximize else h < best):
            out[pt] = d[pt]
            best = h
    return out


def expand(tree, w, h, k):
    # Convert a symbolic packing certificate into an executable slicing tree.
    if tree is None:
        return "offcut"
    if tree[0] == "piece":
        _, label, a, b = tree
        assert a <= w and b <= h
        out = label
        if b < h:
            out = ["Y", b, out, "offcut" if h - b > k else None]
        if a < w:
            out = ["X", a, out, "offcut" if w - a > k else None]
        return out
    axis, first, left, right = tree
    if axis == "X":
        return ["X", first, expand(left, first, h, k), expand(right, w - first - k, h, k)]
    return ["Y", first, expand(left, w, first, k), expand(right, w, h - first - k, k)]


def optimum(job, k):
    assert k >= 0 and job["sheets"] in (1, 2)
    W, H = (x - 2 * job["trim"] for x in job["stock"])
    parts = job["pieces"]
    all_items = tuple(p["quantity"] for p in parts)
    zero = (0,) * len(parts)
    states = sorted(product(*(range(n + 1) for n in all_items)), key=sum)
    # A[state] contains the nondominated occupied bounding rectangles.
    # B[state] contains the largest rectangular cavities after peeling off state.
    # A tuple stored in B is the root-to-cavity list of removed siblings.
    A = {zero: {(0, 0): None}}
    B = {zero: {(W, H): ()}}
    for s in states[1:]:
        cand = {}
        if sum(s) == 1:
            item = parts[s.index(1)]
            a, b = item["w"], item["h"]
            for w, h in [(a, b)] + ([(b, a)] if item["turn"] else []):
                if w <= W and h <= H:
                    cand[w, h] = ("piece", item["id"], w, h)
        else:
            for a, b in partitions(s):
                if a > b:
                    continue  # excludes the empty second subproblem
                for (u, v), t in A[a].items():
                    for (x, y), q in A[b].items():
                        if u + x + k <= W:
                            cand.setdefault((u + x + k, max(v, y)), ("X", u, t, q))
                        if v + y + k <= H:
                            cand.setdefault((max(u, x), v + y + k), ("Y", v, t, q))
        A[s] = front(cand)
        spaces = {}
        for removed, earlier in partitions(s):
            for (w, h), prior in B[earlier].items():
                for (u, v), tree in A[removed].items():
                    if v <= h and w > u + k:
                        spaces.setdefault((w - u - k, h), prior + (("X", u, tree),))
                    if u <= w and h > v + k:
                        spaces.setdefault((w, h - v - k), prior + (("Y", v, tree),))
        B[s] = front(spaces, True)
    choices = {}
    feasible = None
    for s in states:
        rest = tuple(i - j for i, j in zip(all_items, s))
        if (job["sheets"] == 1 and rest != zero) or not A[rest]:
            continue
        secondary = next(iter(A[rest].values()))
        if A[s]:
            feasible = [next(iter(A[s].values()))]
            if job["sheets"] == 2:
                feasible.append(secondary)
        for size, chain in B[s].items():
            choices.setdefault(size, (chain, secondary))
    envelope = front(choices, True)
    proof = dict(
        states=len(states),
        occupied_points=sum(map(len, A.values())),
        cavity_points=sum(map(len, B.values())),
        frontier=[list(p) for p in envelope],
    )
    if not feasible:
        return dict(status="infeasible", proof=proof)
    if envelope:
        best = max(envelope, key=lambda p: (p[0] * p[1], min(p), p))
        path, other = envelope[best]
        main = None
        for axis, d, subtree in reversed(path):
            main = (axis, d, subtree, main)
        forest = [main]
        if job["sheets"] == 2:
            forest.append(other)
    else:
        best = (0, 0)
        forest = feasible
    return dict(
        status="optimal", size=best, forest=[expand(t, W, H, k) for t in forest], proof=proof
    )


def saw_reference(k):
    # Call the existing local Python baseline in memory. All I/O stays in verify/.
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(SOURCE))
    import baseline

    tests = baseline.cases()
    results = {}
    for case in tests.values():
        case["stock"]["kerf"] = k / SCALE
    for name in NAMES:
        case = tests[name]
        sheets, _, _ = baseline.solve(case)
        largest = max((w * h for sheet in sheets for x, y, w, h in sheet.free), default=0)
        results[name] = (len(sheets), largest)
    return results


def main():
    from replay import inspect

    jobs = read_jobs()
    rows = []
    archive = {}
    for k in GAUGES:
        baseline = saw_reference(k)
        for name, job in jobs.items():
            key = f"{name}_{k}"
            record = optimum(job, k)
            archive[key] = dict(job=job, kerf=k, **record)
            row = dict(
                case=name,
                kerf_32=k,
                sheets=job["sheets"],
                status=record["status"],
                max_in2="",
                w_in="",
                h_in="",
                baseline_sheets=baseline[name][0],
                baseline_in2=baseline[name][1],
                gain_in2="",
                cuts="",
                travel_in="",
                thin_edge_cuts="",
                frontier_points=len(record["proof"]["frontier"]),
            )
            if record["status"] == "optimal":
                check = inspect(archive[key])
                w, h = record["size"]
                max_area = w * h / SCALE**2
                row.update(
                    w_in=w / SCALE,
                    h_in=h / SCALE,
                    max_in2=max_area,
                    cuts=check["cuts"],
                    travel_in=check["travel"] / SCALE,
                    thin_edge_cuts=check["thin"],
                )
                if baseline[name][0] == job["sheets"]:
                    assert max_area >= baseline[name][1]
                    row["gain_in2"] = max_area - baseline[name][1]
            rows.append(row)
    (ROOT / "witness.json").write_text(json.dumps(archive, ensure_ascii=False, indent=1) + "\n")
    with (ROOT / "limits.csv").open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print((ROOT / "limits.csv").read_text())


if __name__ == "__main__":
    main()
