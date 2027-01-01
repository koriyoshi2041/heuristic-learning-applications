"""Cawl's synthetic list learner and curriculum generator.
The task generator is separate from the learner. The latter sees input and output examples.
"""

import itertools, collections, random, json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def singletons(x):
    c = Counter(x)
    return tuple(i for i in x if c[i] == 1)


OPS = {
    "reverse": lambda x: x[::-1],
    "sort": lambda x: tuple(sorted(x)),
    "distinct": lambda x: tuple(dict.fromkeys(x)),
    "drop_first": lambda x: x[1:],
    "drop_last": lambda x: x[:-1],
    "odd_positions": lambda x: x[::2],
    "even_positions": lambda x: x[1::2],
    "rotate_left": lambda x: x[1:] + x[:1],
    "rotate_right": lambda x: x[-1:] + x[:-1],
    "double_each": lambda x: tuple(itertools.chain.from_iterable((a, a) for a in x)),
    "repeat": lambda x: x + x,
    "even_values": lambda x: tuple(t for t in x if t % 2 == 0),
    "odd_values": lambda x: tuple(t for t in x if t % 2),
    "singletons": singletons,
    "increment": lambda x: tuple(a + 1 for a in x),
    "decrement": lambda x: tuple(a - 1 for a in x),
    "times_two": lambda x: tuple(a * 2 for a in x),
    "prefix_sums": lambda x: tuple(itertools.accumulate(x)),
    "gaps": lambda x: tuple(abs(a - b) for a, b in zip(x, x[1:])),
    "first": lambda x: x[:1],
    "last": lambda x: x[-1:],
    "length": lambda x: (len(x),),
    "sum": lambda x: (sum(x),),
    "append_first": lambda x: x + x[:1],
    "prepend_last": lambda x: x[-1:] + x,
    "first_half": lambda x: x[: len(x) // 2],
    "second_half": lambda x: x[len(x) // 2 :],
}


def apply(code, x):
    for op in code:
        x = OPS[op](x)
    return x


BASE = tuple(
    (x,)
    for x in (
        "reverse",
        "sort",
        "rotate_left",
        "rotate_right",
        "increment",
        "decrement",
        "times_two",
        "prefix_sums",
        "gaps",
        "append_first",
        "prepend_last",
        "distinct",
        "drop_first",
        "drop_last",
    )
)


def xs(r, n):
    result = set()
    while len(result) < n:
        result.add(tuple(r.choices(range(11), k=r.randint(6, 14))))
    result = sorted(result)
    r.shuffle(result)
    return result


def behavior(p, inputs):
    return tuple(apply(p, x) for x in inputs)


def draw(seed, levels=5):
    r = random.Random(seed)
    vals = xs(r, 12 + 8 + 24)
    train, pool, hidden = vals[:12], vals[12:20], vals[20:]
    seen = {behavior(p, hidden) for p in BASE + ((),)}
    previous = BASE
    book = []
    codes = []
    for stage in range(1, levels + 1):
        candidates = list(itertools.permutations(previous, 2))
        r.shuffle(candidates)
        groups = []
        chosen = []
        for a, b in candidates:
            p = a + b
            stamp = behavior(p, hidden)
            if stamp in seen or len(set(stamp)) < 20 or min(map(len, stamp)) < 3:
                continue
            # Reject candidate aliases of a single parent or a one-atom deletion.
            if any(
                behavior(p[:j] + p[j + 1 :], hidden) == stamp for j in range(len(p))
            ):
                continue
            variants = [p + t for t in BASE] + [t + p for t in BASE]
            r.shuffle(variants)
            acceptable = []
            pending = {stamp}
            for q in variants:
                y = behavior(q, hidden)
                if y not in seen and y not in pending and len(set(y)) >= 16:
                    pending.add(y)
                    acceptable.append(q)
                    if len(acceptable) == 12:
                        break
            if len(acceptable) < 12:
                continue
            seen.update(pending)
            chosen.append(p)
            groups.append(acceptable)
            if len(chosen) == 4:
                break
        if len(chosen) < 4:
            return None
        past = [q for g in groups for q in g[:6]]
        tests = [q for g in groups for q in g[6:]]
        r.shuffle(past)
        r.shuffle(tests)
        book.append((past, tests))
        codes.append(chosen)
        previous = chosen
    return book, codes, train, pool, hidden


def school(seed):
    rng = random.Random(seed)
    for i in range(200):
        v = rng.getrandbits(64)
        exercises = draw(v)
        if exercises:
            return v, i + 1, exercises
    raise ValueError("No complete curriculum")


class Machine:
    def __init__(self, alphabet, first, max_cost=150000):
        self.index = defaultdict(list)
        self.cost = 0
        self.opmap = alphabet
        # Prefix cache is an implementation shortcut. Charge full expansion.
        # Iterative deepening. Try the most recent five inventions and
        # primitives together before older library entries of the same arity.
        recent = tuple(u for u in alphabet if u not in BASE)[:5] + BASE
        focus = set(recent)
        memo = {(): first}
        for arity in range(1, 9):
            for group in (
                [recent, alphabet] if len(recent) < len(alphabet) else [recent]
            ):
                for seq in itertools.product(group, repeat=arity):
                    if (
                        group is alphabet
                        and len(recent) < len(alphabet)
                        and all(h in focus for h in seq)
                    ):
                        continue
                    price = sum(map(len, seq))
                    if self.cost + price > max_cost:
                        return
                    self.cost += price
                    p = sum(seq, ())
                    value = apply(seq[-1], memo[seq[:-1]])
                    memo[seq] = value
                    self.index[value].append((p, seq))

    def solve(self, pairs):
        for p, seq in self.index.get(pairs[0][1], ()):
            if all(apply(p, x) == y for x, y in pairs[1:]):
                return p, seq
        return None

    def predict(self, pool, oracle):
        y = oracle(0)
        live = self.index.get(y, ())
        cache = {}

        def execute(p, j):
            if (p, j) not in cache:
                cache[p, j] = apply(p, pool[j])
            return cache[p, j]

        used = [0]
        pred = [live[0] if live else None]
        for _ in range(3):

            def disagreement(i):
                freq = Counter(execute(p, i) for p, s in live)
                return sum(c * c for c in freq.values())

            j = min((i for i in range(len(pool)) if i not in used), key=disagreement)
            reply = oracle(j)
            used.append(j)
            live = [(p, s) for p, s in live if execute(p, j) == reply]
            pred.append(live[0] if live else None)
        return used, pred


PROBES = xs(random.Random(93918), 8)


def proposals(examples, alphabet):
    first = examples[0][0][0]
    assert all(e[0][0] == first for e in examples)
    machine = Machine(alphabet, first)
    solved = [machine.solve(e) for e in examples]
    unique = {behavior(p[0], PROBES): p for p in solved if p}
    blocked = set(unique) | {behavior(p, PROBES) for p in alphabet + ((),)}
    tally = Counter()
    records = {}
    for p, steps in unique.values():
        if len(steps) < 3:
            continue
        items = set()
        for a, b in zip(steps, steps[1:]):
            part = a + b
            key = behavior(part, PROBES)
            if key in blocked:
                continue
            items.add(key)
            records.setdefault(key, (a, b))
        tally.update(items)
    ranking = sorted(
        [(c, records[key]) for key, c in tally.items() if c >= 2],
        key=lambda v: (-v[0], v[1]),
    )
    return solved, ranking[:5]


def extra(w, seed):
    rng = random.Random(seed)
    banned = set(map(tuple, w["train"] + w["pool"] + w["hidden"]))
    new = []
    while len(new) < 32:
        x = tuple(rng.choices(range(11), k=rng.randint(6, 14)))
        if x in banned:
            continue
        new.append(x)
        banned.add(x)
    pool, h = new[:8], new[8:]
    units = list(map(tuple, w["codes"][-1]))
    old = [p for stage in w["book"] for group in stage for p in group]
    old += sum(w["codes"], [])
    seen = {behavior(p, h) for p in old}
    pairs = list(itertools.permutations(units, 2))
    rng.shuffle(pairs)
    selected = []
    for a, b in pairs:
        choices = [a + b + t for t in BASE] + [t + a + b for t in BASE]
        rng.shuffle(choices)
        batch = 0
        for p in choices:
            y = behavior(p, h)
            if y in seen or len(set(y)) < 12:
                continue
            seen.add(y)
            selected.append(p)
            batch += 1
            if batch == 2:
                break
    assert selected
    return pool, h, selected


def frozen(val):
    if isinstance(val, dict):
        return {k: frozen(v) for k, v in val.items()}
    return tuple(map(frozen, val)) if isinstance(val, (list, tuple)) else val


POINT = {"increment", "decrement", "times_two"}
SHAPE = {
    "reverse",
    "sort",
    "rotate_left",
    "rotate_right",
    "append_first",
    "prepend_last",
    "distinct",
    "drop_first",
    "drop_last",
}


def rewrite(p, style):
    p = list(p)
    if style != "original":
        a, b = (SHAPE, POINT) if style == "early" else (POINT, SHAPE)
        for _ in range(len(p)):
            for i in range(len(p) - 1):
                if p[i] in a and p[i + 1] in b:
                    p[i], p[i + 1] = p[i + 1], p[i]
    return tuple(p)


def verify_identity():
    # Sorted order and equality are preserved by all three strictly increasing maps.
    # Other shape ops simply move/copy/remove items. The empty list is allowed.
    for n in range(6):
        for x in itertools.product((-2, 0, 1, 4), repeat=n):
            for a, b in itertools.product(POINT, SHAPE):
                assert apply((a, b), x) == apply((b, a), x)


def mine(programs):
    # Mirror relay.proposals for the first round, with rewritten solved programs.
    unique = {behavior(p, PROBES): p for p in programs}
    blocked = set(unique) | {behavior(p, PROBES) for p in BASE + ((),)}
    tally = collections.Counter()
    rec = {}
    for p in unique.values():
        if len(p) < 3:
            continue
        found = set()
        for a, b in zip(p, p[1:]):
            k = behavior((a, b), PROBES)
            if k not in blocked:
                found.add(k)
                rec.setdefault(k, ((a,), (b,)))
        tally.update(found)
    return sorted(
        [(n, rec[k]) for k, n in tally.items() if n >= 2], key=lambda v: (-v[0], v[1])
    )[:5]


def addmods(alpha, mods):
    a = list(alpha)
    for n, (l, r) in reversed(mods):
        if l + r not in a:
            a.insert(0, l + r)
    return tuple(a)


def variants(p):
    seen = {p}
    todo = [p]
    while todo:
        r = todo.pop()
        for j, (a, b) in enumerate(zip(r, r[1:])):
            if (a in SHAPE and b in POINT) or (b in SHAPE and a in POINT):
                v = r[:j] + (b, a) + r[j + 2 :]
                if v not in seen:
                    todo.append(v)
                    seen.add(v)
    return sorted(seen)


def merged(ps):
    unique = {behavior(p, PROBES): p for p in ps}
    blocked = set(unique) | {behavior(p, PROBES) for p in BASE + ((),)}
    tally = collections.Counter()
    rec = {}
    for p in unique.values():
        if len(p) < 3:
            continue
        found = set()
        for v in variants(p):
            for a, b in zip(v, v[1:]):
                k = behavior((a, b), PROBES)
                if k not in blocked:
                    found.add(k)
                    rec.setdefault(k, ((a,), (b,)))
        tally.update(found)
    return sorted(
        [(n, rec[k]) for k, n in tally.items() if n >= 2], key=lambda v: (-v[0], v[1])
    )[:5]


def score(res):
    return sum(s[-1] for s in res["hits"])


def get_data(name):
    return json.loads((HERE / "tables" / (name + ".json")).read_text())


tasks = {}
history = {}
future = {}


def prepare(row):
    """Regenerate one five-stage curriculum, the first stage solutions and the new test."""
    w = row["w"]
    book, codes, train, pool, hidden = draw(row["key"])
    world = dict(book=book, codes=codes, train=train, pool=pool, hidden=hidden)
    more, tests, targets = extra(world, row["test_seed"])
    assert len(targets) == 24 and all(len(p) == 65 for p in targets)
    examples = [[(x, apply(p, x)) for x in train] for p in book[0][0]]
    solved, mods = proposals(examples, BASE)
    assert len(solved) == 24 and all(solved)
    programs = tuple(v[0] for v in solved)
    assert mine(programs) == mods
    tasks[w] = world
    history[w] = programs
    future[w] = dict(pool=more, hidden=tests, targets=targets)
    return programs


def seed_programs(i):
    return history[i]


def replay(i, mods):
    w = tasks[i]
    h = future[i]
    x = frozen(w["train"])
    pool = frozen(h["pool"])
    test = frozen(h["hidden"])
    alpha = addmods(BASE, mods)
    trace = [dict(add=mods, n=len(seed_programs(i)))]
    for stage in range(1, 5):
        samples = [[(v, apply(p, v)) for v in x] for p in w["book"][stage][0]]
        s, mods = proposals(samples, alpha)
        alpha = addmods(alpha, mods)
        trace.append(dict(add=mods, n=sum(t is not None for t in s)))
    dots = []
    m = Machine(alpha, pool[0])
    for t, p in enumerate(h["targets"]):
        obs = behavior(p, pool)
        ids, pred = m.predict(pool, obs.__getitem__)
        truth = behavior(p, test)
        hits = [int(k is not None and behavior(k[0], test) == truth) for k in pred]
        dots.append(hits)
    return dict(trace=trace, hits=dots, cost=m.cost)


def follow(i, mods, restore=None, slot=4):
    # restore at entry to the specified generation. Replace the same ancestral
    # entry in the existing library, leave all younger inventions intact.
    w = tasks[i]
    h = future[i]
    x = frozen(w["train"])
    pool = frozen(h["pool"])
    test = frozen(h["hidden"])
    alpha = addmods(BASE, mods)
    trace = [dict(add=mods, n=24)]
    old = sum(mods[slot][1], ())
    for stage in range(1, 6):
        if restore and stage == restore[0] - 1:
            assert old in alpha and restore[1] not in alpha
            alpha = tuple(restore[1] if p == old else p for p in alpha)
        if stage == 5:
            break
        samples = [[(v, apply(p, v)) for v in x] for p in w["book"][stage][0]]
        sols, more = proposals(samples, alpha)
        alpha = addmods(alpha, more)
        trace.append(dict(add=more, n=sum(t is not None for t in sols)))
    m = Machine(alpha, pool[0])
    hits = []
    for spec in h["targets"]:
        obs = behavior(spec, pool)
        ids, answers = m.predict(pool, obs.__getitem__)
        truth = behavior(spec, test)
        hits.append(
            [int(k is not None and behavior(k[0], test) == truth) for k in answers]
        )
    return dict(trace=trace, hits=hits, cost=m.cost)


def transfer(fn, I, ALTERED):
    w = tasks[I]
    h = future[I]
    x = frozen(w["train"])
    pool = frozen(h["pool"])
    test = frozen(h["hidden"])
    alpha = addmods(BASE, ALTERED)
    trace = [dict(add=ALTERED, n=24)]
    for stage in range(1, 5):
        examples = [[(v, apply(p, v)) for v in x] for p in w["book"][stage][0]]
        if stage == 2:
            old = alpha
            alpha = fn(list(alpha))
            assert len(alpha) == len(old) and len(set(alpha)) == len(alpha)
        sols, mods = proposals(examples, tuple(alpha))
        alpha = addmods(alpha, mods)
        trace.append(dict(add=mods, n=sum(t is not None for t in sols)))
    m = Machine(alpha, pool[0])
    hits = []
    for spec in h["targets"]:
        obs = behavior(spec, pool)
        ids, answers = m.predict(pool, obs.__getitem__)
        truth = behavior(spec, test)
        hits.append(
            [int(k is not None and behavior(k[0], test) == truth) for k in answers]
        )
    return dict(trace=trace, hits=hits, cost=m.cost)


def run(row):
    i = row["w"]
    ps = prepare(row)
    edited = list(ps)
    p = edited[1]
    edited[1] = (p[1], p[0]) + p[2:]
    a, b = mine(ps), mine(edited)
    ra, rb = follow(i, a), follow(i, b)
    out = {"old": ra, "new": rb}
    if i == 12:
        win = sum(a[4][1], ())
        for t in range(2, 7):
            out["restore" + str(t)] = follow(i, b, (t, win))
        for slot in range(4):
            out["other_slot" + str(slot)] = follow(i, b, (2, win), slot)
        out["decoy"] = follow(i, b, (2, ("reverse", "increment")))
        out["equiv"] = follow(i, b, (2, ("prepend_last", "increment")))
        child = sum(ra["trace"][1]["add"][0][1], ())
        assert child == win + ("prepend_last", "prefix_sums")
        t = {"original": ra, "altered": rb}
        for name, v in [
            ("parent", win),
            ("child", child),
            ("child_alt", ("prepend_last", "increment", "prepend_last", "prefix_sums")),
            ("decoy", ("increment", "prepend_last", "prefix_sums", "prepend_last")),
        ]:
            t[name] = transfer(lambda x: [v] + x[:4] + x[5:], i, b)
        for slot in range(5):
            for name, v in [("parent", win), ("child", child)]:
                t[name + str(slot)] = transfer(
                    lambda x: x[:slot] + [v] + x[slot + 1 :], i, b
                )
        t["shuffle"] = transfer(lambda x: x[4:5] + x[:4] + x[5:], i, b)
        assert frozen(t) == frozen(row["transfers"])
    assert frozen(out) == frozen(row["repairs"])
    return i


if __name__ == "__main__":
    import argparse
    from concurrent.futures import ProcessPoolExecutor

    cli = argparse.ArgumentParser(
        description="Generate synthetic examples and replay all saved predictions."
    )
    cli.add_argument(
        "--world", type=int, help="Only check this zero-based curriculum ID"
    )
    cli.add_argument("--jobs", type=int, default=2)
    args = cli.parse_args()
    rows = [
        r for r in get_data("records") if args.world is None or args.world == r["w"]
    ]
    if not rows:
        cli.error("Curriculum ID not in this experiment")
    verify_identity()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for i in pool.map(run, rows):
            print("Verified curriculum", i, flush=True)
