"""A second model. Use meta-training participants to initialize a shrunk adaptive logistic prior."""

from features import *
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize


def fit(x, y, reg, offset=None):
    if offset is None:
        offset = np.zeros_like(y)

    def loss(b):
        a = x @ b + offset
        return np.logaddexp(a, 0.0).sum() - a @ y + 0.5 * reg * (b @ b), x.T @ (
            expit(a) - y
        ) + reg * b

    return minimize(loss, np.zeros(x.shape[-1]), jac=True, method="L-BFGS-B").x


def estimate(data, train, reg):
    x, h, y, v = data
    tag = h[:, :, 0].max(1)
    d = {}
    for kind in [0, 1]:
        group = train[tag[train] == kind]
        rows = x[group][v[group] > 0]
        outcomes = y[group][v[group] > 0]
        w = fit(rows, outcomes, 4.0)
        u = []
        for i in group:
            valid = v[i] > 0
            z = x[i][valid]
            u.append(fit(z, y[i][valid], reg, z @ w))
        u = np.array(u)
        d[kind] = (w + u.mean(0), np.cov(u.T))
    return d


def adapt(data, ids, params, sc=1.0, reg=0.02, dec=0.995):
    x, h, y, v = [z[ids] for z in data]
    kind = h[:, :, 0].max(1).astype(int)
    m = np.stack([params[k][0] for k in kind])
    cov = np.stack([params[k][1] for k in kind]) * sc + np.eye(x.shape[2]) * reg
    s = cov.copy()
    pred = []
    for t in range(150):
        z = x[:, t]
        b = (m * z).sum(1)
        c = np.einsum("nij,nj->ni", s, z)
        var = (z * c).sum(1)
        p = expit(b / np.sqrt(1 + 0.39 * var))
        pred.append(p)
        q = expit(b)
        # posterior mode in the one-dimensional observed direction
        for _ in range(5):
            q = np.clip(q, 1e-7, 1 - 1e-7)
            a = np.log(q / (1 - q))
            q = expit(a - (a - b - var * (y[:, t] - q)) / (1 + var * q * (1 - q)))
        m += c * (y[:, t] - q)[:, None]
        u = q * (1 - q)
        s -= np.einsum("ni,nj,n->nij", c, c, u / (1 + u * var))
        s = s * dec + cov * (1 - dec)
    return np.stack(pred, 1)


def nll(p, y, v):
    return float(((-y * np.log(p) - (1 - y) * np.log1p(-p)) * v).sum() / v.sum())


def cv(data, order):
    import itertools

    groups = np.array_split(order, 4)
    results = {}
    for valid in groups:
        train = np.setdiff1d(order, valid)
        for reg in [1.0, 5.0, 15.0]:
            pri = estimate(data, train, reg)
            for scale, diag, dec in itertools.product(
                [0.5, 1.0, 2.0, 4.0], [0.001, 0.015], [0.985, 0.997, 1.0]
            ):
                key = (reg, scale, diag, dec)
                if key not in results:
                    results[key] = np.zeros(data[-1].shape)
                results[key][valid] = adapt(data, valid, pri, scale, diag, dec)
    return results


if __name__ == "__main__":
    mats = matrices(load())
    order = np.random.default_rng(2027).permutation(85)
    for stage, d in enumerate(mats):
        results = cv(d, order)
        perf = sorted((nll(p, *d[-2:]), k) for k, p in results.items())
        print(stage, perf[:10], flush=True)
        np.savez(
            "linear_cv" + str(stage) + ".npz", **{str(k): p for k, p in results.items()}
        )
