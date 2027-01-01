"""Replay the exploratory fork after an alert, using electrical power per unit sunlight."""

from independent import rolling
from thermal import *
import pandas as pd


def run():
    z = np.load("panels.npz")
    d = z["date"]
    res = []
    ext = []
    for rack in ["Fixed", "SAT"]:
        g1, g2 = [
            z[k].astype(float) for k in z.files if k.startswith(rack + "_Irradiance")
        ]
        g = (g1 + g2) / 2
        T1, T2 = [
            z[k].astype(float) for k in z.files if k.startswith(rack + "_Temp_PV")
        ]
        a = z["WS_Temp_Air_Outdoor_Amb"]
        v = z[rack + "_DC_Voltage_PV_String"].astype(float)
        i = z[rack + "_DC_Current_PV_String"].astype(float)
        p = v * i
        for one, t, u in [("A", T1 - a, T2 - a), ("B", T2 - a, T1 - a)]:
            ok = (
                (u >= 15)
                & (g >= 700)
                & (g < 1600)
                & (a > -35)
                & (a < 55)
                & (T1 > -35)
                & (T1 < 100)
                & (T2 > -35)
                & (T2 < 100)
            )
            good = rolling(ok) >= 10
            resp = rolling(np.where(ok, t * u, 0)) / np.maximum(
                rolling(np.where(ok, u * u, 0)), 1
            )
            power = rolling(np.where(ok, p, 0)) / np.maximum(
                rolling(np.where(ok, 2.4 * g, 0)), 1
            )
            ix = np.flatnonzero(good & (resp < 0.5))
            for j in ix:
                res.append(
                    [
                        rack,
                        one,
                        str(d[j]),
                        resp[j],
                        power[j],
                        a[j],
                        t[j] + a[j],
                        u[j] + a[j],
                        g[j],
                        p[j],
                    ]
                )
            for day in np.unique(d[ix].astype("datetime64[D]")):
                k = ix[d[ix].astype("datetime64[D]") == day]
                j = k[0]
                ext.append(
                    [
                        rack,
                        one,
                        str(day),
                        str(d[j]),
                        str(d[k[-1]]),
                        len(k),
                        resp[j],
                        power[j],
                        np.median(power[k]),
                        np.median(t[k] + a[k]),
                    ]
                )
    df = pd.DataFrame(
        ext,
        columns="rack sensor day first last n gain_first power_first power_med low_T_med".split(),
    )
    df.to_csv("diagnostic_events.csv", index=False)
    df["year"] = df.day.str[:4]
    print(
        df.groupby(["rack", "year"])[["power_first", "power_med", "low_T_med"]]
        .agg(["size", "min", "median", "max"])
        .round(4)
        .to_string()
    )
    print(df.groupby(["rack", "year"]).head(1).round(4).to_string(index=False))
    r = pd.DataFrame(
        res,
        columns="rack sensor time ratio relative_power air low high G power".split(),
    )
    r.to_csv("diagnostic_windows.csv", float_format="%.4f", index=False)
    print(
        r.groupby([r.rack, r.time.str[:4]])
        .relative_power.agg(["size", "min", "median", "max"])
        .round(4)
        .to_string()
    )


if __name__ == "__main__":
    run()
