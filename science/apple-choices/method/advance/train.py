from apple_inputs import *
import torch, sys
from torch import nn
from torch.nn import functional as F

torch.set_num_threads(2)


class Decide(nn.Module):
    def __init__(self, variant):
        super().__init__()
        self.variant = variant
        self.memory = nn.Sequential(nn.Linear(60, 18), nn.SiLU(), nn.Dropout(0.12))
        self.arm = nn.Sequential(
            nn.Linear(23 + 12 + 6 + 18, 48), nn.SiLU(), nn.Linear(48, 32), nn.SiLU()
        )
        self.pair = nn.Sequential(
            nn.Linear(64, 32), nn.SiLU(), nn.Dropout(0.08), nn.Linear(32, 1)
        )

    def forward(self, x, c, m, r):
        if self.variant == "plain":
            m = torch.zeros_like(m)
            r = torch.zeros_like(r)
        if self.variant == "scores":
            m = torch.zeros_like(m)
        v = torch.cat([c, self.memory(m)], 1)
        h = self.arm(torch.cat([x, v[:, None].expand(-1, 3, -1), r], 2))
        z = self.pair(torch.cat([h, h.amax(1, keepdim=True).expand_as(h)], 2))
        return z.squeeze(-1)


mask = np.arange(800)[None, :] < N[:150, None]


def as_tensor(a):
    return [torch.as_tensor(b) for b in a]


def metrics(p, x):
    y = x[:, -1]
    loss = -np.log(p[np.arange(len(y)), y].clip(1e-10))
    return [
        float(loss[b].mean())
        for b in [y >= 0, x[:, 2] == 0, x[:, 2] > 0, (x[:, 2] > 0) & (x[:, 1] < 3)]
    ]


@torch.no_grad()
def predict(model, args):
    model.eval()
    return torch.cat(
        [model(*a).softmax(1) for a in zip(*[z.split(4096) for z in args])]
    ).numpy()


def run(seed, variant, steps=25):
    torch.manual_seed(seed)
    np.random.seed(seed)
    arrays = as_tensor(
        [
            np.load("a%d.npy" % i)[mask]
            for i in range(4 if variant in ["full", "scores", "plain"] else 6)
        ]
    )
    k = N[:100].sum()
    train = [z[:k] for z in arrays]
    valid = [z[k:] for z in arrays]
    x = X[:150, :800][mask]
    y = torch.tensor(x[:k, -1], dtype=torch.long)
    model = Decide(variant)
    opt = torch.optim.AdamW(model.parameters(), lr=0.004)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps, eta_min=0.0003)
    best = 5.0
    best_epoch = 0
    for ep in range(steps):
        model.train()
        for ii in torch.randperm(k).split(768):
            logits = model(*(a[ii] for a in train))
            loss = F.cross_entropy(logits, y[ii])
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
        sched.step()
        p = predict(model, valid)
        m = metrics(p, x[k:])
        val = m[0] + m[-1] * 0.5
        if val < best:
            best = val
            best_epoch = ep
            torch.save(model.state_dict(), variant + str(seed) + ".pt")
            np.save(variant + str(seed) + "dev.npy", p)
        if ep % 4 == 0 or ep == steps - 1:
            print(variant, seed, ep, best_epoch, np.round(m, 5), flush=True)


if __name__ == "__main__":
    for spec in sys.argv[1:]:
        run(int(spec[-1]), spec[:-1])
