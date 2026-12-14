"""muse_1061flatpix 03_analyze: cross-detector/filter correlations from
stride-4 maps, shift false-positive calibration, ensemble/headline
summary. Reads groups.csv; writes groups_final.csv + headline text."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_1061flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd

OUT = "work/muse_1061flatpix"
g = pd.read_csv(f"{OUT}/groups.csv")
g["measurable"] = g["measurable"].astype(str).isin(["True", "true", "1"])
maps = {}
for _, r in g.iterrows():
    z = np.load(f"{OUT}/stride4/{r.filt}_{r.det}.npz")
    maps[(str(r.filt), str(r.det))] = z["Fhp_s4"].astype(np.float64)


def corr(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    if int(m.sum()) < 1000:
        return np.nan
    x, y = a[m], b[m]
    x = x - x.mean(); y = y - y.mean()
    d = np.sqrt((x @ x) * (y @ y))
    return float(x @ y / d) if d > 0 else np.nan


r_xdet, r_xfilt = {}, {}
for (f_, d_), a in maps.items():
    r_xdet[(f_, d_)] = np.nanmedian([corr(a, maps[(f_, d2)]) for (f2, d2) in maps
                                     if f2 == f_ and d2 != d_])
    r_xfilt[(f_, d_)] = np.nanmedian([corr(a, maps[(f2, d_)]) for (f2, d2) in maps
                                      if d2 == d_ and f2 != f_])
g["r_xdet"] = [r_xdet[(str(r.filt), str(r.det))] for r in g.itertuples()]
g["r_xfilt"] = [r_xfilt[(str(r.filt), str(r.det))] for r in g.itertuples()]
g.to_csv(f"{OUT}/groups_final.csv", index=False)

meas = g[g.measurable == True]  # noqa: E712
# shift false-positive calibration: would a shift realisation pass gate1?
fp = 0; tot = 0
for _, r in meas.iterrows():
    covs = [r.cov_shift1, r.cov_shift2, r.cov_shift3]
    amps = [r.A_sh1, r.A_sh2, r.A_sh3]
    for i in range(3):
        tot += 1
        others_c = [abs(covs[j]) for j in range(3) if j != i]
        others_a = [amps[j] for j in range(3) if j != i]
        if (np.isfinite(covs[i]) and covs[i] > 10 * max(np.median(others_c), r.sigma_cov)
                and np.sqrt(max(covs[i], 0)) >= 2 * max(others_a) and np.sqrt(max(covs[i], 0)) >= 1e-3):
            fp += 1
lines = []
lines.append(f"groups total={len(g)} measurable={len(meas)} unmeasurable={len(g)-len(meas)}")
for v in ["REPRODUCIBLE-PERPIXEL-FLAT", "NO-REPRODUCIBLE-PERPIXEL-FLAT", "UNMEASURABLE"]:
    lines.append(f"verdict {v}: {(g.verdict==v).sum()}")
for gate in ["gate1", "gate2", "gate3", "gate4"]:
    lines.append(f"{gate} pass among measurable: {int((meas[gate]==True).sum())}/{len(meas)}")
lines.append(f"shift FP calibration: {fp}/{tot} shift realisations would pass gate1")
lines.append(f"median A_pix={meas.A_pix.median():.4e} A_repro={meas.A_repro.median():.4e} "
             f"floor_amp={meas.floor_amp.median():.4e} max_A_sh={meas.max_A_sh.median():.4e}")
lines.append(f"median r_split={meas.r_split.median():.4f} r_perm_p95={meas.r_perm_p95.median():.4f} "
             f"5/sqrt(N) median={np.median(5/np.sqrt(meas.n_split_hp)):.4f}")
lines.append(f"median r_xdet={meas.r_xdet.median():.4f} r_xfilt={meas.r_xfilt.median():.4f} r_rot={meas.r_rot.median():.4f}")
lines.append(f"A_repro range measurable: {meas.A_repro.min():.4e} .. {meas.A_repro.max():.4e}")
lines.append(f"floor_amp range measurable: {meas.floor_amp.min():.4e} .. {meas.floor_amp.max():.4e}")
for f_, sub in meas.groupby("filt"):
    lines.append(f"{f_}: n={len(sub)} medA_repro={sub.A_repro.median():.4e} medfloor={sub.floor_amp.median():.4e} "
                 f"medA_pix={sub.A_pix.median():.4e} medr={sub.r_split.median():.4f} passes={int((sub.verdict=='REPRODUCIBLE-PERPIXEL-FLAT').sum())}")
passers = g[g.verdict == "REPRODUCIBLE-PERPIXEL-FLAT"]
for _, r in passers.iterrows():
    lines.append(f"PASS {r.filt} {r.det} A_repro={r.A_repro:.4e} r={r.r_split:.4f} "
                 f"A_repro_b={r.A_repro_b:.4e} r_brightcorr={r.r_brightcorr:.4f} "
                 f"r_xdet={r.r_xdet:.4f} r_xfilt={r.r_xfilt:.4f} r_rot={r.r_rot:.4f}")
with open(f"{OUT}/headline.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("\n".join(lines))
print("ANALYZE_DONE")
