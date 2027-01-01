"""Compute pooled AUROC contributions, one row per source map.

Run in a working copy with the published inputs described in USAGE.md.
All negatives in all maps enter the comparison for each positive.
"""
import csv
import json
import sys

import h5py
import numpy as np

from compare import build, library
from evaluate import network, read_test
from study import D


def pair_counts(labels, scores):
    assert np.isfinite(scores).all()
    negatives = np.sort(scores[~labels])
    positives = scores[labels]
    wins = negatives.searchsorted(positives, "left")
    ties = negatives.searchsorted(positives, "right") - wins
    return wins, ties


def main():
    for part in ("Testing", "Training"):
        with h5py.File(D / (part + "_FileNames.h5")) as source:
            names = [v.decode() for v in source["file_names_" + part.lower()][:]]
        path = D / (part + ".json")
        if path.exists():
            assert json.loads(path.read_text()) == names
        else:
            path.write_text(json.dumps(names, indent=2) + "\n")
    names, x, labels = read_test()
    bank = library()
    outputs = []
    sizes = []
    offset = 0
    for name in names:
        _, _, _, observed, scores = build(name, bank)
        assert np.array_equal(labels[offset : offset + len(observed)], observed)
        offset += len(observed)
        sizes.append((len(observed), int(observed.sum())))
        outputs.append(scores["rule"])
    assert offset == len(labels)
    counts = pair_counts(labels, network(x)) + pair_counts(labels, np.hstack(outputs))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["map", "cells", "positives", "network_wins", "network_ties",
                     "rule_wins", "rule_ties"])
    start = 0
    for i, (n, positives) in enumerate(sizes, 1):
        stop = start + positives
        writer.writerow([i, n, positives, *(int(c[start:stop].sum()) for c in counts)])
        start = stop
    assert start == int(labels.sum())


if __name__ == "__main__":
    main()
