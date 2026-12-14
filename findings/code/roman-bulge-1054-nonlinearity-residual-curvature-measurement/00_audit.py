import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import glob, json
import numpy as np, pandas as pd

W = "work/muse_bulgenonlin"; os.makedirs(W, exist_ok=True)
out = {}
# Novelty / dedup inventory (counts and paths only; no flux residual computed here).
out["sibling_nonlin_folders"] = sorted(glob.glob("code/muse_*nonlin*") + glob.glob("code/muse_nondeep*") +
                                      glob.glob("work/muse_*nonlin*") + glob.glob("skydex/muse_*nonlin*"))
out["own_folders_exist"] = {p: os.path.exists(p) for p in
                           ["code/muse_bulgenonlin", "work/muse_bulgenonlin", "skydex/muse_bulgenonlin"]}
out["plan_progress_present"] = {p: os.path.exists(p) for p in ["PLAN_BACKGROUND.md", "progress-muse.md", "AGENTS_COMMON.md", "progress.md"]}
# Skydex index grep for nonlinearity (titles/ids in the local index CSV).
hits = []
for p in glob.glob("work/skydex_index/*.csv"):
    try:
        t = open(p, errors="ignore").read()
    except Exception:
        continue
    n = t.lower().count("nonlinear")
    hits.append({"file": os.path.basename(p), "nonlinear_count": int(n)})
out["skydex_index_nonlinear_counts"] = hits
# Sample pool inventory (catalogue columns only).
src = "work/muse_bulgebrightflux/controls_calib.csv"
d = pd.read_csv(src, usecols=["filt", "G", "sep_arcsec", "tier", "ambiguous", "psf_flags", "image_flags", "sharpness", "det", "subfield", "exp"])
out["pool_rows"] = int(len(d))
out["pool_by_filt"] = {str(k): int(v) for k, v in d.groupby("filt").size().items()}
clean = d[(d.sep_arcsec <= 0.5) & (~d.ambiguous.astype(bool)) & (d.psf_flags == 0) &
          ((d.image_flags.astype(int) & 2) == 0) & (d.sharpness >= 0.4) & (d.sharpness <= 1.3)]
out["clean_by_filt"] = {str(k): int(v) for k, v in clean.groupby("filt").size().items()}
out["clean_tierA_by_filt"] = {str(k): int(v) for k, v in clean[clean.tier == "A"].groupby("filt").size().items()}
out["clean_tierB_by_filt"] = {str(k): int(v) for k, v in clean[clean.tier == "B"].groupby("filt").size().items()}
out["exposures_in_pool"] = int(d.exp.nunique())
with open(f"{W}/audit.json", "w") as f:
    json.dump(out, f, indent=1)
with open(f"{W}/audit.txt", "w") as f:
    f.write(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
