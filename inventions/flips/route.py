"""A master problem over arrival times and a necessary common triangulation."""

from itertools import combinations
from collections import defaultdict
from pysat.formula import WCNF, IDPool
from pysat.examples.rc2 import RC2
from pysat.card import CardEnc


def master(f, D, hi, exhaust=None):
    k = len(D)
    maxdist = [(hi + sum(row)) // k for row in D]
    # Hitting times of candidate faces. Any median of cost <= hi has
    # at least one path of length <= floor(hi/k). Keep that union.
    R = hi // k
    T = set()
    for i in range(k):
        f.grow(i, R)
        T.update(f.reach[i][R])
    P = IDPool()
    w = WCNF()
    length = [[P.id() for _ in range(m)] for m in maxdist]
    for i, row in enumerate(length):
        for x in row:
            w.append([-x], weight=1)
        for a, b in zip(row, row[1:]):
            w.append([a, -b])
    for i, j in combinations(range(k), 2):
        d = D[i][j]
        for t in range(d):
            w.append([length[q][s] for q, s in [(i, t), (j, d - 1 - t)] if s < maxdist[q]])
        for a, b in [(i, j), (j, i)]:
            for t in range(d, maxdist[a]):
                w.append([-length[a][t]] + ([length[b][t - d]] if t - d < maxdist[b] else []))

    # A selected interior edge has exactly one face on either side.
    # Hull edges have exactly one incident face. Face indicator implies
    # a lower bound for every branch length via earliest reachability.
    def by_edge(t):
        a, b, c = t
        return [(a, b, c), (a, c, b), (b, c, a)]

    count = defaultdict(int)
    for t in f.f[0]:
        for a, b, c in by_edge(t):
            count[a, b] += 1
    side = defaultdict(lambda: [[], []])
    for e, v in count.items():
        if v == 1:
            side[e]
    at = {t: P.id() for t in sorted(T)} if getattr(f, "partners", False) else None
    for t in sorted(T):
        h = at[t] if at else P.id()
        for a, b, c in by_edge(t):
            side[a, b][f.det(a, b, c) > 0].append(h)
        for i in range(k):
            upto = min(len(f.reach[i]) - 1, maxdist[i])
            dist = next((j for j in range(upto + 1) if t in f.reach[i][j]), upto + 1)
            if dist > maxdist[i]:
                w.append([-h])
            elif dist:
                w.append([-h, length[i][dist - 1]])
    if at:
        # A triangle first reachable at step d must be born together
        # with the other triangle of that same flip if the path ends at d.
        for i in range(k):
            for d, arcs in enumerate(f.steps[i], 1):
                if d > maxdist[i]:
                    break
                prev = f.reach[i][d - 1]
                others = defaultdict(set)
                for _, (a, b), _ in arcs:
                    if a in at and b in at:
                        if a not in prev:
                            others[a].add(at[b])
                        if b not in prev:
                            others[b].add(at[a])
                for t in sorted(f.reach[i][d] - prev):
                    if t in at:
                        w.append(
                            [-at[t]]
                            + sorted(others[t])
                            + ([length[i][d]] if d < maxdist[i] else [])
                        )
    for e, (L, R) in side.items():
        if count[e] == 1:
            w.append(L + R)
        else:
            v = P.id()
            for ids in [L, R]:
                w.append([-v] + ids)
                for h in ids:
                    w.append([v, -h])
        for group in [L, R]:
            if len(group) > 1:
                w.extend(CardEnc.atmost(group, 1, vpool=P).clauses)
    with RC2(w, solver="g4", adapt=True, trim=1) as sat:
        while True:
            model = sat.compute()
            if exhaust is not None and (model is None or sat.cost > hi):
                assert exhaust
                return min(exhaust, key=lambda item: item[0])
            if model is None:
                raise RuntimeError("infeasible master problem")
            z = set(model)
            r = [sum(h in z for h in row) for row in length]
            assert sat.cost == sum(r) <= hi
            answer = f.solve(list(range(k)), r)
            if answer is not None:
                if exhaust is None:
                    return sum(r), answer
                assert sum(r) == hi
                improved = f.solve(list(range(k)), r, tight=True)
                exhaust.append((f.log[-1]["found"], r, improved))
            # Identical time vector, any center, would have been covered.
            sat.add_clause([length[i][b] for i, b in enumerate(r) if b < maxdist[i]])
