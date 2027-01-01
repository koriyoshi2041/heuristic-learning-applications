from pathlib import Path
import numpy as np, pandas as pd, os, sys

ROOT = Path(__file__).resolve().parent
S = ROOT / "source"


def encode(df):
    a, b, x, n = df.a, df.b, df.x, df.na
    q = a / b
    df["gold"] = (a + x) / (np.sqrt(2) * (b + x))
    df["mu"] = b / x
    df["tau"] = x / b - n**2 + n * q / np.log(q)
    df["margin"] = 4.18 - df.tau
    return df


def single():
    os.chdir(S)
    sys.path.insert(0, str(S))
    from PredictPerovskites import PredictABX3

    src = pd.read_csv(S / "TableS1.csv")
    rows = []
    for row in src.to_dict("records"):
        p = PredictABX3(row["ABX3"])
        assert p.tau_pred == row["tau_pred"] and p.t_pred == row["t_pred"]
        rows.append(
            (
                row["ABX3"],
                row["A"],
                row["B"],
                row["X"],
                p.nA,
                p.nB,
                p.nX,
                p.rA,
                p.rB,
                p.rX,
                row["is_train"],
                int(row["exp_label"]),
                p.tau_pred,
                p.t_pred,
            )
        )
    d = encode(
        pd.DataFrame(
            rows, columns="formula A B X na nb nx a b x train y bartel gs".split()
        )
    )
    assert np.all((d.margin > 0) == (d.bartel == 1))
    assert np.all(((d.gold > 0.825) & (d.gold < 1.059)) == (d.gs == 1))
    d.to_csv(ROOT / "data/single.csv", index=False)
    os.chdir(ROOT)


def double():
    d = pd.read_csv(S / "icsd_A2BBX6.csv")
    v = pd.DataFrame(
        dict(
            formula=d.A2BBX6,
            A=d.A,
            B=d.B1 + "-" + d.B2,
            X=d.X,
            na=d.nA,
            nb=(d.nB1 + d.nB2) / 2,
            nx=d.nX,
            a=d.rA,
            b=(d.rB1 + d.rB2) / 2,
            x=d.rX,
            train=-1,
            y=d.icsd_label,
            bartel=d.tau_pred,
            gs=d.t_pred,
        )
    )
    v = encode(v)
    print(
        "official and recalculated labels disagree: tau",
        np.sum((v.margin > 0) != (v.bartel == 1)),
        "gold",
        np.sum(((v.gold > 0.825) & (v.gold < 1.059)) != (v.gs == 1)),
    )
    v.to_csv(ROOT / "data/double.csv", index=False)


if __name__ == "__main__":
    single()
    if "--double" in sys.argv:
        double()
