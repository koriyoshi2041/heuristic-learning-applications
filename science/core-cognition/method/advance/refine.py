from later import *


class Review(Late):
    def __init__(self, mode):
        super().__init__(mode)

    def forward(self, x, c, m, r, a, f, u, v):
        if self.mode == "count":
            m = m * 0
            r = r * 0
            u = u * 0
            v = v * 0
        if self.mode == "anon":
            m = m * 0
            r = r * 0
            u = u * 0
            v = v * 0
            f = f * 0
        return super().forward(x, c, m, r, a, f, u, v)


if __name__ == "__main__":
    import later

    later.Late = Review
    arr = allfeats(X[:150])
    for sp in sys.argv[1:]:
        fit(sp, arr, 23)
