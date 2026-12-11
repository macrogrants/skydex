"""Pixel-level vetting of survivors on L2 calibrated images (rule V): cut-outs and forced aperture photometry along the track in
EVERY exposure of the stare that covers the predicted position (whether or not the catalogue has a detection there), plus
reference cut-outs of the same sky position when the object is elsewhere (other dates for program 1049; exposures of the same
stare in which the object is >= 1" away otherwise).
usage: 06_vet_pixels.py <stare> <tier> [--sid a,b,...] [--threads 6] [--nref 2] [--table file.csv]
   (--table: instead of the survivor file, a CSV with columns sid, xi, eta, t_h, rateE, rateN in the stare's tangent plane)
Each cal file (~207 MB) is streamed into memory, measured and dropped; nothing large is kept.
-> work/movers/vet/<sid>.npz (61x61 px cut-outs, nJy/pixel), <sid>_forced.csv, <sid>.png
Forced photometry: 0.2" radius aperture, local annulus background (1.0"-2.0"), aperture-corrected to total flux with bright clean
point sources of the same detector-exposure, noise = robust scatter of the same measurement at random positions within 11"."""
import sys, os, io, warnings, threading, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.simplefilter("ignore")
import asdf, mlib
from concurrent.futures import ThreadPoolExecutor
stare, tier = sys.argv[1:3]; arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
cfg = mlib.stares()[stare]; out = mlib.W + "/vet"; os.makedirs(out, exist_ok=True); ra0, dec0 = cfg["ra0"], cfg["dec0"]; NREF = int(arg("--nref", 2)); NTH = int(arg("--threads", 6))
SV = pd.read_csv(arg("--table", "%s/search/%s_%s_survivors.csv" % (mlib.W, stare, tier))); want = arg("--sid", "")
if want: SV = SV[SV.sid.isin(want.split(","))]
SV = SV[[not os.path.exists("%s/%s_forced.csv" % (out, s)) for s in SV.sid]].reset_index(drop=True)
EX = pd.DataFrame(cfg["exps"]).sort_values("mjd").reset_index(drop=True); Texp = (EX.mjd.values - EX.mjd.min()) * 24.0
FOOT = pd.read_csv(cfg["catdir"] + "/footprints.csv"); FOOT["filt"] = FOOT.filt.str.lower(); FP = mlib.polygons(FOOT, ra0, dec0); B = "https://stpubdata.s3.amazonaws.com/"; HALF = 30; R2 = 0.2 / 0.11
tasks = {}
def add(exp, filt, mjd, x, y, sid, kind, dt_h):
    cov, det = mlib.covered(np.array([x]), np.array([y]), FP[(exp, filt)], 2.5)
    if cov[0]:
        ra, dec = mlib.tan_deproject(x, y, ra0, dec0); tasks.setdefault((exp, filt, int(det[0])), []).append(dict(sid=sid, kind=kind, ra=float(ra), dec=float(dec), mjd=mjd, t_h=dt_h))
for r in SV.itertuples():
    for k, e in enumerate(EX.itertuples()):
        dt = Texp[k] - r.t_h; add(e.exp, e.filt, e.mjd, r.xi + r.rateE * dt, r.eta + r.rateN * dt, r.sid, "track", Texp[k])
        if cfg["veto"] == "i" and abs(dt) * np.hypot(r.rateE, r.rateN) >= 1.0: add(e.exp, e.filt, e.mjd, r.xi, r.eta, r.sid, "ref", Texp[k])
    if cfg["veto"] == "x":
        O = pd.DataFrame(cfg["other"]); O["adt"] = np.abs(O.mjd - cfg["mjd_mid"])
        for f, g in O.sort_values("adt").groupby("filt"):
            n = 0
            for o in g.itertuples():
                n0 = sum(len(v) for v in tasks.values()); add(o.exp, o.filt, o.mjd, r.xi, r.eta, r.sid, "ref", (o.mjd - EX.mjd.min()) * 24.0)
                n += sum(len(v) for v in tasks.values()) - n0
                if n >= NREF: break
print("%s: %d survivors to vet, %d cal files to stream" % (stare, len(SV), len(tasks)), flush=True)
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
    (exp, filt, det), tg = item; name = "%s_wfi%02d_%s" % (exp, det, filt); buf = None
    for attempt in range(5):
        try: rq = requests.get(B + "roman/public/%s/L2/%s_cal.asdf" % (cfg["prog"], name), timeout=900); rq.raise_for_status(); buf = io.BytesIO(rq.content); del rq; break
        except Exception as e:
            if attempt == 4: print("FAILED", name, repr(e)[:100], flush=True); return
    with asdf.open(buf) as af:
        R = af["roman"]; m = R["meta"]; scale = float(m["photometry"]["conversion_megajanskys"]) * float(m["photometry"]["pixel_area"]) * 1e15
        img = np.asarray(R["data"], dtype=np.float64) * scale; dq = np.asarray(R["dq"]); w = m["wcs"]
        pos = [(t, *[float(v) for v in w.invert(t["ra"], t["dec"], with_bounding_box=False)]) for t in tg]
    buf.close(); med = np.nanmedian(img[::7, ::7]); imgf = np.where(np.isfinite(img) & ((dq & 1) == 0), img, med); rng = np.random.default_rng(abs(hash(name)) % 2 ** 31)
    c = pd.read_parquet("%s/%s_%s.parquet" % (cfg["catdir"], exp, filt)); c = c[c.det == det]
    s = c[(~c.is_extended) & (c.psf_flux / c.psf_flux_err > 50) & (c.image_flags == 0) & (c.psf_flags == 0) & (c.nn_distance > 2.5) & (c.x_psf > 60) & (c.x_psf < 4027) & (c.y_psf > 60) & (c.y_psf < 4027)].nlargest(60, "psf_flux")
    apc = np.median([q.psf_flux / phot(imgf, q.x_psf, q.y_psf) for q in s.itertuples()]) if len(s) >= 5 else np.nan
    for t, x, y in pos:
        if not (np.isfinite(x) and np.isfinite(y) and 22 < x < 4065 and 22 < y < 4065): continue
        f = phot(imgf, x, y); v = []
        for _ in range(200):
            px, py = x + rng.uniform(-100, 100), y + rng.uniform(-100, 100)
            if 25 < px < 4062 and 25 < py < 4062 and np.hypot(px - x, py - y) > 12: v.append(phot(imgf, px, py))
        v = np.array(v); v = v[np.isfinite(v)]
        for _ in range(4): md = np.median(v); mad = 1.4826 * np.median(np.abs(v - md)); v = v[np.abs(v - md) < 3 * mad]
        e = 1.4826 * np.median(np.abs(v - np.median(v))); x0, y0 = int(round(x)), int(round(y)); dqa = dq[y0 - 2:y0 + 3, x0 - 2:x0 + 3]
        d = np.hypot(c.x_psf.values - x, c.y_psf.values - y); j = np.argmin(d) if len(c) else -1; hit = j >= 0 and d[j] < 2.5
        row = dict(sid=t["sid"], kind=t["kind"], exp=exp, filt=filt, det=det, mjd=t["mjd"], t_h=t["t_h"], x=x, y=y, flux=f * apc, err=e * apc, sn=f / e, apc=apc, nbad=int(((dqa & 1) > 0).sum()), dq_or=int(np.bitwise_or.reduce(dqa.ravel())),
                   cat_sep_px=float(d[j]) if hit else np.nan, cat_flux=float(c.psf_flux.values[j]) if hit else np.nan, cat_sn=float(c.psf_flux.values[j] / c.psf_flux_err.values[j]) if hit else np.nan,
                   cat_flags=int(c.image_flags.values[j]) if hit else -1, cat_fwhm=float(c.fwhm.values[j]) if hit else np.nan, cat_sharp=float(c.sharpness.values[j]) if hit else np.nan)
        with lock:
            ROWS.append(row); CUT.setdefault(t["sid"], {})["%s|%s|%s|%.5f" % (t["kind"], name, filt, t["t_h"])] = np.where((cutpad(dq, x0, y0, 1) & 1) > 0, np.nan, cutpad(img, x0, y0, np.nan)).astype(np.float32)
    print("  done", name, len(pos), flush=True)
with ThreadPoolExecutor(NTH) as ex: list(ex.map(work, sorted(tasks.items())))
F = pd.DataFrame(ROWS)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
for r in SV.itertuples():
    f = F[F.sid == r.sid].sort_values(["kind", "t_h"], ascending=[False, True]) if len(F) else F
    if not len(f): print("no pixels for", r.sid); continue
    f.to_csv("%s/%s_forced.csv" % (out, r.sid), index=False); np.savez_compressed("%s/%s.npz" % (out, r.sid), **CUT[r.sid])
    tr = f[f.kind == "track"]; rf = f[f.kind == "ref"]; n = max(len(tr), len(rf), 1); fig, ax = plt.subplots(2, n, figsize=(1.55 * n, 3.6), squeeze=False)
    for a in ax.ravel(): a.set_xticks([]); a.set_yticks([])
    for row, g in ((0, tr), (1, rf)):
        for i, q in enumerate(g.itertuples()):
            key = [k for k in CUT[r.sid] if k.startswith("%s|%s_wfi%02d_%s|" % (q.kind, q.exp, q.det, q.filt)) and abs(float(k.split("|")[-1]) - q.t_h) < 1e-4][0]; im = CUT[r.sid][key][10:51, 10:51]
            md = np.nanmedian(im); sg = 1.4826 * np.nanmedian(np.abs(im - md)); ax[row, i].imshow(im, origin="lower", cmap="gray", vmin=md - 2 * sg, vmax=md + 9 * sg, interpolation="nearest")
            for (xa, xb, ya, yb) in ((20, 20, 26, 30), (20, 20, 10, 14), (26, 30, 20, 20), (10, 14, 20, 20)): ax[row, i].plot([xa, xb], [ya, yb], color="tab:orange", lw=0.7)
            ax[row, i].set_title("%s %s d%02d\n%+.0f min S/N %.1f%s" % ("" if row == 0 else "REF", q.filt, q.det, (q.t_h - r.t_h) * 60 if abs(q.t_h - r.t_h) < 30 else (q.t_h - r.t_h) * 60, q.sn, "" if np.isnan(q.cat_sn) else " cat"), fontsize=5.5)
    fig.suptitle("%s  n=%d  %.2f\"/h PA %.0f  RA %.5f Dec %.5f  top: along the track (4.5\" boxes, detector frame); bottom: same sky position at other times" % (r.sid, r.n if "n" in SV else 0, np.hypot(r.rateE, r.rateN), np.degrees(np.arctan2(r.rateE, r.rateN)) % 360, r.ra if "ra" in SV else 0, r.dec if "dec" in SV else 0), fontsize=6.5)
    fig.tight_layout(); fig.savefig("%s/%s.png" % (out, r.sid), dpi=130); plt.close(fig)
    print("%s: track exposures %d (catalogue detections %d); forced S/N: %s ; ref S/N: %s" % (r.sid, len(tr), tr.cat_sn.notna().sum(), " ".join("%.1f" % v for v in tr.sn), " ".join("%.1f" % v for v in rf.sn)), flush=True)
