from records import *


def games(text):
    for block in text.split("You are playing a new game")[1:]:
        left, right = re.search("between Option (.) and Option (.)\\.", block).groups()
        payoff = tuple(int(x) for x in re.findall("then you win (\\d+) points", block))
        trials = [
            (int(a == right), int(b == right), int(r), int(q))
            for a, b, r, q in re.findall(
                "chose Option <<(.)>> and the other player chose Option (.)\\. Thus, you won (\\d+) points and the other player won (\\d+) points",
                block,
            )
        ]
        assert len(trials) == 10
        yield payoff, trials


if __name__ == "__main__":
    from collections import Counter

    hist = Counter()
    for i, text in enumerate(records("akata")[:40]):
        for p, trials in games(text):
            hist[p, "first", trials[0][0]] += 1
            for (a, b, r, q), (c, *_) in zip(trials, trials[1:]):
                hist[p, (a, b, r, q), c] += 1
    for p in sorted(set(a[0] for a in hist)):
        for a in sorted(set(str(b) for k, b, i in hist if k == p)):
            print(
                p,
                a,
                [
                    sum(
                        v
                        for (k, b, i), v in hist.items()
                        if k == p and str(b) == a and i == c
                    )
                    for c in [0, 1]
                ],
            )
