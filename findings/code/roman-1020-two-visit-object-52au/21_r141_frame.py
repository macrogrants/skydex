"""Visit-to-visit astrometric frame offset near the two-visit object of field r141 (input to rule (c): width of the prior on the
offset of visit 2 relative to visit 1).
Sources of the per-exposure L4 catalogues (S/N >= 30, image_flags & 3 == 0, not extended) within 200 arcsec of the midpoint of the
object's two positions, in the non-F213 exposures of each visit; per source and visit the median position over its exposures
(>= 6 exposures); offset = visit 2 minus visit 1 for sources seen in both (match radius 0.15 arcsec).
usage: 21_r141_frame.py -> work/movers/r141/frame_offset.txt"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
from scipy.spatial import cKDTree
CFG = mlib.stares(); RA0, DEC0 = 0.5 * (140.70519 + 140.75214), 26.96978; L = []; M = {}
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
for v, stare in ((1, "1020_1024_r141"), (2, "1020_1101_r141")):
    c = CFG[stare]; rows = []
    for e in c["exps"]:
        if e["filt"] == "f213": continue
        d = pd.read_parquet("%s/%s_%s.parquet" % (c["catdir"], e["exp"], e["filt"]), columns=["ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "image_flags", "is_extended", "det"])
        x, y = mlib.tan_project(d.ra_psf.values, d.dec_psf.values, RA0, DEC0); m = (np.hypot(x, y) < 200) & (d.psf_flux / d.psf_flux_err >= 30).values & ((d.image_flags.values.astype("int64") & 3) == 0) & (~d.is_extended.values)
        rows.append(pd.DataFrame(dict(x=x[m], y=y[m], det=d.det.values[m], filt=e["filt"], flux=d.psf_flux.values[m])))
    A = pd.concat(rows, ignore_index=True); t = cKDTree(A[["x", "y"]].values); lab = -np.ones(len(A), int); k = 0
    for i in np.argsort(-A.flux.values):
        if lab[i] >= 0: continue
        j = np.array(t.query_ball_point(A[["x", "y"]].values[i], 0.10)); j = j[lab[j] < 0]; lab[j] = k; k += 1
    A["lab"] = lab; g = A.groupby("lab").agg(x=("x", "median"), y=("y", "median"), n=("x", "size"), sx=("x", "std"), sy=("y", "std"), det=("det", lambda s: ",".join(str(int(q)) for q in sorted(set(s))))).reset_index(); M[v] = g[g.n >= 6].reset_index(drop=True)
    P("visit %d (%s): %d sources with >= 6 exposures within 200 arcsec; median per-exposure scatter %.1f mas per axis" % (v, stare, len(M[v]), 1e3 * np.median(np.r_[M[v].sx, M[v].sy])))
d, j = cKDTree(M[2][["x", "y"]].values).query(M[1][["x", "y"]].values); ok = d < 0.15; dx = (M[2].x.values[j] - M[1].x.values)[ok] * 1e3; dy = (M[2].y.values[j] - M[1].y.values)[ok] * 1e3
def st(a): return np.median(a), 1.2533 * 1.4826 * np.median(np.abs(a - np.median(a))) / np.sqrt(len(a)), 1.4826 * np.median(np.abs(a - np.median(a)))
(mx, ex, sx), (my, ey, sy) = st(dx), st(dy)
P("sources in both visits: %d; visit 2 minus visit 1: dE median %+.1f +- %.1f mas (source scatter %.1f), dN median %+.1f +- %.1f mas (source scatter %.1f)" % (ok.sum(), mx, ex, sx, my, ey, sy))
for nm, sel in (("visit-1 detectors 5 only", np.array(["5" == s for s in M[1].det.values])[ok]), ("east half", (M[1].x.values > 0)[ok]), ("west half", (M[1].x.values <= 0)[ok])):
    if sel.sum() >= 5: P("   subset %-26s n=%3d: dE %+.1f dN %+.1f mas" % (nm, sel.sum(), np.median(dx[sel]), np.median(dy[sel])))
w = max(5.0, float(np.hypot(mx, my))); P("prior width adopted for the frame offset of visit 2 (rule (c): the measured offset, not less than 5 mas): %.1f mas per axis" % w)
open(mlib.W + "/r141/frame_offset.txt", "w").write("\n".join(L) + "\n")
