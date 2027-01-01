from stream import *


def extra(t, y, e, m, h):
    curve = wave(m, t)
    u = t[:, None] - t
    base = kernel(h, u) + np.diag(h[0] ** 2 + e**2)
    covs = [base]
    for amp, days in [(1, 400), (2, 80), (4, 400)]:
        covs.append(base + amp**2 * np.exp(-abs(u) / days))
    for amp, days in [(1, 5), (1.5, 20), (2, 80)]:
        covs.append(amp**2 * np.exp(-abs(u) / days) + np.diag(0.36 + e**2))
    # All predictions use a lower triangular Cholesky decomposition. One free constant with an improper flat prior.
    preds = []
    logp = []
    for K in covs:
        L = np.linalg.cholesky(K)
        U = np.linalg.solve(L, np.stack([np.ones(len(t)), y - curve], 1))
        a, b = U.T
        den = np.cumsum(a * a)[:-1]
        off = np.cumsum(a * b)[:-1] / den
        p = y[1:] - (b[1:] - a[1:] * off) * L.diagonal()[1:]
        var = L.diagonal()[1:] ** 2 * (1 + a[1:] ** 2 / den)
        preds.append(p)
        logp.append(-0.5 * np.log(var) - 0.5 * (p - y[1:]) ** 2 / var)
    totals = np.cumsum(np.array(logp), axis=1)[:, :-1]
    from scipy.special import softmax

    probs = softmax(totals, axis=0)
    out = np.array(preds)[:, 4:]
    result = dict(
        gp=out[0],
        gp_drift=out[1],
        gp_drift2=out[2],
        gp_drift3=out[3],
        ou5=out[4],
        ou20=out[5],
        ou80=out[6],
        evidence=(probs[:, 3:] * out).sum(0),
    )
    phase = dynamic(t, y, e, curve, h, "phase")
    roll = dynamic(t, y, e, curve, h, "rolling")
    cand = np.vstack([phase, roll, out])
    # Adapt using cadence: GP in densely sampled weeks, otherwise drift. Also adapt to actual residuals.
    result["phase"] = phase
    result["prior"] = 0.7 * result["evidence"] + 0.3 * phase
    result["adaptive"] = np.array([])
    recent = np.zeros(len(cand))
    temp = max(1, np.median(e[:5] ** 2))
    pref = np.array([2.0, 0.5, 2.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0])
    vals = []
    for i, yt in enumerate(y[5:]):
        w = softmax(np.log(pref) - recent / (4 * temp))
        v = cand[:, i]
        vals.append(w @ v)
        recent = 0.94 * recent + np.minimum(12 * temp, (v - yt) ** 2)
    result["adaptive"] = np.array(vals)
    return result


def main(D, models):
    rows = []
    for key, a in D.items():
        t, y, e, _ = a.T
        for model in ["rule", "qp", "batch"]:
            forecasts = extra(t, y, e, models[model], models["qp"]["h"])
            test = y.copy()
            test[18:] = test[18:] * 10 + 4.0
            alt = extra(t, test, e, models[model], models["qp"]["h"])
            for name, p in forecasts.items():
                assert np.max(abs(p[:14] - alt[name][:14])) < 1e-6
                for tt, yy, v in zip(t[5:], y[5:], p):
                    rows.append(
                        [key.split("_")[0], key, model + "_" + name, tt, yy, v, yy - v]
                    )
    return pd.DataFrame(
        rows, columns=["set", "subset", "model", "t", "truth", "pred", "res"]
    )


if __name__ == "__main__":
    models, d = assemble()
    score(main({**d, **samples()}, models), "compare")
