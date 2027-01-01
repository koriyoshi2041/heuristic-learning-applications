import numpy as np, pandas as pd
from pathlib import Path

root = Path(__file__).resolve().parent
domains = {22: "distance", 37: "weight", 51: "population", 81: "power", 97: "area"}


def read():
    df = pd.read_csv(root / "crowd.csv")
    return df.query("answer>0").copy()


def table(frame):
    x = frame.pivot(index="task_id", columns="user_id", values="answer")
    y = frame.groupby("task_id").correct_answer.first().loc[x.index].to_numpy()
    c = frame.pivot(index="task_id", columns="user_id", values="confidence")
    return x.index.to_numpy(), np.log(x.to_numpy()), np.log(y), c.to_numpy()


def predict(h, truth, q, c):
    # h and q in natural logs, one column per respondent
    ok = np.isfinite(q)
    h = h[:, ok]
    q = q[ok]
    c = c[ok]
    r = h - truth[:, None]
    count = np.isfinite(r).sum(0)
    r[:, count == 0] = 0.0
    with np.errstate(invalid="ignore"):
        mae = np.nanmean(abs(r), axis=0)
        bias = np.nanmedian(r, axis=0)
        rmse = np.sqrt(np.nanmean(r**2, axis=0))
        mad = np.nanmedian(abs(r), axis=0)
        shape = np.nanmean(abs(r - bias), axis=0)
    mae = np.where(count >= 5, mae, 1e3)
    mad = np.where(count >= 5, mad, 1e3)
    rmse = np.where(count >= 5, rmse, 1e3)
    shape = np.where(count >= 5, shape, 1e3)
    bias = np.where(count >= 5, bias, 0)
    ordered = np.sort(np.exp(q))

    def wm(v, w):
        p = np.argsort(v)
        c = np.cumsum(w[p])
        return v[p[np.searchsorted(c, c[-1] * 0.5)]]

    out = {
        "mean": np.log(np.mean(ordered)),
        "median": np.log(np.median(ordered)),
        "geom": q.mean(),
        "trim": np.log(ordered[len(q) // 10 : -(len(q) // 10)].mean()),
        "conf": wm(q, (1 + c) ** 2),
        "topconf": np.median(q[c >= 3]),
    }
    for k in [1, 3, 5, 10, 20, 40]:
        out["best" + str(k)] = np.median(q[np.argsort(mae)[:k]])
    out["inverse"] = np.average(q, weights=1 / (0.05 + rmse) ** 2)
    out["median_corrected"] = np.median(q) - np.median(np.nanmedian(r, axis=1))
    out["personal"] = np.median(q - bias)
    for index, score in [("mae", mae), ("mad", mad), ("shape", shape), ("rmse", rmse)]:
        for k in (5, 10, 20, 40):
            sel = np.argsort(score)[:k]
            for b in (0, 0.5, 1):
                vals = (q - b * bias)[sel]
                out[f"{index}_{k}_{b}"] = np.median(vals)
                out[f"{index}_{k}_{b}_conf"] = wm(vals, (1 + c[sel]) ** 2)
    i = np.argmin(mae)
    spread = np.nanmedian(abs(r[:, i] - bias[i]))
    out["always_correct"] = q[i] - bias[i]
    out["stable"] = out["always_correct"] if spread <= 0.10 else out["best3"]
    out["no_adjust"] = q[i] if spread <= 0.10 else out["best3"]
    return out


def cv(data, do_test=False):
    results = []
    for d, g in data.groupby("domain_id"):
        ids, x, y, c = table(g)
        dev = ids % 2 == 0
        for i in np.flatnonzero(~dev if do_test else dev):
            train = dev & (ids != ids[i])
            estimates = predict(x[train], y[train], x[i], c[i])
            results.append(
                dict(domain=domains[d], task=ids[i], truth=y[i], **estimates)
            )
    return pd.DataFrame(results)


def errors(pred):
    return pred.iloc[:, 3:].sub(pred.truth, axis=0).abs()


if __name__ == "__main__":
    import warnings

    warnings.filterwarnings("ignore", message=".*(empty slice|All-NaN).*")
    p = cv(read().query("split=='dev'"))
    e = errors(p)
    print(e.groupby(p.domain).mean().T.assign(all=e.mean()).iloc[:15].round(3))
    print(
        e.groupby(p.domain)
        .mean()
        .T.assign(all=e.mean())
        .sort_values("all")
        .iloc[:18]
        .round(3)
    )
