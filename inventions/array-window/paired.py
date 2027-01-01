"""Paired independent-channel perturbation test, following array/experiment.py."""

import os

for key in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "MKL_NUM_THREADS",
):
    os.environ[key] = "1"
import numpy as np
import csv


def evaluate(x, a, b):
    W = np.array([list(map(int, t)) for t in (a, b)])
    rng = np.random.default_rng(20270101)
    errors = np.array(
        [
            (1 + rng.normal(0, 0.02, 16))
            * np.exp(1j * np.deg2rad(rng.normal(0, 2, 16)))
            for _ in range(512)
        ]
    )

    def evaluate_n(err, n):
        u = np.linspace(2 / np.pi * np.arccos(x), 1, n)
        A = np.exp(1j * np.pi * np.outer(np.arange(16) - 7.5, np.r_[-u[::-1], u]))
        g = err[:, None, :] * W[None, :, :]
        pp = []
        for batch in np.array_split(g, len(g) // 16):
            pp.append(20 * np.log10(abs(batch @ A).max(2) / abs(batch.sum(2))))
        return np.concatenate(pp)

    res = evaluate_n(errors, 2049)
    check = evaluate_n(errors[::16], 8193)
    diff = np.max(np.abs(check - res[::16]))
    print(
        "x",
        x,
        "wins",
        sum(res[:, 1] < res[:, 0]),
        "medians",
        np.median(res, axis=0),
        "P95",
        np.quantile(res, 0.95, axis=0),
        "mean delta",
        np.mean(res[:, 1] - res[:, 0]),
        "max grid delta",
        diff,
    )
    return [[x, i, a, b, *q] for i, q in enumerate(res)]


if __name__ == "__main__":
    data = [["x", "trial", "mirror", "asymmetric", "mirror_dB", "asymmetric_dB"]]
    for x, a, b in [
        (0.96, "2234567777654322", "2234566777654322"),
        (0.90, "1234567777654321", "1234566766654321"),
        (0.93, "1234567777654321", "0112345666654321"),
    ]:
        data += evaluate(x, a, b)
    with open("paired.csv", "w", newline="") as f:
        csv.writer(f).writerows(data)
