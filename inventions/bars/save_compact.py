from pathlib import Path
import numpy as np


def pack(x):
    return {
        k: v
        for k, v in dict(x).items()
        if k.endswith(("_x0", "_angles", "_A", "_node_types")) or k == "letters"
    }


np.savez("compact.npz", **pack(np.load("work/tiny0.npz")))
np.savez("smallest.npz", **pack(np.load("work/tiny2.npz")))
files = [
    "k1",
    "push0",
    "push1",
    "push2",
    "push3",
    "finalK0",
    "finalK1",
    *[f"small{i}" for i in range(4)],
    *[f"tiny{i}" for i in range(3)],
]
out = {}
for name in files:
    with np.load("work/" + name + ".npz") as r:
        for key in ("K_x0", "K_angles"):
            out[name + "_" + key] = r[key]
np.savez("k_trace.npz", **out)
