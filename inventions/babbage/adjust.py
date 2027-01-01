"""Admit less precise mechanisms: keep the metal, change only spring compression."""

from test import *


def scenario(t, rng):
    friction = rng.uniform(0.69, 1.07)
    z = t * 0 + friction
    ideal = rng.uniform(-0.78, 0.78)
    for a, b in events:
        z += (
            W
            * rng.uniform(0.77, 1.24)
            * wave(
                t, a, b, int(rng.integers(0, 6)), rng.uniform(-0.15, 0.15), rng.uniform(0.89, 1.11)
            )
        )
    z += rng.uniform(0.05, 0.75) * np.sin(np.pi * np.clip((t - 187.2) / 64.8, 0, 1)) ** 2
    return (
        z,
        ideal,
        rng.uniform(6, 10),
        rng.uniform(0.06, 0.22),
        rng.uniform(0.97, 1.03),
        K * rng.uniform(0.92, 1.08),
        rng.uniform(0.01, 0.04),
        rng.uniform(0.005, 0.026),
    )


def evaluate(t, r, d, dd, sc):
    z, phi, s, m, g, k, fr, br = sc
    f = k * (r - R0) + m * dd / 1000 * (4 * np.pi / s) ** 2
    mult = (d + fr * abs(d)) * 0.002
    # Adjust the force with the preload screw. Shift only the attachment relative to the locks.
    j = phi / (t[1] - t[0])
    a = int(np.floor(j))
    b = j - a

    def shift(x):
        return np.roll(x, a) * (1 - b) + np.roll(x, a + 1) * b

    return z + shift(f * mult) + br, g * shift(mult)


def sweep():
    # 0.04° exploration, then a disjoint population at 0.02 degree input resolution.
    rows = []
    truth = []
    for split, seed, n, h in [("select", 8811, 384, 0.04), ("fresh", 155677, 1024, 0.02)]:
        c = read()
        t = np.arange(0, 360, h)
        R, d, dd, *_ = geometry(*evals(c, t % 180))
        rng = np.random.default_rng(seed)
        for i in range(n):
            sc = scenario(t, rng)
            z = sc[0]
            a, b = evaluate(t, R, d, dd, sc)
            for amp in range(14, 61) if split == "select" else [60, setting]:
                v = a + amp * b
                record = [i, amp, z.max(), v.max(), v.min(), 1 - v.max() / z.max(), sc[1], sc[2]]
                (rows if split == "select" else truth).append(record)
        if split == "select":
            q = np.array(rows)
            out = []
            for v in np.unique(q[:, 1]):
                u = q[q[:, 1] == v]
                out.append((v, u[:, 4].min(), np.sum(u[:, 4] < 0), np.median(u[:, 5])))
            selected = max((p for p in out if p[1] >= 0.20), key=lambda p: p[3])
            print("picked", selected)
            setting = int(selected[0])
            dump("adjustment.csv", "preload_N lowest_Nm reverse_cases median_gain", out)
    for amp in (60, setting):
        a = np.array(truth)
        a = a[a[:, 1] == amp]
        print(
            amp,
            "low",
            min(a[:, 4]),
            "reverse",
            sum(a[:, 4] < 0),
            "wins",
            sum(a[:, 5] > 0),
            "median",
            np.median(a[:, 5]),
        )
    dump("fresh.csv", "case preload_N base_Nm peak_Nm min_Nm reduction offset_deg seconds", truth)


if __name__ == "__main__":
    sweep()
