from fiction import *


def logistic_glm(V, F, n, level, penalty=0.0):
    z = V[:, -n:]
    freq = F[:, -n:]
    weight = (freq / freq.mean(1, keepdims=True)) ** level
    x = np.arange(n) - (n - 1) / 2
    a = logit(np.clip(z.mean(1), 1e-6, 1 - 1e-6))
    b = np.zeros(len(a))
    for k in range(30):
        p = expit(a[:, None] + x * b[:, None])
        R = (z - p) * weight
        W = p * (1 - p) * weight
        u = W.sum(1) + 1e-8
        v = W @ x
        w = W @ (x**2) + penalty + 1e-8
        s = R.sum(1)
        t = R @ x - penalty * b
        da = (s * w - t * v) / (u * w - v * v)
        db = (t * u - s * v) / (u * w - v * v)
        step = np.maximum(1, np.maximum(abs(da), abs(db) * n / 2) / 3)
        a += da / step
        b += db / step
    return expit(a[:, None] + (np.arange(1, 7) + (n - 1) / 2) * b[:, None]).mean(1)


def proposals(V, F):
    out = {}
    for n in [4, 5, 6, 8, 10]:
        for level in [0, 1]:
            out[f"glm{n}_{level}"] = logistic_glm(V, F, n, level)
        for pen in [0.1, 0.5, 2]:
            out[f"reg{n}_{pen}"] = logistic_glm(V, F, n, 0, pen)
        r = V[:, -n:]
        x = np.arange(n) - (n - 1) / 2
        for floor in [0.001, 0.01, 0.03]:
            v = logit(np.clip(r, floor, 1 - floor))
            s = v @ x / (x @ x)
            base = V[:, -1]
            start = logit(np.clip(base, 1e-7, 1 - 1e-7))
            h = np.arange(1, 7)
            dist = v - v.mean(1, keepdims=True) - x * s[:, None]
            noise = (dist**2).sum(1) / (n - 2)
            shrink = np.maximum(0, 1 - noise / np.maximum(s * s * (x @ x), 1e-10))
            last = v[:, -1] - v[:, -2]
            # A small reversal discounts a steep run more strongly than a small drift.
            for m, vel in {
                "plain": s,
                "trend": s * shrink,
                "late": s * np.clip(last / (s + 1e-12) * 2, 0, 1),
                "cap": np.clip(s, -0.23, 0.23),
                "limit": np.clip(s, -0.35, 0.35),
            }.items():
                out[f"{n}_{floor}_{m}"] = expit(start[:, None] + h * vel[:, None]).mean(
                    1
                )
            for t in [0, 0.05, 0.1, 0.15, 0.2]:
                w = np.clip((abs(s) - t) / 0.20, 0, 1)
                vel = s * (1 - w + w * np.clip(last / (s + 1e-12) * 2, 0, 1))
                out[f"{n}_{floor}_speed{t}"] = expit(
                    start[:, None] + h * vel[:, None]
                ).mean(1)
    return pd.DataFrame(out)


def scan():
    rows = []
    for corpus in ["US", "GB", "fiction"]:
        for code in ["books", "gray"]:
            if corpus == "fiction":
                I, F, names = fictiondata(code)
            elif code == "books":
                I, F, names = bookdata(corpus)
            else:
                I, F, names = books(corpus)
            for st in [0, 3]:
                t = pd.read_csv(O / f"mix-{code}-{corpus}-{1930 + 10 * st}.csv")
                assert np.allclose(t.target, I[:, st + 10 : st + 16].mean(1))
                p = proposals(I[:, st : st + 10], F[:, st : st + 10])
                a = pd.concat([t.drop(columns=["weight"]), p], axis=1)
                a["corpus"] = corpus
                a["start"] = 1930 + 10 * st
                rows.append(a)
    a = pd.concat(rows, ignore_index=True)
    a.to_csv(O / "curve-dev.csv", index=False)
    err = a.iloc[:, 3:-2].subtract(a.target, axis=0)
    res = err.pow(2).groupby(a.corpus).mean().T ** 0.5
    res["total"] = (err.pow(2).mean()) ** 0.5
    res["mae"] = err.abs().mean()
    res.sort_values("total").to_csv(O / "curve-scan.csv")
    print(res.sort_values("total").head(8).round(5))
    print(res.sort_values("fiction").head(8).round(5))


if __name__ == "__main__":
    scan()
