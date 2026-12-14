import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib, sys, json
sys.path.insert(0, "code/muse_gaiadr4eclipticapclass")
from aplib import OUT, XP, pick, stratum, group, tiers, load_apclass
OUT.mkdir(parents=True, exist_ok=True)
roman = pd.read_parquet(XP / "roman_bright_ecliptic.parquet")
m = pd.read_parquet(XP / "matched_real_ecliptic.parquet")
print("roman bright rows", len(roman), "cols", list(roman.columns), flush=True)
print("matched_real rows", len(m), "cols", list(m.columns), flush=True)
# normalise expected column names from sprint inventory (fail loud if absent)
def col(df, cands, label):
    s = pick(df, cands)
    if s is None:
        raise SystemExit(f"FATAL: matched_real lacks {label} columns {cands}; cols={list(df.columns)}")
    return s
m = m.copy()
m["field"] = col(m, ["field", "subfield"], "field").astype(str)
m["ra"] = pd.to_numeric(col(m, ["ra"], "ra"), errors="coerce")
m["dec"] = pd.to_numeric(col(m, ["dec"], "dec"), errors="coerce")
m["gaia_source_id"] = col(m, ["gaia_source_id", "source_id"], "gaia id").astype(str)
m["gaia_sep"] = pd.to_numeric(col(m, ["gaia_sep", "sep_arcsec", "sep"], "sep"), errors="coerce")
m["nn_d"] = pd.to_numeric(col(m, ["nn_d", "nn"], "nn_d"), errors="coerce")
s = pick(m, ["rid"])
m["rid"] = s.values if s is not None else np.arange(len(m))
for alias, canon in [(["m_f158", "mF158", "ref_F158", "best_ab"], "m_f158"),
                     (["gaia_phot_g_mean_mag", "phot_g_mean_mag", "g"], "gaia_phot_g_mean_mag"),
                     (["gaia_bp_rp", "bp_rp"], "gaia_bp_rp"),
                     (["gaia_phot_bp_mean_mag", "phot_bp_mean_mag"], "gaia_phot_bp_mean_mag"),
                     (["gaia_phot_rp_mean_mag", "phot_rp_mean_mag"], "gaia_phot_rp_mean_mag"),
                     (["gaia_parallax", "parallax"], "gaia_parallax"),
                     (["gaia_parallax_error", "parallax_error"], "gaia_parallax_error"),
                     (["gaia_pmra", "pmra"], "gaia_pmra"),
                     (["gaia_pmdec", "pmdec"], "gaia_pmdec"),
                     (["gaia_ref_epoch", "ref_epoch"], "gaia_ref_epoch"),
                     (["gaia_ruwe", "ruwe"], "gaia_ruwe")]:
    v = pick(m, alias)
    m[canon] = pd.to_numeric(v, errors="coerce") if v is not None else np.nan
if m["gaia_bp_rp"].isna().all():
    m["gaia_bp_rp"] = m["gaia_phot_bp_mean_mag"] - m["gaia_phot_rp_mean_mag"]
    print("gaia_bp_rp derived as phot_bp - phot_rp (no bp_rp column in matched cache)", flush=True)
matched = m[(m.gaia_source_id.astype(str) != "") & (m.gaia_source_id.str.lower() != "nan")].copy()
matched = matched[matched.gaia_sep < 2.0]
print("matched rows(<2as)", len(matched), "unique gaia", matched.gaia_source_id.nunique(), flush=True)
print("median sep", float(matched.gaia_sep.median()), flush=True)
ap = load_apclass()
print("apclass cache rows", len(ap), flush=True)
u = matched.drop_duplicates("gaia_source_id").copy()
u = u.merge(ap[["source_id", "ps", "pg", "pq"]], left_on="gaia_source_id", right_on="source_id", how="left")
for c in ("ps", "pg", "pq"):
    u[c] = pd.to_numeric(u[c], errors="coerce")
u["tier"] = tiers(u)
u["stratum"] = stratum(u.nn_d.values)
u["group"] = group(u.field.values)
u["sep_lt1"] = u.gaia_sep.values < 1.0
cols = ["rid", "field", "group", "ra", "dec", "m_f158", "nn_d", "stratum", "gaia_sep", "sep_lt1",
        "gaia_source_id", "gaia_phot_g_mean_mag", "gaia_phot_bp_mean_mag", "gaia_phot_rp_mean_mag",
        "gaia_bp_rp", "gaia_parallax", "gaia_parallax_error", "gaia_pmra", "gaia_pmdec",
        "gaia_ref_epoch", "gaia_ruwe", "ps", "pg", "pq", "tier"]
u[cols].to_parquet(OUT / "matched_unique_dsc.parquet", index=False)
vc = u.tier.value_counts().to_dict()
print("unique tiers (all seps<2):", {k: int(v) for k, v in vc.items()}, flush=True)
for nm, q in [("sep<1", u[u.sep_lt1]), ("1-2as ring", u[~u.sep_lt1])]:
    print(nm, len(q), {k: int(v) for k, v in q.tier.value_counts().to_dict().items()}, flush=True)
print("pq>=0.99", int((u.pq >= 0.99).sum()), "pg>=0.99", int((u.pg >= 0.99).sum()),
      "ps>=0.9", int((u.ps >= 0.9).sum()), "apclass present frac", float(u.pq.notna().mean()), flush=True)
rows = []
for (sf, st), q in u.groupby(["field", "stratum"]):
    q1 = q[q.sep_lt1]
    rows.append(dict(kind="real", field=sf, group=str(q.group.iloc[0]), stratum=st,
                     unique_matched=len(q), unique_sep_lt1=len(q1),
                     apclass_present=int(q.pq.notna().sum()), apclass_present_sep_lt1=int(q1.pq.notna().sum()),
                     HIGH_QSO=int((q1.tier == "HIGH-QSO").sum()), HIGH_GALAXY=int((q1.tier == "HIGH-GALAXY").sum()),
                     MID_QSO=int((q1.tier == "MID-QSO").sum()), MID_GALAXY=int((q1.tier == "MID-GALAXY").sum()),
                     HIGH_STAR=int((q1.ps >= 0.9).sum()), AMBIG_DOUBLE=int((q1.tier == "AMBIG-DOUBLE").sum()),
                     HIGH_QSO_all=int((q.tier == "HIGH-QSO").sum()), HIGH_GALAXY_all=int((q.tier == "HIGH-GALAXY").sum())))
pd.DataFrame(rows).to_csv(OUT / "tiers_real_by_field_stratum.csv", index=False)
# roman denominators per field/stratum from the bright parent sample
r = roman.copy()
r["field"] = col(r, ["field", "subfield"], "roman field").astype(str)
r["nn_d"] = pd.to_numeric(col(r, ["nn_d", "nn"], "roman nn"), errors="coerce")
r["stratum"] = stratum(r.nn_d.values); r["group"] = group(r.field.values)
r.groupby(["field", "group", "stratum"]).size().rename("roman_rows").reset_index().to_csv(
    OUT / "roman_denominators.csv", index=False)
json.dump(dict(roman_rows=int(len(roman)), matched_rows=int(len(matched)), unique_matched=int(len(u)),
               tiers={k: int(v) for k, v in vc.items()}, apclass_present=int(u.pq.notna().sum()),
               median_sep=float(matched.gaia_sep.median())), open(OUT / "join_summary.json", "w"), indent=1)
print("done01", flush=True)
