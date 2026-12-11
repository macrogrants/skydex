"""Known solar-system objects in the program-1049 field at each epoch, as seen from Roman (JPL sb_ident with the spacecraft's
heliocentric state from the exposure metadata), and their recovery by the tracklet finder of 29_ct1_search.py.
 part 1  sb_ident +-0.7 deg around the field centre at the mean time of each epoch -> followup/known_<epoch>.csv
         (positions are propagated to each tracklet's time with the sb_ident rates; the epoch lasts <1.2 h)
 part 2  objects present in the footprints (rule C) at more than one epoch (needed for a multi-epoch positive control)
 part 3  for each known object inside the footprints with |rate| <= 40 arcsec/h: is there a tracklet within 1.5 arcsec and
         1.5 arcsec/h?  -> followup/known_tracklet_recovery.csv and recovered fraction versus V magnitude
usage: 31_known_in_epochs.py <field> <id>      (tracklet files followup/tracklets_<field>_<epoch>.csv from 29_ct1_search.py)"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l2lib, tlib
from fields import FIELDS
from astropy.time import Time
field, cid = sys.argv[1:3]; cfg = FIELDS[field]; out = "work/transients/followup"
ex = pd.read_csv("work/transients/%s/exposures_labeled.csv" % field, dtype={"prog": str}); fp = tlib.load_footprints(cfg["progs"], cfg["ra0"], cfg["dec0"]); pix = dict(zip(ex.exp, ex.pixset))
allk = []
for ep in cfg["epochs"]:
    ee = ex[ex.epoch == ep].sort_values("mjd_mid"); t = Time(ee.mjd_mid.mean(), format="mjd", scale="utc"); m = ee.iloc[len(ee) // 2]; R, V = l2lib.roman_helio(m.prog, m.exp, m.filt, t)
    k = l2lib.sb_ident(cfg["ra0"], cfg["dec0"], t, 0.7, R, V, "%s/sbident_field_%s_%s_L2.json" % (out, field, ep))
    if k is None: print(ep, "sb_ident FAILED"); continue
    x, y = tlib.tan_project(k.ra.values, k.dec.values, cfg["ra0"], cfg["dec0"]); n = 0
    for f in cfg["filters"]:
        k["n_" + f] = tlib.coverage(x, y, list(ee[ee.filt == f].exp), f, fp, pix, margin=1.5)[0]; n = n + k["n_" + f]
    k["covered"] = (n >= 3) & (k.n_f062 >= 1) & (k.n_f158 >= 1); k["epoch"] = ep; k["mjd"] = t.mjd; k["xi"] = x; k["eta"] = y; k["rate"] = np.hypot(k.ra_rate, k.dec_rate)
    k.to_csv("%s/known_%s_%s.csv" % (out, field, ep), index=False); allk.append(k)
    print("%s (%s): %d known objects in +-0.7 deg; %d inside the footprints (rule C); of those %d with |rate|<=40 arcsec/h and %d with |rate|<5 arcsec/h" % (ep, t.isot, len(k), k.covered.sum(), (k.covered & (k.rate <= 40)).sum(), (k.covered & (k.rate < 5)).sum()), flush=True)
K = pd.concat(allk, ignore_index=True)
# part 2
c = K[K.covered].groupby("name").epoch.agg(lambda s: ",".join(sorted(s))); multi = c[c.str.contains(",")]
print("objects inside the footprints at more than one epoch: %d %s" % (len(multi), dict(multi) if len(multi) else ""))
c2 = K.groupby("name").epoch.agg(lambda s: ",".join(sorted(s))); m2 = c2[c2.str.contains(",")]
print("objects inside the +-0.7 deg box at more than one epoch (covered or not): %d" % len(m2))
for nme in m2.index: print(K[K.name == nme][["name", "epoch", "ra", "dec", "V", "ra_rate", "dec_rate", "n_f062", "n_f158", "covered"]].round(4).to_string(index=False, header=False))
# part 3
rows = []
for ep in cfg["epochs"]:
    f = "%s/tracklets_%s_%s.csv" % (out, field, ep)
    if not os.path.exists(f): print(ep, "no tracklet file"); continue
    T = pd.read_csv(f)
    for r in K[(K.epoch == ep) & K.covered & (K.rate <= 40)].itertuples():
        best = None
        if len(T):
            dt = (T.mjd.values - r.mjd) * 24; d = np.hypot(T.xi.values - (r.xi + r.ra_rate * dt), T.eta.values - (r.eta + r.dec_rate * dt)); dr = np.hypot(T.rateE.values - r.ra_rate, T.rateN.values - r.dec_rate)
            ok = np.where((d < 1.5) & (dr < 1.5))[0]
            if len(ok): best = T.iloc[ok[np.argmax(T.n.values[ok])]]; j = ok[np.argmax(T.n.values[ok])]
        rows.append(dict(epoch=ep, name=r.name, V=r.V, rate=round(r.rate, 2), n_f062=r.n_f062, n_f158=r.n_f158, recovered=best is not None, n_det=int(best.n) if best is not None else 0,
                         dpos=round(float(d[j]), 2) if best is not None else np.nan, drate=round(float(dr[j]), 2) if best is not None else np.nan,
                         flux_f062=round(float(best.flux_f062)) if best is not None else np.nan, flux_f158=round(float(best.flux_f158)) if best is not None else np.nan))
Rc = pd.DataFrame(rows); Rc.to_csv(out + "/known_tracklet_recovery.csv", index=False)
if len(Rc):
    Rc["Vbin"] = pd.cut(Rc.V, [0, 21, 22, 22.5, 23, 23.5, 24, 24.5, 25, 30]); print(Rc.groupby(["epoch", "Vbin"], observed=True).recovered.agg(["sum", "count"]).to_string())
    print(Rc.groupby("Vbin", observed=True).recovered.agg(["sum", "count"]).to_string())
    print("faintest recovered:", Rc[Rc.recovered].sort_values("V").tail(5)[["epoch", "name", "V", "rate", "n_det", "flux_f062", "flux_f158"]].to_string(index=False))
