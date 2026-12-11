"""Pre-event baseline of S00200 from the VVV/VVVX VIRAC2 time series (ESO catalogue TAP; files written by
23_s00200_archives.py step A): Ks light curve 2010-2019 of the VIRAC2 source at the position, its scatter relative to
comparison stars of similar Ks within 90", seasonal medians, periodic-signal limits, and the astrometric identity of
the source (VIRAC2 position propagated with its proper motion to the Roman epoch).
If forced_S00200.npz exists (24_forced_phot.py), the Roman 0.4" aperture magnitudes are tied to VIRAC2 Ks / H with the
stars around the target, giving the magnification of each Roman F213 / F158 epoch relative to the 2010-2019 baseline.
Output: work/bulge/s00200/virac_baseline.json, virac_lc_S00200.csv, virac_baseline.png, virac_roman_calib.csv"""
import os, sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT = os.path.join(WORK, "s00200"); EXT = os.path.join(OUT, "ext")
RA0, DEC0 = 266.753121, -28.903165
L = pd.read_csv(os.path.join(EXT, "virac2_lc.csv")); S = pd.read_csv(os.path.join(EXT, "virac2_sources_90as.csv"))
L["filter"] = L["filter"].astype(str).str.strip()
tid = int(S.sourceid.iloc[0]); res = dict(virac2_sourceid=tid, sep_arcsec=float(S.sep.iloc[0]))
K = L[(L["filter"] == "Ks") & (L.phot_flag == 0)].copy()
K["night"] = np.floor(K.mjdobs + 0.5).astype(int)
K["season"] = np.floor((K.mjdobs - 55197 - 0) / 365.25).astype(int) + 2010          # calendar year (bulge season Mar-Oct)


def stats(g):
    m = g.mag.values; t = g.mjdobs.values
    med = np.median(m); mad = 1.4826 * np.median(np.abs(m - med))
    nb = g.groupby("night").mag.median(); sb = g.groupby("season").mag.agg(["median", "size"]); sb = sb[sb["size"] >= 5]["median"]
    chi = np.mean(((m - med) / np.maximum(g.emag.values, 0.01)) ** 2)
    slope = np.polyfit((t - t.mean()) / 365.25, m, 1)[0] if len(m) > 10 else np.nan
    return dict(n=len(m), median=med, mean=m.mean(), std=m.std(), mad=mad, p2=np.percentile(m, 2), p98=np.percentile(m, 98), night_rms=nb.std(), night_min=nb.min(), night_max=nb.max(), nnight=len(nb),
                season_range=(sb.max() - sb.min()) if len(sb) > 1 else np.nan, nseason=len(sb), rchi2=chi, slope_mag_per_yr=slope, med_err=np.median(g.emag))


def ls_amp(g, periods):
    """Largest best-fit sinusoid semi-amplitude and chi2 improvement over a period grid (least squares, per-night medians)."""
    nb = g.groupby("night").agg(t=("mjdobs", "mean"), m=("mag", "median"), n=("mag", "size")); t = nb.t.values; m = nb.m.values - np.median(nb.m.values)
    s0 = np.sum(m ** 2); best = (0, 0, 0)
    for P in periods:
        A = np.c_[np.ones(len(t)), np.sin(2 * np.pi * t / P), np.cos(2 * np.pi * t / P)]
        c, r = np.linalg.lstsq(A, m, rcond=None)[:2]
        s1 = float(r[0]) if len(r) else np.sum((m - A @ c) ** 2)
        pw = 1 - s1 / s0
        if pw > best[0]:
            best = (pw, P, np.hypot(c[1], c[2]))
    return best


T = K[K.sourceid == tid]
st = stats(T); res["target"] = {k: float(v) for k, v in st.items()}
T[["mjdobs", "mag", "emag", "seeing", "chi", "ambiguous_match"]].to_csv(os.path.join(OUT, "virac_lc_S00200.csv"), index=False)
src = S.set_index("sourceid")
comp_ids = [i for i in K.sourceid.unique() if i != tid and src.loc[i, "sep"] > 3 and abs(src.loc[i, "phot_ks_mean_mag"] - src.loc[tid, "phot_ks_mean_mag"]) < 0.4]
rows = []
periods = np.exp(np.linspace(np.log(20), np.log(2500), 220))
rng = np.random.default_rng(1)
sub = set(rng.choice(comp_ids, min(300, len(comp_ids)), replace=False))
for i, g in K[K.sourceid.isin(comp_ids)].groupby("sourceid"):
    if len(g) < 100:
        continue
    d = stats(g); d["sourceid"] = i
    if i in sub:
        d["ls_power"], d["ls_period"], d["ls_amp"] = ls_amp(g, periods)
    rows.append(d)
Cst = pd.DataFrame(rows); Cst.to_csv(os.path.join(OUT, "virac_comparison_stats.csv"), index=False)
tp = ls_amp(T, periods)
res["n_comparison"] = len(Cst)
res["comparison_median"] = {k: float(np.nanmedian(Cst[k])) for k in ("std", "mad", "night_rms", "season_range", "rchi2", "med_err")}
res["target_percentile_among_comparison"] = {k: float((Cst[k] < st[k]).mean() * 100) for k in ("std", "mad", "night_rms", "season_range", "rchi2")}
res["target_ls"] = dict(power=float(tp[0]), period_d=float(tp[1]), semi_amp_mag=float(tp[2]), percentile_power=float((Cst.ls_power.dropna() < tp[0]).mean() * 100),
                        comparison_power_median=float(Cst.ls_power.median()), comparison_power_p95=float(Cst.ls_power.quantile(0.95)), comparison_amp_p95=float(Cst.ls_amp.quantile(0.95)))
sb = T.groupby("season").mag.agg(["median", "std", "size"]); res["target_seasons"] = {int(k): [float(v["median"]), float(v["std"]), int(v["size"])] for k, v in sb.iterrows()}
nb = T.groupby("night").agg(t=("mjdobs", "mean"), m=("mag", "median"), n=("mag", "size"), e=("emag", "median"))
res["brightest_night"] = dict(mjd=float(nb.t[nb.m.idxmin()]), mag=float(nb.m.min()), n=int(nb.n[nb.m.idxmin()]), below_median_mag=float(st["median"] - nb.m.min()))
res["nights_brighter_than_0.15mag"] = int((nb.m < st["median"] - 0.15).sum()); res["nights_fainter_than_0.15mag"] = int((nb.m > st["median"] + 0.15).sum())
for b in ("H", "J", "Z", "Y"):
    g = L[(L["filter"] == b) & (L.sourceid == tid)]
    res["target_" + b] = dict(n=len(g), median=float(g.mag.median()) if len(g) else None, std=float(g.mag.std()) if len(g) > 1 else None, mjd_range=[float(g.mjdobs.min()), float(g.mjdobs.max())] if len(g) else None)
# astrometry: VIRAC2 position (epoch 2014.0, ICRS) propagated to 2026.75 against the Roman position
r = src.loc[tid]; dt = 2026.75 - 2014.0
ra_p = r.ra + r.pmra * dt / 3.6e6 / np.cos(np.radians(r.de)); de_p = r.de + r.pmde * dt / 3.6e6
res["astrometry"] = dict(virac_ra=float(r.ra), virac_dec=float(r.de), pmra=float(r.pmra), pmra_err=float(r.pmra_error), pmdec=float(r.pmde), pmdec_err=float(r.pmde_error),
                         offset_2014_arcsec=[float((RA0 - r.ra) * np.cos(np.radians(DEC0)) * 3600), float((DEC0 - r.de) * 3600)],
                         offset_propagated_2026_arcsec=[float((RA0 - ra_p) * np.cos(np.radians(DEC0)) * 3600), float((DEC0 - de_p) * 3600)], pm_shift_err_arcsec=float(np.hypot(r.pmra_error, r.pmde_error) * dt / 1e3))
near = S[(S.sep > 0.3) & (S.sep < 2.0)]
res["virac_neighbours_within_2as"] = [dict(sourceid=int(n.sourceid), sep=float(n.sep), dE=float((n.ra - r.ra) * np.cos(np.radians(DEC0)) * 3600), dN=float((n.de - r.de) * 3600), Ks=float(n.phot_ks_mean_mag), H=float(n.phot_h_mean_mag)) for n in near.itertuples()]
# ---- Roman vs VIRAC2 calibration with the stars around the target
fz = os.path.join(OUT, "forced_S00200.npz")
if os.path.exists(fz):
    Z = np.load(fz, allow_pickle=True); O = pd.read_csv(os.path.join(OUT, "forced_S00200.csv"))
    M = Z["M"]; inner = Z["inner"]; it = int(Z["it"]); F04 = Z["F04"]; filt = Z["filt"]; mjd = Z["mjd"]
    c0 = np.cos(np.radians(DEC0))
    # VIRAC positions propagated to 2026.75 in the master tangent frame
    Sx = (S.ra + S.pmra.fillna(0) * dt / 3.6e6 / np.cos(np.radians(S.de)) - RA0) * c0 * 3600; Sy = (S.de + S.pmde.fillna(0) * dt / 3.6e6 - DEC0) * 3600
    from scipy.spatial import cKDTree
    tr = cKDTree(np.c_[Sx, Sy]); d, j = tr.query(M[inner], distance_upper_bound=0.15)
    ok = np.isfinite(d)
    off = np.median(M[inner][ok] - np.c_[Sx, Sy][j[ok]], 0)
    d, j = tr.query(M[inner] - off, distance_upper_bound=0.12); ok = np.isfinite(d)
    res["astrometry"]["roman_minus_virac_frame_offset_arcsec"] = [float(off[0]), float(off[1])]; res["astrometry"]["n_frame_stars"] = int(ok.sum())
    kt = int(np.nonzero(inner == it)[0][0])
    res["astrometry"]["target_offset_after_frame_arcsec"] = [float(M[it][0] - off[0] - Sx[j[kt]]), float(M[it][1] - off[1] - Sy[j[kt]])] if ok[kt] else None
    resid = np.hypot(*(M[inner][ok] - off - np.c_[Sx, Sy][j[ok]]).T); res["astrometry"]["frame_star_offset_median_arcsec"] = float(np.median(resid)); res["astrometry"]["frame_star_offset_p90_arcsec"] = float(np.percentile(resid, 90))
    # isolation in the Roman master list: no other master star within 0.9" brighter than 10% of the star
    Mf = Z["Mflux"]; tm = cKDTree(M); iso = np.zeros(len(inner), bool)
    for q, i in enumerate(inner):
        nb_ = [k for k in tm.query_ball_point(M[i], 0.9) if k != i]
        iso[q] = all(not (Mf[k] > 0.1 * Mf[i]) for k in nb_)
    rows = []
    for band, vcol, rf in (("Ks", "phot_ks_mean_mag", "F213"), ("H", "phot_h_mean_mag", "F158"), ("H", "phot_h_mean_mag", "F184"), ("H", "phot_h_mean_mag", "F146"), ("J", "phot_j_mean_mag", "F129"), ("J", "phot_j_mean_mag", "F106")):
        o = O[O.filt == rf]
        if not len(o):
            continue
        ref = o[o.is_ref].iloc[0]; e0 = int(np.nonzero((Z["exp"] == ref.exp) & (Z["det"] == ref.det) & (filt == rf))[0][0])
        with np.errstate(all="ignore"):
            mrom = ref.zp_abs - 2.5 * np.log10(F04[e0])                 # Roman 0.4" aperture AB mag in the reference exposure of that filter
        v = S[vcol].values[np.minimum(j, len(S) - 1)]
        vks = S.phot_ks_mean_mag.values[np.minimum(j, len(S) - 1)]; vh = S.phot_h_mean_mag.values[np.minimum(j, len(S) - 1)]
        good = ok & iso & np.isfinite(mrom) & np.isfinite(v) & (np.arange(len(inner)) != kt)
        tv = float(src.loc[tid, vcol])
        if not np.isfinite(tv) or good.sum() < 5:
            rows.append(dict(roman=rf, virac=band, n=int(good.sum()), note="target not measured in this VIRAC2 band or too few stars")); continue
        sel = good & (np.abs(v - tv) < 1.0)
        if sel.sum() < 8:
            sel = good
        dmv = (mrom - v)[sel]; col = (vh - vks)[sel]; tcol = float(src.loc[tid, "phot_h_mean_mag"] - src.loc[tid, "phot_ks_mean_mag"])
        zp = np.median(dmv); sc = 1.4826 * np.median(np.abs(dmv - zp))
        # colour term (H-Ks) where enough stars have both bands
        cc = np.isfinite(col)
        if cc.sum() >= 10 and np.isfinite(tcol):
            A = np.c_[np.ones(cc.sum()), col[cc] - tcol]; w = np.ones(cc.sum(), bool)
            for _ in range(3):
                co = np.linalg.lstsq(A[w], dmv[cc][w], rcond=None)[0]; rr = dmv[cc] - A @ co; s2 = 1.4826 * np.median(np.abs(rr[w])); w = np.abs(rr) < 3 * s2
            zpc, slope, scc = float(co[0]), float(co[1]), float(s2); ncol = int(w.sum())
        else:
            zpc, slope, scc, ncol = np.nan, np.nan, np.nan, 0
        base_pred = tv + zp; base_pred_c = tv + zpc
        rows.append(dict(roman=rf, virac=band, n=int(sel.sum()), zp_roman_minus_virac=zp, scatter=sc, zp_err=sc / np.sqrt(sel.sum()), virac_mag_target=tv, roman_baseline_pred=base_pred,
                         zp_at_target_colour=zpc, colour_slope=slope, scatter_colour_fit=scc, n_colour=ncol, roman_baseline_pred_colour=base_pred_c, target_H_minus_Ks=tcol,
                         neighbour_1p26_roman_minus_pred=float(mrom[np.argmin(np.abs(np.hypot(*(M[inner] - M[it]).T) - 1.26))] - (S[vcol].values[j[np.argmin(np.abs(np.hypot(*(M[inner] - M[it]).T) - 1.26))]] + zp)) if ok[np.argmin(np.abs(np.hypot(*(M[inner] - M[it]).T) - 1.26))] else np.nan))
    R = pd.DataFrame(rows); R.to_csv(os.path.join(OUT, "virac_roman_calib.csv"), index=False)
    # ---- baseline of the target in the Roman system: several estimates, because the target has a neighbour of equal Ks
    # 1.26" away that ground-based surveys (seeing 0.5-1.3") deblend differently
    uk = None
    vr = os.path.join(EXT, "vizier_rows.json")
    if os.path.exists(vr):
        U = [r_ for r_ in json.load(open(vr)) if r_.get("_cat") == "II/316/gps6" and r_.get("Kmag1", "").strip()]
        ut = [r_ for r_ in U if float(r_["_r"]) < 0.4]; un = [r_ for r_ in U if 1.0 < float(r_["_r"]) < 1.6]
        if ut and un:
            uk = dict(K_target=float(ut[0]["Kmag1"]), e_K_target=float(ut[0]["e_Kmag1"]), K_neighbour=float(un[0]["Kmag1"]), e_K_neighbour=float(un[0]["e_Kmag1"]), epoch=float(ut[0].get("Epoch", "nan") or "nan"))
            res["ukidss_gps"] = uk
    nbv = S[(S.sep > 1.1) & (S.sep < 1.4) & (np.abs(S.phot_ks_mean_mag - src.loc[tid, "phot_ks_mean_mag"]) < 0.3)].iloc[0]
    est = {}
    for r_ in R.itertuples():
        if r_.roman not in ("F213", "F158") or not np.isfinite(getattr(r_, "roman_baseline_pred", np.nan)):
            continue
        e = dict(virac_direct=float(r_.roman_baseline_pred), virac_direct_colour=float(r_.roman_baseline_pred_colour), virac_relative_to_neighbour=float(r_.roman_baseline_pred + r_.neighbour_1p26_roman_minus_pred))
        if r_.roman == "F213" and uk:
            roman_nb = float(nbv.phot_ks_mean_mag + r_.zp_roman_minus_virac + r_.neighbour_1p26_roman_minus_pred)
            e["ukidss_relative_to_neighbour"] = roman_nb + uk["K_target"] - uk["K_neighbour"]; e["roman_neighbour_mag"] = roman_nb
        use = [e[k] for k in ("virac_direct_colour", "virac_relative_to_neighbour", "ukidss_relative_to_neighbour") if k in e]
        sc_ = float(r_.scatter_colour_fit if np.isfinite(r_.scatter_colour_fit) else r_.scatter)
        nv = st["n"] if r_.virac == "Ks" else len(L[(L["filter"] == "H") & (L.sourceid == tid)]); sv = st["std"] if r_.virac == "Ks" else float(L[(L["filter"] == "H") & (L.sourceid == tid)].mag.std())
        e["adopted"] = float(np.mean(use)); e["adopted_err"] = float(np.sqrt(np.std(use) ** 2 + sc_ ** 2 + sv ** 2 / nv)); e["spread_of_estimates"] = float(np.max(use) - np.min(use)); e["single_star_scatter"] = sc_
        est[r_.roman] = e
    res["roman_baseline_estimates"] = est
    print("baseline estimates in the Roman 0.4 arcsec aperture AB system:", json.dumps(est, indent=0))
    pd.set_option("display.width", 250); print(R.round(3).to_string(index=False))
json.dump(res, open(os.path.join(OUT, "virac_baseline.json"), "w"), indent=1)
print(json.dumps(res, indent=1)[:6000])
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(15, 4), gridspec_kw=dict(width_ratios=[2.2, 1, 1]))
ax[0].errorbar(T.mjdobs, T.mag, T.emag, fmt=".", ms=3, lw=0.5, color="0.6", label="VIRAC2 Ks, single detections")
ax[0].plot(nb.t, nb.m, "k.", ms=5, label="nightly median")
ax[0].axhline(st["median"], color="C3", lw=1); ax[0].invert_yaxis(); ax[0].set_xlabel("MJD"); ax[0].set_ylabel("Ks (Vega)"); ax[0].legend(fontsize=7)
ax[0].set_title(f"VIRAC2 {tid}: {st['n']} Ks detections 2010-2019, median {st['median']:.3f}, rms {st['std']:.3f}, MAD-rms {st['mad']:.3f}", fontsize=8)
for a, k in zip(ax[1:], ("mad", "season_range")):
    a.hist(Cst[k].dropna(), bins=40, color="0.7"); a.axvline(st[k], color="C3"); a.set_xlabel(f"{k} [mag]  (red: target; grey: {len(Cst)} stars with |dKs|<0.4 within 90\")", fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "virac_baseline.png"), dpi=90)
