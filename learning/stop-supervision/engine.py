from pathlib import Path
import os, sys, json, time, csv, math, itertools, random
import numpy as np
from tokenizers import Tokenizer
import mlx.core as mx

P = Path(__file__).resolve().parent
PATH = Path(os.environ["QWEN_DIR"])
if os.getenv("QWEN_DIR"):
    PATH = Path(os.environ["QWEN_DIR"])
config = json.loads((PATH / "config.json").read_text())
tok = Tokenizer.from_file(str(PATH / "tokenizer.json"))


def tokens(s):
    return tok.encode(s, add_special_tokens=False).ids


def one(s):
    t = tokens(" " + s)
    assert len(t) == 1, (s, t)
    return t[0]


H = config["num_attention_heads"]
L = config["num_hidden_layers"]
KV = config["num_key_value_heads"]
D = config["hidden_size"]
d = D // H
eps = config["rms_norm_eps"]


def save(f, rows):
    with open(P / f, "w") as t:
        w = csv.DictWriter(t, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def load():
    W = mx.load(str(PATH / "model.safetensors"))
    W = {k.replace("model.", "").replace("layers.", ""): v for k, v in W.items()}
    mx.eval(W)
    return W


def batch(ss):
    tt = [tokens(s) for s in ss]
    lens = np.array([len(t) for t in tt])
    m = int(lens.max())
    ids = np.zeros((len(tt), m), np.int32)
    for i, t in enumerate(tt):
        ids[i, : len(t)] = t
    return mx.array(ids), mx.array(lens.astype(np.int32) - 1)


def final(x, pos):
    return x[mx.arange(pos.shape[0]), pos]


def run(w, ids, pos, stop=L, record=None, edit=None, start=0, src=None, add=None):
    x = w["embed_tokens.weight"][ids] if src is None else src
    B, N, _ = x.shape
    for i in range(start, stop):

        def a(k):
            return w[str(i) + "." + k]

        def proj(y, k):
            return y @ a(k + ".weight").T

        def norm(y, k):
            return mx.fast.rms_norm(y, a(k + ".weight"), eps)

        r = norm(x, "input_layernorm")

        def at(k, hd):
            name = "self_attn." + k + "_proj"
            t = (
                (proj(r, name) + a(name + ".bias"))
                .reshape(B, N, hd, d)
                .transpose(0, 2, 1, 3)
            )
            if k == "v":
                return t
            return mx.fast.rope(
                t,
                d,
                traditional=False,
                base=float(config["rope_theta"]),
                scale=1.0,
                offset=0,
            )

        q, k, v = at("q", H), at("k", KV), at("v", KV)
        u = (
            mx.fast.scaled_dot_product_attention(q, k, v, scale=d**-0.5, mask="causal")
            .transpose(0, 2, 1, 3)
            .reshape(B, N, D)
        )
        if record is not None:
            record.append([final(x, pos), final(r, pos), final(u, pos)])
        if edit is not None:
            u = edit(i, u, pos)
        x = x + proj(u, "self_attn.o_proj")
        if add is not None:
            x = add(i, x, pos)
        z = norm(x, "post_attention_layernorm")
        g = proj(z, "mlp.gate_proj")
        x = x + proj((g * mx.sigmoid(g)) * proj(z, "mlp.up_proj"), "mlp.down_proj")
    return x


def scores(w, x, pos, ids, full=True):
    out = mx.fast.rms_norm(final(x, pos), w["norm.weight"], eps)
    cand = mx.sum(
        w["embed_tokens.weight"][mx.array(ids)].astype(mx.float32)
        * out[:, None].astype(mx.float32),
        axis=-1,
    )
    top = (
        mx.argmax(out @ w["embed_tokens.weight"].T, axis=-1)
        if full
        else mx.zeros_like(pos)
    )
    return cand, top
