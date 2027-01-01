from geom import *
from collections import Counter


def library():
    rows = []
    for n in development():
        s, z, h, y = aggregate(read(n))
        rows.append((n, h, len(z) // 10, np.bincount(z[y], minlength=10) / y.sum()))
    return rows


def prior(bank, n, h, size, mode):
    b = [t for t in bank if t[0][:10] != n[:10]]
    assert len(b) > 0
    dp = np.array([t[1] for t in b])
    sizes = np.array([t[2] for t in b])
    freq = np.array([t[3] for t in b])
    c = Counter(t[0][:10] for t in b)
    if mode == "step":
        return np.mean(freq[(dp >= 4.5) == (h >= 4.5)], 0) + 1e-5 / 1.15
    if mode == "global":
        return freq.mean(0) + 1e-5
    if mode in ["size", "both", "near", "honly"]:
        w = np.exp(
            -0.5
            * (
                (np.log(sizes / size) / 0.43) ** 2 * (mode != "honly")
                + ((dp - h) / 1.7) ** 2 * (mode != "size")
            )
        )
        w /= np.asarray([c[t[0][:10]] for t in b])
        w += 0.003
        p = np.average(freq, axis=0, weights=w)
        return p
    # Train a region-balanced land/shallow, offshore/deep depth mixture.
    coast = (np.log(size / 2400) / 0.27) + (h - 3) * 0.9
    ws = np.array([1 / c[t[0][:10]] for t in b])
    fs = np.average(
        freq[(dp < 4.5) & (sizes < 2200)],
        axis=0,
        weights=ws[(dp < 4.5) & (sizes < 2200)],
    )
    fd = np.average(
        freq[(dp >= 4.5) | (sizes >= 2200)],
        axis=0,
        weights=ws[(dp >= 4.5) | (sizes >= 2200)],
    )
    v = expit(coast)
    if mode == "logit":
        return fs * (1 - v) + fd * v
    if mode == "max":
        v = expit(max(np.log(size / 2700) / 0.25, (h - 3.6) * 1.9))
        return fs * (1 - v) + fd * v
    raise ValueError(mode)


def features(d):
    s, z, h, y = aggregate(d)
    ix, m = loc(d)
    ls = np.log(s)
    n = len(ls) // 10
    a = np.zeros_like(m)
    a[ix] = ls
    edge = distance_transform_edt(np.pad(m[0], 1))[1:-1, 1:-1][ix[1:]]
    peak = a.max(0)[ix[1:]]
    avg = a.mean(0)[ix[1:]]

    def blur(q):
        return gaussian_filter(q, (4, 2, 2), mode="constant")[ix]

    sq = np.zeros_like(m)
    sq[ix] = np.sqrt(s)
    rms = 2 * np.log(blur(sq) / blur(m))
    flat = (
        gaussian_filter(a.max(0), (2, 2), mode="constant")[ix[1:]]
        / gaussian_filter(m[0], (2, 2), mode="constant")[ix[1:]]
    )
    # Stress at column maximum plus distance from the map boundary.
    return (
        dict(raw=ls, edge=edge * 0.1, peak=peak, avg=avg, rms=rms, flat=flat),
        z,
        h,
        y,
    )


def centers(f):
    return {k: (v - v.mean()) / v.std() for k, v in f.items()}


def maps(which):
    if which == "dev":
        return list(development())
    if which == "new":
        return json.loads((root / "fresh.json").read_text())
    return split(which)


def optimize():
    bank = library()
    rng = np.random.default_rng(1907)
    rows = []
    pkeys = ["step", "global", "honly", "size", "both", "logit", "max"]
    names = ["raw", "peak", "edge", "flat", "rms", "hybrid", "mix", "third"]
    for task in ["dev", "Testing", "Extra"]:
        for n in maps(task):
            d = read(n)
            f, z, h, y = features(d)
            m = centers(f)
            m["hybrid"] = 0.5 * (m["edge"] + m["peak"])
            m["mix"] = 0.5 * (m["edge"] + m["rms"])
            m["third"] = (m["raw"] + m["edge"] + m["flat"]) / 3
            neg = rng.choice(np.flatnonzero(~y), size=18000)
            pos = rng.choice(np.flatnonzero(y), size=18000)
            table = np.stack([m[k][pos] - m[k][neg] for k in names])
            for k in pkeys:
                lp = np.log(prior(bank, n, h, len(z) // 10, k))
                delta = lp[z[pos]] - lp[z[neg]]
                for beta in [0.25, 0.5, 0.75, 1.0, 1.5, 2.0]:
                    score = table + beta * delta
                    stats = ((score > 0) + 0.5 * (score == 0)).mean(1)
                    for j, name in enumerate(names):
                        rows.append((task, n[:10], n[:16], name, k, beta, stats[j]))
    a = pd.DataFrame(
        rows, columns=["split", "group", "map", "rule", "prior", "beta", "auc"]
    )
    a.to_csv("pilot.csv", index=False)
    b = (
        a.groupby(["split", "group", "rule", "prior", "beta"])
        .auc.mean()
        .groupby(["split", "rule", "prior", "beta"])
        .mean()
        .unstack(0)
    )
    b["mean"] = b.mean(axis=1)
    for key in ["mean", "dev", "Extra", "Testing"]:
        print(b.sort_values(key, ascending=False).head(7).round(5))


if __name__ == "__main__":
    optimize()
