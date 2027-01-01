"""Earlier method, retained for the ablation."""

from itertools import combinations


def enumerate_all(self, D, hi):
    k = len(D)
    lo = max((sum(map(sum, D)) + 2 * (k - 1) - 1) // (2 * (k - 1)), max(map(max, D)))
    # Sort high-distance inputs first. Bound the unassigned cost by
    # disjoint pairs not covered by individual path-length lower bounds.
    order = []
    while len(order) < k:
        order.append(
            max(
                (i for i in range(k) if i not in order),
                key=lambda i: sum(D[i])
                if not order
                else sum(D[i][j] for j in order) + sum(D[i]) / (2 * k),
            )
        )
    mat = [[D[i][j] for j in order] for i in order]
    pairs = [
        sorted([(mat[i][j], i, j) for i, j in combinations(range(h, k), 2)], reverse=True)
        for h in range(k)
    ]

    def vectors(total, z, mins):
        i = len(z)
        if i == k:
            if total == 0:
                out = [0] * k
                for j, v in zip(order, z):
                    out[j] = v
                yield out
            return
        if sum(mins[i:]) > total:
            return
        surplus = total - sum(mins[i:])
        used = 0
        for d, x, y in pairs[i]:
            if used & ((1 << x) | (1 << y)):
                continue
            diff = d - mins[x] - mins[y]
            if diff > 0:
                surplus -= diff
                used |= (1 << x) | (1 << y)
                if surplus < 0:
                    return
        upper = min([total - sum(mins[i + 1 :])] + [mat[j][i] + a for j, a in enumerate(z)])
        for v in range(mins[i], upper + 1):
            next_mins = mins.copy()
            for j in range(i + 1, k):
                next_mins[j] = max(mins[j], abs(mat[i][j] - v))
            yield from vectors(total - v, z + [v], next_mins)

    for v in range(lo, hi + 1):
        for z in vectors(v, [], [0] * k):
            result = self.solve(list(range(k)), z)
            if result is not None:
                return v, result
    raise RuntimeError("no feasible median")
