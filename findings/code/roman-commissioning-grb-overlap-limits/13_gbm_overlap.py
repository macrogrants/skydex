"""Probability-weighted overlap of each Fermi GBM burst localisation with the Roman imaging footprint.

For each GBM burst of 2026-08-15 .. 2026-12-08: the public HEALPix probability map (nside 128, nested) is sampled
at the centres of the Roman footprint pixels (nside 2048 raster of 09_healpix_footprint.py); the probability inside
Roman images taken within dt days AFTER the trigger is sum(p_coarse) / 256 over those fine pixels.  Bursts with no
public map use a Gaussian of sigma = hypot(catalogue 1 sigma statistical radius, 3.7 deg systematic).
Also: the probability covered both before and after (a reference exists), the delay and depth of the first
post-burst exposure weighted by probability, and the control = the same sum with burst times kept and the maps
rotated by +90 and +180 deg in right ascension (chance overlap of unrelated sky).
Inputs : work/grb/hpx_footprint.npz, raw/gbm_maps/*.fit, raw/heasarc/fermigbrst_2026.csv
Outputs: work/grb/gbm_overlap.csv, gbm_overlap_summary.json
Run    : sh code/grb/gate.sh .venv/bin/python code/grb/13_gbm_overlap.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fp import *
from astropy.io import fits
from astropy_healpix import HEALPix
import astropy.units as u
Z = np.load(os.path.join(W, "hpx_footprint.npz"), allow_pickle=False); pix = Z["pix"]; ex = Z["exp"]; mjd = Z["mjd"]; filt = Z["filt"]; expt = Z["exptime"]
H = HEALPix(nside=2048, order="nested"); up, inv = np.unique(pix, return_inverse=True); lon, lat = H.healpix_to_lonlat(up); lon = lon.deg; lat = lat.deg
pm = mjd[ex]                                                   # exposure mid-time of every (pixel, exposure) pair
Hc = HEALPix(nside=128, order="nested")
g = pd.read_csv(os.path.join(W, "raw/heasarc/fermigbrst_2026.csv")); g = g[(g.trigger_time >= 61267.0) & (g.trigger_time < 61383.0)].sort_values("trigger_time")
WIN = (1, 3, 10, 30, 200)


def pvals(tn, r, shift=0.0):
    f = os.path.join(W, "raw/gbm_maps", tn + ".fit")
    if os.path.exists(f):
        with fits.open(f) as h:
            p = np.asarray(h[1].data["PROBABILITY"], float).ravel(); assert h[1].header["NSIDE"] == 128 and h[1].header["ORDERING"] == "NESTED"
        c = Hc.lonlat_to_healpix(((lon - shift) % 360) * u.deg, lat * u.deg); return p[c] / 256.0, "map", float(np.sum(np.sort(p)[::-1].cumsum() < 0.9) * Hc.pixel_area.to(u.deg ** 2).value)
    s = np.radians(np.hypot(r.error_radius, 3.7)); d = np.radians(sep_deg((lon - shift) % 360, lat, r.ra, r.dec))
    return np.exp(-0.5 * (d / s) ** 2) / (2 * np.pi * s ** 2) * H.pixel_area.to(u.sr).value, "gaussian", float(-2 * np.log(0.1) * np.pi * np.degrees(s) ** 2)


rows = []
for r in g.itertuples():
    t0 = r.trigger_time; rec = dict(trigger=r.trigger_name, t0_mjd=t0, ra=r.ra, dec=r.dec, err_stat_deg=r.error_radius, t90=r.t90, fluence=r.fluence)
    for tag, shift in (("", 0.0), ("_rot90", 90.0), ("_rot180", 180.0)):
        p, kind, a90 = pvals(r.trigger_name, r, shift)
        if tag == "": rec["model"] = kind; rec["area90_deg2"] = a90; rec["p_all_footprint"] = float(p.sum())
        dt = pm - t0
        for wdays in WIN:
            m = (dt > 0) & (dt <= wdays); cov = np.zeros(len(up), bool); cov[inv[m]] = True; rec["p_after_%dd%s" % (wdays, tag)] = float(p[cov].sum())
        if tag == "":
            before = np.zeros(len(up), bool); before[inv[dt < 0]] = True; a30 = np.zeros(len(up), bool); a30[inv[(dt > 0) & (dt <= 30)]] = True
            rec["p_before_and_after_30d"] = float(p[before & a30].sum())
            # first post-burst exposure per pixel (within 30 d): delay, filter and exposure time, probability-weighted
            first = np.full(len(up), np.inf); m = (dt > 0) & (dt <= 30); np.minimum.at(first, inv[m], dt[m]); ok = np.isfinite(first)
            if p[ok].sum() > 0:
                rec["delay_first_med_d"] = float(np.average(first[ok], weights=p[ok])); o = np.argsort(first[ok]); cw = np.cumsum(p[ok][o]) / p[ok].sum()
                rec["delay_first_p50_d"] = float(first[ok][o][np.searchsorted(cw, 0.5)])
                mm = m & (dt <= first[inv] + 1e-6); ff = pd.Series(filt[ex][mm]).value_counts(); rec["first_filters"] = " ".join("%s:%d" % (k, v) for k, v in ff.items())
    rows.append(rec)
D = pd.DataFrame(rows); D["date"] = [str(x)[:16] for x in Time(D.t0_mjd.values, format="mjd").isot]; D.to_csv(os.path.join(W, "gbm_overlap.csv"), index=False)
S = dict(n_bursts=len(D), n_with_map=int((D.model == "map").sum()), window="2026-08-15 .. 2026-12-08", footprint_deg2=float(len(up) * H.pixel_area.to(u.deg ** 2).value))
for wdays in WIN:
    S["expected_bursts_imaged_after_%dd" % wdays] = float(D["p_after_%dd" % wdays].sum()); S["control_rot90_%dd" % wdays] = float(D["p_after_%dd_rot90" % wdays].sum()); S["control_rot180_%dd" % wdays] = float(D["p_after_%dd_rot180" % wdays].sum())
    S["n_bursts_p_gt_1pct_after_%dd" % wdays] = int((D["p_after_%dd" % wdays] > 0.01).sum()); S["max_p_after_%dd" % wdays] = float(D["p_after_%dd" % wdays].max())
S["expected_bursts_with_reference_and_after_30d"] = float(D.p_before_and_after_30d.sum())
json.dump(S, open(os.path.join(W, "gbm_overlap_summary.json"), "w"), indent=1); print(json.dumps(S, indent=1))
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(D.sort_values("p_after_30d", ascending=False).head(15)[["trigger", "date", "ra", "dec", "err_stat_deg", "area90_deg2", "t90", "p_after_1d", "p_after_3d", "p_after_10d", "p_after_30d", "p_after_200d", "p_before_and_after_30d", "delay_first_p50_d", "first_filters"]].to_string(index=False))
