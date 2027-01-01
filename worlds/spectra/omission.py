"""Hold out all cuts and instruments of TS-10A, and test which followups disqualify a maple explanation."""

from examples import mimic, labels
from engine import *
import csv, itertools, json
from scipy.spatial import ConvexHull

H = np.array([".ts-10a." in x for x in N])
test = H & np.array([".coarse." in x for x in N])
K = EXT & ~H
m = A[K]
V = A[test]
B = RED + (700, 730)
y = np.vstack([m, MAPLE])
names = np.r_[N[K], np.array(["maple"])]


def interval(t, eps):
    u = y[:, ix(B)].T
    a = t[ix(B)]
    n = len(m)
    z = []
    for s in (1, -1):
        r = lp(np.r_[np.zeros(n), s], np.r_[u, -u], np.r_[a, -a] + eps, [np.ones(n + 1)], [1])
        assert np.abs(r.x @ u.T - a).max() < eps + 1e-7
        z.append([r.x[-1], labels(names, r.x)])
    return z


def main():
    assert H.sum() == 6 and test.sum() == 2
    summary = {}
    for k, t in zip(N[test], V):
        e0, a = mimic(m, t, B)
        e1, b = mimic(y, t, B)
        summary[k] = dict(
            bands=B,
            geology=e0,
            with_maple=e1,
            exact=interval(t, 0.0),
            at_005=interval(t, 0.005),
            full=mimic(y, t, tuple(X))[0],
            restored=mimic(A[EXT], t, B)[0],
        )
        print(k, e0, e1, summary[k]["at_005"][0][0], summary[k]["restored"], flush=True)
    (D / "ts10a.json").write_text(json.dumps(summary, indent=2) + "\n")
    cand = valid(B)
    with (D / "ts10a.csv").open("w") as h:
        w = csv.writer(h)
        w.writerow(["extra_1_nm", "extra_2_nm", "Beckman_error", "Perkin_error"])
        for n in (1, 2):
            vals = []
            for p in itertools.combinations(cand, n):
                if n == 2 and p[1] - p[0] < 20:
                    continue
                score = [mimic(y, t, B + p)[0] for t in V]
                vals.append((min(score), p, score))
                w.writerow([p[0], "" if n == 1 else p[1], *score])
            print(
                n,
                len(vals),
                max(vals),
                sum(s > 0.005 + 1e-8 for s, p, e in vals),
                [max(e[k] for _, p, e in vals) for k in range(2)],
                flush=True,
            )


if __name__ == "__main__":
    main()
