from peaks import *
import genieclust
from sklearn.cluster import HDBSCAN


def compare_extended(name):
    x, y, k = data(name)
    ok = y > 0

    def score(p):
        return ari(y[ok], p[ok])

    out = {"dataset": name}
    for g in [0.1, 0.3, 0.5, 0.7]:
        out[f"genie{g}"] = score(
            genieclust.Genie(n_clusters=k, gini_threshold=g).fit_predict(x)
        )
    for m in [5, 15]:
        out[f"hdb{m}"] = score(HDBSCAN(min_cluster_size=m).fit_predict(x))
    return out


for split in ("dev", "test"):
    d = pd.read_csv(split + ".csv")
    m = pd.DataFrame([compare_extended(name) for name in d.dataset])
    d = d.merge(m, on="dataset")
    d.to_csv(split + "_plus.csv", index=False)
    keys = ["r1_0.4", "density_peaks"] + list(m)[1:]
    print(split, d[keys].mean())
    print(d.groupby(d.dataset.str.split("/").str[0])[keys].mean().round(4).to_string())
