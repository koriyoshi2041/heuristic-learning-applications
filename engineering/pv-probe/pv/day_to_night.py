"""Does the loss of response seen in daytime predict the change after dark? One sensor is available as reference."""

from thermal import *
import pandas as pd


def run():
    days = []
    for yr in range(2014, 2021):
        s = Data("SAT", yr, yr + 1)
        p = json.loads(Path("SAT_params.json").read_text())
        s.state(p["mean_dyn"])
        args, w = json.loads(Path("SAT_rule.json").read_text())["chosen"]
        exp = s.t2 + s.feats(np.arange(len(s.y)), *args) @ w
        date = s.dt.astype("datetime64[D]")
        y = s.t1 - s.a
        x = exp - s.a
        u = s.t2 - s.a
        lit = (s.g >= 700) & (s.g < 1000) & (s.v >= 1) & (s.v < 4) & s.valid
        dark = (s.hour >= 1) & (s.hour < 5) & (s.g < 5) & s.valid
        partial = s.valid & (s.g >= 200) & (s.g < 600)
        for d in np.unique(date[lit]):
            a, b = date.searchsorted([d, d + np.timedelta64(2, "D")])
            ii = np.arange(a, b)
            tr = ii[(date[ii] == d) & lit[ii]]
            ni = ii[(date[ii] > d) & dark[ii]]
            dim = ii[(date[ii] > d) & partial[ii]]
            if len(tr) < 30 or len(ni) < 120 or len(dim) < 30:
                continue
            gain = np.clip(x[tr] @ y[tr] / (x[tr] @ x[tr]), 0, 1.25)
            raw = u[tr] @ y[tr] / (u[tr] @ u[tr])
            days.append((str(d), gain, raw, y[ni], u[ni]))
    t = [d for d in days if "2014-08-01" <= d[0] < "2014-09-25"]

    def learn(k=1):
        num = sum((1 - d[k]) * np.mean((d[4] - d[3]) * d[4]) for d in t)
        den = sum((1 - d[k]) ** 2 * np.mean(d[4] ** 2) for d in t)
        return num / den

    c = learn()
    r = learn(2)
    print("2014 fit coefficients", c, r)
    out = []
    for date, g, raw, y, u in days:
        beta = (y @ u) / (u @ u)
        out.append(
            [
                date,
                g,
                raw,
                beta,
                *[
                    np.mean(abs(y - u * f))
                    for f in [
                        1,
                        g,
                        1 - c * (1 - g),
                        1 - r * (1 - raw),
                        1 - 0.75 * (1 - g),
                    ]
                ],
            ]
        )
    z = pd.DataFrame(
        out,
        columns="date gain raw beta ref one transfer raw_transfer three_quarters".split(),
    )
    z.to_csv("night_days.csv", index=False)
    for a, b in [
        ("2014-08-01", "2014-09-25"),
        ("2014-09-27", "2014-12-31"),
        ("2017-01-01", "2020-01-01"),
        ("2020-01-01", "2020-04-01"),
        ("2020-04-03", "2020-08-04"),
    ]:
        q = z[(z.date >= a) & (z.date < b)]
        print(
            a,
            len(q),
            q.iloc[:, 1:4].median().round(4).tolist(),
            q.iloc[:, 4:].mean().round(4).tolist(),
        )


if __name__ == "__main__":
    run()
