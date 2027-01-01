"""Screen possible pairs by a single projected fit using sparse pupil samples."""

from lens import *


def sample(g):
    # projected bound near the catalog shape. One change controls power split, one controls bending
    x, y = g
    vx, vy = G[x][1], G[y][1]
    p0 = min(3.86, vx / (vx - vy) / (G[x][0] - 1))
    u = np.array([1.65, 1.65 - p0])
    B = bundle(g, (435.8343, D, 700.0), (0.0, 2.0), 2, 3)

    def residual(u):
        return score(complete(u, g), T, B)

    e0 = residual(u)
    jac = np.stack([(residual(u + 0.001 * q) - e0) * 1000 for q in np.eye(2)], axis=1)
    dv = np.linalg.lstsq(jac, -e0, rcond=None)[0]
    # Cap projected crown power at the edge limit, adjusting bending in the feasible direction.
    bound = 3.90 - p0
    if dv[0] - dv[1] > bound:
        J = jac[:, 0] + jac[:, 1]
        r = e0 - jac[:, 1] * bound
        dv = np.array([0.0, -bound]) - np.dot(J, r) / np.dot(J, J)
    return np.linalg.norm(e0 + jac @ dv), np.linalg.norm(e0), *(u + dv)


def run():
    with open(root / "survey.csv") as f:
        v = list(csv.DictReader(f))
    for row in v:
        (row["projected"], row["seed"], row["u0"], row["u1"]) = sample((row["front"], row["back"]))
    for label in ("thin_gF_um", "seed", "projected", "train_um"):
        vs = sorted(v, key=lambda d: float(d[label]))
        print(label, len(vs))
        for x in vs[:7]:
            print(
                x["front"],
                x["back"],
                round(float(x[label]), 2),
                "->",
                round(float(x["train_um"]), 3),
                "edge",
                round(float(x["edge1"]), 5),
            )
    with open(root / "screen.csv", "w", newline="") as f:
        out = csv.DictWriter(
            f, fieldnames=["front", "back", "projected", "seed", "u0", "u1"], extrasaction="ignore"
        )
        out.writeheader()
        out.writerows(v)


if __name__ == "__main__":
    run()
