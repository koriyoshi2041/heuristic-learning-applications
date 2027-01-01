"""Features in the sign convention +1 for B, -1 for A. No private metadata."""

from data import *


def featurize(row):
    pid, story, t = row
    rates = np.array([0.12, 0.33, 0.68, 1.0])
    rewards = np.zeros((3, 2, len(rates)))
    counts = np.zeros((3, 2))
    last_rewards = np.zeros((3, 2))
    prev = np.zeros(3)
    prevside = np.zeros(3)
    run = np.zeros(3)
    winrun = np.zeros(3)
    last_time = np.full(3, -200)
    gain = np.zeros(3)
    value = np.zeros((3, len(rates)))
    action = np.zeros((3, len(rates)))
    pos = np.zeros((3, len(rates)))
    direction = 0
    last_dest = 0
    last_st = 0
    last_2 = 0
    last_2side = 0
    rows = []
    seq = []

    def measure(g, left, time):
        side = 2 * left - 1
        gap = time - last_time[g]
        rep = prev[g]
        q = rewards[g]
        delta = q[1] - q[0]
        other = 3 - g if g else 1
        x = [
            1.0,
            side,
            prevside[g] * side,
            rep,
            rep * gain[g],
            rep * np.log1p(run[g]) * 0.5,
            rep * np.log1p(winrun[g]) * 0.5,
            rep / gap,
            rep * gain[g] / gap,
            rep * (run[g] == 1),
            rep * (run[g] == 1) * gain[g],
            rep * (gap > 5),
            int(counts[g, 1] > 0) - int(counts[g, 0] > 0),
            last_rewards[g, 1] - last_rewards[g, 0],
            *delta,
            *action[g, :3],
            *(pos[g, :2] * side),
        ]
        # Even attributes can tune the uncertainty, not the direction of the choice.
        qmap = np.tanh(0.5 * direction)
        if g:
            init = prev[0]
            x += [
                last_2,
                last_2side * side,
                init,
                prevside[0] * side,
                2 * g - 3,
                rep * init * (2 * g - 3) * qmap,
                rep * gain[g] * init * (2 * g - 3) * qmap,
                prev[other],
                prev[other] * gain[other],
                rep * prev[other] * gain[other] * rep,
                rep * (last_st == g),
                rep * (last_st == g) * gain[g],
            ]
        else:
            best = rewards[1:].max(axis=1)
            local = best[1] - best[0]
            coarse = value[2] - value[1]
            x += [
                last_dest * qmap,
                last_dest * gain[0] * qmap,
                rep * gain[0] * (1 - abs(qmap)),
                last_2,
                last_2side * side,
                *(local * qmap),
                *(coarse * qmap),
            ]
        aux = [
            story,
            time / 150,
            np.log(1 + time) * 0.2,
            gap > 10,
            time % 50 == 0,
            run[g] == 1,
            min(1, run[g] / 5),
            gain[g],
            abs(delta[1]),
            rep * delta[1],
            np.abs(qmap),
        ]
        return x, aux

    def update(g, left, k, time):
        c = 2 * k - 1
        sd = (2 * left - 1) * c
        run[g] = run[g] + 1 if prev[g] == c else 1
        if prev[g] != c:
            winrun[g] = 0
        prev[g] = c
        prevside[g] = sd
        action[g] += rates * (c - action[g])
        pos[g] += rates * (sd - pos[g])
        last_time[g] = time

    for i, (l, a, s, k, b, r) in enumerate(t):
        if a < 0:
            continue
        x, h = measure(0, l, i)
        rows.append((0, i, x, h, a))
        update(0, l, a, i)
        if s < 0:
            continue
        direction += np.log(0.7 / 0.3) * (1 if s == a else -1)
        if b < 0:
            continue
        g = s + 1
        x, h = measure(g, k, i)
        rows.append((1, i, x, h, b))
        update(g, k, b, i)
        last_dest = 2 * s - 1
        last_st = g
        last_2 = 2 * b - 1
        last_2side = prevside[g]
        for state, choice in [(0, a), (g, b)]:
            z = 2 * r - 1
            value[state] += rates * (z - value[state])
            rewards[state, choice] += rates * (z - rewards[state, choice])
            counts[state, choice] += 1
            last_rewards[state, choice] = z
            gain[state] = z
            winrun[state] = winrun[state] + 1 if r else 0
    return rows


def matrices(rows):
    M = []
    ff = [featurize(row) for row in rows]
    for stage in (0, 1):
        w = len(next(f[2] for f in ff[0] if f[0] == stage))
        x = np.zeros((len(rows), 150, w))
        h = np.zeros((len(rows), 150, 11))
        y = np.zeros((len(rows), 150))
        valid = np.zeros_like(y)
        for i, z in enumerate(ff):
            for g, j, v, q, c in z:
                if g != stage:
                    continue
                x[i, j] = v
                h[i, j] = q
                y[i, j] = c
                valid[i, j] = 1
        M.append((x, h, y, valid))
    return M


if __name__ == "__main__":
    mats = matrices(load())
    for x, h, y, v in mats:
        print(x.shape, h.shape, y.shape, v.sum(), np.nanmax(abs(x)))
