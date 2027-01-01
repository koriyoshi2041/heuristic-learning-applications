from maze_data import *
from scipy.optimize import minimize
from scipy.special import softmax
import pandas as pd, sys


def graph(train):
    edges = defaultdict(Counter)
    for t in train:
        for i, ep in enumerate(t):
            for u, a, v in ep:
                edges[int(i >= 5), u, a][v] += 1
    assert max(map(len, edges.values())) == 1
    trans = {k: next(iter(v)) for k, v in edges.items()}
    dist = {(b, -1): 0 for b in (0, 1)}
    for _ in range(12):
        for (b, u, a), v in trans.items():
            if (b, v) in dist:
                dist[b, u] = min(dist.get((b, u), 100), dist[b, v] + 1)
    return trans, dist


def features(t, others):
    trans, dist = graph(others)
    seen = Counter()
    act = Counter()
    visit = Counter()
    memory = {}
    last = defaultdict(list)
    solved = {}
    nsolve = Counter()
    rec = Counter()
    last_time = Counter()
    bad = set()
    prev = -1
    before = -2
    clock = 0
    choices = []
    y = []
    episode = []
    maxv = Counter()
    for j, ep in enumerate(t):
        b = int(j >= 5)
        trail = []
        local = Counter()
        prevnode = -2
        surprise = False
        for k, (u, a, v) in enumerate(ep):
            vec = []
            for l in range(4):
                p = u, l
                dest = memory.get(p, -3)
                move = trans.get((b, u, l), -3)
                good = solved.get(u) == l
                fresh = dest == -3
                last1 = bool(last[u] and l == last[u][-1])
                last2 = len(last[u]) >= 2 and l == last[u][-2]
                repeat = l == prev
                vv = np.log1p(visit[dest])
                old = dist.get((b, u), 9)
                advance = int(dist.get((b, move), old) < old)
                # Current room, four buttons, prior transitions and path. No use of current action or its outcome.
                f = np.array(
                    [
                        np.log1p(seen[p]),
                        vv,
                        fresh,
                        dest == u,
                        dest == prevnode,
                        last1,
                        good,
                        np.log1p(nsolve[p]),
                        repeat,
                        local[p] > 0,
                        np.log1p(rec[p]),
                        p in bad,
                        last2,
                        dest == -1,
                        dest in trail[-5:],
                        np.log1p(act[l]),
                        before == l,
                        visit[dest] == 1,
                        (not fresh) * np.log1p(clock - last_time[p]),
                        fresh and visit[u] >= 3,
                        last1 and last2,
                        good and last1,
                        dest in solved,
                        np.log1p(visit[u]) * fresh,
                        vv * last1,
                        visit[dest] > visit[u],
                        last1 * surprise,
                    ],
                    float,
                )
                g = np.array(
                    [
                        advance,
                        advance * last1,
                        advance * good,
                        advance * fresh,
                        advance * vv,
                        advance * np.log1p(visit[u]),
                        move == u,
                        move == -1,
                        move == prevnode,
                        move in trail[-5:],
                        np.log1p(visit[move]) * (move != -3),
                        old * advance / 5,
                        advance * (old >= 7),
                        advance * repeat,
                    ],
                    float,
                )
                one = np.eye(40)[u * 4 + l]
                vec.append(np.r_[f, g, one])
            choices.append(vec)
            episode.append(j)
            y.append(a)
            if (u, a) in memory and memory[u, a] != v:
                bad.add((u, a))
                solved.pop(u, None)
                nsolve[u, a] = 0
                surprise = True
            else:
                bad.discard((u, a))
            seen[u, a] += 1
            local[u, a] += 1
            act[a] += 1
            last[u].append(a)
            visit[v] += 1
            memory[u, a] = v
            before = prev
            prev = a
            prevnode = u
            trail.append(u)
            clock += 1
            last_time[u, a] = clock
            for l in range(4):
                rec[u, l] *= 0.65
            rec[u, a] += 1
        chain = {x: (c, d) for x, c, d in ep}
        s = ep[0][0]
        while s in chain:
            c, d = chain[s]
            solved[s] = c
            nsolve[s, c] += 1
            s = d
    return np.array(choices), np.array(y), np.array(episode)


def design(arr, kind):
    v, y, j = arr
    z = v[:, :, : [27, 41, 81][kind]]
    first = j == 0
    other = (j > 0) & (j != 5)
    switch = j == 5
    out = [
        z,
        0.8 * first[:, None, None] * z,
        0.8 * other[:, None, None] * z,
        0.8 * switch[:, None, None] * z,
    ]
    z = np.concatenate(out, 2)
    z = z - z.mean(1, keepdims=True)
    return z


def fit(z, y, l2):
    n, h, k = z.shape
    x = z.reshape(-1, k)
    true = x[np.arange(n) * 4 + y].sum(0)

    def energy(w):
        logits = (x @ w).reshape(-1, h)
        a = np.logaddexp.reduce(logits, 1)
        p = np.exp(logits - a[:, None])
        return a.sum() - w @ true + 0.5 * l2 * (w @ w), p.reshape(
            -1
        ) @ x - true + l2 * w

    return minimize(
        energy, np.zeros(k), jac=True, method="L-BFGS-B", options={"maxiter": 90}
    ).x


def scores(train, test):
    a = [features(t, train[:i] + train[i + 1 :]) for i, t in enumerate(train)]
    d = features(test, train)
    out = {}
    for kind in (0, 1, 2):
        z = np.concatenate([design(row, kind) for row in a])
        y = np.concatenate([row[1] for row in a])
        e = design(d, kind)
        for l2 in (2, 10, 45):
            w = fit(z, y, l2)
            pred = softmax(e @ w, 1)
            out[f"k{kind}-{l2}"] = pred
    return out, d


def traincv():
    data = readmaze()
    rows = []
    for i, t in enumerate(data):
        vals, d = scores(data[:i] + data[i + 1 :], t)
        rows.append(np.stack([p[np.arange(len(d[1])), d[1]] for p in vals.values()], 1))
        print("fold", i, np.round(-np.log(rows[-1]).mean(0), 3), flush=True)
    a = np.vstack(rows)
    print("mean", -np.log(a).mean(0))

    def obj(w):
        return -np.log(a @ w).mean() + 0.0008 * (w @ w)

    k = len(vals)
    w = minimize(
        obj,
        np.ones(k) / k,
        bounds=[(0, 1)] * k,
        constraints=[dict(type="eq", fun=lambda a: a.sum() - 1)],
        tol=1.0e-10,
    ).x
    print("cv mix", w, -np.log(a @ w).mean())
    pd.DataFrame(dict(name=list(vals), weight=w, cv=-np.log(a).mean(0))).to_csv(
        "maze_cv.csv", index=False
    )
    np.save("maze_cv.npy", a)


def test():
    cv = pd.read_csv("maze_cv.csv")
    train = readmaze()
    preds, d = scores(train, readmaze(True)[0])
    assert list(preds) == list(cv.name)
    preds["mixed"] = np.einsum(
        "ijk,i->jk", np.stack(list(preds.values())), cv.weight.to_numpy()
    )
    tab = []
    for n, p in preds.items():
        loss = -np.log(p[np.arange(len(d[1])), d[1]])
        tab.append(
            [
                n,
                loss.mean(),
                loss.sum(),
                (p.argmax(1) == d[1]).mean(),
                loss[d[2] == 0].mean(),
                loss[d[2] == 5].mean(),
                loss[(d[2] != 5) & (d[2] != 0)].mean(),
            ]
        )
    m = pd.DataFrame(
        tab, columns=["model", "test", "total", "acc", "first", "change", "other"]
    )
    m.to_csv("maze.csv", index=False)
    print(m.to_string(index=False))
    np.savez("maze.npz", episode=d[2], y=d[1], **preds)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        test()
    else:
        traincv()
