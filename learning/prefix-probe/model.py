from task import *
import mlx.core as mx, mlx_lm
from mlx_lm.models.cache import make_prompt_cache

mx.set_cache_limit(360_000_000)


def load_base():
    model, _ = mlx_lm.load(str(BASE))
    model.eval()
    return model


def compile_deltas(tag, base=None, allowed=None, sign=1.0):
    z = np.load(tag + ".npz")
    return {
        k[:-2]: mx.array(z[k[:-2] + "_1"]) @ mx.array(z[k])
        for k in z.files
        if k.endswith("_0") and (allowed is None or allowed(k[:-2]))
    }


def merge(model, tag="path", allowed=None):
    if tag == "base":
        return {}
    zs = compile_deltas(tag, allowed=allowed)
    patch = {}
    for k, v in zs.items():
        i, _, proj, _ = k.split(".")
        w = getattr(model.model.layers[int(i)].self_attn, proj).weight
        patch["model.layers." + k] = (w.astype(mx.float32) + v).astype(w.dtype)
    mx.eval(patch)
    model.load_weights(list(patch.items()), strict=False)
    return patch


def generate(m, inputs, max_steps=16, bs=24, temperature=0.0):
    buckets = collections.defaultdict(list)
    for i, q in enumerate(inputs):
        buckets[len(q)].append(i)
    out = [[] for x in inputs]
    for indices in buckets.values():
        for j in range(0, len(indices), bs):
            ids = indices[j : j + bs]
            x = mx.array([inputs[i] for i in ids])
            active = set(ids)
            cache = make_prompt_cache(m)
            for _ in range(max_steps):
                h = m.model(x, cache=cache)[:, -1]
                logits = m.model.embed_tokens.as_linear(h)
                token = (
                    mx.argmax(logits, -1)
                    if not temperature
                    else mx.random.categorical(logits.astype(mx.float32) / temperature)
                )
                x = token[:, None]
                for i, k in zip(ids, token.tolist()):
                    if i in active:
                        out[i].append(k)
                        if k in EOS:
                            active.remove(i)
                if not active:
                    break
            del cache
    return out
