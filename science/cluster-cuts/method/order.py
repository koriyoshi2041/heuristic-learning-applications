"""Check whether the file's original row order matters, using a different MST implementation."""

from peaks import *
from scipy.cluster.hierarchy import single


def recut(x, k, p=0.4):
    n = len(x)
    Z = single(x)
    counts = np.r_[np.ones(n), Z[:, 3]]
    score = (
        Z[:, 2]
        * np.minimum(counts[Z[:, 0].astype(int)], counts[Z[:, 1].astype(int)]) ** p
    )
    # Map each cluster merger back to an edge of minimal length, even when an earlier cut separates its children.
    parts = [[i] for i in range(n)]
    links = []
    from scipy.spatial.distance import cdist

    for a, b, w, c in Z:
        l, r = parts[int(a)], parts[int(b)]
        mat = cdist(x[l], x[r])
        i, j = np.unravel_index(mat.argmin(), mat.shape)
        assert np.isclose(w, mat[i, j])
        links.append((l[i], r[j]))
        parts.append(l + r)
    keep = np.argsort(score, kind="stable")[: n - k]
    mat = coo_matrix((np.ones(n - k), np.array(links)[keep].T), shape=(n, n))
    return connected_components(mat, directed=False)[1]


if __name__ == "__main__":
    r = np.random.default_rng(1907)
    rows = []
    for name in pd.read_csv("test.csv").dataset:
        x, y, k = data(name)
        for seed in range(3):
            idx = r.permutation(len(x))
            order_y = y[idx]
            rows.append((name, seed, ari(order_y, recut(x[idx], k))))
    z = pd.DataFrame(rows, columns=["dataset", "shuffle", "ari"])
    z.to_csv("order.csv", index=False)
    print(z.groupby("shuffle").ari.mean())
