import numpy as np


def borrow(B, pop=True):
    """Similarity between each pair of taxa from their observed partners alone."""
    d = B.sum(1)
    W = (B / np.sqrt(d.clip(1))) @ B if pop else B @ B
    mass = W.diagonal()
    J = W / (mass[:, None] + mass - W).clip(1e-12)
    np.fill_diagonal(J, 0)

    def vote(p, s):
        K = J**p
        vote = (K @ B) / (s + K.sum(1)[:, None])
        return vote

    sparse = np.median(d) < 3
    broad = vote(2, 0.05)
    focused = vote(4, 1)
    V = broad if sparse else focused
    return V, broad, focused


def proposal(B):
    V, broad, focused = borrow(B)
    plain = borrow(B, False)[0]
    return dict(
        peer=V * V.T,
        broad=broad * broad.T,
        focused=focused * focused.T,
        raw=plain * plain.T,
        add=V + V.T,
    )
