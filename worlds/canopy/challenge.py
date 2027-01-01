"""Greedy search on a regular grid without any special angles, and a joint check."""

from canopy import np, save, face, opt, direct

grid = np.arange(-90.0, 90.001, 0.25)


def sweep(response):
    # q=4. The alternatives all give 1/2 at x=1, except the linear control.
    yield "hyperbola", response / (1.0 + response)
    yield "exponential", 1.0 - np.exp2(-response)
    yield "hard_cap", np.minimum(response * 0.5, 1.0)
    yield "linear", response / 4.0


def score(theta, r):
    visible, strength = direct(theta, r)
    return {name: (visible * y).mean(axis=1) for name, y in sweep(4.0 * strength)}


def test():
    rows = []
    for resident in [opt, face]:
        rough = np.argmin(abs(grid - resident))
        ref = score(np.array([[resident, resident]]), resident)
        joint = np.stack(np.meshgrid(grid, grid), axis=-1).reshape(-1, 2)
        g = score(joint, resident)
        for name in g:
            # Change one half, then the other. Accept an improvement only.
            pos = np.array([rough, rough])
            m = g[name].reshape(len(grid), len(grid))
            for _ in range(40):
                y, x = pos
                s = m[y, x]
                if m[y].max() >= m[:, x].max():
                    pos[1] = m[y].argmax()
                else:
                    pos[0] = m[:, x].argmax()
                if m[tuple(pos)] <= s + 1e-12:
                    break
            idx = np.argmax(g[name])
            rows.append(
                dict(
                    background=resident,
                    response=name,
                    resident_gain=ref[name][0],
                    best_straight=max(np.diag(m)),
                    left_greedy=grid[pos[1]],
                    right_greedy=grid[pos[0]],
                    greedy=m[tuple(pos)],
                    left_joint=joint[idx, 0],
                    right_joint=joint[idx, 1],
                    joint=g[name][idx],
                )
            )
    save("challenge.csv", rows)


if __name__ == "__main__":
    test()
