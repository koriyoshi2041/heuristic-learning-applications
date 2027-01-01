"""Replay actual JS cuts; cross-check small random jobs with exhaustive grid subdivision."""

import csv, json, random, subprocess, sys
from collections import Counter
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parent
SEED = 413075
D = lambda x: Decimal(str(x))


def num(v, u):
    a = D(v) / u
    assert a == int(a), (v, u)
    return int(a)


def verify(job, output, unit):
    q = lambda x: num(x, unit)
    stock = job["stock"]
    k, e = q(stock["kerf"]), q(stock["edgeTrim"])
    W, H = q(stock["width"]) - 2 * e, q(stock["height"]) - 2 * e
    demand = Counter({i: p["quantity"] for i, p in enumerate(job["parts"])})
    found = Counter()
    scraps = []
    length = cuts = thin = 0
    for page, sheet in enumerate(output["plans"]):
        # The currently available rectangles are the only legal operands of the next cut.
        live = {(e, e, W, H)}
        used = dust = 0
        for c in sheet["cuts"]:
            box = tuple(map(q, c["rect"]))
            assert box in live, (box, live)
            live.remove(box)
            assert c["axis"] in ("X", "Y")
            x, y, w, h = box
            vertical = c["axis"] == "X"
            d = q(c["at"]) - (x if vertical else y)
            span, L = (w, h) if vertical else (h, w)
            assert 0 < d < span and q(c["length"]) == L
            kerf = min(k, span - d)
            assert q(c["kerf_used"]) == kerf
            left = span - d - kerf
            live.add((x, y, d, h) if vertical else (x, y, w, d))
            if left:
                live.add((x + d + k, y, left, h) if vertical else (x, y + d + k, w, left))
            cuts += 1
            length += L
            thin += int(kerf < k)
            dust += L * kerf
        for p in sheet["parts"]:
            box = tuple(q(p[key]) for key in ("x", "y", "width", "height"))
            assert box in live
            live.remove(box)
            i = p["index"]
            orig = job["parts"][i]
            assert isinstance(p["rotated"], bool) and (not p["rotated"] or orig["canRotate"])
            a, b = q(orig["width"]), q(orig["height"])
            assert box[2:] == ((b, a) if p["rotated"] else (a, b))
            used += a * b
            found[i] += 1
            assert p["id"] == f"{orig.get('id', 'item-' + str(i + 1))}-{found[i]}"
        for scrap in sheet["free"]:
            size = tuple(map(q, scrap))
            assert size in live
            live.remove(size)
            scraps.append((page, size))
            used += size[2] * size[3]
        assert not live and dust + used == W * H
    assert found == demand
    assert cuts == output["cuts"] and length == q(output["travel"])
    best = max((w * h for _, (_, _, w, h) in scraps), default=0)
    assert best == num(output["area"], unit * unit)
    biggest = tuple(map(q, output["largest"]))
    if best:
        assert (output["target"], biggest) in scraps and biggest[2] * biggest[3] == best
    else:
        assert output["target"] == -1 and biggest == (0, 0, 0, 0)
    return len(output["plans"]), best, cuts, thin


def oracle(job, unit):
    # No Pareto rectangles, no strip compression. Try every integer cut and
    # every distribution of individual items between the children and sheets.
    q = lambda x: num(x, unit)
    s = job["stock"]
    k, e = q(s["kerf"]), q(s["edgeTrim"])
    W, H = q(s["width"]) - 2 * e, q(s["height"]) - 2 * e
    parts = [
        (q(p["width"]), q(p["height"]), p["canRotate"])
        for p in job["parts"]
        for _ in range(p["quantity"])
    ]
    full = (1 << len(parts)) - 1
    A = [sum(w * h for i, (w, h, turn) in enumerate(parts) if m >> i & 1) for m in range(full + 1)]

    @lru_cache(None)
    def one(m, w, h):
        if not m:
            return w * h
        if A[m] > w * h:
            return -1
        best = -1
        if m.bit_count() == 1:
            u, v, t = parts[m.bit_length() - 1]
            for x, y in [(u, v)] + ([(v, u)] if t else []):
                if x <= w and y <= h:
                    best = max(best, 0, (w - x - k) * h, (h - y - k) * w)
            return best
        # The lowest-index part is in the first child, swapping children
        # simply reverses a cut. The far child may be entirely empty.
        a = m
        while a:
            b = m ^ a
            if a & (m & -m):
                for axis, (span, L) in enumerate(((w, h), (h, w))):
                    for d in range(1, span - k):
                        u = span - k - d
                        if A[a] > d * L or A[b] > u * L:
                            continue
                        x = one(a, d, h) if not axis else one(a, w, d)
                        if x < 0:
                            continue
                        y = one(b, u, h) if not axis else one(b, w, u)
                        if y >= 0:
                            best = max(best, x, y)
            a = (a - 1) & m
        return best

    @lru_cache(None)
    def forest(m):
        if not m:
            return 0, 0
        if one(m, W, H) >= 0:
            return 1, one(m, W, H)
        answer = (999, 0)
        a = (m - 1) & m
        while a:
            if a & (m & -m) and (x := one(a, W, H)) >= 0:
                count, y = forest(a ^ m)
                if (count + 1, -max(x, y)) < (answer[0], -answer[1]):
                    answer = count + 1, max(x, y)
            a = (a - 1) & m
        return answer

    result = forest(full)
    one.cache_clear()
    forest.cache_clear()
    return result


def sample():
    rng = random.Random(SEED)
    for i in range(160):
        q = D(rng.choice([1, 0.03125, 0.125, 0.2, 0.001, 7.5]))
        unit = lambda n: float(q * n)
        w, h = rng.randint(4, 10), rng.randint(4, 10)
        k, g = rng.randrange(3), rng.randrange(2)
        job = dict(
            stock=dict(
                width=unit(w + 2 * g), height=unit(h + 2 * g), kerf=unit(k), edgeTrim=unit(g)
            ),
            parts=[],
        )
        n = rng.randrange(1, 7)
        while n:
            a, b = rng.randint(1, w), rng.randint(1, h)
            turn = rng.choice([True, False])
            if turn and rng.randrange(2):
                a, b = b, a
            qty = rng.choice([1, 1, min(n, 2)])
            job["parts"].append(dict(width=unit(a), height=unit(b), quantity=qty, canRotate=turn))
            n -= qty
        yield f"random{i:03d}", job, q


def main():
    jobs = json.loads((WORK / "jobs.json").read_text())
    saved = json.loads((WORK / "plans.json").read_text())
    stored = {
        r["case"] + "_" + r["kerf_32"]: r for r in csv.DictReader((WORK / "results.csv").open())
    }
    assert set(saved) == set(jobs) and len(stored) == 3 * len(jobs)
    limits = {
        (p["case"], int(p["kerf_32"])): p for p in csv.DictReader((ROOT / "limits.csv").open())
    }
    inputs = {}
    expected = {}
    units = {}
    for name, source in jobs.items():
        for k in [4, 3, 5]:
            key = f"{name}_{k}"
            inputs[key] = dict(source, stock=dict(source["stock"], kerf=k / 32))
            units[key] = D(1) / 32
            if name == "B02":
                expected[key] = (1, 0)
            else:
                p = limits[name, k]
                expected[key] = (int(p["sheets"]), num(p["max_in2"], D(1) / 1024))
    for key, job, unit in sample():
        inputs[key] = job
        units[key] = unit
        expected[key] = oracle(job, unit)
    cmd = """const solve=require('./solver.js'),input=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
    let out={}; for(const key of Object.keys(input))out[key]=solve(input[key]);process.stdout.write(JSON.stringify(out));"""
    raw = subprocess.check_output(
        ["node", "-e", cmd], input=json.dumps(inputs), text=True, cwd=WORK
    )
    outputs = json.loads(raw)
    log = []
    for key, result in outputs.items():
        try:
            if key.endswith("_4"):
                assert result == saved[key[:-2]], "persisted plans.json differs"
            n, a, c, t = verify(inputs[key], result, units[key])
            assert (n, a) == expected[key], ((n, a), expected[key])
            if not key.startswith("random"):
                row = stored[key]
                for col, val in dict(
                    sheets=n,
                    width=result["largest"][2],
                    height=result["largest"][3],
                    area=result["area"],
                    cuts=c,
                    travel=result["travel"],
                    thin=t,
                    states=result["states"],
                ).items():
                    assert D(row[col]) == D(val), (key, col, row[col], val)
        except Exception:
            print(key, inputs[key], result)
            raise
        log.append(
            dict(
                case=key,
                length_unit=units[key],
                sheets=n,
                maximum_units2=a,
                cuts=c,
                thin_edge_cuts=t,
                oracle_sheets=expected[key][0],
                oracle_units2=expected[key][1],
            )
        )
    assert len(log) == len(inputs)
    with (ROOT / "js_audit.csv").open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=list(log[0]))
        w.writeheader()
        w.writerows(log)
    for random_case in (False, True):
        rows = [r for r in log if r["case"].startswith("random") == random_case]
        print(
            "random" if random_case else "fixtures",
            len(rows),
            "certified; cuts",
            sum(r["cuts"] for r in rows),
            "thin",
            sum(r["thin_edge_cuts"] for r in rows),
            "sheets",
            dict(Counter(r["sheets"] for r in rows)),
        )


if __name__ == "__main__":
    main()
