"""Quadratic limb-darkened transit model by direct radial integration (numba; no compiled batman on grey).
For sky separation z (stellar radii) and radius ratio k, the blocked flux is the integral over annuli r in
[max(0, z-k), min(1, z+k)] of I(r) * 2 r * theta(r), theta = angular half-width of the annulus inside the planet disk,
normalised by pi (1 - u1/3 - u2/6). Midpoint rule with NR annuli; validated against batman (val_tmodel.py)."""
import numpy as np, numba
import os
NR = int(os.environ.get("TM_NR", "200"))
@numba.njit(cache=True, fastmath=False)
def flux_z(z, k, u1, u2):
    out = np.ones(z.size); norm = np.pi * (1.0 - u1 / 3.0 - u2 / 6.0)
    for i in range(z.size):
        zz = z[i]
        if zz >= 1.0 + k: continue
        lo = max(0.0, zz - k); hi = min(1.0, zz + k); dr = (hi - lo) / NR; s = 0.0
        for j in range(NR):
            r = lo + (j + 0.5) * dr
            if zz == 0.0: th = np.pi if r < k else 0.0
            elif r <= k - zz: th = np.pi
            else:
                c = (r * r + zz * zz - k * k) / (2.0 * r * zz)
                if c >= 1.0: th = 0.0
                elif c <= -1.0: th = np.pi
                else: th = np.arccos(c)
            mu = np.sqrt(max(0.0, 1.0 - r * r)); I = 1.0 - u1 * (1.0 - mu) - u2 * (1.0 - mu) ** 2
            s += I * 2.0 * r * th * dr
        out[i] = 1.0 - s / norm
    return out
def lc(t, t0, P, k, b, aR, u1, u2, exp_d=200 / 86400, ss=5):
    """Circular orbit; exposure integration by ss sub-samples."""
    off = (np.arange(ss) + 0.5) / ss - 0.5
    tt = (t[:, None] + off[None, :] * exp_d).ravel()
    ph = 2 * np.pi * (tt - t0) / P; inc = np.arccos(b / aR)
    x = aR * np.sin(ph); y = aR * np.cos(ph) * np.cos(inc); z = np.sqrt(x * x + y * y); z[np.cos(ph) < 0] = 1e3
    return flux_z(z, k, u1, u2).reshape(t.size, ss).mean(1)
