from pathlib import Path
import numpy as np, pandas as pd
from sklearn.model_selection import GroupShuffleSplit


def data(seed=727):
    d = pd.read_csv(Path(__file__).resolve().parent.parent / "knots.csv", index_col=0)
    d = d.drop_duplicates(subset=list(d.columns.drop("signature")))

    def divide(x, size):
        i, j = next(
            GroupShuffleSplit(1, test_size=size, random_state=seed).split(
                x, groups=x.volume.round(4)
            )
        )
        return x.iloc[i].copy(), x.iloc[j].copy()

    a, r = divide(d, 0.25)
    b, c = divide(r, 0.5)
    assert all(
        not (set(p.volume.round(4)) & set(q.volume.round(4)))
        for p, q in ((a, b), (a, c), (b, c))
    )
    return a, b, c


def slope(d):
    r = d.meridinal_translation_real.to_numpy()
    v = d.meridinal_translation_imag.to_numpy()
    return 0.5 * d.longitudinal_translation.to_numpy() * r / (r * r + v * v)


def simple(d):
    s = slope(d)
    h = d.short_geodesic_real_part.to_numpy()
    t = d.short_geodesic_imag_part.to_numpy()
    return np.column_stack([s, t / (t * t + h * h), t, t * np.log(h)])


def formula(d):
    return simple(d) @ np.array([0.875796, -0.540891, 0.018223, 0.196705])


if __name__ == "__main__":
    train, dev, test = data()
    print(train.shape, dev.shape, test.shape)
    print(train.describe().T.to_string())
    print(train.to_string(max_rows=10))
    s = slope(train)
    q = formula(train)
    y = train.signature.to_numpy()
    print(
        "opposite signs",
        np.count_nonzero(y * s < 0),
        np.count_nonzero((s == 0) & (y != 0)),
    )
    e = pd.DataFrame(
        dict(
            x=s,
            v=train.volume,
            y=y,
            l=train.short_geodesic_real_part,
            t=train.short_geodesic_imag_part,
            c=train.chern_simons,
            delta=(y - q) * np.sign(s),
            err=(y != np.rint(q / 2) * 2),
            absdelta=abs(y - q),
            est=q,
            degree=train.hyperbolic_torsion_degree,
            adj=train.hyperbolic_adjoint_torsion_degree,
        )
    )
    print(e.nlargest(14, "absdelta").round(3).to_string())
    print(
        e.groupby(["adj", "degree"])
        .agg({"absdelta": ["size", "mean"], "err": "mean"})
        .round(3)
        .to_string()
    )
