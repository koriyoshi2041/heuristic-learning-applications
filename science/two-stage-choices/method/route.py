from navigation import *


def trace(text):
    edges = {}
    n = Counter()
    state_visits = Counter()
    last = {}
    past = []
    route = {}
    prev_act = -1
    visits = Counter()
    prior_state = None
    path = []
    recent = Counter()
    solved = 0
    prev2 = {}
    last_bad = {}
    for j, episode in enumerate(episodes(text)):
        excursion = Counter()
        run = []
        path = []
        prior_state = None
        for step, (s, a, t) in enumerate(episode):
            vec = []
            for b in range(4):
                v = edges.get((s, b))
                freq = np.log1p(n[s, b])
                novelty = np.log1p(state_visits[v]) if v else 0.0
                fresh = float(v is None)
                selfloop = float(s == v)
                back = float(v is not None and prior_state == v)
                same = float(last.get(s) == b)
                good = float(route.get(s) == b)
                exposure = np.log1p(visits[s, b])
                motor = float(prev_act == b)
                repeated = float(excursion[s, b] > 0)
                recentfreq = np.log1p(recent[s, b])
                stuck = float(last_bad.get(s) == b)
                same2 = float(prev2.get(s) == b)
                found = float(v in past)
                cycle = float(v in path[-5:])
                vec.append(
                    [
                        freq,
                        novelty,
                        fresh,
                        selfloop,
                        back,
                        same,
                        good,
                        exposure,
                        motor,
                        repeated,
                        recentfreq,
                        stuck,
                        same2,
                        found,
                        cycle,
                    ]
                )
            yield j, step, s, np.array(vec), a, t
            surprising = (s, a) in edges and edges[s, a] != t
            if surprising:
                # The same state and button produced a new destination.
                route.pop(s, None)
                visits[s, a] = 0
                last_bad[s] = a
            else:
                last_bad.pop(s, None)
            prev2[s] = last.get(s)
            last[s] = a
            edges[s, a] = t
            n[s, a] += 1
            state_visits[t] += 1
            for b in range(4):
                recent[s, b] *= 0.65
            recent[s, a] += 1
            excursion[s, a] += 1
            prev_act = a
            prior_state = s
            path.append(s)
            run.append((s, a, t))
        past.append(t)
        # Backtrack from the goal, keep the final exit from each visited node.
        jumps = {u: (b, v) for u, b, v in run}
        cur = run[0][0]
        while cur in jumps:
            b, v = jumps[cur]
            visits[cur, b] += 1
            route[cur] = b
            cur = v


def inspect(rows):
    from scipy.optimize import minimize

    rows = [z for row in rows for z in trace(row)]
    f = np.array([x[3] for x in rows])
    a = np.array([x[4] for x in rows])
    ref = refs()["xu2021novelty"][: len(rows)]
    for j in (0, 1, 5, 6, -1):
        mask = np.array(
            [
                (
                    r[0] == j
                    if j in (0, 5)
                    else (1 <= r[0] <= 4 if j == 1 else r[0] >= 6)
                )
                if j >= 0
                else True
                for r in rows
            ]
        )

        def objective(b):
            z = f @ b
            return (np.logaddexp.reduce(z, 1) - z[np.arange(len(rows)), a])[
                mask
            ].sum() + np.dot(b, b) * 1.5

        fit = minimize(objective, np.zeros(f.shape[-1]))
        print(
            j,
            np.round(fit.x, 2),
            round((fit.fun - np.dot(fit.x, fit.x) * 1.5) / mask.sum(), 4),
            ref[mask].mean(),
        )


if __name__ == "__main__":
    inspect(records("xu")[:3])
