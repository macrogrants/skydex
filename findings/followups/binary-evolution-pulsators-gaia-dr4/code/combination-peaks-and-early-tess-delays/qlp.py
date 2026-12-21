"""Independent TESS QLP frequency check. Inspect flux residuals for extra modes and combinations."""

from pathlib import Path

import numpy as np
import requests
from astropy.io import fits
from astropy.timeseries import LombScargle
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def load(tic, sec):
    t = f"{tic:016}"
    s = f"s{sec:04}"
    version = (
        "02"
        if (tic, sec)
        in {(138887802, 75), (138887802, 74), (321913004, 77), (321913004, 78)}
        else "01"
    )
    path = Path(f"hlsp_qlp_tess_ffi_{s}-{t}_tess_v{version}_llc.fits")
    if not path.exists():
        uri = f"mast:HLSP/qlp/{s}/{t[:4]}/{t[4:8]}/{t[8:12]}/{t[12:]}/{path}"
        session = requests.Session()
        session.mount(
            "https://",
            HTTPAdapter(
                max_retries=Retry(
                    total=3,
                    backoff_factor=1,
                    status_forcelist=[429, 500, 502, 503, 504],
                )
            ),
        )
        a = session.get(
            "https://mast.stsci.edu/api/v0.1/Download/file",
            params={"uri": uri},
            timeout=60,
        )
        a.raise_for_status()
        path.write_bytes(a.content)
    a = fits.getdata(path)
    t = a["TIME"].astype(float)
    y = a["SAP_FLUX"].astype(float)
    ok = (a["QUALITY"] == 0) & np.isfinite(t + y) & (y > 0)
    return t[ok], (y[ok] / np.median(y[ok]) - 1) * 1000


def residuals(t, y, f, dt):
    r = np.full_like(t, np.nan)
    for start in np.arange(min(t), max(t), dt):
        k = (t >= start) & (t < start + dt)
        if k.sum() < 60 or np.ptp(t[k]) < dt * 0.45:
            continue
        u = (t[k] - np.mean(t[k])) / dt
        X = np.column_stack(
            [u**i for i in range(4)]
            + [
                func(2 * np.pi * j * f * t[k])
                for j in range(1, 8)
                for func in (np.cos, np.sin)
            ]
        )
        keep = np.ones(len(u), bool)
        for _ in range(3):
            d = y[k] - X @ np.linalg.lstsq(X[keep], y[k][keep], rcond=None)[0]
            keep = abs(d) < 5 * 1.4826 * np.median(abs(d))
        r[k] = np.where(keep, d, np.nan)
    ok = np.isfinite(r)
    return t[ok], r[ok]


def combos(tic, P, sectors, dt=5):
    f = 1 / P
    records = []
    print(
        "sector, f68/f, fsum/f, sum mismatch in cycles/d, amplitude ratio sum/extra, phase closure in cycles, peak remaining 0.60-0.64 P band amplitude/median, primary and secondary amplitude in ppt, ratio divided by primary fractional amplitude, A68/A59 in magnitudes"
    )
    for sec in sectors:
        t, y = load(tic, sec)
        u, r = residuals(t, y, f, dt)

        def best(lo, hi, u=u, r=r):
            nu = np.arange(lo, hi, 0.0001)
            values = LombScargle(u, r).power(
                nu, method="fast", assume_regular_frequency=True
            )
            return nu[values.argmax()]

        extra = best(0.675 * f, 0.70 * f)
        plus = best(1.675 * f, 1.70 * f)
        # Simultaneously estimate both complex amplitudes in the unwhitened light curve.
        idx = np.isin(t, u)
        raw = y[idx]
        v = u - u.mean()
        x = np.column_stack(
            [
                func(2 * np.pi * freq * v)
                for freq in [
                    f,
                    extra,
                    f + extra,
                    f - extra,
                    2 * f + extra,
                    2 * f - extra,
                    *np.arange(2, 11) * f,
                ]
                for func in [np.cos, np.sin]
            ]
        )
        for a0 in np.arange(min(t), max(t), dt):
            hit = (u >= a0) & (u < a0 + dt)
            if hit.sum() < 5:
                continue
            x = np.column_stack([x, *[hit * ((u - a0) / dt) ** h for h in range(4)]])
        b = np.linalg.lstsq(x, raw, rcond=None)[0]
        aa, bb, cc = b[:6:2] - 1j * b[1:6:2]
        # Magnitudes introduce nonlinear terms of their own. Check ratios in both conventions.
        mag = -2.5 * np.log10(1 + raw / 1000)
        bm = np.linalg.lstsq(x, mag, rcond=None)[0]
        _am, bm, cm = bm[:6:2] - 1j * bm[1:6:2]
        ratio_mag = abs(bm / cm)
        closure = np.angle(cc / aa / bb) / (2 * np.pi)
        df = plus - f - extra
        nu = np.arange(f * 1.4, f * 1.9, 0.002)
        amp = np.sqrt(
            np.maximum(0, LombScargle(u, raw - x @ b).power(nu, normalization="psd"))
            * 4
            / len(u)
        )
        contrast = np.max(amp[(f / nu > 0.60) & (f / nu < 0.64)]) / np.median(amp)
        print(
            sec,
            np.round(
                [
                    extra / f,
                    plus / f,
                    df,
                    abs(cc / bb),
                    closure,
                    contrast,
                    abs(aa),
                    abs(bb),
                    1000 * abs(cc / (bb * aa)),
                    ratio_mag,
                ],
                5,
            ),
        )
        records.append(
            [
                extra / f,
                plus / f,
                df,
                abs(cc / bb),
                closure,
                contrast,
                abs(aa),
                abs(bb),
                1000 * abs(cc / (bb * aa)),
                ratio_mag,
            ]
        )
    print("medians", tic, *np.round(np.median(records, axis=0), 5))
    return np.array(records)
