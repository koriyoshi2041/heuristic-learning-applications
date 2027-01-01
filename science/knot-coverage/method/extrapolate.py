"""Run with a path to the CSV from https://storage.googleapis.com/maths_conjectures/knot_theory/knot_theory_invariants.csv"""

import sys
from pathlib import Path
import pandas as pd, numpy as np
from lightgbm import LGBMRegressor, LGBMClassifier


def slope(d):
    r = d.meridinal_translation_real.to_numpy()
    v = d.meridinal_translation_imag.to_numpy()
    return 0.5 * d.longitudinal_translation.to_numpy() * r / (r * r + v * v)


def simple(d):
    s = slope(d)
    h = d.short_geodesic_real_part.to_numpy()
    t = d.short_geodesic_imag_part.to_numpy()
    return np.column_stack([s, t / (t * t + h * h), t, t * np.log(h)])


def features(d, beta):
    x = d.drop(columns="signature").copy()
    s = slope(d)
    g = np.where(s >= 0, 1, -1)
    h = d.short_geodesic_real_part.to_numpy()
    t = d.short_geodesic_imag_part.to_numpy() * g
    u = d.meridinal_translation_real.to_numpy() * g
    v = d.meridinal_translation_imag.to_numpy()
    l = d.longitudinal_translation.to_numpy()
    V = d.volume.to_numpy()
    cs = d.chern_simons.to_numpy() * g
    r = 2 * d.injectivity_radius.to_numpy()
    C = d.cusp_volume.to_numpy()
    b = (simple(d) @ beta) * g
    x["short_geodesic_imag_part"] = t
    x["meridinal_translation_real"] = u
    x["chern_simons"] = cs
    x["s"] = abs(s)
    x["score"] = b
    x["drift"] = t / (h * h + t * t)
    x["logterm"] = t * np.log(h)
    more = pd.DataFrame(
        dict(
            gap=h - r,
            has=(h - r > 1e-5).astype(float),
            abs_t=abs(t),
            volume_ratio=C / V,
            cusp_tilt=l / v,
            u_norm=np.hypot(u, v),
            image=l * v / (u * u + v * v),
            cusp_height=C / (u * u + v * v),
            volume_loss=V - C,
            area=l * v / C,
            sn=abs(s) / V,
            reciprocal=h / (h * h + t * t),
            cos_t=np.cos(t),
            sint=np.sin(t),
            normalized_u=u / v,
            vol_norm=V / (u * u + v * v),
            cs_phase=np.sin(cs * 4 * np.pi),
            cs_magnitude=abs(cs),
            angle=np.arctan2(v, u),
            cs_sign=np.sign(cs),
            real_n=u * l,
            real_v=u * v,
            adj_count=d.hyperbolic_adjoint_torsion_degree.to_numpy() / V,
            degree_count=d.hyperbolic_torsion_degree.to_numpy() / V,
        )
    )
    return np.asarray(x), more.values, g, b


d = pd.read_csv(sys.argv[1], index_col=0)
d = d.drop_duplicates(subset=list(d.columns.drop("signature")))
assert len(d) == 70842
grp = d.volume.round(4)
h = d.short_geodesic_real_part
settings = {
    "high_volume": grp >= grp.quantile(0.9),
    "low_volume": grp <= grp.quantile(0.1),
    "shortest": grp.isin(grp[h <= h.quantile(0.1)]),
}
rows = []
for tag, mask in settings.items():
    a = d[~mask]
    c = d[mask]
    assert not set(grp[mask]) & set(grp[~mask])
    coef = np.linalg.lstsq(simple(a), a.signature.to_numpy(), rcond=None)[0]

    def form(f):
        x, u, g, q = features(f, coef)
        l = np.floor(q / 2) * 2
        return np.c_[x, u, q - l - 1], g, q, l

    x, g, q, l = form(a)
    t, o, r, z = form(c)
    y = a.signature.to_numpy() * g
    opt = dict(
        n_jobs=2,
        num_leaves=31,
        n_estimators=600,
        learning_rate=0.08,
        subsample_freq=1,
        reg_lambda=1,
        random_state=2,
        colsample_bytree=0.8,
        subsample=0.85,
        verbosity=-1,
    )

    def reg(y):
        return LGBMRegressor(**opt).fit(x, y).booster_.predict(t, num_threads=2)

    pred = (
        LGBMClassifier(**opt)
        .fit(x, (y > l).astype(int))
        .booster_.predict(t, num_threads=2)
    )
    truth = c.signature.to_numpy() * o
    out = pd.DataFrame(
        dict(
            group=grp[mask],
            target=truth * o,
            covered=(truth == z) | (truth == z + 2),
            formula=(2 * np.rint(r / 2) == truth),
            two=(z + 2 * (pred >= 0.5) == truth),
            direct=(2 * np.rint(reg(y) / 2) == truth),
            residual=(2 * np.rint((r + reg(y - q)) / 2) == truth),
        )
    )
    out.to_csv(tag + ".csv")
    row = dict(
        split=tag,
        n=len(c),
        groups=out.group.nunique(),
        **out.drop(columns=["group", "target"]).mean().to_dict(),
    )
    rng = np.random.default_rng(31051)
    m = (
        out.groupby("group")
        .agg(
            n=("group", "size"),
            two=("two", "sum"),
            direct=("direct", "sum"),
            residual=("residual", "sum"),
        )
        .to_numpy()
    )
    b = np.vstack([m[rng.integers(0, len(m), (100, len(m)))].sum(1) for _ in range(40)])
    for k, key in [(2, "direct"), (3, "residual")]:
        row[key + "_lo"], row[key + "_hi"] = np.quantile(
            (b[:, 1] - b[:, k]) / b[:, 0], [0.025, 0.975]
        )
    print(row, flush=True)
    rows.append(row)
pd.DataFrame(rows).to_csv("scores.csv", index=False)
