"""Reduction C (post-hoc adjudication; not a verdict input): per-column optimal extraction with a joint
background term. Model per integration, per column: d(r) = F * P(r) + b, weighted LSQ over all finite rows.
P(r) from the background-subtracted median image (rows within 9 px of the trace), normalized per column.
usage: optext.py TAG DET -> reduced/TAG-ownC-DET.npz"""
import glob, os, sys
import numpy as np
from astropy.io import fits
D = os.environ.get("SPECTRA_DATA", os.path.expanduser("~/data/spectra"))
tag, det = sys.argv[1], sys.argv[2]
files = sorted(glob.glob(f"{D}/raw/{tag}/*{det}_calints.fits"))
base = np.load(f"{D}/reduced/{tag}-own-{det}.npz"); tr = base["trace"]; wave = base["w"]
P = None; T, F, E = [], [], []
for fn in files:
    with fits.open(fn, memmap=False) as h:
        sci = h["SCI"].data.astype(float); err = h["ERR"].data.astype(float); dq = h["DQ"].data
        it = h["INT_TIMES"].data; n0 = h[0].header.get("INTSTART", 1)
        tm = dict(zip(it["integration_number"], it["int_mid_BJD_TDB"]))
    bad = (dq & 1).astype(bool) | ~np.isfinite(sci) | ~np.isfinite(err) | (err <= 0)
    sci[bad] = np.nan
    rows = np.arange(sci.shape[1])[:, None]
    near = np.abs(rows - tr[None, :]) <= 9
    if P is None:
        med = np.nanmedian(sci, axis=0)
        far = ~near & np.isfinite(med)
        b0 = np.array([np.nanmedian(med[far[:, j], j]) if far[:, j].any() else np.nanmin(med[:, j]) for j in range(med.shape[1])])
        P = np.where(near & np.isfinite(med), np.clip(med - b0[None, :], 0, None), 0.0)
        P = P / np.where(P.sum(0) > 0, P.sum(0), np.nan)
    for i in range(sci.shape[0]):
        d = sci[i]; v = err[i] ** 2
        ok = np.isfinite(d) & np.isfinite(P)
        wv = np.where(ok, 1.0 / v, 0.0); dd = np.where(ok, d, 0.0); pp = np.where(ok, P, 0.0)
        # normal equations for [F, b]
        a11 = (wv * pp * pp).sum(0); a12 = (wv * pp).sum(0); a22 = wv.sum(0)
        y1 = (wv * pp * dd).sum(0); y2 = (wv * dd).sum(0)
        det_ = a11 * a22 - a12 ** 2
        Fi = (a22 * y1 - a12 * y2) / det_
        Ei = np.sqrt(a22 / det_)
        T.append(tm.get(n0 + i, np.nan)); F.append(Fi); E.append(Ei)
t = np.array(T); o = np.argsort(t)
from scipy.ndimage import median_filter
Fa = np.array(F); colmed = np.nanmedian(Fa, axis=0)
ref = median_filter(np.nan_to_num(colmed), size=21, mode="nearest")
badcol = ~np.isfinite(colmed) | (np.abs(colmed / np.where(ref != 0, ref, np.nan) - 1) > 0.5)
Fa[:, badcol] = np.nan
F = list(Fa)
print("masked columns", np.where(badcol)[0][:30], int(badcol.sum()))
out = f"{D}/reduced/{tag}-ownC-{det}.npz"
np.savez_compressed(out, t=t[o], w=wave, f=np.array(F)[o], e=np.array(E)[o], trace=tr)
print(out, np.array(F).shape)
