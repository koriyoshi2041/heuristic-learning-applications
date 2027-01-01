"""Refit the three feature sets on the same five B-pair folds."""
import numpy as np
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold

from pairs import matrices, predict, train
from prepare import ROOT, double


def geometric_features(data, raw, variants):
    # Filip and Giustino, PNAS 2018, Table S1. Use the fixed Bartel radii.
    m = data.b.to_numpy() / data.x.to_numpy()
    dm = (np.abs(raw.rB1 - raw.rB2).to_numpy() / 2) / data.x.to_numpy()
    t = (data.a.to_numpy() / data.x.to_numpy() + 1) / np.sqrt(2 * (m + 1)**2 + dm**2)
    d = np.sqrt(2) * (m + 1)
    margins = np.column_stack([
        1 - t, m - (np.sqrt(2) - 1) - dm, t - (0.44 * m + 1.37) / d,
        t - (0.73 * m + 1.13) / d, 2.46 / np.sqrt(d * d + dm**2) - t, 1.05 - m,
    ])
    base = variants["mean"]
    smaller_charge = variants["split"][:, base.shape[1] + 4]
    signed = 2 * data.nb.to_numpy() - 2 * smaller_charge
    return np.column_stack([base, dm, t, margins, signed, np.abs(signed)])


def main():
    (ROOT / "data").mkdir(exist_ok=True)
    double()
    data, raw, groups, variants = matrices()
    y = data.y.to_numpy()
    features = {
        "mean": variants["mean"],
        "geometry_charge": geometric_features(data, raw, variants),
        "split": variants["split"],
    }
    for name, x in features.items():
        scores = np.empty(len(y))
        for i, j in GroupKFold(5).split(data, y, groups):
            assert not (set(groups[i]) & set(groups[j]))
            scores[j] = predict(train("Extra", x[i], y[i]), x[j])
        print(name, roc_auc_score(y, scores))


if __name__ == "__main__":
    main()
