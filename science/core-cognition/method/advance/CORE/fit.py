from setup import *
from refine import Review
from train import predict
import time, torch
from torch.nn import functional as F

torch.set_num_threads(2)


def model(spec):
    return Review(spec[:-1])


def learn(spec, features, x, device="cpu", epochs=17, batch=3072):
    print(spec, device, flush=True)
    seed = int(spec[-1])
    torch.manual_seed(seed)
    net = model(spec).to(device)
    opt = torch.optim.AdamW(net.parameters(), lr=0.0035, weight_decay=0.02)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs, eta_min=0.00025)
    k = (len(x) - 50) * 1400
    y = torch.tensor(x[:, :, -1].reshape(-1), dtype=torch.long, device=device)
    feats = [torch.from_numpy(z.reshape(-1, *z.shape[2:])).to(device) for z in features]
    best = 10
    start = time.time()
    for ep in range(epochs):
        net.train()
        for ix in torch.randperm(k).to(device).split(batch):
            logits = net(*(z.index_select(0, ix) for z in feats))
            cost = F.cross_entropy(logits, y.index_select(0, ix))
            opt.zero_grad(set_to_none=True)
            cost.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step()
        sched.step()
        net.eval()
        with torch.no_grad():
            preds = torch.cat(
                [net(*(z[i : i + 4096] for z in feats)) for i in range(k, len(y), 4096)]
            )
            val = F.cross_entropy(preds, y[k:]).item()
            if val < best:
                torch.save(
                    {k: v.to("cpu") for k, v in net.state_dict().items()}, spec + ".pt"
                )
                np.save(spec + "_valid.npy", preds.softmax(1).cpu().numpy())
                best = val
        print(
            spec,
            ep,
            round(val, 7),
            round(best, 7),
            round(time.time() - start, 1),
            flush=True,
        )


if __name__ == "__main__":
    d = sys.argv[1]
    x = np.load("train.npy")
    arr = [np.load("feature%d.npy" % i) for i in range(8)]
    for s in sys.argv[2:]:
        learn(s, arr, x, d)
