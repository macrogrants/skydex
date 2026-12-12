"""Skydex cutouts for a program-1084 candidate from the L2 cutouts saved by cls_lightcurve.py (work/transients2/cls/p1084_t/cut/<id>/).
Outputs: skydex/<dir>/<filter>_<tag>.webp with tag = before (mean of every exposure dated before 2026-10-29), d1029, d1106, d12
(means of the exposures of 2026-10-29, 2026-11-06/07 and 2026-12-01..07), after (mean of all exposures from 2026-10-29 on) and diff
(after minus before); do-not-use, dead and hot pixels excluded (white where no exposure has data), resampled north up, east left
with each cutout's local WCS Jacobian, 6.7 arcsec, 512x512, one linear stretch per filter (the difference uses the same stretch);
and work/transients2/p1084_t/<id>/cutouts_overview.png (all filters).   usage: p1084_assets.py <id>  (no network)"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, glob, numpy as np
from PIL import Image
BADBITS = 1 | 1024 | 2048      # as in cls_measure.py: do-not-use, dead, hot
from scipy.ndimage import map_coordinates
CID = sys.argv[1]; dst = {"P1084_T57": "skydex/p1084-t57", "P1084_T60": "skydex/p1084-t60"}[CID]; H = 30; PS = 0.11; st = {}; os.makedirs(dst, exist_ok=True)
gy, gx = np.mgrid[-H:H + 1, -H:H + 1]; E = -gx * PS; N = gy * PS        # east to the left
for p in sorted(glob.glob("work/transients2/cls/p1084_t/cut/%s/*.npz" % CID)):
    n = os.path.basename(p)[:-4]; z = np.load(p, allow_pickle=True); filt = n.split("_")[-1]; mjd = float(z["mjd"])
    Ji = np.linalg.inv(z["J"]); xy = 60 + np.asarray(z["xy"], float) - np.asarray(z["x0y0"], float)
    d = Ji @ np.vstack([E.ravel(), N.ravel()]); img = z["data"].astype(float); img[(z["dq"] & BADBITS) > 0] = np.nan
    res = map_coordinates(img, [xy[1] + d[1], xy[0] + d[0]], order=1, cval=np.nan).reshape(gx.shape)
    tag = "before" if mjd < 61342 else ("d1029" if mjd < 61344 else ("d1106" if mjd < 61355 else "d12"))
    r = res - np.nanmedian(res); st.setdefault((filt, tag), []).append(r)
    if tag != "before": st.setdefault((filt, "after"), []).append(r)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, warnings
warnings.simplefilter("ignore")
F = [f for f in ["f087", "f106", "f129", "f146", "f158", "f184"] if any(k[0] == f for k in st)]; T = ("before", "d1029", "d1106", "d12", "after", "diff"); fig, ax = plt.subplots(len(F), len(T), figsize=(2.5 * len(T), 2.5 * len(F)), squeeze=False)
lab = {"before": "before 2026-10-29", "d1029": "2026-10-29", "d1106": "2026-11-06/07", "d12": "2026-12-01..07", "after": "all from 2026-10-29", "diff": "after minus before"}
for i, f in enumerate(F):
    sig = np.nanmedian([1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r))) for k in st if k[0] == f for r in st[k]]) / 1.4
    hi = 22 * sig
    for j, tag in enumerate(T):
        if tag == "diff":
            if (f, "after") not in st or (f, "before") not in st: ax[i, j].axis("off"); continue
            m = np.nanmean(st[(f, "after")], axis=0) - np.nanmean(st[(f, "before")], axis=0); nexp = len(st[(f, "after")])
        else:
            Lst = st.get((f, tag), [])
            if not Lst: ax[i, j].axis("off"); continue
            m = np.nanmean(Lst, axis=0); nexp = len(Lst)
        g = np.flipud(np.nan_to_num(np.clip((m + 2 * sig) / (hi + 2 * sig), 0, 1), nan=1.0))
        Image.fromarray((255 * g).astype(np.uint8)).resize((512, 512), Image.NEAREST).convert("RGB").save("%s/%s_%s.webp" % (dst, f, tag), "WEBP", quality=82, method=6)
        ax[i, j].imshow(1 - g, cmap="gray", vmin=0, vmax=1); ax[i, j].set_xticks([]); ax[i, j].set_yticks([]); ax[i, j].set_title("%s %s (%d exp)" % (f.upper(), lab[tag], nexp), fontsize=8)
        print(f, tag, nexp, "exposures", os.path.getsize("%s/%s_%s.webp" % (dst, f, tag)), "bytes")
fig.suptitle("%s  north up, east left, 6.7 arcsec; candidate at centre" % CID, fontsize=9); fig.tight_layout(); fig.savefig("work/transients2/p1084_t/%s/cutouts_overview.png" % CID, dpi=70)
