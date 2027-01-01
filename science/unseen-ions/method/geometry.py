from pairs import *
import json

R = json.loads((S / "Shannon_radii_dict.json").read_text())


def extent(el, n):
    z = R[el][str(int(n))]
    r = [rec.get("HS", rec.get("only_spin", rec.get("LS"))) for rec in z.values()]
    return [min(r), max(r)]


def filip(a, b, x, h):
    m = b / x
    dm = h / x
    t = (a / x + 1) / np.sqrt(2 * (m + 1) ** 2 + dm**2)
    return m, t, dm


def bounds(m, t, dm):
    d = np.sqrt(2) * (m + 1)
    return np.stack(
        [
            1 - t,
            m - (np.sqrt(2) - 1) - dm,
            t - (0.44 * m + 1.37) / d,
            t - (0.73 * m + 1.13) / d,
            2.46 / np.sqrt(d * d + dm**2) - t,
            1.05 - m,
        ],
        axis=-1,
    )


def grid(d, h):
    a = np.array([extent(el, n) for el, n in zip(d.A, d.na)])
    x = np.array([extent(el, n) for el, n in zip(d.X, d.nx)])

    def mesh(start, end, count):
        return np.linspace(start, end, count, axis=1)

    b = d.b.to_numpy()
    # t depends on x at both extrema; check all four corners
    t = np.array([filip(a[:, i], b, x[:, j], h)[1] for i in [0, 1] for j in [0, 1]])
    M = mesh(b / x[:, 1], b / x[:, 0], 5)
    T = mesh(t.min(0), t.max(0), 10)
    H = mesh(h / x[:, 1], h / x[:, 0], 5)
    m, t, dm = np.broadcast_arrays(
        M[:, :, None, None], T[:, None, :, None], H[:, None, None, :]
    )
    return (bounds(m, t, dm).min(-1) >= 0).mean((1, 2, 3))


def show():
    d, raw, P, v = matrices()
    y = d.y.to_numpy()
    h = np.abs(raw.rB1 - raw.rB2).to_numpy() / 2
    m, t, dm = filip(d.a.to_numpy(), d.b.to_numpy(), d.x.to_numpy(), h)
    dif = bounds(m, t, dm)
    g = grid(d, h)
    z = d.copy()
    z.b = np.sqrt(raw.rB1 * raw.rB2)
    z = encode(z)
    pred = d[["formula", "y"]].copy()
    recs = []
    for k, s in [
        ("bartel", d.margin),
        ("geomean", z.margin),
        ("point", dif.min(1)),
        ("cuboid", g - 0.34),
    ]:
        pred[k] = s
        recs.append(
            [
                k,
                *stats(y, s),
                sum((s > 0) & (y == 1)),
                sum((s <= 0) & (y == -1)),
                sum((s > 0) != (d.margin > 0)),
            ]
        )
    r = pd.DataFrame(
        recs, columns="model correct acc tpr tnr bal auc tp tn changes".split()
    )
    print(r.to_string(index=False))
    r.to_csv(ROOT / "data/physics.csv", index=False)
    # Identical fixed-radius access for all supervised models.
    X = v["mean"]
    cols = np.column_stack([X, dm, t, dif])
    small = v["split"][:, X.shape[1] + 4]
    signed = (2 * d.nb - 2 * small).to_numpy()
    vs = {
        "mean": X,
        "filip": cols,
        "filip_charge": np.column_stack([cols, signed, np.abs(signed)]),
        "split": v["split"],
    }
    recs = []
    for kind in ["Extra", "RF", "SVM", "LR"]:
        for k, x in vs.items():
            score = np.zeros(len(d))
            for i, j in GroupKFold(5).split(d, y, P):
                score[j] = predict(train(kind, x[i], y[i]), x[j])
            pred[k + "_" + kind] = score
            recs.append([kind, k, roc_auc_score(y, score)])
    r = pd.DataFrame(recs, columns="model features auc".split())
    print(r.to_string(index=False))
    r.to_csv(ROOT / "data/physics-cv.csv", index=False)
    pred.to_csv(ROOT / "data/physics-scores.csv", index=False)


if __name__ == "__main__":
    show()
