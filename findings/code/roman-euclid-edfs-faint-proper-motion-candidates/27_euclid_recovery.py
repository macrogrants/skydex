"""Field B blind recovery. (a) Every Gaia DR3 star inside the Roman footprint whose Gaia motion exceeds the 5-sigma
threshold of the search at its magnitude: is it in the matched table, is it clean, is it significant, and how well does
the motion agree. (b) SIMBAD proper-motion stars, white dwarfs, brown dwarfs and low-mass stars in the field.
usage: 27_euclid_recovery.py <name>   Output: work/pm/<name>/gaia_recovery.csv, simbad_field.csv, recovery.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
name = sys.argv[1]; O = W + "/" + name
T = pd.read_parquet(O + "/pm_all.parquet"); G = pd.read_csv(W + "/ext/gaia_%s.csv" % name); N = pd.read_csv(O + "/noise_model.csv")
M = pd.read_parquet(O + "/roman_master.parquet"); ra0, dec0 = M.ra0[0], M.dec0[0]; Mr = M[(M.nexp >= 2)].reset_index(drop=True)
tr = decyear(np.nanmedian(Mr.mjd)); base = float(np.nanmedian(T.base_yr))
out = []
# ---------- (a) Gaia ----------
g = G[G.pmra.notna()].copy(); g["gpm"] = np.hypot(g.pmra, g.pmdec)
cd = np.cos(np.radians(g.dec)); g["x"], g["y"] = tan_project(g.ra + g.pmra * (tr - 2016.0) / 3.6e6 / cd, g.dec + g.pmdec * (tr - 2016.0) / 3.6e6, ra0, dec0)
# threshold at the star's magnitude: 5 x galaxy scatter / baseline (G is used for the first-epoch magnitude; VIS - G is small for these stars)
g["thr"] = 5e3 * np.interp(g.phot_g_mean_mag, N.mag, N.s1d) / base
d, i = cKDTree(np.c_[Mr.xi, Mr.eta]).query(np.c_[g.x, g.y], distance_upper_bound=0.3)
g["in_roman"] = np.isfinite(d); ii = np.where(np.isfinite(d), i, 0); g["rid"] = np.where(g.in_roman, Mr.rid.values[ii], -1)
g["r_two_epochs"] = g.in_roman & (Mr.nep.values[ii] >= 2)
# footprint: inside the area with two Roman epochs (cell occupancy), whether or not the star itself was catalogued (saturation)
m2 = Mr[Mr.nep >= 2]; cells = set(zip((m2.xi // 30).astype(int), (m2.eta // 30).astype(int)))
g["in_fp"] = [(int(a // 30), int(b // 30)) in cells for a, b in zip(g.x, g.y)]
t = T.drop_duplicates("rid").set_index("rid")
for c in ["star", "pointlike", "used", "notie", "R1", "R2a", "R3", "R4", "R6", "E", "clean_star", "S", "pmx", "pmy", "pm", "mag"]: g["t_" + c] = t[c].reindex(g.rid.values).values
g["matched"] = g.t_S.notna()
hp = g[g.in_fp & (g.gpm >= g.thr)].copy()


def why(r):
    if not r.in_roman: return "no Roman object with >= 2 exposures at the predicted position (saturated in Roman, or lost)"
    if not r.matched: return "Roman object not paired with a Euclid source within 1 arcsec" + (" (motion x baseline > 1 arcsec)" if r.gpm * base > 1000 else "")
    w = [k for k in ["R1", "R2a", "R3", "R4", "R6", "E", "notie"] if r["t_" + k] == True]
    if r.t_star != True: w.append("not Euclid star class")
    if r.t_pointlike != True: w.append("not Roman point-like")
    if r.t_used != True: w.append("rule 1 (exposures/epochs)")
    if not w and r.t_S < 5: w.append("S < 5")
    return ",".join(w)


hp["why"] = [why(r) for _, r in hp.iterrows()]
hp["rec"] = (hp.t_clean_star == True) & (hp.t_S >= 5)
hp["dpm"] = np.hypot(hp.t_pmx - hp.pmra, hp.t_pmy - hp.pmdec)
hp[["source_id", "ra", "dec", "phot_g_mean_mag", "pmra", "pmdec", "gpm", "thr", "in_roman", "matched", "t_clean_star", "t_S", "t_pmx", "t_pmy", "dpm", "rec", "why"]].to_csv(O + "/gaia_recovery.csv", index=False)
out.append("(a) Gaia DR3 stars inside the two-epoch Roman footprint: %d with a motion; %d above the 5-sigma threshold at their magnitude (threshold %.0f-%.0f mas/yr)" % (g.in_fp.sum(), len(hp), hp.thr.min(), hp.thr.max()))
for lab, m in [("all magnitudes", hp.gpm > 0), ("G >= 17 (below Roman/Euclid saturation)", hp.phot_g_mean_mag >= 17), ("G >= 19", hp.phot_g_mean_mag >= 19)]:
    h = hp[m]
    out.append("   %-40s n %3d | Roman object %3d | paired %3d | clean %3d | recovered (clean, S>=5) %3d = %.2f" % (lab, len(h), h.in_roman.sum(), h.matched.sum(), (h.t_clean_star == True).sum(), h.rec.sum(), h.rec.mean() if len(h) else np.nan))
h = hp[hp.rec]
out.append("   recovered: |motion here - Gaia| median %.1f mas/yr, 90th pct %.1f, max %.1f; per-axis median difference (%.1f, %.1f); ratio of sizes median %.3f" % (
    h.dpm.median(), h.dpm.quantile(0.9), h.dpm.max(), (h.t_pmx - h.pmra).median(), (h.t_pmy - h.pmdec).median(), (h.t_pm / h.gpm).median()))
out.append("   reasons for the %d not recovered: %s" % ((~hp.rec).sum(), "; ".join("%s: %d" % (a, b) for a, b in hp.why[~hp.rec].value_counts().items())))
h = hp[(hp.t_clean_star == True)]
out.append("   among clean stars above threshold: %d of %d reach S >= 5" % (h.rec.sum(), len(h)))
# ---------- (b) SIMBAD ----------
x0, x1 = G.ra.min(), G.ra.max(); y0, y1 = G.dec.min(), G.dec.max()
q = ("SELECT main_id, otype, ra, dec, pmra, pmdec, pm_bibcode, sp_type FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), BOX('ICRS', %.3f, %.3f, %.3f, %.3f)) = 1 "
     "AND (otype IN ('BD*','BD?','WD*','WD?','LM*','LM?','PM*','HV*') OR sp_type LIKE 'L%%' OR sp_type LIKE 'T%%' OR sp_type LIKE 'D%%' OR sp_type LIKE 'sd%%')" % (0.5 * (x0 + x1), 0.5 * (y0 + y1), (x1 - x0), y1 - y0))
S = tap_sync("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", q, ctx="simbad_field_" + name); S.to_csv(O + "/simbad_field.csv", index=False)
c = tap_sync("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "SELECT COUNT(*) AS n FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), BOX('ICRS', %.3f, %.3f, %.3f, %.3f)) = 1" % (0.5 * (x0 + x1), 0.5 * (y0 + y1), (x1 - x0), y1 - y0), ctx="simbad_count_" + name)
out.append("(b) SIMBAD (Harvard mirror): %d objects of any type in the box (control that the query path works); %d proper-motion stars, white dwarfs, brown dwarfs, low-mass stars or L/T/D/sd types: %s" % (
    int(c.n[0]), len(S), S.otype.value_counts().to_dict() if len(S) else "{}"))
rows = []
for _, s in S.iterrows():
    best = None
    for ep in (2000.0, 2016.0):
        cdd = np.cos(np.radians(s.dec)); x, y = tan_project(s.ra + np.nan_to_num(s.pmra) * (tr - ep) / 3.6e6 / cdd, s.dec + np.nan_to_num(s.pmdec) * (tr - ep) / 3.6e6, ra0, dec0)
        dd = np.hypot(Mr.xi.values - x, Mr.eta.values - y); k = dd.argmin()
        if best is None or dd[k] < best[0]: best = (dd[k], k, (int(x // 30), int(y // 30)) in cells)
    r = dict(main_id=s.main_id, otype=s.otype, sp=s.sp_type, s_pmra=s.pmra, s_pmdec=s.pmdec, sep=best[0], in_fp=best[2], in_roman=best[0] < 1.0)
    if r["in_roman"] and Mr.rid.values[best[1]] in t.index:
        tt = t.loc[Mr.rid.values[best[1]]]; r.update(paired=True, clean=bool(tt.clean_star), S=tt.S, pmx=tt.pmx, pmy=tt.pmy, m1=tt.mag)
    rows.append(r)
SR = pd.DataFrame(rows)
if len(SR):
    SR.to_csv(O + "/simbad_recovery.csv", index=False); f = SR[SR.in_fp]
    out.append("   inside the Roman footprint: %d; Roman object within 1 arcsec: %d; paired: %d; clean: %d; S >= 5: %d" % (len(f), f.in_roman.sum(), f.get("paired", pd.Series(dtype=bool)).fillna(False).sum(),
               f.get("clean", pd.Series(dtype=bool)).fillna(False).sum(), (f.get("S", pd.Series(dtype=float)) >= 5).sum()))
    pd.set_option("display.width", 250); out.append(f.round(2).to_string())
open(O + "/recovery.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
