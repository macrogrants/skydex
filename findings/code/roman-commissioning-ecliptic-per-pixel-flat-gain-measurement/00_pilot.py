"""muse_eclipticflatpix 00_pilot: MECHANICS ONLY (frozen pilot gate).

Proves, on one real detector-exposure and before the main run:
(1) vectorised difference-array catalogue masks equal the rectangle-
stamp union counts exactly (primary pad2 and bright pad8/mag<19);
(2) plane refit from the stored muse_eclipticskyflat grid reproduces
the frames_new.csv plane coefficients;
(3) one frame_f timing + usable/coverage counts.
No flat statistic (no stack/covariance) is computed here."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time
sys.path.insert(0, "code/muse_eclipticflatpix")
import numpy as np, pandas as pd
import flatpix_lib as L

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_eclipticflatpix"
os.makedirs(W, exist_ok=True)
lines = [f"muse_eclipticflatpix 00_pilot {pd.Timestamp.utcnow().isoformat()}"]


def stamp_mask(shape, cat, pad, sel=None):
    H, Wd = shape
    mask = np.zeros(shape, dtype=bool)
    def col(n):
        return cat.column(n).to_numpy() if n in cat.column_names else np.full(cat.num_rows, np.nan)
    xmin, xmax = col("bbox_xmin").astype(float), col("bbox_xmax").astype(float)
    ymin, ymax = col("bbox_ymin").astype(float), col("bbox_ymax").astype(float)
    idx = range(len(xmin)) if sel is None else [int(i) for i in sel]
    for i in idx:
        if np.isfinite(xmin[i]) and np.isfinite(xmax[i]) and np.isfinite(ymin[i]) and np.isfinite(ymax[i]):
            x0 = max(0, int(xmin[i]) - pad); x1 = min(Wd, int(xmax[i]) + pad + 1)
            y0 = max(0, int(ymin[i]) - pad); y1 = min(H, int(ymax[i]) + pad + 1)
            if x1 > x0 and y1 > y0:
                mask[y0:y1, x0:x1] = True
    return mask


def main():
    sample = pd.read_csv("work/muse_eclipticskyflat/sample.csv", dtype={"exp": str})
    sample = sample.sort_values(["prog", "texp_class", "filt", "start"])
    r = sample.iloc[0]
    exp, det, filt, prog = str(r["exp"]), "wfi01", str(r["filt"]), int(r["prog"])
    fl = filt.lower()
    shape = (4088, 4088)
    t0 = time.time()
    cat = L.fetch_cat(f"roman/public/{prog}/L4/{exp}_{det}_{fl}_cat.parquet")
    lines.append(f"frame {exp} {det} {filt} prog={prog} texp={r['texp_class']} ncat={cat.num_rows} cat_fetch_s={time.time()-t0:.1f}")
    t0 = time.time()
    mP_diff, mB_diff = L.catalogue_masks(shape, cat)
    lines.append(f"diff-array masks s={time.time()-t0:.1f} primary={int(mP_diff.sum())} bright={int(mB_diff.sum())}")
    t0 = time.time()
    mP_loop = stamp_mask(shape, cat, 2)
    lines.append(f"stamp-loop primary s={time.time()-t0:.1f} count={int(mP_loop.sum())} equal={bool(np.array_equal(mP_diff, mP_loop))}")
    pf = cat.column("psf_flux").to_numpy().astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        mag = np.where(pf > 0, 31.4 - 2.5 * np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
    sel = np.where(np.isfinite(mag) & (mag < 19))[0]
    t0 = time.time()
    mB_loop = mP_loop | stamp_mask(shape, cat, 8, sel=sel)
    lines.append(f"stamp-loop bright s={time.time()-t0:.1f} nmag19={len(sel)} count={int(mB_loop.sum())} equal={bool(np.array_equal(mB_diff, mB_loop))}")
    del cat, mP_loop, mB_loop, mP_diff, mB_diff
    g = np.load(f"{L.GRIDS}/{exp}_{det}_{fl}.npz")
    a, bx, by, nb = L.plane_from_grid(g["G"].astype(np.float64))
    ab, bxb, byb, nbb = L.plane_from_grid(g["Gb"].astype(np.float64))
    fr = pd.read_csv("work/muse_eclipticskyflat/frames_new.csv", dtype={"exp": str})
    row = fr[(fr["exp"] == exp) & (fr["det"] == det) & (fr["filt"] == filt)]
    assert len(row) == 1, len(row)
    row = row.iloc[0]
    lines.append(f"plane refit a={a:.6f} frames_a={row['plane_a_njy_as2']:.6f} da={abs(a-row['plane_a_njy_as2']):.3e} "
                 f"dbx={abs(bx-row['bx_njy_as2']):.3e} dby={abs(by-row['by_njy_as2']):.3e} nb={nb} nbb={nbb}")
    lines.append(f"bright plane ab={ab:.6f} bxb={bxb:.6f} byb={byb:.6f}")
    t0 = time.time()
    fP, fB, uP, uB, info = L.frame_f(exp, det, filt, prog)
    dt = time.time() - t0
    lines.append(f"frame_f s={dt:.1f} info={info} npixP={int(uP.sum())} npixB={int(uB.sum())}")
    ok = ("equal=True" in lines[3]) and ("equal=True" in lines[4]) and abs(a - row["plane_a_njy_as2"]) < 1e-6 * max(1, abs(a))
    lines.append(f"PILOT {'PASS' if ok else 'FAIL'}")
    txt = "\n".join(lines) + "\n"
    open(f"{W}/pilot_report.txt", "w").write(txt)
    print(txt)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
