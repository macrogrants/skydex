"""Compare the Gaia positions with the locations predicted from timing or RV curves."""

import numpy as np
from astropy.table import Table
from scipy.optimize import brentq


def wls(X, y, w):
    b = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    return b, (((y - X @ b) * w) ** 2).sum()


def jitter(X, y, err):
    dof = len(y) - X.shape[1]

    def score(s):
        return wls(X, y, 1 / np.hypot(err, s))[1] - dof

    return 0.0 if score(0) <= 0 else brentq(score, 0, 500)


def pmdata():
    T = Table.read("pm_ASTROMETRY.xml", format="votable")
    H = Table.read("pm_PHOTOMETRY.xml", format="votable")
    mag = {
        int(j): float(g)
        for j, g in zip(H["transit_id"], H["g_mag"], strict=True)
        if np.isfinite(g)
    }
    rows = []
    for r in T:
        if r["multipeak"] or r["blended"]:
            continue
        t, y, e, a, cf = [
            np.ma.asarray(r[k], dtype=float).filled(np.nan).ravel()
            for k in (
                "obs_time_tcb",
                "centroid_pos_al",
                "centroid_pos_error_al",
                "scan_pos_angle",
                "colour_factor_al",
            )
        ]
        use = (
            np.asarray(r["used_by_agis_al"]).ravel()
            & np.isfinite(t * y * e * a)
            & (e > 0)
        )
        if not use.any() or (tid := int(r["transit_id"])) not in mag:
            continue
        inv = 1 / e[use] ** 2
        angle = np.deg2rad(a[use])
        col = (
            np.average(np.nan_to_num(cf[use]), weights=inv) if len(cf) == len(e) else 0
        )
        rows.append(
            [
                (t[use].mean() + float(r["obs_time_bary_corr"])) / 86400e9 - 2739.375,
                np.average(y[use], weights=inv),
                inv.sum() ** -0.5,
                np.arctan2(np.sin(angle).mean(), np.cos(angle).mean()),
                float(r["parallax_factor_al"]),
                col,
                mag[tid],
                (tid >> 15) & 3,
            ]
        )
    return np.array(rows)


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
    sig = jitter(X, R[:, 1], R[:, 2])
    W = 1 / np.hypot(sig, R[:, 2])
    b, chi = wls(X, R[:, 1], W)
    resid = R[:, 1] - X @ b
    use = abs(resid - np.median(resid)) < 5 * 1.4826 * np.median(
        abs(resid - np.median(resid))
    )
    R = R[use]
    X = np.c_[base(R, style), R[:, 4]]
    sig = jitter(X, R[:, 1], R[:, 2])
    W = 1 / np.hypot(sig, R[:, 2])
    b, chi = wls(X, R[:, 1], W)
    return R, W, b[-1], sig


def ellipse(t, P, e, m0, w):
    M = m0 + 2 * np.pi * t / P
    E = M + np.sign(np.sin(M)) * 0.85 * e
    for _ in range(15):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    a = np.cos(E) - e
    b = np.sqrt(1 - e * e) * np.sin(E)
    return a * np.cos(w) - b * np.sin(w), a * np.sin(w) + b * np.cos(w)
