"""Skydex cutouts for candidate G1089_T01 from the L2 cutouts saved by cls_lightcurve.py (work/transients2/cls/{n1433t1,g1089_t01}/cut/).
Outputs: skydex/n1433t1/<filter>_<before|after_wfi02|after_wfi05>.webp : means of the exposures of 2026-11-05 (before) and of 2026-11-16/17
per detector (after), do-not-use pixels excluded, resampled north up, east left with each cutout's local WCS Jacobian, 6.7 arcsec, 512x512, one linear stretch per
filter; and work/transients2/n1433t1/cutouts_overview.png (all filters).   usage: n1433_assets.py   (no network)"""
import glob, os, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
dst = "skydex/n1433t1"; H = 30; PS = 0.11; st = {}; seen = set()
gy, gx = np.mgrid[-H:H + 1, -H:H + 1]; E = -gx * PS; N = gy * PS        # east to the left
for run in ("n1433t1", "g1089_t01"):
    for p in sorted(glob.glob("work/transients2/cls/%s/cut/G1089_T01/*.npz" % run)):
        n = os.path.basename(p)[:-4]
        if n in seen: continue
        seen.add(n); z = np.load(p, allow_pickle=True); filt = n.split("_")[-1]; det = n.split("_")[-2]; mjd = float(z["mjd"])
        Ji = np.linalg.inv(z["J"]); xy = 60 + np.asarray(z["xy"], float) - np.asarray(z["x0y0"], float)      # position inside the 121x121 cutout (x0y0 = rounded centre pixel)
        d = Ji @ np.vstack([E.ravel(), N.ravel()]); img = z["data"].astype(float); img[(z["dq"] & 1) > 0] = np.nan      # do-not-use pixels are left out of the means (two such pixels, WFI02 2472,3958 and WFI05 388,2876, fall in the field at one dither position each)
        res = map_coordinates(img, [xy[1] + d[1], xy[0] + d[0]], order=1, cval=np.nan).reshape(gx.shape)
        tag = "before" if mjd < 61355 else "after_" + det
        st.setdefault((filt, tag), []).append(res - np.nanmedian(res))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
F = ["f062", "f087", "f106", "f129", "f158", "f184", "f213"]; fig, ax = plt.subplots(len(F), 3, figsize=(7.5, 2.5 * len(F)))
for i, f in enumerate(F):
    sig = np.nanmedian([1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r))) for k in st if k[0] == f for r in st[k]]) / 1.6
    for j, tag in enumerate(("before", "after_wfi02", "after_wfi05")):
        L = st.get((f, tag), [])
        if not L: ax[i, j].axis("off"); continue
        m = np.nanmean(L, axis=0); g = np.flipud(np.nan_to_num(np.clip((m + 2 * sig) / (22 * sig), 0, 1)))
        Image.fromarray((255 * g).astype(np.uint8)).resize((512, 512), Image.NEAREST).convert("RGB").save("%s/%s_%s.webp" % (dst, f, tag), "WEBP", quality=82, method=6)
        ax[i, j].imshow(1 - g, cmap="gray", vmin=0, vmax=1); ax[i, j].set_xticks([]); ax[i, j].set_yticks([]); ax[i, j].set_title("%s %s (%d exp)" % (f.upper(), tag.replace("_", " "), len(L)), fontsize=8)
        print(f, tag, len(L), "exposures")
fig.suptitle("G1089_T01  north up, east left, 6.7 arcsec; candidate at centre", fontsize=9); fig.tight_layout(); fig.savefig("work/transients2/n1433t1/cutouts_overview.png", dpi=90)
