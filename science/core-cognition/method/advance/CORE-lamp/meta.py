from features import *
import torch, sys, time
from torch import nn
import torch.nn.functional as F

torch.set_num_threads(1)


def tensor(data):
    return tuple(torch.tensor(z, dtype=torch.float32) for z in data)


class Meta(nn.Module):
    def __init__(self, dim, nh, experts=24, decay=0.99, variant="bank"):
        super().__init__()
        self.variant = variant
        self.eta = nn.Parameter(torch.zeros(1))
        self.global_coef = nn.Parameter(torch.zeros(dim, 1))
        self.w = nn.Parameter(torch.randn(dim, experts) * 0.09)
        self.prior = nn.Parameter(torch.randn(2, experts) * 0.06)
        self.adjust = nn.Parameter(torch.zeros(dim, 1))
        self.aux = nn.Sequential(nn.Linear(nh, 10), nn.SiLU(), nn.Linear(10, 1))
        self.linear = nn.Linear(dim, 12, bias=False)
        self.shrink = nn.Parameter(torch.zeros(12))
        step = torch.arange(150)
        delta = step[:, None] - step[None, :] - 1
        kernel = lambda x: (x ** delta.clamp(min=0)) * (delta >= 0)
        self.post = kernel(decay)
        self.prev = kernel(0.977)
        self.memory = nn.Linear(dim, 10, bias=False)

    def forward(self, x, h, y, valid):
        w = self.w + self.global_coef
        linear = x @ w + (x @ self.adjust) * (h[:, :, :1] - 0.5)
        temp = self.aux(h).clamp(-2, 1) if self.variant != "bank" else 0.0
        if self.variant in ["adapt", "fast"]:
            # Adapt in each person's feature space after each choice.
            a = self.memory(x)
            e = (y.unsqueeze(-1) - linear.detach().sigmoid()) * valid.unsqueeze(-1)
            corr = (a @ a.transpose(1, 2)) * self.prev
            corr = corr / torch.sqrt(corr.square().sum(-1, keepdim=True) + 30)
            linear = linear + (corr @ e) * self.eta
        if self.variant != "bank":
            a = self.linear(x)
            linear = linear + (a.tanh() * self.shrink).sum(-1, keepdim=True)
            linear = linear * torch.exp(temp)
        pred = 0.006 + 0.988 * linear.sigmoid()
        cost = -(
            y.unsqueeze(-1) * pred.log() + (1 - y.unsqueeze(-1)) * torch.log1p(-pred)
        ) * valid.unsqueeze(-1)
        log_prior = self.prior[h[:, 0, 0].long()]
        weights = (log_prior[:, None, :] - self.post @ cost).softmax(-1)
        return (weights * pred).sum(-1)


def score(p, y, v):
    return (F.binary_cross_entropy(p, y, reduction="none") * v).sum() / v.sum()


def select(data, indices):
    return tuple(a[indices] for a in data)


def once(data, train, valid, seed, ep, variant="bank", experts=20, decay=0.995):
    torch.manual_seed(seed)
    d = select(data, train)
    dv = select(data, valid)
    m = Meta(data[0].shape[-1], data[1].shape[-1], experts, decay, variant)
    opt = torch.optim.AdamW(m.parameters(), lr=0.055, weight_decay=0.05)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, ep, eta_min=0.004)
    pred = []
    for epoch in range(1, ep + 1):
        opt.zero_grad()
        p = m(*d)
        loss = score(p, *d[-2:]) + 0.00025 * (
            m.w.square().mean() + m.adjust.square().mean()
        )
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 0.35)
        opt.step()
        sched.step()
        if epoch in [5, 10, 15, 20, 30, 45, 60, 80, 100, ep]:
            with torch.no_grad():
                pp = m(*dv)
                pred.append(
                    (
                        epoch,
                        float(loss.detach()),
                        float(score(pp, *dv[-2:])),
                        pp.numpy(),
                    )
                )
    return pred


if __name__ == "__main__":
    mats = [tensor(t) for t in matrices(load())]
    order = np.random.default_rng(2027).permutation(85)
    for variant in sys.argv[1:]:
        for st, d in enumerate(mats):
            tic = time.time()
            p = once(d, order[:62], order[62:], 7, 80, variant)
            print(
                variant,
                st,
                round(time.time() - tic, 1),
                [(a, round(b, 4), round(c, 4)) for a, b, c, _ in p],
                flush=True,
            )
