"""muse_1026flatpix 03_planted: frozen planted per-pixel recovery
(RULES.md). Pattern P ~ N(0,1) clipped at +/-5 sigma, centred,
scaled to RMS exactly 0.01 over all 4088x4088 pixels (rng seed
20261214). Target (F146,wfi07) if measurable-singleframe else first
such detector. Re-read with data*(1+P) through the identical path;
PASS iff corr(D,P) >= 0.9 AND RMS(D)/RMS(P) in [0.5,2.0] over
common-valid pixels (raw f). H8 corr/ratio and the winsorised
variance-recovery ratio are recorded diagnostics. Null plant P=0
reported. A PASS validates estimator mechanics on one snapshot
only; it cannot create a second exposure."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_1026flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import flatlib as FL

OUT = "work/muse_1026flatpix"
FILT = "F146"
EXP = "r0102601001001001001_0001"


def make_P():
    rng = np.random.default_rng(20261214)
    P = rng.standard_normal((4088, 4088)).astype(np.float64)
    P = np.clip(P, -5.0, 5.0)
    P = P - P.mean()
    P = P * (0.01 / float(np.sqrt(np.mean(P ** 2))))
    return P.astype(np.float32)


def main():
    D = pd.read_csv(f"{OUT}/analyzed_detectors.csv", dtype={"exp": str})
    msf = D[(D.status == "OK") & (D.measurable_singleframe.astype(str).isin(["True", "true", "1"]))]
    msf = msf.sort_values("det")
    if "wfi07" in set(msf.det.astype(str)):
        det = "wfi07"
    elif len(msf):
        det = str(msf.iloc[0].det)
    else:
        det = "wfi07"
    P = make_P()
    print(f"plant target {det}; RMS(P)={float(np.sqrt(np.mean(P.astype(np.float64)**2))):.6f}", flush=True)
    fr_, ur, _ubr, _er, _ir = FL.frame_f(EXP, det, FILT)
    fp, up, _ubp, _ep, _ip = FL.frame_f(EXP, det, FILT, plant=P)
    common = ur & up
    Dd = (fp - fr_).astype(np.float32)
    cov, r, _vd, vp, n = FL.cov_stats(Dd, P, common)
    rmsD = FL.rms_about_median(Dd, common)
    rmsP = FL.rms_about_median(P, common)
    ratio = float(rmsD / rmsP) if np.isfinite(rmsD) and np.isfinite(rmsP) and rmsP > 0 else np.nan
    ok = bool(np.isfinite(r) and r >= 0.9 and np.isfinite(ratio) and 0.5 <= ratio <= 2.0)
    # H8 diagnostics + variance recovery on common H-valid pixels
    Hr, hvr = FL.H8(fr_, ur)
    Hp, hvp = FL.H8(fp, up)
    Dh, _dhv = FL.H8(Dd, common)
    common_h = hvr & hvp
    _c, r_h, _v1, _v2, _n = FL.cov_stats(Dh, P, common_h)
    rmsDh = FL.rms_about_median(Dh, common_h)
    rmsPh = FL.rms_about_median(P, common_h)
    ratio_h = float(rmsDh / rmsPh) if np.isfinite(rmsDh) and np.isfinite(rmsPh) and rmsPh > 0 else np.nan
    _rr, wr, _mr, _sr, _nr = FL.winsor_stats(Hr, common_h)
    _rp, wp, _mp, _sp, _np = FL.winsor_stats(Hp, common_h)
    varP_h = float(np.nanvar(P[common_h].astype(np.float64))) if int(common_h.sum()) else np.nan
    var_rec_ratio = float((wp ** 2 - wr ** 2) / ((63.0 / 64.0) * varP_h)) if np.isfinite(wp) and np.isfinite(wr) and varP_h > 0 else np.nan
    rows = [dict(case="planted", filt=FILT, det=det, exp=EXP, n_common=int(n),
                 rms_P=float(rmsP), corr_vs_P=float(r), amplitude_ratio=ratio,
                 corr_H8=float(r_h), ratio_H8=ratio_h, var_recovery_ratio=var_rec_ratio,
                 rms_H_real=float(wr), rms_H_planted=float(wp),
                 status=("PASS" if ok else "FAIL")),
            dict(case="null-plant-P0", filt=FILT, det=det, exp=EXP, n_common=int(n),
                 rms_P=0.0, corr_vs_P=np.nan, amplitude_ratio=np.nan,
                 corr_H8=np.nan, ratio_H8=np.nan, var_recovery_ratio=np.nan,
                 rms_H_real=float(wr), rms_H_planted=float(wr),
                 status="REPORTED (differential RMS 0 by construction; operative checks are C1-C5 and the err bracket)")]
    out = pd.DataFrame(rows)
    out.to_csv(f"{OUT}/planted.csv", index=False)
    sl = np.s_[1532:2556, 1532:2556]
    np.savez_compressed(f"{OUT}/crops/planted_{det}.npz",
                        D=Dd[sl], P=P[sl], common=common[sl], Hreal=Hr[sl], Hplanted=Hp[sl])
    txt = out.to_string(index=False) + "\nNote: planted PASS validates single-snapshot estimator mechanics only; reproducibility remains unmeasurable with n_exp=1 (RULES.md).\n"
    open(f"{OUT}/planted_report.txt", "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
