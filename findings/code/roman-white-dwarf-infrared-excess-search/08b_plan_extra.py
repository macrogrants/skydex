"""Rule S2 additions: SIMBAD WD* objects inside the footprints that have no row in the Gentile Fusillo catalogue (work/wd/simbad_extra.csv).
Gaia DR3 astrometry and photometry are fetched (ESA TAP, cone 3 arcsec, nearest); objects with no Gaia source are listed and dropped (no proper
motion, no optical flux to normalise to). -> work/wd/sample_extra.csv (same columns as sample_parent.csv, sample = 'simbad', iwd >= 100000),
work/wd/plan_extra.parquet"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
from wdq import tap, GAIA_TAP
import pandas as pd, time
from astropy.time import Time
X = pd.read_csv(W + "/simbad_extra.csv"); rows = []; nog = []
for k, r in enumerate(X.itertuples()):
    d, s = tap(GAIA_TAP, "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmdec, pmra_error, pmdec_error, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_flux_over_error, "
               "phot_rp_mean_flux_over_error, ruwe, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', %.7f, %.7f)) AS dist FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.7f, %.7f, %.6f)) ORDER BY dist" % (r.ra, r.dec, r.ra, r.dec, 3.0 / 3600), tag="gaia dr3 for simbad extra %d" % k, timeout=120)
    if d is None: nog.append((r.main_id, "QUERY " + s)); continue
    if len(d) == 0: nog.append((r.main_id, "no Gaia DR3 source within 3 arcsec")); continue
    g = d.iloc[0]
    rows.append(dict(iwd=100000 + k, WDJname=r.main_id, GaiaEDR3=int(g.source_id), RA_ICRS=g.ra, DE_ICRS=g.dec, Plx=g.parallax, e_Plx=g.parallax_error, Pwd=np.nan, pmRA=np.nan_to_num(g.pmra), pmDE=np.nan_to_num(g.pmdec), e_pmRA=g.pmra_error, e_pmDE=g.pmdec_error,
                     Gmag=g.phot_g_mean_mag, BPmag=g.phot_bp_mean_mag, RPmag=g.phot_rp_mean_mag, e_Gmag=1.0857 / g.phot_g_mean_flux_over_error if g.phot_g_mean_flux_over_error > 0 else np.nan,
                     e_BPmag=1.0857 / g.phot_bp_mean_flux_over_error if g.phot_bp_mean_flux_over_error > 0 else np.nan, e_RPmag=1.0857 / g.phot_rp_mean_flux_over_error if g.phot_rp_mean_flux_over_error > 0 else np.nan,
                     RUWE=g.ruwe, meanAV=0.0, TeffH=np.nan, e_TeffH=np.nan, loggH=np.nan, rgeo=1000.0 / g.parallax if g.parallax > 0 else np.nan, brNflag=0, sample="simbad", simbad_sptype=r.sp_type, gaia_sep_arcsec=g.dist * 3600, n_gaia_within_3arcsec=len(d)))
    time.sleep(0.2)
S = pd.DataFrame(rows); S.to_csv(W + "/sample_extra.csv", index=False); print("SIMBAD extras:", len(X), "with Gaia DR3:", len(S), "dropped:", len(nog)); print(nog)
p = pd.read_csv(W + "/pointings_cen.csv"); p["jyear"] = Time(list(p.start.values), format="isot", scale="utc").jyear
e = pd.read_parquet(W + "/exposures.parquet"); have = {k: set(v) for k, v in e.groupby("exp").det}; geom = geometry(); out = []
for r in p.itertuples():
    m = sep_arcsec(S.RA_ICRS.values, S.DE_ICRS.values, r.ra_cen, r.dec_cen) < 0.62 * 3600
    if not m.any(): continue
    idx = np.where(m)[0]; dt = r.jyear - 2016.0; de = S.DE_ICRS.values[idx] + S.pmDE.values[idx] * dt / 3.6e6; al = S.RA_ICRS.values[idx] + S.pmRA.values[idx] * dt / 3.6e6 / np.cos(np.radians(S.DE_ICRS.values[idx]))
    u, v = to_uv(al, de, r.ra_ref, r.dec_ref, r.roll_ref)
    for d, poly in geom.items():
        if d not in have.get(r.exp, ()): continue
        mm = inside_poly(u, v, poly, -3.0)
        if mm.any():
            mi = inside_poly(u[mm], v[mm], poly, 5.0)
            for k, a, b, ins in zip(idx[mm], al[mm], de[mm], mi): out.append((r.prog, r.visit, r.exp, r.filt, d, int(S.iwd.values[k]), a, b, bool(ins), r.jyear, r.exptime, S.WDJname.values[k], S.GaiaEDR3.values[k]))
pl = pd.DataFrame(out, columns=["prog", "visit", "exp", "filt", "det", "iwd", "ra_ep", "dec_ep", "inside5", "jyear", "exptime", "wd", "gaia"]); pl.to_parquet(W + "/plan_extra.parquet")
print("plan rows", len(pl), "objects", pl.iwd.nunique(), "catalogues", len(pl.drop_duplicates(["exp", "det"])))
