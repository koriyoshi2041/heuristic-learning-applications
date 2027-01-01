from change import *
import subprocess


def paper(train, tot, rat, rng):
    content = "".join(f"{p} {n} {r:.17g}\n" for p, n, r in zip(train, tot, rat))
    raw = subprocess.run(
        [str(O.parent / "work/bws")],
        input=content,
        capture_output=True,
        text=True,
        timeout=20,
        check=True,
    )
    step, lr, nd, n, s, g = map(float, raw.stdout.strip().split())
    assert step > 0 and np.isfinite(s) and np.isfinite(lr)
    a = rat[-1]
    h = np.arange(1, 7)
    proj = a / (a + (1 - a) * np.exp(-s * h))
    assert np.allclose(g, proj[0])
    if np.isfinite(n):
        N = int(np.ceil(n))
        assert N >= 1
        z = np.full(32768, a)
        mc = []
        for k in range(6):
            z = rng.binomial(N, z / (z + (1 - z) * np.exp(-s))) / N
            mc.append(z.mean())
    else:
        mc = proj
    return [lr, nd, n, s, proj.mean(), np.mean(mc)]


def readtable(file, length=10):
    return pd.read_csv(
        S / f"montero/{file}{length}y.txt",
        sep=r"\s+",
        header=None,
        names=["word", "time", "count", "n", "share"],
    )


def setup(d, end, step=10):
    frames = []
    for col in ["share", "count", "n"]:
        v = d.pivot(index="word", columns="time", values=col).reindex(
            columns=end + step * np.arange(-10, 6)
        )
        frames.append(v.dropna())
    return [x.to_numpy() for x in frames], frames[0].index.tolist()


def run(d, end, step=10):
    (I, C, F), names = setup(d, end, step)
    t = apply(I, F, names)
    t["selective"] = combined(I[:, :10])[0]
    a = proposals(I[:, :10], F[:, :10])
    q = shifts(I[:, :10])
    for k in [
        "6_0.01_speed0.2",
        "6_0.01_plain",
        "reg4_0.5",
        "10_0.03_late",
        "glm6_1",
        "glm6_0",
        "6_0.001_cap",
    ]:
        t[k] = a[k]
    t["shift"] = q["6_0.01_reversal_0.2_0_0.2"]
    rng = np.random.default_rng(1753 + end)
    fit = pd.DataFrame(
        [paper(ct[:10], sz[:10], r[:10], rng) for ct, sz, r in zip(C, F, I)],
        columns=["lr", "ndrift", "n", "s", "BwS", "BwSmc"],
    )
    for key in ["BwS", "BwSmc"]:
        t[key] = fit[key]
    for threshold in [2, 3.84]:
        t[f"BwS_lr{threshold}"] = np.where(fit.lr > threshold, fit.BwSmc, t["last"])
    return t, fit.assign(word=names)


def compare(t):
    e = t.iloc[:, 3:].subtract(t.target, axis=0)
    loss = e.pow(2).groupby(t.word).mean()
    n = len(loss)
    w = np.random.default_rng(257).multinomial(n, np.full(n, 1 / n), size=10000)
    r = pd.DataFrame(
        dict(n=n, rmse=loss.mean() ** 0.5, mae=e.abs().groupby(t.word).mean().mean())
    )
    b = np.sqrt((w @ loss.to_numpy()) / n)
    v = b - b[:, loss.columns.get_loc("shift")][:, None]
    r["lo"], r["hi"] = np.quantile(v, [0.025, 0.975], axis=0)
    return r.sort_values("rmse")


def do(file, ends, step=10):
    d = readtable(file, step)
    rows = []
    for end in ends:
        t, p = run(d, end, step)
        prefix = f"{file}-{step}-{end}"
        p.to_csv(O / f"{prefix}-fit.csv", index=False)
        t.to_csv(O / f"{prefix}-table.csv", index=False)
        rows.append(t)
    r = compare(pd.concat(rows, ignore_index=True))
    r.to_csv(O / f"{file}-{step}-scores.csv")
    print(
        file,
        step,
        r.head(5).round(5).to_string(),
        r.loc[["shift", "BwS", "BwSmc", "last", "logit", "6_0.01_speed0.2"]]
        .round(5)
        .to_string(),
        flush=True,
    )


if __name__ == "__main__":
    do("DATAGB", [1929, 1949])
    do("COHA", [1930, 1950])
