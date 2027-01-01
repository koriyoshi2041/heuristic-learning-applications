from original import *

l = "K"
D = dict(np.load("work/full.npz"))
for j, (src, s, mix, cd) in enumerate(
    [(D, 0.068, 0.75, 0.4), (data, 0.075, 0.35, 0.15), (D, 0.125, 1.2, 0)]
):
    trace = []
    E, p, info = improve(l, src, opts=(135, 300, 480, 2800, cd), sine=s, mix=mix, trace=trace)
    print(j, "raw", info, check(l, E, 12000))
    if check(l, E, 12000)[0]:
        continue
    E = oriented(l, angle_only(l, E))
    print(j, evaluate(l, E), check(l, E, 20000))
    np.savez("work/k%d.npz" % j, **E)
    with open("work/k%d.csv" % j, "w") as f:
        csv.writer(f).writerows(trace)
