from pathlib import Path

s = Path("second.cpp").read_text()
s = s[: s.index("int choose(")] + Path("v3.inc").read_text() + s[s.index("int act(") :]
Path("v3.cpp").write_text(
    s.replace("second_scores", "v3_scores")
    .replace("second_compare", "v3_compare")
    .replace("1000000+r", "21000000+r")
    .replace("9000000+r", "29000000+r")
)
