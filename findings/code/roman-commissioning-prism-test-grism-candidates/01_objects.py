import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
# Objects for muse_prism (RULES P3/P4/P5). Inputs are wave-1 products copied/read-only.
F = pd.read_csv("work/muse_prism/final_passers_table.csv")
cand18 = F[F.verdict == "pass"].copy()
assert len(cand18) == 18, len(cand18)
cand18.to_csv("work/muse_prism/candidates18_wave1.csv", index=False)
O = pd.read_csv("work/muse_grism/spec/objects_cand_pfac.csv")  # wave-1 PFAC cand sample (read-only)
m = O[O.cid.isin(cand18.cid)].copy()
assert len(m) == 18, len(m)
m["kind"] = "cand"
m.to_csv("work/muse_prism/objects_candidates18.csv", index=False)
print("candidates18 objects:", len(m))

# Full mag-range source sample for the prism search (RULES P5), cids from wave-1 sample where present,
# otherwise synthesised from sources.parquet row order (stable, stated here).
S = pd.read_parquet("work/muse_prism/spec/sources.parquet").reset_index().rename(columns={"index": "srow"})
sel = S[(S.m_f158 >= 18.0) & (S.m_f158 <= 22.5) & np.isfinite(S.m_f106) & np.isfinite(S.m_f129) & np.isfinite(S.m_f184)].copy()
print("mag-range sources:", len(sel))
key = {(round(r.ra, 6), round(r.dec, 6)): r.cid for r in O.itertuples()}
sel["cid"] = [key.get((round(r.ra, 6), round(r.dec, 6)), "prism_%06d" % r.srow) for r in sel.itertuples()]
sel["kind"] = "cand"
sel[["cid", "ra", "dec", "m_f106", "m_f129", "m_f158", "m_f184", "kind"]].to_csv("work/muse_prism/objects_search_all.csv", index=False)

# Continuum controls (RULES P4a): star-like, mag range, wave-1 grism max_sn < 4 (wave-1 cand stacks, read-only)
st = pd.concat([pd.read_csv("work/muse_grism/spec/stack_GRISM_cand_shard0of2.csv"),
                pd.read_csv("work/muse_grism/spec/stack_GRISM_cand_shard1of2.csv")], ignore_index=True)
good = set(st[(st.max_sn < 4) & (st.fnu_ratio_med.between(0.6, 1.7))].cid)
ctrl = O[(O.cid.isin(good)) & (~O.cid.isin(cand18.cid))].copy()
# star flag from sources by position
skey = {(round(r.ra, 6), round(r.dec, 6)): bool(r.star) for r in S.itertuples()}
ctrl = ctrl[[skey.get((round(r.ra, 6), round(r.dec, 6)), False) for r in ctrl.itertuples()]]
ctrl = ctrl.sort_values("m_f158").head(400).copy()
ctrl["kind"] = "ctrl"
ctrl.to_csv("work/muse_prism/objects_controls.csv", index=False)
print("continuum controls:", len(ctrl), "mag range %.2f-%.2f" % (ctrl.m_f158.min(), ctrl.m_f158.max()))
# combined extraction object list for candidates+controls (injections on for cand/ctrl in 47b copy)
pd.concat([m, ctrl], ignore_index=True).to_csv("work/muse_prism/objects_cand_ctrl.csv", index=False)
print("done")
