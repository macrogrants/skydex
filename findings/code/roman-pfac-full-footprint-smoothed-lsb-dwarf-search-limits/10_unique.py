import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Unique-sky accounting (Amendment 2): the 918 chosen coadds come from several
# visit tessellations that overlap on the sky, so per-cell area/count sums
# double-count overlapping sky. This script rasterises every cell's valid
# superpixels (w>=0.3 & fin>0.5, the wave-6 cells.csv definition) onto a common
# tangent-plane grid to get the unique covered area, and sky-dedupes extension
# survivors within 10 arcsec (greedy, highest S/N first, as wave-6 dedup).
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code/muse_smoothpfsc")
from sd_lib import pix2world, SPX
from scipy.spatial import cKDTree
OUT = "work/muse_smoothpfsc"
RA0, DEC0 = 264.2, 73.1
def std_coords(ra, dec):
    r = np.radians(ra); d = np.radians(dec); r0 = np.radians(RA0); d0 = np.radians(DEC0)
    den = np.sin(d) * np.sin(d0) + np.cos(d) * np.cos(d0) * np.cos(r - r0)
    xi = np.cos(d) * np.sin(r - r0) / den
    eta = (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(r - r0)) / den
    return np.degrees(xi) * 3600, np.degrees(eta) * 3600  # arcsec (small-angle)
cells = pd.read_csv(f"{OUT}/results/cells.csv", dtype={"cell": str})
ok = cells[cells.status == "ok"]
W6 = set(f"261p72x{x}y{y}" for x in range(34, 38) for y in range(64, 68))
GS = 2.75  # grid arcsec
# determine extent from all cell corner centres first pass via stored centres
# (use ra_c/dec_c in binned npz if present; else approximate from first cells)
centres = []
for cell in ok.cell:
    z = np.load(f"{OUT}/binned/1084_f158_{cell}.npz")
    if "ra_c" in z:
        centres.append((float(z["ra_c"]), float(z["dec_c"])))
    else:
        W = tuple(z["W"]); ra, dec = pix2world([2499.5], [2499.5], W)
        centres.append((float(ra[0]), float(dec[0])))
    del z
cx, cy = std_coords(np.array([c[0] for c in centres]), np.array([c[1] for c in centres]))
half = 300.0  # arcsec cushion beyond centres (cell half-diagonal ~195arcsec)
xmin, xmax = cx.min() - half, cx.max() + half
ymin, ymax = cy.min() - half, cy.max() + half
nx = int(np.ceil((xmax - xmin) / GS)) + 1; ny = int(np.ceil((ymax - ymin) / GS)) + 1
print(f"grid {nx} x {ny} cell {GS}arcsec", flush=True)
grid_all = np.zeros((ny, nx), bool); grid_ext = np.zeros((ny, nx), bool)
ys_sp, xs_sp = np.mgrid[0:500, 0:500]
for i, cell in enumerate(ok.cell):
    z = np.load(f"{OUT}/binned/1084_f158_{cell}.npz")
    w, fin, W = z["w"], z["fin"], tuple(z["W"])
    valid = (w >= 0.3) & (fin > 0.5)
    yy, xx = np.where(valid)
    if len(xx) == 0:
        del z; continue
    ra, dec = pix2world(xx * 10 + 4.5, yy * 10 + 4.5, W)
    xi, eta = std_coords(ra.ravel(), dec.ravel())
    ix = ((xi - xmin) / GS).astype(int); iy = ((eta - ymin) / GS).astype(int)
    m = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
    grid_all[iy[m], ix[m]] = True
    if cell not in W6:
        grid_ext[iy[m], ix[m]] = True
    del z, w, fin
    if i % 100 == 0:
        print(i, cell, flush=True)
cell_area = (GS / 3600) ** 2
area_all = float(grid_all.sum() * cell_area); area_ext = float(grid_ext.sum() * cell_area)
print(f"unique area (approx, tangent-plane grid {GS}arcsec): pooled={area_all:.4f} deg2 extension-only-cells={area_ext:.4f} deg2")
# sky-dedupe extension survivors within 10 arcsec, greedy by sn_dedup desc
def unit(ra, dec):
    r = np.radians(np.asarray(ra, float)); d = np.radians(np.asarray(dec, float))
    return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]
surv = pd.read_csv(f"{OUT}/results/survivors_extension.csv", dtype={"cell": str})
order = np.argsort(-surv.sn_dedup.values)
pts = unit(surv.ra.values, surv.dec.values)
tree = cKDTree(pts)
chord10 = 2 * np.sin(np.radians(10 / 3600) / 2)
kept = np.zeros(len(surv), bool); taken = np.zeros(len(surv), bool)
for idx in order:
    if taken[idx]:
        continue
    kept[idx] = True
    for j in tree.query_ball_point(pts[idx], chord10):
        if j != idx:
            taken[j] = True
print(f"extension survivors {len(surv)} sky-deduped(10arcsec) unique {int(kept.sum())}")
surv["sky_unique_kept"] = kept
surv.to_csv(f"{OUT}/results/survivors_extension_skychecked.csv", index=False)
lines = [f"unique_area_pooled_deg2_approx={area_all:.4f}", f"unique_area_extension_cells_deg2_approx={area_ext:.4f}",
         f"percell_area_sum_pooled_deg2={float(ok.valid_area_deg2.sum()):.4f}",
         f"percell_area_sum_extension_deg2={float(ok[~ok.cell.isin(W6)].valid_area_deg2.sum()):.4f}",
         f"extension_survivors={len(surv)} sky_unique_10as={int(kept.sum())}",
         "Method: valid superpixels (w>=0.3, fin>0.5) rasterised at 2.75arcsec on tangent plane about (264.2,73.1); area approx (gnomonic distortion <~0.5% over field). Sky dedupe greedy by S/N desc within 10arcsec chord."]
open(f"{OUT}/results/unique_sky.txt", "w").write("\n".join(lines))
print("\n".join(lines))
