"""Frozen geometrical two-candidate rule; all fitted quantities are train-only."""

from design import *
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split
from time import perf_counter
import sys


def partition(tag, seed):
    if tag == "group4" and seed == 727:
        return data(seed)
    frame = pd.read_csv("../knots.csv", index_col=0)
    if tag == "random":
        rng = np.random.RandomState(seed)
        tr, c = train_test_split(frame, test_size=0.2, random_state=rng)
        a, b = train_test_split(tr, test_size=0.2, random_state=rng)
    elif tag == "official":
        rng = np.random.RandomState(2)
        a, r = train_test_split(frame, random_state=rng)
        b, c = train_test_split(r, test_size=0.5, random_state=rng)
    else:
        digits = int(tag[-1])
        frame = frame.drop_duplicates(subset=list(frame.columns.drop("signature")))

        def divide(ds, size):
            i, j = next(
                GroupShuffleSplit(1, test_size=size, random_state=seed).split(
                    ds, groups=ds.volume.round(digits)
                )
            )
            return ds.iloc[i].copy(), ds.iloc[j].copy()

        a, rest = divide(frame, 0.25)
        b, c = divide(rest, 0.5)
        assert not set(c.volume.round(digits)) & set(
            pd.concat([a, b]).volume.round(digits)
        )
    return a, b, c


def lookup(d):
    names = [
        "volume",
        "cusp_volume",
        "short_geodesic_real_part",
        "short_geodesic_imag_part",
        "meridinal_translation_real",
        "meridinal_translation_imag",
        "longitudinal_translation",
    ]
    return pd.MultiIndex.from_frame(d[names].abs().round(5))


def recall(a, c):
    m = pd.Series(a.signature.to_numpy() * np.sign(slope(a)), index=lookup(a))
    table = m.groupby(level=list(range(7)))
    return table.min().where(table.nunique() == 1).reindex(
        lookup(c)
    ).to_numpy() * np.sign(slope(c))


def old_tree(a, c):
    X = lambda d: np.c_[d.drop(columns="signature").to_numpy(), simple(d)]
    m = HistGradientBoostingRegressor(
        max_iter=180,
        max_leaf_nodes=31,
        learning_rate=0.1,
        l2_regularization=1.0,
        early_stopping=False,
        random_state=2,
    )
    return 2 * np.rint(m.fit(X(a), a.signature.values).predict(X(c)) / 2).clip(-6, 7)


def candidate(a, c):
    coef = np.linalg.lstsq(simple(a), a.signature.to_numpy(), rcond=None)[0]
    x, y, t, g, q, l = setup(a, c, "more", coef)
    p = fit_lgb(x, y, t)
    return fromscore(p, g, l), p, q * g, coef


def run(tag, seed):
    tic = perf_counter()
    a, b, c = partition(tag, seed)
    labels = c.signature.values
    new = ~c.volume.round(4).isin(pd.concat([a, b]).volume.round(4))
    d = a.drop_duplicates(subset=list(a.columns.drop("signature")))
    pred, p, q, coef = candidate(d, c)
    lookup_y = recall(d, c)
    hit = np.isfinite(lookup_y)
    result = pd.DataFrame(
        dict(
            target=labels,
            volume=c.volume.values,
            novel=new.values,
            formula=2 * np.rint(q / 2),
            candidate=pred,
            p_up=p,
            continuous=q,
            hit=hit,
            retrieval=np.where(hit, lookup_y, pred),
        ),
        index=c.index,
    )
    if tag == "group4" and seed == 727:
        orig = pd.read_csv("../combined_grouped.csv", index_col=0)
        assert np.array_equal(orig.index, c.index) and np.array_equal(
            orig.target, labels
        )
        result["old_tree"] = orig.tree_with_rule
        assert np.array_equal(result.formula, orig.rule)
    elif tag.startswith("group"):
        result["old_tree"] = old_tree(a, c)
    elif tag == "official":
        orig = pd.read_csv("../combined_official.csv", index_col=0)
        assert np.array_equal(orig.index, c.index) and np.array_equal(
            orig.target, labels
        )
        result["old_tree"] = orig.tree_with_rule
    prefix = f"{tag}_{seed}"
    result.to_csv(prefix + ".csv", float_format="%.10g")
    print(
        prefix,
        len(a),
        len(b),
        len(c),
        "unique train",
        len(d),
        "hits",
        hit.sum(),
        "coeffs",
        coef.round(5),
        "time",
        round(perf_counter() - tic, 1),
        flush=True,
    )
    for k in ["formula", "candidate", "retrieval", "old_tree"]:
        if k in result:
            ok = result[k] == result.target
            print(
                k,
                int(ok.sum()),
                round(ok.mean(), 6),
                "new volume",
                new.sum(),
                round(ok[new].mean(), 6),
                "group avg",
                round(ok.groupby(c.volume.round(4)).mean().mean(), 6),
                flush=True,
            )


if __name__ == "__main__":
    for job in sys.argv[1:]:
        tag, seed = job.split(":")
        run(tag, int(seed))
