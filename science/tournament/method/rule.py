def choose(me, them, mode=0):
    """1 denotes defection. Never uses opponent identity or horizon."""
    n = len(me)
    if n == 0:
        return 0
    if mode == 1:
        return them[-1]
    if mode == 2:
        return int(n >= 2 and them[-1] and them[-2])
    if mode == 3:
        return int(sum(them) > 0)
    # Establish reciprocity before tolerating an isolated defection.
    if n <= 4:
        return them[-1]
    count = sum(them[-20:])
    if mode != 4 and n >= 12 and count >= 6:
        trial = reply = reject = accept = 0
        for j in range(max(1, n - 24), n):
            if me[j - 1]:
                reply += 1
                accept += 1 - them[j]
            else:
                trial += 1
                reject += them[j]
        if (
            trial >= 4
            and reject * 5 >= trial * 2
            and reply >= 2
            and accept * 4 >= reply
        ):
            return 1
        if n >= 20 and count >= 9:
            return 1
    if mode != 5 and count < 6:
        return int(them[-1] and them[-2])
    return them[-1]
