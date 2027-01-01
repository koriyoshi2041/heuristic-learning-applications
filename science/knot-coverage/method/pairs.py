"""Refit the five candidate rules from the original invariant table."""

from pathlib import Path
import numpy as np
import pandas as pd
import sys

d = pd.read_csv(sys.argv[1], index_col=0)
d = d.drop_duplicates(subset=list(d.columns.drop("signature")))
assert len(d) == 70842
groups = d.volume.round(4)
h = d.short_geodesic_real_part
t = d.short_geodesic_imag_part
r = d.meridinal_translation_real
v = d.meridinal_translation_imag
s = 0.5 * d.longitudinal_translation * r / (r * r + v * v)
sign = np.where(s >= 0, 1, -1)
u = np.sin(t)
x = np.column_stack([s, t / (t * t + h * h), t, t * np.log(h)])
p = np.column_stack([s, u / (2 * (np.cosh(h) - np.cos(t))), u, u * np.log(h)])
target = d.signature.to_numpy()
tables = []
for name, m in [
    ("high_volume", groups >= groups.quantile(0.9)),
    ("low_volume", groups <= groups.quantile(0.1)),
    ("shortest", groups.isin(groups[h <= h.quantile(0.1)])),
]:
    assert set(groups[m]).isdisjoint(groups[~m])
    out = pd.DataFrame({"split": name, "target": (target[m] * sign[m]).astype(int)})
    for method, z in [
        ("slope", None),
        ("fit_slope", x[:, :1]),
        ("two_terms", x[:, :2]),
        ("four", x),
        ("periodic", p),
    ]:
        q = (
            s[m].to_numpy()
            if z is None
            else z[m] @ np.linalg.lstsq(z[~m], target[~m], rcond=None)[0]
        )
        out[method] = 2 * np.floor(q * sign[m] / 2).astype(int)
    tables.append(out)
pd.concat(tables, ignore_index=True).to_csv("pairs.csv", index=False)
