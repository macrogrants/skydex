"""Builds the input tables of this folder from the project's local copies of the data. It is here to show how each table was made; it cannot be
run without those copies (Gaia DR4 epoch parts, a white-dwarf sample table, cached ZTF light curves, the ZTF light curves of the star and its comparison
stars). Everything else in this folder reads only the CSV files it writes.

Run from the project root:
  PYTHONPATH=. uv run --with pandas --with pyarrow --with numpy --with astropy --with duckdb python <this file> OUT_DIR
Writes into OUT_DIR:
  gaia_dr4_epoch.csv            transits of the star, read with wdsweep.dr4io.load(data/dr4/epoch_B, flags_dir=data/dr4/epoch_B/flags)
  gaia_dr4_source.csv           the star's Gaia DR4 source-table row (values from a TAP query of gaiadr4.gaia_source made on 2026-12-10)
  gaia_controls_hot.csv         visit-level summary of the star and of hot white dwarfs of similar G (Gaia DR4 epoch photometry)
  ztf_target_exposures.csv      ZTF g and r, one row per exposure: the star against the comparison stars of the same field and CCD quadrant
  ztf_comp_summary.csv          one row per comparison star and band (plus one row for the star), with the step it shows between the two windows used for the star
  ztf_hot_population.csv        step between the same two windows for ZTF light curves of hot white dwarfs in other fields
"""
import json
import sys
import numpy as np
import pandas as pd

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
TID = 2274129833990167680
RA0, DEC0 = 319.219453, 73.844526
ZRAW = "data/dr4_verify/wdj2116/ztf/raw"          # SNAD copies of the ZTF light curves (target and comparison stars)


def yr_mjd(m):
    return 2000.0 + (np.asarray(m) - 51544.5) / 365.25


# ------------------------------------------------------------------------------------------------------------------ Gaia epoch table
def gaia_epoch():
    from wdsweep import dr4io
    d = dr4io.load("data/dr4/epoch_B", ids=[TID], flags_dir="data/dr4/epoch_B/flags")
    d = d[["source_id", "transit_id", "t", "bp_foe", "bp", "rp_foe", "rp", "fov", "g_n_obs", "qmask", "phot_reject"]]
    # dr4io blanks the G values of rejected transits; the archive's own G values are kept here so that the rule can be seen
    raw = dr4io.read_raw("data/dr4/epoch_B", ids=[TID]).to_pandas().drop_duplicates("transit_id").set_index("transit_id")
    r = raw.loc[d.transit_id]
    d = d.assign(g_mag=r.g_mag.to_numpy(), g_flux=r.g_flux.to_numpy(), g_flux_over_error=r.g_flux_over_error.to_numpy())
    d = d.rename(columns={"t": "time_tcb_d", "bp": "bp_mag", "bp_foe": "bp_flux_over_error", "rp": "rp_mag", "rp_foe": "rp_flux_over_error"})
    d["decimal_year"] = 2010.0 + d.time_tcb_d / 365.25
    d["g_ok"] = (~d.phot_reject).astype(int)
    d = d[["source_id", "transit_id", "time_tcb_d", "decimal_year", "g_mag", "g_flux", "g_flux_over_error", "bp_mag", "bp_flux_over_error",
           "rp_mag", "rp_flux_over_error", "g_n_obs", "qmask", "fov", "g_ok"]]
    d.to_csv(f"{OUT}/gaia_dr4_epoch.csv", index=False, float_format="%.10g")
    print("gaia epoch", len(d), "rows,", int(d.g_ok.sum()), "usable")


def gaia_source():
    txt = open("data/dr4_verify/wdj2116/other/gaia_dr4_output.txt").read().splitlines()[1:]
    row = {}
    for ln in txt:
        k, v = ln.split(None, 1)
        row[k] = v.strip()
    # the Gaia DR3 variability flag of the same star (DR3 gaia_source, from the project's context table of the star)
    row["dr3_phot_variable_flag"] = pd.read_csv("data/dr4_verify/wdj2116/context.csv").vari3_phot_variable_flag.iloc[0]
    pd.DataFrame([row]).to_csv(f"{OUT}/gaia_dr4_source.csv", index=False)


# ------------------------------------------------------------------------------------------------------------------ Gaia controls
def gaia_controls():
    import duckdb
    s = pd.read_parquet("data/dr4/sample_B.parquet").dropna(subset=["source_id"])
    s["source_id"] = s.source_id.astype("int64")
    s = s.assign(G=s.phot_g_mean_mag, BR=s.bp_rp)
    hot = s[(s.BR <= -0.3) & s.G.between(13.5, 16.5)]
    ids = sorted(set(hot.source_id) | {TID})
    c = duckdb.connect()
    c.register("ids", pd.DataFrame({"sid": ids}))
    d = c.sql("""select source_id, transit_id, g_obs_time as t, g_mag, g_flux, g_n_obs, transit_proc_flags, phot_ccd_proc_flags
                 from 'data/dr4/epoch_B/part-*.parquet' where source_id in (select sid from ids)""").df()
    pf = np.vstack(d.phot_ccd_proc_flags.values)
    d["ok"] = (np.isfinite(d.t) & np.isfinite(d.g_mag) & (d.g_flux > 0) & (d.g_n_obs >= 3) & ((d.transit_proc_flags & 0xF800) == 0)
               & ~(((pf[:, 1:10] >> 4) & 1).any(1)))
    d = d[d.ok].drop_duplicates(["source_id", "transit_id"]).sort_values(["source_id", "t"])
    d["yr"] = 2010 + d.t / 365.25
    d["visit"] = d.groupby("source_id").t.transform(lambda x: (x.diff() > 0.5).cumsum())
    V = d.groupby(["source_id", "visit"]).agg(yr=("yr", "mean"), g=("g_mag", "mean")).reset_index()
    rows = []
    for sid, x in V.groupby("source_id"):
        P = x.g[(x.yr >= 2015.55) & (x.yr < 2017.95)].values
        A = x.g[(x.yr >= 2018.0) & (x.yr < 2018.4)].values
        B = x.g[(x.yr >= 2018.55) & (x.yr < 2018.9)].values
        if len(P) < 8 or len(A) < 2 or len(B) < 2:
            continue
        rows.append(dict(source_id=sid, nP=len(P), nA=len(A), nB=len(B), sd_pre=P.std(ddof=1), AP=A.mean() - P.mean(), BP=B.mean() - P.mean(),
                         BA=B.mean() - A.mean()))
    R = pd.DataFrame(rows).merge(s[["source_id", "G", "BR"]], on="source_id")
    R.to_csv(f"{OUT}/gaia_controls_hot.csv", index=False, float_format="%.6g")
    print("controls", len(R), "stars (incl. target)")


# ------------------------------------------------------------------------------------------------------------------ ZTF
def ztf_tables():
    from astropy.coordinates import SkyCoord, EarthLocation, AltAz
    from astropy.time import Time
    import astropy.units as u
    T = json.load(open(f"{ZRAW}/snad_t.json"))
    C = json.load(open(f"{ZRAW}/snad_comp.json"))
    rows = []
    for oid, v in T.items():
        d = pd.DataFrame(v["lc"]); d["band"] = v["meta"]["filter"][1]; d["obj"] = "T"; rows.append(d)
    for sid, objs in C.items():
        for oid, v in (objs or {}).items():
            m = v["meta"]
            if m["fieldid"] != 867 or m["rcid"] != 9:
                continue
            d = pd.DataFrame(v["lc"]); d["band"] = m["filter"][1]; d["obj"] = sid; rows.append(d)
    D = pd.concat(rows, ignore_index=True)
    med = D.groupby(["obj", "band"]).mag.median().unstack()
    col = (med["g"] - med["r"]).rename("gr")
    D = D.join(col, on="obj")
    D["mc"] = D.mag + D.clrcoeff * D.gr                      # colour term with each object's own g-r
    loc = EarthLocation(lat=33.3564 * u.deg, lon=-116.8650 * u.deg, height=1712 * u.m)
    tc = SkyCoord(RA0 * u.deg, DEC0 * u.deg)
    ex, cs = [], []
    WA, WB = (2018.20, 2018.45), (2018.55, 2018.90)

    def amfit(y, X, yrs):
        ok = np.isfinite(y) & ~((yrs > 2018.45) & (yrs < 2018.95))
        h = np.floor((yrs[ok] - 2018.0) * 2).astype(int)
        Zm = pd.get_dummies(h).astype(float).values
        A = np.hstack([Zm, (X[ok] - 1.5)[:, None]])
        cf, *_ = np.linalg.lstsq(A, y[ok], rcond=None)
        return cf[-1]

    for band in "gr":
        B = D[D.band == band].sort_values("mjd").copy()
        B["exp"] = (B.mjd.diff() > 0.003).cumsum()
        dup = B.groupby(["exp", "obj"]).size()
        B = B[~B.exp.isin(set(dup[dup > 1].index.get_level_values(0)))]
        texp = set(B[B.obj == "T"].exp)
        cm = B[B.obj != "T"].groupby("obj").agg(m=("mc", "median"), n=("exp", lambda e: len(set(e) & texp)))
        comps = cm[(cm.m.between(13.8, 16.1)) & (cm.n >= 0.7 * len(texp))].index
        B = B[(B.obj == "T") | B.obj.isin(comps)]
        B["off"] = B.mc - B.groupby("obj").mc.transform("median")
        P = B.pivot_table(index="exp", columns="obj", values="off", aggfunc="first")
        P["mjd"] = B.groupby("exp").mjd.mean().reindex(P.index)
        P = P[P["T"].notna()]
        cc = [c for c in P.columns if c not in ("T", "mjd")]
        P = P[P[cc].notna().sum(axis=1) >= 10]
        ens = P[cc].median(axis=1)
        P["dT"] = P["T"] - ens
        P["yr"] = yr_mjd(P.mjd)
        P["X"] = tc.transform_to(AltAz(obstime=Time(P.mjd.values, format="mjd"), location=loc)).secz.value
        P["night"] = np.floor(P.mjd - 0.5).astype(int)
        ex.append(P[["mjd", "night", "X", "T", "dT"]].assign(band=band, ens=ens))
        LO = pd.DataFrame({c: P[c] - P[[k for k in cc if k != c]].median(axis=1) for c in cc})

        def step(s, am):
            x = pd.DataFrame({"v": s.values, "night": P.night.values, "yr": P.yr.values, "X": P.X.values}).dropna()
            n = x.groupby("night").agg(v=("v", "mean"), yr=("yr", "mean"))
            a = n.v[(n.yr >= WA[0]) & (n.yr < WA[1])]; b = n.v[(n.yr >= WB[0]) & (n.yr < WB[1])]
            return (b.mean() - a.mean()) if len(a) >= 2 and len(b) >= 2 else np.nan

        cs.append(dict(band=band, gaia_dr3_source_id=TID, gr=col["T"], median_mag=float(B[B.obj == "T"].mc.median()), n_exposures=len(P),
                       is_target=1))
        for c in cc:
            k = amfit(LO[c].values, P.X.values, P.yr.values)
            cs.append(dict(band=band, gaia_dr3_source_id=int(c), gr=col[c], median_mag=cm.m[c], n_exposures=int(LO[c].notna().sum()),
                           is_target=0, airmass_slope=k, step_no_airmass=step(LO[c], None), step_airmass_corrected=step(LO[c] - k * (P.X - 1.5), None)))
    E = pd.concat(ex, ignore_index=True)
    E.insert(0, "band", E.pop("band"))
    E.to_csv(f"{OUT}/ztf_target_exposures.csv", index=False, float_format="%.6f")
    pd.DataFrame(cs).to_csv(f"{OUT}/ztf_comp_summary.csv", index=False, float_format="%.6f")
    print("ztf", E.groupby("band").size().to_dict(), "comparison rows", len(cs), "target g-r", round(float(col["T"]), 3))


def ztf_population():
    R = pd.read_csv("data/dr4_verify/wdj2116/ruling/ztf_cached_population_step.csv")
    R = R[((R.gr < -0.3) & (R.G < 17.5)) | (R.source_id == TID)]
    R = R[["source_id", "band", "G", "gr", "nA", "nB", "dm", "se"]]
    R.to_csv(f"{OUT}/ztf_hot_population.csv", index=False, float_format="%.6g")
    print("hot population rows", len(R))


if __name__ == "__main__":
    gaia_epoch(); gaia_source(); gaia_controls(); ztf_tables(); ztf_population()
