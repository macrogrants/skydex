"""Known Solar System objects in a stare as seen from Roman (JPL sb_ident with the spacecraft's heliocentric state), and their
recovery by the tracklet search.
usage: 05_known.py <stare> [tier=S5] [half-width deg=0.75]
 -> work/movers/known/sbident_<stare>.json (raw reply, query time recorded), known_<stare>.csv (one row per object: predicted
    position at the stare mid-time, rate, V, number of covering exposures, matched tracklet/survivor)
Match rule (pre-registered P2): tracklet within 2" and 0.5 arcsec/h of the prediction propagated linearly to the tracklet time."""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib, l2lib
from astropy.time import Time
stare = sys.argv[1]; tier = sys.argv[2] if len(sys.argv) > 2 else "S5"; hw = float(sys.argv[3]) if len(sys.argv) > 3 else 0.75
cfg = mlib.stares()[stare]; out = mlib.W + "/known"; os.makedirs(out, exist_ok=True); ra0, dec0 = cfg["ra0"], cfg["dec0"]
t = Time(cfg["mjd_mid"], format="mjd", scale="utc"); rs, vs = l2lib.sun_bary(t); R = (np.array(cfg["roman_bary_km"]) - rs) / l2lib.AU; V = (np.array(cfg["roman_vel_kms"]) - vs) * 86400.0 / l2lib.AU
k = l2lib.sb_ident(ra0, dec0, t, hw, R, V, "%s/sbident_%s.json" % (out, stare))
if k is None: print(stare, "sb_ident FAILED: not checked"); sys.exit(1)
EX = pd.DataFrame(cfg["exps"]).sort_values("mjd").reset_index(drop=True); Texp = (EX.mjd.values - EX.mjd.min()) * 24.0; tm = (cfg["mjd_mid"] - EX.mjd.min()) * 24.0
FOOT = pd.read_csv(cfg["catdir"] + "/footprints.csv"); FOOT["filt"] = FOOT.filt.str.lower(); FP = mlib.polygons(FOOT, ra0, dec0)
k["xi"], k["eta"] = mlib.tan_project(k.ra.values, k.dec.values, ra0, dec0); k["rate"] = np.hypot(k.ra_rate, k.dec_rate); ncov = np.zeros(len(k), int)
for i, e in enumerate(EX.itertuples()):
    ncov += mlib.covered(k.xi.values + k.ra_rate.values * (Texp[i] - tm), k.eta.values + k.dec_rate.values * (Texp[i] - tm), FP[(e.exp, e.filt)], 0.44)[0]
k["n_cov"] = ncov
def match(T, lab):
    k[lab] = ""; k[lab + "_n"] = 0; k[lab + "_dpos"] = np.nan; k[lab + "_drate"] = np.nan
    if T is None or not len(T): return
    for i, r in enumerate(k.itertuples()):
        dt = T.t_h.values - tm; d = np.hypot(T.xi.values - (r.xi + r.ra_rate * dt), T.eta.values - (r.eta + r.dec_rate * dt)); dr = np.hypot(T.rateE.values - r.ra_rate, T.rateN.values - r.dec_rate); ok = np.where((d < 2.0) & (dr < 0.5))[0]
        if len(ok):
            j = ok[np.argmax(T.n.values[ok])]; k.loc[k.index[i], [lab, lab + "_n", lab + "_dpos", lab + "_drate"]] = [str(T.sid.values[j]) if "sid" in T else "trk%d" % j, int(T.n.values[j]), round(float(d[j]), 3), round(float(dr[j]), 3)]
rd = lambda f: pd.read_csv(f) if os.path.exists(f) and os.path.getsize(f) > 5 else None
match(rd("%s/search/%s_%s_survivors.csv" % (mlib.W, stare, tier)), "surv"); T = rd("%s/search/%s_%s_tracklets.csv" % (mlib.W, stare, tier))
match(T[T.pass_M] if T is not None and len(T) else None, "trkTM")
k.to_csv("%s/known_%s.csv" % (out, stare), index=False); j = json.load(open("%s/sbident_%s.json" % (out, stare)))
print("%s: sb_ident (queried %s UTC) +-%.2f deg at %s: %d known objects; %d with >=3 covering exposures; of those %d with rate <= 6 arcsec/h" % (stare, j.get("_query_time_utc", "?")[:19], hw, t.isot[:16], len(k), (k.n_cov >= 3).sum(), ((k.n_cov >= 3) & (k.rate <= 6)).sum()))
pd.set_option("display.width", 250); s = k[(k.n_cov >= 1) & (k.rate <= 8)].sort_values("V")
if len(s): print(s[["name", "ra", "dec", "V", "ra_rate", "dec_rate", "rate", "n_cov", "surv", "surv_n", "surv_dpos", "surv_drate", "trkTM", "trkTM_n"]].round(4).to_string(index=False))
