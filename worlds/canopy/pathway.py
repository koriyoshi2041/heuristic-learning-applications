"""Independent geometry of a row containing a single altered leaf, plus a diagram."""

from canopy import HOME, alpha, ratio, c, opt, face, fork, f, sin, save, np
from html import escape

normal = (opt, opt)
rise = (opt, face)
v = (fork(4.0), face)
upright = (face, face)
base = (0.5 - c) / sin(90.0 - alpha)
slope = (np.sqrt(5.0) - 1.0) / 4.0
bent = (-33.0, -90.0, 75.0)


def lengths(pair):
    if len(pair) == 3:
        return np.array([0.5 - base, base, 0.5])
    return np.array([0.5, 0.5])


def coordinates(pair):
    delta = lengths(pair)
    X = np.r_[0.0, np.cumsum(delta * sin(90 - np.array(pair)))]
    Z = np.r_[0.0, np.cumsum(delta * sin(np.array(pair)))]
    return X - X[-2], Z - Z[-2]


cases = [
    ("A", normal, normal, "全林浅倾", "两半都倾斜 5.19°"),
    ("B", normal, rise, "一株抬起远端", "只动中央一片的右半边"),
    ("C", rise, rise, "全林抬起远端", "上游叶片挡住下游"),
    ("D", rise, v, "一株长成 V 形", "左半边也伸到光里"),
    ("E", v, v, "全林长成 V 形", "两边分摊同一束光"),
    ("F", bent, bent, "按影子折叶", "先竖直穿出阴影，再展开"),
]


def trace(row, N=5000):
    covered = []
    for i, pair in enumerate(row):
        gains = []
        X, Z = coordinates(pair)
        start = X * sin(alpha) + Z * sin(90.0 - alpha)
        for k, t in enumerate(pair):
            x = sin(t + alpha)
            L = lengths(pair)[k]
            p = i * c + start[k] + x * (np.arange(N) + 0.5) / N * L
            hit = np.ones(N, dtype=bool)
            for a, b in covered:
                hit &= (p < a) | (p > b)
            covered.append((p.min() - L * abs(x) / (2 * N), p.max() + L * abs(x) / (2 * N)))
            gains.append((hit, L * hit.mean() * f(4 * abs(x))))
        yield gains


def measure(bg, target):
    row = [bg] * 12
    row[6] = target
    vals = [sum(x[1] for x in g) for g in trace(row, 50000)]
    return vals[6], vals[7], vals[8], vals[4], sum(vals[6:]) - len(vals[6:]) * vals[4]


if __name__ == "__main__":
    rows = []
    for name, b in [
        ("shallow", normal),
        ("raised", rise),
        ("v", v),
        ("facing", upright),
        ("shadow_rule", bent),
    ]:
        for shape, t in [
            ("shallow", normal),
            ("raised", rise),
            ("v", v),
            ("facing", upright),
            ("shadow_rule", bent),
        ]:
            center, next1, next2, single, delta = measure(b, t)
            rows.append(
                dict(
                    background=name,
                    target=shape,
                    target_gain=center,
                    next_gain=next1,
                    next2_gain=next2,
                    regular_gain=single,
                    row_change=delta,
                )
            )
    assert abs(measure(rise, rise)[0] - c * f(4)) < 1e-5
    assert abs(measure(v, v)[0] - 0.33078202072770857) < 1e-5
    rule = (0.5 - base) * f(4 * slope) + (c - (0.5 - base) * slope) * f(4)
    assert abs(measure(v, bent)[0] - rule) < 1e-5
    assert abs(measure(bent, bent)[0] - rule) < 1e-5
    save("pathway.csv", rows)
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="991" viewBox="0 0 1060 991">',
        '<rect width="1060" height="991" fill="#F8F7F2"/>',
        '<g font-family="PingFang SC,Noto Sans CJK SC,sans-serif">',
    ]

    def text(x, y, s, size=16, color="#213938", weight=400):
        svg.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{escape(s)}</text>'
        )

    def line(x, y, xx, yy, col, width=1):
        svg.append(
            f'<path d="M{x:.2f} {y:.2f} L{xx:.2f} {yy:.2f}" fill="none" stroke="{col}" stroke-width="{width}" stroke-linecap="round"/>'
        )

    text(32, 48, "在永远的斜阳下，哪一片叶子能多分到光？", 28, weight=650)
    text(32, 84, "恒星仰角 15°　　直射光强为半饱和光强的 4 倍", 15)
    line(512, 77, 539, 77, "#007867", 7)
    text(553, 83, "受光", 15)
    line(613, 77, 640, 77, "#b4c5bd", 7)
    text(654, 83, "阴影", 15)
    line(721, 71, 761, 82, "#d38c1c", 3)
    line(750, 72, 761, 82, "#d38c1c", 3)
    line(746, 85, 761, 82, "#d38c1c", 3)
    text(775, 83, "入射光", 15)
    text(899, 83, "中央叶收益", 15)
    for i, (key, bg, t, name, sub) in enumerate(cases):
        y = 176 + i * 141
        line(32, y - 68, 1028, y - 68, "#dcded5")
        text(32, y - 3, key + "   " + name, 19, weight=600)
        text(32, y + 24, sub, 14, "#647570")
        row = [bg] * 11
        row[6] = t
        rays = list(trace(row))
        length = 96
        for j in range(4, 9):
            x = 551 + (j - 6) * length / ratio
            line(x, y, x, y + 54, "#c1c7b7", 1.7)
            X, Z = coordinates(row[j])
            for k, angle in enumerate(row[j]):
                mask = rays[j][k][0]
                cuts = np.r_[0, np.flatnonzero(np.diff(mask)) + 1, len(mask)]
                for u, w in zip(cuts[:-1], cuts[1:]):
                    p = length * lengths(row[j])[k] / len(mask)
                    xx, yy = x + length * X[k], y - length * Z[k]
                    dx, dy = p * sin(90 - angle), -p * sin(angle)
                    color = "#007867" if mask[u] else "#b4c5bd"
                    line(
                        xx + u * dx,
                        yy + u * dy,
                        xx + w * dx,
                        yy + w * dy,
                        color,
                        8 if j == 6 else 5.3,
                    )
            if j == 6:
                svg.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#d38c1c"/>')
        text(897, y + 7, f"{measure(bg, t)[0]:.4f}", 25, "#006254", 600)
    text(
        32,
        976,
        "模型剖面图　·　所有叶片长度相同。橙色点是中央叶的固定支点。收益按单位叶面积的饱和值归一化。",
        14,
        "#647570",
    )
    svg.append("</g></svg>")
    (HOME / "光照.svg").write_text("".join(svg), encoding="utf-8")
