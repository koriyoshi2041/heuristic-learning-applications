from thermal import *
import pandas as pd


def degree(w):
    return np.rad2deg(np.arctan2(w[..., 0], w[..., 1]))


def within(s, ix):
    last = np.searchsorted(ix, ix - 10)
    take = (ix[last] == ix - 10) & (s.age[ix] >= 40)
    return np.where(take)[0], last[take]


def probe_year(arr, yr):
    s = Data(arr, yr, yr + 1)
    p = json.loads(Path(arr + "_params.json").read_text())
    s.state(p["mean_dyn"])
    ix = np.where(s.score)[0]
    X = s.feats(ix, "dir", 0.5, 0.5, 1)
    y = s.d[ix]
    pairs = within(s, ix)

    def fit(A, b, delta):
        w = np.linalg.lstsq(A, b, rcond=None)[0]
        return [arr, yr, delta, len(b), *w[-2:], degree(w[-2:]), np.linalg.norm(w[-2:])]

    i, j = pairs
    return [fit(X, y, 0), fit(X[i] - X[j], y[i] - y[j], 10)]


def stats(arr):
    rng = np.random.default_rng(299)
    info = []
    years = [2017, 2018, 2019] + ([2020] if arr == "SAT" else [])
    allz = []
    for yr in years:
        z = np.load(f"{arr}{yr}.npz")
        allz.append(pd.DataFrame({k: z[k] for k in z.files}))
    z = pd.concat(allz, ignore_index=True)
    for phase in ["all", "through2019", "2020"]:
        if arr == "Fixed" and phase != "all":
            continue
        t = z if phase == "all" else z[(z.date.dt.year == 2020) == (phase == "2020")]
        for dt in [0, 10]:
            tm = t.date.to_numpy().astype("datetime64[m]").astype(int)
            j = np.searchsorted(tm, tm - dt)
            ok = (tm[j] == tm - dt) & (t.age.to_numpy() >= dt + 30)
            dday = tm[ok] // 1440
            day, grp, n = np.unique(dday, return_inverse=True, return_counts=True)
            ids = rng.integers(0, len(day), (1500, len(day)))
            count = n[ids].sum(axis=1)

            def calc(c):
                val = (t[c] - t.y).to_numpy()
                e = (val - val[j] if dt else val)[ok]
                ss = np.bincount(grp, weights=e * e)
                return np.sqrt(np.sum(ss) / np.sum(n)), np.sqrt(
                    np.sum(ss[ids], axis=1) / count
                )

            a, b = calc("chosen")
            for k in [
                "zero",
                "static",
                "constant",
                "dyn",
                "angle",
                "no_dir",
                "clock",
                "cold",
                "now",
                "lag60",
                "linear",
                "h1",
                "chosen",
                "tree",
            ]:
                m, v = calc(k)
                info.append(
                    [
                        arr,
                        phase,
                        dt,
                        k,
                        len(day),
                        sum(n),
                        m,
                        a - m,
                        *np.quantile(b - v, [0.025, 0.975]),
                    ]
                )
    return info


if __name__ == "__main__":
    rows = []
    tab = []
    for arr in ["Fixed", "SAT"]:
        for yr in range(2015, 2020 + (arr == "SAT")):
            rows += probe_year(arr, yr)
        tab += stats(arr)
    df = pd.DataFrame(
        rows, columns="array year diff n East North deg amplitude".split()
    )
    df.to_csv("axis.csv", index=False)
    print(df.round(3).to_string(index=False))
    a = pd.DataFrame(
        tab,
        columns="array phase change model days minutes RMSE chosen_minus_reference lo95 hi95".split(),
    )
    a.to_csv("summary.csv", index=False)
    print(
        a[a.model.isin(["no_dir", "angle", "chosen", "tree"])]
        .round(4)
        .to_string(index=False)
    )
