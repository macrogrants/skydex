"""Per-candidate astrometry tables: one row per catalogue detection with time, position, errors, flux and Roman's barycentric
position (ICRF, au) at mid-exposure (ephemeris record of that exposure in the release-wide visit index, moved linearly
to mid-exposure; au = km / 149597870.7).
usage: 09_candidate_tables.py <label>=<sid> [<label>=<sid> ...]     (sid as in work/movers/search/*_survivors.csv)
-> work/movers/candidates/<label>_astrometry.csv, work/movers/candidates/summary.csv (appended/updated)"""
import sys, os, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
from astropy.time import Time
IDX = pd.read_csv("work/transients/followup/third/roman_visit_index.csv", usecols=["exp", "filt", "eph_time", "rx", "ry", "rz", "vx", "vy", "vz"]).drop_duplicates(["exp", "filt"]).set_index(["exp", "filt"])
CFG = mlib.stares(); out = mlib.W + "/candidates"; os.makedirs(out, exist_ok=True); rows = []
for a in sys.argv[1:]:
    lab, sid = a.split("="); stare = sid.rsplit("_", 2)[0]; tier = sid.rsplit("_", 2)[1]; cfg = CFG[stare]
    SV = pd.read_csv("%s/search/%s_%s_survivors.csv" % (mlib.W, stare, tier)); s = SV[SV.sid == sid].iloc[0]; d = pd.read_csv("%s/search/%s_%s_survivor_dets.csv" % (mlib.W, stare, tier)); d = d[d.sid == sid].sort_values("mjd")
    Rb = np.zeros((len(d), 3)); src = []
    for i, (e_, f_, m_) in enumerate(zip(d.exp.values, d.filt.values, d.mjd.values)):
        if (e_, f_) in IDX.index: ix = IDX.loc[(e_, f_)]; Rb[i] = (np.array([ix.rx, ix.ry, ix.rz]) + np.array([ix.vx, ix.vy, ix.vz]) * (m_ - ix.eph_time) * 86400.0) / 149597870.7; src.append("exposure ephemeris record")
        else: Rb[i] = (np.array(cfg["roman_bary_km"]) + np.array(cfg["roman_vel_kms"]) * (m_ - cfg["mjd_mid"]) * 86400.0) / 149597870.7; src.append("stare mid-time record moved linearly")
    t = Time(d.mjd.values, format="mjd", scale="utc"); res_x = d.xi.values - (s.xi + s.rateE * ((d.mjd.values - min(e["mjd"] for e in cfg["exps"])) * 24 - s.t_h)); res_y = d.eta.values - (s.eta + s.rateN * ((d.mjd.values - min(e["mjd"] for e in cfg["exps"])) * 24 - s.t_h))
    o = pd.DataFrame(dict(id=lab, exp=d.exp.values, filt=d.filt.values, det=d.det.values, mjd_utc=d.mjd.values, utc=[x[:23] for x in t.isot], mjd_tdb=t.tdb.mjd, ra=d.ra_psf.values, dec=d.dec_psf.values, sig_arcsec=d.sig.values, res_E_arcsec=res_x, res_N_arcsec=res_y,
                           flux_nJy=d.psf_flux.values, flux_err=d.psf_flux_err.values, ab=mlib.abmag(d.psf_flux.values), sn=d.sn.values, image_flags=d.image_flags.values, fwhm=d.fwhm.values, sharpness=d.sharpness.values, x_psf=d.x_psf.values, y_psf=d.y_psf.values,
                           roman_bary_x_au=Rb[:, 0], roman_bary_y_au=Rb[:, 1], roman_bary_z_au=Rb[:, 2], roman_state_source=src))
    o.to_csv("%s/%s_astrometry.csv" % (out, lab), index=False); fl = {f: g for f, g in o.groupby("filt")}
    rows.append(dict(id=lab, sid=sid, grade=s.grade, stare=stare, n=int(s.n), utc_mid=Time(min(e["mjd"] for e in cfg["exps"]) + s.t_h / 24, format="mjd").isot[:19], ra=s.ra, dec=s.dec, rateE=s.rateE, rateN=s.rateN, rate=s.rate, pa=s.pa, sig_rate=s.sig_rate,
                     sig_pa_deg=float(np.degrees(s.sig_rate / s.rate)), span_min=s.span_h * 60, rms_mas=float(1000 * np.sqrt(np.mean(res_x ** 2 + res_y ** 2))), chi2dof=s.chi2dof,
                     **{"ab_" + f: float(31.4 - 2.5 * np.log10((g.flux_nJy / g.flux_err ** 2).sum() / (1 / g.flux_err ** 2).sum())) for f, g in fl.items()}, **{"n_" + f: len(g) for f, g in fl.items()},
                     ecl_lat=cfg["ecl_lat"], elong=cfg["elong"]))
    print(o[["id", "exp", "filt", "det", "utc", "ra", "dec", "sig_arcsec", "res_E_arcsec", "res_N_arcsec", "ab", "sn", "image_flags"]].round({"ra": 6, "dec": 6, "sig_arcsec": 3, "res_E_arcsec": 3, "res_N_arcsec": 3, "ab": 2, "sn": 1}).to_string(index=False))
S = pd.DataFrame(rows); f = out + "/summary.csv"
if os.path.exists(f): old = pd.read_csv(f); S = pd.concat([old[~old.id.isin(S.id)], S], ignore_index=True)
S.to_csv(f, index=False); pd.set_option("display.width", 250); print(S.round(4).to_string(index=False))
