"""Match the public PNAM outer holdout and each of its ten inner training subsets.
See sources/knot_theory_classif.py and sources/trainer.py, checked against pinned commit.
No PNAM checkpoints or predictions are used; compare with Table 1 as published.
"""

from trial import *
from sklearn.model_selection import ShuffleSplit


def source_splits():
    df = pd.read_csv("../knots.csv", index_col=0)
    n = len(df)
    assert n == 243746
    outer = np.random.RandomState(42).choice(n, int(0.8 * n), replace=False)
    test = np.array(sorted(set(range(n)) - set(outer)))
    folds = ShuffleSplit(n_splits=10, test_size=0.2, random_state=42)
    for i, (tr, val) in enumerate(folds.split(outer)):
        yield i, df.iloc[outer[tr]], df.iloc[outer[val]], df.iloc[test]


def run():
    rows = []
    table = None
    for i, a, b, c in source_splits():
        tic = perf_counter()
        if table is None:
            table = pd.DataFrame(
                dict(target=c.signature.to_numpy(), volume=c.volume.to_numpy()),
                index=c.index,
            )
        d = a.drop_duplicates(subset=list(a.columns.drop("signature")))
        lookup_y = recall(d, c)
        hit = np.isfinite(lookup_y)
        test = c.signature.to_numpy()
        novel = ~c.volume.round(4).isin(a.volume.round(4)).to_numpy()
        p, _, q, coef = candidate(d, c)
        retrieve = np.where(hit, lookup_y, p)
        table[f"plain_{i}"] = p
        table[f"lookup_{i}"] = retrieve
        rows.append(
            dict(
                fold=i,
                ntrain=len(a),
                unique=len(d),
                validation=len(b),
                ntest=len(c),
                hits=int(hit.sum()),
                novel=int(novel.sum()),
                correct=int((p == test).sum()),
                accuracy=float(np.mean(p == test)),
                with_lookup=float(np.mean(retrieve == test)),
                novel_accuracy=float(np.mean(p[novel] == test[novel])),
            )
        )
        print(rows[-1], round(perf_counter() - tic, 1), flush=True)
        pd.DataFrame(rows).to_csv("pnam_results.csv", index=False)
    table.to_csv("pnam_predictions.csv", float_format="%.10g")
    print(pd.DataFrame(rows).agg(["mean", "std"]).round(6).to_string())


if __name__ == "__main__":
    run()
