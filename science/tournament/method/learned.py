def choose(me, them, mode=0):
    n = len(me)
    if not n:
        return 0
    # Start with TFT. Measure how the other side reacted to our last decisions.
    if not any(them):
        return 0
    if n >= 4 and mode != 4:
        trials = replies = rejects = accepts = 0
        for j in range(max(1, n - 36), n):
            if me[j - 1]:
                replies += 1
                accepts += 1 - them[j]
            else:
                trials += 1
                rejects += them[j]
        # Try a second refusal when a refusal was met with cooperation.
        # Require repeated evidence before extending the run.
        if replies >= 2 and accepts == replies and rejects >= 2:
            return 1
        if (
            replies >= 5
            and trials >= 5
            and accepts * trials + rejects * replies >= trials * replies * 0.8
            and rejects >= 4
        ):
            return 1
        if replies >= 8 and accepts * 2 >= replies and rejects >= 3:
            return 1
    if mode != 5 and n >= 6 and them[-1] and not me[-1]:
        if them[-4:] == [0, 1, 0, 1] and me[-4:] == [1, 0, 1, 0]:
            return 0
    return them[-1]
