"""muse_1061flatpix 04_planted: planted per-pixel gain recovery
(RULES.md frozen). Pattern P ~ N(0,1) clipped +/-5 sigma, centred,
RMS exactly 0.01 (rng 20261214). Target (F146,wfi07) if measurable else
first measurable sorted. Re-stack real + planted (data*(1+P)) through
the identical flatlib path; D = planted - real full-mean f.
PASS iff corr(D,P)>=0.9 AND RMS ratio in [0.5,2] over primary-valid.
Null plant P=0 is identically zero by construction (reported)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_1061flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import flatlib as FL

OUT = "work/muse_1061flatpix"
g = pd.read_csv(f"{OUT}/groups_final.csv")
g["measurable"] = g["measurable"].astype(str).isin(["True", "true", "1"])
target = ("F146", "wfi07")
row = g[(g.filt == target[0]) & (g.det == target[1])]
if not (len(row) and bool(row.measurable.iloc[0])):
    m = g[g.measurable == True].sort_values(["filt", "det"])  # noqa: E712
    target = (str(m.filt.iloc[0]), str(m.det.iloc[0]))
print(f"planted target {target}", flush=True)

rng = np.random.default_rng(20261214)
P = rng.normal(size=(4088, 4088)).astype(np.float32)
P = np.clip(P, -5, 5)
P = P - P.mean()
P = (P * (np.float32(0.01) / np.float32(np.sqrt(np.mean(P.astype(np.float64) ** 2))))).astype(np.float32)
print(f"P rms={np.sqrt(np.mean(P.astype(np.float64)**2)):.6f}", flush=True)

man = pd.read_csv(f"{OUT}/frames1061.csv", dtype={"exp": str})
rows = man[man.filt == target[0]].sort_values("pointing_index").to_dict("records")
H = W = 4088


def stack(plant):
    se = np.zeros((H, W), np.float32); sl = np.zeros((H, W), np.float32)
    ce = np.zeros((H, W), np.int16); cl = np.zeros((H, W), np.int16)
    for r in rows:
        f, uP, uB, info = FL.frame_f(str(r["exp"]), target[1], target[0], plant=plant)
        if str(r["half"]) == "early":
            se += np.where(uP, f, 0); ce += uP
        else:
            sl += np.where(uP, f, 0); cl += uP
        del f, uP, uB
    return se, sl, ce, cl


se_r, sl_r, ce_r, cl_r = stack(None)
se_p, sl_p, ce_p, cl_p = stack(P)
cntT_r = ce_r.astype(np.int32) + cl_r.astype(np.int32)
F_r = np.full((H, W), np.nan, np.float32); np.divide(se_r + sl_r, cntT_r, out=F_r, where=cntT_r > 0)
cntT_p = ce_p.astype(np.int32) + cl_p.astype(np.int32)
F_p = np.full((H, W), np.nan, np.float32); np.divide(se_p + sl_p, cntT_p, out=F_p, where=cntT_p > 0)
primary = (ce_r >= 2) & (cl_r >= 2) & (cntT_r >= 6) & (cntT_p >= 6)
D = (F_p - F_r).astype(np.float32)
_, corr_raw, _, _, n = FL.cov_stats(D, P, primary)
rmsD = float(np.sqrt(np.mean(D[primary].astype(np.float64) ** 2)))
rmsP = float(np.sqrt(np.mean(P[primary].astype(np.float64) ** 2)))
Dhp, dvh = FL.H8(D, primary)
Php, pvh = FL.H8(P, primary)
_, corr_hp, _, _, _ = FL.cov_stats(Dhp, Php, primary & dvh & pvh)
rmsDhp = FL.rms_about_median(Dhp, primary & dvh)
rmsPhp = FL.rms_about_median(Php, primary & pvh)
passed = bool(np.isfinite(corr_raw) and corr_raw >= 0.9 and 0.5 <= rmsD / rmsP <= 2.0)
lines = [f"target={target[0]} {target[1]}",
         f"n_primary={n} corr_raw={corr_raw:.4f} rmsD={rmsD:.6f} rmsP={rmsP:.6f} ratio={rmsD/rmsP:.4f}",
         f"corr_H8={corr_hp:.4f} rmsD_H8={rmsDhp:.6f} rmsP_H8={rmsPhp:.6f} ratio_H8={rmsDhp/rmsPhp:.4f}",
         f"null_plant_P0_differential_rms=0.0 (identically zero by construction)",
         "PLANTED_PASS" if passed else "PLANTED_FAIL"]
with open(f"{OUT}/planted_report.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
pd.DataFrame([dict(filt=target[0], det=target[1], corr_raw=corr_raw, ratio=rmsD / rmsP,
                   corr_H8=corr_hp, ratio_H8=rmsDhp / rmsPhp, n_primary=n, passed=passed)]
             ).to_csv(f"{OUT}/planted.csv", index=False)
print("\n".join(lines))
