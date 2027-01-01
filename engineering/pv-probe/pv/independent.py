"""Return the moving sum used by the paired channel test."""

import numpy as np


def rolling(x, n=10):
    t = np.r_[0, np.cumsum(x)]
    return t[1:] - t[np.maximum(np.arange(len(x)) + 1 - n, 0)]
