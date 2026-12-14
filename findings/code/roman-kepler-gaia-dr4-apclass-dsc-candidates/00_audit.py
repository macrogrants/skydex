import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Step-zero audit (aggregates only) on read-only sibling caches, before any
# ap_class tier count by this search. Frozen in RULES.md 2026-12-14T14:39Z.
import sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
import pandas as pd, numpy as np
from common import ROOT, WORK, stamp, sep_as

lines = []
def log(m):
    lines.append(str(m)); print(m, flush=True)

log(f"00_audit {stamp()} UTC")
# unit sanity (kepleragn recipe)
try:
    A = pd.read_csv(os.path.join(ROOT, "work/muse_linesynth/joint_catalog.csv")); a1 = A.set_index("cid")
    sp = float(sep_as(float(a1.loc["pfac_004661", "ra"]), float(a1.loc["pfac_004661", "dec"]),
                      float(a1.loc["pfac_001139", "ra"]), float(a1.loc["pfac_001139", "dec"])))
    log(f"unit sanity known pair sep={sp:.1f} arcsec (expect ~788)")
    assert 700 < sp < 900
except Exception as e:
    log(f"unit sanity FAIL {e!r}")

M = pd.read_parquet(os.path.join(ROOT, "work/muse_kepgaia4new/match_1087.parquet"))
log(f"match_1087 rows={len(M)}")
log(f"dr4_matched1={int(M.dr4_matched1.fillna(False).sum())} dr4_d_prop<1 matched1={int(((M.dr4_d_prop<1.0)&(M.dr4_matched1.fillna(False))).sum())}")
sub = M[(M.dr4_d_prop < 1.0) & (M.dr4_matched1.fillna(False))].copy()
log(f"real matched <1as rows={len(sub)} unique dr4_id={sub.dr4_id.nunique()}")
log(f"dr4_d_prop median={sub.dr4_d_prop.median():.4f} arcsec; <=0.3as rows={int((sub.dr4_d_prop<=0.3).sum())}")
for c in ("mag_f146", "nn_arcsec", "n_det", "n_dates", "sharp_med"):
    v = pd.to_numeric(M[c], errors="coerce")
    log(f"{c}: finite={int(np.isfinite(v).sum())} median={v.median():.3f} q90={v.quantile(0.9):.3f}")
ids = (sub.dropna(subset=["dr4_id"]).sort_values("dr4_d_prop")
       [["dr4_id"]].drop_duplicates())
ids = ids.rename(columns={"dr4_id": "source_id"})
ids["source_id"] = ids["source_id"].astype("int64")
ids.to_csv(os.path.join(WORK, "matched_ids.csv"), index=False)
log(f"wrote matched_ids.csv n={len(ids)}")
json.dump(dict(sample_rows=int(len(M)), matched_lt1_rows=int(len(sub)),
               unique_ids=int(len(ids)), stamp=stamp()),
          open(os.path.join(WORK, "audit_summary.json"), "w"), indent=1)
open(os.path.join(WORK, "00_audit.log"), "w").write("\n".join(lines) + "\n")
print("DONE00")
