"""muse_1043flatpix 03_planted: seeded per-pixel planted recovery.
Frozen RULES: pattern P ~ N(0,1) (seed 20261215), scaled to RMS
exactly 5e-3, added to f of EVERY frame of one group (F158,wfi07 if
measurable else first measurable sorted group) in a dedicated re-read
pass accumulating real and planted combined sums. PASS iff
corr(high-pass differential, high-pass P) >= 0.9 AND RMS ratio in
[0.5, 2.0]. Null plant P=0 reported (identically zero)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, traceback
sys.path.insert(0, "code/muse_1043flatpix")
import numpy as np, pandas as pd
import pixlib as L

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_1043flatpix"
H = Wd = 4088


def pearson(a, b, m):
    av = a[m].astype(np.float64); bv = b[m].astype(np.float64)
    if len(av) < 1000:
        return np.nan
    return float(np.corrcoef(av, bv)[0, 1])


def main():
    sample = pd.read_csv("work/muse_1043skyflat/sample.csv", dtype={"exp": str})
    V = pd.read_csv(f"{W}/verdicts_prepixel.csv", dtype={"filt": str, "det": str}) if os.path.exists(f"{W}/verdicts_prepixel.csv") else None
    GF = pd.read_csv(f"{W}/group_rows.csv", dtype={"filt": str, "det": str}) if os.path.exists(f"{W}/group_rows.csv") else None
    meas = set()
    if V is not None:
        meas = set((r.filt, r.det) for r in V.itertuples() if str(r.measurable).lower() in ("true", "1"))
    elif GF is not None:
        meas = set((r.filt, r.det) for r in GF.itertuples() if str(r.measurable).lower() in ("true", "1"))
    if ("F158", "wfi07") in meas or not meas:
        filt, det = "F158", "wfi07"
    else:
        filt, det = sorted(meas)[0]
    exps = list(sample[sample.filt == filt].sort_values("start")["exp"].astype(str))
    assert len(exps) == 12, (filt, len(exps))
    rng = np.random.default_rng(20261215)
    P = rng.standard_normal((H, Wd)).astype(np.float32)
    P *= np.float32(5e-3 / float(np.sqrt(np.mean(P.astype(np.float64) ** 2))))
    rows = []
    report = [f"planted group {filt} {det}", f"pattern RMS scaled to 5e-3 (actual {float(np.sqrt(np.mean(P.astype(np.float64)**2))):.6f}), seed 20261215"]
    for case, plant in (("planted", P), ("null", None)):
        sR = np.zeros((H, Wd), np.float32); cR = np.zeros((H, Wd), np.uint16)
        sP = np.zeros((H, Wd), np.float32); cP = np.zeros((H, Wd), np.uint16)
        nok = 0
        for exp in exps:
            try:
                fP, fB, uP, uB, info = L.frame_f(exp, det, filt)
            except Exception:
                traceback.print_exc(); continue
            if info["frac_usable0"] < 0.20:
                continue
            sR[uP] += fP[uP]; cR[uP] += 1
            nok += 1
            if plant is not None:
                fPp, fBp, uPp, uBp, _ = L.frame_f(exp, det, filt, plant=plant)
                sP[uPp] += fPp[uPp]; cP[uPp] += 1
                del fPp, fBp, uPp, uBp
            del fP, fB, uP, uB
        if plant is None:
            rows.append(dict(case=case, filt=filt, det=det, nexp=nok, corr_vs_P=np.nan,
                             amplitude_ratio=0.0, status="NULL-REPORTED"))
            report.append("null plant P=0: differential identically 0 by construction (operative nulls are rolls/epoch differences)")
            continue
        vR = cR >= 6; vP = cP >= 6
        meanR = np.full((H, Wd), np.nan, np.float32); meanR[vR] = sR[vR] / cR[vR].astype(np.float32)
        meanP = np.full((H, Wd), np.nan, np.float32); meanP[vP] = sP[vP] / cP[vP].astype(np.float32)
        common = vR & vP
        D = np.full((H, Wd), np.nan, np.float32); D[common] = (meanP - meanR)[common]
        HD, vD = L.highpass(D, common)
        HP, vHP = L.highpass(P, common)
        m = vD & vHP & np.isfinite(HD) & np.isfinite(HP)
        corr = pearson(HD, HP, m)
        rmsD = float(np.sqrt(np.mean(HD[m].astype(np.float64) ** 2)))
        rmsP = float(np.sqrt(np.mean(HP[m].astype(np.float64) ** 2)))
        ratio = rmsD / rmsP if rmsP > 0 else np.nan
        status = "PASS" if (np.isfinite(corr) and corr >= 0.9 and 0.5 <= ratio <= 2.0) else "FAIL"
        rows.append(dict(case=case, filt=filt, det=det, nexp=nok, corr_vs_P=corr,
                         amplitude_ratio=ratio, rmsD=rmsD, rmsHP=rmsP, status=status))
        report.append(f"planted: corr {corr:.4f} ratio {ratio:.4f} RMS(D) {rmsD:.6f} RMS(HP) {rmsP:.6f} [{status}] frames {nok}/12")
    out = pd.DataFrame(rows)
    out.to_csv(f"{W}/planted.csv", index=False)
    txt = "\n".join(report) + "\n"
    open(f"{W}/planted_report.txt", "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
