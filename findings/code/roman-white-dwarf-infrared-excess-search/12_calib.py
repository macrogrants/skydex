"""Calibration from ordinary field stars only (rules C0, C1, P4 with amendment A6). No white dwarf photometry is read here.
Inputs: work/wd/phot/shard_*.stars.parquet (psf S/N > 50 sources of every fetched non-crowded catalogue), 2MASS, Gaia DR3 and VISTA field stars, Kurucz colour terms.
Outputs in work/wd/: calib_flags.json and calib_flagbits.csv (flag bits, rule C0), calib_starlocus.parquet (per catalogue: stellar aper/psf ratios),
calib_bright.json (rule P4: saturation onset and bright limit per filter and MA table), calib_zp_bins.csv (residual against predicted magnitude),
calib_zp.csv (zero point per program, filter and MA table against 2MASS and Gaia, scatter between detectors, relative correction applied),
calib_zp_ref.json, calib_zp_vhs.csv and calib_zp_vhs_bins.csv (VISTA comparison), calib_zp_stars.parquet, figure calib_zp.png"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, glob, json, warnings, pyarrow as pa; warnings.simplefilter("ignore")
pa.set_cpu_count(1); pa.set_io_thread_count(1)
from scipy.spatial import cKDTree
from wdmodel import V2AB
def rsd(x): x = np.asarray(x, float); return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) else np.nan
SC = ["key", "x_psf", "y_psf", "ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "aper02_flux", "aper04_flux", "aper08_flux", "fwhm", "sharpness", "is_extended", "image_flags", "psf_flags", "warning_flags"]
S = pd.concat([pd.read_parquet(f, columns=SC) for f in sorted(glob.glob(W + "/phot/shard_*.stars.parquet"))], ignore_index=True); main_keys = set(S.key.unique())
xs = [pd.read_parquet(f, columns=SC) for f in sorted(glob.glob(W + "/phot/shardx_*.stars.parquet"))]      # catalogues fetched only for the rule S2 additions: their field stars calibrate them too
if xs: xs = pd.concat(xs, ignore_index=True); S = pd.concat([S, xs[~xs.key.isin(main_keys)]], ignore_index=True); del xs
S = S[np.isfinite(S.ra_psf) & np.isfinite(S.dec_psf) & (S.psf_flux > 0) & (S.psf_flux_err > 0)].reset_index(drop=True)
S["exp"] = S.key.str.slice(0, 25); S["det"] = S.key.str.slice(29, 31).astype(int); S["filt"] = S.key.str.slice(32, 36); S["prog"] = S.key.str.slice(1, 6).astype(int)
S["image_flags"] = S.image_flags.fillna(0).astype(np.int64); S["psf_flags"] = S.psf_flags.fillna(0).astype(np.int64); S["warning_flags"] = S.warning_flags.fillna(0).astype(np.int64)
print("star rows (S/N>50):", len(S), "catalogues:", S.key.nunique(), flush=True)
# ---------------- C0: repeatability by flag bit
cd = np.cos(np.radians(S.dec_psf.values)); S["cell"] = (np.floor(S.ra_psf.values * cd * 3600 / 0.3).astype(np.int64) * 4000000 + np.floor((S.dec_psf.values + 90) * 3600 / 0.3).astype(np.int64))
clean = (S.image_flags == 0) & (S.psf_flags == 0) & (S.is_extended == False) if S.is_extended.dtype == bool else (S.image_flags == 0) & (S.psf_flags == 0) & (S.is_extended.fillna(0) == 0)
S["clean"] = clean
g = S.groupby(["prog", "filt", "cell"]); S["ngrp"] = g.exp.transform("nunique"); T = S[S.ngrp >= 2].copy()
T["fc"] = np.where(T.clean, T.psf_flux, np.nan); gg = T.groupby(["prog", "filt", "cell"]); T["nclean"] = gg.fc.transform("count"); T["sumc"] = gg.fc.transform("sum"); T["medc"] = gg.fc.transform("median")
# reference = mean of the clean detections of the other exposures (leave-one-out for clean ones)
T["ref"] = np.where(T.clean, (T.sumc - T.psf_flux) / np.maximum(T.nclean - 1, 1), T.medc); T = T[((T.clean) & (T.nclean >= 2)) | ((~T.clean) & (T.nclean >= 1))]
T["lr"] = np.log(T.psf_flux / T.ref); T = T[np.isfinite(T.lr) & (np.abs(T.lr) < 1.0)]
base = T[T.clean]; rows = [dict(flag="none (clean)", bit=-1, n=len(base), median=float(np.median(base.lr)), rsd=float(rsd(base.lr)), frac_of_rows=float(S.clean.mean()))]
bad = {"image_flags": [], "psf_flags": []}; s0 = rsd(base.lr)
for col in ("image_flags", "psf_flags"):
    for b in range(0, 32):
        m = (T[col].values >> b) & 1 == 1; frac = float(((S[col].values >> b) & 1 == 1).mean())
        if frac == 0: continue
        only = m & ~T.clean.values; x = T.lr.values[only]
        r = dict(flag=col, bit=b, n=int(only.sum()), median=float(np.median(x)) if len(x) else np.nan, rsd=float(rsd(x)) if len(x) else np.nan, frac_of_rows=frac)
        r["bad"] = bool(len(x) >= 30 and (abs(np.expm1(r["median"])) > 0.02 or r["rsd"] > 2 * s0)); r["untested"] = bool(len(x) < 30)
        if r["bad"] or r["untested"]: bad[col].append(b)
        rows.append(r)
fb = pd.DataFrame(rows); fb.to_csv(W + "/calib_flagbits.csv", index=False); print(fb.to_string()); print("bad or untested bits (rejected):", bad, "clean repeatability rsd %.4f" % s0)
json.dump(dict(bad_bits=bad, clean_rsd=float(s0), note="a bit is rejected if bad (median ratio off by >2% or scatter >2x clean) or untested (<30 repeat detections carrying it)"), open(W + "/calib_flags.json", "w"), indent=1)
def good(df):
    ok = np.ones(len(df), bool)
    for col in ("image_flags", "psf_flags"):
        v = df[col].fillna(0).astype(np.int64).values
        for b in bad[col]: ok &= ((v >> b) & 1) == 0
    return ok
S["good"] = good(S); ext = S.is_extended.fillna(False).astype(bool)
# ---------------- star locus per catalogue (for veto V2)
P = S[S.good & ~ext].copy(); P["q04"] = P.aper04_flux / P.psf_flux; P["q08"] = P.aper08_flux / P.psf_flux; P["q02"] = P.aper02_flux / P.psf_flux
loc = P.groupby("key").agg(n=("q04", "size"), q02=("q02", "median"), q04=("q04", "median"), q08=("q08", "median"), q04_rsd=("q04", rsd), q08_rsd=("q08", rsd), sharp=("sharpness", "median"), sharp_rsd=("sharpness", rsd), fwhm=("fwhm", "median")).reset_index()
loc.to_parquet(W + "/calib_starlocus.parquet"); print("star locus: catalogues", len(loc), "median q04 %.3f q08 %.3f, median rsd q04 %.3f" % (loc.q04.median(), loc.q08.median(), loc.q04_rsd.median()))
print(P.groupby("filt").agg(q02=("q02", "median"), q04=("q04", "median"), q08=("q08", "median"), sharp=("sharpness", "median"), fwhm=("fwhm", "median")).to_string())
# ---------------- C1 / P4 (amendment A6): field stars against Gaia, 2MASS and VISTA with Kurucz colour terms, binned in PREDICTED magnitude
K = pd.read_csv(W + "/star_grid.csv"); K = K[(K.logg == 4.5) & (K.mh == 0)].sort_values("teff")
jk = (K.J2 - V2AB["J2"]) - (K.K2 - V2AB["K2"]); bprp = (K.BP - V2AB["BP"]) - (K.RP - V2AB["RP"])
def cterm(colour_obs, colour_mod, y):
    o = np.argsort(colour_mod.values); return np.interp(colour_obs, colour_mod.values[o], y.values[o])
def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec); return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
meta = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(W + "/phot/shard*.meta.parquet"))], ignore_index=True); meta = meta[meta.status == "OK"].drop_duplicates("key").set_index("key")
TM = pd.read_parquet(W + "/ext/tmass.parquet"); GA = pd.read_parquet(W + "/ext/gaia_field.parquet")
Q = S[S.good & ~ext].copy(); del S
Q["m"] = abmag(Q.psf_flux); Q["ma"] = meta.ma_table.reindex(Q.key.values).values; Q["exptime"] = meta.exptime.reindex(Q.key.values).values; xyz = unit(Q.ra_psf.values, Q.dec_psf.values)
d, j = cKDTree(unit(TM.ra.values, TM.dec.values)).query(xyz, distance_upper_bound=2 * np.sin(np.radians(1.0 / 3600) / 2)); hit = np.isfinite(d); jj = np.where(hit, j, 0)
for c in ("j_m", "h_m", "k_m"): Q[c] = np.where(hit, TM[c].values[jj], np.nan)
pq_ = TM.ph_qual.astype(str).values[jj]; cc = TM.cc_flg.astype(str).values[jj]; q2 = hit & np.isin(np.array([x[0] for x in pq_]), ["A", "B"]) & np.isin(np.array([x[1] if len(x) > 1 else "X" for x in pq_]), ["A", "B"]) & np.isin(np.array([x[2] if len(x) > 2 else "X" for x in pq_]), ["A", "B"]) & (cc == "000")
ep = 2026.9; gra = GA.ra.values + np.nan_to_num(GA.pmra.values) * (ep - 2016.0) / 3.6e6 / np.cos(np.radians(GA.dec.values)); gde = GA.dec.values + np.nan_to_num(GA.pmdec.values) * (ep - 2016.0) / 3.6e6
d2, j2 = cKDTree(unit(gra, gde)).query(xyz, distance_upper_bound=2 * np.sin(np.radians(0.3 / 3600) / 2)); hit2 = np.isfinite(d2); jj2 = np.where(hit2, j2, 0)
for c, src in (("G", "phot_g_mean_mag"), ("BP", "phot_bp_mean_mag"), ("RP", "phot_rp_mean_mag"), ("ruwe", "ruwe")): Q[c] = np.where(hit2, GA[src].values[jj2], np.nan)
print("stars (good flags, not extended): %d; matched to 2MASS: %d (quality AAA/B, cc 000: %d); to Gaia: %d" % (len(Q), hit.sum(), q2.sum(), hit2.sum()), flush=True)
Q["jk"] = Q.j_m - Q.k_m; Q["bprp"] = Q.BP - Q.RP; qg = hit2 & Q.bprp.between(0.5, 1.8).values & (Q.ruwe.values < 1.4)
# predictions: Gaia-based for every filter (G, or RP for F087, plus the Kurucz colour term in BP-RP); 2MASS-based for the infrared filters
Q["pred_g"] = np.nan; Q["pred_2"] = np.nan; Q["ref2"] = ""
for f in FILTS:
    m = (Q.filt.values == f) & qg; mb = "RP" if f == "f087" else "G"
    Q.loc[m, "pred_g"] = Q.loc[m, mb] + V2AB[mb] + cterm(Q.loc[m, "bprp"], bprp, K[f.upper()] - K[mb])
ref = {"f129": ("J2", "j_m"), "f158": ("H2", "h_m"), "f213": ("K2", "k_m"), "f106": ("J2", "j_m"), "f184": ("H2", "h_m"), "f146": ("H2", "h_m")}
for f, (mb, col) in ref.items():
    m = (Q.filt.values == f) & q2 & Q.jk.between(0.2, 0.95).values
    Q.loc[m, "pred_2"] = Q.loc[m, col] + V2AB[mb] + cterm(Q.loc[m, "jk"], jk, K[f.upper()] - K[mb]); Q.loc[m, "ref2"] = "2MASS " + col[0].upper()
Q["dm_g"] = Q.m - Q.pred_g; Q["dm_2"] = Q.m - Q.pred_2
# ---- P4: bright limit per filter and MA table, from the Gaia-based prediction (it reaches from AB 10 to 19)
bins = []; bright = {}
for (f, ma), t in Q[np.isfinite(Q.dm_g)].groupby(["filt", "ma"]):
    pl_ = t.dm_g[t.pred_g.between(15, 18)]
    if len(pl_) < 30: continue
    plateau = float(np.median(pl_)); lim = None; lowest = None
    for a in np.arange(14.5, 9.4, -0.5):
        x = t.dm_g[(t.pred_g >= a) & (t.pred_g < a + 0.5)]
        if len(x) < 10: continue
        med = float(np.median(x)); se = 1.2533 * rsd(x) / np.sqrt(len(x)); bins.append(dict(filt=f, ma=ma, pred_lo=a, n=len(x), median_dm=med, rsd=float(rsd(x)), plateau=plateau)); lowest = a
        if lim is None and abs(med - plateau) > max(0.05, 3 * se): lim = a + 0.5
    for a in np.arange(15.0, 20.1, 0.5):
        x = t.dm_g[(t.pred_g >= a) & (t.pred_g < a + 0.5)]
        if len(x) >= 10: bins.append(dict(filt=f, ma=ma, pred_lo=a, n=len(x), median_dm=float(np.median(x)), rsd=float(rsd(x)), plateau=plateau))
    onset = lim if lim is not None else (lowest if lowest is not None else 15.0)
    bright["%s|%s" % (f, ma)] = dict(onset_ab=float(onset), bright_limit_ab=float(onset + 0.5), plateau=plateau, found_departure=lim is not None, brightest_bin_tested=float(lowest) if lowest is not None else None)
BL = {f: max(v["bright_limit_ab"] for k, v in bright.items() if k.startswith(f + "|")) for f in FILTS if any(k.startswith(f + "|") for k in bright)}
for f, v in BL.items(): bright[f] = dict(bright_limit_ab=v)
json.dump(bright, open(W + "/calib_bright.json", "w"), indent=1); pd.DataFrame(bins).sort_values(["filt", "ma", "pred_lo"]).to_csv(W + "/calib_zp_bins.csv", index=False)
print("P4 bright limits per filter (AB, the faintest over MA tables, 0.5 mag margin included):", BL)
# ---- zero points per (program, filter, MA table)
rows = []
for (p, f, ma), t in Q.groupby(["prog", "filt", "ma"]):
    r = dict(prog=p, filt=f, ma=ma, n_catalogues=int(t.key.nunique()), exptime=float(t.exptime.median()))
    for tag, dcol, pcol, hi in (("2mass", "dm_2", "pred_2", 17.0), ("gaia", "dm_g", "pred_g", 18.5)):
        u = t[np.isfinite(t[dcol]) & (t[pcol] >= BL.get(f, 14.0)) & (t[pcol] <= hi)]
        if len(u) >= 5:
            med = np.median(u[dcol]); u = u[np.abs(u[dcol] - med) < 0.3]
        if len(u) >= 5:
            ns = int(u.cell.nunique()); r.update({"zp_" + tag: float(np.median(u[dcol])), "rsd_" + tag: float(rsd(u[dcol])), "n_" + tag: len(u), "nstar_" + tag: ns, "se_" + tag: float(1.2533 * rsd(u[dcol]) / np.sqrt(ns))})
            dd = u.groupby("det")[dcol].agg(["median", "size"]); dd = dd[dd["size"] >= 20]
            if len(dd) >= 6: r["det_rsd_" + tag] = float(rsd(dd["median"])); r["det_range_" + tag] = float(dd["median"].max() - dd["median"].min())
    rows.append(r)
zp = pd.DataFrame(rows)
for c in ("zp_2mass", "nstar_2mass", "zp_gaia", "nstar_gaia", "se_2mass", "se_gaia"):
    if c not in zp: zp[c] = np.nan
def wmed(v, w):
    ok = np.isfinite(v) & (w > 0); v = v[ok]; w = w[ok]
    if not len(v): return np.nan
    o = np.argsort(v); cw = np.cumsum(w[o]); return float(v[o][np.searchsorted(cw, 0.5 * cw[-1])])
zp["corr"] = 0.0; zp["corr_source"] = "none"; zp["corr_err"] = np.nan; refs = {}
for f, t in zp.groupby("filt"):
    use2 = f not in ("f062", "f087"); r2 = wmed(t.zp_2mass.values, t.n_catalogues.values.astype(float) * (t.nstar_2mass.fillna(0).values >= 20)) if use2 else np.nan
    rg = wmed(t.zp_gaia.values, t.n_catalogues.values.astype(float) * (t.nstar_gaia.fillna(0).values >= 20)); refs[f] = dict(ref_2mass=r2, ref_gaia=rg)
    for i, r in t.iterrows():
        if use2 and r.nstar_2mass >= 20 and np.isfinite(r2): zp.loc[i, ["corr", "corr_source", "corr_err"]] = [r.zp_2mass - r2, "2MASS", r.se_2mass]
        elif r.nstar_gaia >= 20 and np.isfinite(rg): zp.loc[i, ["corr", "corr_source", "corr_err"]] = [r.zp_gaia - rg, "Gaia" if not use2 else "Gaia colour", r.se_gaia]
zp.to_csv(W + "/calib_zp.csv", index=False); json.dump(refs, open(W + "/calib_zp_ref.json", "w"), indent=1)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); print(zp.round(3).to_string()); print("reference zero points per filter (Roman - predicted, mag):", {f: {k: round(v, 3) for k, v in d.items()} for f, d in refs.items()})
print("relative corrections applied: per filter rsd and range over groups"); print(zp[zp.corr_source != "none"].groupby("filt")["corr"].agg(["size", rsd, "min", "max"]).round(3).to_string())
# ---- amendment A7: zero point per catalogue (exposure x detector), because the zero point changes between visits and exposures of the same program
# field term: the Gaia-colour prediction against the 2MASS-based one for the same stars (a property of the stars and the colour relation, not of Roman),
# per sky cell of 0.4 deg and filter; fallback per program and filter, then per filter
Q["visit"] = Q.key.str.slice(0, 19); jd = np.floor((Q.dec_psf.values + 90) / 0.4).astype(int); st_ = 0.4 / np.cos(np.radians((jd + 0.5) * 0.4 - 90)); Q["sky"] = jd * 100000 + np.floor(Q.ra_psf.values / st_).astype(int)
both = Q[np.isfinite(Q.dm_g) & np.isfinite(Q.dm_2) & (Q.pred_2 >= Q.filt.map(BL).fillna(14.0)) & (Q.pred_2 <= 17.0)].drop_duplicates(["filt", "cell"]).copy(); both["t"] = both.dm_2 - both.dm_g; both = both[np.abs(both.t - both.groupby("filt").t.transform("median")) < 0.4]
ft_cell = both.groupby(["sky", "filt"]).t.agg(["median", "size", rsd]); ft_cell = ft_cell[ft_cell["size"] >= 15]; ft_prog = both.groupby(["prog", "filt"]).t.agg(["median", "size", rsd]); ft_prog = ft_prog[ft_prog["size"] >= 15]; ft_filt = both.groupby("filt").t.agg(["median", "size", rsd])
print("field term (2MASS-based minus Gaia-colour prediction residual), per filter:"); print(ft_filt.round(3).to_string()); print("spread of the field term between sky cells:"); print(ft_cell.reset_index().groupby("filt")["median"].agg(["size", rsd, "min", "max"]).round(3).to_string())
def field_term(sky, prog, f):
    if f in ("f062", "f087"): return 0.0, 0.0, "direct"
    if (sky, f) in ft_cell.index: r = ft_cell.loc[(sky, f)]; return float(r["median"]), float(1.2533 * r["rsd"] / np.sqrt(r["size"])), "cell"
    if (prog, f) in ft_prog.index: r = ft_prog.loc[(prog, f)]; return float(r["median"]), 0.03, "program"
    if f in ft_filt.index: return float(ft_filt.loc[f, "median"]), 0.04, "filter"
    return np.nan, np.nan, "none"
U = Q[np.isfinite(Q.dm_g) & (Q.pred_g >= Q.filt.map(BL).fillna(14.0)) & (Q.pred_g <= 18.5)].copy(); U = U[np.abs(U.dm_g - U.groupby(["prog", "filt", "ma"]).dm_g.transform("median")) < 0.6]
def agg(keys): g = U.groupby(keys).dm_g.agg(["median", "size", rsd]); return g[g["size"] >= 8]
z_cat = agg("key"); z_exp = agg(["exp", "filt"]); z_vis = agg(["visit", "filt"]); z_grp = agg(["prog", "filt", "ma"]); crow = []
for key, m_ in meta.iterrows():
    if m_.prog in (1006, 1008, 1018, 1019, 1028, 1029, 1032, 1041, 1047, 1053, 1054, 1055, 1059, 1060): continue
    f = m_.filt; v = np.array(m_.s_region.replace("POLYGON ICRS", "").split(), float).reshape(-1, 2); ra0, de0 = v[:, 0].mean(), v[:, 1].mean(); jd0 = int(np.floor((de0 + 90) / 0.4)); sky = jd0 * 100000 + int(np.floor(ra0 / (0.4 / np.cos(np.radians((jd0 + 0.5) * 0.4 - 90)))))
    for level, tab, k in (("catalogue", z_cat, key), ("exposure", z_exp, (m_.exp, f)), ("visit", z_vis, (key[:19], f)), ("group", z_grp, (m_.prog, f, m_.ma_table))):
        if k in tab.index: r = tab.loc[k]; break
    else: crow.append(dict(key=key, prog=m_.prog, filt=f, ma=m_.ma_table, level="none", zp=np.nan, zp_err=np.nan, n=0, field_level="none")); continue
    ft, fe, fl_ = field_term(sky, m_.prog, f)
    crow.append(dict(key=key, prog=m_.prog, filt=f, ma=m_.ma_table, level=level if np.isfinite(ft) else "none", zp=float(r["median"]) + ft, zp_err=float(np.hypot(1.2533 * r["rsd"] / np.sqrt(r["size"]), fe)), n=int(r["size"]), zp_gaia=float(r["median"]), field_term=ft, field_level=fl_))
# amendment A8: the reference is taken from catalogues with their own measurement, program 1087 left out
ZC = pd.DataFrame(crow); refz = ZC[(ZC.level == "catalogue") & (ZC.prog != 1087)].groupby("filt").zp.median().to_dict(); ZC["corr"] = np.where(ZC.level != "none", ZC.zp - ZC.filt.map(refz), 0.0); ZC.to_parquet(W + "/calib_zp_cat.parquet")
json.dump(dict(reference_zp_per_filter=refz), open(W + "/calib_zp_cat_ref.json", "w"), indent=1)
print("per-catalogue zero points: reference (median over catalogues) per filter:", {k: round(v, 3) for k, v in refz.items()}); print(ZC.groupby(["filt", "level"]).size().unstack(fill_value=0).to_string())
print("per-catalogue correction: distribution per filter"); print(ZC[ZC.level != "none"].groupby("filt")["corr"].agg(["size", rsd, lambda x: x.quantile(0.01), lambda x: x.quantile(0.99), "min", "max"]).round(3).to_string()); print("median error of a catalogue zero point:", ZC[ZC.level != "none"].groupby("filt").zp_err.median().round(3).to_dict())
vs = ZC[ZC.level != "none"].assign(visit=ZC.key.str.slice(0, 19)).groupby(["prog", "filt", "visit"]).zp.median().reset_index().groupby(["prog", "filt"]).zp.agg(n_visits="size", lo="min", hi="max").reset_index(); vs["range"] = vs.hi - vs.lo; vs.to_csv(W + "/calib_zp_visits.csv", index=False)
print("largest visit-to-visit zero point ranges:"); print(vs.sort_values("range", ascending=False).head(15).round(3).to_string())
# flag bits against the Gaia prediction (a bit a star carries in every exposure cannot be tested by repeatability)
fbrows = []; tt = Q[np.isfinite(Q.dm_g) & (Q.pred_g > Q.filt.map(BL).fillna(14.0)) & (Q.pred_g < 18.5)]; plat = tt.groupby(["filt", "ma"]).dm_g.transform("median"); res_ = (tt.dm_g - plat).values
for col in ("image_flags", "psf_flags"):
    v = tt[col].values
    for b in range(32):
        m = (v >> b) & 1 == 1
        if m.sum() >= 30: fbrows.append(dict(flag=col, bit=b, n=int(m.sum()), median_dm_minus_group=float(np.median(res_[m])), rsd=float(rsd(res_[m]))))
m = (tt.image_flags.values == 0) & (tt.psf_flags.values == 0); fbrows.append(dict(flag="none", bit=-1, n=int(m.sum()), median_dm_minus_group=float(np.median(res_[m])) if m.any() else np.nan, rsd=float(rsd(res_[m])) if m.any() else np.nan))
pd.DataFrame(fbrows).to_csv(W + "/calib_flagbits_vs_gaia.csv", index=False); print("flag bits against the Gaia prediction (stars between the bright limit and AB 18.5):"); print(pd.DataFrame(fbrows).round(3).to_string())
# VISTA Hemisphere Survey (deeper than 2MASS; southern fields): reported
if os.path.exists(W + "/ext/vhs.parquet"):
    VH = pd.read_parquet(W + "/ext/vhs.parquet"); d3, j3 = cKDTree(unit(VH.RA2000.values, VH.DEC2000.values)).query(xyz, distance_upper_bound=2 * np.sin(np.radians(0.5 / 3600) / 2)); hit3 = np.isfinite(d3); j3 = np.where(hit3, j3, 0)
    jkv_mod = (K.JV - V2AB["JV"]) - (K.KV - V2AB["KV"]); QV = []
    for f, (mb, col) in {"f129": ("JV", "JAPERMAG3"), "f158": ("HV", "HAPERMAG3"), "f213": ("KV", "KSAPERMAG3"), "f106": ("YV", "YAPERMAG3")}.items():
        mag = np.where(hit3, VH[col].values[j3], np.nan); er = np.where(hit3, VH[col + "ERR"].values[j3], np.nan); cls = np.where(hit3, VH.MERGEDCLASS.values[j3], 0); jkv = np.where(hit3, VH.JAPERMAG3.values[j3] - VH.KSAPERMAG3.values[j3], np.nan)
        m = (Q.filt.values == f) & hit3 & np.isfinite(mag) & (mag > 0) & (er < 0.05) & (cls == -1)
        if not m.any(): continue
        ct = cterm(np.where(np.isfinite(jkv[m]) & (jkv[m] > 0.2) & (jkv[m] < 0.95), jkv[m], 0.5), jkv_mod, K[f.upper()] - K[mb]); t = Q[m].copy(); t["pred_v"] = mag[m] + V2AB[mb] + ct; t["dm_v"] = t.m - t.pred_v; QV.append(t)
    if QV:
        QV = pd.concat(QV); QV = QV[(QV.pred_v > QV.filt.map(BL).fillna(14.0)) & (np.abs(QV.dm_v) < 0.5)]
        vz = QV.groupby(["prog", "filt", "ma"]).agg(n=("dm_v", "size"), n_stars=("cell", "nunique"), zp_vhs=("dm_v", "median"), rsd=("dm_v", rsd), pred_min=("pred_v", "min"), pred_max=("pred_v", "max")).reset_index(); vz.to_csv(W + "/calib_zp_vhs.csv", index=False); print("VISTA (VHS) comparison:"); print(vz.round(3).to_string())
        vb = QV.assign(mbin=np.floor(QV.pred_v * 2) / 2).groupby(["filt", "mbin"]).agg(n=("dm_v", "size"), median_dm=("dm_v", "median"), rsd=("dm_v", rsd)).reset_index(); vb = vb[vb.n >= 15]; vb.to_csv(W + "/calib_zp_vhs_bins.csv", index=False); print(vb.round(3).to_string())
Q[np.isfinite(Q.dm_g) | np.isfinite(Q.dm_2)][["key", "prog", "filt", "ma", "det", "ra_psf", "dec_psf", "m", "pred_g", "pred_2", "dm_g", "dm_2", "exptime", "jk", "bprp", "x_psf", "y_psf"]].to_parquet(W + "/calib_zp_stars.parquet")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fl = [f for f in FILTS if f in set(Q.filt)]; fig, ax = plt.subplots(len(fl), 1, figsize=(8, 2.1 * len(fl)), sharex=True); B = pd.DataFrame(bins)
for a, f in zip(np.atleast_1d(ax), fl):
    t = Q[(Q.filt == f) & np.isfinite(Q.dm_g)]; t = t.iloc[::max(1, len(t) // 20000)]; a.plot(t.pred_g, t.dm_g, ",", color="0.6"); a.axhline(0, color="k", lw=0.5); a.set_ylim(-0.5, 1.0); a.set_ylabel("%s\nRoman - predicted (mag)" % f.upper(), fontsize=8)
    for c, tt in B[B.filt == f].groupby("ma"): tt = tt.sort_values("pred_lo"); a.plot(tt.pred_lo + 0.25, tt.median_dm, "o-", ms=2, lw=0.7, label=str(c))
    if f in BL: a.axvline(BL[f], color="r", lw=0.8, ls="--")
    a.legend(fontsize=5, ncol=6, loc="upper right")
np.atleast_1d(ax)[-1].set_xlabel("predicted AB magnitude (Gaia G or RP + Kurucz colour term in BP-RP)"); fig.tight_layout(); fig.savefig(W + "/calib_zp.png", dpi=110)
