"""Detector-position test for one detection: show the single calibrated exposures (L2) that cover it, and the SAME detector
pixels in a neighbouring exposure that points elsewhere. A feature that stays at the same detector pixels when the
telescope moves belongs to the detector or the optics, not to the sky.
usage: a12_exposure_check.py <out.png> <ra> <dec> <half_arcsec> <exposure key stem covering the target> <other exposure stem> [...pairs]
 (stems like roman/public/1060/L2/r0106001001001003001_0018_wfi04_f158 ; the L4 catalogue of the first gives the pixel)"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, io, warnings, numpy as np, pandas as pd, requests, importlib
warnings.simplefilter("ignore"); sys.path.insert(0, "code/dwarfgal"); import dwlib, calio, l3io; a06 = importlib.import_module("a06_measure")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
def pixel_of(stem, ra, de):
    with l3io.slot(): r = requests.get(dwlib.B.split("roman/")[0] + stem.replace("/L2/", "/L4/") + "_cat.parquet", headers=dwlib.UA, timeout=300)
    T = pd.read_parquet(io.BytesIO(r.content)); rc = "ra_centroid" if "ra_centroid" in T else "ra"; dc = "dec_centroid" if "dec_centroid" in T else "dec"
    dx = (T[rc] - ra) * np.cos(np.radians(de)) * 3600; dy = (T[dc] - de) * 3600; m = (np.hypot(dx, dy) < 90) & np.isfinite(T.x_centroid) & np.isfinite(T.y_centroid)
    A = np.c_[dx[m], dy[m], np.ones(m.sum())]; cx = np.linalg.lstsq(A, T.x_centroid[m].values, rcond=None)[0]; cy = np.linalg.lstsq(A, T.y_centroid[m].values, rcond=None)[0]
    res = np.hypot(A @ cx - T.x_centroid[m].values, A @ cy - T.y_centroid[m].values); return float(cx[2]), float(cy[2]), int(m.sum()), float(np.median(res))
if __name__ == "__main__":
    out, ra, de, half = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); stems = sys.argv[5:]; pairs = list(zip(stems[0::2], stems[1::2])); h = int(half / 0.11)
    fig, ax = plt.subplots(len(pairs), 2, figsize=(14, 7 * len(pairs)), squeeze=False)
    for i, (s1, s2) in enumerate(pairs):
        x, y, n, res = pixel_of(s1, ra, de); print("%s: target at detector pixel (%.1f, %.1f) from %d catalogue sources, median residual %.2f px" % (s1.split("/")[-1], x, y, n, res), flush=True)
        for j, s in enumerate((s1, s2)):
            d = calio.read_cal(s + "_cal.asdf", names=("data",))[0]["data"]; xi, yi = int(round(x)), int(round(y)); c = np.array(d[max(0, yi - h):yi + h + 1, max(0, xi - h):xi + h + 1], "f4")
            c = dwlib.block(c[:c.shape[0] // 2 * 2, :c.shape[1] // 2 * 2], 2); st, lo, hi = a06.stretch(c, -2, 60); ax[i, j].imshow(st, origin="lower", cmap="gray", vmin=lo, vmax=hi)
            ax[i, j].set_title("%s\ndetector pixels x %d..%d, y %d..%d%s" % (s.split("/")[-1], xi - h, xi + h, yi - h, yi + h, "  (covers the target)" if j == 0 else "  (same pixels, other pointing)"), fontsize=9)
            np.save(out.replace(".png", "_%d_%d.npy" % (i, j)), c)
    plt.tight_layout(); plt.savefig(out, dpi=55)
