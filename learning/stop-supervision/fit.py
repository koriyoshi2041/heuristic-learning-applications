from task import *

os.environ["BASE"] = "qwen05"
import engine
import mlx.core as mx, mlx.nn as nn, mlx.optimizers as optim

mx.set_cache_limit(360_000_000)
layers = (8, 10, 12, 14, 16, 18, 20, 22, 23)
keys = [f"{l}.self_attn.{c}_proj.weight" for l in layers for c in "qkvo"]


def initialize(w, r=8):
    rng = np.random.default_rng(6741)
    state = {}
    for key in keys:
        m, n = w[key].shape
        state[key] = [
            mx.array(rng.normal(0, n**-0.5, (r, n)).astype("f")),
            mx.zeros((m, r)),
        ]
    return state


def dump(fn, p):
    a = {
        k + "_" + str(i): np.asarray(v)
        for k, pair in p.items()
        for i, v in enumerate(pair)
    }
    np.savez(fn, **a)


def params(fn):
    d = np.load(fn)
    return {k: [mx.array(d[k + "_" + str(i)]) for i in range(2)] for k in keys}


def merged(w, p):
    a = w.copy()
    for key, (A, B) in p.items():
        a[key] = (w[key].astype(mx.float32) + B @ A).astype(w[key].dtype)
    return a


def prepare(rows, w, mode):
    lines = [enc(r["p"]) for r in rows]
    assert len(set(map(len, lines))) == 1
    n = len(lines[0])
    out = []
    for q in rows:
        z = q.get("seq") or target(q)
        if mode == "final":
            z = z[-2:]
        out.append(z)
    L = max(map(len, out))
    inp = mx.array([s + y[:-1] + [END] * (L - len(y)) for s, y in zip(lines, out)])
    Y = mx.array([y + [0] * (L - len(y)) for y in out])
    pieces = []
    for j in range(0, len(lines), 16):
        h = engine.run(w, inp[j : j + 16], None, stop=layers[0])
        mx.eval(h)
        pieces.append(h)
    H = mx.concatenate(pieces)
    mx.eval(H, Y)
    return H, Y, n


variant = None


def fit(w, rows, mode, tag, epochs=3, bs=8, warm=None, lr=0.0018):
    tr = prepare(rows, w, mode)
    if variant in ("hazard", "shuffled"):
        tr = tr[0], mx.where(tr[1] == 0, mx.array(-1.0), mx.array(flags)), tr[2]
    val = prepare(development(), w, mode)
    log("prepared", tr[0].shape, tag)
    p = initialize(w) if warm is None else params(warm)
    log("params", sum(A.size + B.size for A, B in p.values()))
    opt = optim.Adam(learning_rate=lr, betas=[0.9, 0.98])

    def loss(p, h, y, n):
        a = merged(w, p)
        x = engine.run(a, None, None, start=layers[0], src=h)[:, n - 1 :]
        o = mx.fast.rms_norm(x, a["norm.weight"], engine.eps)
        z = (o @ a["embed_tokens.weight"].T).astype(mx.float32)
        mask = y != 0
        if mode == "stop_binary":
            if variant == "eosgrad":
                z = mx.where(
                    (mx.arange(z.shape[-1]) == EOS[0])
                    | (mx.arange(z.shape[-1]) == EOS[1]),
                    z,
                    mx.stop_gradient(z),
                )
            finish = mx.logsumexp(z[:, :, EOS], axis=-1)
            any_token = mx.logsumexp(z, axis=-1)
            next_z = mx.where(
                (mx.arange(z.shape[-1]) == EOS[0]) | (mx.arange(z.shape[-1]) == EOS[1]),
                mx.array(-1.0e9),
                z,
            )
            continuation = mx.logsumexp(next_z, axis=-1)
            if y.dtype == mx.float32:
                v = any_token - (y * finish + (1.0 - y) * continuation)
                mask = y >= 0
            else:
                v = any_token - mx.where(
                    (y == EOS[0]) | (y == EOS[1]), finish, continuation
                )
        else:
            v = nn.losses.cross_entropy(z, y, reduction="none")
        right = mx.argmax(z, -1) == y
        stats = mx.stack(
            [
                mx.sum(right * test) / mx.maximum(mx.sum(test), 1)
                for test in [
                    mask,
                    mx.broadcast_to(mx.arange(y.shape[1])[None, :] == 0, y.shape),
                    mask & (y != END) & (mx.arange(y.shape[1])[None, :] > 0),
                    y == END,
                ]
            ]
        )
        return mx.sum(v * mask) / mx.sum(mask), stats

    def check(t):
        h, y, n = val
        scores = []
        for i in range(0, len(y), 8):
            v, stat = loss(p, h[i : i + 8], y[i : i + 8], n)
            mx.eval(v, stat)
            scores.append([v.item()] + stat.tolist())
        log(tag, "dev", t, np.round(np.mean(scores, 0), 4).tolist())
        dump(tag + "_" + str(t) + ".npz", p)

    def obj(par, h, y):
        return loss(par, h, y, tr[2])

    grad = mx.value_and_grad(obj)
    rng = np.random.default_rng(313)
    step = 0
    for ep in range(epochs):
        h, y, n = tr
        order = rng.permutation(len(rows))
        opt.learning_rate = lr * (0.6 if ep == epochs - 1 and epochs > 1 else 1.0)
        for j in range(0, len(rows) - bs + 1, bs):
            step += 1
            ix = mx.array(order[j : j + bs])
            (v, st), g = grad(p, h[ix], y[ix])
            g, gn = optim.clip_grad_norm(g, 1.0)
            p = opt.apply_gradients(g, p)
            mx.eval(p, opt.state, v, st, gn)
            if step % 8 == 0 or step == 1:
                log(
                    tag,
                    step,
                    round(v.item(), 4),
                    np.round(st.tolist(), 3).tolist(),
                    round(gn.item(), 2),
                )
            if step % 64 == 0 or step == 24:
                check(step)
        dump(tag + ".npz", p)
    log("complete", tag)


if __name__ == "__main__":
    w = engine.load()
    log("loaded")
    mode = sys.argv[1] if len(sys.argv) > 1 else "path"
    fit(w, trainset(), mode, mode)
