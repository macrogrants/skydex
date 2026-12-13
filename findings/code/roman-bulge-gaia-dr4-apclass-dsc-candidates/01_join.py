import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib, sys, json
sys.path.insert(0, "code/muse_bulgeapclass")
from aplib import OUT, XP, subfield, stratum, tiers, load_apclass
OUT.mkdir(parents=True, exist_ok=True)
m = pd.read_parquet(XP / "matched_real_1054.parquet")
print("roman rows", len(m), "matched rows(<2as)", int((m.gaia_source_id.astype(str) != "").sum()), flush=True)
ap = load_apclass()
print("apclass cache rows", len(ap), flush=True)
matched = m[m.gaia_source_id.astype(str) != ""].copy()
matched["gaia_source_id"] = matched["gaia_source_id"].astype(str)
u = matched.drop_duplicates("gaia_source_id").copy()  # first Roman row per Gaia source
u = u.merge(ap, left_on="gaia_source_id", right_on="source_id", how="left")
u["ps"] = pd.to_numeric(u.get("ps"), errors="coerce"); u["pg"] = pd.to_numeric(u.get("pg"), errors="coerce"); u["pq"] = pd.to_numeric(u.get("pq"), errors="coerce")
u["tier"] = tiers(u)
u["subfield"] = subfield(u.ra.values, u.dec.values)
u["stratum"] = stratum(u.nn_d.values)
u["sep_lt1"] = u.gaia_sep.values < 1.0
cols = ["ra","dec","tile","subfield","stratum","ref_F213","ref_F184","ref_F062","ref_F146","ref_F087","nn_d","crowd05",
        "gaia_sep","sep_lt1","gaia_source_id","gaia_phot_g_mean_mag","gaia_phot_bp_mean_mag","gaia_phot_rp_mean_mag","gaia_bp_rp",
        "gaia_parallax","gaia_parallax_error","gaia_pmra","gaia_pmdec","gaia_ref_epoch","gaia_ruwe","ps","pg","pq","tier"]
u[cols].to_parquet(OUT / "matched_unique_dsc.parquet", index=False)
vc = u.tier.value_counts().to_dict()
print("unique tiers (all seps<2):", {k: int(v) for k, v in vc.items()}, flush=True)
for lo_name, q in [("sep<1", u[u.sep_lt1]), ("1-2as ring", u[(~u.sep_lt1)])]:
    print(lo_name, len(q), {k: int(v) for k, v in q.tier.value_counts().to_dict().items()}, flush=True)
print("pq>=0.99", int((u.pq >= 0.99).sum()), "pg>=0.99", int((u.pg >= 0.99).sum()),
      "ps>=0.9", int((u.ps >= 0.9).sum()), "apclass present frac", float(u.pq.notna().mean()), flush=True)
# per subfield x stratum (sep<1 headline subset + all<2 ladder)
rows = []
for (sf, st), q in u.groupby(["subfield", "stratum"]):
    q1 = q[q.sep_lt1]
    rows.append(dict(kind="real", subfield=int(sf), stratum=st, unique_matched=len(q), unique_sep_lt1=len(q1),
                     apclass_present=int(q.pq.notna().sum()), apclass_present_sep_lt1=int(q1.pq.notna().sum()),
                     HIGH_QSO=int((q1.tier == "HIGH-QSO").sum()), HIGH_GALAXY=int((q1.tier == "HIGH-GALAXY").sum()),
                     MID_QSO=int((q1.tier == "MID-QSO").sum()), MID_GALAXY=int((q1.tier == "MID-GALAXY").sum()),
                     HIGH_STAR=int((q1.tier == "OTHER") .sum()) if False else int(((q1.ps >= 0.9)).sum()),
                     AMBIG_DOUBLE=int((q1.tier == "AMBIG-DOUBLE").sum()),
                     HIGH_QSO_all=int((q.tier == "HIGH-QSO").sum()), HIGH_GALAXY_all=int((q.tier == "HIGH-GALAXY").sum())))
pd.DataFrame(rows).to_csv(OUT / "tiers_real_by_subfield_stratum.csv", index=False)
# sample denominators per subfield/stratum (all roman rows)
s = m.copy(); s["subfield"] = subfield(s.ra.values, s.dec.values); s["stratum"] = stratum(s.nn_d.values)
s.groupby(["subfield", "stratum"]).size().rename("roman_rows").to_csv(OUT / "roman_denominators.csv")
json.dump(dict(unique_matched=int(len(u)), tiers={k: int(v) for k, v in vc.items()},
               apclass_present=int(u.pq.notna().sum())), open(OUT / "join_summary.json", "w"), indent=1)
print("done01", flush=True)
