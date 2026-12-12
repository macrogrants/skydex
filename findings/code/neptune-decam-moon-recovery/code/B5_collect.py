"""Collect the per-CCD shift-and-stack results of one night (rules: work/satellite/RULES_B_2026-12-11.txt).
usage: python -I code/satellite/B5_collect.py <caldat> [--mincov 0.9]   (amendment B8, post hoc: outputs tagged _cov90)
 * merges peaks across rate vectors (4 binned px), separately for the 'bound', 'mirror' and 'off' sets;
 * applies the half-night test, fixes the threshold T from the 'mirror' set (<= 1 peak over all CCDs, T >= 6.0, steps of 0.25);
 * matches 'bound' survivors to Neptune's known moons (work/satellite/B4/moons_<caldat>.csv, JPL Horizons) within 3 arcsec;
 * injection efficiency against magnitude, per CCD and overall (50% depth).
-> work/satellite/B5_<caldat>_{peaks,survivors,efficiency}.csv, B5_<caldat>.txt"""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")          # one thread per process, set before numpy is imported
import sys, os, glob, json, numpy as np, pandas as pd
night = sys.argv[1]; MINCOV = float(sys.argv[sys.argv.index("--mincov") + 1]) if "--mincov" in sys.argv else 0.5; TAG = "" if MINCOV == 0.5 else "_cov%02.0f" % (100 * MINCOV); W = "work/satellite"; D = "%s/B4/%s" % (W, night); out = open("%s/B5_%s.txt" % (W, night + TAG), "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s); out.write(s + "\n")
det = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(D + "/*_det.csv")) if os.path.getsize(f) > 5], ignore_index=True); inj = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(D + "/*_inj.csv"))], ignore_index=True)
meta = {os.path.basename(f)[:-10]: json.load(open(f)) for f in glob.glob(D + "/*_meta.json")}; ccds = sorted(meta)
EDGE = 20          # amendment B2: binned pixels from any CCD edge
nxy = {c: (m["nx"], m["ny"]) for c, m in meta.items()}; ed = lambda d, xc, yc: np.minimum.reduce([d[xc], d.ccd.map(lambda c: nxy[c][0]) - 1 - d[xc], d[yc], d.ccd.map(lambda c: nxy[c][1]) - 1 - d[yc]])
n0 = len(det); det = det[(ed(det, "x", "y") >= EDGE) & (det["cov"] >= MINCOV)].reset_index(drop=True); ni0 = len(inj); inj = inj[ed(inj, "x0", "y0") >= EDGE].reset_index(drop=True)
say("night %s: %d CCDs reduced; exposures per CCD %d-%d; median seeing %.2f arcsec; mid-time MJD %.5f" % (night, len(ccds), min(m["nexp"] for m in meta.values()), max(m["nexp"] for m in meta.values()), np.median([m["fwhm_arcsec"] for m in meta.values()]), np.median([m["tref_mjd"] for m in meta.values()])))
def merge(d):
    keep = []
    for ccd, g in d.groupby("ccd"):
        g = g.sort_values("sn", ascending=False); xy = g[["x", "y"]].values; used = np.zeros(len(g), bool)
        for i in range(len(g)):
            if used[i]: continue
            close = np.hypot(xy[:, 0] - xy[i, 0], xy[:, 1] - xy[i, 1]) <= 4; used |= close; r = g.iloc[i].to_dict(); r["nrates"] = int(close.sum()); keep.append(r)
    return pd.DataFrame(keep)
def half_ok(d): return (d.sn1 >= 3.0) & (d.sn2 >= 3.0) & (d.f1 > 0) & (d.f2 > 0) & (np.maximum(d.f1, d.f2) / np.maximum(np.minimum(d.f1, d.f2), 1e-9) <= 2.5)
P = {k: merge(det[det.kind == k]) for k in ("bound", "mirror", "off")}
for k in P: P[k]["half_ok"] = half_ok(P[k])
T = 6.0
while ((P["mirror"].sn >= T) & P["mirror"].half_ok).sum() > 1: T += 0.25
say("edge margin %d binned px: %d of %d raw peaks and %d of %d injected sources kept" % (EDGE, len(det), n0, len(inj), ni0))
say("merged peaks with S/N >= 5: bound %d, mirror %d, off %d (9, 9 and 4 rate vectors)" % (len(P["bound"]), len(P["mirror"]), len(P["off"])))
for t in (5.0, 5.5, 6.0, 6.5, 7.0, 8.0, 10.0):
    say("  S/N >= %4.1f: bound %4d (half-night test passed %4d) | mirror %4d (%4d) | off %4d (%4d)" % (t, (P["bound"].sn >= t).sum(), ((P["bound"].sn >= t) & P["bound"].half_ok).sum(), (P["mirror"].sn >= t).sum(), ((P["mirror"].sn >= t) & P["mirror"].half_ok).sum(),
                                                                                                (P["off"].sn >= t).sum(), ((P["off"].sn >= t) & P["off"].half_ok).sum()))
say("threshold fixed by the rule: T = %.2f (mirror survivors at T: %d)" % (T, ((P["mirror"].sn >= T) & P["mirror"].half_ok).sum()))
S = P["bound"][(P["bound"].sn >= T) & P["bound"].half_ok].copy(); mo = pd.read_csv("%s/B4/moons_%s.csv" % (W, night)); S["known"] = ""; S["known_sep"] = np.nan
allb = P["bound"].copy(); rows = []
for m in mo.itertuples():
    # predicted position at each CCD's reference time: Horizons position at the map time plus the moon's own rate
    best = None
    for ccd, me in meta.items():
        dt = (me["tref_mjd"] - m.mjd) * 24.0; ra = m.ra + m.ra_rate * dt / 3600.0 / np.cos(np.radians(m.dec)); dec = m.dec + m.dec_rate * dt / 3600.0
        g = allb[allb.ccd == ccd]
        if not len(g): continue
        d = np.hypot((((g.ra - ra + 180.0) % 360.0) - 180.0) * np.cos(np.radians(dec)), g.dec - dec) * 3600.0; j = d.idxmin()
        if best is None or d[j] < best[0]: best = (float(d[j]), j, ccd, ra, dec)
    row = dict(moon=m.name, ccd_expected=m.ccd, reduced=m.ccd in meta, pred_ra=best[3] if best else np.nan, pred_dec=best[4] if best else np.nan)
    if best and best[0] <= 3.0:
        r = allb.loc[best[1]]; row.update(found=True, sep_arcsec=best[0], sn=r.sn, sn1=r.sn1, sn2=r.sn2, mag=r.mag, ra=r.ra, dec=r.dec, d_ra_rate=r.ra_rate, d_dec_rate=r.dec_rate, passes=bool(r.sn >= T and r.half_ok))
        if best[1] in S.index: S.loc[best[1], "known"] = m.name; S.loc[best[1], "known_sep"] = best[0]
    else: row.update(found=False, sep_arcsec=best[0] if best else np.nan)
    rows.append(row)
K = pd.DataFrame(rows); K.to_csv("%s/B5_%s_known_moons.csv" % (W, night + TAG), index=False); say("\nknown moons (blind recovery; a match is the nearest merged 'bound' peak within 3 arcsec of the JPL position):"); say(K.round(3).to_string(index=False))
cfg = json.load(open("%s/B4/config_%s.json" % (W, night))); ee = np.array(cfg["eph"]); tref = float(np.median([m["tref_mjd"] for m in meta.values()])); nra = float(np.interp(tref, ee[:, 0], ee[:, 1])); ndec = float(np.interp(tref, ee[:, 0], ee[:, 2]))
GLARE = 5.0          # amendment B3: arcmin from Neptune
def inj_radec(r):
    m = meta[r.ccd]; A_ = np.array([[m["e1"][0], m["n1"][0]], [m["e1"][1], m["n1"][1]]]); en = np.linalg.solve(A_, [(r.x0 - m["nx"] / 2.0) * 2, (r.y0 - m["ny"] / 2.0) * 2]); return m["centre"][0] + en[0] / 3600.0 / np.cos(np.radians(m["centre"][1])), m["centre"][1] + en[1] / 3600.0
rd = np.array([inj_radec(r) for r in inj.itertuples()]); inj["rnep_arcmin"] = np.hypot((((rd[:, 0] - nra + 180.0) % 360.0) - 180.0) * np.cos(np.radians(ndec)), rd[:, 1] - ndec) * 60.0; ng = int((inj.rnep_arcmin < GLARE).sum()); inj = inj[inj.rnep_arcmin >= GLARE].reset_index(drop=True)
say("\ninjected sources inside the glare zone (not counted): %d" % ng)
inj["rec"] = (inj.sn >= T) & half_ok(inj.assign(f1=inj.sn1, f2=inj.sn2)) & (inj["cov"] >= MINCOV); inj["bin"] = (inj.mag * 4).round() / 4
E_ = inj.groupby("bin").agg(n=("rec", "size"), eff=("rec", "mean"), sn_med=("sn", "median")).reset_index(); E_.to_csv("%s/B5_%s_efficiency.csv" % (W, night + TAG), index=False)
def m50(g):
    e = g.groupby("bin").rec.mean(); top = e[e.index <= 24.5].mean() if (e.index <= 24.5).any() else e.max(); b = e[e < 0.5 * top]; return float(b.index.min()) if len(b) else np.nan, float(top)
mm, top = m50(inj); say("\ninjection efficiency (%d synthetic sources, %d CCDs), instrumental VR on the pipeline zero-point:" % (len(inj), inj.ccd.nunique())); say(E_.round(3).to_string(index=False))
say("plateau efficiency (VR <= 24.5) %.2f; efficiency falls below half of the plateau at VR = %.2f" % (top, mm))
per = pd.DataFrame([dict(ccd=c, m50=m50(g)[0], plateau=m50(g)[1], seeing=meta[c]["fwhm_arcsec"] if c in meta else np.nan) for c, g in inj.groupby("ccd")]); per.to_csv("%s/B5_%s_ccd_depth.csv" % (W, night + TAG), index=False)
say("per-CCD 50%% depth: median %.2f, range %.2f to %.2f" % (per.m50.median(), per.m50.min(), per.m50.max()))
S["rnep_arcmin"] = np.hypot((((S.ra - nra + 180.0) % 360.0) - 180.0) * np.cos(np.radians(ndec)), S.dec - ndec) * 60.0; S["glare"] = S.rnep_arcmin < GLARE
S.to_csv("%s/B5_%s_survivors.csv" % (W, night + TAG), index=False); P["mirror"][(P["mirror"].sn >= 5.5)].to_csv("%s/B5_%s_mirror_peaks.csv" % (W, night + TAG), index=False); P["off"][(P["off"].sn >= T) & P["off"].half_ok].to_csv("%s/B5_%s_off_survivors.csv" % (W, night + TAG), index=False)
say("\n'bound' survivors at T with the half-night test: %d, of which matched to known moons: %d" % (len(S), (S.known != "").sum()))
say("Neptune at the reference time: %.5f %.5f; survivors within %.0f arcmin of it (glare zone, not candidates): %d; outside and unmatched: %d" % (nra, ndec, GLARE, int(S.glare.sum()), int((~S.glare & (S.known == "")).sum())))
say(S[~S.glare].sort_values("sn", ascending=False)[["ccd", "x", "y", "ra", "dec", "sn", "sn1", "sn2", "mag", "ra_rate", "dec_rate", "nrates", "known", "rnep_arcmin"]].round(5).head(60).to_string(index=False))
say("glare-zone survivors: distance from Neptune %.1f to %.1f arcmin, S/N up to %.1f, CCDs %s" % ((S[S.glare].rnep_arcmin.min(), S[S.glare].rnep_arcmin.max(), S[S.glare].sn.max(), ",".join(sorted(S[S.glare].ccd.unique()))) if S.glare.any() else (np.nan, np.nan, np.nan, "-")))
say("\n'off' survivors (Neptune + 0.6 arcsec/h; trans-Neptunian objects and artefacts): %d" % ((P["off"].sn >= T) & P["off"].half_ok).sum())
