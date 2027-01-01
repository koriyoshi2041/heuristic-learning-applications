from model import *

gs = read("graphs.json")


def jobs(subset):
    prompts = []
    routes = []
    candidates = []
    for item in gs:
        if item["set"] != subset:
            continue
        k = sorted(item["bids"], key=lambda x: x[1])[item["rule"]][0]
        prompts.append(enc(item["prompt"]))
        routes.append(follow(item, k))
        candidates.append(
            sorted({word(name) for pair in item["edges"] for name in pair})
        )
    return prompts, routes, candidates


def measure(net, kind):
    prompts, routes, candidates = jobs(kind)
    n = len(prompts[0])
    L = max(len(r) for r in routes)
    inp = [
        p + [word(x) for x in a] + [END] * (L - len(a)) for p, a in zip(prompts, routes)
    ]
    records = []
    for i in range(0, len(inp), 8):
        x = mx.array(inp[i : i + 8])
        h = net.model(x)[:, n:]
        z = net.model.embed_tokens.as_linear(h).astype(mx.float32)
        stops = mx.max(z[:, :, EOS], axis=-1)
        z[:, :, EOS] = -1e9
        best = mx.argmax(z, axis=-1)
        gap = stops - mx.max(z, axis=-1)
        ids = mx.array(candidates[i : i + 8])[:, None, :]
        picked = mx.argmax(mx.take_along_axis(z, ids, axis=-1), axis=-1, keepdims=True)
        narrow = mx.take_along_axis(ids, picked, axis=-1).squeeze(-1)
        mx.eval(gap, best, narrow)
        for path, margin, choice, restricted in zip(
            routes[i : i + 8], gap.tolist(), best.tolist(), narrow.tolist()
        ):
            right = [k == word(w) for k, w in zip(choice, path[1:])]
            margin = margin[: len(path)]
            names = [k == word(w) for k, w in zip(restricted, path[1:])]
            records.append(
                dict(
                    names=names,
                    restricted=restricted[: len(path)],
                    path=path,
                    non_eos=choice[: len(path)],
                    correct=right,
                    margin=margin,
                    ok=all(right),
                    lower=max(margin[:-1]),
                    upper=margin[-1],
                )
            )
    return records


for tag in ["atomic", "halt", "zero"]:
    m = load_base()
    merge(m, tag)
    rows = []
    for name in ("long", "uniform8", "fresh"):
        rows += measure(m, name)
    save("oracle-" + tag + ".json", rows)
    del m
