from retest import *


def obtain():
    data = pd.read_csv("external/raw7", comment="#", sep="\t", dtype=str)
    data = data[pd.to_numeric(data.BJD, errors="coerce").notna()].copy()
    for nm in ("BJD", "dRV", "e_dRV", "Inst"):
        data[nm] = pd.to_numeric(data[nm])
    data.BJD += 2450000
    assert len(data) == 722
    return data.sort_values("BJD")


def samples():
    d = obtain()
    n = d.loc[d.Inst == 5]
    h = d.loc[
        (d.Inst == 2)
        & (np.floor(d.BJD) >= np.floor(n.BJD.min()))
        & (np.floor(d.BJD) <= np.floor(n.BJD.max()))
    ]
    assert len(n) == 149 and len(h) > 30
    return {
        key: v[["BJD", "dRV", "e_dRV", "Inst"]].to_numpy()
        for key, v in [("NIRPS", n), ("HARPS", h)]
    }


if __name__ == "__main__":
    d = samples()
    models, _ = assemble()
    for k, a in d.items():
        print(k, a[4, 0] - a[0, 0], len(a))
    score(estimates(d, models), "external")
