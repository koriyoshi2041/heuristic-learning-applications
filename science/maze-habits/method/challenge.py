from route import trace
from records import *
from games import games
import csv


def soft(logits):
    y = np.exp(logits - logits.max(axis=-1, keepdims=True))
    return y / y.sum(axis=-1, keepdims=True)


def replay(rows):
    logw = np.zeros(rows[0][0].shape[0])
    out = []
    for p, a in rows:
        y = p[:, a]
        out.append(-np.log(soft(logw) @ y))
        logw = 0.985 * logw + np.log(y)
    return np.array(out)


def nav(text, ablate=""):
    rows = []
    for j, k, s, v, a, t in trace(text):
        (
            count,
            novel,
            unknown,
            stay,
            back,
            repeat,
            route,
            success,
            motor,
            seen,
            short,
            bad,
            repeat2,
            goal,
            cycle,
        ) = v.T
        if ablate == "no_habit":
            repeat = repeat2 = count = short = 0.0
        if ablate == "no_novelty":
            novel = unknown = 0.0
        if ablate == "no_route":
            route = goal = success = 0.0
        if ablate == "no_back":
            back = stay = cycle = 0.0
        habit = 0.6 * count + 1.05 * repeat + 0.4 * repeat2
        interest = -0.75 * novel - 0.2 * unknown
        caution = -0.4 * stay - 0.75 * back - 0.25 * motor - 0.25 * cycle
        straight = route + success + 0.8 * goal
        z = np.array(
            [
                h * habit + n * interest + caution + r * straight
                for h in [0.35, 0.8, 1.25]
                for n in [0.1, 0.65, 1.3]
                for r in [0.1, 1.0, 2.0]
            ]
        )
        p = 0.96 * soft(z) + 0.01
        rows.append((p, a))
    return replay(rows)


def game(text, ablate=""):
    out = []
    for pay, trials in games(text):
        past = []
        rows = []
        for a, b, u, v in trials:
            if not past:
                z = np.zeros(24)
            else:
                x, y, r, q = past[-1]
                own = x * 2 - 1
                opp = y * 2 - 1
                habit = sum(t[0] * 2 - 1 for t in past) / (2 + len(past))
                repeat_if_success = own * (1 if r > 0 else -1)
                copy = opp
                if ablate == "no_reward":
                    repeat_if_success = 0.0
                if ablate == "no_history":
                    habit = 0.0
                z = np.array(
                    [
                        h * habit + l * own + w * repeat_if_success + m * copy
                        for h in [0, 1.5]
                        for l in [0, 0.75]
                        for w in [0, 0.75, 1.5]
                        for m in [0, 0.75]
                    ]
                )
            p = 0.02 + 0.96 / (1 + np.exp(-z))
            rows.append((np.stack([1 - p, p], 1), a))
            past.append((a, b, u, v))
        out.extend(replay(rows))
    return np.array(out)


def dev():
    for task, func, k, abls in [
        ("xu", nav, 3, ["no_habit", "no_novelty", "no_route", "no_back"]),
        ("akata", game, 40, ["no_reward", "no_history"]),
    ]:
        txts = records(task)[:k]
        ref = next(v for key, v in refs().items() if key.startswith(task))[
            : sum(x.count("<<") for x in txts)
        ]
        print(task, "centaur", ref.mean())
        for a in [""] + abls:
            rows = [func(t, a) for t in txts]
            print(
                a,
                np.mean(np.concatenate(rows)),
                [round(float(x.mean()), 3) for x in rows[:3]],
            )


if __name__ == "__main__":
    dev()
