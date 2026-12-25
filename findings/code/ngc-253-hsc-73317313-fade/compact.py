"""Common capped two-sector models. Actual irradiation radius for each sector uses full central power."""

import numpy as np
from scipy.constants import au, sigma
from thermal import dataset, design, year


def capped(M, y, limit, red=None):
    # convex quadratic per pair. Candidates are the unconstrained stationary point, each axis, or x+y=limit.
    d = M.T @ y
    C = M.T @ M
    v = np.diag(C)
    det = v[:, None] * v[None, :] - C * C
    x = (d[:, None] * v[None, :] - C * d[None, :]) / np.maximum(det, 1e-50)
    gain = x * d[:, None] + x.T * d[None, :]
    cap = np.minimum.outer(limit, limit)
    if red is not None:
        cap = np.minimum(cap, np.maximum.outer(red, red))
    gain[
        (x < 0) | (x.T < 0) | (det <= 1.0e-12 * v[:, None] * v[None, :]) | (x + x.T > cap)
    ] = -np.inf
    a = np.clip(d / np.maximum(v, 1e-50), 0, limit)
    if red is not None:
        a = np.minimum(a, red)
    single = a * (2 * d - v * a)
    i = single.argmax()
    best = np.zeros(len(d))
    best[i] = a[i]
    score = single[i]
    if gain.max() > score:
        i, j = np.unravel_index(gain.argmax(), gain.shape)
        score = gain[i, j]
        best *= 0
        best[i], best[j] = x[i, j], x[j, i]
    norm = v[:, None] + v[None, :] - 2 * C
    diff = d[:, None] - d[None, :] + cap * (v[None, :] - C)
    x = np.clip(diff / np.maximum(norm, 1e-50), 0, cap)
    gain = cap * (2 * d[None, :] - cap * v[None, :]) + x * (2 * diff - norm * x)
    if gain.max() > score:
        i, j = np.unravel_index(gain.argmax(), gain.shape)
        best *= 0
        best[i] = x[i, j]
        best[j] += cap[i, j] - x[i, j]
    return best


def fit(g, event, mode, n, tau=None, only=None, contrast=None):
    terms = dataset(g)
    names = np.array([r[0] for r in terms])
    y = np.array([r[1] for r in terms])
    sd = np.array([r[2] for r in terms])
    keep = (sd > 0) & (names != "optical")
    if mode == "simple":
        keep &= ~np.isin(names, ["K17", "KminusH", "change1", "change2"])
    if mode == "noChange":
        keep &= ~np.isin(names, ["change1", "change2"])
    if mode.startswith("omit"):
        exclusions = {
            "omitNear": ["K09", "K10", "J09", "KminusH", "K17", "J", "H", "dK"],
            "omitSpitzer": ["Sp1", "Sp2", "change1", "change2", "drift1", "drift2"],
            "omitWebb1": ["F770W", "F2100W"],
            "omitWISE": ["W10", "Wlate"],
        }
        keep &= ~np.isin(names, exclusions[mode])
    if mode == "late":
        keep &= ~np.isin(
            names, ["K17", "KminusH", "K09", "K10", "J09", "W10", "Wlate", "drift1", "drift2"]
        )
    if mode == "dropWISE":
        keep &= ~np.isin(names, ["W10", "Wlate"])
    if mode == "partialK":
        y[np.isin(names, ["K09", "K10", "J09", "KminusH", "K17"])] *= 0.5
    if mode == "forecast":
        keep &= ~np.isin(names, ["F1000W", "F1130W"] if g == 253 else ["F770W", "F2100W"])
    if mode == "feature":
        keep &= ~np.isin(names, ["F770W", "F1130W"])
    if mode == "halfWebb":
        y[np.char.startswith(names, "F")] *= 0.5
    if mode == "broad":
        sd[np.char.startswith(names, "F")] *= 2
    if mode == "noJ":
        keep &= names != "J09"
    if mode == "infrared":
        keep &= ~np.char.startswith(names, "HST")
    fixed = (
        (100000 if g == 253 else 64938) if mode != "fainter" else (58700 if g == 253 else 35000)
    )
    early = year("2009-10-22") if g == 253 else year("2013-01-02")
    scenarios = {
        "steady": [0],
        "cover": [
            0.03,
            0.1,
            0.3,
            1.0,
            2.0,
            3.0,
            5.0,
            7.0,
            10.0,
            15.0,
            20.0,
            30.0,
            50.0,
            70.0,
            100.0,
        ],
        "contract": [0.1, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 7.0, 10.0, 15.0],
        "prompt": [0],
        "delayed": [0.1, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 7.0, 10.0, 15.0],
    }
    for key in ["radial", "screen"]:
        scenarios[key] = scenarios["cover"] + [150.0, 300.0, 500.0, 1000.0, 2000.0]
    for law, scales in scenarios.items():
        if only and law not in only:
            continue
        if mode == "long" and law in ["contract", "delayed"]:
            scales = scales + [20.0, 30.0, 50.0, 100.0, 300.0]
        for scale in scales:
            A, T, r, h = design(g, terms, event, law, scale, n, tau)
            maxv = 300 if mode != "fast" else 1000
            radmax = np.minimum(
                200 / np.maximum(1.0e-9, 1 - r),
                maxv * (early - event) / 4.74047 / np.maximum(r, 1.0e-9),
            )
            lim = (radmax * au) ** 2 * (4 * np.pi * sigma * T**4) / 3.828e26
            if law in ("steady", "cover", "radial", "screen"):
                frac = 1.0 if law == "steady" else -np.expm1(-scale)
                lim = np.where(lim >= fixed, fixed * frac, 0.0)
                # Require every occupied direction to meet conservative direct red-light limits.
                if law == "screen":
                    for t, need in (
                        [(2020.85, 1.553 / 0.096), (2025.54, 1.553 / 0.187)]
                        if g == 253
                        else [(2023.99, 3.0 / 0.18)]
                    ):
                        lim = np.where(
                            scale / (1 + r * (t - early) / (early - event)) ** 2 >= np.log(need),
                            lim,
                            0.0,
                        )
            else:
                frac = 1.0 if tau is None else -np.expm1(-tau)
                lim = np.minimum(lim, (2.0e6 if mode == "highCap" else 2.0e5)) * frac
            M = A[keep] / sd[keep, None]
            obs = y[keep] / sd[keep]
            red = None
            if contrast is not None:
                # The more opaque of the two sectors must allow a sufficiently low direct red flux.
                # Allows a negligible-solid-angle extra sector as a limiting case.
                radstar = law == "radial"
                optical_q = scale if radstar else np.inf if tau is None else tau
                okmax = np.full_like(T, np.inf)
                for t, need in (
                    [(2020.85, 1.553 / 0.096), (2025.54, 1.553 / 0.187)]
                    if g == 253
                    else [(2023.99, 3.0 / 0.18)]
                ):
                    alpha = 0.0 if radstar else 2 / 3 if law == "contract" else 5 / 3
                    fall = ((t - event + scale) / (early - event + scale)) ** (-alpha)
                    depth = contrast * optical_q / (1 + r * (t - early) / (early - event)) ** 2
                    okmax = np.minimum(okmax, fixed / need / fall * np.exp(np.minimum(depth, 50)))
                red = np.where(okmax >= fixed, lim, 0.0) if radstar else okmax * frac
            L = capped(M, obs, lim, red)
            active = L > 1.0e-6
            assert (lim[active] >= L.sum() - 0.01).all()
            src = fixed if law in ("steady", "cover", "radial", "screen") else L.sum() / frac
            radius = np.sqrt(src * 3.828e26 / (4 * np.pi * sigma * T**4)) / au
            speed = radius * r / (early - event) * 4.74047
            pred = A @ L
            resid = (pred - y) / np.where(sd > 0, sd, 1.0)
            out = dict(
                galaxy=g,
                mode=mode,
                event=event,
                law=law,
                scale=scale,
                tau=tau,
                terms=keep.sum(),
                score=sum(resid[keep] ** 2),
                contrast=contrast,
                red_satisfied=True if red is None else (red[active] >= L.sum() - 0.01).any(),
                max_abs=max(abs(resid[keep])),
                held=sum(resid[(~keep) & (sd > 0) & (names != "optical")] ** 2),
                initial_heat=L.sum(),
                heat2024=h[0] * np.sum(L * h[1]),
                initial_source=src,
                cover_early=L.sum() / max(src, 1.0e-30),
                cover_2024=np.sum(L * h[1]) / max(src, 1.0e-30),
                speeds=" ".join(f"{s:.2f}" for s in speed[active]),
                zones=" / ".join(
                    f"{T[j]:.2f}K {r[j]:.3f} {L[j]:.2f}Lsun" for j in np.flatnonzero(active)
                ),
            )
            out.update(zip(names, pred))
            yield out
