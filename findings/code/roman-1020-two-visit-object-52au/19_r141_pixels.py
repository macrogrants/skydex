"""Pixels for the two-visit object of field r141 (rules (a), (b) of work/movers/r141/RULES_r141_vetting_2026-12-11.txt).
Four sets of positions, one per exposure:
  v1_track      visit 1 (2026-10-24) exposures at the visit-1 track position of that exposure
  v2_track      visit 2 (2026-11-01) exposures at the visit-2 track position of that exposure
  v1pos_on_v2   visit 2 exposure k at the sky position the visit-1 track has at visit-1 exposure k   (reference for visit 1)
  v2pos_on_v1   visit 1 exposure k at the sky position the visit-2 track has at visit-2 exposure k   (reference for visit 2)
Each L2 cal file (~207 MB) is streamed into memory, measured and dropped. Forced photometry as 06_vet_pixels.py.
usage: 19_r141_pixels.py [--threads 6]
-> work/movers/r141/pixels_forced.csv (one row per set and exposure, with the local WCS Jacobian), pixels_cutouts.npz (129x129 px)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, io, warnings, threading, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.simplefilter("ignore")
import asdf, mlib
from concurrent.futures import ThreadPoolExecutor
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
NTH = int(arg("--threads", 6)); OUT = mlib.W + "/r141"; os.makedirs(OUT, exist_ok=True); CFG = mlib.stares(); HALF = 64; R2 = 0.2 / 0.11; B = "https://stpubdata.s3.amazonaws.com/"
V = {1: ("1020_1024_r141", "1020_1024_r141_S5_000"), 2: ("1020_1101_r141", "1020_1101_r141_S5_003")}; TR = {}; EXP = {}; FPS = {}
for v, (stare, sid) in V.items():
    c = CFG[stare]; s = pd.read_csv("%s/search/%s_S5_survivors.csv" % (mlib.W, stare)); s = s[s.sid == sid].iloc[0]; E = pd.DataFrame(c["exps"]).sort_values("mjd").reset_index(drop=True); th = (E.mjd.values - E.mjd.min()) * 24.0
    ra, dec = mlib.tan_deproject(s.xi + s.rateE * (th - s.t_h), s.eta + s.rateN * (th - s.t_h), c["ra0"], c["dec0"]); TR[v] = (np.atleast_1d(ra), np.atleast_1d(dec)); EXP[v] = E
    F = pd.read_csv(c["catdir"] + "/footprints.csv"); F["filt"] = F.filt.str.lower(); FPS[v] = mlib.polygons(F, c["ra0"], c["dec0"])
assert list(EXP[1].filt) == list(EXP[2].filt), "exposure sequences differ"
tasks = {}
def add(setname, vexp, vpos):
    c = CFG[V[vexp][0]]
    for k, e in enumerate(EXP[vexp].itertuples()):
        ra, dec = TR[vpos][0][k], TR[vpos][1][k]; x, y = mlib.tan_project(ra, dec, c["ra0"], c["dec0"]); cov, det = mlib.covered(np.array([float(x)]), np.array([float(y)]), FPS[vexp][(e.exp, e.filt)], 2.5)
        if cov[0]: tasks.setdefault((c["prog"], c["catdir"], e.exp, e.filt, int(det[0])), []).append(dict(set=setname, k=k, ra=float(ra), dec=float(dec), mjd=e.mjd))
        else: print("not covered:", setname, k, e.exp, e.filt, flush=True)
add("v1_track", 1, 1); add("v2_track", 2, 2); add("v1pos_on_v2", 2, 1); add("v2pos_on_v1", 1, 2)
print("%d cal files to stream" % len(tasks), flush=True)
def apsum(img, x, y, r):
    x0, y0 = int(round(x)), int(round(y)); k = int(np.ceil(r)) + 1; ys, xs = np.mgrid[y0 - k:y0 + k + 1, x0 - k:x0 + k + 1]; sub = (np.arange(5) + 0.5) / 5 - 0.5; w = np.zeros(ys.shape)
    for dy in sub:
        for dx in sub: w += ((xs + dx - x) ** 2 + (ys + dy - y) ** 2) <= r * r
    w /= 25.0; return float((img[y0 - k:y0 + k + 1, x0 - k:x0 + k + 1] * w).sum()), w.sum()
YY, XX = np.mgrid[-18:19, -18:19]; RR = np.hypot(XX, YY); ANN = (RR >= 9) & (RR <= 18)
def phot(img, x, y):
    x0, y0 = int(round(x)), int(round(y)); b = np.nanmedian(img[y0 - 18:y0 + 19, x0 - 18:x0 + 19][ANN]); s, a = apsum(img, x, y, R2); return s - b * a
def cutpad(arr, x0, y0, fill):
    o = np.full((2 * HALF + 1, 2 * HALF + 1), fill, dtype=arr.dtype); ya, yb, xa, xb = max(y0 - HALF, 0), min(y0 + HALF + 1, arr.shape[0]), max(x0 - HALF, 0), min(x0 + HALF + 1, arr.shape[1])
    if yb > ya and xb > xa: o[ya - (y0 - HALF):yb - (y0 - HALF), xa - (x0 - HALF):xb - (x0 - HALF)] = arr[ya:yb, xa:xb]
    return o
lock = threading.Lock(); CUT = {}; ROWS = []
def work(item):
    (prog, catdir, exp, filt, det), tg = item; name = "%s_wfi%02d_%s" % (exp, det, filt); buf = None
    for attempt in range(5):
        try: rq = requests.get(B + "roman/public/%s/L2/%s_cal.asdf" % (prog, name), timeout=900); rq.raise_for_status(); buf = io.BytesIO(rq.content); del rq; break
        except Exception as e:
            if attempt == 4: print("FAILED", name, repr(e)[:100], flush=True); return
    with asdf.open(buf) as af:
        R = af["roman"]; m = R["meta"]; scale = float(m["photometry"]["conversion_megajanskys"]) * float(m["photometry"]["pixel_area"]) * 1e15
        img = np.asarray(R["data"], dtype=np.float64) * scale; dq = np.asarray(R["dq"]); w = m["wcs"]; pos = []
        for t in tg:
            cd = np.cos(np.radians(t["dec"])); p0 = [float(v) for v in w.invert(t["ra"], t["dec"], with_bounding_box=False)]
            pE = [float(v) for v in w.invert(t["ra"] + 1 / 3600.0 / cd, t["dec"], with_bounding_box=False)]; pN = [float(v) for v in w.invert(t["ra"], t["dec"] + 1 / 3600.0, with_bounding_box=False)]
            pos.append((t, p0[0], p0[1], pE[0] - p0[0], pE[1] - p0[1], pN[0] - p0[0], pN[1] - p0[1]))
    buf.close(); med = np.nanmedian(img[::7, ::7]); imgf = np.where(np.isfinite(img) & ((dq & 1) == 0), img, med); rng = np.random.default_rng(abs(hash(name)) % 2 ** 31)
    c = pd.read_parquet("%s/%s_%s.parquet" % (catdir, exp, filt)); c = c[c.det == det]
    s = c[(~c.is_extended) & (c.psf_flux / c.psf_flux_err > 50) & (c.image_flags == 0) & (c.psf_flags == 0) & (c.nn_distance > 2.5) & (c.x_psf > 60) & (c.x_psf < 4027) & (c.y_psf > 60) & (c.y_psf < 4027)].nlargest(60, "psf_flux")
    apc = np.median([q.psf_flux / phot(imgf, q.x_psf, q.y_psf) for q in s.itertuples()]) if len(s) >= 5 else np.nan
    for t, x, y, jxE, jyE, jxN, jyN in pos:
        if not (np.isfinite(x) and np.isfinite(y) and 22 < x < 4065 and 22 < y < 4065): print("  off detector", name, t["set"], t["k"], x, y, flush=True); continue
        f = phot(imgf, x, y); v = []
        for _ in range(200):
            px, py = x + rng.uniform(-100, 100), y + rng.uniform(-100, 100)
            if 25 < px < 4062 and 25 < py < 4062 and np.hypot(px - x, py - y) > 12: v.append(phot(imgf, px, py))
        v = np.array(v); v = v[np.isfinite(v)]
        for _ in range(4): md = np.median(v); mad = 1.4826 * np.median(np.abs(v - md)); v = v[np.abs(v - md) < 3 * mad]
        e = 1.4826 * np.median(np.abs(v - np.median(v))); x0, y0 = int(round(x)), int(round(y)); dqa = dq[y0 - 2:y0 + 3, x0 - 2:x0 + 3]
        d = np.hypot(c.x_psf.values - x, c.y_psf.values - y); j = np.argmin(d) if len(c) else -1; hit = j >= 0 and d[j] < 2.5
        row = dict(set=t["set"], k=t["k"], exp=exp, filt=filt, det=det, mjd=t["mjd"], ra=t["ra"], dec=t["dec"], x=x, y=y, fx=x - x0, fy=y - y0, jxE=jxE, jyE=jyE, jxN=jxN, jyN=jyN, flux=f * apc, err=e * apc, sn=f / e, apc=apc,
                   nbad=int(((dqa & 1) > 0).sum()), dq_or=int(np.bitwise_or.reduce(dqa.ravel())), cat_sep_px=float(d[j]) if hit else np.nan, cat_flux=float(c.psf_flux.values[j]) if hit else np.nan,
                   cat_sn=float(c.psf_flux.values[j] / c.psf_flux_err.values[j]) if hit else np.nan, cat_flags=int(c.image_flags.values[j]) if hit else -1, cat_fwhm=float(c.fwhm.values[j]) if hit else np.nan)
        with lock:
            ROWS.append(row); CUT["%s|%02d|%s" % (t["set"], t["k"], filt)] = np.where((cutpad(dq, x0, y0, 1) & 1) > 0, np.nan, cutpad(img, x0, y0, np.nan)).astype(np.float32)
    print("  done", name, len(pos), flush=True)
with ThreadPoolExecutor(NTH) as ex: list(ex.map(work, sorted(tasks.items(), key=lambda kv: kv[0][2:])))
F = pd.DataFrame(ROWS).sort_values(["set", "k"]).reset_index(drop=True); F.to_csv(OUT + "/pixels_forced.csv", index=False); np.savez_compressed(OUT + "/pixels_cutouts.npz", **CUT)
pd.set_option("display.width", 250)
for s, g in F.groupby("set"):
    q = g[g.filt != "f213"]; print("%s: %d exposures (%d non-F213); S/N %s ; non-F213: >=3 sigma %d, >=5 sigma %d, stacked %.1f" % (s, len(g), len(q), " ".join("%.1f" % v for v in g.sn), (q.sn >= 3).sum(), (q.sn >= 5).sum(), q.sn.sum() / np.sqrt(max(len(q), 1))), flush=True)
