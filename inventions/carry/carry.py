"""Trace one DE2 successive-carry axis and test a conditional second pass.

A wheel and an arm are numbered from the units end. Index 0 is unused.
Flags track unarmed / warned / carried, not just the displayed digit.
"""

from pathlib import Path
import os, random, csv, json, sys

try:
    if os.getpriority(os.PRIO_PROCESS, 0) < 12:
        os.setpriority(os.PRIO_PROCESS, 0, 12)
except (AttributeError, PermissionError):
    pass
ROOT = Path(__file__).resolve().parent
MOD = 10**31
SEED = 20270102
ARM = tuple((i, i + 15) for i in range(1, 16))
INITIAL = [41, 36, 28, 1464, 360, 15240, 1440, 40320]
# User Manual, Figure 4.2, printed p. 22.
MANUAL = {
    0: 41,
    1: 77,
    2: 1605,
    3: 21689,
    4: 149993,
    5: 687861,
    6: 2409797,
    7: 6987665,
    8: 17617929,
    9: 39892253,
    10: 82951781,
    15: 1396748801,
    20: 10397610921,
    30: 176640783461,
    40: 1319846475401,
    50: 6284093892741,
    60: 22495255441481,
    70: 66133984727621,
    80: 168326144557161,
    90: 383753874936101,
    100: 802090501070441,
}


def value(n):
    return ((((((8 * n + 2) * n + 9) * n + 5) * n + 1) * n + 7) * n + 4) * n + 41


def save(file, rows):
    with (ROOT / file).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def sweep(a, b, trace=None, bypass=False):
    """Run the fixed mechanism or disconnect the second turn if C16 is clear."""
    assert 0 <= a < MOD and 0 <= b < MOD
    u = [0] + [int(c) for c in f"{a:031d}"[::-1]]
    v = [0] + [int(c) for c in f"{b:031d}"[::-1]]
    d = u[:]
    state = [0] * 31
    out = 0

    def snap(phase, turn=0, slot=0, lower="", upper=""):
        trace.append(
            dict(
                event=phase,
                turn=turn,
                slot=slot,
                degrees=22.5 * ((turn - 1) * 16 + slot) if turn else 0,
                lower=lower,
                upper=upper,
                digits31="".join(map(str, d[1:][::-1])),
                overflow=out,
                pending=" ".join(str(i) for i, s in enumerate(state) if s == 1),
                carried=" ".join(str(i) for i, s in enumerate(state) if s == 2),
            )
        )

    if trace is not None:
        snap("load")
    for i in range(1, 32):
        d[i] += v[i]
        if d[i] >= 10:
            d[i] -= 10
            if i == 31:
                out = 1
            else:
                state[i] = 1
    if trace is not None:
        snap("give")
    active = 0
    after_one = 0
    latched = False
    for turn in (1, 2):
        for k, pair in enumerate(ARM, 1):
            fired = 0
            for i in pair:
                if state[i] != 1:
                    continue
                state[i] = 2
                active += 1
                fired |= 1 if i <= 15 else 2
                d[i + 1] += 1
                if d[i + 1] == 10:
                    d[i + 1] = 0
                    if i == 30:
                        assert out == 0
                        out = 1
                    else:
                        assert state[i + 1] == 0
                        state[i + 1] = 1
            if trace is not None:
                snap(
                    "poll",
                    turn,
                    k,
                    "carry" if fired & 1 else "pass",
                    "carry" if fired & 2 else "pass",
                )
        if trace is not None:
            snap("gap", turn, 16)
        if turn == 1:
            # Only the middle warning is sampled by the proposed controller.
            latched = state[16] == 1
            assert state.count(1) == int(latched)
            after_one = out
            for digit in reversed(d[1:]):
                after_one = 10 * after_one + digit
            if bypass and not latched:
                break
    assert 1 not in state
    total = out
    for digit in reversed(d[1:]):
        total = 10 * total + digit
    gated = total if latched else after_one
    truth = a + b
    assert total == gated == truth
    assert truth - after_one == int(latched) * 10**16
    assert latched == (
        (a % 10**15 + b % 10**15 >= 10**15) and (a // 10**15 % 10 + b // 10**15 % 10 == 9)
    )
    return total, latched, after_one, active


class Stats:
    def __init__(self, name):
        self.name = name
        self.n = self.second = self.carries = self.c15 = self.overflows = 0

    def trial(self, a, b):
        z, late, partial, fired = sweep(a, b)
        actual = sweep(a, b, bypass=True)
        assert (z, late, partial, fired) == actual
        self.n += 1
        self.second += int(late)
        self.carries += fired
        self.overflows += z // MOD
        self.c15 += int((a % 10**15 + b % 10**15) >= 10**15)
        return z, late, partial

    def row(self):
        return dict(
            workload=self.name,
            adds=self.n,
            one_pass_failures=self.second,
            two_pass_failures=0,
            latch_failures=0,
            carry_actions=self.carries,
            overflow31=self.overflows,
            fixed_turns=2 * self.n,
            turns_if_C15_fired=self.n + self.c15,
            latch_turns=self.n + self.second,
            turns_saved_pct=50 * (self.n - self.second) / self.n,
        )


def triples():
    # All distinct raw column sums on wheels 15..17, including both incoming states.
    obj = Stats("boundary")
    for carry in (0, 1):
        for s in range(19**3):
            raw = (9 * carry, s % 19, s // 19 % 19, s // 361)
            a = sum(min(9, t) * 10 ** (13 + j) for j, t in enumerate(raw))
            b = carry * 10**13 + sum(max(0, t - 9) * 10 ** (13 + j) for j, t in enumerate(raw))
            obj.trial(a, b)
    return obj


def random_test(n=100000):
    g = random.Random(SEED)
    obj = Stats("uniform31")
    examples = []
    for i in range(n):
        a, b = g.randrange(MOD), g.randrange(MOD)
        z, late, one = obj.trial(a, b)
        if i % 1000 == 0 or late and len(examples) < 8:
            examples.append(dict(i=i, a=a, b=b, one=one, full=z, latch=int(late)))
    save("random_audit.csv", examples)
    return obj


def table(n=10000):
    columns = INITIAL[:]
    objects = [Stats("table"), Stats("even"), Stats("odd")]
    checks = [dict(x=0, manual=MANUAL[0], computed=columns[0], direct=value(0))]
    records = []
    example = None
    group_seconds = [0, 0]
    for step in range(1, n + 1):
        masks = [0, 0]
        for parity in (0, 1):
            indices = range(parity, 7, 2)
            # Target and source columns are disjoint within each half-cycle.
            for i in indices:
                a, b = columns[i : i + 2]
                z, late, one = objects[1 + parity].trial(a, b)
                assert z < MOD
                columns[i] = z
                if late:
                    masks[parity] |= 1 << i
                    if example is None:
                        example = dict(
                            step=step, column=i, a=str(a), b=str(b), one=str(one), full=str(z)
                        )
            group_seconds[parity] += int(bool(masks[parity]))
        assert columns[0] == value(step), step
        if step in MANUAL:
            assert columns[0] == MANUAL[step]
            checks.append(
                dict(x=step, manual=MANUAL[step], computed=columns[0], direct=value(step))
            )
        records.append(dict(x=step, T=columns[0], even_mask=masks[0], odd_mask=masks[1]))
    for field in ("n", "second", "carries", "overflows", "c15"):
        setattr(objects[0], field, sum(getattr(obj, field) for obj in objects[1:]))
    assert len(checks) == len(MANUAL)
    group = []
    for title, cycles, second in [
        ("even", n, group_seconds[0]),
        ("odd", n, group_seconds[1]),
        ("shared", 2 * n, sum(group_seconds)),
    ]:
        group.append(
            dict(
                workload=title,
                groups=cycles,
                second_required=second,
                empty_second=cycles - second,
                fixed_turns=cycles * 2,
                conditional_turns=cycles + second,
                saved_pct=50 * (cycles - second) / cycles,
            )
        )
    save("table.csv", records)
    save("manual.csv", checks)
    save("shared.csv", group)
    return objects, example, group


def examples(actual):
    tests = [
        dict(id="chain", name="跨排连进", a=str(10**30 - 1), b="1"),
        dict(id="normal", name="普通加法", a="314159", b="271828"),
        dict(id="dual", name="两排同动", a=str(9 * 10**15 + 9), b=str(10**15 + 1)),
        dict(id="empty", name="跨排未触发", a=str(10**15 - 1), b="1"),
        dict(id="short", name="16 个 9", a=str(10**16 - 1), b="1"),
        dict(id="overflow", name="31 位溢出", a=str(MOD - 1), b="1"),
        dict(id="table", name="差分表第 %d 步" % actual["step"], a=actual["a"], b=actual["b"]),
    ]
    traces = []
    for e in tests:
        rows = []
        total, late, one, acts = sweep(int(e["a"]), int(e["b"]), rows)
        e.update(total=str(total), one=str(one), latched=late, active=acts)
        for row in rows:
            traces.append(dict(case=e["id"], **row))
    save("traces.csv", traces)
    return tests


def main():
    tables, ex, group = table()
    objects = [triples(), random_test(), *tables]
    stats = [obj.row() for obj in objects]
    save("experiments.csv", stats)
    (ROOT / "run.json").write_text(
        json.dumps(
            dict(
                seed=SEED,
                initial=INITIAL,
                table_first=ex,
                presets=examples(ex),
                stats=stats,
                shared=group,
            ),
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )
    print(ex)
    for r in stats + group:
        print(r)


if __name__ == "__main__":
    main()
