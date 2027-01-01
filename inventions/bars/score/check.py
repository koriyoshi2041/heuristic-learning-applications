"""Compare accelerated scoring with exhaustive indices and diagnose demo endpoint ties."""

from evaluate import *
from scipy.spatial.distance import cdist


def direct(c1, c2, angles):
    # Literal index table from OptimJax.py:136-160. Small unit cases only.
    i = np.arange(len(c1))
    column = i[i[:, None] - i].T

    def one(x):
        d = abs(c2[:, None] - x[None, :])
        candidates = []
        for cols in (column, column[:, ::-1]):
            j = d[i[None, :], cols].sum(1).argmin()
            candidates.append(np.mean(abs(c2 - x[cols[j]]) ** 2))
        return min(candidates)

    return min(one(c1 * np.exp(1j * a)) for a in angles)


def verify():
    rng = np.random.default_rng(2027)
    for n in (13, 21, 52, 89):
        for k in range(6):
            x = vec(rng.normal(size=(n, 2)))
            t = vec(rng.normal(size=(n, 2))) if k < 3 else np.roll(x[::-1], 3) + k / 100
            angles = np.linspace(0, TAU, 17)
            assert np.isclose(
                search(x, t, angles)[0], direct(x, t, angles), rtol=1e-11, atol=1.0e-14
            )
            brute = TAU * min(
                np.mean(abs(np.roll(z, j) - t) ** 2) for z in (x, x[::-1]) for j in range(n)
            )
            assert np.isclose(paper_od(x, t), brute, rtol=1e-10, atol=1e-13)
            d = cdist(np.c_[x.real, x.imag], np.c_[t.real, t.imag])
            assert abs(chamfer(x, t) - d.min(1).mean() - d.min(0).mean()) < 1e-12
    print("Passed 24 brute-force comparisons on independent synthetic data.")


def endpoint_sensitivity():
    demo = np.load(SRC / "reference.npz")
    rows = []
    for l in "EFG":
        i = ORDER.index(l)
        y = uniform(full_solution(demo, l))
        target = vec(demo["aligned_targets"][i])
        sc = demo[l + "_scale"].item()
        c, d, og = demo["scores"][i]
        _, a, b = trim(y, target)
        for lo in range(a - 1, a + 2):
            for hi in range(b - 1, b + 2):
                v = uniform(uniform(y[lo : hi + 1] if lo < hi else np.r_[y[lo:], y[: hi + 1]]))
                cd = chamfer(v / sc, target / sc) * og
                od = TAU * ordered(v / sc, target / sc) * og**2
                rows.append(
                    dict(
                        letter=l,
                        d_start=lo - a,
                        d_end=hi - b,
                        CD=cd,
                        OD=od,
                        stored_CD=c,
                        stored_OD=d,
                    )
                )
    with open(ROOT / "sensitivity.csv", "w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("Recorded one-index variations in sensitivity.csv. No changes to scores.")


if __name__ == "__main__":
    verify()
    endpoint_sensitivity()
