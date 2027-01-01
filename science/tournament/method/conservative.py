def choose(me, them, mode=0):
    n = len(me)
    if n == 0:
        return 0
    if them[-1]:
        return 1
    if n < 12 or not me[-2] or mode == 4:
        return 0
    help_count = refusals = double = 0
    for j in range(max(1, n - 48), n):
        if me[j - 1]:
            if them[j]:
                refusals += 1
            else:
                help_count += 1
        if j >= 2 and me[j - 1] and me[j - 2] and them[j]:
            double += 1
    if mode != 5 and double:
        return 0
    return int(help_count >= 4 and refusals == 0)
