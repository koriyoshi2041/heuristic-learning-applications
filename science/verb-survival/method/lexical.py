from prepare import *
from sklearn.feature_extraction import DictVectorizer
from sklearn.model_selection import KFold, GroupKFold
from sklearn.metrics import roc_auc_score
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from scipy.special import expit, logit


def feats(d):
    return [
        dict(
            rhyme=r.rhyme,
            coda=r.coda,
            vowel=r.vowel,
            last=r.last,
            syllables=float(r.syllables),
            length=r.length * 0.5,
            frequency=np.log(r.f / 0.0001),
            nasal=float("NG" in r.coda),
        )
        for r in d.itertuples()
    ]


def predict(a, b):
    f = a.f.to_numpy()
    v = b.f.to_numpy()
    y = a.y.to_numpy()
    k = fit(f, y, 0.5)[0]
    s = prob(f, [k, 0.5])
    p = prob(v, [k, 0.5])
    ret = {
        "constant": np.full(len(b), y.mean()),
        "Nature": p,
        "power": prob(v, fit(f, y)),
    }
    vec = DictVectorizer(sparse=False)
    X = vec.fit_transform(feats(a))
    Z = vec.transform(feats(b))
    for model, clf in [
        ("logf", LogisticRegression(C=1000)),
        (
            "ET",
            ExtraTreesClassifier(
                n_estimators=250, min_samples_leaf=2, random_state=713
            ),
        ),
        (
            "RF",
            RandomForestClassifier(
                n_estimators=250, min_samples_leaf=2, random_state=713
            ),
        ),
        ("SVM", SVC(C=1, probability=True, random_state=713)),
        *[
            (f"log{c}", LogisticRegression(C=c, max_iter=1500))
            for c in [0.1, 0.3, 1, 3, 10]
        ],
    ]:
        x, z = (np.log(f[:, None]), np.log(v[:, None])) if model == "logf" else (X, Z)
        ret[model] = clf.fit(x, y).predict_proba(z)[:, 1]
    for name in ["rhyme", "coda", "vowel", "last"]:
        m = np.equal.outer(b[name].to_numpy(), a[name].to_numpy()).astype(float)
        ret["vote/" + name] = (m @ y + 1) / (m.sum(1) + 2)
    masks = {
        k: np.equal.outer(b[k].to_numpy(), a[k].to_numpy()).astype(float)
        for k in ["rhyme", "coda", "vowel", "last"]
    }
    choices = {
        "r": {"rhyme": 1},
        "c": {"coda": 1},
        "v": {"vowel": 1},
        "l": {"last": 1},
        "rv": {"rhyme": 1, "vowel": 0.25},
        "rc": {"rhyme": 1, "coda": 0.25},
        "all": {"rhyme": 1, "coda": 0.25, "vowel": 0.125, "last": 0.125},
    }
    for code, weights in choices.items():
        m = sum(w * masks[g] for g, w in weights.items())
        for lam in [0.25, 0.5, 1, 2, 4, 8]:
            corr = (m @ (y - s)) / (lam + m @ (s * (1 - s)))
            ret[f"hl/{code}/{lam}"] = expit(logit(p) + corr)
    return ret


def losses(y, p):
    p = np.clip(p, 1e-7, 1 - 1e-7)
    return -y * np.log(p) - (1 - y) * np.log1p(-p)


def score(y, tab):
    return pd.DataFrame(
        [
            [
                k,
                losses(y, p).mean(),
                np.mean((p - y) ** 2),
                roc_auc_score(y, p),
                int(sum((p >= 0.5) == y)),
            ]
            for k, p in tab.items()
        ],
        columns="model nll brier auc correct".split(),
    ).sort_values("nll")


def oof(d, group=False):
    folds = (
        GroupKFold(5).split(d, groups=d.rhyme)
        if group
        else KFold(5, shuffle=True, random_state=835).split(d)
    )
    out = {}
    for i, j in folds:
        for k, s in predict(d.iloc[i], d.iloc[j]).items():
            out.setdefault(k, np.zeros(len(d)))[j] = s
    return out


def data(which="f"):
    d = pd.read_csv(O / "frequencies.csv")
    d.f = d[which]
    return d


if __name__ == "__main__":
    a = data().query("train==1")
    r = score(a.y.to_numpy(), oof(a))
    r.to_csv(O / "lexical-dev.csv", index=False)
    print(r.head(9).round(4).to_string(index=False))
    print(r[~r.model.str.startswith("hl/")].round(4).to_string(index=False))
