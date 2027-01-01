"""Compare equal-size candidate sets on the same volume holdouts."""

from pathlib import Path
import sys, pandas as pd, numpy as np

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
terms = np.column_stack([s, t / (t * t + h * h), t, t * np.log(h)])
rows = []
for tag, m in settings.items():
    a = d[~m]
    c = d[m]
    other = pd.read_csv(Path(__file__).with_name(tag + ".csv"), index_col=0)
    assert (c.index == other.index).all()
    y = c.signature.to_numpy() * g[m]
    result = dict(split=tag, n=len(c))
    for name, x in [
        ("slope", s[m].to_numpy()),
        ("fit_slope", None),
        ("two_terms", None),
        ("four", None),
    ]:
        if x is None:
            p = terms[:, : {"fit_slope": 1, "two_terms": 2, "four": 4}[name]]
            x = p[m] @ np.linalg.lstsq(p[~m], a.signature.to_numpy(), rcond=None)[0]
        lower = 2 * np.floor(x * g[m] / 2)
        misses = (y != lower) & (y != lower + 2)
        result[name + "_miss"] = misses.sum()
        if name == "four":
            assert np.all(misses == ~other.covered.to_numpy())
            out = c[
                [
                    "volume",
                    "signature",
                    "short_geodesic_real_part",
                    "short_geodesic_imag_part",
                    "injectivity_radius",
                ]
            ].copy()
            out["half_slope"] = s[m]
            out["estimated"] = x
            out["difference"] = x - c.signature.to_numpy()
            out[misses].to_csv(tag + "_exceptions.csv")
            result["max_gap"] = np.max(np.abs(x - c.signature.to_numpy()))
    rows.append(result)
print(pd.DataFrame(rows).to_string(index=False))
pd.DataFrame(rows).to_csv("candidate_sets.csv", index=False)
