"""C1020_T14 sits 1.13 arcsec from the centre of a galaxy.  How much of the 0.2 arcsec aperture flux at its position is galaxy light?
Estimate: the same aperture measurement (same annulus background) at the point diametrically opposite across the galaxy centre
(candidate + 2 x the offset to the catalogue centre: 1.12 arcsec east, 1.96 arcsec south), and at two points 90 degrees round, at the
same distance from the centre.  If the galaxy were point-symmetric the opposite point would carry the same galaxy light.  Uses the
saved L2 cutouts and the calibration of exposures.csv (flux scale = the candidate's calibrated flux over its raw aperture sum).
usage: c1020_mirror.py  -> work/transients2/c1020_t/C1020_T14/mirror.txt, mirror.csv   (no network)"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cls_measure as M
CID = "C1020_T14"; W = "work/transients2/c1020_t/%s/" % CID; ex = pd.read_csv(W + "exposures.csv"); GC = np.array([0.56, -0.98])      # galaxy centre minus candidate, arcsec (E, N)
pts = {"opposite": 2 * GC, "side_a": GC + np.array([-GC[1], GC[0]]), "side_b": GC - np.array([-GC[1], GC[0]])}; rows = []
for p in sorted(glob.glob("work/transients2/cls/vet4/cut/%s/*.npz" % CID)):
    z = np.load(p, allow_pickle=True); n = os.path.basename(p)[:-4]; filt = n.split("_")[-1]; Ji = np.linalg.inv(z["J"]); o0 = M.measure_cut(z)
    e = ex[(np.abs(ex.mjd - float(z["mjd"])) < 2e-4) & (ex.filt == filt) & (np.abs(ex.x - float(z["xy"][0])) < 3)]
    if o0 is None or len(e) != 1: print("skip", n, len(e)); continue
    e = e.iloc[0]; sc = e.F_ap02 / o0["f_ap02"]; r = dict(name=n, filt=filt, ep=1 if float(z["mjd"]) < 61342 else 2, cand=e.F_ap02, err=e.E_ap02)
    for k, (dE, dN) in pts.items():
        d = Ji @ np.array([dE, dN]); o = M.measure_cut(z, dx=d[0], dy=d[1]); r[k] = o["f_ap02"] * sc if o else np.nan; r[k + "_nbad"] = o["nbad_ap02"] if o else -1
    rows.append(r)
o = pd.DataFrame(rows); o.to_csv(W + "mirror.csv", index=False, float_format="%.2f"); L = []
L.append("C1020_T14: 0.2 arcsec aperture flux (nJy) at the candidate and at three points 1.13 arcsec from the galaxy centre (opposite; side_a, side_b = 90 degrees round), means per filter and epoch")
for (f, ep), g in o.groupby(["filt", "ep"]):
    w = 1 / g.err ** 2; m = lambda c: float((g[c] * w).sum() / w.sum()); L.append("%s epoch %d (n=%d): candidate %7.1f +- %.1f   opposite %7.1f   side_a %7.1f   side_b %7.1f   candidate minus opposite %7.1f" % (f, ep, len(g), m("cand"), 1 / np.sqrt(w.sum()), m("opposite"), m("side_a"), m("side_b"), m("cand") - m("opposite")))
L.append("opposite-point flux, epoch 2 minus epoch 1, per filter (should be zero for constant galaxy light): " + "  ".join("%s %+.0f" % (f, g[g.ep == 2].opposite.mean() - g[g.ep == 1].opposite.mean()) for f, g in o.groupby("filt")))
open(W + "mirror.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
