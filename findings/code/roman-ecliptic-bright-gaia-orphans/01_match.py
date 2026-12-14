import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd, pyarrow.parquet as pq
from scipy.spatial import cKDTree
from astropy.time import Time

SRC = "work/muse_gaiadr4ecliptic"
OUT = "work/muse_eclipticorphan"
ECLPM = "work/muse_eclipticpm"
os.makedirs(OUT, exist_ok=True)
log = open(f"{OUT}/match_log.txt", "w")
def logmsg(s):
    print(s, flush=True); log.write(str(s) + "\n"); log.flush()

def tan_xy(ra, dec, ra0, dec0):
    dra = (np.asarray(ra, float) - ra0 + 180.0) % 360.0 - 180.0
    return dra * np.cos(np.radians(dec0)) * 3600.0, (np.asarray(dec, float) - dec0) * 3600.0

def propagate_ra_dec(G, epoch_year):
    ra = G["ra"].values.astype(float); dec = G["dec"].values.astype(float)
    ref = G["ref_epoch"].values.astype(float) if "ref_epoch" in G else np.full(len(G), 2016.0)
    dt = epoch_year - ref
    pmra = G["pmra"].values.astype(float) if "pmra" in G else np.zeros(len(G))
    pmdec = G["pmdec"].values.astype(float) if "pmdec" in G else np.zeros(len(G))
    pmra = np.where(np.isfinite(pmra), pmra, 0.0); pmdec = np.where(np.isfinite(pmdec), pmdec, 0.0)
    dt = np.where(np.isfinite(dt), dt, 0.0)
    ra2 = ra + (pmra * dt / 3.6e6) / np.cos(np.radians(dec))
    dec2 = dec + pmdec * dt / 3.6e6
    haspm = np.isfinite(G["pmra"].values.astype(float)) & np.isfinite(G["pmdec"].values.astype(float)) if "pmra" in G else np.zeros(len(G), bool)
    return ra2, dec2, haspm

def nearest(xy_q, xy_t):
    if len(xy_t) == 0:
        return np.full(len(xy_q), np.inf), np.full(len(xy_q), -1, int)
    tr = cKDTree(xy_t)
    d, i = tr.query(xy_q, k=1, workers=1)
    return d, i

# ---- units canary (frozen) ----
x, y = tan_xy([10.0, 10.0 + 1/3600/np.cos(np.radians(30.0))], [30.0, 30.0], 10.0, 30.0)
assert abs(x[1] - 1.0) < 1e-6 and abs(y[1]) < 1e-9, (x, y)
fake = pd.DataFrame(dict(ra=[10.0], dec=[30.0], ref_epoch=[2017.5], pmra=[3600.0], pmdec=[0.0]))
fra, fdec, _ = propagate_ra_dec(fake, 2018.5)
fx, fy = tan_xy(fra, fdec, 10.0, 30.0)
logmsg(f"CANARY tangent 1as pair OK; PM canary fx={fx[0]:.3f}as for 3600mas/yr x 1yr (expect 3.6)")
assert abs(fx[0] - 3.6) < 1e-6, fx

meta = pd.read_csv(f"{SRC}/roman_sample_meta.csv")
GFIELD = {"1083_orion": "1083_orion_irvar", "1083_303": "1083_303stare"}

# tracklets (gaiadr4sso) + movers candidates_final, propagated per subfield epoch in-loop
track = pd.read_csv("work/muse_gaiadr4sso/tracklets.csv")
cand = pd.read_csv("work/movers/candidates/candidates_final.csv")
cand = cand[cand.sid.str.startswith(("1020", "1083"))].copy()
cand["mjd"] = Time(pd.to_datetime(cand.utc_mid, utc=True).values).mjd
logmsg(f"tracklets={len(track)} movers_candidates_1020_1083={len(cand)}")

pm04 = pq.read_table(f"{ECLPM}/pm_p04.parquet").to_pandas()
logmsg(f"eclipticpm pm_p04 clusters={len(pm04)} cols={list(pm04.columns)}")

SHIFTS = [("dec_p30", 0.0, 30.0), ("dec_m30", 0.0, -30.0), ("ra_p30", 30.0, 0.0), ("ra_m30", -30.0, 0.0)]
all_parents = []
stats_rows = []
shift_rows = []
planted_rows = []
rng = np.random.default_rng(20261213)

for _, m in meta.iterrows():
    field = str(m.field); prog = int(m.prog)
    ra0, dec0 = float(m.ra0), float(m.dec0)
    epoch_year = float(Time(float(m.mjd_median), format="mjd").decimalyear)
    epoch_mjd = float(m.mjd_median)
    R = pq.read_table(f"{SRC}/roman/sample_{field}.parquet").to_pandas()
    rx, ry = tan_xy(R.ra.values, R.dec.values, ra0, dec0)
    d2, _ = cKDTree(np.c_[rx, ry]).query(np.c_[rx, ry], k=2, workers=1)
    nn = d2[:, 1]
    ext_ok = R.ext_best.values <= 0.5
    bright = ext_ok & np.isfinite(R.best_ab.values) & (R.best_ab.values <= 20.0)
    faint = ext_ok & np.isfinite(R.best_ab.values) & (R.best_ab.values > 20.0) & (R.best_ab.values <= 21.5)
    keep = bright | faint
    P = R.loc[keep].copy().reset_index(drop=True)
    px, py = rx[keep], ry[keep]
    P["nn_arcsec"] = nn[keep]
    P["stratum"] = np.where(P.best_ab.values <= 18.0, "S1", np.where(P.best_ab.values <= 19.0, "S2",
                  np.where(P.best_ab.values <= 19.5, "S3", np.where(P.best_ab.values <= 20.0, "S4", "FAINT"))))
    xy = np.c_[px, py]

    sets = {}
    for short in ("dr4", "dr3"):
        f = f"{SRC}/gaia/{short}_{GFIELD.get(field, field)}.csv"
        G = pd.read_csv(f).drop_duplicates("source_id").reset_index(drop=True)
        pra, pdec, haspm = propagate_ra_dec(G, epoch_year)
        gpx, gpy = tan_xy(pra, pdec, ra0, dec0)
        gcx, gcy = tan_xy(G.ra.values, G.dec.values, ra0, dec0)
        sets[short] = dict(G=G, prop=np.c_[gpx, gpy], cat=np.c_[gcx, gcy], haspm=haspm,
                           prop_ra=pra, prop_dec=pdec)
        logmsg(f"{field} {short}: gaia_dedup={len(G)} epoch_year={epoch_year:.4f}")

    out = {}
    for short in ("dr4", "dr3"):
        dprop, iprop = nearest(xy, sets[short]["prop"])
        dcat, icat = nearest(xy, sets[short]["cat"])
        out[f"d_{short}_prop"] = dprop; out[f"i_{short}_prop"] = iprop
        out[f"d_{short}_cat"] = dcat; out[f"i_{short}_cat"] = icat
    P = pd.concat([P.reset_index(drop=True), pd.DataFrame(out)], axis=1)
    P["d_prop_min"] = np.minimum(P.d_dr4_prop.values, P.d_dr3_prop.values)
    P["d_cat_min"] = np.minimum(P.d_dr4_cat.values, P.d_dr3_cat.values)
    P["orphan_primary"] = (P.d_dr4_prop.values > 1.0) & (P.d_dr3_prop.values > 1.0)
    P["orphan_05"] = (P.d_dr4_prop.values > 0.5) & (P.d_dr3_prop.values > 0.5)
    P["orphan_20"] = (P.d_dr4_prop.values > 2.0) & (P.d_dr3_prop.values > 2.0)
    P["pm_suspect"] = (P.d_cat_min.values <= 1.0) & (P.d_prop_min.values > 1.0)
    P["near_gaia"] = (P.d_prop_min.values > 1.0) & (P.d_prop_min.values <= 2.0)
    # 2-param near: nearest catalogue neighbour (either release) <=2" lacks PM
    near2p = np.zeros(len(P), bool)
    for short in ("dr4", "dr3"):
        idx = P[f"i_{short}_cat"].values
        has = sets[short]["haspm"][np.clip(idx, 0, None)]
        near2p |= (P[f"d_{short}_cat"].values <= 2.0) & (~has) & (idx >= 0)
    P["twoparam_near"] = near2p
    # nearest gaia ids / G mags (propagated nearest)
    for short in ("dr4", "dr3"):
        idx = P[f"i_{short}_prop"].values
        G = sets[short]["G"]
        P[f"nearest_{short}_id"] = np.where(idx >= 0, G.source_id.values[np.clip(idx, 0, None)], np.nan)
        P[f"nearest_{short}_g"] = np.where(idx >= 0, G.phot_g_mean_mag.values[np.clip(idx, 0, None)] if "phot_g_mean_mag" in G else np.nan, np.nan)

    # shifted controls: orphan rate with parent xy shifted (Gaia sets fixed)
    for sname, sx, sy in SHIFTS:
        q = np.c_[px + sx, py + sy]
        d4, _ = nearest(q, sets["dr4"]["prop"]); d3, _ = nearest(q, sets["dr3"]["prop"])
        orph = (d4 > 1.0) & (d3 > 1.0)
        for strat in ["S1", "S2", "S3", "S4", "FAINT"]:
            msk = P.stratum.values == strat
            if msk.sum():
                shift_rows.append(dict(field=field, prog=prog, shift=sname, stratum=strat,
                                       n=int(msk.sum()), n_orphan_shift=int(orph[msk].sum())))
    # planted test: synthetic parents at DR4 propagated positions (15 per subfield)
    G4 = sets["dr4"]; nplant = min(15, len(G4["G"]))
    src_idx = rng.choice(len(G4["G"]), size=nplant, replace=False)
    qxy = G4["prop"][src_idx]
    d4p, _ = nearest(qxy, sets["dr4"]["prop"]); d3p, _ = nearest(qxy, sets["dr3"]["prop"])
    rec = int(((d4p <= 1.0) | (d3p <= 1.0)).sum())
    d4s, _ = nearest(qxy + np.array([0.0, 30.0]), sets["dr4"]["prop"])
    d3s, _ = nearest(qxy + np.array([0.0, 30.0]), sets["dr3"]["prop"])
    orph_s = int(((d4s > 1.0) & (d3s > 1.0)).sum())
    planted_rows.append(dict(field=field, planted=nplant, recovered_nonorphan=rec, shifted30_orphan=orph_s))
    logmsg(f"{field}: parents={len(P)} orphan_primary_allstrata={int(P.orphan_primary.sum())} planted_recovered={rec}/{nplant} shifted_planted_orphan={orph_s}")

    # tracklet + candidates_final propagated to subfield epoch
    def min_sep_track(df_ra, df_dec, df_mjd, df_rE, df_rN):
        if len(df_ra) == 0:
            return np.full(len(P), np.inf)
        dth = (epoch_mjd - np.asarray(df_mjd, float)) * 24.0
        tra = np.asarray(df_ra, float) + (np.asarray(df_rE, float) * dth / 3600.0) / np.cos(np.radians(np.asarray(df_dec, float)))
        tdec = np.asarray(df_dec, float) + np.asarray(df_rN, float) * dth / 3600.0
        tx, ty = tan_xy(tra, tdec, ra0, dec0)
        # keep tracklets within 2 deg of field centre for speed (others cannot be within 2")
        keep_t = (np.abs(tx) < 7200) & (np.abs(ty) < 7200)
        if keep_t.sum() == 0:
            return np.full(len(P), np.inf)
        d, _ = nearest(xy, np.c_[tx[keep_t], ty[keep_t]])
        return d
    tsub = track[track.prog == prog]
    P["tracklet_sep"] = min_sep_track(tsub.ra_deg.values, tsub.dec_deg.values, tsub.mjd_utc.values,
                                     tsub.rateE_as_h.values, tsub.rateN_as_h.values)
    P["candfin_sep"] = min_sep_track(cand.ra.values, cand.dec.values, cand.mjd.values,
                                    cand.rateE.values, cand.rateN.values)
    P["mover_excluded"] = (P.tracklet_sep.values <= 2.0) | (P.candfin_sep.values <= 2.0)

    # Roman PM (p04 only)
    P["romanpm_status"] = "NO-REPEAT-FIELD"
    P["romanpm_mu"] = np.nan; P["romanpm_S"] = np.nan
    P["romanpm_dr3cat_sep"] = np.nan; P["romanpm_dr4cat_sep"] = np.nan
    P["romanpm_cluster_id"] = np.nan
    if field == "s1020_p04":
        qx, qy = tan_xy(pm04.ra.values, pm04.dec.values, ra0, dec0)
        dp, ip = nearest(xy, np.c_[qx, qy])
        hit = dp <= 1.0
        P["romanpm_status"] = np.where(hit, "MAPPED", "NO-ROMAN-PM")
        ids = np.full(len(P), np.nan); ids[hit] = pm04.id.values[ip[hit]]
        P["romanpm_cluster_id"] = ids
        mu = np.full(len(P), np.nan); mu[hit] = pm04.mu.values[ip[hit]]; P["romanpm_mu"] = mu
        SS = np.full(len(P), np.nan); SS[hit] = pm04.S.values[ip[hit]]; P["romanpm_S"] = SS
        # back-propagate mapped parents to Gaia epochs, search catalogue positions
        for tier, refyr, col in (("dr3", 2016.0, "romanpm_dr3cat_sep"), ("dr4", 2017.5, "romanpm_dr4cat_sep")):
            dt = epoch_year - refyr
            bx = px.copy(); by = py.copy()
            pmE = np.zeros(len(P)); pmN = np.zeros(len(P))
            pmE[hit] = pm04.pmE.values[ip[hit]]; pmN[hit] = pm04.pmN.values[ip[hit]]
            bx = px - pmE * dt / 1000.0; by = py - pmN * dt / 1000.0
            dd, _ = nearest(np.c_[bx[hit], by[hit]], sets[tier]["cat"])
            arr = np.full(len(P), np.nan); arr[hit] = dd; P[col] = arr
        logmsg(f"s1020_p04 romanpm mapped={int(hit.sum())}/{len(P)}")

    P["field"] = field; P["prog_field"] = prog
    for strat in ["S1", "S2", "S3", "S4", "FAINT"]:
        msk = P.stratum.values == strat
        if msk.sum():
            stats_rows.append(dict(field=field, prog=prog, stratum=strat, n=int(msk.sum()),
                                   n_orphan1=int(P.orphan_primary.values[msk].sum()),
                                   n_orphan05=int(P.orphan_05.values[msk].sum()),
                                   n_orphan20=int(P.orphan_20.values[msk].sum()),
                                   n_match03=int((P.d_prop_min.values[msk] <= 0.3).sum()),
                                   n_mover_excl=int(P.mover_excluded.values[msk].sum())))
    all_parents.append(P)

A = pd.concat(all_parents, ignore_index=True)
keepcols = [c for c in A.columns if c not in ()]
A.to_parquet(f"{OUT}/parents_match.parquet", index=False)
pd.DataFrame(stats_rows).to_csv(f"{OUT}/match_stats_by_stratum.csv", index=False)
pd.DataFrame(shift_rows).to_csv(f"{OUT}/shifted_rates.csv", index=False)
pd.DataFrame(planted_rows).to_csv(f"{OUT}/planted_test.csv", index=False)
S = pd.DataFrame(stats_rows)
logmsg(f"DONE parents={len(A)} orphans_primary={int(A.orphan_primary.sum())} "
       f"bright_orphans={int((A.orphan_primary & (A.stratum!='FAINT')).sum())}")
print(S.groupby("stratum")[["n", "n_orphan1", "n_orphan20", "n_match03", "n_mover_excl"]].sum().to_string())
print(pd.DataFrame(planted_rows).to_string())
