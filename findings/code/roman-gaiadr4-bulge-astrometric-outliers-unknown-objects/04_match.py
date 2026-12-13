import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
RA0, DEC0 = 267.0, -29.2
COSD = np.cos(np.radians(DEC0))
ROMAN_EPOCH = 2026.76
def xy(ra, dec):
    return np.c_[ (np.asarray(ra, float) - RA0) * COSD * 3600.0, (np.asarray(dec, float) - DEC0) * 3600.0 ]
def load_gaia():
    frames = []
    for p in sorted(glob.glob("work/muse_gaiadr4bulgepm/gaia/cone_*.csv")):
        sub = p.rsplit("_", 1)[-1][:-4]
        d = pd.read_csv(p, dtype={"source_id": np.int64}); d["subset"] = sub
        frames.append(d)
    if not frames: raise SystemExit("no cone caches")
    G = pd.concat(frames, ignore_index=True)
    flags = G.groupby("source_id")["subset"].apply(lambda s: ",".join(sorted(set(s)))).rename("subsets")
    Gfull = G.drop_duplicates("source_id").set_index("source_id").join(flags).reset_index()
    return Gfull
def footprint_mask(ra, dec):
    g = np.load("work/bulge2/footprint_grid.npz")
    gra, gdec = g["ra"], g["dec"]
    union = np.zeros_like(g["F146_E1"], dtype=bool)
    for k in g.files:
        if k not in ("ra", "dec"): union |= (g[k] > 0)
    ira = np.clip(np.rint((np.asarray(ra) - gra[0]) / (gra[1] - gra[0])).astype(int), 0, len(gra) - 1)
    idec = np.clip(np.rint((np.asarray(dec) - gdec[0]) / (gdec[1] - gdec[0])).astype(int), 0, len(gdec) - 1)
    return union[idec, ira], float(union.mean() * (gra.max()-gra.min()) * (gdec.max()-gdec.min()) * COSD)
def propagate(G):
    ref = G.ref_epoch.values.astype(float)
    nbad = int((~np.isfinite(ref)).sum()); ref = np.where(np.isfinite(ref), ref, 2017.5)
    dt = ROMAN_EPOCH - ref
    pmra = G.pmra.values.astype(float); pmdec = G.pmdec.values.astype(float)
    haspm = np.isfinite(pmra) & np.isfinite(pmdec)
    ra_p = G.ra.values.astype(float).copy(); dec_p = G.dec.values.astype(float).copy()
    cosd = np.cos(np.radians(G.dec.values.astype(float)))
    ra_p[haspm] += (pmra[haspm] * dt[haspm]) / (3.6e6 * cosd[haspm])
    dec_p[haspm] += (pmdec[haspm] * dt[haspm]) / 3.6e6
    return ra_p, dec_p, haspm, nbad
def match_all(Gxy, Rxy, label):
    # Forward nearest Roman for every Gaia source; both-ways check evaluated
    # only for forward candidates within 3 arcsec (identical PRIMARY result,
    # avoids querying all Roman sources against the Gaia tree).
    rt = cKDTree(Rxy); gt = cKDTree(Gxy)
    df_, jf = rt.query(Gxy, k=1)
    mutual = np.zeros(len(Gxy), bool)
    cand = np.nonzero(df_ <= 3.0)[0]
    if len(cand):
        _, jr = gt.query(Rxy[jf[cand]], k=1)
        mutual[cand] = (jr == cand)
    print(f"{label}: forward<=1arcsec={int((df_<=1).sum())} mutual<=1={int(((df_<=1)&mutual).sum())} forward<=3={int((df_<=3).sum())} cand={len(cand)}", flush=True)
    return df_, jf, mutual

def main():
    G = load_gaia()
    print(f"gaia union rows={len(G)} subsets: " + str(G.subsets.value_counts().to_dict()), flush=True)
    infeet, area_union = footprint_mask(G.ra.values, G.dec.values)
    G["in_footprint"] = infeet
    print(f"in_footprint_grid_union={int(infeet.sum())} union_area_deg2~{area_union:.2f}", flush=True)
    ra_p, dec_p, haspm, nbad = propagate(G)
    G["ra_prop"], G["dec_prop"], G["has_pm"] = ra_p, dec_p, haspm
    G["pmtot"] = np.hypot(G.pmra.values, G.pmdec.values)
    G["r_search"] = np.where(haspm, np.clip(1.0 + np.nan_to_num(G.pmtot.values) * 8e-5, 1.0, 3.0), 1.0)
    R = pd.read_parquet("work/muse_gaiadr4bulgepm/tables/roman_tiles_sample.parquet")
    print(f"roman rows={len(R)}", flush=True)
    Rxy = xy(R.ra.values, R.dec.values)
    results = {}
    # MAIN match on propagated (PM) / catalogue (no-PM) positions: Gxy uses ra_prop for haspm else ra
    qra = np.where(haspm, ra_p, G.ra.values); qdec = np.where(haspm, dec_p, G.dec.values)
    Gxy = xy(qra, qdec)
    df_, jf, mutual = match_all(Gxy, Rxy, "MAIN")
    G["d_near_arcsec"] = df_; G["roman_idx"] = np.where(jf < len(R), jf, -1); G["mutual"] = mutual
    # catalogue-position distance for PM sources (diagnostic)
    rt = cKDTree(Rxy); dc_, _ = rt.query(xy(G.ra.values, G.dec.values), k=1)
    G["d_cat_arcsec"] = dc_
    primary = mutual & (df_ <= 1.0)
    extended = mutual & (df_ > 1.0) & (df_ <= G.r_search.values) & haspm
    G["tier_match"] = np.where(primary, "PRIMARY", np.where(extended, "EXTENDED_EPOCH", "NONE"))
    # shifted controls: shift ROMAN positions, identical mutual matching on same Gxy
    ctrl = {}
    for name, dra, ddec in [("RA+60", 60/COSD, 0), ("RA-60", -60/COSD, 0), ("Dec+60", 0, 60), ("Dec-60", 0, -60)]:
        Rs = Rxy + np.array([dra, ddec], float)
        d2, j2, m2 = match_all(Gxy, Rs, f"CTRL {name}")
        pm2 = m2 & (d2 <= 1.0)
        ctrl[name] = {}
        for sub in ("Q1", "Q2", "Q3"):
            sel = G.subsets.str.contains(sub).values
            ctrl[name][sub] = int((pm2 & sel).sum())
        ctrl[name]["ALL"] = int(pm2.sum())
        print(f"CTRL {name}: {ctrl[name]}", flush=True)
    # attach roman fields for primary/extended
    for c in ["ra","dec","ref_F213","ref_F184","ref_F062","ref_F146","ref_F087","nn_d","crowd05","tile"]:
        G[f"roman_{c}" if c not in ("nn_d","crowd05") else c] = np.where(G.roman_idx.values >= 0, R[c].values[np.clip(G.roman_idx.values, 0, len(R)-1)], np.nan)
    # flux plausibility offset from PRIMARY matches
    mprim = (G.tier_match.values == "PRIMARY") & np.isfinite(G.phot_g_mean_mag.values) & np.isfinite(G.roman_ref_F213.values)
    offset0 = float(np.nanmedian(G.phot_g_mean_mag.values[mprim] - G.roman_ref_F213.values[mprim])) if mprim.sum() else np.nan
    df_all = G.phot_g_mean_mag.values - G.roman_ref_F213.values - offset0
    G["flux_delta"] = df_all; G["flux_plausible"] = np.abs(df_all) <= 2.5
    G["n_roman_filters"] = sum(np.isfinite(G[f"roman_ref_{f}"].values).astype(int) for f in ["F213","F184","F062","F146","F087"])
    # PM S/N, parallax tiers
    with np.errstate(all="ignore"):
        G["pm_snr"] = np.sqrt((G.pmra/G.pmra_error)**2 + (G.pmdec/G.pmdec_error)**2)
        G["plx_snr"] = G.parallax/G.parallax_error
    for c in ["pmra_error","pmdec_error","parallax_error"]:
        G[c] = G[c].values.astype(float)
    badpm = ~(np.isfinite(G.pmra_error.values) & np.isfinite(G.pmdec_error.values) & (G.pmra_error.values > 0) & (G.pmdec_error.values > 0))
    G.loc[badpm, "pm_snr"] = np.nan
    G["plx_tier"] = np.where(G.plx_snr.values >= 5, ">=5", np.where(G.plx_snr.values >= 3, "3-5", np.where(np.isfinite(G.plx_snr.values), "<3", "missing")))
    G["crowd_ok"] = G.nn_d.values >= 0.4
    summary = {"n_gaia_union": int(len(G)), "n_in_footprint": int(G.in_footprint.sum()),
               "union_area_deg2_approx": area_union, "ref_epoch_missing_filled_2017p5": int(nbad),
               "flux_offset_G_minus_F213_median_primary": offset0,
               "controls_primary_mutual_le1": ctrl, "n_roman": int(len(R))}
    for sub in ("Q1", "Q2", "Q3"):
        sel = G.subsets.str.contains(sub).values
        summary[f"real_primary_{sub}"] = int((primary & sel).sum())
        summary[f"n_{sub}"] = int(sel.sum()); summary[f"n_{sub}_infoot"] = int((sel & infeet).sum())
    summary["real_primary_ALL"] = int(primary.sum())
    G.to_parquet("work/muse_gaiadr4bulgepm/tables/gaia_matched.parquet", index=False)
    G.to_csv("work/muse_gaiadr4bulgepm/tables/gaia_matched.csv", index=False)
    json.dump(summary, open("work/muse_gaiadr4bulgepm/tables/match_summary.json", "w"), indent=1, default=str)
    print(json.dumps(summary, indent=1, default=str), flush=True)
    print("MATCH DONE", flush=True)
if __name__ == "__main__":
    main()
