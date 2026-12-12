"""LAMOST DR11 MRS and DR12 LRS, NY Cam. Run python lamost.py in a writable directory."""

import csv
import hashlib
from pathlib import Path

import numpy as np
import requests
from astropy.io import fits

path = Path("ny.fits.gz")
url = "https://www.lamost.org/dr11/v2.0/medspectrum/fits/1045409064"
if not path.exists():
    r = requests.get(url, timeout=80)
    r.raise_for_status()
    assert r.content[:2] == b"\x1f\x8b"
    path.write_bytes(r.content)
C = 299792.458
ha = 6564.61  # vacuum Angstroms
with fits.open(path) as f, open("line.csv", "w") as fp:
    h = f[0].header
    assert h["VACUUM"] and h["HELIO"]
    assert abs(h["RA"] - 51.96762754) < 0.0001 and abs(h["DEC"] - 56.23844067) < 0.0001
    print(h["DESIG"], h["DATE-OBS"], hashlib.sha256(path.read_bytes()).hexdigest())
    out = csv.writer(fp, lineterminator="\n")
    out.writerow(
        [
            "ext",
            "snr",
            "inner",
            "outer",
            "radius",
            "flagged",
            "blue_A",
            "valley_A",
            "red_A",
            "separation_kms",
            "blue_cont",
            "valley_cont",
            "red_cont",
            "excess_A",
        ]
    )
    for ext in f[1:]:
        if ext.name != "COADD_R" and not ext.name.startswith("R-"):
            continue
        d = ext.data[0]
        w, y, v = [d[k].astype(float) for k in ("WAVELENGTH", "FLUX", "IVAR")]
        mask = d["ORMASK" if ext.name == "COADD_R" else "PIXMASK"]
        ok = (mask == 0) & (v > 0) & np.isfinite(y + v + w)
        for inner, outer in [(20, 35), (25, 45), (35, 55)]:
            # Median on either side. Interpolate across line, including absorption dip.
            side = [
                ok & (s * (w - ha) > inner) & (s * (w - ha) < outer) for s in [-1, 1]
            ]
            ref = np.interp(
                w, [np.median(w[a]) for a in side], [np.median(y[a]) for a in side]
            )
            flux = y / ref

            def extreme(low, high, sign=1, ok=ok, w=w, y=y):
                k = np.flatnonzero(ok & (w > low) & (w < high))
                return k[np.argmax(sign * y[k])]

            B = extreme(6557, 6562.5)
            T = extreme(6562.5, 6563.7, -1)
            R = extreme(6563.7, 6569)
            sep = C * (w[R] - w[B]) / ha
            if ext.name == "COADD_R" and inner == 25:
                m = abs(w - ha) < 55
                np.savetxt(
                    "profile.csv",
                    np.c_[w[m], flux[m], ok[m]],
                    delimiter=",",
                    header="wave_A,relative_flux,valid",
                    comments="",
                    fmt=["%.5f", "%.5f", "%i"],
                )
            for radius in [10, 15, 20]:
                line = abs(w - ha) < radius
                bad = np.sum(line & ~ok)
                ew = np.trapezoid(flux[line] - 1, w[line]) if not bad else np.nan
                row = [
                    ext.name,
                    ext.header["SNR"],
                    inner,
                    outer,
                    radius,
                    bad,
                    w[B],
                    w[T],
                    w[R],
                    sep,
                    flux[B],
                    flux[T],
                    flux[R],
                    ew,
                ]
                out.writerow([row[0], *np.round(row[1:], 5)])
                if inner == 25 and radius == 15:
                    print(ext.name, np.round(row[1:], 3))

# Independent lower-resolution visit. Do not fit or interpret peak separation.
path = Path("ny_lr.fits.gz")
url = "https://www.lamost.org/dr12/v2.0/spectrum/fits/1058304219"
if not path.exists():
    r = requests.get(url, timeout=80)
    r.raise_for_status()
    assert r.content[:2] == b"\x1f\x8b"
    path.write_bytes(r.content)
with fits.open(path) as f, open("low.csv", "w") as fp:
    h = f[0].header
    assert h["VACUUM"] and h["HELIO"]
    assert abs(h["RA"] - 51.96762754) < 0.0001 and abs(h["DEC"] - 56.23844067) < 0.0001
    print(h["DESIG"], h["DATE-OBS"], hashlib.sha256(path.read_bytes()).hexdigest())
    out = csv.writer(fp, lineterminator="\n")
    out.writerow(
        ["ext", "snr", "inner", "outer", "radius", "flagged", "peak_cont", "excess_A"]
    )
    d = f[1].data[0]
    w, y, v = [d[k].astype(float) for k in ("WAVELENGTH", "FLUX", "IVAR")]
    ok = (d["ORMASK"] == 0) & (v > 0) & np.isfinite(y + v + w)
    for inner, outer in [(20, 35), (25, 45), (35, 55)]:
        side = [ok & (s * (w - ha) > inner) & (s * (w - ha) < outer) for s in [-1, 1]]
        ref = np.interp(
            w, [np.median(w[a]) for a in side], [np.median(y[a]) for a in side]
        )
        flux = y / ref
        if inner == 25:
            m = abs(w - ha) < 55
            np.savetxt(
                "low_profile.csv",
                np.c_[w[m], flux[m], ok[m]],
                delimiter=",",
                header="wave_A,relative_flux,valid",
                comments="",
                fmt=["%.5f", "%.5f", "%i"],
            )
        for radius in [10, 15, 20]:
            line = abs(w - ha) < radius
            bad = np.sum(line & ~ok)
            ew = np.trapezoid(flux[line] - 1, w[line]) if not bad else np.nan
            row = [
                "COADD",
                h["SNRR"],
                inner,
                outer,
                radius,
                bad,
                np.max(flux[line & ok]),
                ew,
            ]
            out.writerow([row[0], *np.round(row[1:], 5)])
            if inner == 25 and radius == 15:
                print(row[0], np.round(row[1:], 3))

# Forward check using the nominal resolving powers, not a measured LSF.
# Sample a Gaussian-blurred October visit at November pixel centres, no tuning.
a = np.loadtxt("profile.csv", delimiter=",", skiprows=1)
b = np.loadtxt("low_profile.csv", delimiter=",", skiprows=1)
a = a[a[:, 2] == 1]
b = b[(b[:, 2] == 1) & (abs(b[:, 0] - ha) < 15)]
sigma = ha * np.sqrt(1800**-2 - 7500**-2) / np.sqrt(8 * np.log(2))
weights = np.exp(-0.5 * ((b[:, 0, None] - a[None, :, 0]) / sigma) ** 2)
predicted = (weights @ a[:, 1]) / weights.sum(axis=1)
print(
    "R=1800 nominal RMS in continuum units",
    np.sqrt(np.mean((predicted - b[:, 1]) ** 2)),
)
np.savetxt(
    "compare.csv",
    np.c_[b[:, :2], predicted],
    delimiter=",",
    header="wave_A,november,october_smoothed",
    comments="",
    fmt="%.5f",
)

import pandas as pd

HB = 4862.68


def extract(path):
    with fits.open(path) as f:
        h = f[0].header
        d = f["COADD"].data[0]
        w, y, q, m, am = [
            d[k].astype(float)
            for k in ("WAVELENGTH", "FLUX", "IVAR", "ORMASK", "ANDMASK")
        ]
    return pd.DataFrame(
        {
            "w": w,
            "y": y,
            "q": q,
            "m": m,
            "am": am,
            "ok": np.isfinite(y + w + q) & (q > 0) & (m == 0),
            "v": (w / HB - 1) * C + 46,
        }
    ), h


a, _ = extract(path)
a[abs(a.w - HB) < 20].to_csv("beta-pixels.csv", index=False)
