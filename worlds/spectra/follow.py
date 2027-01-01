"""An observation policy learned from counterexamples, verified by expanded convex hulls."""

from engine import *
from examples import mimic
from scipy.spatial import ConvexHull
import csv, itertools, hashlib, json

pairs = [(690, 720), (710, 740), (640, 750), (460, 560), (700, 740), (700, 750)]
M = A[EXT]
fractions = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]


def cases(dev):
    if dev:
        veg = [
            next(i for i, n in enumerate(N) if n.startswith("UV|" + name))
            for name in ("Maple_", "Aspen_Leaf-A", "Oak_Oak-Leaf-1", "Blue_Spruce_", "Lawn_Grass_")
        ]
        basis = list(itertools.product(veg, np.flatnonzero(select("US"))))
    else:
        rocks = np.flatnonzero(select("ER"))
        basis = [
            (i, rocks[int(hashlib.sha256(str(N[i]).encode()).hexdigest(), 16) % len(rocks)])
            for i in np.flatnonzero(select("EV"))
        ]
    ids = [(i, j, f) for i, j in basis for f in fractions]
    return ids, np.array([f * A[i] + (1 - f) * A[j] for i, j, f in ids])


def reject(spectra, b, eps=0.005):
    q = ix(b)
    m = M[:, q]
    verts = m[ConvexHull(m).vertices]
    corners = np.array(list(itertools.product([-eps, eps], repeat=len(b))))
    p = (verts[:, None, :] + corners[None, :, :]).reshape(-1, len(b))
    hull = ConvexHull(p)
    H = np.unique(hull.equations.round(11), axis=0)
    v = spectra[:, q]
    out = np.zeros(len(v), dtype=bool)
    for i in range(0, len(H), 120):
        h = H[i : i + 120]
        out |= (v @ h[:, :-1].T + h[:, -1] > 1e-8).any(axis=1)
    for i in [2, 28, 43, 89, 146, 607, 2003, len(spectra) - 1]:
        ve = mimic(M, spectra[i], b)[0]
        assert (ve > eps + 1e-8) == out[i]
    return out


def features(v):
    x, y = v[:, ix(RED)].T
    return {"brightness": (x + y) / 2, "rise": y - x, "red": x, "nir": y, "ndvi": (y - x) / (y + x)}


def learn(v, z):
    base = int(z.sum(0).argmax())
    best = (int(z[:, base].sum()), "red", -1.0, base, base)
    for name, x in features(v).items():
        order = np.argsort(x)
        y = x[order]
        levels = np.flatnonzero(y[:-1] < y[1:])
        levels = levels[(levels >= 7) & (levels < len(x) - 8)]
        if len(levels) == 0:
            continue
        sums = np.cumsum(z[order], axis=0)
        left = sums[levels]
        right = sums[-1] - left
        wins = left.max(axis=1) + right.max(axis=1)
        i = int(wins.argmax())
        at = levels[i]
        cut = (y[at] + y[at + 1]) / 2
        if wins[i] > best[0]:
            best = (int(wins[i]), name, float(cut), int(left[i].argmax()), int(right[i].argmax()))
    return base, best


def run():
    d, u = cases(True)
    t, v = cases(False)
    allv = np.vstack([u, v])
    start = reject(allv, RED)
    z = np.array([reject(allv, RED + p) for p in pairs]).T
    assert (z[start]).all()
    nv = len(u)
    unknown = ~start[:nv]
    base, best = learn(u[unknown], z[:nv][unknown])
    score, key, cut, lo, hi = best
    print("dev fixed", base, "chosen", best, flush=True)
    pick = np.where(features(allv)[key] < cut, lo, hi)
    policy = z[np.arange(len(z)), pick]
    label = ["+".join(map(str, p)) for p in pairs]
    with (D / "follow.csv").open("w") as h:
        w = csv.writer(h)
        w.writerow(
            [
                "set",
                "vegetation",
                "background",
                "fraction",
                "R670",
                "R850",
                "initial",
                *label,
                "choice",
                "result",
            ]
        )
        for k, (i, j, f) in enumerate(d + t):
            w.writerow(
                [
                    "dev" if k < nv else "test",
                    N[i],
                    N[j],
                    f,
                    *allv[k, ix(RED)],
                    int(start[k]),
                    *z[k].astype(int),
                    label[pick[k]],
                    int(policy[k]),
                ]
            )

    def compare(mask):
        m = mask & ~start
        y = policy[m]
        r = z[m]
        print(
            "already",
            start[mask].sum(),
            "n",
            m.sum(),
            "fixed",
            r.sum(0),
            "policy",
            y.sum(),
            "hindsight",
            r.any(1).sum(),
            "rescued",
            ((~r) & y[:, None]).sum(0),
            "lost",
            (r & ~y[:, None]).sum(0),
            flush=True,
        )

    compare(np.arange(len(z)) < nv)
    compare(np.arange(len(z)) >= nv)
    for f in fractions:
        print("fraction", f, end=" ")
        compare(np.r_[np.zeros(nv, dtype=bool), [r == f for _, _, r in t]])
    (D / "policy.json").write_text(
        json.dumps(
            {
                "fixed": pairs[base],
                "cut": cut,
                "key": key,
                "below": pairs[lo],
                "otherwise": pairs[hi],
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    run()
