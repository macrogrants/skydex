"""Shift-and-stack search for objects moving with Neptune in one DECam CCD over one night (rules: work/satellite/RULES_B_2026-12-11.txt).
usage: python -I code/satellite/B4_stack.py <caldat> <ccd-extname> [--ninj 150] [--save-stack] [--maps-only]
Steps: read the CCD from every exposure (pipeline-calibrated 'ooi' image), subtract the sky, bin 2x2 (0.526"/px; seeing was 1.0-1.5"), put on a common
flux scale with the header zero-point (flux 1 = AB 31.4 - ... see ZP0), align on the sky with the header WCS (integer binned pixels), subtract the
median of the aligned frames (static sky), mask static sources and >5 sigma single-frame outliers, then for every rate vector shift each
frame by minus the motion and sum with inverse-variance weights (full night and each half separately), matched-filter with a Gaussian of
the median seeing and list peaks. Rate sets: 'bound' (Neptune's rate + a 3x3 grid of offsets up to 0.11"/h per axis), 'mirror' (minus
Neptune's rate + the same grid) and 'off' (Neptune's rate + 0.6"/h in four directions). Then synthetic moving point sources are added to the
difference frames and the bound stacks repeated.
-> work/satellite/B4/<caldat>/<ccd>_det.csv, _inj.csv, _meta.json, _template.npy (binned, float32)"""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")          # one thread per process, set before numpy is imported
import sys, os, json, time, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage
night, ccd = sys.argv[1:3]; arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
W = "work/satellite"; D = "%s/decam/%s" % (W, night); OUT = "%s/B4/%s" % (W, night); os.makedirs(OUT, exist_ok=True); NINJ = int(arg("--ninj", 150)); ZP0 = 30.0; BIN = 2
CFG = json.load(open("%s/B4/config_%s.json" % (W, night)))           # Neptune's apparent rate (arcsec/h, RA*cosDec and Dec) at mid-sequence, from JPL Horizons for the observatory
RN = np.array(CFG["rate"]); GRID = [(a, b) for a in (-0.11, 0.0, 0.11) for b in (-0.11, 0.0, 0.11)]
RATES = [("bound", a, b) for a, b in GRID] + [("mirror", a, b) for a, b in GRID] + [("off", a, b) for a, b in ((0.6, 0), (-0.6, 0), (0, 0.6), (0, -0.6))]     # (kind, offset in RA*cosDec, offset in Dec) arcsec/h
EPH = np.array(CFG["eph"])                                                # Neptune's topocentric track: mjd, ra, dec (deg), every 10 min
M = pd.read_csv(D + "/manifest.csv"); M = M[[os.path.exists("%s/%s" % (D, f)) for f in M.fn]].reset_index(drop=True); t00 = time.time()
MAPS_ONLY = "--maps-only" in sys.argv          # only write <ccd>_sn_bound0.npz (S/N maps at Neptune's rate) for a CCD that is already done; nothing else is touched
if os.path.exists("%s/%s_meta.json" % (OUT, ccd)) and "--redo" not in sys.argv and not MAPS_ONLY: print(ccd, "already done"); sys.exit(0)
fr = []; meta = []
for k, r in enumerate(M.itertuples()):
    try:
        with fits.open("%s/%s" % (D, r.fn), memmap=False) as hd:
            p = hd[0].header; h = hd[ccd].header; d = hd[ccd].data.astype(np.float32)
    except Exception as e:
        print("skip", r.fn, repr(e)[:80], flush=True); continue
    sky = np.median(d[::7, ::7]); d -= sky; ny, nx = (d.shape[0] // BIN) * BIN, (d.shape[1] // BIN) * BIN; b = d[:ny, :nx].reshape(ny // BIN, BIN, nx // BIN, BIN).sum((1, 3))
    zp = float(p.get("MAGZERO", np.nan)); b *= 10 ** (0.4 * (ZP0 - zp)) if np.isfinite(zp) else np.nan
    meta.append(dict(fn=r.fn, mjd=float(p["MJD-OBS"]) + float(p["EXPTIME"]) / 2 / 86400.0, exptime=float(p["EXPTIME"]), magzero=zp, fwhm=float(h.get("FWHM", np.nan)), sky=float(sky), airmass=float(p.get("AIRMASS", np.nan)), hdr=h)); fr.append(b)
keep = [k for k, m in enumerate(meta) if np.isfinite(m["magzero"]) and np.isfinite(m["fwhm"])]; meta = [meta[k] for k in keep]; fr = [fr[k] for k in keep]
n = len(fr); ny, nx = fr[0].shape; print("%s %s: %d exposures read in %.0fs" % (night, ccd, n, time.time() - t00), flush=True)
w0 = WCS(meta[n // 2]["hdr"]); cxy = np.array([nx * BIN / 2.0, ny * BIN / 2.0]); c0 = w0.all_pix2world([cxy], 0)[0]; cd = np.cos(np.radians(c0[1]))
# local Jacobian of the reference exposure: pixel shift (unbinned) per arcsec east / north
e1 = w0.all_world2pix([[c0[0] + 1 / 3600.0 / cd, c0[1]]], 0)[0] - cxy; n1 = w0.all_world2pix([[c0[0], c0[1] + 1 / 3600.0]], 0)[0] - cxy
tref = meta[n // 2]["mjd"]; dth = np.array([(m["mjd"] - tref) * 24.0 for m in meta])
A = np.zeros((n, ny, nx), np.float32); offs = []
for k, (m, f) in enumerate(zip(meta, fr)):
    o = WCS(m["hdr"]).all_world2pix([c0], 0)[0] - cxy; sx, sy = int(round(o[0] / BIN)), int(round(o[1] / BIN)); offs.append((sx, sy))      # this frame's pixel position of the reference sky point, minus the centre
    ys = slice(max(-sy, 0), ny + min(-sy, 0)); xs = slice(max(-sx, 0), nx + min(-sx, 0)); yo = slice(max(sy, 0), ny + min(sy, 0)); xo = slice(max(sx, 0), nx + min(sx, 0)); A[k][:] = np.nan; A[k][ys, xs] = f[yo, xo]
del fr
T = np.nanmedian(A, axis=0) if not np.isfinite(A).all() else np.median(A, axis=0); A -= T
sT = 1.4826 * np.nanmedian(np.abs(T - np.nanmedian(T))); static = ndimage.binary_dilation(T > np.nanmedian(T) + 4 * sT, iterations=2) | ~np.isfinite(T)
sig = np.zeros(n, np.float32); MK = np.zeros((n, ny, nx), bool)
for k in range(n):
    v = A[k][::3, ::3]; v = v[np.isfinite(v)]; s = 1.4826 * np.median(np.abs(v - np.median(v))); sig[k] = s
    good = np.isfinite(A[k]) & ~static & (np.abs(A[k]) < 5 * s); good &= ~ndimage.binary_dilation(np.isfinite(A[k]) & (A[k] > 8 * s), iterations=1)      # outliers and a 1-px guard around strong positive ones (cosmic rays, residuals of bright stars)
    MK[k] = good; A[k] = np.where(good, A[k] / s ** 2, 0)                                                                                             # A now holds weight x difference
wk = 1 / sig ** 2; fw = np.nanmedian([m["fwhm"] for m in meta]) / BIN; gs = max(fw, 1.5) / 2.355; first = dth < np.median(dth)
print("  template + masks %.0fs; median FWHM %.2f\" ; frame noise (binned px, ZP %.1f) median %.2f; static mask %.1f%%" % (time.time() - t00, fw * BIN * 0.263, ZP0, np.median(sig), 100 * static.mean()), flush=True)
tk = np.array([m["mjd"] for m in meta]); NE = (np.interp(tk, EPH[:, 0], EPH[:, 1]) - np.interp(tref, EPH[:, 0], EPH[:, 1])) * np.cos(np.radians(EPH[0, 2])) * 3600.0; NN = (np.interp(tk, EPH[:, 0], EPH[:, 2]) - np.interp(tref, EPH[:, 0], EPH[:, 2])) * 3600.0
def track(kind, da, dd):
    """displacement (arcsec east, north) at each exposure relative to tref: Neptune's own track (reversed for 'mirror') plus a linear offset rate"""
    sgn = -1.0 if kind == "mirror" else 1.0; return sgn * NE + da * dth, sgn * NN + dd * dth
def shifts(kind, da, dd):
    E, Nn = track(kind, da, dd); return [(int(round((e * e1[0] + n_ * n1[0]) / BIN)), int(round((e * e1[1] + n_ * n1[1]) / BIN))) for e, n_ in zip(E, Nn)]          # (dx, dy) binned px
def stack(sh, sel=None):
    num = np.zeros((ny, nx), np.float32); den = np.zeros((ny, nx), np.float32)
    for k, (dx, dy) in enumerate(sh):
        if sel is not None and not sel[k]: continue
        ys = slice(max(-dy, 0), ny + min(-dy, 0)); xs = slice(max(-dx, 0), nx + min(-dx, 0)); yo = slice(max(dy, 0), ny + min(dy, 0)); xo = slice(max(dx, 0), nx + min(dx, 0))
        num[ys, xs] += A[k][yo, xo]; np.add(den[ys, xs], wk[k], out=den[ys, xs], where=MK[k][yo, xo])
    return num, den
NORM = 1.0 / (4 * np.pi * gs ** 2)                      # sum of P^2 for a unit-flux Gaussian
def snmap(num, den):
    a = ndimage.gaussian_filter(num, gs); b = ndimage.gaussian_filter(den, gs / np.sqrt(2)) * NORM          # sum(P*num)/(2 pi gs^2)... both scaled consistently below
    # matched filter with unit-flux Gaussian P: F = sum(P num)/sum(P^2 den), var = 1/sum(P^2 den); gaussian_filter(num, gs) = sum(P num); sum(P^2 den) = NORM * gaussian_filter(den, gs/sqrt2)
    with np.errstate(invalid="ignore", divide="ignore"): return np.where(b > 0, a / np.sqrt(b), 0), np.where(b > 0, a / b, 0), b
def detect(sn, thr):
    mx = ndimage.maximum_filter(sn, size=7); yy, xx = np.where((sn == mx) & (sn >= thr)); return yy, xx
dmax = int(np.ceil(np.abs(np.array(shifts("bound", 0.0, 0.0))).max())) + 4; DET = []; THR = 5.0
for i, (kind, ra_r, dec_r) in enumerate(RATES):
    if MAPS_ONLY and not (kind == "bound" and ra_r == 0.0 and dec_r == 0.0): continue
    sh = shifts(kind, ra_r, dec_r); n1_, d1_ = stack(sh, first); n2_, d2_ = stack(sh, ~first); sn, fl, bb = snmap(n1_ + n2_, d1_ + d2_); s1, f1, b1 = snmap(n1_, d1_); s2, f2, b2 = snmap(n2_, d2_)
    cov = (d1_ + d2_) / wk.sum(); yy, xx = detect(sn, THR)
    for y, x in zip(yy, xx):
        if cov[y, x] < 0.5: continue                                         # at least half of the total weight
        j1 = s1[max(y - 2, 0):y + 3, max(x - 2, 0):x + 3]; j2 = s2[max(y - 2, 0):y + 3, max(x - 2, 0):x + 3]
        sky = w0.all_pix2world([[(x + 0.5) * BIN - 0.5, (y + 0.5) * BIN - 0.5]], 0)[0]
        DET.append(dict(ccd=ccd, kind=kind, irate=i, ra_rate=ra_r, dec_rate=dec_r, x=int(x), y=int(y), ra=sky[0], dec=sky[1], sn=float(sn[y, x]), flux=float(fl[y, x]), mag=ZP0 - 2.5 * np.log10(max(fl[y, x], 1e-9)),
                        sn1=float(j1.max()), sn2=float(j2.max()), f1=float(f1[y, x]), f2=float(f2[y, x]), cov=float(cov[y, x])))
    if "--save-stack" in sys.argv and kind == "bound": np.save("%s/%s_sn_%02d.npy" % (OUT, ccd, i), sn.astype(np.float16))
    if kind == "bound" and ra_r == 0.0 and dec_r == 0.0: np.savez_compressed("%s/%s_sn_bound0.npz" % (OUT, ccd), sn=sn.astype(np.float16), s1=s1.astype(np.float16), s2=s2.astype(np.float16))          # S/N maps at Neptune's own rate: whole night, first half, second half (for inspection)
if MAPS_ONLY: print("  maps written", flush=True); sys.exit(0)
pd.DataFrame(DET).to_csv("%s/%s_det.csv" % (OUT, ccd), index=False); print("  %d stacks, %d peaks >= %.1f (%s) %.0fs" % (len(RATES), len(DET), THR, pd.DataFrame(DET).kind.value_counts().to_dict() if DET else {}, time.time() - t00), flush=True)
# injections: point sources moving at bound rates, added to the weighted difference frames
rng = np.random.default_rng(__import__("zlib").crc32(("%s %s" % (night, ccd)).encode())); INJ = []; yg, xg = np.mgrid[-6:7, -6:7]          # fixed seed per night and CCD (the first six CCDs of 2025-10-11 were run with an unseeded hash)
for j in range(NINJ):
    x0 = rng.uniform(dmax + 8, nx - dmax - 8); y0 = rng.uniform(dmax + 8, ny - dmax - 8); mag = rng.uniform(23.0, 27.0); rr = 0.16 * np.sqrt(rng.uniform()); th = rng.uniform(0, 2 * np.pi); da, dd = rr * np.cos(th), rr * np.sin(th)
    E_, N_ = track("bound", da, dd); F = 10 ** (-0.4 * (mag - ZP0)); INJ.append(dict(ccd=ccd, x0=x0, y0=y0, mag=mag, da=da, dd=dd))
    for k in range(n):
        x = x0 + (E_[k] * e1[0] + N_[k] * n1[0]) / BIN; y = y0 + (E_[k] * e1[1] + N_[k] * n1[1]) / BIN; xi, yi = int(round(x)), int(round(y)); s = max(meta[k]["fwhm"] / BIN, 1.5) / 2.355
        if not (7 <= xi < nx - 7 and 7 <= yi < ny - 7): continue
        g = np.exp(-((xg - (x - xi)) ** 2 + (yg - (y - yi)) ** 2) / (2 * s * s)); g *= F / g.sum(); A[k][yi - 6:yi + 7, xi - 6:xi + 7] += np.where(MK[k][yi - 6:yi + 7, xi - 6:xi + 7], g / sig[k] ** 2, 0)
best = {}
for i, (kind, ra_r, dec_r) in enumerate(RATES):
    if kind != "bound": continue
    sh = shifts(kind, ra_r, dec_r); n1_, d1_ = stack(sh, first); n2_, d2_ = stack(sh, ~first); sn, fl, bb = snmap(n1_ + n2_, d1_ + d2_); s1, f1, b1 = snmap(n1_, d1_); s2, f2, b2 = snmap(n2_, d2_)
    for j, q in enumerate(INJ):
        x, y = int(round(q["x0"])), int(round(q["y0"])); sub = sn[y - 2:y + 3, x - 2:x + 3]; u = np.unravel_index(np.argmax(sub), sub.shape); v_ = float(sub[u])
        if v_ > best.get(j, (-9,))[0]: best[j] = (v_, float(s1[y - 2:y + 3, x - 2:x + 3].max()), float(s2[y - 2:y + 3, x - 2:x + 3].max()), float(fl[y - 2 + u[0], x - 2 + u[1]]), float(((d1_ + d2_) / wk.sum())[y, x]))
for j, q in enumerate(INJ): q.update(sn=best[j][0], sn1=best[j][1], sn2=best[j][2], flux=best[j][3], cov=best[j][4], mag_rec=ZP0 - 2.5 * np.log10(max(best[j][3], 1e-9)))
pd.DataFrame(INJ).to_csv("%s/%s_inj.csv" % (OUT, ccd), index=False); np.save("%s/%s_template.npy" % (OUT, ccd), T.astype(np.float32))
json.dump(dict(night=night, ccd=ccd, nexp=n, tref_mjd=tref, mjd0=meta[0]["mjd"], mjd1=meta[-1]["mjd"], fwhm_arcsec=float(fw * BIN * 0.263), sig_median=float(np.median(sig)), static_frac=float(static.mean()), zp0=ZP0, centre=[float(c0[0]), float(c0[1])],
               e1=[float(x) for x in e1], n1=[float(x) for x in n1], ny=ny, nx=nx, rates=[(k, float(a), float(b)) for k, a, b in RATES], magzero_median=float(np.median([m["magzero"] for m in meta])),
               hdr0={k: (v if isinstance(v, (int, float, str)) else str(v)) for k, v in meta[n // 2]["hdr"].items() if k and k not in ("COMMENT", "HISTORY", "")}), open("%s/%s_meta.json" % (OUT, ccd), "w"))
print("  done %s %.0fs" % (ccd, time.time() - t00), flush=True)
