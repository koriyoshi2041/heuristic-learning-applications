"""Planar linkage kinematics by signed intersections of two circles."""

import numpy as np


def solve(adjacency, rest, pins, phase):
    """Return positions in batch, joint, angle, coordinate order."""
    rows = []
    for edges, coords, fixed in zip(adjacency, rest, pins):
        z = coords[:, 0].astype(float) + 1j * coords[:, 1].astype(float)
        paths = np.broadcast_to(z[:, None], (len(z), len(phase))).copy()
        paths[1] = z[0] + abs(z[1] - z[0]) * np.exp(1j * phase)
        for j in range(2, len(z)):
            if fixed.ravel()[j]:
                continue
            a, b = np.flatnonzero(edges[j, :j])
            vector = paths[b] - paths[a]
            span = abs(vector)
            r, s = abs(z[j] - z[a]), abs(z[j] - z[b])
            sign = np.sign(((z[j] - z[a]) / (z[b] - z[a])).imag)
            along = (r * r - s * s + span * span) / (2 * span)
            rise = np.sqrt((r - along) * (r + along))
            paths[j] = paths[a] + vector / span * (along + 1j * sign * rise)
        rows.append(np.stack([paths.real, paths.imag], axis=-1))
    return np.stack(rows)
