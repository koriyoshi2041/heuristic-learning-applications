from challenge import *


def carpet(text, ablate=""):
    keys = re.search(
        "Magic carpet (.) generally flies to Pink Mountain, and magic carpet (.) generally flies to Blue Mountain",
        text,
    ).groups()
    pink, blue, red, green = re.search(
        "Pink Mountain has genies (.) and (.), and Blue Mountain has genies (.) and (.)",
        text,
    ).groups()
    lamps = ((pink, blue), (red, green))
    import itertools

    rate, weight, sticky, model, side = np.array(
        list(
            itertools.product(
                [0.15, 0.45, 0.85],
                [1.0, 3.0, 6.0, 10.0],
                [-0.5, 0.5, 1.5, 3.0, 5.0],
                [0, 0.5, 1.0],
                [-0.5, 0, 1.0],
            )
        )
    ).T
    if ablate == "no_reward":
        weight *= 0
    if ablate == "no_repeat":
        sticky *= 0
    if ablate == "no_model":
        model *= 0
    size = len(rate)
    q = np.full((3, 2, size), 0.5)
    previous = [None] * 3
    rows = [[], []]
    idx = []

    def observe(group, left, a):
        dv = q[group, 1] - q[group, 0]
        if group == 0:
            dv = (1 - model) * dv + model * (q[2].max(0) - q[1].max(0))
        rep = 0 if previous[group] is None else previous[group] * 2 - 1
        z = weight * dv + sticky * rep + side * (2 * left - 1)
        p = 0.025 + 0.95 / (1 + np.exp(-z))
        rows[group != 0].append((np.stack([1 - p, p], 1), a))
        idx.append(int(group != 0))
        previous[group] = a

    for line in text.splitlines():
        if not line.startswith("You are presented"):
            continue
        ans = re.findall("<<(.)>>", line)
        if not ans:
            continue
        a = keys.index(ans[0])
        observe(0, keys.index(re.search("magic carpets (.) and", line)[1]), a)
        if len(ans) < 2:
            continue
        state = int("end up on Blue" in line)
        b = lamps[state].index(ans[1])
        observe(
            1 + state, lamps[state].index(re.search("You see lamp (.) and", line)[1]), b
        )
        reward = float(re.search("receive (.) coins", line)[1])
        q[0, a] += rate * (reward - q[0, a])
        q[1 + state, b] += rate * (reward - q[1 + state, b])
    parts = [iter(replay(seq)) for seq in rows]
    return np.array([next(parts[i]) for i in idx])


def feherdata():
    return [
        json.loads(x)["text"]
        for x in (SRC / "feher2020humans" / "prompts.jsonl").open()
    ]


if __name__ == "__main__":
    rows = feherdata()[:4]
    y = np.concatenate([carpet(t) for t in rows])
    r = refs("main")["feher2020humans"][: len(y)]
    print(len(y), y.mean(), r.mean())
