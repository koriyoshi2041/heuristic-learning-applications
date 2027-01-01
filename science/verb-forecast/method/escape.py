from bws import *


def signals(I):
    # Orient towards the form that started out rarer. All formulae use old shares only.
    p = I[:, :10]
    less = p[:, :5].mean(1) < 0.5
    v = np.where(less[:, None], p, 1 - p)
    z = logit(np.clip(v, 0.001, 0.999))
    rare = v[:, :5].mean(1)
    last = v[:, -1]
    base = logit(np.clip(last, 1.0e-7, 1 - 1.0e-7))
    out = {}
    for n in [4, 5, 6, 8]:
        x = np.arange(n) - (n - 1) / 2
        s = z[:, -n:] @ x / (x @ x)
        for cutoff in [0.05, 0.10, 0.20]:
            for limit in [0.1, 0.2, 0.3]:
                for effort in [0, 0.5, 1]:
                    # Rare forms gaining share can follow an S curve. Discount extrapolation
                    # after crossing the midpoint or when the latest move was a large outlier.
                    rare_start = (rare < cutoff) & (s > 0)
                    w = np.clip((last - 0.35) / 0.30, 0, 1) * effort
                    clip = np.where(rare_start, 0.65, limit)
                    vel = np.clip(s, -clip, clip) * (1 - w)
                    proj = expit(base[:, None] + np.arange(1, 7) * vel[:, None]).mean(1)
                    out[f"{n}_{cutoff}_{limit}_{effort}"] = np.where(
                        less, proj, 1 - proj
                    )
    return pd.DataFrame(out)


def combinations(t, I):
    m = signals(I)
    out = {"break": m}
    for key in ["GB", "reg4_0.5", "selective", "BwSmc", "agreement"]:
        out[key] = (m.add(t[key], axis=0)) / 2
    return pd.concat(out, axis=1)


def dev():
    scores = []
    for file, ends in [("COHA", [1930, 1950]), ("DATAGB", [1929, 1949])]:
        d = readtable(file)
        for end in ends:
            (I, C, F), names = setup(d, end)
            t = pd.read_csv(O / f"{file}-10-{end}-table.csv")
            assert names == list(t.word)
            e = combinations(t, I).subtract(t.target, axis=0)
            scores.append(e.pow(2).mean().rename(file + str(end)))
    q = pd.concat(scores, axis=1)
    q["rmse"] = q.mean(axis=1)
    q = q**0.5
    q.sort_values("rmse", inplace=True)
    q.to_csv(O / "escape-dev.csv")
    print(q.groupby(level=0).head(1).round(5))


if __name__ == "__main__":
    dev()
