"""How the tables in this folder were made from the public light curves.  NEEDS THE RAW FILES (not shipped), see README.md.

Usage (from anywhere; paths are arguments):
  uv run --with pandas --with numpy --with pyarrow python build_tables.py \
      --asassn-lc DIR_OF_SKY_PATROL_CSVS --pilot-targets pilot_targets.csv \
      --ztf-raw DIR_WITH_ZTF_FILES --gaia-neighbours gs_neigh.csv [--gaia-epoch-parquet-dir ...] --out .

Inputs
  --asassn-lc      one Sky Patrol V3 CSV per star, named <Gaia id>.csv (quality column, camera, band, mag, flux, flux_err, bjd)
  --pilot-targets  list of the 301 hot white dwarfs screened (gid, ra, dec, phot_g_mean_mag, bp_rp)
  --ztf-raw        target_irsa_g.csv, target_irsa_r.csv (IRSA ZTF light-curve service, this star), comp_lc.parquet and comp_meta.parquet
                   (ZTF light curves and per-object summary (oid, filter, med, n) of the stars of the same field, CCD and quadrant)
  --gaia-neighbours  Gaia DR4 sources within 40 arcsec (a cone query of gaiadr4.gaia_source)
  Gaia DR4 epoch photometry: read here with the project's loader wdsweep.dr4io (run from the project root with PYTHONPATH=.), needs duckdb.
Sign convention: magnitudes, positive = fainter.  Year = 2000.0 + (mjd - 51544.5)/365.25.
Every table is written with the columns listed in README.md.  Nothing here uses the network.
"""
import argparse
import os
import numpy as np
import pandas as pd

TARGET = "3332449083268903296"
CAMS = ["bC", "bG", "bk", "bo", "bs"]
BASE = (2018.0, 2022.0)        # ASAS-SN baseline
EVENT = (2022.48, 2023.48)     # the window fixed before the ZTF and blue-star tests
ZBASE = (2018.0, 2022.48)      # ZTF baseline (the ZTF data start in 2018.2)


def yr(mjd):
    return 2000.0 + (np.asarray(mjd, float) - 51544.5) / 365.25


# ------------------------------------------------------------------ ASAS-SN
def load_asassn(path):
    d = pd.read_csv(path, comment="#", dtype={"camera": str, "band": str})
    d = d[(d.quality == 0) & (d.mag < 99) & (d.flux > 0) & (d.flux_err > 0)].copy()
    d["mjd"] = d.bjd - 2400000.5
    d["yr"] = yr(d.mjd)
    d["night"] = np.floor(d.mjd).astype(int)
    return d


def asassn_nightly(lc_dir, out):
    d = load_asassn(f"{lc_dir}/{TARGET}.csv")
    rows = []
    for (cam, band, night), x in d.groupby(["camera", "band", "night"]):
        w = 1.0 / x.flux_err.values ** 2
        f = float((w * x.flux.values).sum() / w.sum())
        ef = float(1.0 / np.sqrt(w.sum()))
        zp = float(np.median(x.mag.values + 2.5 * np.log10(x.flux.values)))      # the magnitude zero point of the file's flux column
        rows.append(dict(camera=cam, band=band, night_mjd=night, mjd=round(float(x.mjd.mean()), 4), year=round(float(x.yr.mean()), 4),
                         mag=round(zp - 2.5 * np.log10(f), 4), mag_err=round(2.5 / np.log(10) * ef / f, 4), n_exp=len(x)))
    pd.DataFrame(rows).sort_values(["camera", "band", "night_mjd"]).to_csv(f"{out}/asassn_nightly.csv", index=False)


def shift(nm, cam, b0, b1, e0, e1):
    """Median of the nightly medians in the event window minus the same in the baseline; bootstrap error (500 draws, seed 1)."""
    x = nm[nm.camera == cam]
    b = x[(x.yr >= b0) & (x.yr < b1)]
    e = x[(x.yr >= e0) & (x.yr < e1)]
    if len(b) < 10 or len(e) < 3:
        return np.nan, len(b), len(e), np.nan
    s = np.median(e.mag) - np.median(b.mag)
    rng = np.random.default_rng(1)
    bs = [np.median(rng.choice(e.mag.values, len(e))) - np.median(rng.choice(b.mag.values, len(b))) for _ in range(500)]
    return s, len(b), len(e), np.std(bs)


def asassn_controls(lc_dir, targets_csv, out):
    tg = pd.read_csv(targets_csv, dtype={"gid": str})
    rows = []
    for gid, ra, dec, G, bprp in tg[["gid", "ra", "dec", "phot_g_mean_mag", "bp_rp"]].itertuples(index=False):
        p = f"{lc_dir}/{gid}.csv"
        if not os.path.exists(p):
            continue
        d = load_asassn(p)
        d = d[d.band == "g"]
        if not len(d):
            continue
        nm = d.groupby(["camera", "night"]).agg(mag=("mag", "median"), yr=("yr", "mean")).reset_index()
        for cam in CAMS:
            if cam not in set(nm.camera):
                continue
            s, nb, ne, err = shift(nm, cam, *BASE, *EVENT)
            if np.isfinite(s):
                rows.append(dict(gaia_id=gid, ra=round(ra, 4), dec=round(dec, 4), gaia_g=round(G, 3), bp_rp=round(bprp, 3), camera=cam,
                                 shift=round(s, 4), err=round(err, 4), n_nights_base=nb, n_nights_event=ne, is_target=int(gid == TARGET)))
    pd.DataFrame(rows).to_csv(f"{out}/asassn_blue_controls.csv", index=False)


# ------------------------------------------------------------------ ZTF
def ztf(raw, out):
    cl = pd.read_parquet(f"{raw}/comp_lc.parquet")
    cm = pd.read_parquet(f"{raw}/comp_meta.parquet")
    tnight, cnull = [], []
    for band, fc, pref in [("g", "zg", "5121092"), ("r", "zr", "5122092")]:     # oid = field 512, filter, CCD 09, quadrant 2
        t = pd.read_csv(f"{raw}/target_irsa_{band}.csv", dtype={"oid": str})
        t = t[t.catflags == 0].copy()
        t["yr"] = yr(t.mjd)
        t["night"] = np.floor(t.mjd).astype(int)
        tn = t.groupby("night").agg(mag=("mag", "median"), mjd=("mjd", "mean"), yr=("yr", "mean"), air=("airmass", "median")).reset_index()
        tm = tn.mag.median()
        target_oids = set(t.oid.unique()) | {"512109200002444", "512209200003823"}
        m = cm[(~cm.oid.isin(target_oids)) & (cm["filter"] == fc) & (cm.oid.str.startswith(pref)) & (abs(cm.med - tm) < 1.0) & (cm.n >= 200)]
        c = cl[cl.oid.isin(m.oid) & (cl.catflags == 0)].copy()
        c["night"] = np.floor(c.mjd).astype(int)
        cn = c.groupby(["oid", "night"]).mag.median().reset_index()
        cn["dm"] = cn.mag - cn.groupby("oid").mag.transform("median")        # each comparison star minus its own median
        P = cn.pivot(index="night", columns="oid", values="dm")
        ens = P.median(axis=1)
        ens = ens[P.notna().sum(axis=1) >= 10]                               # nights with at least 10 comparison stars
        tt = tn.set_index("night").join(ens.rename("ens"), how="inner")
        tt["d"] = tt.mag - tt.ens
        tt = tt.reset_index()
        tt.insert(0, "band", band)
        tnight.append(tt)
        yrs = pd.Series(yr(P.index.values + 0.5), index=P.index)
        medmag = cn.groupby("oid").mag.median()
        for oid in P.columns:                                                # each comparison star as if it were the target
            others = P.drop(columns=oid).loc[ens.index].median(axis=1)
            dd = (P.loc[ens.index, oid] - others).dropna()
            y = yrs.loc[dd.index]
            bb = dd[(y >= ZBASE[0]) & (y < ZBASE[1])]
            ee = dd[(y >= EVENT[0]) & (y < EVENT[1])]
            if len(bb) >= 50 and len(ee) >= 10:
                cnull.append(dict(band=band, oid=oid, median_mag=round(float(medmag[oid]), 3), n_nights_base=len(bb), n_nights_event=len(ee),
                                  shift=round(float(ee.median() - bb.median()), 4)))
    T = pd.concat(tnight)
    T = T.rename(columns={"night": "night_mjd", "mag": "mag_raw", "air": "airmass", "d": "dmag"})
    T["year"] = T.yr.round(4)
    T["mjd"] = T.mjd.round(4)
    for c in ("mag_raw", "ens", "dmag"):
        T[c] = T[c].round(4)
    T["airmass"] = T.airmass.round(3)
    T[["band", "night_mjd", "mjd", "year", "mag_raw", "airmass", "ens", "dmag"]].to_csv(f"{out}/ztf_nightly.csv", index=False)
    pd.DataFrame(cnull).to_csv(f"{out}/ztf_comparison_null.csv", index=False)


# ------------------------------------------------------------------ Gaia
def gaia(neigh_csv, out, epoch_dir):
    from wdsweep import dr4io                    # the project's loader; run with PYTHONPATH set to the project root
    d = dr4io.load(epoch_dir, ids=[int(TARGET)], flags_dir=f"{epoch_dir}/flags")
    d["time_tcb_d"] = d.t                        # days since 2010-01-01 TCB (BJD_TCB - 2455197.5)
    d["year"] = 2010.0 + d.t / 365.25
    d["g_ok"] = (~d.phot_reject).astype(int)
    keep = d[["transit_id", "time_tcb_d", "year", "g", "g_foe", "bp", "rp", "g_n_obs", "fov", "g_ok"]].rename(
        columns={"g": "g_mag", "g_foe": "g_flux_over_error", "bp": "bp_mag", "rp": "rp_mag"})
    keep["transit_id"] = keep.transit_id.astype(str)
    keep.insert(0, "source_id", TARGET)
    keep.to_csv(f"{out}/gaia_dr4_epoch.csv", index=False, float_format="%.6g")
    n = pd.read_csv(neigh_csv, dtype={"source_id": str})
    n = n[["source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax", "pmra", "pmdec", "ruwe", "phot_variable_flag", "sep_arcsec"]]
    n.round(5).to_csv(f"{out}/neighbours.csv", index=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--asassn-lc", required=True)
    ap.add_argument("--pilot-targets", required=True)
    ap.add_argument("--ztf-raw", required=True)
    ap.add_argument("--gaia-neighbours", required=True)
    ap.add_argument("--gaia-epoch-dir", default="data/dr4/epoch_B")
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    asassn_nightly(a.asassn_lc, a.out)
    asassn_controls(a.asassn_lc, a.pilot_targets, a.out)
    ztf(a.ztf_raw, a.out)
    gaia(a.gaia_neighbours, a.out, a.gaia_epoch_dir)
