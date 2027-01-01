"""Online profile. Earlier choices in equivalent contexts change estimates for the next one."""

from train import *


def extra(x):
    n, s, last, mx, nf = np.split(x[:, :, 5:-1].astype("f"), 5, axis=-1)
    Y = x[:, :, -1, None] == np.arange(3)
    prev = x[:, :, 3, None] == np.arange(3)
    mean = s / np.maximum(n, 1)
    top = mean == mean.max(2, keepdims=True)
    known = n > 0
    v = (s + 1.1) / (n + 0.2)
    st = x[:, :, 2:3]
    left = x[:, :, 1:2]
    prebest = prev & top
    a = x[:, :, 4:5]
    unique = top.sum(-1, keepdims=True) == 1
    otherbest = np.maximum(np.roll(v, -1, 2), np.roll(v, 1, 2))
    own = []
    for lag in range(1, 5):
        valid = st >= lag
        action = np.roll(Y, lag, axis=1) & valid
        payoff = np.roll(a, lag - 1, axis=1)
        own.extend([action, action * (payoff - 5.5) * 0.5])
    own.extend(
        [
            (n - nf) * 0.4,
            (n - nf == 1),
            (mx - last) * known * 0.4,
            (nf > 0) & (nf == st),
            prev * (mx - last > 1),
            prev * (v - otherbest > 0.5),
            prev * (v - otherbest < -0.5),
            prev * (a >= otherbest),
            prev * (st >= 4),
            prev * (left == 1),
            prev * (st == 1),
            top & unique,
            prev * (st - (nf)).clip(0, 2),
            prev * (v >= otherbest) * (a >= otherbest),
        ]
    )
    # Which rules did this individual use? Read only previous rounds.
    rules = [
        n == 0,
        prev,
        prebest,
        prev & ~top,
        top & unique,
        prev & (a < 5),
        prev & (a >= 6),
        prev & (nf == st),
        prev & (a < otherbest),
        prev & (a >= otherbest),
        prev & (v < otherbest),
        prev & (v >= otherbest),
        (nf == 0) & known,
        (n == 1),
        top,
        ~top & known & (n > 1),
        prev & (left <= 2),
        prev & (left > 2),
    ]
    rules = np.stack(rules, axis=-1)
    possible = rules.any(2) & (~rules.all(2))
    chosen = (Y[..., None] & rules).any(2)

    def before(data):
        out = np.cumsum(data, axis=1, dtype="f")
        out[:, 1:] = out[:, :-1].copy()
        out[:, 0] = 0
        return out

    phase0 = phase(x)
    freq = []
    for g in range(3):
        present = (phase0 == g)[:, :, None] & possible
        yes = before(chosen & present)
        total = before(present)
        prop = (yes + 1) / (total + 2)
        freq.append(prop)
    r1 = np.stack(freq, 2)
    current = r1[np.arange(len(x))[:, None], np.arange(x.shape[1]), phase0]
    freq = np.concatenate(freq + [current], axis=-1)
    return np.stack(own, axis=-1).astype("f"), (freq - 0.5) * 3


class Head(nn.Module):
    def __init__(self, v):
        super().__init__()
        self.v = v
        self.mem = nn.Sequential(nn.Linear(132, 28), nn.SiLU(), nn.Dropout(0.13))
        self.weight = nn.Sequential(
            nn.Linear(23 + 22 + 6 + 28 + 12, 48),
            nn.SiLU(),
            nn.Linear(48, 24),
            nn.SiLU(),
        )
        self.pair = nn.Sequential(
            nn.Linear(72, 32), nn.SiLU(), nn.Dropout(0.09), nn.Linear(32, 1)
        )

    def forward(self, arms, pub, mem, corr, addon, freq):
        if self.v == "freq":
            mem = torch.zeros_like(mem)
            corr = torch.zeros_like(corr)
        if self.v == "past":
            freq = torch.zeros_like(freq)
        stats = self.mem(torch.cat([mem, freq], 1))
        h = self.weight(
            torch.cat(
                [
                    arms,
                    corr,
                    addon,
                    torch.cat([pub, stats], 1)[:, None].expand(-1, 3, -1),
                ],
                2,
            )
        )
        z = torch.cat(
            [
                h,
                h.amax(1, keepdim=True).expand_as(h),
                h.mean(1, keepdim=True).expand_as(h),
            ],
            -1,
        )
        return self.pair(z).squeeze(-1)


if __name__ == "__main__":
    import train

    train.Decide = Head
    A, B = extra(X[:150, :800])
    print(A.shape, B.shape)
    np.save("a4.npy", A)
    np.save("a5.npy", B)
    for spec in sys.argv[1:]:
        train.run(int(spec[-1]), spec[:-1], 20)
