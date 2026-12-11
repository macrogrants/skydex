"""Pixel-level forced photometry and cutouts on L2 cal images for a candidate list.
usage (from the project root):
   06_forced.py <field> <cands.csv> <tag> [--filters f129,f158] [--one-per-visit] [--threads 8]
cands.csv needs columns: id, ra, dec  (optional column 'filters': comma list restricting filters for that candidate)
For every exposure of the field (in the chosen filters) whose detector contains the position (>=20 px inside), the cal file
is downloaded, measured and deleted.  Outputs in work/transients/<field>/forced_<tag>/:
   forced.csv      one row per candidate x detector-exposure: aperture fluxes (nJy, aperture-corrected to total using
                   bright point sources of the same detector-exposure), empirical sky-aperture noise, dq summary
   cut_<id>.npz    61x61 px cutouts (data in nJy/pixel, err, dq) for every measured exposure
Resumable: rows already in forced.csv are skipped."""
import sys, os, warnings, argparse, threading, numpy as np, pandas as pd
sys.path.insert(0, "code"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.simplefilter("ignore")
import asdf, tlib
from s3util import get, B
import io, requests
from fields import FIELDS
from concurrent.futures import ThreadPoolExecutor
ap = argparse.ArgumentParser()
ap.add_argument("field"); ap.add_argument("cands"); ap.add_argument("tag")
ap.add_argument("--filters", default=""); ap.add_argument("--one-per-visit", action="store_true"); ap.add_argument("--threads", type=int, default=8)
ap.add_argument("--per-epoch", type=int, default=0, help="at most N exposures per candidate, epoch and filter (different pixel sets first)")
a = ap.parse_args()
cfg = FIELDS[a.field]; out = "work/transients/%s/forced_%s" % (a.field, a.tag); os.makedirs(out, exist_ok=True)
tmp = "work/transients/tmp/cal_%s_%s" % (a.field, a.tag); os.makedirs(tmp, exist_ok=True)
ex = pd.read_csv("work/transients/%s/exposures_labeled.csv" % a.field, dtype={"prog": str})
cands = pd.read_csv(a.cands, dtype={"id": str})
filters = a.filters.split(",") if a.filters else cfg["filters"]
ex = ex[ex.filt.isin(filters)]
if a.one_per_visit: ex = ex.sort_values("mjd_mid").groupby(["visit", "filt"], as_index=False).first()
fp = tlib.load_footprints(cfg["progs"], cfg["ra0"], cfg["dec0"])
pixset_of = dict(zip(ex.exp, ex.pixset))
cx, cy = tlib.tan_project(cands.ra, cands.dec, cfg["ra0"], cfg["dec0"])
HALF = 30; R2 = 0.2 / 0.11; R4 = 0.4 / 0.11   # nominal pixel scale 0.11"; exact scale folded into the empirical aperture correction

def apsum(img, x, y, r):
    """sum over a circular aperture with 5x5 sub-pixel sampling"""
    x0, y0 = int(round(x)), int(round(y)); k = int(np.ceil(r)) + 1
    ys, xs = np.mgrid[y0 - k:y0 + k + 1, x0 - k:x0 + k + 1]
    sub = (np.arange(5) + 0.5) / 5 - 0.5
    w = np.zeros(ys.shape)
    for dy in sub:
        for dx in sub: w += ((xs + dx - x) ** 2 + (ys + dy - y) ** 2) <= r * r
    w /= 25.0
    return float((img[y0 - k:y0 + k + 1, x0 - k:x0 + k + 1] * w).sum()), w, (y0 - k, y0 + k + 1, x0 - k, x0 + k + 1)

def measure(img, dq, x, y, rng):
    """background-subtracted aperture fluxes at (x,y) + empirical noise from random sky apertures within +-100 px"""
    yy, xx = np.mgrid[-18:19, -18:19]; rr = np.hypot(xx, yy)
    x0, y0 = int(round(x)), int(round(y))
    ann = img[y0 - 18:y0 + 19, x0 - 18:x0 + 19][(rr >= 9) & (rr <= 18)]
    bkg = np.nanmedian(ann)
    o = {}
    for nm, r in (("ap02", R2), ("ap04", R4)):
        s, w, (ya, yb, xa, xb) = apsum(img, x, y, r)
        o["f_" + nm] = s - bkg * w.sum()
        o["nbad_" + nm] = int(((dq[ya:yb, xa:xb] & 1) > 0)[w > 0].sum())
        o["dqor_" + nm] = int(np.bitwise_or.reduce(dq[ya:yb, xa:xb][w > 0]))
        # empirical noise: same measurement at random positions (iteratively clipped => sky-dominated)
        v = []
        for _ in range(150):
            px = x + rng.uniform(-100, 100); py = y + rng.uniform(-100, 100)
            if not (25 < px < 4062 and 25 < py < 4062) or np.hypot(px - x, py - y) < 12: continue   # sky apertures stay on the detector
            s2, w2, _ = apsum(img, px, py, r)
            qx, qy = int(round(px)), int(round(py))
            b2 = np.nanmedian(img[qy - 18:qy + 19, qx - 18:qx + 19][(rr >= 9) & (rr <= 18)])
            v.append(s2 - b2 * w2.sum())
        v = np.array(v); v = v[np.isfinite(v)]
        for _ in range(4):
            med = np.median(v); mad = 1.4826 * np.median(np.abs(v - med)); v = v[np.abs(v - med) < 3 * mad]
        o["e_" + nm] = float(1.4826 * np.median(np.abs(v - np.median(v))))
    o["bkg"] = float(bkg)
    return o

def cutpad(arr, x0, y0, fill):
    """(2*HALF+1)^2 cutout centred on (x0,y0), padded with `fill` beyond the detector edge"""
    out = np.full((2 * HALF + 1, 2 * HALF + 1), fill, dtype=arr.dtype)
    ya, yb, xa, xb = max(y0 - HALF, 0), min(y0 + HALF + 1, arr.shape[0]), max(x0 - HALF, 0), min(x0 + HALF + 1, arr.shape[1])
    out[ya - (y0 - HALF):yb - (y0 - HALF), xa - (x0 - HALF):xb - (x0 - HALF)] = arr[ya:yb, xa:xb]
    return out

lock = threading.Lock()
done = set()
fcsv = out + "/forced.csv"
if os.path.exists(fcsv):
    p = pd.read_csv(fcsv, dtype={"id": str}); done = set(zip(p.id, p.exp))
# task list: (exp, filt, det) -> list of candidate indices
tasks = {}
for r in ex.itertuples():
    for det, poly in fp.get((r.exp, r.filt), []):
        m = tlib.inside_margin(cx, cy, poly, 1.5)
        for i in np.where(m)[0]:
            if "filters" in cands.columns and isinstance(cands.filters[i], str) and r.filt not in cands.filters[i].split(","): continue
            if (cands.id[i], r.exp) in done: continue
            tasks.setdefault((r.exp, r.filt, det, r.prog, r.epoch, r.half, r.mjd_mid), []).append(i)
if a.per_epoch:
    # keep at most N exposures per (candidate, epoch, filter), cycling through pixel sets so that different pixels are sampled
    per = {}
    for key, idx in tasks.items():
        for i in idx: per.setdefault((i, key[4], key[1]), []).append(key)
    keep = {}
    for (i, ep, filt), keys in per.items():
        bypix = {}
        for k in sorted(keys, key=lambda k: k[6]): bypix.setdefault(pixset_of[k[0]], []).append(k)
        order = []
        while any(bypix.values()) and len(order) < a.per_epoch:
            for ps in list(bypix):
                if bypix[ps] and len(order) < a.per_epoch: order.append(bypix[ps].pop(0))
        for k in order: keep.setdefault(k, []).append(i)
    tasks = keep
print(len(tasks), "detector-exposures to fetch for", len(cands), "candidates", flush=True)
cuts = {}

def work(item):
    (exp, filt, det, prog, epoch, half, mjd), idx = item
    name = "%s_wfi%02d_%s" % (exp, det, filt)
    w = asdf.open("work/transients/wcs/%s/%s_wcs.asdf" % (prog, name))["roman"]["wcs_l2"]
    pos = [(i, *map(float, w.invert(cands.ra[i], cands.dec[i]))) for i in idx]
    pos = [(i, x, y) for i, x, y in pos if 20 < x < 4067 and 20 < y < 4067]   # >=20 px from the edge (first runs used 40 px)
    if not pos: return []
    # the cal file (~210 MB) is streamed into memory and never written to disk (the shared disk was the bottleneck)
    buf = None
    for attempt in range(5):
        try:
            rq = requests.get(B + "roman/public/%s/L2/%s_cal.asdf" % (prog, name), timeout=600); rq.raise_for_status(); buf = io.BytesIO(rq.content); del rq; break
        except Exception as e:
            if attempt == 4: raise
    rows = []
    try:
        with asdf.open(buf) as af:
            R = af["roman"]; m = R["meta"]
            scale = float(m["photometry"]["conversion_megajanskys"]) * float(m["photometry"]["pixel_area"]) * 1e15   # nJy per (DN/s) per pixel
            img = np.asarray(R["data"], dtype=np.float64) * scale; dq = np.asarray(R["dq"]); err = np.asarray(R["err"], dtype=np.float32) * scale
        img[(dq & 1) > 0] = np.nan
        img_f = np.where(np.isfinite(img), img, np.nanmedian(img[::7, ::7]))
        # empirical aperture correction from bright clean point sources of this detector-exposure
        c = pd.read_parquet("work/transients/cat/%s/%s_%s.parquet" % (prog, exp, filt))
        c = c[(c.det == det) & (~c.is_extended) & (c.psf_flux / c.psf_flux_err > 50) & (c.image_flags == 0) & (c.psf_flags == 0)
              & (c.nn_distance > 2.5) & (c.x_psf > 60) & (c.x_psf < 4027) & (c.y_psf > 60) & (c.y_psf < 4027)].nlargest(60, "psf_flux")
        rng = np.random.default_rng(12345)
        ac = {"ap02": [], "ap04": []}
        for s in c.itertuples():
            yy, xx = np.mgrid[-18:19, -18:19]; rr = np.hypot(xx, yy)
            x0, y0 = int(round(s.x_psf)), int(round(s.y_psf))
            b = np.nanmedian(img_f[y0 - 18:y0 + 19, x0 - 18:x0 + 19][(rr >= 9) & (rr <= 18)])
            for nm, r in (("ap02", R2), ("ap04", R4)):
                sm, wt, _ = apsum(img_f, s.x_psf, s.y_psf, r); ac[nm].append(s.psf_flux / (sm - b * wt.sum()))
        apc = {k: (float(np.median(v)) if len(v) >= 5 else np.nan) for k, v in ac.items()}
        for i, x, y in pos:
            o = measure(img_f, dq, x, y, rng)
            o.update(id=cands.id[i], exp=exp, filt=filt, det=det, epoch=epoch, half=half, mjd=mjd, x=x, y=y, apc02=apc["ap02"], apc04=apc["ap04"], nstar=len(c))
            for nm in ("ap02", "ap04"):
                o["F_" + nm] = o["f_" + nm] * apc[nm]; o["E_" + nm] = o["e_" + nm] * apc[nm]      # total-flux scale (nJy)
            rows.append(o)
            x0, y0 = int(round(x)), int(round(y))
            with lock:
                cuts.setdefault(cands.id[i], {})[name] = dict(data=cutpad(img, x0, y0, np.nan).astype(np.float32), dq=cutpad(dq, x0, y0, 1),
                                                             err=cutpad(err, x0, y0, np.nan), xy=np.array([x, y]), mjd=mjd)
    finally:
        buf.close()
    with lock:
        pd.DataFrame(rows).to_csv(fcsv, mode="a", header=not os.path.exists(fcsv), index=False)
    return rows

with ThreadPoolExecutor(a.threads) as pool:
    for k, r in enumerate(pool.map(work, sorted(tasks.items()))):
        if k % 10 == 0: print(k, "/", len(tasks), flush=True)
for cid, d in cuts.items():
    f = "%s/cut_%s.npz" % (out, cid); old = {}
    if os.path.exists(f):
        with np.load(f, allow_pickle=True) as z: old = {k: z[k] for k in z.files}
    for name, v in d.items():
        for kk, arr in v.items(): old["%s|%s" % (name, kk)] = arr
    np.savez_compressed(f, **old)
print("done", flush=True)
