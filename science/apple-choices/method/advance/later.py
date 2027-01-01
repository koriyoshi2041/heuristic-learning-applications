from causal import *
from pathlib import Path


def add(x):
    choice = x[:, :, -1, None] == np.arange(3)
    prev = x[:, :, 3, None] == np.arange(3)
    n, s, last, mx, nf = np.split(x[:, :, 5:-1].astype("f"), 5, axis=-1)
    val = (s + 1.1) / (n + 0.2)
    prevR = x[:, :, 4:5]
    top = val >= val.max(2, keepdims=True) - 0.001
    best = (val >= np.roll(val, 1, 2)) & (val >= np.roll(val, -1, 2))
    t = x[:, :, 2:3]
    step = x[:, :, 1:2]
    scores = (
        1.6 * (val - val.max(-1, keepdims=True)).clip(-2, 0)
        + 1.9 * prev
        - 0.5 * (n == 0)
    )
    probs = np.exp(scores)
    probs /= probs.sum(-1, keepdims=True)
    err = choice - probs
    # Time scales for past errors in deciding to stay, explore, repeat a key or take the empirical best.
    z = np.concatenate(
        [err, err * prev, err * top, err * (n == 0), err * (nf == 0), err * (t == 0)], 2
    )
    regular = [
        prev,
        top,
        prev & top,
        prev & (~top),
        prev & (prevR >= 6),
        prev & (prevR < 5),
        n == 0,
        prev & (step <= 2),
        prev & (step == 1),
        prev & (nf == t),
        prev & (nf < t),
        prev & (t == 1),
    ]
    p = np.stack(regular, 3)
    info = (p * err[..., None]).sum(2)
    s = np.concatenate([z, info], axis=-1).astype("f")
    out = []
    for d in [8, 55, 220]:
        cum = np.cumsum(s, axis=1)
        past = np.pad(cum[:, :-1], ((0, 0), (1, 0), (0, 0)))
        past[:, d:] -= np.pad(cum[:, : -d - 1], ((0, 0), (1, 0), (0, 0)))
        out.append(past / np.sqrt(d * 0.12))
    # Include the key's own history and the relevant behavioral roles
    own = np.concatenate(
        [
            a[:, :, :18].reshape(len(x), x.shape[1], 6, 3).transpose(0, 1, 3, 2)
            for a in out
        ],
        -1,
    )
    history = np.concatenate([a[:, :, 18:] for a in out], -1)
    return own.astype("f"), history.astype("f")


class Late(nn.Module):
    def __init__(self, spec):
        super().__init__()
        self.profile = nn.Sequential(
            nn.Linear(168, 32), nn.SiLU(), nn.Dropout(0.08), nn.Linear(32, 20)
        )
        self.encoder = nn.Sequential(
            nn.Linear(23 + 22 + 6 + 20 + 12 + 18, 64),
            nn.SiLU(),
            nn.Linear(64, 32),
            nn.SiLU(),
        )
        self.net = nn.Sequential(
            nn.Linear(96, 32), nn.SiLU(), nn.Dropout(0.07), nn.Linear(32, 1)
        )
        self.mode = spec

    def forward(self, x, c, m, r, a, f, u, v):
        if self.mode == "zero":
            u = u * 0
            v = v * 0
        h = self.profile(torch.cat([m, f, v], 1))
        emb = self.encoder(
            torch.cat([x, r, a, u, torch.cat([c, h], 1)[:, None].expand(-1, 3, -1)], 2)
        )
        z = torch.cat(
            [
                emb,
                emb.amax(1, keepdim=True).expand_as(emb),
                emb.mean(1, keepdim=True).expand_as(emb),
            ],
            2,
        )
        return self.net(z).squeeze(2)


def allfeats(x):
    return inputs(x) + list(extra(x)) + list(add(x))


def fit(spec, arr, epochs=23):
    seed = int(spec[-1])
    torch.manual_seed(seed)
    np.random.seed(seed)
    model = Late(spec[:-1])
    opt = torch.optim.AdamW(model.parameters(), lr=0.003, weight_decay=0.015)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs, eta_min=0.0003)
    subset1 = (
        (np.arange(1400)[None, :] < N[:100, None])
        if spec.startswith("equal")
        else np.ones((100, 1400), bool)
    )
    a = as_tensor([z[:100][subset1] for z in arr])
    valid = as_tensor([z[100:, :800][mask[100:]] for z in arr])
    target = X[:100][subset1]
    hold = X[100:150, :800][mask[100:]]
    y = torch.tensor(target[:, -1], dtype=torch.long)
    weights = torch.tensor(
        1.0 + 0.5 * (target[:, 1] <= 2) * (target[:, 2] > 0), dtype=torch.float32
    )
    best = 99.0
    for epoch in range(epochs):
        model.train()
        for ii in torch.randperm(len(y)).split(1280):
            p = model(*(z[ii] for z in a))
            loss = (F.cross_entropy(p, y[ii], reduction="none") * weights[ii]).mean()
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
        sched.step()
        pred = predict(model, valid)
        m = metrics(pred, hold)
        m.append(
            float(
                -np.log(
                    pred[np.arange(len(hold)), hold[:, -1]][
                        (hold[:, 1] == 1) & (hold[:, 2] > 0)
                    ]
                ).mean()
            )
        )
        val = m[0] + m[3] + m[4]
        if val < best:
            torch.save(model.state_dict(), spec + ".pt")
            np.save(spec + "dev.npy", pred)
            best = val
        if epoch % 5 == 0 or epoch == epochs - 1:
            print(spec, epoch, np.round(m, 6), best, flush=True)


if __name__ == "__main__":
    arr = allfeats(X[:150])
    for spec in sys.argv[1:]:
        fit(spec, arr)
