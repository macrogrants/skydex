"""muse_kepflatpix 07_pixelcheck: independent-estimator verification of
REPRODUCIBLE detectors (RULES.md). One fresh re-read pass per finalist
computing BOTH the frozen estimator (mean, 2-pass 5-sigma clip,128-px
plane,128-px high-pass) and an independent estimator (per-pixel MEDIAN
across exposures, 3-pass 4-sigma clip, 256-px plane, 64-px high-pass).
PASS iff corr(verification, frozen) >= 0.5 over common valid pixels
(each clipped at its own 5 robust sigma). No finalists -> reports none."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, warnings
sys.path.insert(0, "code/muse_kepflatpix")
import numpy as np, pandas as pd
import pixlib

W = "work/muse_kepflatpix"


def verify(det, man):
    shape = None
    ssum = None; scnt = None
    stack = None
    nfr = 0
    for _, r in man.iterrows():
        exp = str(r["exp"])
        data, dq, dq2, cat, meta = pixlib.fetch_frame(exp, det)
        if shape is None:
            shape = data.shape
            ssum = np.zeros(shape, dtype=np.float32)
            scnt = np.zeros(shape, dtype=np.uint16)
            stack = np.full((len(man),) + shape, np.nan, dtype=np.float32)
        base = np.isfinite(data) & (dq == 0) & (dq2 == 0)
        cmask = pixlib.catalogue_mask(data.shape, cat, bright=False)
        usable0 = base & (~cmask)
        frac0 = float(usable0.sum()) / data.size
        if frac0 < 0.10:
            continue
        # frozen estimator
        u = pixlib.clipped(data, usable0, passes=2, sigma=5.0)
        G, C, ey, ex = pixlib.block_grid(data.astype(np.float64), u, block=128)
        plane = pixlib.plane_from_grid(G * pixlib.SB)
        if plane[3] < 100 or not np.isfinite(plane[0]):
            continue
        f = pixlib.fractional(data, plane)
        fz = np.where(u, f, np.float32(0.0)).astype(np.float32)
        ssum += fz; scnt += u.astype(np.uint16)
        # independent estimator inputs (same frames, different choices)
        ua = pixlib.clipped(data, usable0, passes=3, sigma=4.0)
        Ga, Ca, eya, exa = pixlib.block_grid(data.astype(np.float64), ua, block=256)
        planea = pixlib.plane_from_grid(Ga * pixlib.SB, eya, exa)
        if np.isfinite(planea[0]) and planea[0] != 0:
            fa = pixlib.fractional(data, planea)
            stack[nfr] = np.where(ua, fa, np.float32(np.nan)).astype(np.float32)
            nfr += 1
        del data, dq, dq2, cat, f, fz, fa, u, ua
    vall = scnt >= 24
    meanAll = np.full(shape, np.nan, dtype=np.float32)
    meanAll[vall] = (ssum[vall] / scnt[vall].astype(np.float32)).astype(np.float32)
    Hall, vHall = pixlib.highpass(meanAll, vall, block=128, min_valid=8000)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        med_stack = np.nanmedian(stack[:nfr], axis=0).astype(np.float32) if nfr else np.full(shape, np.nan, dtype=np.float32)
    cnt_stack = np.isfinite(stack[:nfr]).sum(axis=0) if nfr else np.zeros(shape, dtype=int)
    vmed = cnt_stack >= 24
    Hmed, vHmed = pixlib.highpass(med_stack, vmed, block=64, min_valid=2000)
    lo1, hi1, _, _ = pixlib.clip_bounds(Hall, vHall, nsig=5.0)
    lo2, hi2, _, _ = pixlib.clip_bounds(Hmed, vHmed, nsig=5.0)
    H1 = pixlib.apply_clip(Hall, lo1, hi1); H2 = pixlib.apply_clip(Hmed, lo2, hi2)
    m = vHall & vHmed & np.isfinite(H1) & np.isfinite(H2)
    corr = pixlib.pearson(H1[m], H2[m])
    status = "PASS" if (np.isfinite(corr) and corr >= 0.5) else "FAIL"
    return dict(det=det, status=status, corr_pixel=corr, n_frames=int(nfr), n_pix=int(m.sum()))


def main():
    man = pd.read_csv(f"{W}/sample.csv", dtype={"exp": str})
    try:
        M = pd.read_csv(f"{W}/maps_summary.csv")
        finals = sorted(M.loc[M["verdict"] == "REPRODUCIBLE-PER-PIXEL-FLAT", "det"].astype(str))
    except Exception:
        finals = []
    rows = []
    for det in finals:
        rows.append(verify(det, man))
        print(rows[-1], flush=True)
    cols = ["det", "status", "corr_pixel", "n_frames", "n_pix"]
    pd.DataFrame(rows, columns=cols).to_csv(f"{W}/pixelcheck.csv", index=False)
    if rows:
        lines = [f"pixelcheck {r['det']} {r['status']} corr {r['corr_pixel']:.3f} n_frames {r['n_frames']}" for r in rows]
    else:
        lines = ["pixelcheck: no REPRODUCIBLE finalists; none to verify"]
    open(f"{W}/pixelcheck_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
