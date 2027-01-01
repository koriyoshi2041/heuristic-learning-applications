from model import *
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline


def build(n, bank):
    d = read(n)
    f, z, h, y = features(d)
    m = centers(f)
    u = f["raw"]
    sz = len(u) // 10
    peak = np.quantile(u, 0.99)
    a = np.log(np.abs(d[cols].to_numpy()) + 1e-8)
    layers = np.eye(10)[z]
    c = np.ones_like(u)
    X0 = np.column_stack((a, u, layers, layers * (h >= 4.5), h * c))
    X1 = np.column_stack(
        (
            X0,
            z,
            sz * c,
            peak * c,
            u.std() * c,
            *[v for v in f.values()],
            *[v for v in m.values()],
        )
    )
    # Same library for all evaluation maps. No metadata enters the scoring function.
    lp = np.log(prior(bank, "", h, sz, "logit")[z])
    orig = np.log(prior(bank, "", h, sz, "step")[z])
    horizontal = (m["edge"] + m["rms"]) / 2
    offset = 0.5 * peak + 0.5 * u.std()
    rule = horizontal + lp + offset
    models = dict(
        sum6=u,
        by_map=u + 0.5 * orig,
        rule=rule,
        no_depth=horizontal + offset,
        old_depth=horizontal + orig + offset,
        no_edge=m["rms"] + lp + offset,
        no_stress=m["edge"] + lp,
        no_blur=(m["edge"] + m["raw"]) / 2 + lp + offset,
        point=u + lp,
        no_offset=horizontal + lp,
        strong_shift=horizontal + lp + peak,
        column=(m["edge"] + m["peak"]) / 2 + lp + offset,
    )
    X2 = np.column_stack((X1, lp, orig, horizontal, offset * c))
    return X0, X1, X2, y, models


def fit(bank):
    rows = [build(n, bank) for n in maps("dev")]
    Y = np.hstack([r[3] for r in rows])
    bal = np.hstack(
        [
            np.where(
                r[3],
                len(Y) / len(rows) / 2 / r[3].sum(),
                len(Y) / len(rows) / 2 / (~r[3]).sum(),
            )
            for r in rows
        ]
    )

    def tree():
        return HistGradientBoostingClassifier(
            max_iter=65,
            max_leaf_nodes=12,
            min_samples_leaf=150,
            l2_regularization=10,
            learning_rate=0.08,
            early_stopping=False,
            random_state=5,
        )

    models = {}
    for i, tag, wt in [
        (0, "tree_map", None),
        (1, "tree_geometry", None),
        (1, "tree_weighted", bal),
        (2, "tree_with_prior", bal),
        (2, "logit_with_prior", bal),
    ]:
        X = np.vstack([r[i] for r in rows])
        if tag.startswith("logit"):
            est = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))
            est.fit(X, Y, logisticregression__sample_weight=wt)
        else:
            est = tree().fit(X, Y, sample_weight=wt)
        models[tag] = (i, est)
        print("fit", tag, flush=True)
    return models


def test(splitname, bank, estimators):
    entries = []
    outputs = {}
    ys = []
    for n in maps(splitname):
        result = build(n, bank)
        y, scores = result[3:]
        ys.append(y)
        for tag, (i, est) in estimators.items():
            scores[tag] = est.decision_function(result[i])
        for tag, s in scores.items():
            outputs.setdefault(tag, []).append(s)
            p = auc(y, s) if 0 < y.sum() < len(y) else np.nan
            rec = effectiveness(y, s) if y.sum() else np.nan
            entries.append([n[:16], n[:10], len(y), int(y.sum()), tag, p, rec])
    Y = np.hstack(ys)
    print(splitname, "grid", len(Y), "positive", Y.sum(), flush=True)
    r = pd.DataFrame(
        entries, columns=["map", "group", "n", "positive", "method", "auc", "recall10"]
    )
    a = r.groupby(["group", "method"])[["auc", "recall10"]].mean()
    summary = a.groupby("method").mean()
    summary["pooled"] = [auc(Y, np.hstack(outputs[k])) for k in summary.index]
    summary["groups"] = a.auc.groupby("method").count()
    r.to_csv(root / f"{splitname}_maps.csv", index=False)
    summary.to_csv(root / f"{splitname}_summary.csv")
    print(summary.round(6).to_string(), flush=True)
    rng = np.random.default_rng(20180829)
    out = []
    for metric in ["auc", "recall10"]:
        pivot = a[metric].unstack().dropna()
        for other in pivot.columns:
            d = (pivot.rule - pivot[other]).to_numpy()
            ci = np.quantile(
                rng.choice(d, (10000, len(d)), replace=True).mean(axis=1),
                [0.025, 0.975],
            )
            out.append(
                [metric, other, len(d), sum(d > 1e-12), sum(d < -1e-12), d.mean(), *ci]
            )
    pd.DataFrame(
        out,
        columns=[
            "metric",
            "versus",
            "n",
            "wins",
            "losses",
            "mean_diff",
            "lower",
            "upper",
        ],
    ).to_csv(root / f"{splitname}_paired.csv", index=False)


if __name__ == "__main__":
    bank = library()
    models = fit(bank)
    for t in sys.argv[1:]:
        test(t, bank, models)
