from carpet import *
from adapt import prior, table


def benchmark(key, records, ref, k, methods):
    rows = []
    seq = []
    offset = 0
    for j, text in enumerate(records):
        count = text.count("<<")
        seg = ref[offset : offset + count]
        values = {"Centaur70B": seg}
        for name, f in methods.items():
            pred = f(text, j)
            assert len(pred) == count and np.isfinite(pred).all()
            values[name] = pred
        rows.append(
            dict(
                task=key,
                participant=j + 1,
                split="dev" if j < k else "test",
                n=count,
                **{name: z.mean() for name, z in values.items()},
            )
        )
        seq.extend(
            dict(
                participant=j + 1,
                trial=i + 1,
                **{name: z[i] for name, z in values.items()},
            )
            for i in range(count)
        )
        offset += count
    assert offset == len(ref)

    def write(file, rows):
        with (ROOT / file).open("w") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    write(key + "_subjects.csv", rows)
    write(key + "_responses.csv", seq)
    for setname, block in [("test", rows[k:]), ("all", rows)]:
        print(key, setname, len(block), sum(r["n"] for r in block))
        for name in values:
            print(
                name,
                round(
                    np.average(
                        [r[name] for r in block], weights=[r["n"] for r in block]
                    ),
                    6,
                ),
                sum(r[name] < r["Centaur70B"] for r in block),
                flush=True,
            )


if __name__ == "__main__":
    xs = records("xu")
    benchmark(
        "xu",
        xs,
        refs()["xu2021novelty"],
        3,
        {
            name or "route": (lambda t, j, a=name: nav(t, a))
            for name in ["", "no_habit", "no_route", "no_back", "no_novelty"]
        },
    )
    gameset = records("akata")
    counts = prior(gameset[:40])

    def proc(t, j, a=""):
        return table(
            t, prior(gameset[:j] + gameset[j + 1 : 40]) if j < 40 else counts, a
        )

    benchmark(
        "akata",
        gameset,
        refs()["akata2023repeatedgames"],
        40,
        {
            "conditioned": proc,
            "simple": lambda t, j: game(t),
            "table": lambda t, j: proc(t, j, "table"),
        },
    )
    benchmark(
        "feher",
        feherdata(),
        refs("main")["feher2020humans"],
        4,
        {
            name or "reward_model": (lambda t, j, a=name: carpet(t, a))
            for name in ["", "no_reward", "no_repeat", "no_model"]
        },
    )
