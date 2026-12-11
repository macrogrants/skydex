#!/usr/bin/env python3
"""Known-object check for the 12 candidates, from the files in inputs/.

For each object the track (quadratic fit to the detections, continued along its end tangent outside the arc) is compared
at the three JPL sb_ident epochs (start / mid / end of the stare) with:
  * every JPL sb_ident object predicted in the field from Roman's own position (inputs/sbident_field_*.csv),
  * the 24 objects MPChecker lists but SkyBoT does not, and the 3 uncertain-orbit objects, as JPL Horizons positions
    from Roman with 3-sigma errors (inputs/horizons_mpconly_mid.csv, inputs/horizons_uncertain3.csv),
and carries over the SkyBoT (Roman-parallax-shifted), MPChecker, Gaia DR3 and Pan-STARRS1 results from the pipeline.
A near neighbour only counts as a match if the position agrees within the stated tolerance AND the sky rate agrees.
Writes crosschecks_known.csv.   usage: python3 known_object_check.py [--inputs inputs] [--out crosschecks_known.csv]
"""
import argparse, os, math, re, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("--inputs", default=os.path.join(HERE, "inputs")); ap.add_argument("--out", default=os.path.join(HERE, "crosschecks_known.csv"))
a = ap.parse_args()
IN = a.inputs
det = pd.read_csv(f"{IN}/detections.csv"); flags = pd.read_csv(f"{IN}/pipeline_flags.csv").set_index("obj_id")
ep = pd.read_csv(f"{IN}/sbident_epochs.csv").set_index("tag")
sky = pd.read_csv(f"{IN}/skybot_nearest.csv").set_index("obj_id")

def sex(s, ra):
    s = s.replace('"', "").replace("'", " ").replace(":", " ").split(); sg = -1 if s[0].startswith("-") else 1
    v = abs(float(s[0])) + float(s[1])/60 + float(s[2])/3600
    return v*15 if ra else sg*v
def load_sb(tag):
    t = pd.read_csv(f"{IN}/sbident_field_{tag}.csv"); c = t.columns
    return pd.DataFrame(dict(name=t[c[0]], ra=[sex(x, True) for x in t[c[1]]], dec=[sex(x, False) for x in t[c[2]]], V=t[c[6]], rra=t[c[7]], rde=t[c[8]]))
SB = {k: load_sb(k) for k in ["start", "mid", "end"]}
ITF = pd.read_csv(f"{IN}/itf_field_from_lbillings.csv")   # the 4 MPC Isolated-Tracklet-File tracklets within ~4 deg of the field (Pan-STARRS F52, 2026-10-01); pulled 2026-12-10 by @lbillings-pixel
import datetime
ITF["mjd"] = [(datetime.datetime(2026, int(r.mo), 1)-datetime.datetime(1858, 11, 17)).total_seconds()/86400 + (r.day-1) for r in ITF.itertuples()]   # UTC
H3 = pd.read_csv(f"{IN}/horizons_uncertain3.csv")                    # 3 uncertain-orbit objects, 2 epochs, with 3-sigma
HM = pd.read_csv(f"{IN}/horizons_mpconly_mid.csv"); HM_MJD = 61313.96943   # MPChecker-only objects, mid epoch, with 3-sigma and rates

def track(g):
    t = g.mjd_utc.values; tm = t.mean(); cd = math.cos(math.radians(g.dec_deg.mean()))
    x = (g.ra_deg.values-g.ra_deg.mean())*cd*3600; y = (g.dec_deg.values-g.dec_deg.mean())*3600
    deg = 2 if (len(t) >= 8 and (t.max()-t.min())*24 > 3) else 1
    px = np.polyfit((t-tm)*24, x, deg); py = np.polyfit((t-tm)*24, y, deg)
    r0, d0 = g.ra_deg.mean(), g.dec_deg.mean()
    def at(tq):      # position (deg) and rate ("/h) at MJD tq; tangent continuation outside the arc
        h = (tq-tm)*24; hc = np.clip(h, (t.min()-tm)*24, (t.max()-tm)*24); extra = h-hc
        X = np.polyval(px, hc)+np.polyval(np.polyder(px), hc)*extra; Y = np.polyval(py, hc)+np.polyval(np.polyder(py), hc)*extra
        return r0+X/3600/cd, d0+Y/3600, np.polyval(np.polyder(px), hc), np.polyval(np.polyder(py), hc), abs(extra)
    return at, t.min(), t.max()

def sep(r1, d1, r2, d2):
    return math.hypot((r1-r2)*math.cos(math.radians(d1))*3600, (d1-d2)*3600)

rows = []
for oid, g in det.groupby("obj_id"):
    at, t0, t1 = track(g); best = None; rbest = None; n60 = 0; cand = []
    for tag in ["start", "mid", "end"]:
        tq = ep.loc[tag, "mjd_utc"]; r, d, vx, vy, ex = at(tq)
        if ex > 4.0: continue                                    # do not extrapolate a track more than 4 h
        for _, k in SB[tag].iterrows():
            s = sep(r, d, k.ra, k.dec); dv = math.hypot(vx-k.rra, vy-k.rde); cand.append((s, dv, k["name"], tag, ex, k.V))
    cand.sort(); n60 = len({c[2] for c in cand if c[0] < 60})
    near = cand[0] if cand else (np.nan, np.nan, "", "", np.nan, np.nan)
    ratecompat = [c for c in cand if c[1] < 3.0]; rc = ratecompat[0] if ratecompat else (np.nan, np.nan, "", "", np.nan, np.nan)
    # Horizons 3-sigma objects
    hz = []
    r, d, vx, vy, ex = at(HM_MJD)
    if ex <= 4.0:
        for _, k in HM.dropna(subset=["ra"]).iterrows():
            s = sep(r, d, k.ra, k.dec); dv = math.hypot(vx-k.rra, vy-k.rde); tol = max(5.0, min(max(k.s_ra if k.s_ra == k.s_ra else 0, k.s_de if k.s_de == k.s_de else 0), 600.0))
            hz.append((s, dv, k["name"], tol))
    for _, k in H3.iterrows():
        r, d, vx, vy, ex = at(k.mjd_utc)
        if ex <= 4.0: hz.append((sep(r, d, k.ra, k.dec), np.nan, k["name"], max(5.0, k.ra_3sig_as)))
    hz.sort(); hzn = hz[0] if hz else (np.nan, np.nan, "", np.nan)
    hz_in = [h for h in hz if h[0] < h[3] and (h[1] != h[1] or h[1] < 1.0)]
    # MPC ITF: nearest tracklet observation to the track continued to the tracklet time (Earth-Roman parallax up to ~640", so
    # anything under ~1500" would be worth a closer look; the field is 0.28 deg2 so chance is small but not zero)
    itfs = []
    for k in ITF.itertuples():
        r, d, vx, vy, ex = at(k.mjd); itfs.append((sep(r, d, k.ra, k.dec), k.trk, ex))
    itfs.sort(); itfn = itfs[0]
    f = flags.loc[oid]; sk = sky.loc[oid]
    sb_match = [c for c in cand if c[0] < 10 and c[1] < 3.0]
    rows.append(dict(obj_id=oid,
        sbident_nearest=near[2], sbident_nearest_sep_arcsec=round(near[0], 1), sbident_nearest_epoch=near[3], sbident_nearest_dRate_arcsec_h=round(near[1], 1), sbident_nearest_V=near[5],
        sbident_n_within_60arcsec=n60, sbident_nearest_ratecompatible=rc[2], sbident_nearest_ratecompatible_sep_arcsec=round(rc[0], 1),
        sbident_match=(sb_match[0][2] if sb_match else "none"),
        horizons3sig_nearest=hzn[2], horizons3sig_nearest_sep_arcsec=round(hzn[0], 1), horizons3sig_nearest_tolerance_arcsec=round(hzn[3], 1) if hzn[3] == hzn[3] else np.nan,
        horizons3sig_match=(hz_in[0][2] if hz_in else "none"),
        skybot_nearest=sk.skybot_nearest, skybot_nearest_sep_arcsec=sk.skybot_sep_as, skybot_nearest_err_arcsec=sk.skybot_err_as,
        skybot_match=("none" if pd.isna(f.skybot_match) else f.skybot_match), mpchecker_match=("none" if pd.isna(f.mpc_match) else f.mpc_match),
        itf_nearest_tracklet=itfn[1], itf_nearest_sep_arcsec=round(itfn[0]), itf_extrapolation_h=round(itfn[2], 1),
        gaia_dr3_frac_detections_within_0p5=f.frac_on_gaia, ps1_dr2_frac_detections_within_0p5=f.frac_on_ps1, static_contam=f.static_contam))
out = pd.DataFrame(rows); out.to_csv(a.out, index=False)
print(out[["obj_id", "sbident_nearest", "sbident_nearest_sep_arcsec", "sbident_nearest_dRate_arcsec_h", "sbident_n_within_60arcsec", "sbident_match", "horizons3sig_nearest", "horizons3sig_nearest_sep_arcsec", "horizons3sig_match", "skybot_nearest", "skybot_nearest_sep_arcsec"]].to_string())
