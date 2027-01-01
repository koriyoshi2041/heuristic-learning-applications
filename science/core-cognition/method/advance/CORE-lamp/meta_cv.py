from meta import *
from linear import nll


def model(d, train, valid, seed, mode):
    weights = once(d, train, valid, seed, 15, mode, 24, 0.995)
    return np.mean([a[3] for a in weights if a[0] >= 5], axis=0)


if __name__ == "__main__":
    mats = matrices(load())
    fold = np.array_split(np.random.default_rng(2027).permutation(85), 4)
    for stage, data in enumerate(mats):
        d = tensor(data)
        vals = {}
        for mode in ["bank", "aux", "adapt"]:
            p = np.zeros(data[-1].shape)
            for i, idx in enumerate(fold):
                p[idx] = model(d, np.setdiff1d(np.arange(85), idx), idx, 7, mode)
            vals[mode] = p
            print("stage", stage, "mode", mode, nll(p, *data[-2:]), flush=True)
            np.savez(f"meta_cv{stage}.npz", **vals)
