"""Diagnostic after inspecting high-volume outliers. No labels needed to define the periodic coordinates."""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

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
r = d.meridinal_translation_real
v = d.meridinal_translation_imag
s = 0.5 * d.longitudinal_translation * r / (r * r + v * v)
g = np.where(s >= 0, 1, -1)
t = d.short_geodesic_imag_part
u = np.sin(t)
p = u / (2 * (np.cosh(h) - np.cos(t)))
forms = {
    "old": np.column_stack([s, t / (h * h + t * t), t, t * np.log(h)]),
    "periodic2": np.column_stack([s, p]),
    "periodic4": np.column_stack([s, p, u, u * np.log(h)]),
}
rows = []
for tag, m in settings.items():
    for name, x in forms.items():
        coeff = np.linalg.lstsq(x[~m], d.signature[~m].to_numpy(), rcond=None)[0]
        val = x[m] @ coeff
        y = d.signature[m].to_numpy()
        lower = 2 * np.floor(val * g[m] / 2)
        miss = (y * g[m] != lower) & (y * g[m] != lower + 2)
        near = np.pi - np.abs(t[m].to_numpy()) < 0.2
        err = val - y
        rows.append(
            dict(
                split=tag,
                model=name,
                n=len(y),
                miss=sum(miss),
                near_pi_n=sum(near),
                near_pi_miss=sum(miss & near),
                mae=np.abs(err).mean(),
                correct=(2 * np.rint(val / 2) == y).mean(),
                max_error=np.max(abs(err)),
                coef=str(coeff),
            )
        )
print(pd.DataFrame(rows).to_string(index=False))
pd.DataFrame(rows).to_csv("periodic.csv", index=False)
