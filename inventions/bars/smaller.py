from original import *

l = "K"
D = dict(np.load("work/finalK1.npz"))
n = 1200


def longest(l, D):
    a, x, b, t = read(l, D)
    y = sampleN(run(l, D, n)[-1], False, n)
    z = sampleN(target(l), False, n)
    s = rms(z - z.mean()) / rms(y - y.mean())
    return np.max(np.linalg.norm(x[np.where(a)[0]] - x[np.where(a)[1]], axis=1)) * s


if __name__ == "__main__":
    with open("size.csv", "w") as f:
        w = csv.writer(f)
        w.writerow("name mm cd od mmcd rms haus sin".split())
        for tag, source in [("MIT", data), ("sharp", D)]:
            w.writerow([tag, longest(l, source), *evaluate(l, source)])
        for i, (cap, sine) in enumerate([(630, 0.09), (432, 0.08), (405, 0.065), (357, 0.056)]):
            E, p, info = improve(
                l, D, opts=(170, 320, 416, 530, 0.17), sine=sine, mix=0.54, cap=cap
            )
            if check(l, E, 12000)[0]:
                continue
            E = oriented(l, E)
            length = longest(l, E)
            metrics_live = evaluate(l, E)
            print(i, length, metrics_live, info[-1])
            w.writerow(["small%d" % i, length, *metrics_live])
            f.flush()
            np.savez("work/small%d.npz" % i, **E)
            D = E
