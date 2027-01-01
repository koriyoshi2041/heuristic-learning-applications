from velocity import *


def estimates(d, models, skip=0):
    result = []
    for k, te in d.items():
        te = te[skip:]
        t, y, e, g = te.T

        def predict(name, mode):
            return cal(
                t,
                y,
                e,
                wave(models[name], t),
                models[name].get("h", models["qp"]["h"]),
                5,
                mode,
            )

        q = predict("batch", "qp")
        m = predict("rule", "mean")
        span = t[4] - t[0]
        outputs = {
            "old": m,
            "flat": np.ones(len(te)) * y[:5].mean(),
            "gls": predict("GLS", "mean"),
            "jitter": predict("jitter", "mean"),
            "qp": predict("qp", "qp"),
            "batch_qp": q,
            "batch": predict("batch", "mean"),
            "jitter_qp": predict("jitter", "qp"),
            "hybrid": m if span < models["batch"]["P"] else q,
        }
        for name, p in outputs.items():
            for i in range(5, len(t)):
                result.append(
                    [k.split("_")[0], k, name, span, t[i], y[i], p[i], p[i] - y[i]]
                )
    return pd.DataFrame(
        result,
        columns=["set", "subset", "model", "cal_days", "t", "truth", "pred", "res"],
    )


def score(v, name):
    v.to_csv(name + "_all.csv", index=False)
    z = (
        v.assign(mse=v.res**2, mae=abs(v.res))
        .groupby(["set", "model"])
        .agg(n=("t", "size"), mse=("mse", "mean"), mae=("mae", "mean"))
    )
    z["rmse"] = np.sqrt(z.mse)
    z.to_csv(name + "_stats.csv")
    print(z.rmse.unstack(0).round(5).to_string())


def assemble():
    a, b = old()
    models = {**params(), **load_models(a)}
    return models, dict(PRD=b, **esp())


if __name__ == "__main__":
    models, d = assemble()
    score(estimates(d, models), "retest")
    # Rolling recalibration excludes all earlier observations and uses the following 5, then scores only future indices.
    vals = []
    for i in range(1, 21):
        v = estimates({k: te for k, te in d.items() if len(te) >= i + 10}, models, i)
        vals.append(v.assign(pos=i))
    score(pd.concat(vals), "shift")
