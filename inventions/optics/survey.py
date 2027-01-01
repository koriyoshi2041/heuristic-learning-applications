from lens import *
from time import perf_counter


def survey():
    start = perf_counter()
    with open(root / "survey.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(
            [
                "front",
                "back",
                "thin_gF_um",
                "thin_phi1",
                "r1",
                "r2",
                "r3",
                "edge1",
                "edge2",
                "focus",
                "train_um",
            ]
        )
        for x, a in G.items():
            for y, b in G.items():
                if a[1] <= 55 or b[1] >= 50 or a[1] - b[1] <= 8:
                    continue
                glass = x, y

                def ab(g):
                    u, v, d, c = n(g, [435.8343, *FDC])
                    return (d - 1) / (v - c), (u - v) / (v - c)

                vx, px = ab(x)
                vy, py = ab(y)
                thin = abs((px - py) / (vx - vy)) * 1e5
                phi = vx / (vx - vy)
                # seed by limiting the curvature difference of the first lens
                delta = min(phi / (a[0] - 1), 3.88)
                c = optimize(glass, np.array([1.65, 1.65 - delta]), na=4)
                f0, s, u = stats(c, glass, nr=4, na=8)
                out.writerow([x, y, thin, phi, *(1 / c), *edge(c), f0, s])
            if a[1] > 55:
                f.flush()
                print(x, round(perf_counter() - start, 2), flush=True)


if __name__ == "__main__":
    survey()
