"""Reimplement the public PNAM architecture with batched independent basis networks."""

import torch
from torch import nn
from torch.nn import functional as F
from time import perf_counter
import math, sys
from exact_pnam import source_splits, partition
import pandas as pd
import numpy as np

torch.set_num_threads(1)


class Additive(nn.Module):
    def __init__(self, m=64):
        super().__init__()
        self.proj = nn.Linear(17, m, bias=False)
        basis = [
            [nn.Linear(1, 64), nn.Linear(64, 32), nn.Linear(32, 14, bias=False)]
            for _ in range(m)
        ]
        stack = lambda i, k: nn.Parameter(
            torch.stack([getattr(b[i], k) for b in basis])
        )
        self.layers = nn.ParameterList(
            [
                stack(i, k)
                for i, k in [
                    (0, "weight"),
                    (0, "bias"),
                    (1, "weight"),
                    (1, "bias"),
                    (2, "weight"),
                ]
            ]
        )
        self.weight = nn.Parameter(torch.empty(14, m))
        self.bias = nn.Parameter(torch.empty(14))
        nn.init.kaiming_uniform_(self.weight, a=math.sqrt(5))
        nn.init.uniform_(self.bias, -1 / math.sqrt(m), 1 / math.sqrt(m))

    def forward(self, x):
        a, b, c, d, e = self.layers
        z = self.proj(x).T.unsqueeze(-1)
        h = F.silu(z * a.transpose(1, 2) + b[:, None, :])
        h = F.silu(torch.bmm(h, c.transpose(1, 2)) + d[:, None, :])
        contrib = torch.bmm(h, e.transpose(1, 2)) * self.weight.T[:, None, :]
        return contrib.sum(0) + self.bias, contrib

    def penalty(self, contrib):
        T = self.proj.weight
        n = contrib.shape[1]
        m = len(T)
        U, _, Vh = torch.linalg.svd(T)
        rot = lambda A: torch.sqrt(torch.clamp(2 * (len(A) - A.trace()), min=0) + 1e-12)
        return 0.01 * (
            (rot(U) + rot(Vh) + T.abs().sum() + self.weight.abs().sum()) / m
            + (contrib.norm() + torch.sqrt(sum(t.square().sum() for t in self.layers)))
            / n
        )


def run(tag, seed):
    if tag == "pnam":
        _, a, b, c = next(source_splits())
    else:
        a, b, c = partition(tag, seed)
    tic = perf_counter()
    tr = a.drop(columns="signature").values
    mu = tr.mean(0)
    sd = tr.std(0)
    sd[sd == 0] = 1

    def tensor(d):
        return torch.tensor(
            (d.drop(columns="signature").values - mu) / sd, dtype=torch.float32
        )

    x = tensor(a)
    xt = tensor(c)
    y = torch.tensor((a.signature.values + 12) // 2, dtype=torch.long)
    torch.manual_seed(42)
    net = Additive(64)
    opt = torch.optim.Adam(net.parameters(), lr=0.001)
    sched = torch.optim.lr_scheduler.StepLR(opt, 1, gamma=0.995)
    torch.manual_seed(42)
    for epoch in range(50):
        net.train()
        for j in torch.randperm(len(x)).split(256):
            opt.zero_grad(set_to_none=True)
            pred, contrib = net(x[j])
            loss = F.cross_entropy(pred, y[j]) + net.penalty(contrib)
            loss.backward()
            opt.step()
        sched.step()
        if (epoch + 1) % 5 == 0 or epoch == 0:
            print(
                tag,
                seed,
                epoch + 1,
                "time",
                round(perf_counter() - tic, 1),
                "last loss",
                loss.item(),
                flush=True,
            )
    net.eval()
    with torch.no_grad():
        p = (
            np.concatenate([net(block)[0].argmax(1).numpy() for block in xt.split(256)])
            * 2
            - 12
        )
    pd.DataFrame(dict(target=c.signature.values, prediction=p), index=c.index).to_csv(
        f"local64_{tag}_{seed}.csv"
    )
    print(
        tag, seed, "n", len(c), "accuracy", np.mean(p == c.signature.values), flush=True
    )


if __name__ == "__main__":
    for job in sys.argv[1:]:
        tag, seed = job.split(":")
        run(tag, int(seed))
