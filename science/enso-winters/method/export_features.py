import numpy as np
from scipy.ndimage import uniform_filter
from pathlib import Path
import csv

p = Path(__file__).resolve().parent
h = np.load(p / "learned18.npz")
X = np.load(p / "transfer_fields.npz")
b = uniform_filter(
    X["X"].astype("f4"),
    size=(1, 1, 1, 3, 5),
    mode=("nearest", "nearest", "nearest", "nearest", "wrap"),
)[:, :, :, 3:20, ::2]
features = (
    np.concatenate([b.mean(1), b[:, 2] - b[:, 0]], axis=1)
    .reshape(len(b), -1)
    .astype(float)
)
z = (features - h["mu"]) / h["sd"]
with (p / "indian_features.csv").open("w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["feature", "weight", *X["years"]])
    for i, a in enumerate(h["ind"][11]):
        if a:
            w.writerow([i, a, *z[:, i]])
