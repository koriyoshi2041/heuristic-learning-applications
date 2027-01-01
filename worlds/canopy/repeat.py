"""Replace the whole stand with the winner and remeasure shadows after each round."""

from canopy import alpha, c, sin, np, save, opt, face, fork, f

grid = np.arange(-90.0, 90.001, 0.25)


def projection(a):
    a = np.atleast_2d(a)
    n = a.shape[1]
    assert n % 2 == 0
    s = sin(alpha + a)
    tips = np.column_stack([np.zeros(len(a)), np.cumsum(s, axis=1) / n])
    return tips - tips[:, [n // 2]], abs(s)


def shade(stand):
    p, _ = projection(stand)
    low, high = p.min(), p.max()
    # The shadow is the union of the silhouettes of all previous identical plants.
    if high - low >= c - 1e-12:
        return [(-np.inf, high - c)]
    return [(low - k * c, high - k * c) for k in range(1, 5) if high - k * c >= -0.5]


def gain(a, stand):
    intervals = shade(stand)
    p, s = projection(a)
    n = s.shape[1]
    left = right = p[:, 0]
    g = np.zeros(len(a))
    for j in range(n):
        # Earlier panels form a connected projected interval [left,right].
        end = p[:, j + 1]
        lo = np.where(end > right, right, end)
        hi = np.where(end > right, end, left)
        visible = np.maximum(hi - lo, 0.0)
        for low, high in intervals:
            visible -= np.maximum(np.minimum(high, hi) - np.maximum(low, lo), 0.0)
        g += np.maximum(0.0, visible) * 4.0 / (1.0 + 4.0 * s[:, j])
        left, right = np.minimum(left, end), np.maximum(right, end)
    return g


def greedy(stand, start):
    pos = np.array(start, dtype=float)
    n = len(pos)
    current = gain(pos, stand)[0]
    for _ in range(100):
        batch = np.tile(pos, (n * len(grid), 1))
        for i in range(n):
            batch[i * len(grid) : (i + 1) * len(grid), i] = grid
        score = gain(batch, stand)
        j = score.argmax()
        if score[j] <= current + 1e-12:
            break
        current = score[j]
        pos = batch[j]
    return pos, current


def fmt(a):
    return " ".join(f"{x:.6g}" for x in a)


def repeated():
    rows = []
    models = [
        ("shallow", [opt, opt]),
        ("flat", [0.0, 0.0]),
        ("face", [face, face]),
        ("v_exact", [fork(4.0), face]),
    ]
    grid_all = np.stack(np.meshgrid(grid, grid), axis=-1).reshape(-1, 2)
    for init, shape in models:
        for step in range(6):
            own = gain(shape, shape)[0]
            best, score = greedy(shape, shape)
            # Include keeping each current joint as a choice in the exhaustive check.
            extra = np.vstack(
                [
                    shape,
                    np.column_stack([grid, np.full(len(grid), shape[1])]),
                    np.column_stack([np.full(len(grid), shape[0]), grid]),
                ]
            )
            every = np.vstack([extra, grid_all])
            # Iterate chunks to limit memory.
            scores = np.concatenate([gain(x, shape) for x in np.array_split(every, 16)])
            j = scores.argmax()
            best_all = every[j]
            straight = gain(np.column_stack([grid, grid]), shape).max()
            if abs(shape[0] - shape[1]) < 1e-12:
                straight = max(straight, own)
            rows.append(
                dict(
                    initial=init,
                    round=step,
                    resident=fmt(shape),
                    shadow_end=shade(shape)[0][1],
                    resident_gain=own,
                    best_straight=straight,
                    greedy=fmt(best),
                    greedy_gain=score,
                    joint=fmt(best_all),
                    joint_gain=scores[j],
                    after_copy=gain(best, best)[0],
                )
            )
            if score <= own + 1e-12:
                break
            shape = best
    save("repeat.csv", rows)
    a = [fork(4.0), face]
    more = []
    for n in [2, 4, 8, 16]:
        if n > 2:
            a = np.repeat(a, 2)
        for step in range(5):
            old = gain(a, a)[0]
            b, score = greedy(a, a)
            more.append(
                dict(
                    panels=n,
                    round=step,
                    old_gain=old,
                    entrant_gain=score,
                    after_copy=gain(b, b)[0],
                    old_shape=fmt(a),
                    new_shape=fmt(b),
                )
            )
            if score <= old + 1e-12:
                break
            a = b
    save("more_folds.csv", more)


if __name__ == "__main__":
    repeated()
