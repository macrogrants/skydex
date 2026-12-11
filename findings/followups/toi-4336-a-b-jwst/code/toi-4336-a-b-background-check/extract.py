"""Reduction B (PREREG A1): own box extraction from NIRSpec BOTS calints.

- DQ DO_NOT_USE pixels -> NaN, then filled from the median spatial profile
- per integration, per column background (1/f) = median of rows farther than 6 px from the trace
- trace = quadratic fit to per-column centroid of the median image
- box half-width 4 px
Wavelength per column comes from the matching x1dints (same cutout columns) if calints lacks it.

usage: extract.py TAG DET   (reads ~/data/spectra/raw/TAG/*DET_calints.fits; writes reduced/TAG-own-DET.npz)
"""
import glob
import os
import sys

import numpy as np
from astropy.io import fits

DATA = os.environ.get("SPECTRA_DATA", os.path.expanduser("~/data/spectra"))
HALF = int(os.environ.get("EX_HALF", "4"))
BKG_GAP = int(os.environ.get("EX_GAP", "6"))
NOBKG = os.environ.get("EX_NOBKG") is not None
VTAG = os.environ.get("EX_TAG", "")


def trace_fit(med):
    ny, nx = med.shape
    rows = np.arange(ny)[:, None]
    m = np.where(np.isfinite(med) & (med > 0), med, 0)
    tot = m.sum(0)
    cen = (m * rows).sum(0) / np.where(tot > 0, tot, np.nan)
    x = np.arange(nx)
    ok = np.isfinite(cen) & (tot > np.nanpercentile(tot, 30))
    c = np.polyfit(x[ok], cen[ok], 2)
    for _ in range(3):
        r = cen[ok] - np.polyval(c, x[ok])
        s = 1.4826 * np.median(np.abs(r))
        k = np.abs(r) < 4 * s + 1e-3
        c = np.polyfit(x[ok][k], cen[ok][k], 2)
    return np.polyval(c, x)


def main():
    tag, det = sys.argv[1], sys.argv[2]
    files = sorted(glob.glob(f"{DATA}/raw/{tag}/*{det}_calints.fits"))
    xw = sorted(glob.glob(f"{DATA}/raw/{tag}/*{det}_x1dints.fits"))
    T, F, E = [], [], []
    wave = None
    tr = None
    for fn in files:
        with fits.open(fn, memmap=False) as h:
            sci = h["SCI"].data.astype(float)
            err = h["ERR"].data.astype(float)
            dq = h["DQ"].data
            it = h["INT_TIMES"].data
            n0 = h[0].header.get("INTSTART", 1)
            tmap = dict(zip(it["integration_number"], it["int_mid_BJD_TDB"]))
            tt = np.array([tmap.get(n0 + i, np.nan) for i in range(sci.shape[0])])
            if wave is None and "WAVELENGTH" in [x.name for x in h]:
                w2 = h["WAVELENGTH"].data
                wave = np.nanmedian(np.where(w2 > 0, w2, np.nan), axis=0)
        bad = (dq & 1).astype(bool) | ~np.isfinite(sci)
        sci[bad] = np.nan
        med = np.nanmedian(sci, axis=0)
        if tr is None:
            tr = trace_fit(med)
        ny, nx = med.shape
        rows = np.arange(ny)[:, None]
        dist = np.abs(rows - tr[None, :])
        ap = dist <= HALF
        bk = dist > BKG_GAP
        prof = np.where(ap, np.clip(med, 0, None), 0)
        prof = prof / np.where(prof.sum(0) > 0, prof.sum(0), np.nan)
        for i in range(sci.shape[0]):
            im = sci[i]
            b = np.zeros(im.shape[1]) if NOBKG else np.nanmedian(np.where(bk, im, np.nan), axis=0)
            im = im - b[None, :]
            good = ap & np.isfinite(im)
            s_good = np.nansum(np.where(good, im, 0), axis=0)
            p_good = np.nansum(np.where(good, prof, 0), axis=0)
            # fill missing aperture pixels from the profile
            flux = np.where(p_good > 0.5, s_good / np.where(p_good > 0, p_good, np.nan), np.nan)
            e2 = np.nansum(np.where(good, err[i] ** 2, 0), axis=0)
            F.append(flux)
            E.append(np.sqrt(e2) / np.where(p_good > 0, p_good, np.nan))
        T.append(tt)
        del sci, err, dq
    if wave is None:
        with fits.open(xw[0]) as h:
            ex = [x for x in h if x.name == "EXTRACT1D"][0]
            w = ex.data["WAVELENGTH"]
            wave = np.nanmedian(w, axis=0) if w.ndim == 2 else w
        if len(wave) != len(F[0]):
            raise SystemExit(f"wavelength length {len(wave)} != columns {len(F[0])}")
    t = np.concatenate(T)
    f = np.array(F); e = np.array(E)
    o = np.argsort(t)
    os.makedirs(f"{DATA}/reduced", exist_ok=True)
    out = f"{DATA}/reduced/{tag}-own{VTAG}-{det}.npz"
    np.savez_compressed(out, t=t[o], w=np.asarray(wave, float), f=f[o], e=e[o], trace=tr)
    print(out, f.shape, "trace rows %.1f-%.1f" % (np.nanmin(tr), np.nanmax(tr)))


if __name__ == "__main__":
    main()
