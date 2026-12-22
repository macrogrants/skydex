"""Project Doppelgänger. Transit reduction and original orbit-screen functions."""

import numpy as np, pandas as pd
from scipy.optimize import minimize_scalar


def arr(s):
    if not isinstance(s, str):
        return np.array([])
    return np.fromstring(
        s.strip("()").replace("true", "1").replace("false", "0"), sep=","
    )


def visits(path, i, split="train"):
    a = pd.read_csv(path, dtype={"transit_id": str, "source_id": str})
    assert set(a.source_id) == {str(i)}
    when = a.obs_time_tcb.map(lambda s: np.nanmedian(arr(s))) / 8.64e13
    if split != "all":
        a = a[(when >= 9 * 365.25) == (split == "test")]
    out = []
    for r in a.itertuples():
        y, err, ang, t, used = map(
            arr,
            [
                r.centroid_pos_al,
                r.centroid_pos_error_al,
                r.scan_pos_angle,
                r.obs_time_tcb,
                r.used_by_agis_al,
            ],
        )
        if min(map(len, [y, err, ang, t])) != 10:
            continue
        ok = (
            np.isfinite(y + err + ang + t) & (err > 0) & (err < 5) & (np.arange(10) > 0)
        )
        agis = (used == 1) if len(used) == 10 else np.zeros(10, bool)
        flag = (ok & agis).sum() >= 3
        if flag:
            ok &= agis
        if ok.sum() < 3:
            continue
        ok &= abs(y - np.median(y[ok])) < 5 * err + 0.4
        if ok.sum() < 3:
            continue
        w = err[ok] ** -2
        avg = lambda v: np.average(v[ok], weights=w)
        out.append(
            [
                r.transit_id,
                (avg(t) + r.obs_time_bary_corr) / 8.64e13 - 7.5 * 365.25,
                np.angle(np.average(np.exp(1j * np.radians(ang[ok])), weights=w)),
                r.parallax_factor_al,
                avg(y),
                np.sqrt(1 / w.sum() + 0.08**2),
                ok.sum(),
                r.ac_rate,
                r.g_mag,
                r.blended,
                r.multipeak,
                flag,
            ]
        )
    return (
        pd.DataFrame(
            out,
            columns="transit_id t theta pf y sigma nccd ac g blend multi agis".split(),
        )
        .dropna(subset=["t", "theta", "pf", "y", "sigma"])
        .sort_values("t")
        .drop_duplicates("transit_id")
        .reset_index(drop=True)
    )


def xy(t, p, t0, e):
    m = 2 * np.pi * (t - t0) / p
    E = m.copy()
    for _ in range(12):
        E -= (E - e * np.sin(E) - m) / (1 - e * np.cos(E))
    return np.cos(E) - e, np.sqrt(1 - e**2) * np.sin(E)


def design(t, a, pf):
    s, c = np.sin(a), np.cos(a)
    return np.column_stack([s, c, t * s / 365.25, t * c / 365.25, pf])


def extra(t, a, x):
    X, Y = xy(t, *x)
    s, c = np.sin(a), np.cos(a)
    return np.column_stack([X * c, X * s, Y * c, Y * s])


def fit(A, y, w):
    b = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)[0]
    res = (y - A @ b) * w
    return b, res, res @ res


def axis(b):
    return np.linalg.svd(b.reshape(2, 2), compute_uv=False)[0]


# Weighted four-parameter circular orbit after projecting out the five astrometric terms.
def scan(t, a, A, y, w, over=6, pmin=2):
    Q = np.linalg.qr(A * w[:, None])[0]
    v = y * w - Q @ (Q.T @ (y * w))
    span = np.ptp(t)
    freq = np.arange(1 / span, 1 / pmin, 1 / (over * span))
    h = np.c_[np.cos(a), np.sin(a)] * w[:, None]
    vals = []
    for i in range(0, len(freq), 400):
        ph = 2 * np.pi * freq[i : i + 400, None] * t
        H = np.concatenate(
            [h * np.cos(ph)[:, :, None], h * np.sin(ph)[:, :, None]], axis=2
        )
        H -= Q @ (Q.T @ H)
        proj = H.transpose(0, 2, 1) @ v
        vals.extend(
            np.sum(
                proj
                * np.linalg.solve(
                    H.transpose(0, 2, 1) @ H + 1.0e-12 * np.eye(4), proj[:, :, None]
                )[:, :, 0],
                axis=1,
            )
        )
    vals = np.array(vals)
    j = vals.argmax()
    alt = np.where(abs(freq - freq[j]) * span > 1.2, vals, -1).argmax()
    return 1 / freq[j], vals[j], 1 / freq[alt], vals[alt], len(freq)


def arrays(d):
    t, a, pf, y, sig, g, ac = [
        d[k].to_numpy(float) for k in ("t", "theta", "pf", "y", "sigma", "g", "ac")
    ]
    # diagonal approximation to shared 0.08 mas day term
    n = np.unique(np.floor(t), return_inverse=True, return_counts=True)
    w = 1 / np.sqrt(sig**2 + 0.08**2 * (n[2][n[1]] - 1))
    A = design(t, a, pf)
    dt = t / 365.25
    S = np.c_[np.cos(2 * a), np.sin(2 * a), np.cos(3 * a), np.sin(3 * a)]
    C = np.c_[A, S]
    D = np.c_[C, S[:, 2:] * dt[:, None]]
    V = np.c_[A, dt**2 * np.cos(a), dt**2 * np.sin(a)]
    gm = np.nanmedian(g)
    F = np.c_[A, np.nan_to_num(g - gm)[:, None] * A[:, :2], np.nan_to_num(ac)]
    return t, a, y, w, [A, C, D, V, F]


# Original training search with alternative periods, nuisance terms and season splits.
def diagnostics(d):
    t, a, y, w, M = arrays(d)
    A = M[0]
    span = np.ptp(t)
    r0 = fit(A, y, w)[1]
    scale = max(1, 1.4826 * np.median(abs(r0 - np.median(r0))))
    w *= np.minimum(1, 4.5 * scale / np.maximum(abs(r0), 1e-6))
    p, gain, alt, g2, n = scan(t, a, A, y, w)

    def local(f):
        return fit(np.c_[A, extra(t, a, [1 / f, 0, 0])], y, w)[2]

    p = (
        1
        / minimize_scalar(
            local,
            method="bounded",
            bounds=(max(1 / p - 0.22 / span, 1 / span), min(0.5, 1 / p + 0.22 / span)),
            options={"xatol": 1e-10},
        ).x
    )
    M += [np.c_[A, extra(t, a, [q, 0, 0])] for q in [p, alt, p / 2, p * 2, 365.25]]
    models = [fit(m, y, w) for m in M]
    b, r, c = models[5]
    cs = np.array([l[2] for l in models])
    blocks = np.unique(np.floor(t))
    season = np.floor((t - t.min()) / 182.625)
    cv = []
    for j in np.unique(season):
        k = season == j
        if (~k).sum() < 16:
            continue
        cv.append(
            [
                np.sum(np.minimum(100, ((y - m @ fit(m, y, w * ~k)[0]) * w * k) ** 2))
                for m in M
            ]
        )
    cv = np.array(cv).reshape((-1, len(M)))
    var = max(1, c / (len(d) - 9))
    delta = (min(cs[:5]) - c) / var
    lod = int(len(np.unique(np.round(a, 1))))
    return dict(
        P=p,
        alt=alt,
        axis=axis(b[-4:]),
        plx=b[4],
        gain=(cs[0] - c) / var,
        delta=delta,
        alias=(min(cs[6:]) - c) / var,
        days=len(blocks),
        angles=lod,
        nfreq=n,
        span=span,
        scale=scale,
        noise=np.median(1 / w),
        rchi=c / (len(d) - 9),
        maxres=np.max(abs(r)),
        cv_adv=np.min(cv.sum(0)[:5]) - cv.sum(0)[5],
        wins=int((cv[:, 0] > cv[:, 5]).sum()),
        folds=len(cv),
        coeff=[l[0].tolist() for l in models],
        chi=cs.tolist(),
        cv=cv.tolist(),
        nclip=int((abs(r0) > 4.5 * scale).sum()),
    )


# Score predictions without refitting on later observations.
def score(x, d):
    t, a, y, w, M = arrays(d)
    M[4][:, 5:7] = np.nan_to_num(d.g.values - x["gm"])[:, None] * M[0][:, :2]
    M.extend(
        [
            np.c_[M[0], extra(t, a, [p, 0, 0])]
            for p in [x["P"], x["alt"], x["P"] / 2, 2 * x["P"], 365.25]
        ]
    )
    pred = np.array([m @ b for m, b in zip(M, x["coeff"])])
    _, j, n = np.unique(np.floor(t), return_inverse=True, return_counts=True)
    r = np.minimum(((y - pred) * w) ** 2, 100)
    s = (r / n[j]).sum(1)
    adv = np.bincount(j, (r[0] - r[5]) / n[j])
    return [
        s[0] - s[5],
        min(np.delete(s, 5)) - s[5],
        len(n) >= 4 and sum(adv > 0) > len(n) / 2,
    ]


def scancurve(a):
    angles = np.arange(0, 180, 2)
    h = np.cos(a[:, None] - np.radians(angles))
    return np.column_stack(
        [h * np.exp(-0.25 * (r * h) ** 2) for r in [1, 2, 3, 4, 6, 9, 12]]
    )


def pick(X, H, y, w):
    Q = np.linalg.qr(X * w[:, None])[0]
    M = H * w[:, None]
    M -= Q @ (Q.T @ M)
    return np.argmax((M.T @ (y * w)) ** 2 / np.maximum(1e-14, (M * M).sum(0)))
