"""Offline, exploratory analysis of WDJ173914.83+074900.62 only."""

import numpy as np
import pandas as pd
from pathlib import Path
from scipy.optimize import brentq, least_squares
from search import arrays, diagnostics, fit, extra, axis, score, scancurve, pick

HERE = Path(__file__).resolve().parent


def free_fit(v, seed):
    """Profile over linear astrometric and Thiele-Innes coefficients."""
    t, a, y, w, m = arrays(v)

    def model(par):
        period, phase, e = par
        return fit(np.c_[m[0], extra(t, a, [period, period * phase, e])], y, w)

    solves = [
        least_squares(
            lambda u: model(u)[1],
            [seed, ph, 0.3],
            bounds=([seed * 0.96, -2, 0], [seed * 1.04, 3, 0.9]),
            ftol=1e-12,
            xtol=1e-12,
        )
        for ph in np.arange(8) / 8
    ]
    period, phase, e = min(solves, key=lambda r: r.cost).x
    coeff, _, cost = model([period, phase, e])
    return [period, phase * period, e], coeff, cost


def audit(d, h):
    p = diagnostics(d)
    p["gm"] = d.g.median()
    t, a, y, w, M = arrays(h)
    B = np.c_[M[0], extra(t, a, [p["P"], 0, 0])]
    _, j, n = np.unique(np.floor(t), return_inverse=True, return_counts=True)
    ll = lambda r: np.minimum((w * (y - r)) ** 2, 100) / n[j]
    adv = np.bincount(j, ll(M[0] @ p["coeff"][0]) - ll(B @ p["coeff"][5]))
    print(
        "train, later, P, gains, day scores",
        len(d),
        len(h),
        p["P"],
        score(p, h),
        adv,
        adv.sum() - adv.max(),
    )
    return p, adv


def scramble(d):
    # Source-specific null with sign-symmetric residuals, preserving time/angle and point variance.
    t, a, y, w, m = arrays(d)
    Q = np.linalg.qr(m[0] * w[:, None])[0]
    freq = np.arange(1 / np.ptp(t), 0.5, 1 / (6 * np.ptp(t)))
    phase = 2 * np.pi * freq[:, None] * t
    B = (
        np.stack(
            [
                np.cos(a) * np.cos(phase),
                np.sin(a) * np.cos(phase),
                np.cos(a) * np.sin(phase),
                np.sin(a) * np.sin(phase),
            ],
            axis=-1,
        )
        * w[None, :, None]
    )
    B -= Q @ (Q.T @ B)
    U = np.linalg.qr(B)[0].transpose(0, 2, 1).reshape(-1, len(t))
    rng = np.random.default_rng(2563)
    r = fit(m[0], y, w)[1]
    for length in [1, 10, 30, 90]:
        days, k = np.unique(np.floor(t / length), return_inverse=True)
        E = r[:, None] * rng.choice([-1.0, 1.0], size=(len(days), 4096))[k]
        E = np.column_stack([r, E])
        E -= Q @ (Q.T @ E)
        E /= np.linalg.norm(E, axis=0)
        values = []
        for j in range(0, E.shape[1], 128):
            H = U @ E[:, j : j + 128]
            values.append((H.reshape(len(freq), 4, -1) ** 2).sum(axis=1).max(axis=0))
        values = np.hstack(values)
        print(
            "block length, occupied blocks, real max, draws >= real, 99th percentile",
            length,
            len(days),
            values[0],
            sum(values[1:] >= values[0]),
            np.quantile(values[1:], 0.99),
        )


def halves(u):
    def select(label):
        return u.assign(y=u[label], sigma=np.sqrt(u[label + "Var"] + 0.08**2))

    difference = u.assign(y=u.odd - u.even, sigma=np.sqrt(u.oddVar + u.evenVar))
    return select("odd"), select("even"), difference


def diffcheck(diff, params, b):
    t, a, y, w, m = arrays(diff)
    X = m[0]
    H = extra(t, a, params)
    Q = np.linalg.qr(X * w[:, None])[0]
    Z = H * w[:, None]
    Z -= Q @ (Q.T @ Z)
    R = fit(X, y, w)[1]
    motion = Z @ b[-4:]
    aligned = (motion @ R) ** 2 / (motion @ motion)
    U = np.linalg.qr(Z)[0]
    gain = np.sum((U.T @ R) ** 2)
    blocks, idx = np.unique(np.floor(t / 10), return_inverse=True)
    rng = np.random.default_rng(1739)
    flips = rng.choice([-1, 1], (32768, len(blocks)))[:, idx]
    replay = ((flips @ (U * R[:, None])) ** 2).sum(1)
    print(
        "Odd-even gain, component parallel to fit, 10-day flips >= gain / 32768",
        gain,
        aligned,
        (replay >= gain - 1.0e-8).sum(),
    )


def static(d, h, p):
    t, a, y, w, M = arrays(d)
    th, ah, yh, wh, N = arrays(h)
    H = scancurve(a)
    k = pick(M[0], H, y, w)
    C = np.c_[M[0], H[:, k]]
    Ch = np.c_[N[0], scancurve(ah)[:, k]]
    e2 = ((yh - Ch @ fit(C, y, w)[0]) * wh) ** 2
    orbit = np.c_[N[0], extra(th, ah, [p["P"], 0, 0])]
    e1 = ((yh - orbit @ p["coeff"][5]) * wh) ** 2
    _, idx, n = np.unique(np.floor(th), return_inverse=True, return_counts=True)
    print(
        "Orbit advantage over static fit",
        np.sum((np.minimum(e2, 100) - np.minimum(e1, 100)) / n[idx]),
    )
    sig = extra(t, a, [p["P"], 0, 0]) @ np.array(p["coeff"][5][5:])
    j = pick(M[0], H, sig, w)
    print(
        "Training signal fraction captured by best static term",
        1 - fit(np.c_[M[0], H[:, j]], sig, w)[2] / fit(M[0], sig, w)[2],
    )


def run(replays=True):
    u = pd.read_csv(HERE / "transits.csv", dtype={"transit_id": str})
    d, h = u[~u.test], u[u.test]
    print("Visits, multiple-peak, blended", len(u), u.multi.sum(), u.blend.sum())
    p, adv = audit(d, h)
    print("Training normalized gain, clips", p["gain"], p["nclip"])
    static(d, h, p)
    o, e, diff = halves(u)
    po, ao = audit(o[~o.test], e[e.test])
    pe, ae = audit(e[~e.test], o[o.test])
    params, b, c = free_fit(u, p["P"])
    print("P, t0, e, a0, parallax, cost", params, axis(b[-4:]), b[4], c)
    diffcheck(diff, params, b)
    f = (axis(b[-4:]) / b[4]) ** 3 / (params[0] / 365.25) ** 2
    print("Astrometric mass function if secondary is dark", f)
    for mass in [0.262, 0.284, 0.305, 0.6]:
        print(
            "Primary, secondary if dark",
            mass,
            brentq(lambda m: m**3 / (m + mass) ** 2 - f, 0.001, 3),
        )
    for key, g in [("training", d), ("all", u)]:
        fit0 = diagnostics(g)
        print(
            key,
            "circular period, baseline and circular weighted residual sums",
            fit0["P"],
            fit0["chi"][0],
            fit0["chi"][5],
        )
        if replays:
            scramble(g)
    print("Delete one half-year at a time, 3-day buffer")
    ret = []
    for j in np.unique(np.floor((u.t - u.t.min()) / 182.625)):
        start = u.t.min() + j * 182.625
        left = u[(u.t < start - 3) | (u.t > start + 182.625 + 3)]
        ret.append(diagnostics(left)["P"])
    print(len(ret), min(ret), max(ret))
    return u, p, po, pe, np.vstack([adv, ao, ae])


if __name__ == "__main__":
    run()
