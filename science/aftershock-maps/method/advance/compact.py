from compare import *


def matrix(n, b):
    f, z, h, y = features(read(n))
    size = len(y) // 10
    lp = np.log(prior(b, n, h, size, "logit")[z])
    m = centers(f)
    return np.column_stack([m["edge"], m["rms"], lp]), y


def fit_compact(bank):
    rows = [matrix(n, bank) for n in maps("dev")]
    X = np.vstack([r[0] for r in rows])
    Y = np.hstack([r[1] for r in rows])
    weights = np.hstack(
        [
            np.where(
                y, len(Y) / len(rows) / 2 / y.sum(), len(Y) / len(rows) / 2 / (~y).sum()
            )
            for _, y in rows
        ]
    )
    specs = dict(
        linear=LogisticRegression(max_iter=250),
        tree=HistGradientBoostingClassifier(
            max_iter=65,
            max_leaf_nodes=12,
            min_samples_leaf=150,
            l2_regularization=10,
            learning_rate=0.08,
            early_stopping=False,
            random_state=5,
        ),
        monotone=HistGradientBoostingClassifier(
            max_iter=65,
            max_leaf_nodes=12,
            min_samples_leaf=150,
            l2_regularization=10,
            learning_rate=0.08,
            early_stopping=False,
            random_state=5,
            monotonic_cst=[1, 1, 1],
        ),
    )
    for k, model in specs.items():
        model.fit(X, Y, sample_weight=weights)
        print(k, getattr(model, "coef_", None), flush=True)
    return specs


def main():
    b = library()
    models = fit_compact(b)
    for t in ["new", "Extra", "Testing"]:
        rows = []
        baseline = pd.read_csv(root / f"{t}_maps.csv").query('method=="rule"')
        for n in maps(t):
            X, y = matrix(n, b)
            if not (0 < y.sum() < len(y)):
                continue
            for k, model in models.items():
                s = model.decision_function(X)
                rows.append([n[:16], n[:10], k, auc(y, s), effectiveness(y, s)])
        d = pd.DataFrame(rows, columns=["map", "group", "method", "auc", "recall10"])
        d.to_csv(root / f"{t}_compact.csv", index=False)
        e = pd.concat([d, baseline])
        a = e.groupby(["group", "method"])[["auc", "recall10"]].mean()
        print(t, a.groupby("method").mean().to_string())
        p = a.auc.unstack().dropna()
        for k in models:
            v = (p.rule - p[k]).values
            print(
                k,
                sum(v > 0),
                np.mean(v),
                np.quantile(
                    np.random.default_rng(155).choice(v, (10000, len(v))).mean(1),
                    [0.025, 0.975],
                ),
                flush=True,
            )


if __name__ == "__main__":
    main()
