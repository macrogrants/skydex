import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib, sys, json
sys.path.insert(0, "code/muse_gaiadr41007apclass")
from aplib import OUT, SIB, stratum, tiers, tier_counts
OUT.mkdir(parents=True, exist_ok=True)
m = pd.read_parquet(SIB / "matched_real_1007.parquet")
print("roman rows", len(m), "matched rows(<2as)", int((m.gaia_source_id.astype(str) != "").sum()), flush=True)
ap = pd.read_csv(OUT / "apclass_matched.csv", dtype={"source_id": str})
ap = ap.rename(columns={"classprob_dsc_combmod_star": "ps",
                        "classprob_dsc_combmod_galaxy": "pg",
                        "classprob_dsc_combmod_quasar": "pq"}).drop_duplicates("source_id")
print("own apclass cache rows", len(ap), flush=True)
matched = m[m.gaia_source_id.astype(str) != ""].copy()
matched["gaia_source_id"] = matched["gaia_source_id"].astype(str)
u = matched.drop_duplicates("gaia_source_id").copy()
u = u.merge(ap, left_on="gaia_source_id", right_on="source_id", how="left")
for c in ("ps","pg","pq"): u[c] = pd.to_numeric(u.get(c), errors="coerce")
u["tier"] = tiers(u)
u["stratum"] = stratum(u.nn_arcsec.values)
u["sep_lt1"] = u.gaia_sep.values < 1.0
cols = ["ra","dec","mag","sharp_med","nn_arcsec","stratum","best_exp","best_det","best_x","best_y","n_det",
        "gaia_sep","sep_lt1","gaia_source_id","gaia_phot_g_mean_mag","gaia_phot_bp_mean_mag","gaia_phot_rp_mean_mag","gaia_bp_rp",
        "gaia_parallax","gaia_parallax_error","gaia_pmra","gaia_pmdec","gaia_ref_epoch","gaia_ruwe","ps","pg","pq","tier"]
cols = [c for c in cols if c in u.columns]
u[cols].to_parquet(OUT / "matched_unique_dsc.parquet", index=False)
vc = u.tier.value_counts().to_dict()
print("unique tiers (all seps<2):", {k: int(v) for k, v in vc.items()}, flush=True)
for lo_name, q in [("sep<1", u[u.sep_lt1]), ("1-2as ring", u[(~u.sep_lt1)])]:
    print(lo_name, len(q), {k: int(v) for k, v in q.tier.value_counts().to_dict().items()}, flush=True)
print("pq>=0.99", int((u.pq >= 0.99).sum()), "pg>=0.99", int((u.pg >= 0.99).sum()),
      "ps>=0.9", int((u.ps >= 0.9).sum()), "apclass present frac", float(u.pq.notna().mean()), flush=True)
rows = []
for st, q in u.groupby("stratum"):
    r = dict(kind="real", stratum=st); r.update(tier_counts(q)); rows.append(r)
pd.DataFrame(rows).to_csv(OUT / "tiers_real_by_stratum.csv", index=False)
# per-detector counts (sep<1)
rows = []
for det, q in u[u.sep_lt1].groupby("best_det"):
    rows.append(dict(best_det=int(det), unique_sep_lt1=len(q),
                     HIGH_QSO=int((q.tier=="HIGH-QSO").sum()), HIGH_GALAXY=int((q.tier=="HIGH-GALAXY").sum()),
                     MID_QSO=int((q.tier=="MID-QSO").sum()), MID_GALAXY=int((q.tier=="MID-GALAXY").sum()),
                     apclass_present=int(q.pq.notna().sum())))
pd.DataFrame(rows).to_csv(OUT / "tiers_by_detector_sep_lt1.csv", index=False)
s = m.copy(); s["stratum"] = stratum(s.nn_arcsec.values)
s.groupby("stratum").size().rename("roman_rows").to_csv(OUT / "roman_denominators.csv")
json.dump(dict(unique_matched=int(len(u)), tiers={k: int(v) for k, v in vc.items()},
               apclass_present=int(u.pq.notna().sum())), open(OUT / "join_summary.json", "w"), indent=1)
print("done02", flush=True)
