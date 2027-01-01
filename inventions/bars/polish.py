from original import *

l = "K"
old = dict(np.load("work/push3.npz"))
for i, (sine, mix) in enumerate([(0.10, 0.43), (0.122, 0.46)]):
    trace = []
    E, p, info = improve(l, old, opts=(185, 370, 620, 412, 0.25), sine=sine, mix=mix, trace=trace)
    print(i, "raw", info, check(l, E, 12000))
    if check(l, E, 12000)[0]:
        continue
    E = oriented(l, angle_only(l, E))
    print(i, evaluate(l, E))
    np.savez("work/finalK%d.npz" % i, **E)
    old = E
    with open("work/finalK%d.csv" % i, "w") as f:
        csv.writer(f).writerows(trace)
