"""Train a population prior on a separate experiment, apply it one observation at a time."""

from lamp import *
from scipy.optimize import minimize


def feat(t):
    rows = []
    # one state per destination
    alpha = np.array([0.14, 0.36, 0.74, 1.0])
    Q = np.zeros((2, 2, len(alpha)))
    seen = np.zeros((2, 2), int)
    trace = np.zeros((2, len(alpha)))
    key = np.zeros(2)
    outcome = np.zeros(2)
    run = np.zeros(2)
    win_run = np.zeros(2)
    reward = np.zeros((2, 2))
    delay = np.zeros(2)
    allkey = 0
    for l, a, g, k, b, r in t:
        if g < 0:
            continue
        prev = key[g]
        rr = outcome[g]
        rep = prev * rr
        x = Q[g, 1] - Q[g, 0]
        gap = 1 / (delay[g] + 1)
        known = (seen[g, 1] > 0) * 1.0 - (seen[g, 0] > 0)
        y = reward[g, 1] - reward[g, 0]
        c = [
            1.0,
            (2 * g - 1) * 0.7,
            (2 * l - 1) * (2 * a - 1) * 0.6,
            prev,
            rep,
            prev * min(run[g], 5) / 5,
            prev * min(win_run[g], 3) / 3,
            prev * gap,
            rep * gap,
            prev * (run[g] == 1),
            prev * (run[g] == 1) * rr,
            known,
            y * 0.5,
            allkey * 0.5,
            prev * int(a == g) * 0.5,
            rep * int(a == g) * 0.5,
            *x[:],
            *trace[g, :3],
        ]
        rows.append((c, b))
        if key[g] != (2 * b - 1):
            run[g] = 0
            win_run[g] = 0
        run[g] += 1
        win_run[g] = win_run[g] + 1 if r else 0
        key[g] = 2 * b - 1
        allkey = key[g]
        outcome[g] = 2 * r - 1
        reward[g, b] = outcome[g]
        trace[g] += alpha * (key[g] - trace[g])
        Q[g, b] += alpha * (outcome[g] - Q[g, b])
        seen[g, b] += 1
        delay[1 - g] += 1
        delay[g] = 0
    x, y = zip(*rows)
    return np.array(x), np.array(y)


def logistic(x, y, reg):
    def f(b):
        p = x @ b
        return np.logaddexp(0, p).sum() - p @ y + reg * (b @ b) / 2, x.T @ (
            expit(p) - y
        ) + reg * b

    return minimize(f, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B").x


def estimate(samples, reg, shrink):
    x, y = map(np.concatenate, zip(*samples))
    m = logistic(x, y, reg)
    w = np.stack([logistic(q, v, reg) for q, v in samples])
    return m, np.cov(w.T) * shrink + np.eye(len(m)) * 0.015


def infer(data, m, c, decay=1.0):
    x, y = data
    b = m.copy()
    S = c.copy()
    out = []
    for z, l in zip(x, y):
        logit = b @ z
        h = S @ z
        v = h @ z
        p = expit(logit / np.sqrt(1 + 0.39 * v))
        out.append(-np.log(max(1e-8, p if l else 1 - p)))
        # Laplace update for the observed binary choice
        q = expit(logit)
        for _ in range(3):
            q = expit(logit + v * (l - q))
        a = q * (1 - q)
        S -= np.outer(h, h) * (a / (1 + v * a))
        b += h * (l - q)
        S = S * decay + c * (1 - decay)
    return np.array(out)


if __name__ == "__main__":
    train = [feat(t) for t in rockets()]
    dev = [feat(t) for t in T[:4]]
    rows = []
    for reg in (0.2, 1.0, 3.0, 10.0):
        for shrink in (0.5, 1.0, 2.0, 4.0):
            m, c = estimate(train, reg, shrink)
            for d in (1.0, 0.995, 0.98):
                costs = np.concatenate([infer(v, m, c, d) for v in dev])
                rows.append((reg, shrink, d, costs.mean()))
    print(sorted(rows, key=lambda z: z[-1])[:6])
    print("ref", ref.query("participant<=4 and stage==1").Centaur70B.mean())
