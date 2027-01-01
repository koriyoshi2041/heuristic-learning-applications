"""Start from manufactured candidates and accept only strict improvements."""

from exchange import *

WEIGHT = 0.001


def cost(t):
    # Keep worst priority with a small tie-break from other stations.
    if WEIGHT == 0.001:
        return t.max(axis=-1) + 0.001 * t.mean(axis=-1)
    return t.max(axis=-1) + WEIGHT * ((2 * t.sum(axis=-1) - t[..., -1]) / (2 * L + 1))


def improve(m, steps, tag):
    m = m[:, :L].copy()
    log = []
    with open("layouts/" + tag + "_path.csv", "w") as f:
        w = csv.writer(f)
        w.writerow("step add_y add_x drop_y drop_x estimated before after x_argmax".split())
        for it in range(1, steps + 1):
            ids = neighbors(m)
            C, d = evaluate(m, ids)
            which = m[tuple(ids.T)]
            plus = np.flatnonzero((~which) & (d.max(axis=1) < 1e-5))
            minus = np.flatnonzero(which & (d.min(axis=1) > -1e-5))
            # Check a small ranked group; allow an apparently expensive removal
            # to be paid for by an addition that fixes precisely the same load.
            good = plus[np.argsort(cost(C + d[plus]))[:48]]
            du = minus[np.argsort(cost(C + d[minus]))[:72]]
            value = cost(C + d[good, None, :] + d[du][None, :, :])
            done = False
            budget = 7
            for ii in np.argsort(value.ravel()):
                if value.flat[ii] >= cost(C):
                    break
                a, b = np.unravel_index(ii, value.shape)
                p = tuple(ids[good[a]])
                q = tuple(ids[du[b]])
                z = m.copy()
                z[p] = 1
                z[q] = 0
                if metrics(expand(z)) != (1, 0):
                    continue
                T = evaluate(z)
                budget -= 1
                if (T.max() < C.max() - 1e-6 or WEIGHT > 0.01) and cost(T) < cost(C):
                    m = z
                    save(tag, expand(m))
                    row = [it, *p, *q, round(value.flat[ii], 8), max(C), max(T), int(T.argmax())]
                    w.writerow(row)
                    log.append(row)
                    f.flush()
                    if it < 6 or it % 10 == 0:
                        print(tag, *row, flush=True)
                    done = True
                    break
                if budget == 0:
                    break
            if not done:
                break
    print("end", tag, len(log), max(evaluate(m)))
    return expand(m)


def outside():
    # Bridge each of the first two columns to its connected lower counterpart.
    # Greedy 4-neighbour path: the fewest empty pixels, density tie-break.
    import heapq

    rho = np.loadtxt("layouts/power_rho.csv", delimiter=",")
    z = read("power")[:, :L].copy()
    q = [(0, [(0, 0)])]
    vis = set()
    while q:
        cost, path = heapq.heappop(q)
        y, x = path[-1]
        if (y, x) in vis:
            continue
        vis.add((y, x))
        if y == H - 1:
            break
        for r, s in [(y + 1, x), (y, x + 1), (y, x - 1), (y - 1, x)]:
            if 0 <= r < H and 0 <= s < 3:
                heapq.heappush(
                    q, (cost + (0 if z[r, s] else 1) + 0.001 * (1 - rho[r, s]), path + [(r, s)])
                )
    for y, x in path:
        z[y, x] = 1
        rho[y, x] = 2
    m = clean(z, rho)
    save("guarded", m)
    c = evaluate(m[:, :L])
    print("guarded", c.max(), c.argmax(), c[::4].round(2))
    return m


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "guarded":
        outside()
    else:
        if len(sys.argv) > 4:
            WEIGHT = float(sys.argv[4])
        improve(read(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
