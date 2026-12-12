"""Stage A, last step (amendment 7): stricter catalogue-level coverage of the drop filter.
The first coverage proxy (two catalogue sources within a radius) still calls a position covered when it lies just inside a detector gap
of the drop-filter coadd, next to the gap edge; a red source there looks like a dropout.  Here a visit coadd covers a position only if its
catalogue has at least one source in EACH of the four quadrants around the position within R = 1.66 x the radius that holds 8 sources at
the catalogue's mean density (clipped to 8-30 arcsec; about 5.5 sources expected per quadrant).  A stage-A source is kept if at least one
visit coadd of its drop filter covers it in this sense (true filter of the label, for the controls).
Second condition (same amendment): no catalogue source with S/N >= 5 (r = 0.2 arcsec) within 0.6 arcsec in any visit coadd of the drop
filter or of a bluer filter.  The 0.25 arcsec match used for the master list misses the blue counterpart of an extended or blended source
whose centroid differs between filters; such a neighbour would also fail rule B3 in the r = 0.4 arcsec aperture.
usage: 05c_quadcov.py <prog> <mode: real|reversed|scrambled> [suffix of the input list, e.g. _euclid]
output: work/highz/presel/<prog>_<mode><suffix>_q.csv (kept rows, with nq_<filter> = number of visit coadds covering in this sense)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, numpy as np, pandas as pd
from scipy.spatial import cKDTree
prog, mode = sys.argv[1], sys.argv[2]; sfx = sys.argv[3] if len(sys.argv) > 3 else ""
ORDER = ["f062", "f087", "f106", "f129", "f158", "f184", "f213"]
def quadcov(g, pxy):
    """g: catalogue rows of one visit coadd (x_centroid, y_centroid); returns bool per position"""
    rc = float(np.clip(1.66 * np.sqrt(8 * 2.5e7 / (np.pi * len(g))), 8 / 0.055, 30 / 0.055)); gxy = g[["x_centroid", "y_centroid"]].to_numpy("f8")
    nb = cKDTree(gxy).query_ball_point(pxy, rc); out = np.zeros(len(pxy), bool)
    for i, l in enumerate(nb):
        if len(l) < 4: continue
        d = gxy[l] - pxy[i]; q = (d[:, 0] > 0).astype(int) * 2 + (d[:, 1] > 0).astype(int); out[i] = len(set(q.tolist())) == 4
    return out
if __name__ == "__main__":
    A = pd.read_csv("work/highz/presel/%s_%s%s.csv" % (prog, mode, sfx), dtype={"prog": str})
    for f in ORDER: A["nq_" + f] = 0; A["nn_" + f] = 0
    for cell, g in A.groupby("cell"):
        cat = pd.read_parquet("work/highz/cat/%s/%s.parquet" % (prog, cell), columns=["x_centroid", "y_centroid", "visit", "filt", "aper02_flux", "aper02_flux_err"])
        cat["visit"] = cat.visit.astype(str); cat["filt"] = cat.filt.astype(str); cat = cat[np.isfinite(cat.x_centroid)]; pxy = g[["x", "y"]].to_numpy("f8")
        for (visit, filt), c in cat.groupby(["visit", "filt"]):
            if filt in ORDER and len(c) >= 8:
                A.loc[g.index, "nq_" + filt] += quadcov(c, pxy)
                b = c[c.aper02_flux >= 5 * c.aper02_flux_err]
                if len(b): A.loc[g.index, "nn_" + filt] += np.isfinite(cKDTree(b[["x_centroid", "y_centroid"]].to_numpy("f8")).query(pxy, distance_upper_bound=0.6 / 0.055)[0])
    keep = []
    for a in A.itertuples():
        inv = {lab: tr for tr, lab in (x.split(">") for x in a.relabel.split(";"))}; blue = [inv[l] for l in ORDER[:ORDER.index(a.drop) + 1] if l in inv]
        keep.append(getattr(a, "nq_" + inv[a.drop]) >= 1 and all(getattr(a, "nn_" + t) == 0 for t in blue))
    K = A[np.array(keep)]; K.to_csv("work/highz/presel/%s_%s%s_q.csv" % (prog, mode, sfx), index=False)
    msg = "%s %s%s: stage A %d -> drop filter covered on all four sides and no blue catalogue source within 0.6 arcsec: %d %s" % (prog, mode, sfx, len(A), len(K), K["drop"].value_counts().to_dict())
    print(msg); open("work/highz/presel/quadcov_log.txt", "a").write(msg + "\n")
