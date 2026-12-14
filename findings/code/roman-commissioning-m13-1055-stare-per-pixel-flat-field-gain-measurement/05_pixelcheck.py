"""muse_m13flatpix 05_pixelcheck: independent-estimator verification.

For each detector passing all frozen gates (cap 18 = all): fresh re-read
pass; per-pixel MEDIAN of f_P over usable frames (valid iff >=8 of 12),
H128 high-passed; corr vs the in-pass recomputed mean-stack H128 full
map (identical estimator/frames to 02_measure, determinism proved in
00_pilot) over common valid pixels. PASS iff corr >= 0.5. Failing
detectors are reported FAIL and excluded from the verified count."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, traceback
sys.path.insert(0, "code/muse_m13flatpix")
import numpy as np, pandas as pd
import flatpix_lib as L

W = "work/muse_m13flatpix"
Hh = Wd = 4088
ver = pd.read_csv(f"{W}/verdicts.csv", dtype={"det": str})
passers = [str(d) for d, p in zip(ver["det"], ver["passed"]) if str(p).lower() in ("true", "1")]
sample = pd.read_csv(f"{W}/sample12.csv", dtype={"exp": str})
exps = [(str(r.exp), str(r.date), str(r.epoch)) for r in sample.itertuples()]
lines = [f"gate passers: {passers if passers else '(none)'}"]
results = []
for det in passers[:18]:
    t0 = time.time()
    try:
        stack = np.full((12, Hh, Wd), np.nan, np.float32)
        sumA = np.zeros((Hh, Wd), np.float32); sumB = np.zeros((Hh, Wd), np.float32)
        cntA = np.zeros((Hh, Wd), np.uint8); cntB = np.zeros((Hh, Wd), np.uint8)
        nused = np.zeros((Hh, Wd), np.uint8)
        ok = 0
        for i, (exp, date, epoch) in enumerate(exps):
            fP, _, uP, _, _ = L.frame_f(exp, det)
            v = np.where(uP, fP, np.nan).astype(np.float32)
            stack[i] = v
            nused[uP] += 1
            if epoch == "A":
                sumA[uP] += fP[uP]; cntA[uP] += 1
            else:
                sumB[uP] += fP[uP]; cntB[uP] += 1
            ok += 1
            del fP, uP, v
        vA = cntA >= 3; vB = cntB >= 6; both = vA & vB
        tot = cntA.astype(np.int16) + cntB.astype(np.int16)
        F = np.full((Hh, Wd), np.nan, np.float32)
        F[both] = (sumA[both] + sumB[both]) / tot[both].astype(np.float32)
        Hmean, vh_mean = L.highpass128(F, both)
        del F, sumA, sumB
        vmed = nused >= 8
        # Per-pixel median over usable frames: algebraically identical to
        # nanmedian(stack, axis=0) via +inf sentinel + sort along the
        # 12-frame axis + count-indexed gather (mechanics amendment M2;
        # nanmedian itself exceeded ~15 min/detector with no result seen).
        nanm = np.isnan(stack)
        stack[nanm] = np.inf
        del nanm
        # transpose so the frame axis is innermost/contiguous, then sort
        # along it (axis-0 sort on (12,H,W) is cache-hostile; mechanics M2b)
        st = np.ascontiguousarray(stack.transpose(1, 2, 0))
        del stack
        st.sort(axis=2)
        c = nused.astype(np.int64)
        lo = np.maximum((c - 1) // 2, 0)[:, :, None]
        hi = (c // 2)[:, :, None]
        vlo = np.take_along_axis(st, lo, axis=2)[:, :, 0]
        vhi = np.take_along_axis(st, hi, axis=2)[:, :, 0]
        MED = ((vlo + vhi) / 2.0).astype(np.float32)
        del st, vlo, vhi, lo, hi, c
        Hmed, vh_med = L.highpass128(MED, vmed)
        del MED
        m = vh_mean & vh_med
        xv = Hmean[m].astype(np.float64); yv = Hmed[m].astype(np.float64)
        corr = float(np.corrcoef(xv, yv)[0, 1]) if len(xv) > 1000 else np.nan
        passed = bool(np.isfinite(corr) and corr >= 0.5)
        lines.append(f"{det}: frames ok={ok}/12 common={int(m.sum())} corr(medianH, meanH)={corr:.4f} "
                     f"-> {'PASS' if passed else 'FAIL'} ({round(time.time()-t0)}s)")
        results.append(dict(det=det, corr=corr, npix=int(m.sum()), passed=passed, status="OK"))
    except Exception as e:
        traceback.print_exc()
        lines.append(f"{det}: ERROR {type(e).__name__}: {str(e)[:160]}")
        results.append(dict(det=det, corr=np.nan, npix=0, passed=False, status="ERROR"))
pd.DataFrame(results).to_csv(f"{W}/pixelcheck.csv", index=False)
nv = sum(1 for r in results if r["passed"])
lines.append(f"verified: {nv}/{len(results)} passers")
with open(f"{W}/pixelcheck_report.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("\n".join(lines))
