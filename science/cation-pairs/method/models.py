from prepare import *
from sklearn.ensemble import (
    ExtraTreesClassifier,
    RandomForestClassifier,
    GradientBoostingClassifier,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import StratifiedKFold, GroupKFold
from scipy.spatial.distance import cdist
from sklearn.metrics import roc_auc_score


def read(name="single"):
    return pd.read_csv(ROOT / f"data/{name}.csv")


def geo(z, dist):
    # Octahedral clearance and the relative mismatch of A and B cavities.
    g = np.column_stack(
        [z.gold, z.mu, z.a / z.x, z.na, z.nx, z.x, np.clip(z.margin, -2, 1)]
    )
    w = [
        (2, 1, 0, 0.14, 0.24, 0.16, 0),
        (1, 1, 0, 0.1, 0.3, 0.2, 0.08),
        (1, 1, 0, 0.2, 0.4, 0.4, 0),
        (0.6, 2, 0, 0.06, 0.12, 0.1, 0),
        (0, 1, 1, 0.25, 0.25, 0.25, 0.05),
        (1, 1, 0, 0, 0, 0, 0.15),
        (1, 1, 0, 0.05, 0.2, 0.2, 0),
        (0, 2, 1, 0, 0, 0, 0),
    ][dist]
    return g * np.array(w)


def fvec(z):
    return np.column_stack(
        [
            z.a,
            z.b,
            z.x,
            z.na,
            z.nb,
            z.nx,
            z.gold,
            z.mu,
            z.a / z.b,
            np.clip(z.tau, 1, 8),
            1 / z.tau,
        ]
    )


def classifiers():
    return {
        "Tree": DecisionTreeClassifier(max_depth=3, random_state=811),
        "Extra": ExtraTreesClassifier(
            n_estimators=160, min_samples_leaf=2, random_state=811, n_jobs=1
        ),
        "RF": RandomForestClassifier(n_estimators=160, random_state=811, n_jobs=1),
        "GB": GradientBoostingClassifier(
            n_estimators=80, max_depth=2, random_state=811
        ),
        **{
            f"SVM{c}": make_pipeline(StandardScaler(), SVC(C=c, gamma="scale"))
            for c in (1, 10, 100)
        },
        **{
            f"Log{c}": make_pipeline(
                StandardScaler(), LogisticRegression(C=c, max_iter=2000)
            )
            for c in (0.1, 1, 10)
        },
    }


def neighborhood(tr, te, variant=0):
    rows = {}
    m = te.margin.to_numpy()
    for dist in range(8):
        D = cdist(geo(te, dist), geo(tr, dist), "sqeuclidean")
        for h in (0.025, 0.05, 0.09, 0.15, 0.25):
            weights = np.exp(-D / (2 * h * h))
            signed = weights @ tr.y.to_numpy()
            for k in (0.5, 2, 6, 16):
                prior = np.tanh(3 * m)
                rows[f"local/{dist}/{h}/{k}"] = (prior * k + signed) / (
                    k + weights.sum(1)
                )
    return rows


def global_adjust(tr, te):
    z = te
    out = {}
    for a in (0, 0.5, 1, 2, 4):
        for b in (-1, 0, 1, 2, 4, 6):
            for c in (-0.2, -0.1, 0, 0.1):
                out[f"tilt/{a}/{b}/{c}"] = (
                    z.margin.to_numpy()
                    + a * (z.mu.to_numpy() - 0.48)
                    + b * (0.95 - z.gold.to_numpy())
                    + c
                )
    return out


def raw(tr, te):
    t = te.gold.to_numpy()
    s = {
        "Gold": np.minimum(t - 0.825, 1.059 - t),
        "Bartel": te.margin.to_numpy(),
        "All": np.ones(len(te)),
    }
    cuts = np.arange(3.6, 4.81, 0.01)
    y = tr.y.to_numpy()
    p = cuts[:, None] > tr.tau.to_numpy()[None, :]
    score = p[:, y == 1].mean(1) - p[:, y == -1].mean(1)
    opt = cuts[score == score.max()].mean()
    s["TauDev"] = opt - te.tau.to_numpy()
    for name, clf in classifiers().items():
        x1 = fvec(tr)
        x2 = fvec(te)
        if name == "Tree":
            x1 = tr[["gold", "mu"]]
            x2 = te[["gold", "mu"]]
        clf.fit(x1, y)
        if hasattr(clf, "predict_proba"):
            v = clf.predict_proba(x2)[:, 1] - 0.5
        else:
            v = clf.decision_function(x2)
        s[name] = v
    return s


def stats(y, s):
    p = s > 0
    tpr = p[y == 1].mean()
    tnr = 1 - p[y == -1].mean()
    return [
        int((p == (y == 1)).sum()),
        (p == (y == 1)).mean(),
        tpr,
        tnr,
        (tpr + tnr) / 2,
        roc_auc_score(y, s),
    ]


def develop():
    d = read().query("train==1").reset_index(drop=True)
    y = d.y.to_numpy()
    records = []
    for k in ["A", "B", "random"]:
        splits = (
            StratifiedKFold(n_splits=5, shuffle=True, random_state=810).split(d, y)
            if k == "random"
            else GroupKFold(5).split(d, y, d[k])
        )
        scores = {}
        for i, j in splits:
            tr = d.iloc[i]
            te = d.iloc[j]
            for name, v in {
                **raw(tr, te),
                **neighborhood(tr, te),
                **global_adjust(tr, te),
            }.items():
                if name not in scores:
                    scores[name] = np.zeros(len(d))
                scores[name][j] = v
        for name, s in scores.items():
            records.append([k, name, *stats(y, s)])
    r = pd.DataFrame(records, columns="split model n acc tpr tnr bal auc".split())
    r.to_csv(ROOT / "data/dev.csv", index=False)
    rank = (
        r.groupby("model")[["acc", "bal", "auc"]]
        .mean()
        .sort_values("bal", ascending=False)
    )
    for family in ("local", "tilt", "other"):
        use = (
            rank.index.str.startswith(family)
            if family != "other"
            else ~rank.index.str.contains("/")
        )
        print(rank[use].head(14).round(4).to_string(), flush=True)


if __name__ == "__main__":
    develop()
