import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Step zero: dedup listings + Roman parent inventory only. NO Gaia query, NO match.
import json, glob
import pandas as pd
sys.path.insert(0, "code/muse_gaiadr41043spec")
from gate import gate
gate("00_audit")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W = os.path.join(ROOT, "work/muse_gaiadr41043spec"); os.makedirs(W, exist_ok=True)
out = {}
out["own_folders_absent_before"] = {
    d: (not os.path.exists(os.path.join(ROOT, d, "muse_gaiadr41043spec")))
    for d in ("code", "work", "skydex")}
out["wave34_spec_folders"] = sorted(glob.glob(os.path.join(ROOT, "code/muse_gaiadr4*spec")))
out["1043_sibling_code"] = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "code/muse_*1043*")))
# targeted grep in 1043 RULES files only (small, bounded)
hits = []
for p in sorted(glob.glob(os.path.join(ROOT, "code/muse_*1043*/RULES.md")) + glob.glob(os.path.join(ROOT, "work/muse_*1043*/RULES.md"))):
    try:
        t = open(p, errors="replace").read()
    except Exception:
        continue
    if "qso_candidates" in t or "galaxy_candidates" in t:
        hits.append(p)
out["1043_rules_mentioning_qso_or_galaxy_candidates"] = hits
# parent inventory (disclosed step-zero aggregates)
par = pd.read_csv(os.path.join(ROOT, "work/muse_1043deepvar/parent.csv"))
expo = pd.read_csv(os.path.join(ROOT, "work/muse_1043deepvar/exposures.csv"))
out["parent"] = dict(n=int(len(par)), ra_min=float(par.ra.min()), ra_max=float(par.ra.max()),
                     dec_min=float(par.dec.min()), dec_max=float(par.dec.max()),
                     mag_f158_min=float(par.mag_f158.min()), mag_f158_max=float(par.mag_f158.max()),
                     cols=list(par.columns))
out["exposures"] = dict(n=int(len(expo)), date_min=str(expo.date.min()), date_max=str(expo.date.max()),
                        mjd_median=float(expo.mjd_mid.median()))
out["dedupe_lists"] = {}
for rel in ["work/muse_1043deepvar/unknown_objects.csv", "work/muse_1043deepvar/verdicts.csv",
            "work/muse_gaiadr4xp/classified_unique_dedupe.parquet",
            "work/muse_gaiadr41043xp/classified_unique_dedupe.parquet",
            "work/muse_gaiadr41043xp/pixel_verdicts.csv"]:
    p = os.path.join(ROOT, rel)
    out["dedupe_lists"][rel] = ("exists" if os.path.exists(p) else "NOT CHECKED (absent)")
json.dump(out, open(os.path.join(W, "audit.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
print("AUDIT DONE (no Gaia query run)")
