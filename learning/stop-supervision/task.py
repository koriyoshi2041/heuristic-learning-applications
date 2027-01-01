from pathlib import Path
import os, sys, json, time, random, collections
from tokenizers import Tokenizer
import numpy as np

P = Path(__file__).resolve().parent
BASE = Path(os.environ["QWEN_DIR"])
tok = Tokenizer.from_file(str(BASE / "tokenizer.json"))


def enc(s):
    return tok.encode(s, add_special_tokens=False).ids


def word(w):
    a = enc(" " + w)
    assert len(a) == 1, (w, a)
    return a[0]


END = enc("<|im_end|>")[0]
EOS = [END, enc("<|endoftext|>")[0]]


def decode(z):
    return tok.decode(z, skip_special_tokens=False)


names = (P / "names.txt").read_text().split()
other = "Alice Bob Chris David Emma Alex Carl Rose Dave Ron John Jane Nick Kate Tom Mike Sam Max Jack James Steve Rick Tony Amy Anne Mark Lisa Tim Paul Anna Ben Frank Mary Ray Bill Eric Dan Lee Will Jim Peter Harry Joe Matt Ann Grace Luke Scott Adam Lou Fred Brad".split()
names = [w for w in names if len(enc(" " + w)) == len(enc(w)) == 1]
other = [w for w in other if len(enc(" " + w)) == len(enc(w)) == 1]
assert not set(names) & set(other)


def save(f, x):
    Path(f).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n")


def read(f):
    return json.loads(Path(f).read_text())


start = time.time()


def log(*a):
    print(round(time.time() - start, 1), *a, flush=True)


def make(g, a, b, n, held=False):
    pool = other if held else names
    assert a + b <= n
    un = g.sample(pool, n + 3)
    route = [un[: a + 1], un[a + 1 : a + b + 2], un[a + b + 2 :]]
    edges = [(i, j) for path in route for i, j in zip(path, path[1:])]
    g.shuffle(edges)
    prices = sorted(g.sample(range(11 if held else 10, 100, 2), 2))
    starts = [(route[i][0], prices[i]) for i in range(2)]
    g.shuffle(starts)
    return dict(edges=edges, bids=starts)


def prompt(d, r, fmt=0):
    bids = "".join(f" {w} {z}\n" for w, z in d["bids"])
    graph = "".join(f" {a} -> {b}\n" for a, b in d["edges"])
    rule = ["lowest", "highest"][r]
    if fmt == 0:
        s = f"Bids:\n{bids}Links:\n{graph}Follow the {rule} bidder to the end. List names in order."
    if fmt == 1:
        s = f"Links:\n{graph}Bids:\n{bids}Start with the {rule} bid and follow the links. Names only."
    if fmt == 2:
        s = f"Bids:\n{bids}Links:\n{graph}Follow the {rule} bidder to the end. Give only the final name."
    return "<|im_start|>user\n" + s + "<|im_end|>\n<|im_start|>assistant\n"


def follow(d, k):
    f = dict(d["edges"])
    v = [k]
    while v[-1] in f:
        v.append(f[v[-1]])
        assert len(v) <= len(f) + 1
    return v


def question(d, r, fmt=0):
    k = sorted(d["bids"], key=lambda x: x[1])[r][0]
    return dict(p=prompt(d, r, fmt), path=follow(d, k), rule=r)


def target(q):
    return [word(k) for k in q["path"]] + [END]


def trainset(count=512, seed=7913):
    g = random.Random(seed)
    out = []
    for i in range(count):
        a, b = g.sample([1, 2, 3, 4], 2) if i % 4 else [g.randint(1, 3)] * 2
        d = make(g, a, b, 7)
        out.append(question(d, g.randrange(2)))
    return out


def development(n=24):
    g = random.Random(5939)
    return [
        question(make(g, 1 + i % 4, 4 - i % 4, 7), g.randrange(2)) for i in range(n)
    ]


if __name__ == "__main__":
    rows = trainset()
    print(
        len(names), len(other), END, collections.Counter(len(enc(x["p"])) for x in rows)
    )
    print(rows[0])
    print([(i, decode([v])) for i, v in enumerate(enc(rows[0]["p"]))])
