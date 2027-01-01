"""Solve at the same installed detector plane, with the same total glass thickness."""

from lens import *

PLANE = stats(1 / radii, AC)[0]


def unpack(u, g):
    t = (u[2], 6.5 - u[2])
    return complete(u[:2], g, t), t


def solve(g, start, tie=True):
    B = bundle(g, SPECTRUM, FIELDS, 3, 5)

    def cost(u):
        c, t = unpack(u, g)
        return np.r_[
            score(c, t, B, PLANE if tie else None), 1e3 * np.minimum(edge(c, t) - 0.755, 0)
        ]

    rs = least_squares(
        cost, start, bounds=([-4.5, -4.5, 3.5], [4.5, 4.5, 4.9]), max_nfev=55, ftol=1e-8
    )
    c, t = unpack(rs.x, g)
    return c, t


def fitpool():
    with open(root / "survey.csv") as f:
        v = list(csv.DictReader(f))
    with open(root / "fixed.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["front", "back", "r1", "r2", "r3", "t1", "t2", "edge1", "edge2", "train_um"])
        for i, d in enumerate(v):
            if float(d["thin_gF_um"]) > 135 and float(d["train_um"]) > 9:
                continue
            g = d["front"], d["back"]
            seed = np.array([100 / float(d["r1"]), 100 / float(d["r2"]), 4.2])
            c, t = solve(g, seed)
            val = stats(c, g, t, focus=PLANE, nr=5, na=10)[1]
            out.writerow([*g, *(1 / c), *t, *edge(c, t), val])
            if i % 50 == 0:
                f.flush()


if __name__ == "__main__":
    fitpool()
