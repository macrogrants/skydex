import numpy as np
from scipy.optimize import least_squares


def model(p, t):
    P, K, g, e, w, t0 = p
    M = 2 * np.pi * (t - t0) / P
    E = M.copy()
    for _ in range(8):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    th = np.arctan2(np.sqrt(1 - e**2) * np.sin(E), np.cos(E) - e)
    return g + K * (np.cos(th + w) + e * np.cos(w))


def solve(t, v):
    return least_squares(
        lambda z: model(z, t) - v,
        [260.76, 53, -49, 0.11, 0.60, 2513],
        bounds=([245, 0, -130, 0, -6.3, 2350], [275, 110, 50, 0.6, 6.3, 2680]),
        loss="soft_l1",
        f_scale=4,
    ).x
