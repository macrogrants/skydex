import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Shifted-position controls + planted test. Match method copied from
# muse_gaiadr41007xp 03_match.py (credited there to bulgegaia4xp).
import numpy as np, pandas as pd, pathlib, sys
sys.path.insert(0, "code/muse_gaiadr41007apclass")
from aplib import OUT, SIB, stratum, tiers, tier_counts, sph
from scipy.spatial import cKDTree
ROMAN_YR = 2026.87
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
    roman = pd.read_parquet(SIB / "roman_sample_1007.parquet")
    gaia = pd.read_csv(SIB / "gaia_union.csv", dtype={"source_id": str},
                       usecols=["source_id","ra","dec","pmra","pmdec","ref_epoch","phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","parallax","parallax_error","ruwe"])
    print("roman", len(roman), "gaia union", len(gaia), flush=True)
    ap = pd.read_csv(OUT / "apclass_matched.csv", dtype={"source_id": str})
    ap = ap.rename(columns={"classprob_dsc_combmod_star": "ps",
                            "classprob_dsc_combmod_galaxy": "pg",
                            "classprob_dsc_combmod_quasar": "pq"}).drop_duplicates("source_id")
    # planted test (frozen): 200 at propagated positions; same 200 +60as Dec (guide)
    rng = np.random.default_rng(7)
    cand_idx = np.where(np.isfinite(gaia.pmra.values) & np.isfinite(gaia.pmdec.values))[0]
    cand = gaia.iloc[rng.choice(cand_idx, 200, replace=False)]
    dt = ROMAN_YR - cand.ref_epoch.values.astype(float)
    pra = cand.ra.values + (cand.pmra.values * dt / 3.6e6) / np.cos(np.radians(cand.dec.values))
    pdec = cand.dec.values + cand.pmdec.values * dt / 3.6e6
    h, s, gg = match(pra, pdec, gaia)
    hid = set(gg.loc[h, "source_id"].astype(str)); want = set(cand.source_id.astype(str))
    n_id = len(hid & want)
    h2, s2, _ = match(pra, pdec + 60/3600.0, gaia)
    msg = (f"planted200 at propagated pos: matched<2as {int(h.sum())}/200 id-correct {n_id}/200 "
           f"mediansep {float(np.median(s[h])) if h.any() else -1:.4f}as; "
           f"planted200 +60asDec: matched<2as {int(h2.sum())}/200 (guide)\n")
    print(msg, flush=True)
    (OUT / "planted_match.txt").write_text(msg)
    if int(h.sum()) < 200 or n_id < 200:
        print("PLANTED FAIL: stopping, matching path broken", flush=True); raise SystemExit(4)
    rows = []
    for label, (dra, ddec) in [("shift_ra60", (60, 0)), ("shift_dec_60", (0, -60))]:
        hit, sep, gg = match(roman.ra.values, roman.dec.values, gaia, dra, ddec)
        r = roman.copy()
        r["gaia_sep"] = np.where(hit, sep, np.nan)
        r["gaia_source_id"] = np.where(hit, gg.source_id.values, "")
        u = r[r.gaia_source_id.astype(str) != ""].drop_duplicates("gaia_source_id").copy()
        u["gaia_source_id"] = u["gaia_source_id"].astype(str)
        u = u.merge(ap, left_on="gaia_source_id", right_on="source_id", how="left")
        for c in ("ps","pg","pq"): u[c] = pd.to_numeric(u.get(c), errors="coerce")
        u["tier"] = tiers(u); u["stratum"] = stratum(u.nn_arcsec.values); u["sep_lt1"] = u.gaia_sep.values < 1.0
        u[["stratum","gaia_sep","sep_lt1","gaia_source_id","ps","pg","pq","tier"]].to_parquet(OUT / f"matched_unique_{label}.parquet", index=False)
        for st, q in u.groupby("stratum"):
            rr = dict(kind=label, stratum=st); rr.update(tier_counts(q)); rows.append(rr)
        print(label, "matched unique", len(u), {k: int(v) for k, v in u.tier.value_counts().to_dict().items()}, flush=True)
    pd.DataFrame(rows).to_csv(OUT / "tiers_controls_by_stratum.csv", index=False)
    print("done03", flush=True)
