"""Post-hoc transfer tests. Are there near-identical records across the split?"""

from kepler_data import *
from sklearn.metrics import average_precision_score
from scipy.stats import rankdata


def raw(x):
    a = x - x.mean(axis=1, keepdims=True)
    return a / np.maximum(1e-6, np.linalg.norm(a, axis=1, keepdims=True))


def spec(x):
    return abs(np.fft.rfft(clean(x, 61).clip(-10, 10), axis=1))[:, 1:]


def cross(x, x0, labels, y):
    r = raw(x) @ raw(x0).T
    rows = []
    for i in range(len(r)):
        j = r[i].argmax()
        rows.append(
            dict(test=i, train=j, corr=r[i, j], test_label=y[i], train_label=labels[j])
        )
    return pd.DataFrame(rows)


def inspect():
    x0, y0 = load("Train")
    x, y = load("Test")
    s0 = spec(x0)
    s = spec(x)
    print("exact equality on sign flip:", np.array_equal(s, spec(-x)))
    for tag, a, b in [("series", x, x0), ("spectrum", s, s0)]:
        sims = cross(a, b, y0, y)
        sims.to_csv("near_" + tag + ".csv", index=False)
        print(sims.head(6).to_string(index=False))
        print("Quantiles", np.quantile(sims["corr"][y == 0], [0.5, 0.95, 0.99, 1.0]))
        score = raw(a) @ raw(b[y0 == 1]).T
        for how, q in [("max", score.max(axis=1)), ("mean", score.mean(axis=1))]:
            print(tag, how, average_precision_score(y, q), rankdata(-q)[y == 1])
    # Most discriminating individual frequencies in the training set.
    a = s0 / s0.mean(axis=1, keepdims=True)
    b = s / s.mean(axis=1, keepdims=True)
    sep = (a[y0 == 1].mean(axis=0) - a[y0 == 0].mean(axis=0)) / a[y0 == 0].std(axis=0)
    top = np.argsort(-abs(sep))[:20]
    print("largest standardized contrasts", top + 1, sep[top])
    for k in [1, 3, 5, 10, 20]:
        score = (
            (b[:, top[:k]] - a[:, top[:k]].mean(axis=0)) / a[:, top[:k]].std(axis=0)
        ) @ sep[top[:k]]
        print(k, average_precision_score(y, score), rankdata(-score)[y == 1])


if __name__ == "__main__":
    inspect()
