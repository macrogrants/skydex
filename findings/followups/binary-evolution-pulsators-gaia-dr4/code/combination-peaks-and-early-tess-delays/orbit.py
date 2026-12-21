"""Compare the Gaia positions with the locations predicted from timing or RV curves."""

import sys
from pathlib import Path

# Use the parent velocity and position measurements, including their noise model.
sys.path.insert(
    0,
    str(
        Path(__file__).resolve().parents[4]
        / "code"
        / "binary-evolution-pulsators-gaia-dr4"
    ),
)
import analysis
import numpy as np


def base(R, style):
    t, y, e, a, p, h, g, fov = R.T
    s = np.sin(a)
    c = np.cos(a)
    u = t / 365.25
    light = 10 ** (-0.4 * (g - np.median(g)))
    d = light.mean() / light - 1
    X = np.c_[s, c, u * s, u * c]
    if style != "basic":
        X = np.c_[X, h * (g - g.mean()), d * s, d * c]
    if style == "angles":
        X = np.c_[X, np.sin(3 * a), np.cos(3 * a)]
    return X


def pre(R, style):
    X = np.c_[base(R, style), R[:, 4]]
    sig = analysis.jitter(X, R[:, 1], R[:, 2])
    W = 1 / np.hypot(sig, R[:, 2])
    b, chi = analysis.wls(X, R[:, 1], W)
    resid = R[:, 1] - X @ b
    use = abs(resid - np.median(resid)) < 5 * 1.4826 * np.median(
        abs(resid - np.median(resid))
    )
    R = R[use]
    X = np.c_[base(R, style), R[:, 4]]
    sig = analysis.jitter(X, R[:, 1], R[:, 2])
    W = 1 / np.hypot(sig, R[:, 2])
    b, chi = analysis.wls(X, R[:, 1], W)
    return R, W, b[-1], sig


def ellipse(t, P, e, m0, w):
    M = m0 + 2 * np.pi * t / P
    E = M + np.sign(np.sin(M)) * 0.85 * e
    for _ in range(15):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    a = np.cos(E) - e
    b = np.sqrt(1 - e * e) * np.sin(E)
    return a * np.cos(w) - b * np.sin(w), a * np.sin(w) + b * np.cos(w)


def profile(R, W, style, x, z, size):
    t, y, e, a, p, h, g, fov = R.T
    sx = np.sin(a)
    cx = np.cos(a)
    # Photocenter follows the luminous binary for a dark outer companion.
    Q = np.linalg.qr(base(R, style) * W[:, None])[0]
    B = np.c_[p, sx * x, cx * x, cx * z, -sx * z, y] * W[:, None]
    B -= Q @ (Q.T @ B)
    G = B.T @ B
    ref = G[-1, -1] - G[0, -1] ** 2 / G[0, 0]
    node = np.deg2rad(np.arange(0, 360, 0.5))
    cs = np.cos(node)
    sn = np.sin(node)
    inc = np.arange(1, 180)
    out = []
    for theta in inc:
        u = np.cos(np.deg2rad(theta))
        rad = size / np.sqrt(1 - u * u)
        N = np.stack(
            [np.ones_like(cs), rad * cs, rad * sn, rad * u * cs, rad * u * sn], 1
        )
        den = ((N @ G[:-1, :-1]) * N).sum(1)
        num = N @ G[:-1, -1]
        pi = np.maximum(0, num / den)
        chi = G[-1, -1] - pi * num - ref
        i = np.argmin(chi)
        free = np.array([[1, 0, 0, 0, 0], [0, 1, 0, u, 0], [0, 0, 1, 0, u]])
        mat = free @ G[:-1, :-1] @ free.T
        vec = free @ G[:-1, -1]
        b = np.linalg.solve(mat, vec)
        out.append(
            [
                theta,
                np.rad2deg(node[i]),
                pi[i],
                chi[i],
                b[0],
                np.hypot(*b[1:]),
                G[-1, -1] - b @ vec - ref,
            ]
        )
    return out
