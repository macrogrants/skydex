# Calibrate the CatWISE PM error model on the primaries themselves (CatWISE motion of the primary, zero-point
# corrected with the 0.12 deg field, minus its Gaia DR3 motion). No candidate information is used.
# usage: 05b_calibrate.py <stage1_self.csv> <n_sample> <out.csv>
import sys, numpy as np; sys.path.insert(0, "code")
from astropy.table import Table
import importlib; R = importlib.import_module("05_refine")
t = Table.read(sys.argv[1]); n = int(sys.argv[2])
t = t[np.isfinite(t["dx"]) & (t["w1"] > 9) & (t["sigra_cw"] < 60)]
rng = np.random.default_rng(1); t = t[rng.choice(len(t), size=min(n, len(t)), replace=False)]
zp = R.field_zp(list(np.array(t["pid"])), np.array(t["ra"], float), np.array(t["dec"], float))
rows = []
for r in t:
    if int(r["pid"]) not in zp: continue
    zx, zy, ex, ey, nz = zp[int(r["pid"])]
    # dx was (pm_cw - zp1 - pm_gaia): undo zp1, apply zp2
    rows.append((r["w1"], r["dx"] + r["zx"] - zx, r["dy"] + r["zy"] - zy, r["sigra_cw"], r["sigdec_cw"], ex, ey, nz, r["dx"], r["dy"]))
A = np.array(rows); Table(A, names=["w1", "dx2", "dy2", "sra", "sde", "ex", "ey", "nz", "dx1", "dy1"]).write(sys.argv[3], overwrite=True)
rs = lambda x: 1.4826 * np.median(np.abs(x - np.median(x)))
print("n", len(A), "median zp stars", np.median(A[:, 7]), "median zp err", np.median(A[:, 5]))
for lo, hi in [(0, 6), (6, 10), (10, 15), (15, 22), (22, 30), (30, 45), (45, 60)]:
    m = (A[:, 3] >= lo) & (A[:, 3] < hi)
    if m.sum() < 15: continue
    print(f"sig_cw {lo:2d}-{hi:2d}: n={m.sum():4d} median sig {np.median(A[m,3]):5.1f} | scatter zp2 ra {rs(A[m,1]):5.1f} dec {rs(A[m,2]):5.1f} | scatter zp1 ra {rs(A[m,8]):5.1f} dec {rs(A[m,9]):5.1f} | median offset ra {np.median(A[m,1]):5.1f} dec {np.median(A[m,2]):5.1f}")
for F in (10, 15, 20, 25):
    px = A[:, 1] / np.sqrt((1.5 * A[:, 3]) ** 2 + F ** 2 + A[:, 5] ** 2); py = A[:, 2] / np.sqrt((1.5 * A[:, 4]) ** 2 + F ** 2 + A[:, 6] ** 2)
    print(f"floor {F}: robust pull ra {rs(px):.2f} dec {rs(py):.2f}; fraction inside 2.5 sigma in both axes {np.mean((np.abs(px) < 2.5) & (np.abs(py) < 2.5)):.3f}")
