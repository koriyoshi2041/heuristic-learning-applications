import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "work/packages"))
import numpy as np, pandas as pd

test = set(
    "Chiroptera Soricomorpha Primates Artiodactyla Didelphimorphia Lagomorpha Macroscelidea Pilosa Monotremata Scandentia Microbiotheria Sirenia".split()
)
eco = "Food Climate Habitat Substrate Torpor Islands Mountains".split()


def get():
    import xlrd

    sh = xlrd.open_workbook(ROOT / "source/90_ESM.xls").sheets()[0]
    d = pd.DataFrame(
        [sh.row_values(i) for i in range(7, sh.nrows)], columns=sh.row_values(6)
    )
    d = d[
        [
            "Order",
            "Family",
            "Genus Species",
            "Mass (g)",
            "Temperature (C)",
            "BMR (W)",
            "Reference",
        ]
        + eco
    ].copy()
    d.columns = ["order", "family", "name", "mass", "temp", "bmr", "reference"] + eco
    for c in ("mass", "bmr", "temp"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.loc[d.mass.notna() & (d.name != "Orcinus orca")].copy().reset_index(drop=True)
    assert len(d) == 636 and d.temp.count() == 447 and d.name.nunique() == 636
    d["x"] = np.log10(d.mass)
    d["y"] = np.log10(d.bmr)
    d["test"] = d.order.isin(test)
    return d


if __name__ == "__main__":
    d = get()
    for temp in [False, True]:
        df = d.dropna(subset=["temp"]) if temp else d
        X = [np.ones(len(df)), df.x, df.x**2]
        if temp:
            X.append(1 / (273.15 + df.temp))
        X = np.column_stack(X)
        v = np.linalg.lstsq(X, df.y, rcond=None)[0]
        err = df.y - X @ v
        h = np.linalg.inv(X.T @ X)
        u = err.to_numpy()[:, None] * X
        print(
            temp,
            len(df),
            df.test.sum(),
            df.groupby("test").order.nunique().to_dict(),
            v,
            np.sqrt(np.diag(h @ u.T @ u @ h)),
            1 - sum(err**2) / sum((df.y - df.y.mean()) ** 2),
        )
        dev = df[~df.test].copy()
        x = X[~df.test]
        dev["res"] = dev.y - x @ np.linalg.lstsq(x, dev.y, rcond=None)[0]
        for col in ["order"] + eco:
            print(
                col,
                dev.groupby(col)["res"]
                .agg(["size", "mean"])
                .round(3)
                .sort_values("mean")
                .T.to_string(),
            )
