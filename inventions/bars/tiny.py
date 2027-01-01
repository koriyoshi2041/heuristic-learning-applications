from smaller import *

D = dict(np.load("work/small3.npz"))
with open("compact.csv", "w") as f:
    w = csv.writer(f)
    w.writerow("name mm cd od mmcd rms haus sin".split())
    for i, (cap, sine) in enumerate([(244, 0.065), (150, 0.065), (145, 0.085)]):
        E, p, info = improve(l, D, opts=(185, 300, 404, 448, 0.2), sine=sine, mix=0.5, cap=cap)
        if check(l, E, 12000)[0]:
            continue
        E = oriented(l, E)
        length = longest(l, E)
        metrics_live = evaluate(l, E)
        print(i, length, metrics_live, info[-1])
        w.writerow(["tiny%d" % i, length, *metrics_live])
        f.flush()
        np.savez("work/tiny%d.npz" % i, **E)
        D = E
