from models import *
from collections import defaultdict
import warnings
from sklearn.metrics import roc_curve


def matrices():
    d = read("double")
    raw = pd.read_csv(S / "icsd_A2BBX6.csv")
    assert (raw.A2BBX6 == d.formula).all()
    P = np.array(["-".join(sorted([a, b])) for a, b in zip(raw.B1, raw.B2)])
    base = fvec(d)
    diff = np.abs(raw.rB1 - raw.rB2).to_numpy()
    q = np.abs(raw.nB1 - raw.nB2).to_numpy()
    lo = np.minimum(raw.rB1, raw.rB2)
    hi = np.maximum(raw.rB1, raw.rB2)
    nlo = np.where(
        raw.rB1 < raw.rB2,
        raw.nB1,
        np.where(raw.rB1 > raw.rB2, raw.nB2, np.minimum(raw.nB1, raw.nB2)),
    )
    sep = np.column_stack(
        [
            base,
            diff,
            q,
            lo,
            hi,
            nlo,
            2 * d.nb - nlo,
            lo / d.x,
            hi / d.x,
            (d.a + d.x) / (2**0.5 * (hi + d.x)),
            (d.a + d.x) / (2**0.5 * (lo + d.x)),
        ]
    )
    variants = {
        "mean": base,
        "r": np.column_stack([base, diff]),
        "n": np.column_stack([base, q]),
        "both": np.column_stack([base, diff, q]),
        "split": sep,
    }
    return d, raw, P, variants


def train(kind, X, y):
    if kind == "SVM":
        f = make_pipeline(StandardScaler(), SVC(C=1, class_weight="balanced"))
    if kind == "LR":
        f = make_pipeline(
            StandardScaler(),
            LogisticRegression(C=1, max_iter=3000, class_weight="balanced"),
        )
    if kind == "Extra":
        f = ExtraTreesClassifier(
            n_estimators=100,
            min_samples_leaf=2,
            class_weight="balanced",
            random_state=761,
            n_jobs=1,
        )
    if kind == "RF":
        f = RandomForestClassifier(
            n_estimators=100,
            min_samples_leaf=2,
            class_weight="balanced",
            random_state=761,
            n_jobs=1,
        )
    return f.fit(X, y)


def predict(f, X):
    return (
        f.predict_proba(X)[:, 1]
        if hasattr(f, "predict_proba")
        else 1 / (1 + np.exp(-f.decision_function(X)))
    )


def run():
    d, raw, P, variants = matrices()
    y = d.y.to_numpy()
    records = []
    for setting, groups in [("pair", P), ("A", d.A.to_numpy())]:
        folds = list(GroupKFold(5).split(d, y, groups))
        pred = d[["formula", "y", "bartel", "gs"]].copy()
        pred["group"] = groups
        pred["fold"] = -1
        for k, (i, j) in enumerate(folds):
            assert not set(groups[i]) & set(groups[j])
            pred.loc[j, "fold"] = k
        for kind in ["LR", "SVM", "Extra", "RF"]:
            for name, X in variants.items():
                scores = np.zeros(len(d))
                cuts = np.zeros(len(d))
                for i, j in folds:
                    s = np.zeros(len(i))
                    for u, v in GroupKFold(3).split(X[i], y[i], groups[i]):
                        f = train(kind, X[i][u], y[i][u])
                        s[v] = predict(f, X[i][v])
                    fpr, tpr, th = roc_curve(y[i], s)
                    cut = th[np.argmax(tpr - fpr)]
                    F = train(kind, X[i], y[i])
                    scores[j] = predict(F, X[j])
                    cuts[j] = cut
                label = kind + "_" + name
                pred[label] = scores
                pred[label + "_cut"] = cuts
                r = stats(y, np.where(scores >= cuts, 1, -1))
                r[-1] = roc_auc_score(y, scores)
                records.append([setting, kind, name, *r])
                print(setting, kind, name, np.round(r, 4), flush=True)
            pred.to_csv(ROOT / f"data/{setting}-cv.csv", index=False)
    pd.DataFrame(
        records, columns="split classifier features correct acc tpr tnr bal auc".split()
    ).to_csv(ROOT / "data/pairs.csv", index=False)


if __name__ == "__main__":
    run()
