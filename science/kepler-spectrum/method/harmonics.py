"""Post-test study of narrow frequency bands and their effect on the trained forest."""

from kepler_check import *
from sklearn.ensemble import RandomForestClassifier


def mask(a, offset=0):
    b = a.copy()
    for j in range(1, 7):
        k = round(j * 3197 / 12) - 1 + offset
        ids = np.arange(k - 4, k + 5) % a.shape[1]
        neighbors = np.r_[k - 16 : k - 5, k + 6 : k + 17] % a.shape[1]
        b[:, ids] = np.median(a[:, neighbors], axis=1, keepdims=True)
    return b


def scores(a):
    out = {}
    for width in (1, 2, 3, 4, 6):
        ratios = []
        controls = []
        for j in range(1, 7):
            center = round(j * 3197 / 12) - 1
            chosen = np.arange(center - width, center + width + 1)
            chosen = chosen[chosen < a.shape[1]]
            hood = np.r_[center - 22 : center - 8, center + 9 : center + 23]
            hood = hood[hood < a.shape[1]]
            base = np.median(a[:, hood], axis=1)
            ratios.append(a[:, chosen].mean(axis=1) / (base + 1.0e-6))
            controls.append(np.median(a[:, chosen], axis=1) / (base + 1.0e-6))
        for tag, seq in [("mean", ratios), ("median", controls)]:
            for count in (2, 3, 6):
                r = np.column_stack(seq[:count])
                out[f"{tag}_{width}_{count}"] = np.log(r + 0.01).mean(axis=1)
    return out


def run():
    x0, y0 = load("Train")
    x, y = load("Test")
    a = spec(x0)
    a /= a.mean(axis=1, keepdims=True)
    b = spec(x)
    b /= b.mean(axis=1, keepdims=True)
    s0 = scores(a)
    s = scores(b)
    report = pd.DataFrame(
        [
            dict(
                rule=k,
                train_ap=average_precision_score(y0, v),
                test_ap=average_precision_score(y, s[k]),
                test_rank=sorted(rankdata(-s[k])[y == 1].tolist()),
            )
            for k, v in s0.items()
        ]
    ).sort_values("train_ap", ascending=False)
    report.to_csv("harmonics.csv", index=False)
    print(report.head(6).to_string(index=False), flush=True)
    model = RandomForestClassifier(
        n_estimators=300, n_jobs=2, class_weight="balanced_subsample", random_state=23
    ).fit(a, y0)
    out = []
    for tag, q in [
        ("intact", b),
        ("period_12", mask(b)),
        ("control_plus_40", mask(b, 40)),
        ("control_minus_40", mask(b, -40)),
    ]:
        pred = model.predict_proba(q)[:, 1]
        if tag == "intact":
            assert np.allclose(pred, pd.read_csv("kepler_predictions.csv").fourier_RF)
        out.append(
            dict(
                condition=tag,
                ap=average_precision_score(y, pred),
                ranks=sorted(rankdata(-pred)[y == 1].tolist()),
            )
        )
    df = pd.DataFrame(out)
    df.to_csv("ablation_kepler.csv", index=False)
    print(df.to_string(index=False))


if __name__ == "__main__":
    run()
