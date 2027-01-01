"""Stress tests chosen after observing the original/expanded contrast."""

from batch import *
from scipy.spatial import ConvexHull
import json, csv

choices = json.loads((D / "choices.json").read_text())
methods = {key: choices[key] for key in ("pair", "edge", "refit", "RGB-NIR")}
methods.update({"GB": (670, 700, 740, 780), "M+": (680, 710, 750, 850)})
rock = A[select("ER")]
pure = A[select("UM", "EM")]


def capLP(r, p, v, b):
    # Mineral fraction <= c OF THE NON-PLANT AREA on each surface.
    # Extremes are each rock, or c mineral + (1-c) rock. Project before taking hulls.
    a = ix(b)
    i = ConvexHull(r[:, a]).vertices
    j = ConvexHull(p[:, a]).vertices
    m = np.vstack([r[i], p[j]])
    n = len(m)
    nk = len(i)
    t = m[:, a].T
    S = np.c_[t, -t, -v[a]]
    obj = np.r_[np.zeros(n * 2), -1.0]
    eq = [np.r_[np.ones(n), np.zeros(n + 1)], np.r_[np.zeros(n), np.ones(n + 1)]]

    def rate(c, eps=0.005):
        fill = np.r_[np.zeros(nk), np.ones(n - nk)]
        M = np.vstack((S, -S, np.r_[fill, np.zeros(n + 1)], np.r_[np.zeros(n), fill, c]))
        r = lp(obj, M, np.r_[np.full(len(a) * 2, eps), c, c], eq, np.ones(2))
        return -r.fun

    return rate


def caps():
    with (D / "cap.csv").open("w") as h:
        t = csv.writer(h)
        t.writerow(["name", "cap", "hidden"])
        for name, b in methods.items():
            rate = capLP(rock, pure, MAPLE, b)
            vals = []
            for c in [
                0,
                0.005,
                0.01,
                0.02,
                0.03,
                0.04,
                0.05,
                0.06,
                0.08,
                0.10,
                0.15,
                0.2,
                0.25,
                0.3,
                0.5,
                0.75,
                1.0,
            ]:
                f = rate(c)
                t.writerow([name, c, f])
                vals.append(round(f, 4))
            print(name, vals, flush=True)
            assert np.min(np.diff(vals)) >= -1e-9


def test():
    plants = A[select("EV")]
    names = N[select("EV")]
    groups = np.array([".".join(n.split(".")[:4]) for n in names])
    with (D / "groups.csv").open("w") as h:
        t = csv.writer(h)
        t.writerow(["background", "group", *methods])
        for bg, m in [("rocks", rock), ("all", A[EXT]), ("rocks+soil", A[select("ER", "ES")])]:
            mat = np.array([many(m, plants, b)[0] for b in methods.values()]).T
            med = []
            for g in sorted(set(groups)):
                row = np.median(mat[groups == g], axis=0)
                med.append(row)
                t.writerow([bg, g, *row])
            print(
                bg,
                "by record",
                np.median(mat, axis=0).round(4),
                "by name",
                np.median(med, axis=0).round(4),
                len(med),
                flush=True,
            )


if __name__ == "__main__":
    caps()
    test()
