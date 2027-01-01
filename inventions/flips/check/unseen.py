"""Exhaustive convex-polygon reference graph for blind, generated replay cases."""

import sys, os, json, random, csv
from collections import deque, defaultdict
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.dont_write_bytecode = True
SEED = 2027010106


@lru_cache(None)
def triangulations(lo, hi):
    # For the root edge (lo,hi), try each possible third vertex.
    if hi == lo + 1:
        return (frozenset(),)
    return tuple(
        L | R | {(lo, k, hi)}
        for k in range(lo + 1, hi)
        for L in triangulations(lo, k)
        for R in triangulations(k, hi)
    )


def create_graph(n):
    states = triangulations(0, n - 1)
    edges = [frozenset(e for face in T for e in combinations(face, 2)) for T in states]
    index = {s: i for i, s in enumerate(edges)}
    assert len(index) == len(states) == comb(2 * n - 4, n - 2) // (n - 1)
    graph = []
    for i, faces in enumerate(states):
        incident = defaultdict(list)
        for f in faces:
            for e in combinations(f, 2):
                incident[e].append(f)
        options = []
        for e, adjacent in incident.items():
            if len(adjacent) == 1:
                continue
            left, right = adjacent
            diagonal = tuple(sorted(set(left) ^ set(right)))
            options.append((e, diagonal, left, right))
        assert len(options) == n - 3
        neighbors = {}
        for size in range(1, len(options) + 1):
            for batch in combinations(options, size):
                # Independent choices must consume two distinct faces per flip.
                if len({t for _, _, p, q in batch for t in (p, q)}) != 2 * size:
                    continue
                out = (edges[i] - {e for e, _, _, _ in batch}) | {d for _, d, _, _ in batch}
                j = index[out]
                assert i != j and j not in neighbors
                neighbors[j] = size
        graph.append(neighbors)
    assert all(
        graph[j].get(i) == weight for i, row in enumerate(graph) for j, weight in row.items()
    )
    return edges, graph


def shortest(graph, source):
    # BFS layers give minimum hops. All parents in layer d-1 are processed
    # before a vertex in layer d is popped, so tie costs are final by then.
    dist = [None] * len(graph)
    work = [None] * len(graph)
    dist[source] = work[source] = 0
    q = deque([source])
    while q:
        i = q.popleft()
        for j, w in graph[i].items():
            if dist[j] is None:
                dist[j] = dist[i] + 1
                work[j] = work[i] + w
                q.append(j)
            elif dist[j] == dist[i] + 1:
                work[j] = min(work[j], work[i] + w)
    assert None not in dist
    return dist, work


def exact_work(graph, start, depth):
    # Separate DP for exactly d rounds, independent of the BFS tie-break.
    cur = {start: 0}
    for _ in range(depth):
        nxt = {}
        for v, cost in cur.items():
            for w, ops in graph[v].items():
                nxt[w] = min(nxt.get(w, 10**6), cost + ops)
        cur = nxt
    return cur


def generate(rng, n, trial, states):
    k = 2 + ((n - 6) * 8 + trial) % 5
    selected = rng.sample(range(len(states)), k)
    ids = list(range(n))
    rng.shuffle(ids)
    # Strict convexity follows from y=x^2 followed by an invertible affine map.
    xs = sorted(rng.sample(range(-25, 26), n))
    skew = rng.randint(-4, 4)
    sx = rng.choice([-1, 1])
    sy = rng.choice([-1, 1])
    pts = [None] * n
    for i, x in enumerate(xs):
        pts[ids[i]] = [sx * x + skew * x * x, sy * x * x]
    mapped = [sorted([sorted([ids[u], ids[v]]) for u, v in states[j]]) for j in selected]
    obj = dict(
        content_type="CGSHOP2026_Instance",
        instance_uid=f"convex_{n}_{trial:02}",
        points_x=[p[0] for p in pts],
        points_y=[p[1] for p in pts],
        triangulations=mapped,
    )
    return dict(instance=obj, ccw_or_reverse=ids, state_ids=selected)


def checked_case(case, states, graph, truth, Family, Geometry):
    obj = case["instance"]
    selected = case["state_ids"]
    ids = case["ccw_or_reverse"]
    n = len(ids)
    k = len(selected)
    cost = [sum(truth[i][0][v] for i in selected) for v in range(len(states))]
    minimum = min(cost)
    centers = [v for v, z in enumerate(cost) if z == minimum]
    free_ops = min(sum(truth[i][1][v] for i in selected) for v in centers)
    family = Family(obj)
    predicted, (c0, p0) = family.optimum()
    depths = list(map(len, p0))
    c1, p1 = family.solve(list(range(k)), depths, tight=True)
    serial = json.loads(json.dumps([c0, p0, c1, p1]))
    geom = Geometry(obj)

    def replay(c, p):
        stat, end = geom.replay(p)
        assert end == geom.parse(c)
        inverse = {v: i for i, v in enumerate(ids)}
        vertex = states.index(frozenset(tuple(sorted((inverse[x], inverse[y]))) for x, y in end))
        return vertex, stat["flips"]

    first, old = replay(*serial[:2])
    final, new = replay(*serial[2:])
    # A globally shortest sum of depths requires shortest paths on all arms.
    # Check that directly, and also minimize over exact-depth walks via DP.
    admissible = [v for v in centers if [truth[i][0][v] for i in selected] == depths]
    dp = [exact_work(graph, i, d) for i, d in zip(selected, depths)]
    feasible = set.intersection(*(set(row) for row in dp))
    conditional = min(sum(row[v] for row in dp) for v in feasible)
    primary_ok = predicted == minimum == sum(depths)
    if primary_ok:
        assert set(admissible) == feasible
        assert min(sum(truth[i][1][v] for i in selected) for v in feasible) == conditional
    secondary_ok = (
        conditional == new
        and first in feasible
        and final in feasible
        and list(map(len, p1)) == depths
    )
    case.update(
        best_centers=centers,
        depths=depths,
        initial_center=c0,
        initial_paths=p0,
        final_center=c1,
        final_paths=p1,
    )
    return dict(
        instance_uid=obj["instance_uid"],
        n=n,
        m=k,
        n_states=len(graph),
        graph_edges=sum(map(len, graph)) // 2,
        bfs_rounds=minimum,
        program_rounds=predicted,
        depths=" ".join(map(str, depths)),
        initial_flips=old,
        program_flips=new,
        exact_fixed_depth_flips=conditional,
        best_all_depth_flips=free_ops,
        count_best_centers=len(centers),
        admissible_centers=len(feasible),
        rounds_ok=int(primary_ok),
        flips_ok=int(secondary_ok),
    )


def main():
    rng = random.Random(SEED)
    graphs = {n: create_graph(n) for n in range(6, 10)}
    cases = [generate(rng, n, t, graphs[n][0]) for n in graphs for t in range(8)]
    # Freeze all inputs, then call the program under test.
    from program import Family
    from verify import Geometry

    rows = []
    for n, (states, graph) in graphs.items():
        truth = {i: shortest(graph, i) for i in range(len(graph))}
        for case in cases:
            if len(case["ccw_or_reverse"]) == n:
                rows.append(checked_case(case, states, graph, truth, Family, Geometry))
        print("polygon", n, "states", len(states), "edges", sum(map(len, graph)) // 2, flush=True)
    out = HERE / "unseen.csv"
    with out.open("w", newline="") as f:
        wr = csv.DictWriter(f, rows[0].keys())
        wr.writeheader()
        wr.writerows(rows)
    (HERE / "unseen.json").write_text(
        json.dumps(dict(seed=SEED, cases=cases), separators=(",", ":")) + "\n"
    )
    failed = [r for r in rows if not r["rounds_ok"] or not r["flips_ok"]]
    print("Failures", failed)
    print(
        "Totals",
        {
            k: sum(r[k] for r in rows)
            for k in ["bfs_rounds", "initial_flips", "program_flips", "best_all_depth_flips"]
        },
    )
    print(
        "Better depth assignment exists in",
        sum(r["program_flips"] > r["best_all_depth_flips"] for r in rows),
        "cases",
    )
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    if hasattr(os, "nice"):
        os.nice(10)
    main()
