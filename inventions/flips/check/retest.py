"""Test the revised allocation search against all centres on *new* polygons."""

import random
from unseen import HERE, create_graph, generate, shortest
from free import run
import json, csv

seed = 202701011119
rng = random.Random(seed)
graphs = {n: create_graph(n) for n in range(6, 10)}
cases = [generate(rng, n, t, graphs[n][0]) for n in graphs for t in range(12)]
results = []
for a in cases:
    results.append(run(a["instance"]))
# All new instances and solver outputs are frozen before computing ground truth.
(HERE / "retest.json").write_text(
    json.dumps(dict(seed=seed, cases=cases, results=results), separators=(",", ":"))
)
rows = []
for a, r in zip(cases, results):
    n = len(a["instance"]["points_x"])
    states, G = graphs[n]
    paths = [shortest(G, i) for i in a["state_ids"]]
    expect = min(
        (sum(d[j] for d, c in paths), sum(c[j] for d, c in paths)) for j in range(len(states))
    )
    assert expect == (r["rounds"], r["reassigned"])
    rows.append(
        [r["uid"], n, *expect, r["rounds"], r["initial"], r["fixed"], r["reassigned"], r["types"]]
    )
with (HERE / "retest.csv").open("w") as f:
    w = csv.writer(f)
    w.writerow("uid n bfs_rounds bfs_flips rounds first fixed reassigned vectors".split())
    w.writerows(rows)
print(
    "Sums",
    [sum(r[i] for r in rows) for i in range(2, 8)],
    "improved cases",
    sum(r[6] > r[7] for r in rows),
)
