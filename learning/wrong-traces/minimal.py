from fit import *


def atomset(seed, count, held):
    g = random.Random(seed)
    return [
        question(make(g, g.randrange(2), g.randrange(2), 7, held), g.randrange(2))
        for _ in range(count)
    ]


if __name__ == "__main__":
    w = engine.load()
    fit(w, atomset(2371, 256, False), "path", "atomic", epochs=2)
