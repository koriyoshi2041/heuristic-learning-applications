"""Wait until the 700 nm reading to choose the fourth band. Exploratory transfer."""

import follow as f
from follow import *
from rework import newdev, fam

simple = f.features
last = [640, 650, *range(720, 801, 10)]


def seen(v):
    x, t, y = v[:, ix([670, 700, 850])].T
    return {
        **simple(v),
        "700": t,
        "first_rise": t - x,
        "progress": (t - x) / np.where(abs(y - x) > 1e-8, y - x, 1e-8),
        "chord": t - x - (y - x) / 6,
    }


def run():
    f.features = seen
    dev, u = newdev()
    t, v = cases(False)
    allv = np.vstack([u, v])
    nv = len(u)
    z = np.stack([reject(allv, (670, 700, 850, j)) for j in last], axis=1)
    first = reject(allv, RED)
    third = reject(allv, RED + (700,))
    assert np.all(z[third])
    valid = ~first[nv:]
    d = z[:nv]
    out = z[nv:]
    geo = np.array([fam(j) for i, j, r in dev])
    cg = np.array([fam(j) for i, j, r in t])
    gen = np.array([str(N[i]).split(".")[2] for i, j, r in t])
    rockids = np.array([j for i, j, r in t])
    wins = {}
    rows = []
    for version in ["USGS", "cross"]:
        pred = np.full(len(t), -1)
        fix = pred.copy()
        fields = cg if version == "USGS" else gen
        for x in sorted(set(fields)):
            if version == "USGS":
                train = (geo != x) & ~third[:nv]
                base, (wins0, name, cut, lo, hi) = f.learn(u[train], d[train])
            else:
                train = (gen != x) & ~np.isin(rockids, rockids[gen == x]) & ~third[nv:]
                base, (wins0, name, cut, lo, hi) = f.learn(v[train], out[train])
            mask = fields == x
            pred[mask] = np.where(seen(v)[name][mask] < cut, lo, hi)
            fix[mask] = base
            rows.append([version, x, name, cut, last[lo], last[hi], last[base], int(train.sum())])
        wins[version] = (pred, fix)
        idx = np.arange(len(t))
        s = out[idx, pred][valid]
        b = out[idx, fix][valid]
        print(
            version,
            "adaptive vs fixed",
            s.sum(),
            b.sum(),
            "rescued",
            sum(s & ~b),
            "lost",
            sum(~s & b),
            "vs 740",
            sum(s & ~out[valid, last.index(740)]),
            sum(~s & out[valid, last.index(740)]),
            flush=True,
        )
    print(
        "already",
        first[nv:].sum(),
        "after 700",
        third[nv:].sum(),
        "all",
        last,
        out[valid].sum(0),
        "max",
        out[valid].any(1).sum(),
        flush=True,
    )
    with (D / "after700.csv").open("w") as h:
        w = csv.writer(h)
        w.writerow(
            [
                "row_follow_csv_1based_including_header",
                "R700",
                "done_after700",
                *last,
                "USGS",
                "USGS_fixed",
                "cross",
                "cross_fixed",
            ]
        )
        for k in np.flatnonzero(valid):
            w.writerow(
                [
                    int(k) + 82,
                    v[k, ix(700)],
                    int(third[nv + k]),
                    *out[k].astype(int),
                    *[last[a[k]] for p in wins.values() for a in p],
                ]
            )
    with (D / "after700_rules.csv").open("w") as h:
        w = csv.writer(h)
        w.writerow(["dev", "heldout", "feature", "cut", "low", "high", "fixed", "n"])
        w.writerows(rows)


if __name__ == "__main__":
    run()
