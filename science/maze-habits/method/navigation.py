from records import *
from collections import defaultdict, Counter

actions = re.compile(
    r"You are currently in state (\d+) and you press <<(.)>>\. You arrive at state (\d+)\."
)


def episodes(text):
    keys = re.search("following labels: (.), (.), (.), and (.)", text).groups()
    rounds = [
        [(int(s), keys.index(a), int(t)) for s, a, t in actions.findall(block)]
        for block in re.split(r"Round \d+:", text)[1:]
    ]
    assert (
        sum(map(len, rounds)) == text.count("<<") and len(rounds) == 10 and all(rounds)
    )
    return rounds


def vectors(rows):
    out = []
    for person, text in enumerate(rows):
        ep = episodes(text)
        trans = {}
        visits = Counter()
        hist = Counter()
        goals = Counter()
        recent = {}
        trail = {}
        done = []
        last = None
        for j, round_ in enumerate(ep):
            run = []
            seen = Counter()
            for step, (s, a, t) in enumerate(round_):
                features = []
                for b in range(4):
                    v = trans.get((s, b))
                    features.append(
                        [
                            float(v == s),
                            float(v is None),
                            np.log(1 + hist[s, b]),
                            np.log(1 + visits[v]) if v else 0.0,
                            float(last == b),
                            float(recent.get(s) == b),
                            float(trail.get(s) == b),
                            goals[s, b],
                            float(v and v in done or 0),
                            float(seen[s, b] > 0),
                            float(v and v == run[-1][0] if run and v else 0),
                        ]
                    )
                out.append((person, j, step, s, a, t, np.array(features)))
                if (s, a) in trans and trans[s, a] != t:
                    goals[s, a] = 0
                    if trail.get(s) == a:
                        del trail[s]
                hist[s, a] += 1
                seen[s, a] += 1
                trans[s, a] = t
                visits[t] += 1
                last = a
                recent[s] = a
                run.append((s, a, t))
            done.append(t)
            # Trace only the sequence of exits leading to the goal, skipping excursions.
            chain = {u: (b, v) for u, b, v in run}
            u = run[0][0]
            route = []
            while u in chain:
                b, v = chain[u]
                route.append((u, b, v))
                u = v
                assert len(route) < 20
            for u, b, v in reversed(route):
                trail[u] = b
                goals[u, b] += 1
    return out


def losses(rows, beta):
    f = np.array([x[-1] for x in rows])
    a = np.array([x[4] for x in rows])
    z = f @ np.array(beta)
    return np.logaddexp.reduce(z, 1) - z[np.arange(len(rows)), a]


if __name__ == "__main__":
    rows = vectors(records("xu")[:3])
    ref = refs()["xu2021novelty"][: len(rows)]
    for b in [
        [0, 0, 0.6, 0, 0, 0, 0, 0, 0, 0, 0],
        [-2, 0.3, 0.4, -0.3, 0, 0, 1, 0.5, 1, -0.5, -0.4],
        [-2, 0.3, 0.3, -0.3, 0, 0, 1.5, 0.75, 1, -0.5, -0.4],
    ]:
        y = losses(rows, b)
        print("all", y.mean(), ref.mean())
        for j in range(10):
            mask = [r[1] == j for r in rows]
            print(j, sum(mask), np.round([y[mask].mean(), ref[mask].mean()], 3))
    from scipy.optimize import minimize

    f = np.array([x[-1] for x in rows])
    a = np.array([x[4] for x in rows])
    for j in (0, 1, 5):
        mask = np.array(
            [
                r[1] == 0 if j == 0 else (1 <= r[1] <= 4 if j == 1 else r[1] >= 5)
                for r in rows
            ]
        )

        def objective(b):
            z = f @ b
            return (np.logaddexp.reduce(z, 1) - z[np.arange(len(rows)), a])[
                mask
            ].sum() + np.dot(b, b)

        fit = minimize(objective, np.zeros(f.shape[-1]))
        print(j, np.round(fit.x, 3), losses(rows, fit.x)[mask].mean(), ref[mask].mean())
