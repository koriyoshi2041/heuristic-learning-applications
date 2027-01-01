from pathlib import Path
import sys, json, numpy as np

sys.path.insert(0, "../apple")
from context import parse

f = Path("../src/generalization/dubois2022value/prompts.jsonl")
if __name__ == "__main__":
    old = np.load("../apple/raw.npy", mmap_mode="r")
    counts = np.loadtxt("../apple/counts.csv", delimiter=",", dtype=int)[:, 3]
    end = 0
    v = []
    for line, n in zip(f.open(), counts):
        x = np.asarray(parse(json.loads(line)["text"], 1400), dtype="i2")
        assert np.array_equal(old[end : end + n], x[:n])
        v.append(x)
        end += n
    np.save("full.npy", np.stack(v))
