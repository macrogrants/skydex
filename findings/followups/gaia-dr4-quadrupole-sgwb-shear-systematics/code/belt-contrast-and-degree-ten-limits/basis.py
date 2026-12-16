from pathlib import Path
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.stats import chi2
from math import sqrt, pi, factorial

np.set_printoptions(precision=4, suppress=True, linewidth=160)
G = np.array(
    [
        [-0.054875560416, -0.873437090235, -0.483835015549],
        [0.494109427876, -0.44482962996, 0.746982244497],
        [-0.867666149019, -0.198076373431, 0.455983776175],
    ]
)
a = np.radians(23.4392911)
E = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]])


def tri(l, b):
    l, b = np.radians(l), np.radians(b)
    e = np.c_[-np.sin(l), np.cos(l), 0 * l]
    u = np.c_[np.cos(b) * np.cos(l), np.cos(b) * np.sin(l), np.sin(b)]
    return u, e, np.cross(u, e)


def vsh(u, e, n, L=2, R=np.eye(3), gal=True):
    # project gradient and rotated gradient of each normalized scalar harmonic
    D = np.empty((len(u), 2, 2 * L * (L + 2)))
    D[:, 0, :6] = np.c_[e, n]
    D[:, 1, :6] = np.c_[n, -e]
    if gal:
        D[:, :, :3] = D[:, :, :3] @ G.T
    if L == 1:
        return D
    xyz = u @ R.T
    z = xyz[:, 2]
    l = np.arctan2(xyz[:, 1], xyz[:, 0])
    c = np.hypot(*xyz[:, :2].T)
    east = np.c_[-np.sin(l), np.cos(l), l * 0] @ R
    A = (east * e).sum(1)
    B = (east * n).sum(1)
    pmm = np.ones_like(l)
    for m in range(L + 1):
        if m:
            pmm *= -(2 * m - 1) * c
        co, si = np.cos(m * l), np.sin(m * l)
        prev = 0
        p = pmm
        for h in range(m, L + 1):
            if h >= 2:
                k = sqrt(
                    (2 if m else 1)
                    * (2 * h + 1)
                    * factorial(h - m)
                    / (4 * pi * factorial(h + m) * h * (h + 1))
                )
                dl = k * m * p / c
                db = k * ((h + m) * prev - h * z * p) / c
                j = 2 * (h * h - 1) + max(0, 2 * m - 1)
                for off, x, y in [(0, -dl * si, db * co)] + (
                    [(1, -dl * co, -db * si)] if m else []
                ):
                    d = A * x - B * y
                    f = B * x + A * y
                    D[:, 0, j + off] = f
                    D[:, 1, j + off] = -d
                    D[:, 0, j + off + 2 * h + 1] = d
                    D[:, 1, j + off + 2 * h + 1] = f
            prev, p = p, ((2 * h + 1) * z * p - (h + m) * prev) / (h - m + 1)
    return D


def load(count):
    p = next(Path("findings").rglob("cells_" + str(count) + "*.csv"))
    tab = np.genfromtxt(p, delimiter=",", names=True)

    def col(*ks):
        return np.array([tab[k] for k in ks]).T

    if count == 639:
        u, e, n = tri(tab["l_deg"], tab["b_deg"])
        u, e, n = [v @ G for v in (u, e, n)]
        Y = col("pml_uas_yr", "pmb_uas_yr")
        S = col("el_uas_yr", "eb_uas_yr")
    else:
        u, e, n = tri(tab["ra_deg"], tab["dec_deg"])
        Y = col("pmra_uas_yr", "pmdec_uas_yr")
        S = col("epmra_uas_yr", "epmdec_uas_yr")
    return u, e, n, Y.ravel(), S.ravel(), abs(tab["bet_ecl_deg"])


def kernel(u, e, n, y, s, b, amp=3.705, tc=9.84, nug=0.735):
    dist = np.degrees(np.arccos(np.clip(u @ u.T, -1, 1)))
    T = np.stack((e, n), axis=1).reshape(-1, 3)
    K = np.repeat(np.repeat(np.exp(-dist / tc), 2, 0), 2, 1) * (T @ T.T)
    f = np.repeat(np.broadcast_to(np.sqrt(amp), b.shape), 2)
    return K * f[:, None] * f[None, :] + np.diag(s * s + nug)


def fit(X, y, C, mask):
    i = np.flatnonzero(np.repeat(mask, 2))
    V = cho_solve(cho_factor(C[np.ix_(i, i)]), X[i]).T
    cv = np.linalg.inv(V @ X[i])
    H = np.zeros((len(cv), len(y)))
    H[:, i] = cv @ V
    return H


def stat(H, y, C):
    a = H @ y
    v = H @ C @ H.T
    t = a @ np.linalg.solve(v, a)
    return np.r_[a, np.sqrt(v.diagonal()), t, chi2.sf(t, len(a))]


def tests(dat, C, L=2, verbose=False):
    u, e, n, y, s, b = dat
    X = vsh(u, e, n, L, E).reshape(len(y), -1)
    H = fit(X, y, C, b >= 0)
    print("L", L, "g", stat(H[:3], y, C)[:6], "all Q", stat(H[6:16], y, C)[-2:])
    for a in [15, 20, 25, 30, 35, 40, 45] if verbose else [30]:
        h = fit(X, y, C, b < a)
        k = fit(X, y, C, b >= a)
        print(
            a,
            "belt,out,diff s22",
            *[stat(q[14:15], y, C)[:2] for q in (h, k, h - k)],
            "S p",
            *[round(stat(q[11:16], y, C)[-1], 5) for q in (h, k, h - k)],
        )
    return H


def hemi(dat, C):
    u, e, n, y, s, b = dat
    X = vsh(u, e, n, 1).reshape(-1, 6)
    x = (u @ G[0] > 0).repeat(2)[:, None]
    M = np.c_[X * x, X * (~x)]
    for mask in [b < 30, b >= 45, b >= 0]:
        for V in (np.diag(s * s), C):
            H = fit(M, y, V, mask)
            k = H[:1] - H[6:7]
            print("contrast", mask.sum(), stat(k, y, C))


if __name__ == "__main__":
    for k in [639, 690, 436]:
        dat = load(k)
        C = kernel(*dat)
        print(k)
        tests(dat, C, verbose=k == 690)
        hemi(dat, C)
        if k == 690:
            for L in [3, 4, 6, 10]:
                tests(dat, C, L)
