"""Refit directly in independent bar lengths with analytic kinematics and arc-length derivatives."""

from explore import *
import ctypes as ct, subprocess, sys, time, csv
from scipy.spatial import cKDTree

root = Path(__file__).resolve().parent
binary = root / "work" / "chain.so"
binary.parent.mkdir(exist_ok=True)
if not binary.exists() or binary.stat().st_mtime < (root / "chain.cpp").stat().st_mtime:
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-O3",
            "-march=native",
            "-shared",
            "-fPIC",
            str(root / "chain.cpp"),
            "-o",
            str(binary),
        ],
        check=True,
    )
prop = ct.CDLL(str(binary)).propagate
prop.argtypes = [ct.c_void_p] * 2 + [ct.c_int] * 3 + [ct.c_void_p] * 3


def param(a, x, b, t):
    h = x - x[0]
    crank = np.linalg.norm(h[1])
    h /= crank
    top = np.full((len(a), 3), -1, np.int32)
    for k in range(3, len(a)):
        if b[k, 0]:
            continue
        l, r = np.flatnonzero(a[k, :k])
        u = x[r] - x[l]
        v = x[k] - x[l]
        top[k] = [l, r, np.sign(u[0] * v[1] - u[1] * v[0])]
        h[k] = np.linalg.norm(x[k] - x[[l, r]], axis=1) / crank
    return top, np.r_[h[2:].ravel(), t[0], t[1] - t[0]]


def solve_j(p, top, m=361, guard=360):
    n = len(top)
    d = len(p)
    Z = np.empty((m, 2, d + 1))
    B = np.zeros((d - 2, d + 1))
    v = np.empty((n, 2))
    fail = prop(
        p.ctypes.data, top.ctypes.data, n, m, guard, Z.ctypes.data, B.ctypes.data, v.ctypes.data
    )
    if fail:
        return None
    return Z[:, :, 0], Z[:, :, 1:], B, v


def samplej(y, J, closed, n=160):
    dif = np.diff(y, axis=0)
    h = np.linalg.norm(dif, axis=1).clip(1.0e-14)
    s = np.r_[0.0, h.cumsum()]
    d = np.einsum("ni,nij->nj", dif / h[:, None], np.diff(J, axis=0))
    ds = np.zeros((len(y), J.shape[-1]))
    ds[1:] = d.cumsum(0)
    u = np.linspace(0, 1, n, endpoint=not closed)
    i = np.clip(np.searchsorted(s, s[-1] * u) - 1, 0, len(h) - 1)
    w = (s[-1] * u - s[i]) / h[i]
    dw = (u[:, None] * ds[-1] - ds[i] - w[:, None] * d[i]) / h[i, None]
    A = y[i] + w[:, None] * dif[i]
    H = J[i] + w[:, None, None] * (J[i + 1] - J[i]) + dif[i, :, None] * dw[:, None]
    return A[:, 0] + 1j * A[:, 1], H[:, 0] + 1j * H[:, 1]


def alignment(y, t, closed):
    choices = []
    for idx in (np.arange(len(y)), np.arange(len(y))[::-1]):
        if closed:
            cr = np.fft.ifft(np.fft.fft(t) * np.conj(np.fft.fft(y[idx])))
            idx = np.roll(idx, abs(cr).argmax())
        w = np.vdot(y[idx], t)
        choices.append((abs(w), idx, w))
    return max(choices, key=lambda r: r[0])[1:]


def fit_curve(y, J, t, closed, cd):
    z, D = samplej(y, J, closed, len(t))
    z -= z.mean()
    D -= D.mean(0)
    idx, w = alignment(z, t, closed)
    z = z[idx]
    D = D[idx]
    scl = rms(t) / rms(z) * w / abs(w)
    dw = D.conj().T @ t
    ds = -np.real(z.conj() @ D) / (abs(z) ** 2).sum() + 1j * np.imag(dw / w)
    G = scl * (D + z[:, None] * ds)
    z = z * scl
    r = z - t
    if cd:

        def nn(q, p):
            return cKDTree(np.stack([p.real, p.imag], 1)).query(np.stack([q.real, q.imag], 1))[1]

        i = nn(t, z)
        j = nn(z, t)
        r = np.r_[r, cd * (z[i] - t), cd * (z - t[j])]
        G = np.vstack([G, cd * G[i], cd * G])
    return np.r_[r.real, r.imag], np.vstack([G.real, G.imag])


def step(H, F, mat, lim):
    # Active-set solution of a small inequality-constrained least squares step.
    q = np.linalg.inv(H)
    delta = -q @ F
    ids = []
    z = delta
    for _ in range(24):
        err = mat @ z - lim
        if err.max() <= 1e-10:
            return z
        i = int(err.argmax())
        if i in ids:
            return z
        ids.append(i)
        while ids:
            A = mat[ids]
            M = A @ q
            try:
                lm = np.linalg.solve(M @ A.T, A @ delta - lim[ids])
            except np.linalg.LinAlgError:
                return z
            if lm.min() >= 0:
                break
            ids.pop(int(lm.argmin()))
        z = delta - M.T @ lm if ids else delta
    return z


def improve(
    l,
    D=data,
    opts=(120, 280, 280, 360, 0.0),
    sine=0.07,
    start=None,
    trace=None,
    full=False,
    mix=0.0,
    cap=None,
):
    it, n, m, guard, cd = opts
    a, x, b, t = read(l, D)
    top, p = param(a, x, b, t)
    if start is not None:
        p = start.copy()
    closed = l in "ABDOQP"
    if full or (mix and not closed):
        from score.link_metric import close

        arr = target(l)
        aug = arr[:, 0] + 1j * arr[:, 1]
        if not closed:
            aug = close(aug)
        goal = sampleN(np.c_[aug.real, aug.imag], True, n)
        aux = goal - goal.mean()
        if full:
            closed = True
            p[-1] = np.pi * 2
        else:
            goal = sampleN(target(l), closed, n)
    else:
        goal = sampleN(target(l), closed, n)
    goal -= goal.mean()
    scale = np.maximum(np.abs(p), 1)
    scale[-2:] = 1
    motor = np.zeros((1, len(p)))
    motor[0, -1] = 1
    L = (1 - sine**2) ** 0.5
    penalty = 2e5
    ref = p.copy()
    active = np.repeat(top[2:, 0] >= 0, 2)

    def ev(p):
        if min(p[:-2][active]) < 0.2 or not 0.22 <= p[-1] <= 2 * np.pi + 1e-9:
            return None
        res = solve_j(p, top, m, guard)
        if res is None:
            return None
        y, J, B, v = res
        r, M = fit_curve(y, J, goal, closed, cd)
        if cap is not None:
            # Constrain physical bar lengths, after scaling to a 40 mm drawing.
            z, D = samplej(y, J, closed, n)
            z -= z.mean()
            D -= D.mean(0)
            scale0 = rms(goal) / rms(z)
            dlog = -np.real(z.conj() @ D) / (abs(z) ** 2).sum()
            lens = p[:-2] * scale0
            active_cap = active & (lens > cap)
            hi = lens[active_cap]
            extra = 0.28 * np.sqrt(n)
            r = np.r_[r, extra * (hi / cap - 1)]
            M = np.vstack(
                [M, extra / cap * (hi[:, None] * dlog + np.eye(len(p))[:-2][active_cap] * scale0)]
            )
        if mix and not closed:
            q = p.copy()
            q[-2:] = [0, np.pi * 2]
            more = solve_j(q, top, m + 79, 0)
            if more is None:
                return None
            z, G, W, _ = more
            f, T = fit_curve(z, G, aux, True, cd)
            T[:, -2:] = 0
            W[:, -2:] = 0
            r = np.r_[r, mix * f]
            M = np.vstack([M, mix * T])
            B = np.where((W[:, 0] > B[:, 0])[:, None], W, B)
        if closed:
            M[:, -1] = 0
            B[:, -1] = 0
        loss = r @ r / n
        margin = 1 - B[:, 0]
        g = np.minimum(margin - (1 - L), 0)
        return loss + penalty * (g @ g), r, M, B, v, loss, margin.min()

    state = ev(p)
    if state is None:
        raise ValueError(l)
    damp = 2.0
    accepted = 0
    for i in range(it):
        val, r, M, B, v, loss, mar = state
        if trace is not None:
            trace.append([l, i, np.sqrt(loss), np.sqrt(val), mar, damp, accepted])
        # Squared error on the moving tip, penalize strain away from a feasible triangle.
        H = M.T @ M / n
        F = M.T @ r / n
        H.flat[:: len(p) + 1] += damp / scale**2
        lim = L - B[:, 0]
        ids = lim < 0.20
        bd = np.maximum(lim[ids] * 0.65, -min(0.00032, 0.003 / damp))
        G = B[ids, 1:]
        if not closed:
            G = np.vstack((G, motor))
            bd = np.r_[bd, (2 * np.pi - p[-1]) * 0.97]
        dz = step(H, F, G, bd)
        if np.linalg.norm(dz / scale) < 2e-8:
            break
        if closed:
            dz[-1] = 0.0
        alt = ev(p + dz)
        if alt is not None and alt[0] < val:
            accepted += 1
            p += dz
            state = alt
            damp = max(0.00005, damp * 0.54)
        else:
            damp *= 3.5
        if damp > 1e12:
            break
    work = dict(D)
    work[l + "_x0"] = state[4]
    work[l + "_angles"] = np.array([p[-2], p[-2] + p[-1]])
    return work, p, [np.sqrt(state[5]), np.sqrt(max(0, 2 * state[6])), accepted]


def sampleN(x, closed, n):
    if closed:
        x = np.vstack([x, x[0]])
    s = np.r_[0, np.linalg.norm(np.diff(x, axis=0), axis=1).cumsum()]
    u = np.linspace(0, s[-1], n, endpoint=not closed)
    return np.interp(u, s, x[:, 0]) + 1j * np.interp(u, s, x[:, 1])


def assess(l, D=data, n=2000):
    closed = l in "ABDOQP"
    t, y = aligned(sampleN(target(l), closed, n), sampleN(run(l, D, n)[-1], closed, n), closed)
    return list(metrics(t, y).values())


if __name__ == "__main__":
    trace = []
    D = dict(data)
    for l in sys.argv[1] if len(sys.argv) > 1 else "KGNBR":
        t = time.time()
        prior = assess(l, D)
        D, p, stats = improve(l, D, trace=trace)
        print(
            l,
            np.round(prior, 4),
            np.round(assess(l, D), 4),
            stats,
            check(l, D, 8192),
            "seconds",
            time.time() - t,
            flush=True,
        )
    np.savez("work/initial.npz", **D)
    with open("work/start.csv", "w") as f:
        csv.writer(f).writerows(trace)
