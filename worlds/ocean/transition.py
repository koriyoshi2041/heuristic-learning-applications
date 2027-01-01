"""Check the change of preference between fixed and drifting apertures."""

from filters import fall, diam, speed, report, write

w = fall(diam, speed)
rows = [report("Enceladus", w, v) for v in [0.022, 0.0225, 0.023, 0.024, 0.025]]
assert rows[1]["any_fixed_upper"] < w.mean() < rows[3]["crown_lower"]
write("transition.csv", rows)
