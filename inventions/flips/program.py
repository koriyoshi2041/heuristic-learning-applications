"""Median of several meshes under parallel flips. Integer geometry, SAT for packing."""

from pathlib import Path
from itertools import combinations
from collections import defaultdict
import json, sys, math, time

ROOT = Path(__file__).resolve().parent
from pysat.solvers import Solver


def edge(a, b):
    return (a, b) if a < b else (b, a)


def tri(a, b, c):
    return tuple(sorted([a, b, c]))


def sides(t):
    return tuple(combinations(t, 2))


def edges(ts):
    return {e for t in ts for e in sides(t)}


class Family:
    def __init__(self, obj):
        self.x = obj["points_x"]
        self.y = obj["points_y"]
        self.uid = obj["instance_uid"]
        self.n = len(self.x)
        self.f = [self.faces(sorted(edge(*e) for e in g)) for g in obj["triangulations"]]
        self.m = len(self.f[0])
        self.reach = [[z] for z in self.f]
        self.steps = [[] for _ in self.f]
        self.log = []
        self.budget = 550000

    def det(self, a, b, c):
        x, y = self.x, self.y
        return (x[b] - x[a]) * (y[c] - y[a]) - (x[c] - x[a]) * (y[b] - y[a])

    def cross(self, a, b, c, d):
        D = self.det
        return D(a, b, c) * D(a, b, d) < 0 and D(c, d, a) * D(c, d, b) < 0

    def faces(self, lines):
        adj = defaultdict(set)
        for a, b in lines:
            adj[a].add(b)
            adj[b].add(a)
        out = set()
        for a, b in lines:
            for c in adj[a] & adj[b]:
                if c <= b:
                    continue
                ab = self.det(a, b, c)
                if ab == 0:
                    continue
                for v in adj[a] - {b, c}:
                    if (
                        self.det(a, b, v) * ab > 0
                        and self.det(b, c, v) * ab > 0
                        and self.det(c, a, v) * ab > 0
                    ):
                        break
                else:
                    out.add((a, b, c))
        assert edges(out) == set(lines) and len(out) == len(lines) - self.n + 1
        return out

    def grow(self, i, limit):
        # Reachability over-approximation: allow two incident faces even if
        # their individual histories might not yet be mutually consistent.
        while len(self.reach[i]) <= limit:
            ts = self.reach[i][-1]
            nxt = set(ts)
            options = []
            by = defaultdict(list)
            for a, b, c in sorted(ts):
                by[a, b].append(c)
                by[a, c].append(b)
                by[b, c].append(a)
            for (a, b), pool in by.items():
                for c, d in combinations(pool, 2):
                    if not self.cross(a, b, c, d):
                        continue
                    # The two source triangles are empty. The diagonal
                    # change partitions the same convex region.
                    old = (tri(a, b, c), tri(a, b, d))
                    new = (tri(a, c, d), tri(b, c, d))
                    options.append((old, new, (a, b)))
                    nxt.update(new)
                    if len(options) > self.budget:
                        raise OverflowError("round size cap")
            self.steps[i].append(options)
            self.reach[i].append(nxt)

    def solve(self, which, depths, prune=True, tight=False):
        for i, d in zip(which, depths):
            self.grow(i, d)
        shared = set.intersection(*(self.reach[i][d] for i, d in zip(which, depths)))
        rec = {
            "inputs": list(which),
            "rounds": list(depths),
            "shared": len(shared),
            "vars": 0,
            "clauses": 0,
            "status": "domain",
        }
        self.log.append(rec)
        rec["tight"] = tight
        if len(shared) < self.m:
            return
        start = [self.f[i] for i, d in zip(which, depths) if d == 0]
        if any(t != shared for t in start):
            return
        domains = [[set(z) for z in self.reach[i][:d]] + [shared] for i, d in zip(which, depths)]
        opts = [[self.steps[i][t] for t in range(d)] for i, d in zip(which, depths)]
        raw = sum(len(o) for line in opts for o in line)
        rec["available"] = raw
        if prune:
            changed = True
            while changed:
                changed = False
                for j, d in enumerate(depths):
                    for t in reversed(range(d)):
                        a, b = domains[j][t : t + 2]
                        cur = opts[j][t]
                        ok = [
                            (p, q, e)
                            for p, q, e in cur
                            if p[0] in a and p[1] in a and q[0] in b and q[1] in b
                        ]
                        sa = a & b
                        sb = sa.copy()
                        for p, q, e in ok:
                            sa.update(p)
                            sb.update(q)
                        if len(sa) < self.m or len(sb) < self.m:
                            return
                        if t == 0 and len(sa) < len(a):
                            return
                        changed |= len(sa) < len(a) or len(sb) < len(b)
                        a.intersection_update(sa)
                        b.intersection_update(sb)
                        opts[j][t] = ok
        rec["retained"] = sum(len(o) for line in opts for o in line)
        counter = 0
        clauses = []
        records = []

        def var():
            nonlocal counter
            counter += 1
            return counter

        S = {f: var() for f in sorted(shared)}

        # Indicator per face, exact-one conditional incoming and outgoing arc.
        def cover(F, links):
            for f, v in F.items():
                z = links[f]
                clauses.append([-v] + z)
                clauses.extend([h * -1, v] for h in z)
                if len(z) <= 6:
                    clauses.extend([-x, -y] for x, y in combinations(z, 2))
                else:
                    tail = None
                    for h in z:
                        if tail:
                            clauses.append([-tail, -h])
                        if h != z[-1]:
                            v = var()
                            clauses.append([-h, v])
                            if tail:
                                clauses.append([-tail, v])
                            tail = v

        for j, (i, d) in enumerate(zip(which, depths)):
            layers = [{f: var() for f in sorted(a)} for a in domains[j][:-1]] + [S]
            clauses.extend([v] for v in layers[0].values())
            record = []
            for t in range(d):
                A, B = layers[t : t + 2]
                left = defaultdict(list)
                right = defaultdict(list)
                row = []
                for f in sorted(A.keys() & B.keys()):
                    h = var()
                    left[f].append(h)
                    right[f].append(h)
                for p, q, e in opts[j][t]:
                    if any(z not in A for z in p) or any(z not in B for z in q):
                        continue
                    h = var()
                    row.append((h, e))
                    for z in p:
                        left[z].append(h)
                    for z in q:
                        right[z].append(h)
                cover(A, left)
                cover(B, right)
                record.append(row)
            records.append(record)
        rec.update(vars=counter, clauses=len(clauses))
        with Solver(name="cadical195", bootstrap_with=clauses) as engine:
            if not engine.solve():
                rec["status"] = "UNSAT"
                return
            rec["status"] = "SAT"
            model = set(engine.get_model())
        if tight:
            # Preserve each branch length. Find the fewest diagonal operations.
            from collections import Counter

            simple = [edges(self.f[i]) for i in which]
            counts = Counter(e for T in simple for e in T)
            size = len(simple[0])
            lb = size * len(which) - sum(sorted(counts.values(), reverse=True)[:size])
            ops = [h for group in records for row in group for h, e in row]
            base = sum(h in model for h in ops)
            lo = lb
            hi = base
            rec.update(first=base, elementary_bound=lb)
            attempts = []
            from pysat.formula import WCNF
            from pysat.examples.rc2 import RC2

            problem = WCNF()
            problem.extend(clauses)
            restrict = tight == "subset"
            rec["subset"] = restrict
            for h in ops:
                if restrict and h not in model:
                    problem.append([-h])
                else:
                    problem.append([-h], weight=1)
            with RC2(problem, solver="g4", adapt=True, trim=2) as opt:
                m = opt.compute()
                assert m is not None
                model = set(m)
                hi = sum(h in model for h in ops)
                attempts.append((hi, True))
                assert hi == opt.cost and hi >= lo
                if not restrict:
                    lo = hi
            rec.update(tests=attempts, minimum=lo, found=hi)
        final = sorted(edges([f for f, v in S.items() if v in model]))
        paths = [[[e for v, e in r if v in model] for r in record] for record in records]
        return final, paths

    def pair(self, i, j, limit=10):
        for v in range(limit + 1):
            result = self.solve([i, j], (v // 2, v - v // 2))
            if result is not None:
                return v, result
        raise OverflowError("depth cap")

    def optimum(self, limit=24):
        k = len(self.f)
        if k == 2:
            return self.pair(0, 1, limit)
        # Metric constraints on every pair of branches. A median never needs
        # a branch longer than the best input-centred star score.
        D = [[0] * k for _ in range(k)]
        for i, j in combinations(range(k), 2):
            D[i][j] = D[j][i] = self.pair(i, j, limit)[0]
        self.metric = D
        hi = min(map(sum, D))
        if getattr(self, "enumerate_vectors", False):
            from enumerate_vectors import enumerate_all

            return enumerate_all(self, D, hi)
        from route import master

        return master(self, D, hi)


def solve(path, save=True, enum=False, subset=False, partners=False):
    obj = json.load(open(path))
    b = Family(obj)
    n = b.n
    b.enumerate_vectors = enum
    b.partners = partners
    ans, (target, paths) = b.optimum()
    before = paths
    z = list(map(len, paths))
    target, paths = b.solve(list(range(len(z))), z, tight="subset" if subset else True)
    uid = b.uid
    print(
        uid,
        "flips",
        b.log[-1]["first"],
        b.log[-1]["found"],
        "bound",
        b.log[-1]["minimum"],
        "optimum",
        ans,
        "depths",
        list(map(len, paths)),
        len(b.log),
        sum(t["vars"] for t in b.log),
        flush=True,
    )
    assert sum(map(len, paths)) == ans and all(row for seq in paths for row in seq)
    if save:
        d = ROOT / "solutions"
        s = dict(
            content_type="CGSHOP2026_Solution",
            instance_uid=uid,
            flips=paths,
            meta=dict(algorithm="face continuity", score=ans),
        )
        (d / (uid + ".solution.json")).write_text(json.dumps(s, separators=(",", ":")))
        record = dict(
            search=("partners" if partners else "vectors" if enum else "master"),
            metric=getattr(b, "metric", [[0, ans], [ans, 0]]),
            target=target,
            calls=b.log,
            initial_paths=before,
        )
        (d / (uid + ".record.json")).write_text(json.dumps(record, separators=(",", ":")))
    return ans


if __name__ == "__main__":
    import os

    for p in sys.argv[1:]:
        mode = os.environ.get("SECONDARY", "auto")
        # Keep large secondary searches bounded; primary solver is identical.
        subset = mode == "subset" or (
            mode == "auto"
            and (
                Path(p).name.startswith(
                    ("woc-45-random", "woc-60-", "woc-50-tsplib-887", "woc-45-tsplib-51")
                )
                or "_40_20." in str(p)
            )
        )
        solve(p, subset=subset, partners=os.environ.get("PARTNERS") == "1")
