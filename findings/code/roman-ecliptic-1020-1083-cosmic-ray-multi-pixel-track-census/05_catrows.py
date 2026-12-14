#!/usr/bin/env python3
"""Catalogue-row test (RULES.md frozen): first exposure of each cell x 9 detectors.
Fraction of L4 rows with a clean headline-pool cluster pixel within 2 px
(and 5 px tallied) of (x_psf,y_psf); shifted (+50,+50) control. Per cell only."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, sys
import numpy as np

sys.path.insert(0, "code/muse_ecliptictracks")
from fetchlib import fetch_cat, gate_wait, load1

WORK = "work/muse_ecliptictracks"
H = W = 4088


def load_chunk(cell, exp, d):
    f = f"{WORK}/chunks/cell{cell}_{exp}_wfi{d:02d}.npz"
    z = np.load(f)
    return {k: z[k] for k in z.files}


def union_for(cell, d, sgn):
    # rebuild (cell,det) union from its 4 chunks (same definition as 04_analyze)
    import glob
    files = sorted(glob.glob(f"{WORK}/chunks/cell{cell}_*_wfi{d:02d}.npz"))
    assert len(files) == 4, (cell, d, len(files))
    hw = np.zeros((H, W), bool)
    dnu_cnt = np.zeros((H, W), np.uint8)
    cand_cnt = np.zeros((H, W), np.uint8)
    for f in files:
        z = np.load(f); c = {k: z[k] for k in z.files}
        if len(c["hw_y"]):
            hw[c["hw_y"], c["hw_x"]] = True
        if len(c["dn_y"]):
            t = np.zeros((H, W), bool); t[c["dn_y"], c["dn_x"]] = True
            dnu_cnt += t.astype(np.uint8)
        yy = c[sgn + "_cand_y"]; xx = c[sgn + "_cand_x"]
        if len(yy):
            t = np.zeros((H, W), bool); t[yy, xx] = True
            cand_cnt += t.astype(np.uint8)
    return hw | (dnu_cnt >= 3) | (cand_cnt >= 3)


def clean_pixels(c, u):
    """Pixel coords of clean real headline clusters (no union pixel, no sat)."""
    starts = c["r_pix_start"]; py = c["r_pix_y"]; px = c["r_pix_x"]
    ncol = len(c["r_y"])
    if ncol == 0:
        return np.array([], int), np.array([], int)
    uf = u.ravel()
    idx = py.astype(np.int64) * W + px.astype(np.int64)
    hit = uf[idx].astype(np.int32)
    seg = np.add.reduceat(hit, starts[:-1]) if ncol else np.array([], int)
    keep = (seg == 0) & (~c["r_sat"].astype(bool))
    if not keep.any():
        return np.array([], int), np.array([], int)
    keeppix = np.repeat(keep, np.diff(starts))
    return py[keeppix], px[keeppix]


def frac_within(xs, ys, py, px, rad):
    if len(xs) == 0:
        return 0, 0
    if len(py) == 0:
        return 0, len(xs)
    # rasterise cluster pixels per chebyshev radius via dilation on a downsampled? exact:
    # build a set for lookup
    s = set(zip(py.tolist(), px.tolist()))
    n = 0
    for xv, yv in zip(xs, ys):
        cy = int(round(yv)); cx = int(round(xv))
        found = False
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                if (cy + dy, cx + dx) in s:
                    found = True; break
            if found:
                break
        n += 1 if found else 0
    return n, len(xs)


def main():
    rows = list(csv.DictReader(open(f"{WORK}/sample.csv")))
    first = {}
    for r in rows:
        if r["cell"] not in first:
            first[r["cell"]] = r
    out = []
    for cell in ("A", "B", "C", "D", "E", "F"):
        r0 = first[cell]
        prog = int(r0["prog"]); filt = r0["filt"]; exp = r0["exp"]; tclass = r0["tclass"]
        tot = tot2 = tot5 = tot2s = tot5s = 0
        for r in rows:
            if r["cell"] != cell or r["exp"] != exp:
                continue
            d = int(r["det"])
            gate_wait(f"catrows cell{cell} wfi{d:02d}")
            c = load_chunk(cell, exp, d)
            u = union_for(cell, d, "r")
            py, px = clean_pixels(c, u)
            _flux, xs, ys = fetch_cat(prog, exp, d, filt)
            fin = np.isfinite(xs) & np.isfinite(ys)
            xs = xs[fin]; ys = ys[fin]
            n2, n = frac_within(xs, ys, py, px, 2)
            n5, _ = frac_within(xs, ys, py, px, 5)
            n2s, _ = frac_within(xs + 50.0, ys + 50.0, py, px, 2)
            n5s, _ = frac_within(xs + 50.0, ys + 50.0, py, px, 5)
            tot += n; tot2 += n2; tot5 += n5; tot2s += n2s; tot5s += n5s
            print(f"cell{cell} {tclass} wfi{d:02d} rows={n} within2={n2} within5={n5} "
                  f"shift2={n2s} shift5={n5s} load={load1():.1f}", flush=True)
            del c, u
        out.append((cell, tclass, prog, filt, exp, tot, tot2, tot5, tot2s, tot5s))
    with open(f"{WORK}/catrows.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["cell", "tclass", "prog", "filt", "exp_first", "n_rows", "within2", "within5",
                    "shift2", "shift5", "frac2", "frac5", "shift_frac2", "shift_frac5"])
        for cell, tclass, prog, filt, exp, tot, n2, n5, n2s, n5s in out:
            w.writerow([cell, tclass, prog, filt, exp, tot, n2, n5, n2s, n5s,
                        round(n2 / tot, 6) if tot else 0, round(n5 / tot, 6) if tot else 0,
                        round(n2s / tot, 6) if tot else 0, round(n5s / tot, 6) if tot else 0])
    print("CATROWS_DONE", flush=True)


if __name__ == "__main__":
    main()
