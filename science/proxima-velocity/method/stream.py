from external_test import *


def dynamic(t, y, e, orbit, h, kind):
    # prior values already observed before each prediction
    out = []
    for n in range(5, len(t)):
        r = y[:n] - orbit[:n]
        s = t[:n]
        gap = t[n] - s
        if kind == "qp":
            off = (
                cal(t[: n + 1], y[:n], e[:n], orbit[: n + 1], h, n, "qp")[-1] - orbit[n]
            )
        if kind == "avg":
            off = r.mean()
        if kind == "last":
            off = r[-1]
        if kind == "recent":
            off = np.average(r, weights=np.exp(-gap / 10))
        if kind == "rolling":
            off = np.median(r[-5:])
        if kind == "phase":
            # estimate baseline from the last 84 days. Rotate deviations forward only while still coherent.
            w = np.exp(-gap / 84)
            mu = w @ r / w.sum()
            w = np.exp(-gap / 5)
            off = mu + ((r - mu) @ w) / (1 + w.sum())
        out.append(orbit[n] + off)
    return np.array(out)


def score_live(D, models):
    rows = []
    for key, a in D.items():
        t, y, e, _ = a.T
        # Four sources of fixed orbital prediction. All were trained on the 160 early observations.
        preds = {}
        for model in ["qp", "batch", "jitter", "rule"]:
            for mode in ["qp", "avg", "recent", "rolling", "phase", "last"]:
                preds[model + "_" + mode] = dynamic(
                    t, y, e, wave(models[model], t), models["qp"]["h"], mode
                )
        preds["no_planet"] = dynamic(t, y, e, np.zeros_like(t), models["qp"]["h"], "qp")
        # estimate the cost of our own preceding forecasts, normalized by instrument noise
        v = np.stack(list(preds.values()), axis=1)
        scale = max(1.0, models["qp"]["h"][0] ** 2 + np.median(e[:5]) ** 2)
        learned = []
        cost = np.zeros(len(preds))
        for i, yt in enumerate(y[5:]):
            w = np.exp(-(cost - cost.min()) / (4 * scale))
            learned.append(w @ v[i] / w.sum())
            cost = 0.93 * cost + np.minimum((v[i] - yt) ** 2, 16 * scale)
        preds["adaptive"] = np.array(learned)
        for name, r in preds.items():
            for tt, yy, p in zip(t[5:], y[5:], r):
                rows.append([key.split("_")[0], key, name, tt, yy, p, yy - p])
    return pd.DataFrame(
        rows, columns=["set", "subset", "model", "t", "truth", "pred", "res"]
    )


if __name__ == "__main__":
    models, d = assemble()
    score(score_live(d, models), "live_dev")
    score(score_live(samples(), models), "live_future")
