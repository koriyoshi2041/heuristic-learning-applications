"""Read t-10 ... t-1, predict a mouse's next choice following a dry port.
Updates can see realized actions only after prediction. No state crosses sessions."""

from task import read
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize
from collections import defaultdict
import sys, csv


def cases(split):
    for mouse, date, index, a, r in read(split):
        if len(a) <= 10:
            continue
        t = np.arange(10, len(a))
        t = t[r[t - 1] == 0]
        if len(t) == 0:
            continue
        h = t[:, None] - np.arange(1, 11)
        c = a[h]
        y = (a[t] == 1).astype(int)
        wins = c * r[h]
        x = np.column_stack([wins, c - wins, c, np.ones(len(y))])
        latest = wins[np.arange(len(y)), (wins != 0).argmax(axis=1)]
        k = c[:, 0]
        n = wins.sum(axis=1) * k
        # 1 means stay, 0 switch, with t-1 always unrewarded.
        rules = dict(
            switch=np.zeros(len(y)),
            stay=np.ones(len(y)),
            last_win=latest * k >= 0,
            two_back=c[:, 1] == k,
            majority=n >= 0,
        )
        yield dict(
            mouse=mouse,
            date=date,
            y=y,
            x=x,
            k=k,
            rules=rules,
            score=n,
            stayed=(a[t] == k).astype(int),
            t=t,
            trial=index[t] + 1,
        )


def fit(train):
    x = np.vstack([s["x"] for s in train])
    y = np.hstack([s["y"] for s in train])

    def loss(w):
        u = x @ w
        return np.logaddexp(0, u).sum() - y @ u + 0.5 * (w @ w), x.T @ (
            expit(u) - y
        ) + w

    fit = minimize(loss, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B")
    assert fit.success
    return fit.x


def base_predictions(s, w):
    return (s["x"] @ w) * s["k"]


def adjust(stay_logits, observed, k, move=0.0, side=0.0):
    # Online logistic intercept updates, indexed by stay/switch and right/left.
    p = np.empty(len(observed))
    u = v = 0.0
    for i, (logit, q, old) in enumerate(zip(stay_logits, observed, k)):
        p[i] = expit(logit + u + v * old)
        u += move * (q - p[i])
        v += side * (q - p[i]) * old
    return p


def measure(p, y):
    return np.mean((p >= 0.5) == y), np.mean((p - y) ** 2)


def cv():
    dev = list(cases("dev"))
    examples = []
    for m in sorted({s["mouse"] for s in dev}):
        w = fit([s for s in dev if s["mouse"] != m])
        for s in dev:
            if s["mouse"] == m:
                examples.append((s, base_predictions(s, w)))
    for n in dev[0]["rules"]:
        print(n, np.mean(np.hstack([s["rules"][n] == s["stayed"] for s in dev])))
    for move in (0, 0.01, 0.03, 0.1, 0.3):
        for side in (0, 0.01, 0.03, 0.1, 0.3):
            pred = np.hstack(
                [adjust(l, s["stayed"], s["k"], move, side) for s, l in examples]
            )
            y = np.hstack([s["stayed"] for s, l in examples])
            print(move, side, *measure(pred, y))


if __name__ == "__main__":
    cv()
