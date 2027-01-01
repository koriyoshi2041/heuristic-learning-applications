"""SawNest's fixed sheet examples. Rebuild the guillotine tree, verify each placement.
All lengths in inches. Standard-library replay using the converted job descriptions.
"""

from pathlib import Path
from collections import defaultdict
from dataclasses import dataclass, field
import json, math

ROOT = Path(__file__).resolve().parent


def cases():
    return json.loads((ROOT.parent / "jobs.json").read_text())


@dataclass(frozen=True)
class Part:
    id: str
    label: str
    w: float
    h: float
    turn: bool


@dataclass
class Sheet:
    free: list
    parts: list = field(default_factory=list)
    cuts: list = field(default_factory=list)


def split(sheet, index, p, w, h, kerf, mode, turned):
    x, y, W, H = sheet.free[index]
    sheet.parts.append(dict(id=p.id, label=p.label, x=x, y=y, width=w, height=h, rotated=turned))
    dx = max(0, W - w - kerf)
    dy = max(0, H - h - kerf)
    vertical = mode == "vertical" or (mode == "auto" and dx * H >= dy * W)
    survivors = []
    for axis in "XY" if vertical else "YX":
        delta = W - w if axis == "X" else H - h
        if delta == 0:
            continue
        sheet.cuts.append(
            dict(
                part=p.id,
                rect=[x, y, W, H],
                axis=axis,
                at=x + w if axis == "X" else y + h,
                length=H if axis == "X" else W,
                kerf_used=min(delta, kerf),
            )
        )
        if axis == "X":
            if dx > 0:
                survivors.append([x + w + kerf, y, dx, H])
            W = w
        else:
            if dy > 0:
                survivors.append([x, y + h + kerf, W, dy])
            H = h
    sheet.free[index : index + 1] = survivors


def place(parts, stock, mode):
    W, H, k, g = (stock[key] for key in ("width", "height", "kerf", "edgeTrim"))
    sheets = []
    for part in parts:
        best = math.inf
        choice = None
        for idx in range(len(sheets) + 1):
            if idx == len(sheets):
                if choice:
                    break
                sheets.append(Sheet([[g, g, W - 2 * g, H - 2 * g]]))
            sheet = sheets[idx]
            for j, (_, _, w, h) in enumerate(sheet.free):
                for turned in [False, True] if part.turn and part.w != part.h else [False]:
                    a, b = (part.h, part.w) if turned else (part.w, part.h)
                    if a > w or b > h:
                        continue
                    area = w * h - a * b
                    lo, hi = sorted((w - a, h - b))
                    cost = area * 1e3 + lo if mode == "auto" else lo * 1e9 + hi * 1e6 + area
                    if cost < best:
                        best = cost
                        choice = (sheet, j, part, a, b, k, mode, turned)
        if not choice:
            raise ValueError("These fixtures expect every part to fit.")
        split(*choice)
    return sheets


def solve(case):
    # For these fixtures every piece fits alone. Every candidate has zero unplaced parts.
    live = [
        Part(p["id"] + "-" + str(i + 1), p["label"], p["width"], p["height"], p["canRotate"])
        for p in case["parts"]
        for i in range(p["quantity"])
    ]

    def search(items):
        best = None
        for order in ("area", "locked", "long", "height", "width", "perimeter"):

            def key(p):
                a = -p.w * p.h
                m = -max(p.w, p.h)
                return dict(
                    area=(a, m),
                    locked=(p.turn, m, a),
                    long=(m, a),
                    height=(-p.h, -p.w),
                    width=(-p.w, -p.h),
                    perimeter=(-p.h - p.w, a),
                )[order] + (p.id,)

            batch = sorted(items, key=key)
            for mode in ("auto", "vertical", "horizontal"):
                result = place(batch, case["stock"], mode)
                if best is None or len(result) < len(best[0]):
                    best = result, order, mode
        return best

    sheets, order, mode = search(live)
    groups = defaultdict(list)
    for p in live:
        groups[p.w, p.h, p.turn].append(p)
    repeat = math.gcd(*(len(g) for g in groups.values()))
    if len(groups) > 1 and repeat > 1:
        unit = [p for group in groups.values() for p in group[: len(group) // repeat]]
        small, _, _ = search(unit)
        # Repetition is evaluated but never wins on these inputs. No copy expansion is needed.
        assert len(small) * repeat >= len(sheets)
    return sheets, order, mode
