from pathlib import Path
import numpy as np
from scipy.spatial.distance import pdist, squareform
from scipy.sparse.csgraph import minimum_spanning_tree, connected_components
from scipy.sparse import coo_matrix
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import adjusted_rand_score as ari
import pandas as pd, sys


def data(name):
    x = np.loadtxt(name + ".data.gz")
    y = np.loadtxt(name + ".labels0.gz", dtype=int)
    return x, y, len(np.unique(y[y > 0]))


def dpc(d, k, dc):
    # Same Gaussian kernel as the authors' MATLAB code. Automatic top-k gamma replaces manual selection.
    rho = np.zeros(len(d))
    for i in range(0, len(d), 200):
        rho[i : i + 200] = np.exp(-np.square(d[i : i + 200] / dc)).sum(axis=1) - 1
    order = np.argsort(-rho, kind="stable")
    par = np.zeros(len(d), int)
    delta = np.zeros(len(d))
    for j, v in enumerate(order[1:], 1):
        p = order[np.argmin(d[v, order[:j]])]
        par[v] = p
        delta[v] = d[v, p]
    delta[order[0]] = delta.max()
    centers = np.argsort(-rho * delta, kind="stable")[:k]
    assert order[0] in centers
    labels = np.full(len(d), -1)
    labels[centers] = np.arange(k)
    for v in order:
        if labels[v] < 0:
            labels[v] = labels[par[v]]
    return labels


def edges(d, reach):
    # Kruskal: note the number of points already connected on BOTH sides just before a merger.
    n = len(d)
    if reach > 1:
        r = np.partition(d, reach, axis=1)[:, reach]
        w = np.maximum(d, r[:, None])
        np.maximum(w, r[None, :], out=w)
        np.fill_diagonal(w, 0)
    else:
        w = d
    tree = minimum_spanning_tree(w).tocoo()
    assert len(tree.data) == n - 1
    parent = np.arange(n)
    sizes = np.ones(n, int)

    def root(a):
        while a != parent[a]:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    records = []
    for z in np.argsort(tree.data, kind="stable"):
        i, j = tree.row[z], tree.col[z]
        a, b = root(i), root(j)
        records.append((i, j, tree.data[z], min(sizes[a], sizes[b])))
        if sizes[a] < sizes[b]:
            a, b = b, a
        sizes[a] += sizes[b]
        parent[b] = a
    return np.array(records).T


def cut(e, k, p):
    i, j, w, n = e
    score = w * n**p
    keep = np.argsort(score, kind="stable")[: len(w) - k + 1]
    t = coo_matrix(
        (w[keep], (i[keep].astype(int), j[keep].astype(int))), shape=(len(w) + 1,) * 2
    )
    nc, y = connected_components(t, directed=False)
    assert nc == k
    return y


def compare(name, dev):
    x, y, k = data(name)
    ok = y > 0

    def score(p):
        return ari(y[ok], p[ok])

    row = dict(dataset=name, n=len(x), k=k, scored=ok.sum())
    ds = pdist(x)
    dc = np.partition(ds, int(len(ds) * 0.02 + 0.5) - 1)[int(len(ds) * 0.02 + 0.5) - 1]
    d = squareform(ds)
    del ds
    assert dc > 0
    d[d == 0] = dc * 1e-6
    np.fill_diagonal(d, 0.0)
    row["density_peaks"] = score(dpc(d, k, dc))
    row["kmeans"] = score(KMeans(k, n_init=20, random_state=7).fit_predict(x))
    row["ward"] = score(
        AgglomerativeClustering(n_clusters=k, linkage="ward").fit_predict(x)
    )
    for reach in [1, 3, 6, 10] if dev else [1, 6]:
        e = edges(d, reach)
        for p in [0, 0.15, 0.25, 0.4, 0.6, 0.8, 1] if dev else [0, 0.4]:
            row[f"r{reach}_{p}"] = score(cut(e, k, p))
    return row


if __name__ == "__main__":
    dev = sys.argv[1] == "dev"
    rows = []
    for s in ["sipu"] if dev else ["fcps", "wut"]:
        for path in sorted(Path(s).glob("*.data.gz")):
            name = str(path)[:-8]
            n = len(np.loadtxt(path))
            if n <= 5000:
                r = compare(name, dev)
                rows.append(r)
                print(
                    name,
                    round(r["density_peaks"], 3),
                    round(r["r1_0"], 3),
                    round(r["r1_0.4"], 3),
                    flush=True,
                )
                pd.DataFrame(rows).to_csv(sys.argv[1] + ".csv", index=False)
    print(pd.DataFrame(rows).mean(numeric_only=True).round(3))
