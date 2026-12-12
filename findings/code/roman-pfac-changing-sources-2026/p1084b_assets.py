"""Skydex cutouts for the program-1084 changing sources from the L2 cutouts saved by cls_lightcurve.py: per object and filter the mean
of the reference-date exposures, the mean of the change-date exposures and their difference (change minus reference), with the date
ranges of p1084b_lib.CFG; do-not-use, dead and hot pixels excluded (white where no exposure has data), resampled north up, east left
with each cutout's local WCS Jacobian, 6.7 arcsec, 512x512, one linear stretch per object and filter (the difference uses the same
scale, centred on zero).  WebP, quality lowered until a file is under 140 KB.
usage: p1084b_assets.py <outdir> <id[:f158,f184,...]> [...]   -> <outdir>/<ID>_<filter>_{ref,chg,diff}.webp, and prints the exposure counts"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json, numpy as np, pandas as pd, warnings
from PIL import Image
from scipy.ndimage import map_coordinates
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p1084b_lib as B
warnings.simplefilter("ignore"); BAD = 1 | 1024 | 2048; H = 30; PS = 0.11
gy, gx = np.mgrid[-H:H + 1, -H:H + 1]; E = -gx * PS; N = gy * PS
def resamp(p):
    z = np.load(p, allow_pickle=True); d = np.linalg.inv(z["J"]) @ np.vstack([E.ravel(), N.ravel()]); xy = 60 + np.asarray(z["xy"], float) - np.asarray(z["x0y0"], float)
    img = z["data"].astype(float); img[(z["dq"] & BAD) > 0] = np.nan
    r = map_coordinates(img, [xy[1] + d[1], xy[0] + d[0]], order=1, cval=np.nan).reshape(gx.shape); return r - np.nanmedian(r), float(z["mjd"])
def save(g, path):
    im = Image.fromarray((255 * np.flipud(np.nan_to_num(np.clip(g, 0, 1), nan=1.0))).astype(np.uint8)).resize((512, 512), Image.NEAREST).convert("RGB")
    for q in (82, 70, 55, 40):
        im.save(path, "WEBP", quality=q, method=6)
        if os.path.getsize(path) < 140000: break
    return os.path.getsize(path)
out = sys.argv[1]; os.makedirs(out, exist_ok=True); info = {}
for a in sys.argv[2:]:
    cid, _, fl = a.partition(":"); sense, rr, cr = B.CFG[cid]; short = cid.replace("P1084_", "")
    for filt in (fl.split(",") if fl else ["f158"]):
        A = []; R = []
        for p in B.cut_files(cid, filt):
            try: im, mjd = resamp(p)
            except Exception: continue
            day = (pd.Timestamp("1858-11-17") + pd.Timedelta(days=mjd)).strftime("%m-%d")
            (A if cr[0] <= day <= cr[1] else R if rr[0] <= day <= rr[1] else []).append(im)
        if not A or not R: print(cid, filt, "skipped: reference %d, change %d exposures" % (len(R), len(A))); continue
        a_ = np.nanmean(A, axis=0); r_ = np.nanmean(R, axis=0); sig = 1.4826 * np.nanmedian(np.abs(r_ - np.nanmedian(r_))); hi = max(float(np.nanmax(a_[22:39, 22:39])), 15 * sig)
        sz = [save((r_ + 0.08 * hi) / (1.08 * hi), "%s/%s_%s_ref.webp" % (out, short, filt)), save((a_ + 0.08 * hi) / (1.08 * hi), "%s/%s_%s_chg.webp" % (out, short, filt)), save(0.5 + (a_ - r_) / hi, "%s/%s_%s_diff.webp" % (out, short, filt))]
        info["%s_%s" % (short, filt)] = dict(n_ref=len(R), n_chg=len(A), bytes=sz); print(cid, filt, "reference", len(R), "change", len(A), "exposures; bytes", sz)
json.dump(info, open(out + "/cutouts_info.json", "w"), indent=1)
