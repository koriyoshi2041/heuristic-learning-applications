"""Fit the four-term formula and augmented tree on the public notebook split."""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split

from advance.records import simple


def even(estimate):
    return 2 * np.rint(estimate / 2).clip(-6, 7)


def features(data):
    return np.column_stack((data.drop(columns="signature").to_numpy(), simple(data)))


def main():
    frame = pd.read_csv(Path(__file__).with_name("knots.csv"), index_col=0)
    rng = np.random.RandomState(2)
    train, other = train_test_split(frame, random_state=rng)
    _, test = train_test_split(other, test_size=0.5, random_state=rng)
    assert len(test) == 30469
    y = train.signature.to_numpy()
    target = test.signature.to_numpy()
    coef = np.linalg.lstsq(simple(train), y, rcond=None)[0]
    rule = even(simple(test) @ coef)
    tree = HistGradientBoostingRegressor(
        max_iter=180, max_leaf_nodes=31, learning_rate=0.10,
        l2_regularization=1.0, early_stopping=False, random_state=2,
    )
    tree.fit(features(train), y)
    full = even(tree.predict(features(test)))
    for name, prediction in (("rule", rule), ("tree_with_rule", full)):
        print(name, int((prediction == target).sum()), "/", len(target))


if __name__ == "__main__":
    main()
