import numpy as np, csv
from scipy.optimize import least_squares
from scipy.special import voigt_profile
from pathlib import Path


def rows(name):
    return list(csv.DictReader(open(name + ".csv", encoding="utf-8-sig")))


def arr(r, k):
    return np.fromstring(r[k].strip("()"), sep=",")


def along():
    data = []
    for r in rows("ASTROMETRY"):
        k = np.array(
            [x.strip() == "true" for x in r["used_by_agis_al"].strip("()").split(",")]
        )
        if not k.any():
            continue
        w = arr(r, "centroid_pos_error_al")[k] ** -2

        def mean(key):
            return np.average(arr(r, key)[k], weights=w)

        data.append(
            [
                (mean("obs_time_tcb") + float(r["obs_time_bary_corr"])) / 86400e9,
                np.radians(mean("scan_pos_angle")),
                float(r["parallax_factor_al"]),
                mean("centroid_pos_al"),
                w.sum() ** -0.5,
            ]
        )
    return np.array(sorted(data)).T


def ellipse(t, P, e, T):
    M = (t - T) * 2 * np.pi / P
    E = M.copy()
    for _ in range(16):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return np.cos(E) - e, np.sin(E) * np.sqrt(1 - e * e)


def wave(t, P, e, T, w):
    x, y = ellipse(t, P, e, T)
    return (x * np.cos(w) - y * np.sin(w)) / np.hypot(x, y) + e * np.cos(w)


def coeff(t, psi, pf, P, e, T):
    x, y = ellipse(t, P, e, T)
    s, c = np.sin(psi), np.cos(psi)
    dt = (t - 2739.375) / 365.25
    return np.stack([s, c, dt * s, dt * c, pf, c * x, s * x, c * y, s * y], -1)


def elements(h):
    A, B, F, G = h[..., 5:].T
    u = np.hypot(A + G, B - F)
    v = np.hypot(A - G, B + F)
    a = (u + v) * 0.5
    i = np.arccos((u - v) / (u + v))
    w = 0.5 * (np.arctan2(B - F, A + G) - np.arctan2(B + F, A - G))
    return a, i, w % np.pi


def skyfit(data, floor=0.05, full=False):
    t, p, pf, y, s = data
    err = np.hypot(s, floor)

    def model(z, detail=False):
        X = coeff(t, p, pf, *z) / err[:, None]
        h = np.linalg.lstsq(X, y / err, rcond=None)[0]
        r = y / err - X @ h
        if detail:
            return np.r_[z, h], r
        return r

    sol = least_squares(
        model,
        [1750, 0.75, 3440],
        bounds=([900, 0.05, 3100], [3200, 0.94, 3750]),
        xtol=1e-12,
    )
    z, r = model(sol.x, True)
    return z, r


def spectra():
    out = []
    lam = 846 + np.arange(961) * 0.025
    centers = np.array([850.036, 854.444, 866.452])
    for r in rows("SPECTRUM_RVS"):
        y = arr(r, "flux")
        err = arr(r, "flux_error")

        def solve(lines, sig=0.037, gam=0.04):
            pieces = []
            for l in lines:
                q = lam - centers[l]
                k = (abs(q) < 0.37) & np.isfinite(y + err) & (err > 0)
                pieces.append((q[k], y[k], err[k], centers[l]))

            def fun(x):
                v = x[0]
                out = []
                for q, f, e, l in pieces:
                    L = voigt_profile(q - l * v / 299792.458, sig, gam)
                    W = np.c_[np.ones(len(q)), q, L] / e[:, None]
                    out.extend(f / e - W @ np.linalg.lstsq(W, f / e, rcond=None)[0])
                return np.array(out)

            o = least_squares(fun, [10.0], bounds=(-55, 75))
            return o.x[0], 1 / np.linalg.norm(o.jac)

        out.append(
            [
                float(r["obs_time_rv"]),
                *solve(range(3)),
                solve([1])[0],
                solve([2])[0],
                solve(range(3), 0.044, 0.068)[0],
            ]
        )
    return np.array(sorted(out)).T
