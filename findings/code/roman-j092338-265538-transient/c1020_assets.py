"""Skydex cutouts for a program-1020 candidate from the L2 cutouts saved by cls_lightcurve.py (work/transients2/cls/vet4/cut/<id>/).
Outputs: skydex/<dir>/<filter>_<before|after_a|after_b|diff>.webp: mean of the exposures of 2026-10-24 (before), means of 2026-11-01
per detector (after_a = WFI01, both dither positions; after_b = WFI10 for C1020_T14, or for C1020_T16 a = dither at x about 2020,
b = dither at x about 170), and the difference of the 2026-11-01 mean and the 2026-10-24 mean; do-not-use, dead and hot pixels excluded (shown white where no exposure has data), resampled
north up, east left with each cutout's local WCS Jacobian, 6.7 arcsec, 512x512, one linear stretch per filter (the difference uses
the same stretch); and work/transients2/c1020_t/<id>/cutouts_overview.png (all filters).   usage: c1020_assets.py <id>  (no network)"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, glob, numpy as np
from PIL import Image
BADBITS = 1 | 1024 | 2048      # as in cls_measure.py: do-not-use, dead, hot
from scipy.ndimage import map_coordinates
CID = sys.argv[1]; dst = {"C1020_T16": "skydex/c1020-t16", "C1020_T14": "skydex/c1020-t14"}[CID]; H = 30; PS = 0.11; st = {}
gy, gx = np.mgrid[-H:H + 1, -H:H + 1]; E = -gx * PS; N = gy * PS        # east to the left
for p in sorted(glob.glob("work/transients2/cls/vet4/cut/%s/*.npz" % CID)):
    n = os.path.basename(p)[:-4]; z = np.load(p, allow_pickle=True); filt = n.split("_")[-1]; det = n.split("_")[-2]; mjd = float(z["mjd"])
    Ji = np.linalg.inv(z["J"]); xy = 60 + np.asarray(z["xy"], float) - np.asarray(z["x0y0"], float)
    d = Ji @ np.vstack([E.ravel(), N.ravel()]); img = z["data"].astype(float); img[(z["dq"] & BADBITS) > 0] = np.nan
    res = map_coordinates(img, [xy[1] + d[1], xy[0] + d[0]], order=1, cval=np.nan).reshape(gx.shape)
    if mjd < 61342: tag = "before"
    elif CID == "C1020_T14": tag = "after_a" if det == "wfi01" else "after_b"
    else: tag = "after_a" if float(z["xy"][0]) > 1000 else "after_b"
    r = res - np.nanmedian(res); st.setdefault((filt, tag), []).append(r)
    if tag != "before": st.setdefault((filt, "after_all"), []).append(r)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
F = ["f062", "f087", "f106", "f129", "f158", "f184", "f213"]; T = ("before", "after_a", "after_b", "diff"); fig, ax = plt.subplots(len(F), 4, figsize=(10, 2.5 * len(F)))
lab = {"before": "2026-10-24", "after_a": "2026-11-01 " + ("WFI01" if CID == "C1020_T14" else "dither x~2020"), "after_b": "2026-11-01 " + ("WFI10" if CID == "C1020_T14" else "dither x~170"), "diff": "difference"}
for i, f in enumerate(F):
    sig = np.nanmedian([1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r))) for k in st if k[0] == f for r in st[k]]) / 1.4
    hi = 22 * sig if CID == "C1020_T16" else max(22 * sig, 0.6 * np.nanmax(np.nanmean(st[(f, "after_all")], axis=0)[H - 12:H + 13, H - 12:H + 13]))
    for j, tag in enumerate(T):
        if tag == "diff": m = np.nanmean(st[(f, "after_all")], axis=0) - np.nanmean(st[(f, "before")], axis=0); nexp = len(st[(f, "after_all")])
        else:
            Lst = st.get((f, tag), [])
            if not Lst: ax[i, j].axis("off"); continue
            m = np.nanmean(Lst, axis=0); nexp = len(Lst)
        g = np.flipud(np.nan_to_num(np.clip((m + 2 * sig) / (hi + 2 * sig), 0, 1)))
        Image.fromarray((255 * g).astype(np.uint8)).resize((512, 512), Image.NEAREST).convert("RGB").save("%s/%s_%s.webp" % (dst, f, tag), "WEBP", quality=82, method=6)
        ax[i, j].imshow(1 - g, cmap="gray", vmin=0, vmax=1); ax[i, j].set_xticks([]); ax[i, j].set_yticks([]); ax[i, j].set_title("%s %s (%d exp)" % (f.upper(), lab[tag], nexp), fontsize=8)
        print(f, tag, nexp, "exposures")
fig.suptitle("%s  north up, east left, 6.7 arcsec; candidate at centre" % CID, fontsize=9); fig.tight_layout(); fig.savefig("work/transients2/c1020_t/%s/cutouts_overview.png" % CID, dpi=80)
