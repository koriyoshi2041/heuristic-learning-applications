from pathlib import Path
import os, sys

P = Path(__file__).resolve().parent
D = P.parent.parent / "planet-periods"
sys.path.insert(0, str(D))
from challenge import *

os.chdir(P)
import pandas as pd


def old():
    os.chdir(D)
    a, b = proxima()
    os.chdir(P)
    return a, b


def esp():
    return dict(np.load(D / "data/espresso.npz"))


def params():
    z = pd.read_csv(D / "results/params.csv")
    return {
        row.method: dict(P=row.period, K=row.K, T=row["T"])
        for _, row in z[z.star == "Proxima"].iterrows()
    }


if __name__ == "__main__":
    a, b = old()
    for k, te in dict(PRD=b, **esp()).items():
        t, y, e, g = te.T
        print(
            k,
            np.round(t[:5] - t[0], 1),
            np.round(y[:5] - y.mean(), 2),
            round(np.mean(y[:5]) - y.mean(), 2),
        )
        for name in ["GLS", "jitter", "rule"]:
            y0 = wave(params()[name], t)
            r = y - y0
            print(
                name, np.round([np.mean(r[:5]) - r.mean(), np.std(r[5:]), np.std(r)], 2)
            )
