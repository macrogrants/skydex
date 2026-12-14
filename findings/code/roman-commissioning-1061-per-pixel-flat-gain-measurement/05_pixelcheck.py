"""muse_1061flatpix 05_pixelcheck: median-stack verification for
REPRODUCIBLE groups (RULES.md frozen threshold). Re-reads the group's
9 frames identically; per-pixel median over usable frames (valid iff
usable >=5 of 9); PASS iff corr(median map, frozen mean full map F)
>= 0.5 over primary-valid pixels (raw; H8 corr also recorded).
Cap 20 in sorted order; no passers -> empty table + report."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, warnings
sys.path.insert(0, "code/muse_1061flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import flatlib as FL

OUT = "work/muse_1061flatpix"
g = pd.read_csv(f"{OUT}/groups_final.csv")
passers = g[g.verdict == "REPRODUCIBLE-PERPIXEL-FLAT"].sort_values(["filt", "det"]).head(20)
cols = ["filt", "det", "n_primary", "corr_median_mean_raw", "corr_median_mean_H8", "passed"]
rows_out = []
if len(passers) == 0:
    pd.DataFrame(columns=cols).to_csv(f"{OUT}/pixelcheck.csv", index=False)
    with open(f"{OUT}/pixelcheck_report.txt", "w") as fh:
        fh.write("no finalists: 0 REPRODUCIBLE-PERPIXEL-FLAT groups; pixel verification not triggered\n")
    print("no finalists")
    sys.exit(0)
man = pd.read_csv(f"{OUT}/frames1061.csv", dtype={"exp": str})
H = W = 4088
for _, r in passers.iterrows():
    filt, det = str(r.filt), str(r.det)
    frows = man[man.filt == filt].sort_values("pointing_index").to_dict("records")
    stack = np.full((len(frows), H, W), np.nan, dtype=np.float32)
    se = np.zeros((H, W), np.float32); sl = np.zeros((H, W), np.float32)
    ce = np.zeros((H, W), np.int16); cl = np.zeros((H, W), np.int16)
    for i, fr in enumerate(frows):
        f, uP, uB, info = FL.frame_f(str(fr["exp"]), det, filt)
        stack[i] = np.where(uP, f, np.nan).astype(np.float32)
        if str(fr["half"]) == "early":
            se += np.where(uP, f, 0); ce += uP
        else:
            sl += np.where(uP, f, 0); cl += uP
        del f, uP, uB
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        med = np.nanmedian(stack, axis=0).astype(np.float32)
    nuse = np.isfinite(stack).sum(axis=0).astype(np.int16)
    del stack
    cntT = ce.astype(np.int32) + cl.astype(np.int32)
    F = np.full((H, W), np.nan, np.float32); np.divide(se + sl, cntT, out=F, where=cntT > 0)
    primary = (ce >= 2) & (cl >= 2) & (cntT >= 6) & (nuse >= 5)
    _, corr_raw, _, _, n = FL.cov_stats(med, F, primary)
    medh, mhv = FL.H8(med, nuse >= 5); Fh, fhv = FL.H8(F, cntT > 0)
    _, corr_hp, _, _, _ = FL.cov_stats(medh, Fh, primary & mhv & fhv)
    passed = bool(np.isfinite(corr_raw) and corr_raw >= 0.5)
    rows_out.append(dict(filt=filt, det=det, n_primary=int(n),
                         corr_median_mean_raw=corr_raw, corr_median_mean_H8=corr_hp, passed=passed))
    print(f"{filt} {det} corr_raw={corr_raw:.4f} corr_H8={corr_hp:.4f} pass={passed}", flush=True)
    del med, F, se, sl
pd.DataFrame(rows_out, columns=cols).to_csv(f"{OUT}/pixelcheck.csv", index=False)
with open(f"{OUT}/pixelcheck_report.txt", "w") as fh:
    fh.write(f"pixelcheck groups={len(rows_out)} pass={sum(r['passed'] for r in rows_out)}\n")
print("PIXELCHECK_DONE")
