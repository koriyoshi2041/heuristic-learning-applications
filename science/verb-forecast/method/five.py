from escape import *


def improve(t, I):
    w = signals(I)
    out = {"rare": w["5_0.1_0.3_0"], "gate": w["4_0.1_0.3_0"]}
    out["rareGLM"] = (out["rare"] + t["reg4_0.5"]) / 2
    out["gateGB"] = (out["gate"] + t.GB) / 2
    out["GB_GLM"] = (t.GB + t["reg4_0.5"]) / 2
    out["noSlow_GLM"] = (t.noSlow + t["reg4_0.5"]) / 2
    out["GB_noSlow"] = (t.GB + t.noSlow) / 2
    out["threeway"] = (out["rareGLM"] + out["gateGB"]) / 2
    return t.assign(**out)


def rerun():
    for file, ends in [("COHA", [1930, 1950]), ("DATAGB", [1929, 1949])]:
        rows = []
        d = readtable(file)
        for end in ends:
            (I, C, F), names = setup(d, end)
            t = pd.read_csv(O / f"{file}-10-{end}-table.csv")
            assert names == list(t.word)
            rows.append(improve(t, I))
        r = compare(pd.concat(rows, ignore_index=True))
        r.to_csv(O / f"{file}-10-reuse.csv")
        print(file, r.head(5).round(5).to_string(), flush=True)


def report(t):
    s = compare(t)
    e = t.iloc[:, 3:].subtract(t.target, axis=0)
    loss = e.pow(2).groupby(t.word).mean()
    n = len(loss)
    rng = np.random.default_rng(628)
    w = rng.multinomial(n, np.full(n, 1 / n), size=10000)
    b = np.sqrt((w @ loss.to_numpy()) / n)
    v = b - b[:, loss.columns.get_loc("rareGLM")][:, None]
    conf = pd.DataFrame(
        np.quantile(v, [0.025, 0.975], axis=0).T,
        columns=["lo", "hi"],
        index=loss.columns,
    )
    return s[["n", "rmse", "mae"]].join(conf)


def check():
    rows = []
    file = "DATAGB"
    d = readtable(file, 5)
    for end in [1859, 1889, 1919, 1949, 1979]:
        (I, C, F), names = setup(d, end, 5)
        t, p = run(d, end, 5)
        assert names == list(t.word)
        t = improve(t, I)
        rows.append(t)
        p.to_csv(O / f"{file}-5-{end}-fit.csv", index=False)
        t.to_csv(O / f"{file}-5-{end}-table.csv", index=False)
        print(end, len(t), flush=True)
    for label, v in [("past", rows[:2]), ("later", rows[2:]), ("all", rows)]:
        r = report(pd.concat(v, ignore_index=True))
        r.to_csv(O / f"{file}-5-{label}.csv")
        print(
            label,
            r.head(5).round(5).to_string(),
            r.loc[["rareGLM", "BwS", "BwSmc", "GB", "reg4_0.5", "shift"]]
            .round(5)
            .to_string(),
            flush=True,
        )


if __name__ == "__main__":
    rerun()
    check()
