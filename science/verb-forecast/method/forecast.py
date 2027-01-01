from timeline import *
from scipy.special import expit, logit
from sklearn.linear_model import Ridge
from sklearn.ensemble import (
    RandomForestRegressor,
    ExtraTreesRegressor,
    GradientBoostingRegressor,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def form(hist, freq, h):
    keep = np.isfinite(hist)
    x = np.arange(len(hist))[keep]
    v = hist[keep]
    n = len(v)
    target = len(hist) + (h - 1) / 2
    out = {
        "last": v[-1],
        "two": v[-2:].mean(),
        "three": v[-3:].mean(),
        "mean": v.mean(),
        "median": np.median(v),
    }
    for a in [0.25, 0.4, 0.55, 0.7, 0.85]:
        out[f"ewma/{a}"] = np.average(v, weights=a ** (x[-1] - x))
    for lam in [0, 0.001, 0.005, 0.01, 0.02, 0.05, 0.1]:
        out[f"hazard/{lam}"] = v[-1] * np.exp(
            -lam * (target - x[-1]) / np.sqrt(freq / 0.0001)
        )
    features = dict(out)
    features.update(
        freq=np.log(freq),
        age=len(hist) - 1 - x[-1],
        sd=v.std(),
        range=np.ptp(v),
        lag=v[-2],
        lag2=v[-3],
        d1=v[-1] - v[-2],
        d2=v[-2] - v[-3],
        horizon=h,
    )
    for window in [4, 6, 10]:
        xx = x[-window:]
        vv = v[-window:]
        m = len(vv)
        slopes = [(vv[i] - vv[j]) / (xx[i] - xx[j]) for i in range(m) for j in range(i)]
        sl = np.median(slopes)
        q = xx - xx.mean()
        coef = q @ vv / (q @ q)
        pred = vv.mean() + coef * (target - xx.mean())
        z = logit(np.clip(vv, 0.01, 0.99))
        zc = q @ z / (q @ q)
        out[f"linear/{window}"] = pred
        out[f"robust/{window}"] = np.median(vv + sl * (target - xx))
        out[f"logit/{window}"] = expit(z.mean() + zc * (target - xx.mean()))
        for w in [0.25, 0.5, 0.75, 1, 1.25]:
            out[f"damp/{window}/{w}"] = v[-1] + w * (pred - v[-1])
        k = m // 2
        early = vv[:k].mean()
        late = vv[-k:].mean()
        delta = late - early
        travel = (target - xx[-k:].mean()) / (xx[-k:].mean() - xx[:k].mean())
        noise = (vv - q * coef).std()
        features.update(
            {
                f"{window}/{tag}": s
                for tag, s in zip(
                    [
                        "early",
                        "late",
                        "delta",
                        "coef",
                        "robust",
                        "noise",
                        "project",
                        "momentum",
                    ],
                    [early, late, delta, coef, sl, noise, pred, delta * travel],
                )
            }
        )
        for floor in [0, 0.025, 0.075, "noise"]:
            threshold = noise if floor == "noise" else floor
            for strength in [0.25, 0.5, 0.75, 1.0]:
                for bound in [0.5, 1.0]:
                    change = delta * travel * strength if abs(delta) >= threshold else 0
                    out[f"block/{window}/{floor}/{strength}/{bound}"] = late + np.clip(
                        change, -late * bound, (1 - late) * bound
                    )
    return {k: float(np.clip(y, 0, 1)) for k, y in out.items()}, features


def dataset(end, h, code="S3"):
    t = examples(end, h, code)
    a, b = zip(*(form(r.history, r.freq, h) for r in t.itertuples()))
    return t, pd.DataFrame(a, index=t.index), pd.DataFrame(b, index=t.index)


def dev():
    out = []
    for end, h in [(4, 6), (6, 4), (8, 2)]:
        t, s, x = dataset(end, h)
        ok = t.observed >= min(h, 4)
        e = s[ok].subtract(t.target[ok], axis=0)
        out.append((e**2).mean().rename(str(end)))
    r = pd.concat(out, axis=1)
    r["score"] = np.sqrt(r.mean(axis=1))
    r["family"] = r.index.str.split("/").str[0]
    r = r.sort_values("score")
    r.index.name = "model"
    print(r.groupby("family").head(1).round(5).to_string())
    r.to_csv(O / "forecast-dev.csv")
    print(r.head(10).round(5).to_string())


if __name__ == "__main__":
    dev()
