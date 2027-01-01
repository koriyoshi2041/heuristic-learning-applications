from raw import *
import sys

sys.path.insert(0, "..")
import os

P = Path.cwd()
sys.path.insert(0, str(P.parent))
os.chdir(P.parent)
from later import allfeats

os.chdir(P)


def init():
    test, ids = collect(DIR / "dubois_2022_valuefree.jsonl")
    allx = np.load("../full.npy")
    occupied = set(k.tobytes() for k in test)
    assert len(occupied) == len(ids)
    loc = []
    dups = []
    for i, a in enumerate(allx):
        if a.tobytes() in occupied:
            dups.append(i)
        else:
            loc.append(i)
            occupied.add(a.tobytes())
    train = allx[loc]
    assert len(train) == 582
    print(len(train), len(test), len(occupied))
    perm = np.random.default_rng(831).permutation(len(train))
    train = train[perm]
    np.save("train.npy", train)
    np.save("test.npy", test)
    np.savetxt("train-source.csv", np.array(loc)[perm] + 1, fmt="%d")
    (Path("test-ids.txt")).write_text("\n".join(ids))
    return train, test


if __name__ == "__main__":
    tr, te = init()
    raw, keys = collect(DIR / "dubois_2022_valuefree_train.jsonl")
    assert collections.Counter(
        r.tobytes() for r in np.concatenate([raw, te])
    ) == collections.Counter(r.tobytes() for r in np.load("../full.npy"))
    print("matched training", len(raw), "test", len(te))
    print("cross", sum(q.tobytes() in {a.tobytes() for a in te} for q in raw))
    parts = []
    for z in np.array_split(tr, 12):
        parts.append(allfeats(z))
    for j in range(8):
        np.save("feature%d.npy" % j, np.concatenate([p[j] for p in parts]))
