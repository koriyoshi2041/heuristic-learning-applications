"""A separate binary64 trade-off. Preserve more space for rounding steps near x=1."""

from rounding import *
import math


def biased(c, p, logweight):
    w = mp.mpf(logweight)
    ext = list(points(c, p))[1:]
    h = c[-1]
    for _ in range(12):

        def vec(*t):
            return tuple(
                err(v, [*t[:4], h], p) * mp.exp(w * v) - (-1) ** j * t[4] for j, v in enumerate(ext)
            )

        z = mp.findroot(vec, (*c[:4], 0), tol=mp.mpf("1e-72"))
        c = list(z)[:4] + [h]

        def derivative(x):
            return (diff(x, c, p) + w) * err(x, c, p) + diff(x, c, p)

        x = [mp.findroot(derivative, s, solver="newton") for s in ext[:-1]] + [mp.mpf(1)]
        if max(abs(a - b) for a, b in zip(x, ext)) < mp.mpf("1e-20"):
            break
        ext = x
    r = [mp.mpf(float(y)) for y in c]
    ulp = [mp.mpf(math.ulp(float(y))) for y in r]
    base = np.array([float(err(v, r, p) - err(v, c, p)) for v in ext])
    J = np.array(
        [
            [
                float(err(v, [y + (i == j) * ulp[i] for j, y in enumerate(r)], p) - err(v, r, p))
                for i in range(4)
            ]
            for v in ext
        ]
    )
    t = np.arange(-1536, 1537)[:, None]
    U = base + t * J[:, 0]
    Z = np.column_stack((t, np.rint(-(U @ np.linalg.pinv(J[:, 1:]).T))))
    best = Z[np.max(abs(base + Z @ J.T), axis=1).argmin()]
    return [float(y + k * b) for y, k, b in zip(r, [*best, 0], ulp)]


def trial():
    row = next(z for z in json.load(open("programs.json")) if z["name"] == "fit10")
    out = []
    values = {}
    for g in [2, 3]:
        for w in [0.7, 0.82, 0.95, 1.15, 1.35, 1.55]:
            c = list(map(mp.mpf, row["c"]))
            c[-1] = 1 - mp.mpf(g) / 2**53
            rr = biased(c, 8, w)
            errors = ev(list(map(mp.mpf, rr)), 8)
            values[f"{g}-{w}"] = rr
            out.append(
                [g, w, max(abs(z[1]) for z in errors), max(abs(z[1]) * 2 ** z[0] for z in errors)]
            )
            print(out[-1])
    with open(root / "bias.csv", "w") as f:
        wr = csv.writer(f)
        wr.writerow(["ulps_below_one", "slope", "max_rel", "abs_at_relative_peaks"])
        wr.writerows(out)
    (root / "sweep.json").write_text(json.dumps(values, indent=2))


if __name__ == "__main__":
    trial()
