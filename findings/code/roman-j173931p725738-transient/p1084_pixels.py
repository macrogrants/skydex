"""Pixel-level look at a program-1084 candidate (adapted from c1020_pixels.py; epoch 1 = reference dates before 2026-10-29, epoch 2 = later dates): for every exposure, the 7x7 pixels around the position (background-subtracted, image
units) with their DQ values, and the 0.2 arcsec aperture sum (a) as measured (only do-not-use class pixels replaced by the median),
(b) with EVERY flagged pixel (dq != 0) inside the aperture set to the background, (c) the sum carried by flagged pixels alone.
Shows whether a flagged pixel (e.g. the WARM pixel in the second dither of C1020_T16) carries the signal.
usage: p1084_pixels.py <id>  -> work/transients2/p1084_t/<id>/pixels.txt, pixels.csv   (no network)"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cls_measure as M
CID = sys.argv[1]; W = "work/transients2/p1084_t/%s/" % CID; L = []; rows = []
np.set_printoptions(linewidth=220, precision=1, suppress=True)
for p in sorted(glob.glob("work/transients2/cls/p1084_t/cut/%s/*.npz" % CID), key=lambda q: float(np.load(q, allow_pickle=True)["mjd"])):
    z = np.load(p, allow_pickle=True); n = os.path.basename(p)[:-4]; img = z["data"].astype(float); dq = z["dq"]; bad = ((dq & M.BADBITS) > 0) | ~np.isfinite(img)
    med = np.median(img[~bad]); imf = np.where(bad, med, img); x = M.HALF + (z["xy"][0] - z["x0y0"][0]); y = M.HALF + (z["xy"][1] - z["x0y0"][1]); b = M.bkg_at(imf, x, y)
    s, w, (ya, yb, xa, xb) = M.apflux(imf, x, y, M.R2); fl = dq[ya:yb, xa:xb] != 0; st = imf[ya:yb, xa:xb] - b
    a = float((st * w).sum()); c = float((st * w * fl).sum()); pk = float(st[w > 0.5].max())
    rows.append(dict(name=n, filt=n.split("_")[-1], mjd=float(z["mjd"]), x=float(z["xy"][0]), y=float(z["xy"][1]), ap_all=a, ap_unflagged=a - c, ap_flagged_only=c, n_flagged=int((fl & (w > 0)).sum()), flags=sorted(set(int(v) for v in dq[ya:yb, xa:xb][(w > 0) & fl])), peak=pk,
                     peak_pixel_flag=int(dq[ya:yb, xa:xb][(st * (w > 0.5)) == pk][0])))
    ix, iy = int(round(x)), int(round(y)); L.append("%s  x,y %.1f %.1f  aperture sum %.1f, on unflagged pixels %.1f, on flagged pixels %.1f (image units)" % (n, z["xy"][0], z["xy"][1], a, a - c, c))
    L.append(str(img[iy - 3:iy + 4, ix - 3:ix + 4] - b)); L.append(str(dq[iy - 3:iy + 4, ix - 3:ix + 4])); L.append("")
o = pd.DataFrame(rows); o.to_csv(W + "pixels.csv", index=False, float_format="%.3f"); open(W + "pixels.txt", "w").write("\n".join(L) + "\n")
o["ep"] = np.where(o.mjd < 61342, 1, 2); o["dith"] = (o.x / 50).round() * 50
pd.set_option("display.width", 250); print(o[["name", "ep", "x", "ap_all", "ap_unflagged", "ap_flagged_only", "n_flagged", "flags", "peak", "peak_pixel_flag"]].round(1).to_string(index=False))
g = o[o.ep == 2]; print("epoch 2: aperture sum on unflagged pixels / all pixels, summed over exposures: %.3f ; per dither: %s" % (g.ap_unflagged.sum() / g.ap_all.sum(), {k: round(v.ap_unflagged.sum() / v.ap_all.sum(), 3) for k, v in g.groupby("dith")}))
