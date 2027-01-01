"""A streaming predictor. Input side: +1 right, -1 left. Read feedback after calling predict()."""

from math import exp


class Predictor:
    def __init__(
        self, mode="both", decay=0.8, step=0.2, bonus=0.5, weight=1.5, offset=-0.3
    ):
        self.mode = mode
        self.decay = decay
        self.step = step
        self.bonus = bonus
        self.weight = weight
        self.offset = offset
        self.trace = 0.0
        self.last_win = 0
        self.bias = {-1: 0.0, 1: 0.0}

    def estimate(self, side):
        # trace and last_win end at t-2, side is the dry port at t-1
        z = self.offset + side * (self.weight * self.trace + self.bonus * self.last_win)
        if self.mode == "feedback_only":
            z = 0.0
        if self.mode != "fixed":
            z += self.bias[side]
        return 1 / (1 + exp(-z))

    def learn(self, side, reward, observed=None):
        if observed is not None:
            assert reward == 0
            delta = self.step * (int(observed == side) - self.estimate(side))
            self.bias[side] += delta
            if self.mode == "shared":
                self.bias[-side] += delta
        self.trace = self.decay * self.trace + (1 - self.decay) * side
        self.last_win = side * reward
