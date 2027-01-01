"""All admissible fixed pairs under the same budget, same class and rock exclusion."""

from follow import *
from pathlib import Path
from time import perf_counter


def static(tests, b, eps=0.005, library=M):
    # Add the error cube to each extreme material, then take the convex hull.
    m = library[:, ix(b)]
    n = tests[:, ix(b)]
    corners = np.array(list(itertools.product([-eps, eps], repeat=4)))
    v = m[ConvexHull(m).vertices]
    poly = ConvexHull((v[:, None, :] + corners[None, :, :]).reshape((-1, 4)))
    H = np.unique(poly.equations.round(11), axis=0)
    out = np.zeros(len(n), dtype=bool)
    for block in np.array_split(H, max(1, len(H) // 120)):
        out |= (n @ block[:, :-1].T + block[:, -1] > 1e-8).any(axis=1)
    return out


if __name__ == "__main__":
    start = perf_counter()
    tt, V = cases(False)
    initial = reject(V, RED)
    cases0 = [r for r, k in zip(tt, initial) if not k]
    v = V[~initial]
    a = list(csv.DictReader((D / "decision.csv").open()))
    assert len(v) == len(a) == 4436
    gen = np.array([str(N[i]).split(".")[2] for i, j, r in cases0])
    rocks = np.array([j for i, j, r in cases0])
    old = np.array([int(t["outcome_first3"]) for t in a])
    pairs0 = sorted(
        (int(t["nm1"]), int(t["nm2"])) for t in csv.DictReader((D / "pairs.csv").open())
    )
    assert len(set(pairs0)) == 1178
    pairs0.sort(key=lambda p: abs(p[0] - 700) + abs(p[1] - 730))
    zz = []
    for i, p in enumerate(pairs0):
        z = static(v, RED + p)
        if i < 8 or i % 150 == 0:
            print(i, p, z.sum(), round(perf_counter() - start, 1), flush=True)
        zz.append(z)
    zz = np.array(zz).T
    counts = zz.sum(axis=0)
    best = counts.argmax()
    print("post-hoc top", [(pairs0[i], counts[i]) for i in counts.argsort()[::-1][:10]], flush=True)
    pred = np.full(len(v), -1)
    for cat in sorted(set(gen)):
        test = gen == cat
        train = (~test) & ~np.isin(rocks, rocks[test])
        win = np.argmax(zz[train].sum(axis=0))
        pred[test] = win
    assigned = zz[np.arange(len(v)), pred].astype(int)
    print(
        "held out",
        assigned.sum(),
        np.unique(pred, return_counts=True),
        sum(old > assigned),
        sum(old < assigned),
        flush=True,
    )
    for p in set(
        [pairs0[best], (690, 720), (700, 730), (700, 740)] + [pairs0[j] for j in set(pred)]
    ):
        assert (zz[:, pairs0.index(p)] == reject(v, RED + p)).all()
    with (D / "fixed_pairs.csv").open("w") as h:
        w = csv.writer(h)
        w.writerow(["nm1", "nm2", "rejected", "selected_in_n_scenes"])
        w.writerows([*pairs0[i], counts[i], sum(pred == i)] for i in counts.argsort()[::-1])
    with (D / "heldout_pairs.csv").open("w") as h:
        w = csv.writer(h)
        w.writerow(["decision_row", "group", "nm1", "nm2", "fixed", "adaptive"])
        w.writerows([i + 2, gen[i], *pairs0[pred[i]], assigned[i], old[i]] for i in range(len(v)))
