import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Shifted-position controls: re-match shifted Roman positions (own compute) to
# the same per-field dr4 cone tiles, joining the same read-only ap_class cache.
# Match method adapted from muse_bulgegaia4xp 03_match.py / muse_bulgeapclass
# 02_controls.py (credited there): propagate Gaia PM to the Roman field epoch,
# spherical KDTree nearest, tangent-plane sep, hit iff sep<2as.
import numpy as np, pandas as pd, pathlib, sys, json
sys.path.insert(0, "code/muse_gaiadr4eclipticapclass")
from aplib import OUT, XP, ECL, pick, stratum, group, tiers, load_apclass, sph, epoch_year
from scipy.spatial import cKDTree

def propagate(gaia, epoch_yr):
    dt = epoch_yr - gaia.ref_epoch.values.astype(float)
    ra_p = gaia.ra.values + (np.nan_to_num(gaia.pmra.values) * dt / 3.6e6) / np.cos(np.radians(gaia.dec.values))
    dec_p = gaia.dec.values + np.nan_to_num(gaia.pmdec.values) * dt / 3.6e6
    return ra_p, dec_p

def match_field(rra, rdec, gaia, epoch_yr, dra_as=0.0, ddec_as=0.0):
    ra_p, dec_p = propagate(gaia, epoch_yr)
    tree = cKDTree(sph(ra_p, dec_p))
    qra = rra + dra_as / 3600.0 / np.cos(np.radians(rdec))
    qdec = rdec + ddec_as / 3600.0
    dist, idx = tree.query(sph(qra, qdec), k=1)
    sep0 = dist * 206265.0
    gg = gaia.iloc[idx].reset_index(drop=True)
    gra, gdec = propagate(gg, epoch_yr)
    sep = np.hypot((gra - qra) * np.cos(np.radians(qdec)), gdec - qdec) * 3600.0
    sep = np.where(np.isfinite(sep), sep, sep0)
    hit = (sep0 < 5.0) & (sep < 2.0)
    return hit, sep, gg

def load_gaia_field(field):
    fmap = {"1083_orion": "dr4_1083_orion_irvar.csv", "1083_303": "dr4_1083_303stare.csv"}
    fn = ECL / "gaia" / fmap.get(field, f"dr4_{field}.csv")
    head = pd.read_csv(fn, nrows=0)
    need = ["source_id", "ra", "dec", "ref_epoch", "pmra", "pmdec"]
    extra = {c: "float64" for c in ["phot_g_mean_mag", "phot_bp_mean_mag", "phot_rp_mean_mag",
                                    "bp_rp", "parallax", "parallax_error", "ruwe"] if c in head.columns}
    g = pd.read_csv(fn, dtype={"source_id": str, **extra})
    g.columns = [c.lower() for c in g.columns]
    for c in need:
        if c not in g.columns:
            raise SystemExit(f"FATAL gaia tile {fn} lacks {c}: {list(g.columns)}")
    return g.drop_duplicates("source_id")

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    roman = pd.read_parquet(XP / "roman_bright_ecliptic.parquet")
    roman["field"] = pick(roman, ["field", "subfield"]).astype(str)
    meta = pd.read_csv(ECL / "roman_sample_meta.csv")
    epochs = {str(r.field): epoch_year(r.mjd_median) for r in meta.itertuples()}
    print("epochs", {k: round(v, 3) for k, v in list(epochs.items())[:3]}, "... n=", len(epochs), flush=True)
    ap = load_apclass()
    # ---- planted test (frozen): 20 synthetic rows, PM 10,-5, ref_epoch 2017.5
    p00 = roman[roman.field == "s1020_p00"].head(20).copy()
    ep = epochs["s1020_p00"]; dt = ep - 2017.5
    ra0 = pd.to_numeric(pick(p00, ["ra"]), errors="coerce").values
    dec0 = pd.to_numeric(pick(p00, ["dec"]), errors="coerce").values
    synth = pd.DataFrame(dict(
        source_id=[f"PLANT{i}" for i in range(20)],
        ra=ra0 - (10.0 * dt / 3.6e6) / np.cos(np.radians(dec0)),
        dec=dec0 - (-5.0 * dt / 3.6e6), ref_epoch=2017.5, pmra=10.0, pmdec=-5.0))
    hit0, sep0, _ = match_field(ra0, dec0, synth, ep, 0, 0)
    hit60, sep60, _ = match_field(ra0, dec0, synth, ep, 60, 0)
    planted = pd.DataFrame(dict(n=np.arange(20), ra=ra0, dec=dec0, sep_real=sep0,
                                recovered_lt1=hit0 & (sep0 < 1.0), sep_shift60=sep60,
                                recovered_shift60_lt1=hit60 & (sep60 < 1.0)))
    planted.to_csv(OUT / "planted_test.csv", index=False)
    print("PLANTED recovered<1as:", int(planted.recovered_lt1.sum()), "/20; shifted+60:",
          int(planted.recovered_shift60_lt1.sum()), "/20", flush=True)
    rows = []; field_notes = {}
    for label, (dra, ddec) in [("shift_ra60", (60, 0)), ("shift_dec_60", (0, -60))]:
        pieces = []
        for field, rsub in roman.groupby("field"):
            try:
                gaia = load_gaia_field(str(field))
            except Exception as e:
                field_notes[f"{label}:{field}"] = f"NOT_CHECKED tile load failed {e!r}"
                print("tile fail", field, repr(e)[:160], flush=True); continue
            rra = pd.to_numeric(pick(rsub, ["ra"]), errors="coerce").values
            rdec = pd.to_numeric(pick(rsub, ["dec"]), errors="coerce").values
            hit, sep, gg = match_field(rra, rdec, gaia, epochs[str(field)], dra, ddec)
            r = rsub.copy().reset_index(drop=True)
            r["field"] = str(field)
            r["gaia_sep"] = np.where(hit, sep, np.nan)
            r["gaia_source_id"] = np.where(hit, gg.source_id.values, "")
            for cc in ["phot_g_mean_mag", "phot_bp_mean_mag", "phot_rp_mean_mag", "bp_rp",
                       "parallax", "parallax_error", "pmra", "pmdec", "ref_epoch", "ruwe"]:
                if cc in gg.columns:
                    r[f"gaia_{cc}"] = np.where(hit, gg[cc].values, np.nan)
            r["nn_d"] = pd.to_numeric(pick(r, ["nn_d", "nn"]), errors="coerce")
            pieces.append(r[r.gaia_source_id.astype(str) != ""])
        u = pd.concat(pieces, ignore_index=True).drop_duplicates("gaia_source_id").copy()
        u["gaia_source_id"] = u["gaia_source_id"].astype(str)
        u = u.merge(ap[["source_id", "ps", "pg", "pq"]], left_on="gaia_source_id", right_on="source_id", how="left")
        for c in ("ps", "pg", "pq"):
            u[c] = pd.to_numeric(u[c], errors="coerce")
        u["tier"] = tiers(u); u["stratum"] = stratum(u.nn_d.values); u["group"] = group(u.field.values)
        u["sep_lt1"] = u.gaia_sep.values < 1.0
        u[["field", "group", "stratum", "gaia_sep", "sep_lt1", "gaia_source_id", "ps", "pg", "pq", "tier"]
          ].to_parquet(OUT / f"matched_unique_{label}.parquet", index=False)
        for (sf, st), q in u.groupby(["field", "stratum"]):
            q1 = q[q.sep_lt1]
            rows.append(dict(kind=label, field=sf, group=str(q.group.iloc[0]), stratum=st,
                             unique_matched=len(q), unique_sep_lt1=len(q1),
                             apclass_present=int(q.pq.notna().sum()), apclass_present_sep_lt1=int(q1.pq.notna().sum()),
                             HIGH_QSO=int((q1.tier == "HIGH-QSO").sum()), HIGH_GALAXY=int((q1.tier == "HIGH-GALAXY").sum()),
                             MID_QSO=int((q1.tier == "MID-QSO").sum()), MID_GALAXY=int((q1.tier == "MID-GALAXY").sum()),
                             HIGH_STAR=int((q1.ps >= 0.9).sum()), AMBIG_DOUBLE=int((q1.tier == "AMBIG-DOUBLE").sum()),
                             HIGH_QSO_all=int((q.tier == "HIGH-QSO").sum()), HIGH_GALAXY_all=int((q.tier == "HIGH-GALAXY").sum())))
        print(label, "matched unique", len(u), {k: int(v) for k, v in u.tier.value_counts().to_dict().items()}, flush=True)
    pd.DataFrame(rows).to_csv(OUT / "tiers_controls_by_field_stratum.csv", index=False)
    json.dump(field_notes, open(OUT / "controls_field_notes.json", "w"), indent=1)
    print("done02", flush=True)
