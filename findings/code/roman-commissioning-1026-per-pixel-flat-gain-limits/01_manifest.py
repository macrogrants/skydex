"""muse_1026flatpix 01_manifest: frozen sample from the audit
(RULES.md). Reads work/muse_1026flatpix/audit.csv (metadata only,
from 00_audit) and the muse_1026skyflat frames_new.csv plane table
(read-only). Sample = every distinct L2 cal exposure stem for
program 1026 (expectation: exactly one stem, F146, 18 detectors),
one detector-exposure row per (exp, filt, det) in frames_new.
No pixel statistic. Outputs sample.csv, detexp_plan.csv,
manifest_report.txt."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_1026flatpix"
K = pd.read_csv(f"{W}/audit.csv", dtype=str)
cal = K[(K.level == "L2") & (K.suffix == "_cal.asdf")].copy()
vi = pd.read_csv(f"{W}/visit_index_1026.csv", dtype=str) if os.path.exists(f"{W}/visit_index_1026.csv") else pd.DataFrame()
vrow = vi.iloc[0].to_dict() if len(vi) else {}
rows = []
for exp, g in cal.groupby("exp_stem"):
    filt = sorted(g.filt.unique())[0].upper()
    dets = sorted(g.det.unique())
    rows.append(dict(prog=1026, filt=filt, exp=str(exp), n_det=len(dets),
                     dets=";".join(dets),
                     start=str(vrow.get("start", vrow.get("t_start", ""))),
                     exptime_s=str(vrow.get("exptime", vrow.get("exposure_time", ""))),
                     target_ra=str(vrow.get("target_ra", "")),
                     target_dec=str(vrow.get("target_dec", ""))))
man = pd.DataFrame(rows).sort_values("exp").reset_index(drop=True)
man.to_csv(f"{W}/sample.csv", index=False)
fr = pd.read_csv("work/muse_1026skyflat/frames_new.csv", dtype={"exp": str})
plan_rows = []
for r in man.itertuples():
    for d in str(r.dets).split(";"):
        plan_rows.append(dict(exp=str(r.exp), filt=str(r.filt), det=d))
plan = pd.DataFrame(plan_rows).sort_values(["exp", "filt", "det"]).reset_index(drop=True)
# annotate with frames_new status (mechanics check only)
key = {(str(x.exp), str(x.det), str(x.filt)): (str(x.status), str(x.badq))
       for x in fr.itertuples()}
plan["frames_new_status"] = [key.get((e, d, f), ("MISSING", ""))[0] for e, d, f in zip(plan.exp, plan.det, plan.filt)]
plan["frames_new_badq"] = [key.get((e, d, f), ("", "MISSING"))[1] for e, d, f in zip(plan.exp, plan.det, plan.filt)]
plan.to_csv(f"{W}/detexp_plan.csv", index=False)
n_exp = len(man)
lines = [f"manifest built {pd.Timestamp.utcnow().isoformat()}",
         f"exposures: {n_exp} (audit stems; Branch B iff n_exposures==1 in the only filter)",
         f"detector-exposures planned: {len(plan)} "
         f"(frames_new OK {(plan.frames_new_status == 'OK').sum()}, "
         f"missing/other {(plan.frames_new_status != 'OK').sum()})",
         f"MEASURABLE-for-reproducibility groups: 0 in Branch B (n_exp={n_exp})"]
for r in man.itertuples():
    lines.append(f"{r.exp} {r.filt}: n_det={r.n_det} start={r.start} exptime={r.exptime_s} target=({r.target_ra},{r.target_dec})")
txt = "\n".join(lines)
open(f"{W}/manifest_report.txt", "w").write(txt + "\n")
print(txt)
