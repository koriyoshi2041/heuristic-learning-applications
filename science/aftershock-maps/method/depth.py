"""One question about a known positive cell. No chronology is assumed."""

from study import *


def grid(d):
    z = (-d.z.to_numpy() / 5000).astype(int)
    assert np.array_equal(z, np.repeat(np.arange(10), len(z) // 10))
    assert all(
        np.array_equal(np.tile(a[: len(z) // 10], 10), a)
        for a in (d.x.to_numpy(), d.y.to_numpy())
    )
    return z


def aggregate(d):
    s = np.abs(d[cols].to_numpy()).sum(axis=1)
    z = grid(d)
    depth = z[s >= np.quantile(s, 0.99)].mean()
    return s, z, depth, (d.aftershocksyn.to_numpy() > 0)


def credit(y, score):
    # Per positive, fraction of negatives ranked below it, ties split.
    a = np.sort(score[~y])
    return (a.searchsorted(score[y], "left") + a.searchsorted(score[y], "right")) / (
        2 * len(a)
    )


def train_counts(y, z):
    c = np.bincount(z[y], minlength=10).astype(float)
    return (c[:, None] * c[None, :] - np.diag(c)) / (c.sum() * (c.sum() - 1))


def posterior(C, cut, prior=0.15):
    if cut == 0:
        groups = np.zeros(10, int)
    elif cut == 10:
        groups = np.arange(10)
    else:
        groups = (np.arange(10) >= cut).astype(int)
    p = np.eye(10)[groups] @ np.eye(10)[groups].T @ C
    p += prior * C.sum(axis=0)[None, :] + 1e-5
    return p / p.sum(axis=1, keepdims=True)


def evaluate(y, z, logscore, delta):
    # Every possible known positive, excluded from scoring. AUC is linear in positives.
    counts = np.bincount(z[y], minlength=10)
    cache = {}
    total = 0.0
    for j in np.flatnonzero(counts):
        row = delta[j]
        key = row.tobytes()
        if key not in cache:
            credits = credit(y, logscore + row[z])
            cache[key] = np.bincount(z[y], credits, minlength=10)
        x = cache[key]
        total += counts[j] * x.sum() - x[j]
    return total / (counts.sum() * (counts.sum() - 1))


def development():
    ds = {}
    for name in split("Training")[:22]:
        s, z, h, y = aggregate(load(name))
        if y.sum() >= 2:
            ds[name] = (np.log(s), z, h, y, train_counts(y, z))
    return ds


def develop():
    ds = development()
    out = []
    for n, (ls, z, h, y, c) in ds.items():
        # Omit maps with the same year/location prefix when mimicking transfer.
        donor = [v for k, v in ds.items() if k[:10] != n[:10]]
        C = np.mean([v[-1] for v in donor], axis=0)
        rest = [v for v in donor if (v[2] < 4.5) == (h < 4.5)]
        Dm = np.mean([v[-1] for v in rest], axis=0)
        out.append([n[:16], n[:10], h, 0, 0, credit(y, ls).mean()])
        for cut in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, -1]:
            p = posterior(Dm if cut == -1 else C, max(0, cut))
            for w in [0.25, 0.5, 1.0, 1.5, 2.0, 3.0]:
                out.append(
                    [n[:16], n[:10], h, cut, w, evaluate(y, z, ls, w * np.log(p))]
                )
    a = pd.DataFrame(
        out, columns=["map", "region", "source_layer", "cut", "weight", "auc"]
    )
    a.to_csv(D.parent / "dev.csv", index=False)
    print(
        a.groupby(["region", "cut", "weight"])
        .auc.mean()
        .groupby(["cut", "weight"])
        .mean()
        .unstack()
        .round(5)
    )
    print(a[(a.weight == 0.5)].pivot(index="map", columns="cut", values="auc").round(3))


if __name__ == "__main__":
    develop()
