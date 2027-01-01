from prepare import *


def load_table(code="S3"):
    d = pd.read_csv(S / f"cuskley-{code}", sep="\t", na_values=["#"])
    a, b, c, e = d.columns[:4]
    I = d.pivot(index=b, columns=a, values=e)
    F = d.pivot(index=b, columns=a, values=c)
    return I, F


def examples(end=4, h=6, code="S3"):
    I, F = load_table(code)
    past = I.iloc[:, :end]
    future = I.iloc[:, end : end + h]
    use = (
        (past.notna().sum(axis=1) >= max(end - 3, 3))
        & (past.max(axis=1) > 0)
        & (past.min(axis=1) < 1)
    )
    t = pd.DataFrame(index=past.index[use])
    t["target"] = future.loc[use].mean(axis=1)
    t["observed"] = future.loc[use].count(axis=1)
    t["freq"] = F.loc[use].iloc[:, :end].mean(axis=1)
    t["history"] = list(past.loc[use].to_numpy())
    t["spread"] = past.loc[use].max(axis=1) - past.loc[use].min(axis=1)
    return t


def raw(t):
    rec = []
    for k, r in t.iterrows():
        h = r.history
        x = np.arange(len(h))
        keep = np.isfinite(h)
        v = h[keep]
        x = x[keep]
        early = v[: len(v) // 2].mean()
        late = v[len(v) // 2 :].mean()
        rec.append(
            [
                k,
                v[-1],
                v[-2:].mean(),
                v[-3:].mean(),
                v.mean(),
                early,
                late,
                late - early,
                np.std(v),
                r.freq,
                r.target,
                r.target - v[-1],
                r.target - v.mean(),
            ]
        )
    return pd.DataFrame(
        rec,
        columns="word last two three avg early late trend sd freq target err diff".split(),
    ).set_index("word")


if __name__ == "__main__":
    t = examples()
    t = t[t.observed >= 4]
    obs = raw(t)
    obs.to_csv(O / "time-dev.csv")
    print(obs.loc[obs.err.abs().nlargest(12).index].round(4).to_string())
    for key in ["avg", "last", "three", "two", "late"]:
        e = obs.target - obs[key]
        print(key, np.sqrt(np.mean(e**2)), e.abs().mean())
    print(obs.loc[obs.trend.abs() > 0.1].round(3).to_string(max_rows=20))
