from compact import Predictor
from task import read
from score import measure
import numpy as np


def stream(a, b, **kw):
    rule = Predictor(**kw)
    z = []
    for t in range(1, len(a)):
        k = int(a[t - 1])
        if t >= 10 and b[t - 1] == 0:
            z.append(rule.estimate(k))
            rule.learn(k, 0, int(a[t]))
        else:
            rule.learn(k, int(b[t - 1]))
    return np.array(z)


if __name__ == "__main__":
    dev = list(read("dev"))
    y = np.hstack([(a[10:] == a[9:-1])[b[9:-1] == 0] for m, d, j, a, b in dev])
    for kw in [
        {},
        {"mode": "fixed"},
        {"mode": "shared"},
        {"mode": "feedback_only"},
        {"bonus": 0},
        {"weight": 0},
    ] + [
        {key: val}
        for key, values in [
            ("decay", (0.6, 0.7, 0.85, 0.9, 0.95)),
            ("step", (0.05, 0.1, 0.3, 0.5)),
            ("bonus", (0.25, 0.75)),
            ("weight", (1, 2, 2.5)),
            ("offset", (0, -0.6)),
        ]
        for val in values
    ]:
        p = np.hstack([stream(a, b, **kw) for m, d, j, a, b in dev])
        print(kw, *measure(p, y))
