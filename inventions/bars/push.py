from original import *

l = "K"
old = dict(np.load("work/k1.npz"))
for i, (sine, mix) in enumerate([(0.034, 0.72), (0.048, 0.47), (0.065, 0.45), (0.08, 0.35)]):
    trace = []
    E, p, info = improve(l, old, opts=(145, 300, 460, 840, 0.25), sine=sine, mix=mix, trace=trace)
    print(i, "raw", info, check(l, E, 12000))
    if check(l, E, 12000)[0]:
        continue
    E = oriented(l, angle_only(l, E))
    print(i, evaluate(l, E))
    np.savez("work/push%d.npz" % i, **E)
    old = E
    with open("work/push%d.csv" % i, "w") as f:
        csv.writer(f).writerows(trace)
