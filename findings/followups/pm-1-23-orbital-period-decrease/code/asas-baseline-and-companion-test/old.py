"""Sensitivity to aperture, weighting and outliers in the ASAS-3 period for PM 1-23."""

from pathlib import Path

import numpy as np
import requests
from scipy.optimize import minimize_scalar

fn = Path("pm.asas")
if not fn.exists():
    a = requests.get(
        "https://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?065413-1045.6,asas3",
        timeout=60,
    )
    a.raise_for_status()
    fn.write_bytes(a.content)
v = np.array(
    [
        [float(x) for x in r[:11]]
        for line in fn.read_text().splitlines()
        if line.strip()
        and not line.startswith("#")
        and (r := line.split())[11] in ("A", "B")
    ]
)
p0 = 0.631397


def estimate(idx, method):
    t, m, e = v[:, [0, 1 + idx, 6 + idx]].T
    q = (m < 29) & (e > 0)
    t, m, e = t[q], m[q], np.maximum(0.02, e[q])
    q = abs(m - np.median(m)) < 5 * 1.4826 * np.median(abs(m - np.median(m)))
    t, m, e = t[q], m[q], e[q]
    if method == "uniform":
        e = np.ones_like(m)

    def score(f):
        a = f * 2 * np.pi * t
        X = np.column_stack([np.ones_like(t), np.sin(a), np.cos(a)]) / e[:, None]
        y = m / e
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        return ((X @ b - y) ** 2).sum()

    fgrid = 1 / p0 + np.linspace(-0.004, 0.004, 1601)
    f = fgrid[np.argmin([score(f) for f in fgrid])]
    f = minimize_scalar(
        score,
        bounds=(f - 0.00001, f + 0.00001),
        method="bounded",
        options={"xatol": 1.0e-10},
    ).x
    h = 1e-6
    err = (
        h
        * np.sqrt(
            2 * score(f) / (len(m) - 3) / (score(f + h) + score(f - h) - 2 * score(f))
        )
        / f**2
    )
    print(
        idx,
        method,
        len(m),
        round(1 / f, 8),
        round(err, 8),
        round(299792.458 * (1 / (f * p0) - 1), 2),
        round(299792.458 * err / p0, 2),
    )


print(
    "Aperture, weighting, count, photometric period (d), local rescaled error (d), effective velocity delta and local error (km/s)"
)
for i in range(5):
    for method in ("frame", "uniform"):
        estimate(i, method)
