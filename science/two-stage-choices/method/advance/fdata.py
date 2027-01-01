import numpy as np, sys, re, pandas as pd

sys.path.insert(0, "..")
from carpet import feherdata, refs


def trials(text):
    keys = re.search(
        "Magic carpet (.) generally flies to Pink Mountain, and magic carpet (.) generally flies to Blue Mountain",
        text,
    ).groups()
    pink, blue, red, green = re.search(
        "Pink Mountain has genies (.) and (.), and Blue Mountain has genies (.) and (.)",
        text,
    ).groups()
    lamps = ((pink, blue), (red, green))
    for line in text.splitlines():
        if not line.startswith("You are presented"):
            continue
        ans = re.findall("<<(.)>>", line)
        if not ans:
            continue
        a = keys.index(ans[0])
        left = keys.index(re.search("magic carpets (.) and", line)[1])
        if len(ans) < 2:
            yield left, a, -1, -1, -1, -1
            continue
        state = int("end up on Blue" in line)
        b = lamps[state].index(ans[1])
        l = lamps[state].index(re.search("You see lamp (.) and", line)[1])
        reward = int(re.search("receive (.) coins", line)[1])
        yield left, a, state, l, b, reward


T = [np.array(list(trials(t))) for t in feherdata()]
ref = pd.read_csv("../feher_responses.csv")
ref["stage"] = [h for t in T for row in t for h in range(1 + int(row[2] >= 0))]
ref["other"] = refs("main", "8B-adapter")["feher2020humans"]
assert np.allclose(ref.Centaur70B, refs("main")["feher2020humans"])
if __name__ == "__main__":
    print(ref.query("participant<=4").groupby(["participant", "stage"]).mean().round(4))
    for t in T[:4]:
        a = t[t[:, 2] >= 0]
        print(
            len(t),
            a.mean(0),
            (a[:, 1] == a[:, 2]).mean(),
            (a[1:, 1] == a[:-1, 1]).mean(),
        )
