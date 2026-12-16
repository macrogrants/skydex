"""Recover measurements near the guide window or edge. Always keep these separate."""

import numpy as np

from phot import N, basis, solve, stamps, x0, y0

zone = (
    (abs(x0 - 1770) < 26)
    | (abs(y0 - 116) < 26)
    | (np.minimum.reduce([x0, y0, N - x0, N - y0]) < 14)
)
rows = np.flatnonzero(zone)
B = basis(x0[zone], y0[zone])


def fit(x, y, image, error, quality):
    pix, p = stamps(x, y)
    im, err, dq = image[pix], error[pix], quality[pix]
    # GW_AFFECTED_DATA and WARM allowed only here. Still reject jump and saturation.
    good = (
        (pix < N * N)
        & np.isfinite(im)
        & np.isfinite(err)
        & (err > 0)
        & ((dq & np.uint32(0xFFFFEFEF)) == 0)
    )
    im[~good] = 0
    wt = np.where(good, 1 / np.maximum(err, 0.03) ** 2, 0)
    weight = wt
    for _ in range(3):
        flux, sky, info = solve(im, weight, p)
        resid = im - sky[:, None] - flux[:, None] * p
        weight = wt * np.minimum(
            1,
            36
            * (1 / np.maximum(wt, 1e-10) + (0.025 * p * flux[:, None]) ** 2)
            / np.maximum(resid**2, 1e-10),
        )
    coverage = (p * p * good).sum(1) / (p * p).sum(1)
    count = good.sum(1)
    valid = (coverage > 0.001) & (count >= 10) & (info > 1e-9)
    edge = (x < -0.5) | (x > N - 0.5) | (y < -0.5) | (y > N - 0.5)
    gw = (good & ((dq & 16) > 0)).any(1)
    return {
        "flux": np.where(valid, flux, np.nan),
        "err": np.where(valid, 1 / np.sqrt(np.maximum(info, 1e-9)), np.nan),
        "coverage": coverage,
        "edge": edge,
        "gw": gw,
        "rows": rows,
    }
