"""muse_1043flatpix 00_pilot: mechanics only (frozen RULES).
One frame measured twice must give identical usable masks and
max|f1-f2| == 0. Difference-array bbox mask must equal the stamp
union exactly. Refitted plane must match frames_new.csv.
Prints NO per-pixel gain statistic (no RMS/covariance/correlation)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time
sys.path.insert(0, "code/muse_1043flatpix")
import numpy as np, pandas as pd
import pixlib as L

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_1043flatpix"
os.makedirs(W, exist_ok=True)


def main():
    sample = pd.read_csv("work/muse_1043skyflat/sample.csv", dtype={"exp": str})
    r = sample[(sample.filt == "F158")].iloc[0]
    exp, det, filt = str(r.exp), "wfi07", "F158"
    t0 = time.time()
    fP1, fB1, uP1, uB1, info1 = L.frame_f(exp, det, filt)
    t1 = time.time()
    fP2, fB2, uP2, uB2, info2 = L.frame_f(exp, det, filt)
    t2 = time.time()
    same_mask = bool(np.array_equal(uP1, uP2) and np.array_equal(uB1, uB2))
    maxdiff = float(np.nanmax(np.abs(fP1 - fP2))) if fP1.size else np.nan
    maxdiffb = float(np.nanmax(np.abs(fB1 - fB2))) if fB1.size else np.nan
    # mask equivalence on a fresh catalogue fetch
    data, dq, dq2, cat = L.fetch_frame(exp, det, filt)
    mdiff = L.bbox_mask_diff(data.shape, cat)
    mstamp = L.bbox_mask_stamp(data.shape, cat)
    mask_eq = bool(np.array_equal(mdiff, mstamp))
    ndiff = int((mdiff != mstamp).sum())
    del data, dq, dq2, cat
    # plane identity vs frames_new.csv
    fr = pd.read_csv("work/muse_1043skyflat/frames_new.csv", dtype={"exp": str})
    row = fr[(fr.exp == exp) & (fr.det == det) & (fr.filt == filt)].iloc[0]
    rel = max(abs(info1["plane_a"] - row.plane_a_njy_as2) / abs(row.plane_a_njy_as2),
              abs(info1["plane_bx"] - row.bx_njy_as2) / max(1.0, abs(row.bx_njy_as2)),
              abs(info1["plane_by"] - row.by_njy_as2) / max(1.0, abs(row.by_njy_as2)))
    ok = same_mask and maxdiff == 0.0 and maxdiffb == 0.0 and mask_eq and rel < 1e-9
    lines = [
        "muse_1043flatpix 00_pilot (mechanics only, no gain statistic)",
        f"frame {exp} {det} {filt}",
        f"identical usable masks (primary+bright): {same_mask}",
        f"max|fP1-fP2| = {maxdiff}  max|fB1-fB2| = {maxdiffb}",
        f"diff-array bbox mask == stamp union: {mask_eq} (differing px {ndiff})",
        f"plane refit max rel diff vs frames_new.csv: {rel:.3e} (tol 1e-9)",
        f"frac_usable0={info1['frac_usable0']:.4f} fracP={info1['fracP']:.4f} fracB={info1['fracB']:.4f} ncat={info1['ncat']} nblocks={info1['nblocks']}",
        f"timing frame_f pass1 {t1-t0:.1f}s pass2 {t2-t1:.1f}s",
        f"PILOT {'PASS' if ok else 'FAIL'}",
    ]
    txt = "\n".join(lines) + "\n"
    open(f"{W}/pilot_report.txt", "w").write(txt)
    print(txt)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
