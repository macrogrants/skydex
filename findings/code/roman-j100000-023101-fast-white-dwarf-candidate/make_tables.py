"""Tables for the fast white-dwarf candidate Roman J100000.94+023101.1 (wide-channel pair 17): positions at every epoch,
a straight-line fit to the HST (Hubble Source Catalog v3) and Roman positions, photometry, plot series.
usage (from the project root): python skydex/pm/cosmos-fast-wd/make_tables.py"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, json; sys.path.insert(0, "code/pm")
from pmcore import *
D = "skydex/pm/cosmos-fast-wd/"; NAME = "J100000.94+023101.1"
O = W + "/cosmos/"; K = pd.read_csv(O + "products/cosmos_candidates_final.csv"); r = K[K.name == NAME].iloc[0]
H = pd.read_csv(O + "products/hsc_detections.csv"); H = H[H.name == NAME].sort_values("mjd")
det = pd.read_parquet(O + "roman_det.parquet"); E = pd.read_csv(O + "exposures.csv"); det["mjd"] = E.mjd.values[det.ie.values]
M = pd.read_parquet(O + "roman_master.parquet", columns=["ra0", "dec0"]); ra0, dec0 = M.ra0[0], M.dec0[0]
d = det[det.lab == r.rid].copy(); d["ra"], d["dec"] = tan_deproject(d.xi.values, d.eta.values, ra0, dec0)
rows = []
for _, h in H.iterrows():
    rows.append(dict(epoch=round(decyear(h.mjd), 3), mjd=round(h.mjd, 3), instrument="HST ACS/WFC %s (program %d)" % (h.Filter, h.PropID), ra_deg=h.SourceRA, dec_deg=h.SourceDec, sigma_mas=15.0, n=1,
                     source="Hubble Source Catalog v3 (frame tied to Gaia)", mag_ab=h.MagAuto, in_fit=True))
rows.append(dict(epoch=round(r.t_acs, 3), mjd=np.nan, instrument="HST ACS/WFC F814W (program 9822)", ra_deg=r.ra_acs, dec_deg=r.dec_acs, sigma_mas=np.nan, n=1,
                 source="COSMOS ACS catalogue (Leauthaud et al. 2007), catalogue frame; the search used this position after removing the field-median offset of (-82.6, -8.0) mas", mag_ab=r.F814W, in_fit=False))
rows.append(dict(epoch=np.nan, mjd=np.nan, instrument="COSMOS2020 detection image (izYJHKs, 2009-2019)", ra_deg=r.c20_ra, dec_deg=r.c20_dec, sigma_mas=45.0, n=1,
                 source="COSMOS2020 Classic catalogue; no single epoch; lies at fraction %.2f of the 2004 to 2026 track" % r.c20_f, mag_ab=np.nan, in_fit=False))
for ep, g in d.groupby("epoch"):
    w = g.sn.values ** 2
    rows.append(dict(epoch=round(decyear(g.mjd.mean()), 3), mjd=round(g.mjd.mean(), 3), instrument="Roman WFI F062+F158 (program 1049)", ra_deg=np.average(g.ra, weights=w), dec_deg=np.average(g.dec, weights=w),
                     sigma_mas=round(1e3 * np.hypot(g.xi.std(), g.eta.std()) / np.sqrt(2 * len(g)), 1), n=len(g), source="this work, L4 per-exposure catalogues, frame checked against Gaia DR3 (offset below 1 mas)", mag_ab=np.nan, in_fit=True))
T = pd.DataFrame(rows); T["ra_deg"] = T.ra_deg.round(7); T["dec_deg"] = T.dec_deg.round(7)
f = T[T.in_fit].copy(); cd = np.cos(np.radians(r.dec))
f["x"] = (f.ra_deg - r.ra) * cd * 3600; f["y"] = (f.dec_deg - r.dec) * 3600; f["s"] = np.maximum(f.sigma_mas, 4.0) / 1e3
A = np.c_[np.ones(len(f)), f.epoch - 2026.87]; Wt = 1 / f.s.values ** 2
cov = np.linalg.inv((A * Wt[:, None]).T @ A); px = cov @ (A * Wt[:, None]).T @ f.x.values; py = cov @ (A * Wt[:, None]).T @ f.y.values
res = np.hypot(f.x - A @ px, f.y - A @ py)
fit = dict(pmra_cosdec=1e3 * px[1], pmdec=1e3 * py[1], err=1e3 * np.sqrt(cov[1, 1]), total=1e3 * np.hypot(px[1], py[1]), pa_deg=np.degrees(np.arctan2(px[1], py[1])) % 360,
           residual_mas=[round(1e3 * v, 1) for v in res], assumed_sigma_mas="HST 15, Roman max(scatter, 4)")
T["east_offset_arcsec"] = ((T.ra_deg - r.ra) * cd * 3600).round(4); T["north_offset_arcsec"] = ((T.dec_deg - r.dec) * 3600).round(4)
T.to_csv(D + "epoch_positions.csv", index=False)
C = pd.read_parquet(W + "/ext/cosmos2020c.parquet"); c = C[C.id == r.c20_id].iloc[0]
ph = [("HST ACS F814W, MAG_AUTO, 2004-05-09 (COSMOS ACS catalogue)", r.F814W), ("Roman F062, PSF, 2026", r.F062), ("Roman F158, PSF, 2026", r.F158)]
for k, lab in [("hsc_g", "HSC g"), ("hsc_r", "HSC r"), ("hsc_i", "HSC i"), ("hsc_z", "HSC z"), ("hsc_y", "HSC y"), ("uvista_y", "UltraVISTA Y"), ("uvista_j", "UltraVISTA J"), ("uvista_h", "UltraVISTA H"), ("uvista_ks", "UltraVISTA Ks")]:
    ph.append((lab + ", 2 arcsec aperture (COSMOS2020 Classic id %d)" % r.c20_id, c[k + "_mag_aper2"]))
for _, h in H.iterrows(): ph.append(("HST ACS %s, MagAuto, %s (Hubble Source Catalog v3)" % (h.Filter, round(decyear(h.mjd), 2)), h.MagAuto))
pd.DataFrame(ph, columns=["band", "mag_ab"]).round(3).to_csv(D + "photometry.csv", index=False)
rd = d.groupby(["epoch", "filt"]).agg(mjd=("mjd", "mean"), n=("mag", "size"), mag=("mag", "mean"), mag_std=("mag", "std")).round(4); rd.to_csv(D + "roman_photometry_by_epoch.csv")
tt = np.array([2004.0, 2027.2])
series = [dict(label="East offset, measured", style="points", color="#2563eb", points=[[float(a), float(b), float(c)] for a, b, c in zip(f.epoch, f.x.round(4), f.s.round(4))]),
          dict(label="North offset, measured", style="points", color="#dc2626", points=[[float(a), float(b), float(c)] for a, b, c in zip(f.epoch, f.y.round(4), f.s.round(4))]),
          dict(label="East, straight-line fit", style="line", color="#93c5fd", points=[[float(t), float(round(px[0] + px[1] * (t - 2026.87), 4))] for t in tt]),
          dict(label="North, straight-line fit", style="line", color="#fca5a5", points=[[float(t), float(round(py[0] + py[1] * (t - 2026.87), 4))] for t in tt])]
json.dump(series, open(D + "plot_series.json", "w")); json.dump(dict(fit=fit, pipeline=dict(pmra_cosdec=r.pmra, pmdec=r.pmdec, total=r.pm, roman_only=[r.rom_pmra, r.rom_pmra_err, r.rom_pmdec, r.rom_pmdec_err]),
          hst_only=[r.hst_pmra, r.hst_pmdec, r.hst_dt]), open(D + "motion.json", "w"), indent=1)
print(T.to_string()); print(fit); print(rd.to_string()); print(pd.DataFrame(ph).to_string())
