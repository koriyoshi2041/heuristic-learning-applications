"""Optional MLX rerun. Point QWEN_DIR to an unquantized local Qwen2.5-0.5B-Instruct checkpoint."""

from fit import *
import fit as trainer
from minimal import atomset
import model as ev
import re

tag = sys.argv[1]
assert tag in (
    "atomic",
    "grown",
    "halt",
    "mix",
    "eosgrad",
    "zero",
    "shuffled",
    "hazard",
)
if tag == "atomic":
    trainer.fit(engine.load(), atomset(2371, 256, False), "path", "atomic", epochs=2)
    sys.exit()
rows = read("accepted.json")


def graph(r):
    return {word(a): word(b) for a, b in re.findall(r"(\w+) -> (\w+)", r["p"])}


if tag in ("zero", "hazard", "shuffled"):
    for i, row in enumerate(rows):
        s = row["seq"]
        d = graph(row)
        starts = [word(a) for a in re.findall(r"(\w+) \d+", row["p"])]
        r = random.Random(17433 + i)
        z = [r.choice(starts)]
        for _ in s[1:-2]:
            pool = [
                j
                for j in sorted(set(d) & set(d.values()))
                if j != d[z[-1]] and j != z[-1]
            ]
            z.append(r.choice(pool))
        z.append(
            r.choice(
                [
                    j
                    for j in sorted(set(d.values()) - set(d))
                    if j != d[z[-1]] and j != s[-2]
                ]
            )
        )
        rows[i] = dict(p=row["p"], seq=z + [s[-1]])
    assert rows == read("zero-train.json")
if tag == "mix":
    r = random.Random(872357)
    for row in rows:
        s = row["seq"]
        d = graph(row)
        replace = {}
        for t in s[1:-2]:
            pool = [
                j
                for j in sorted(set(d.keys()) | set(d.values()))
                if (t in d) == (j in d)
                and (t in d.values()) == (j in d.values())
                and j != t
            ]
            if t not in replace:
                replace[t] = r.choice(pool) if pool else t
        if len(s) > 2:
            row["seq"] = s[:1] + [replace[t] for t in s[1:-2]] + s[-2:]
rng = random.Random(913)
buf = []
while len(buf) < 512:
    buf += rng.sample(rows, len(rows))
train = buf[:512]
if tag in ("shuffled", "hazard"):
    L = max(len(r["seq"]) for r in train)
    flags = np.zeros((len(train), L), "f")
    prng = np.random.default_rng(632191)
    for t in range(L):
        valid = [i for i, r in enumerate(train) if t < len(r["seq"])]
        bits = np.array([int(t + 1 == len(train[i]["seq"])) for i in valid], dtype="f")
        flags[valid, t] = bits.mean() if tag == "hazard" else prng.permutation(bits)
    assert np.allclose(flags, read("labels.json")[tag])
    trainer.flags = flags
trainer.development = lambda: atomset(8512, 24, False)
trainer.variant = tag
trainer.fit(
    engine.load(),
    train,
    "path" if tag == "grown" else "stop_binary",
    tag,
    epochs=1,
    bs=8,
    warm="atomic.npz",
    lr=0.00075,
)
m = ev.load_base()
ev.merge(m, tag)
out = []
for seq in ev.generate(
    m, [enc(q["prompt"]) for q in read("graphs.json")], max_steps=32
):
    stop = bool(seq and seq[-1] in EOS)
    out.append(dict(seq=seq, text=decode(seq[:-1] if stop else seq).strip(), stop=stop))
save(tag + "-prediction.json", out)
