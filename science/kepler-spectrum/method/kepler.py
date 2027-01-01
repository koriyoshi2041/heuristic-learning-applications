from kepler_data import *
from transits import extract
from kepler_dev import hand
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import average_precision_score, roc_auc_score
from xgboost import XGBClassifier


def run():
    f = pd.concat(
        [pd.read_csv(k) for k in ("kepler_dev.csv", "transit_dev.csv")], axis=1
    )
    ytr = f.pop("label").values
    xtr, y0 = load("Train")
    assert np.array_equal(y0, ytr)
    x, y = load("Test")
    assert np.isfinite(x).all()
    g = pd.concat([features(x), extract(x)], axis=1)
    assert list(f.columns) == list(g.columns)
    scores = hand(g)
    # Input to supervised baselines is the same set of individual descriptive features.
    for name, model in [
        (
            "RF",
            RandomForestClassifier(
                n_estimators=400,
                n_jobs=2,
                class_weight="balanced_subsample",
                random_state=23,
            ),
        ),
        (
            "XGB",
            XGBClassifier(
                n_estimators=100,
                max_depth=3,
                learning_rate=0.1,
                scale_pos_weight=50,
                random_state=23,
                n_jobs=1,
            ),
        ),
        ("LR", LogisticRegression(class_weight="balanced", max_iter=1000)),
        ("SVM", SVC(class_weight="balanced")),
    ]:
        fit = make_pipeline(StandardScaler(), model).fit(np.log1p(f.values), ytr)
        scores[name] = (
            fit.decision_function(np.log1p(g.values))
            if hasattr(fit, "decision_function")
            else fit.predict_proba(np.log1p(g.values))[:, 1]
        )

    def fourier(u):
        q = clean(u, 61).clip(-10, 10)
        p = abs(np.fft.rfft(q, axis=1))[:, 1:]
        return p / np.maximum(1e-6, p.mean(axis=1, keepdims=True))

    freq = fourier(x)
    scores["fourier_max"] = freq.max(axis=1)
    scores["fourier_RF"] = (
        RandomForestClassifier(
            n_estimators=300,
            n_jobs=2,
            class_weight="balanced_subsample",
            random_state=23,
        )
        .fit(fourier(xtr), ytr)
        .predict_proba(freq)[:, 1]
    )
    # Check for literally duplicated time series without reading any metadata as a feature.
    past = {row.tobytes() for row in xtr}
    print("overlapping series", sum(row.tobytes() in past for row in x))
    rows = []
    from scipy.stats import rankdata

    for name, s in scores.items():
        ranks = rankdata(-s.values, method="average")
        rows.append(
            dict(
                method=name,
                ap=average_precision_score(y, s),
                auc=roc_auc_score(y, s),
                top10=int((ranks[y == 1] <= 10).sum()),
                top50=int((ranks[y == 1] <= 50).sum()),
                ranks=sorted(ranks[y == 1].tolist()),
            )
        )
    scores["label"] = y
    scores.to_csv("kepler_predictions.csv", index=False)
    results = pd.DataFrame(rows).sort_values("ap", ascending=False)
    results.to_csv("kepler_scores.csv", index=False)
    print(results.round(4).to_string(index=False))


if __name__ == "__main__":
    run()
