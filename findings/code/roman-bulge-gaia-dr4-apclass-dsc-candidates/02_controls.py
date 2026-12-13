import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Shifted-position controls: re-match shifted Roman positions to the same
# read-only gaia_union, joining the same read-only ap_class cache.
# Match method copied from muse_bulgegaia4xp 03_match.py (credited there).
import numpy as np, pandas as pd, pathlib, sys
sys.path.insert(0, "code/muse_bulgeapclass")
from aplib import OUT, XP, subfield, stratum, tiers, load_apclass
from scipy.spatial import cKDTree
ROMAN_YR = 2026.76
def sph(ra, dec):
    r = np.radians(np.asarray(ra, float)); d = np.radians(np.asarray(dec, float))
    return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]
def match(roman_ra, roman_dec, gaia, shift_ra_as=0.0, shift_dec_as=0.0):
    dmed = ROMAN_YR - gaia.ref_epoch.values.astype(float)
    ra_p = gaia.ra.values + (np.nan_to_num(gaia.pmra.values) * dmed / 3.6e6) / np.cos(np.radians(gaia.dec.values))
    dec_p = gaia.dec.values + np.nan_to_num(gaia.pmdec.values) * dmed / 3.6e6
    tree = cKDTree(sph(ra_p, dec_p))
    qra = roman_ra + shift_ra_as / 3600.0 / np.cos(np.radians(roman_dec))
    qdec = roman_dec + shift_dec_as / 3600.0
    dist, idx = tree.query(sph(qra, qdec), k=1); sep0 = dist * 206265.0
    gg = gaia.iloc[idx].reset_index(drop=True)
    dt_s = ROMAN_YR - gg.ref_epoch.values.astype(float)
    gra = gg.ra.values + (np.nan_to_num(gg.pmra.values) * dt_s / 3.6e6) / np.cos(np.radians(gg.dec.values))
    gdec = gg.dec.values + np.nan_to_num(gg.pmdec.values) * dt_s / 3.6e6
    sep = np.hypot((gra - qra) * np.cos(np.radians(qdec)), gdec - qdec) * 3600.0
    sep = np.where(np.isfinite(sep), sep, sep0)
    hit = (sep0 < 5.0) & (sep < 2.0)
    return hit, sep, gg
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    roman = pd.read_parquet(XP / "roman_bright_1054.parquet")
    gaia = pd.read_csv(XP / "gaia_union.csv", dtype={"source_id": str},
                       usecols=["source_id","ra","dec","pmra","pmdec","ref_epoch","phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","parallax","parallax_error","ruwe"])
    print("roman", len(roman), "gaia union", len(gaia), flush=True)
    ap = load_apclass()
    rows = []
    for label, (dra, ddec) in [("shift_ra60", (60, 0)), ("shift_dec_60", (0, -60))]:
        hit, sep, gg = match(roman.ra.values, roman.dec.values, gaia, dra, ddec)
        r = roman.copy()
        r["gaia_sep"] = np.where(hit, sep, np.nan)
        r["gaia_source_id"] = np.where(hit, gg.source_id.values, "")
        for cc in ["phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","parallax","parallax_error","pmra","pmdec","ref_epoch","ruwe"]:
            r[f"gaia_{cc}"] = np.where(hit, gg[cc].values, np.nan)
        u = r[r.gaia_source_id.astype(str) != ""].drop_duplicates("gaia_source_id").copy()
        u["gaia_source_id"] = u["gaia_source_id"].astype(str)
        u = u.merge(ap, left_on="gaia_source_id", right_on="source_id", how="left")
        for c in ("ps","pg","pq"): u[c] = pd.to_numeric(u.get(c), errors="coerce")
        u["tier"] = tiers(u)
        u["subfield"] = subfield(u.ra.values, u.dec.values)
        u["stratum"] = stratum(u.nn_d.values)
        u["sep_lt1"] = u.gaia_sep.values < 1.0
        u[["subfield","stratum","gaia_sep","sep_lt1","gaia_source_id","ps","pg","pq","tier"]].to_parquet(OUT / f"matched_unique_{label}.parquet", index=False)
        for (sf, st), q in u.groupby(["subfield", "stratum"]):
            q1 = q[q.sep_lt1]
            rows.append(dict(kind=label, subfield=int(sf), stratum=st, unique_matched=len(q), unique_sep_lt1=len(q1),
                             apclass_present=int(q.pq.notna().sum()), apclass_present_sep_lt1=int(q1.pq.notna().sum()),
                             HIGH_QSO=int((q1.tier == "HIGH-QSO").sum()), HIGH_GALAXY=int((q1.tier == "HIGH-GALAXY").sum()),
                             MID_QSO=int((q1.tier == "MID-QSO").sum()), MID_GALAXY=int((q1.tier == "MID-GALAXY").sum()),
                             HIGH_STAR=int((q1.ps >= 0.9).sum()), AMBIG_DOUBLE=int((q1.tier == "AMBIG-DOUBLE").sum()),
                             HIGH_QSO_all=int((q.tier == "HIGH-QSO").sum()), HIGH_GALAXY_all=int((q.tier == "HIGH-GALAXY").sum())))
        print(label, "matched unique", len(u), {k: int(v) for k, v in u.tier.value_counts().to_dict().items()}, flush=True)
    pd.DataFrame(rows).to_csv(OUT / "tiers_controls_by_subfield_stratum.csv", index=False)
    print("done02", flush=True)
