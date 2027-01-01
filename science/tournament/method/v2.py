from pathlib import Path

s = Path("second.cpp").read_text()
s = (
    s[: s.index("int choose(")]
    + Path("variant.inc").read_text()
    + s[s.index("int act(") :]
)
Path("v2.cpp").write_text(
    s.replace("second_scores", "v2_scores")
    .replace("second_compare", "v2_compare")
    .replace("1000000+r", "11000000+r")
    .replace("9000000+r", "19000000+r")
)
