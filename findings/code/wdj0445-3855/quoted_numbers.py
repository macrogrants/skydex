"""Every number the write-up of WD J0445-3855 quotes. Reads only the CSV files in this folder; prints them and writes numbers.json.

Usage:  uv run --with numpy --with pandas python quoted_numbers.py        (no network)
Dependencies: numpy, pandas. Sign convention everywhere: offset in magnitudes, POSITIVE = FAINTER.
The Gaia-seasons block reads only gaia_dr4_epoch.csv (and asassn_seasons.csv for the ASAS-SN side); the neighbour block reads only asassn_neighbour.csv.
The SkyMapper block reads only skymapper_offsets.csv; the last block reads sdss_spectrum.csv and gaia_dr3_neighbours_60arcsec.csv.
The ASAS-SN section reads only asassn_seasons.csv; its offsets are each against ASAS-SN's own 2018-19 season (V: against before 2017.45), not on the Gaia scale.
Each quantity is {"value", "err", "def"}; "err" is a 1-sigma uncertainty (null where none applies); extra keys give ranges and dates.
Offsets of different instruments are each relative to that instrument's OWN level before the fade.
"""
import json
import os

import numpy as np
import pandas as pd

from visit_metrics import visits, tcb_date, mjd_date

os.chdir(os.path.dirname(os.path.abspath(__file__)))
SID = 4818044770206932864
BASE_END = 2017.5            # Gaia visits before this decimal year are the pre-fade baseline (it lies in the gap that holds the onset)
WINDOW_START = 2017.55       # Gaia transit-level depths: transits after this versus before
REFOCUS = "2017-07-11"       # date of the Gaia refocus (a mission event listed in the Gaia documentation; not derived from these files)
BANDS = ["g", "r", "i", "z", "Y"]
CONFIGS = [f"off_{c}_{a}" for c in ("grey", "colour") for a in ("1.2", "1.6", "2.2")]


def q(value, definition, err=None, **extra):
    d = {"value": None if value is None or (isinstance(value, float) and not np.isfinite(value)) else value, "err": err, "def": definition}
    d.update(extra)
    return d


def r(x, n=4):
    return None if x is None or not np.isfinite(x) else round(float(x), n)


def h3(x, sign=False):
    """x (already rounded to 4 decimals) shown with 3 decimals, halves rounded away from zero (0.0075 -> 0.008)."""
    from decimal import Decimal, ROUND_HALF_UP
    d = Decimal(repr(round(float(x), 4))).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    return f"{d:+}" if sign else f"{d}"


def boot_median_diff(a, b, rng, n=4000):
    """Median(b) - median(a) and its bootstrap standard deviation (n resamples of both)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    s = [np.median(rng.choice(b, len(b))) - np.median(rng.choice(a, len(a))) for _ in range(n)]
    return float(np.median(b) - np.median(a)), float(np.std(s))


# ===================================================================================================== Gaia DR4
def gaia_section():
    d = pd.read_csv("gaia_dr4_epoch.csv")
    src = pd.read_csv("gaia_dr4_source.csv").iloc[0]
    d = d.assign(g_ok=d.g_ok.astype(bool), bp_ok=d.bp_ok.astype(bool), rp_ok=d.rp_ok.astype(bool))
    v = visits(d)
    base = v[v.yr < BASE_END]
    mb = float(base.m.mean())
    sd = float(base.m.std())
    v = v.assign(off=v.m - mb)
    base = v[v.yr < BASE_END]
    verr = float(np.hypot(sd, sd / np.sqrt(len(base))))        # error of a single visit offset: visit-to-visit scatter plus baseline-mean error
    post = v[v.yr >= BASE_END].reset_index(drop=True)
    last_n, first_f = base.iloc[-1], post.iloc[0]
    gap = float(first_f.t_first - last_n.t_last)
    deep = post.loc[post.off.idxmax()]
    top = post[post.off >= 0.10]
    last = post.iloc[-1]
    last3 = post.iloc[-3:]
    o = {"n_transits": int(len(d)), "n_transits_usable_G": int(d.g_ok.sum()), "n_visits": int(len(v)),
         "first_transit": tcb_date(d.time_tcb_d.min()), "last_transit": tcb_date(d.time_tcb_d.max()),
         "phot_variable_flag_dr4": q(str(src.phot_variable_flag), "phot_variable_flag of the star in the Gaia DR4 source table (gaia_dr4_source.csv)"),
         "gaia_refocus": q(REFOCUS, "Date of the Gaia refocus (constant taken from the Gaia mission record; not derived from these files)")}
    o["baseline"] = {
        "mag": q(r(mb, 3), "Mean of the visit G magnitudes of all visits before decimal year 2017.5", err=r(sd, 3),
                 n_visits=int(len(base)), first_visit=tcb_date(base.t.iloc[0]), last_visit=tcb_date(base.t.iloc[-1]),
                 definition_of_err="visit-to-visit standard deviation"),
        "single_visit_offset_err": q(r(verr, 3), "Error used for a single visit offset: visit-to-visit sd and the error of the baseline mean in quadrature")}
    o["last_normal_visit"] = q(tcb_date(last_n.t_last), "Date of the last transit of the last visit before the onset", err=None,
                               offset=r(last_n.off, 3), offset_err=r(verr, 3))
    o["first_faint_visit"] = q(tcb_date(first_f.t_first), "Date of the first transit of the first visit after the gap", err=None,
                               offset=r(first_f.off, 3), offset_err=r(verr, 3))
    o["gap_days"] = q(r(gap, 1), "Days between the last transit of the last normal visit and the first transit of the first faint visit; the refocus lies inside")
    o["deepest_visit"] = q(r(deep.off, 3), "Largest single visit offset", err=r(verr, 3), visit_date=tcb_date(deep.t))
    o["visits_at_least_0_10"] = q(int(len(top)), "Number of visits with offset >= 0.10 mag", first=tcb_date(top.t.iloc[0]), last=tcb_date(top.t.iloc[-1]),
                                  offset_min=r(top.off.min(), 3), offset_max=r(top.off.max(), 3))
    o["last_visit"] = q(r(last.off, 3), "Offset of the last Gaia DR4 visit", err=r(verr, 3), visit_date=tcb_date(last.t))
    o["last_three_visits_mean"] = q(r(last3.off.mean(), 3), "Mean offset of the last three visits", err=r(verr / np.sqrt(3), 3),
                                    first=tcb_date(last3.t.iloc[0]), last=tcb_date(last3.t.iloc[-1]))
    o["visit_offsets"] = [[tcb_date(x.t), r(x.off, 3)] for x in post.itertuples()]
    # transit-level depths by field of view and band: median of transits after WINDOW_START minus median before; bootstrap error
    rng = np.random.default_rng(1)
    t = d[d.g_ok].sort_values("time_tcb_d")
    inw = (t.decimal_year > WINDOW_START).to_numpy()
    dep = {}
    for lab, col, ok in (("G", "g_mag", np.ones(len(t), bool)), ("BP", "bp_mag", t.bp_ok.to_numpy()), ("RP", "rp_mag", t.rp_ok.to_numpy())):
        x = t[col].to_numpy()
        m = ok & np.isfinite(x)
        dep[lab] = boot_median_diff(x[m & ~inw], x[m & inw], rng) + (int((m & ~inw).sum()), int((m & inw).sum()))
    for f in (1, 2):
        m = (t.fov == f).to_numpy()
        x = t.g_mag.to_numpy()
        dep[f"FoV{f}"] = boot_median_diff(x[m & ~inw], x[m & inw], rng) + (int((m & ~inw).sum()), int((m & inw).sum()))
    dd = "Median of the transit magnitudes after 2017.55 minus the median before, bootstrap standard deviation (4000 resamples, seed 1)"
    o["depth_by_fov_and_band"] = {k: q(r(v_[0], 4), dd + (f" ({k} transits)" if k in ("G", "BP", "RP") else f"; G transits of field of view {k[-1]}"),
                                       err=r(v_[1], 4), n_before=v_[2], n_after=v_[3]) for k, v_ in dep.items()}
    return o


# ===================================================================================================== DECam
def decam_section():
    T = pd.read_csv("decam_target_offsets.csv")
    C = pd.read_csv("decam_checkstars.csv")
    out = {"_definition": q(None, "Offset of the target in each exposure from its mean level in the same band before 2017.5, from aperture photometry against "
                                  "comparison stars of the same exposure (iterative ensemble solution, six configurations: 1.2, 1.6, 2.2 arcsec apertures, "
                                  "with or without a BP-RP colour term). Depth of a band = mean offset of the exposures after the onset minus the mean of the "
                                  "exposures before, median over the six configurations. Error = sqrt(stat^2 + sys^2): stat = s x sqrt(1/n_before + 1/n_after) "
                                  "with s = the larger of the target's baseline scatter (median over configurations) and the single-exposure scatter of the "
                                  "comparison (check) stars; sys = half the range of the depth over the configurations.")}
    # check-star scatter: grey 1.6 arcsec offsets of stars within about 1 mag of the target (G 15.8-17.9), single exposures
    cg = C[(C.colour_term == 0) & C.G.between(15.8, 17.9)]
    rows = {}
    for band in BANDS:
        t = T[T.band == band]
        nb, nq = int(((t.window == "before") & t["off_grey_1.6"].notna()).sum()), int(((t.window == "after") & t["off_grey_1.6"].notna()).sum())
        deps, bsd = [], []
        for c in CONFIGS:
            x = t[["window", c]].dropna()
            b, a = x[x.window == "before"][c], x[x.window == "after"][c]
            deps.append(a.mean() - b.mean())
            bsd.append(b.std())
        chk = float(cg[cg.band == band].offset.std())
        s = max(float(np.median(bsd)), chk)
        stat = s * np.sqrt(1 / nb + 1 / nq)
        sysr = (max(deps) - min(deps)) / 2
        rows[band] = dict(n_before=nb, n_after=nq, depth=float(np.median(deps)), cfg_min=min(deps), cfg_max=max(deps), base_sd=float(np.median(bsd)),
                          chk_sd=chk, err=float(np.hypot(stat, sysr)))
        post = t[t.window == "after"]
        out[band] = {"depth": q(r(rows[band]["depth"], 3), "Depth of the band: see _definition", err=r(rows[band]["err"], 3),
                                range_over_configurations=[r(min(deps), 3), r(max(deps), 3)], n_exposures_before=nb, n_exposures_after=nq,
                                target_baseline_scatter=r(rows[band]["base_sd"], 3), check_star_exposure_scatter=r(chk, 3),
                                after_exposure_dates=[mjd_date(m) for m in post.mjd], after_ccds=sorted(int(c) for c in post.ccd.unique()),
                                before_ccds=sorted(int(c) for c in t[t.window == "before"].ccd.unique()))}
    g = [b for b in ("g", "r", "i", "z")]
    wt = np.array([1 / rows[b]["err"] ** 2 for b in g])
    dv = np.array([rows[b]["depth"] for b in g])
    out["griz_mean"] = q(r(float((dv * wt).sum() / wt.sum()), 3), "Inverse-variance weighted mean of the g, r, i and z depths (errors treated as independent)",
                         err=r(float(1 / np.sqrt(wt.sum())), 3))
    out["g_minus_z"] = q(r(rows["g"]["depth"] - rows["z"]["depth"], 3), "Depth in g minus depth in z (zero = grey)",
                         err=r(float(np.hypot(rows["g"]["err"], rows["z"]["err"])), 3))
    # check stars treated as the target: depth of each star (after minus before), single colour-free configuration
    K = []
    for (band, sid, col), x in C.groupby(["band", "source_id", "colour_term"]):
        b, a = x[x.window == "before"].offset, x[x.window == "after"].offset
        if len(b) >= 2 and len(a) >= 1:
            K.append(dict(band=band, source_id=sid, colour_term=col, depth=a.mean() - b.mean(), bp_rp=x.bp_rp.iloc[0]))
    K = pd.DataFrame(K)
    kk = K[K.colour_term == 0]
    out["check_star_depth_scatter"] = {b: q(r(float(kk[kk.band == b].depth.std()), 3), f"Standard deviation over the comparison stars of the change they show between the same two windows, band {b} (1.6 arcsec, grey)",
                                            n_stars=int((kk.band == b).sum()), max_abs=r(float(kk[kk.band == b].depth.abs().max()), 3)) for b in ("g", "r", "i", "z")}
    # exposure dates and windows
    bef, aft = T[T.window == "before"], T[T.window == "after"]
    last_b, first_a = bef.loc[bef.mjd.idxmax()], aft.loc[aft.mjd.idxmin()]
    out["onset_bracket"] = q([mjd_date(last_b.mjd), mjd_date(first_a.mjd)], "Dates of the last exposure before and the first exposure after the onset (all bands): the DECam bracket of the onset")
    out["before_window"] = q([mjd_date(bef.mjd.min()), mjd_date(bef.mjd.max())], "First and last exposure date of the before window (all bands); n_exposures counts exposures with a measurement", n_exposures=int(bef[CONFIGS].notna().any(axis=1).sum()))
    out["after_window"] = q([mjd_date(aft.mjd.min()), mjd_date(aft.mjd.max())], "First and last exposure date of the after window (all bands)", n_exposures=int(aft[CONFIGS].notna().any(axis=1).sum()))
    mj = np.sort(aft.mjd.to_numpy())
    out["after_epochs"] = q(int(1 + (np.diff(mj) > 30).sum()), "Number of groups of after-onset exposures separated by more than 30 days",
                            group_first_dates=[mjd_date(grp[0]) for grp in np.split(mj, np.flatnonzero(np.diff(mj) > 30) + 1)])
    out["ccds_overlap"] = q(bool(set(bef.ccd) & set(aft.ccd)), "True if any CCD number occurs both before and after (False: the two windows use different CCDs)",
                            before=sorted(int(c) for c in bef.ccd.unique()), after=sorted(int(c) for c in aft.ccd.unique()))
    src = pd.read_csv("gaia_dr4_source.csv").iloc[0]
    out["colour"] = q(r(float(src.bp_rp), 2), "Gaia DR4 BP-RP of the target", comparison_min=r(float(C.bp_rp.min()), 2), comparison_max=r(float(C.bp_rp.max()), 2),
                      n_comparison_stars=int(C.source_id.nunique()), comparison_definition="Gaia BP-RP of the comparison stars (decam_checkstars.csv)")
    return out


# ===================================================================================================== controls
def controls_section():
    c = pd.read_csv("controls.csv")
    s = pd.read_csv("controls_sample_summary.csv").iloc[0]
    me = c[c.is_target == 1].iloc[0]
    m = c[c.is_target == 0]
    return {"n_stars_with_window_shift": q(int(s.n_stars_with_shift), "Stars of the white-dwarf sample (G < 17.5) with at least 5 visits on each side of the window start (the target included)"),
            "window_start": q(float(s.window_start_year), "Decimal year after which a star's visits count as inside the window (the target's onset); applied unchanged to every control"),
            "n_matched": q(int(len(m)), "Control stars with G within 0.5 mag and BP-RP within 0.15 of the target (target excluded)"),
            "matched_max_shift": q(r(float(m.window_shift.max()), 3), "Largest window shift among the matched controls (median G after the window start minus median G before)",
                                   err=r(float(m.loc[m.window_shift.idxmax()].window_shift_err), 3)),
            "matched_at_least_target": q(int((m.window_shift >= me.window_shift).sum()), "Matched controls whose shift is at least the target's"),
            "matched_median_shift": q(r(float(m.window_shift.median()), 4), "Median window shift of the matched controls (zero = no step across the window start, which lies just after the Gaia refocus)"),
            "matched_robust_sd": q(r(float(1.4826 * np.median(np.abs(m.window_shift - m.window_shift.median()))), 4), "Robust standard deviation (1.4826 x MAD) of the window shift of the matched controls"),
            "other_median_shift": q(float(s.other_median_shift), "Median window shift of all other stars"),
            "other_robust_sd": q(float(s.other_robust_sd), "Robust standard deviation (1.4826 x MAD) of the window shift of all other stars"),
            "target_window_shift": q(r(float(me.window_shift), 3), "The target's own shift in the same window (a table row; not quoted in the entry text)", err=r(float(me.window_shift_err), 3))}


# ===================================================================================================== ASAS-SN
def asassn_section():
    """Reads only asassn_seasons.csv (made by asassn_photometry.py from the Sky Patrol V3 light curves, which are not attached)."""
    t = pd.read_csv("asassn_seasons.csv")
    a = t[t.camera == "all"].set_index("window")
    ref = "season 2018-19"
    seas = {}
    for s in range(2017, 2026):
        if s == 2018:
            continue
        w_ = f"season {s}-{str(s + 1)[2:]}"
        x = a.loc[w_]
        cams = sorted(t[(t.window == w_) & (t.camera != "all")].camera)
        seas[f"{s}-{str(s + 1)[2:]}"] = q(r(x.dm, 4), f"g, cameras combined ({len(cams)}: {', '.join(cams)}), season {s}-{str(s + 1)[2:]} (split at x.42) against the season 2018-19 of the same light curve; "
                                           f"positive = fainter", err=r(x.err, 4), n_exposures=int(x.n_exp), comparison_min=r(x.comp_min, 4), comparison_max=r(x.comp_max, 4), n_cameras=len(cams))

    def per_cam(w_):
        pc = t[(t.window == w_) & (t.camera != "all")]
        return {c: [r(v_.dm, 4), r(v_.err, 4), int(v_.n_exp)] for c, v_ in pc.set_index("camera").iterrows()}
    x = a.loc["seasons 2020-21 to 2023-24"]
    four = q(r(x.dm, 4), "g, the four seasons 2020-21 to 2023-24 together against the season 2018-19", err=r(x.err, 4), n_exposures=int(x.n_exp),
             per_camera_dm_err_nexp=per_cam("seasons 2020-21 to 2023-24"), comparison_min=r(x.comp_min, 4), comparison_max=r(x.comp_max, 4), n_comp_as_large=int(x.n_comp_as_large))
    x = a.loc["seasons 2024-25 and 2025-26"]
    drop = q(r(x.dm, 4), "g, seasons 2024-25 and 2025-26 together against the four seasons 2020-21 to 2023-24 (positive = fainter)", err=r(x.err, 4), n_exposures=int(x.n_exp),
             per_camera_dm_err_nexp=per_cam("seasons 2024-25 and 2025-26"), comparison_min=r(x.comp_min, 4), comparison_max=r(x.comp_max, 4), n_comp_as_large=int(x.n_comp_as_large))
    x = a.loc["season 2026-27"]
    partial = q(r(x.dm, 4), "g, the partial season 2026-27 (from 2026.42; " + str(x.note) + ") against the season 2018-19; not quoted as a result", err=r(x.err, 4),
                n_exposures=int(x.n_exp), comparison_min=r(x.comp_min, 4), comparison_max=r(x.comp_max, 4), n_comp_as_large=int(x.n_comp_as_large),
                per_camera_dm_err_nexp=per_cam("season 2026-27"))
    x = a.loc["2024.50-2024.60 (from 2024-07-02)"]
    july = q(r(x.dm, 4), "g, the sparse bin 2024.50-2024.60 inside the 2024 bracket (" + str(x.note) + ") against the season 2018-19", err=r(x.err, 4), n_exposures=int(x.n_exp),
             comparison_min=r(x.comp_min, 4), comparison_max=r(x.comp_max, 4))
    bright = a.loc["2024.25-2024.30 (to 2024-04-20)"]
    faint = a.loc["2024.60-2024.70 (from 2024-08-08)"]
    br = {"last_bright": q(r(bright.dm, 4), "g, the last well-sampled bin before the 2024 gap (ending 2024-04-20) against the season 2018-19", err=r(bright.err, 4), n_exposures=int(bright.n_exp), last_date="2024-04-20"),
          "first_faint": q(r(faint.dm, 4), "g, the first well-sampled bin after the 2024 gap (from 2024-08-08) against the season 2018-19", err=r(faint.err, 4), n_exposures=int(faint.n_exp), first_date="2024-08-08")}
    seasons = t[(t.camera == "all") & t.window.str.match(r"season 20(1[7-9]|2[0-5])-") & (t.window != ref)]
    comp_max = float(max(seasons.comp_min.abs().max(), seasons.comp_max.abs().max()))
    comp = q(r(comp_max, 4), "Largest absolute value, over the seasons 2017-18 to 2025-26 and the comparison stars, of the same season statistic computed with each comparison star as the target "
                             "(12 comparison stars; 10 on some cameras); the entry says 'within about 0.025 mag'", n_comparison_stars=int(seasons.n_comp.max()),
             per_season_range={k.replace("season ", ""): [r(v.comp_min, 4), r(v.comp_max, 4)] for k, v in seasons.set_index("window").iterrows()})
    v = t[(t.band == "V") & (t.window.str.startswith("after 2017.55"))].set_index("camera")
    vv = {c: q(r(v.loc[c].dm, 4), f"V band, {'cameras be and bf combined' if c == 'all' else 'camera ' + c}, after 2017.55 (to 2018.73) against before 2017.45 (from 2014.35); positive = fainter",
               err=r(v.loc[c].err, 4), n_exposures=int(v.loc[c].n_exp), n_exposures_reference=int(v.loc[c].n_exp_ref), note=str(v.loc[c].note)) for c in ("all", "be", "bf")}
    return {"_definition": q(None, "Differential magnitude of the target against the median of 12 comparison stars (ensemble) in ASAS-SN Sky Patrol V3 forced photometry; each window is "
                                   "compared with ITS OWN reference window of the same light curve, not with the Gaia scale. Window mean = unweighted mean of the per-exposure flux ratios, "
                                   "error = max(bootstrap over nights combined with the comparison-star excess scatter, bootstrap error x pull factor). Positive = fainter. "
                                   "Details in asassn_photometry.py."),
            "seasons_vs_2018_19": seas, "four_seasons_vs_2018_19": four, "drop_2024_vs_four_seasons": drop, "drop_bracket": br, "comparison_star_max_abs": comp, "V_after_vs_before_2017_5": vv,
            "partial_season_2026_27": partial, "sparse_bin_july_2024": july,
            "pixel_arcsec": q(8.0, "ASAS-SN pixel size in arcsec (constant from the Sky Patrol V3 documentation, data-stars page; the star's light curve uses the default aperture of radius 1 pixel)")}


# ===================================================================================================== Gaia in the ASAS-SN seasons
SEASON_EDGES = {"2017-18": (2017.42, 2018.42), "2018-19": (2018.42, 2019.42), "2019-20": (2019.42, 2020.42)}   # the g season windows of asassn_photometry.py (season s = [s+0.42, s+1.42))


def gaia_seasons_section():
    """Mean Gaia G of the visits in the three ASAS-SN season windows, against the season 2018-19, next to the ASAS-SN g values. Reads gaia_dr4_epoch.csv and asassn_seasons.csv."""
    d = pd.read_csv("gaia_dr4_epoch.csv")
    d = d.assign(g_ok=d.g_ok.astype(bool), bp_ok=d.bp_ok.astype(bool), rp_ok=d.rp_ok.astype(bool))
    v = visits(d)
    base = v[v.yr < BASE_END]
    mb, sb = float(base.m.mean()), float(base.m.std())
    ebase = sb / np.sqrt(len(base))
    A = pd.read_csv("asassn_seasons.csv")
    A = A[(A.camera == "all") & (A.band == "g")].set_index("window")
    w = {}
    for k, (lo, hi) in SEASON_EDGES.items():
        x = v[(v.yr >= lo) & (v.yr < hi)]
        sd = float(x.m.std()) if len(x) > 1 else np.nan
        e = max(sb, sd if np.isfinite(sd) else 0.0) / np.sqrt(len(x))          # error of the window mean: the larger of the baseline visit scatter and the window's own visit scatter, over sqrt(n)
        w[k] = dict(x=x, mean=float(x.m.mean()), e=e, sd=sd)
    ref = w["2018-19"]
    out = {}
    for k in ("2017-18", "2018-19", "2019-20"):
        x, a = w[k]["x"], A.loc[f"season {k}"]
        dm = w[k]["mean"] - ref["mean"]
        err = 0.0 if k == "2018-19" else float(np.hypot(w[k]["e"], ref["e"]))
        diff = dm - float(a.dm)
        derr = float(np.hypot(err, float(a.err)))
        out[k] = q(r(dm, 4), f"Gaia DR4 G, mean of the visits with decimal year in [{SEASON_EDGES[k][0]}, {SEASON_EDGES[k][1]}) minus the same for [2018.42, 2019.42); positive = fainter",
                   err=r(err, 4), n_visits=int(len(x)), n_visits_before_2017_5=int((x.yr < BASE_END).sum()), n_visits_after_2017_5=int((x.yr >= BASE_END).sum()),
                   first_visit=tcb_date(x.t.iloc[0]), last_visit=tcb_date(x.t.iloc[-1]), mean_g=r(w[k]["mean"], 4), visit_sd=r(w[k]["sd"], 4),
                   mean_g_after_2017_5=r(float(x[x.yr >= BASE_END].m.mean()), 4) if (x.yr >= BASE_END).any() else None,
                   asassn_g=r(float(a.dm), 4), asassn_err=r(float(a.err), 4), gaia_minus_asassn=r(diff, 4), gaia_minus_asassn_err=r(derr, 4))
    off = w["2018-19"]["mean"] - mb
    out["season_2018_19_offset_from_before_2017_5"] = q(r(off, 4), "Gaia DR4 G, mean of the visits of [2018.42, 2019.42) minus the mean of the visits before 2017.5",
                                                         err=r(float(np.hypot(ref["e"], ebase)), 4), n_baseline_visits=int(len(base)), baseline_mean_g=r(mb, 4))
    out["_error_definition"] = q(None, "Error of a window mean = max(baseline visit-to-visit sd, the window's own visit sd) / sqrt(n visits); error of a difference = the two window errors in quadrature; "
                                       "Gaia-minus-ASAS-SN error = Gaia error and ASAS-SN error in quadrature. The pre-2017.5 baseline mean error = baseline sd / sqrt(n).")
    out["gaia_last_transit"] = q(tcb_date(d.time_tcb_d.max()), "Date of the last Gaia DR4 transit; the window [2019.42, 2020.42) is covered only to this date",
                                 decimal_year=r(float(d.decimal_year.max()), 3))
    return out


# ===================================================================================================== the red neighbour
def neighbour_section():
    """Reads only asassn_neighbour.csv (made by asassn_photometry.py --target 4818044770206932608; Gaia DR3 4818044770206932608, G 15.8, 35 arcsec from the white dwarf)."""
    t = pd.read_csv("asassn_neighbour.csv")
    a = t[(t.camera == "all") & (t.band == "g")].set_index("window")
    seas = {}
    for s in range(2017, 2026):
        if s == 2018:
            continue
        x = a.loc[f"season {s}-{str(s + 1)[2:]}"]
        seas[f"{s}-{str(s + 1)[2:]}"] = q(r(x.dm, 4), f"neighbour, g, six cameras combined, season {s}-{str(s + 1)[2:]} against the season 2018-19; positive = fainter", err=r(x.err, 4),
                                           n_exposures=int(x.n_exp), comparison_min=r(x.comp_min, 4), comparison_max=r(x.comp_max, 4))
    kmax = max(seas, key=lambda k: abs(seas[k]["value"]))
    x = a.loc["seasons 2020-21 to 2023-24"]
    b1 = q(r(x.dm, 4), "neighbour, g, the four seasons 2020-21 to 2023-24 together against the season 2018-19", err=r(x.err, 4), n_exposures=int(x.n_exp),
           comparison_min=r(x.comp_min, 4), comparison_max=r(x.comp_max, 4))
    x = a.loc["seasons 2024-25 and 2025-26"]
    b2 = q(r(x.dm, 4), "neighbour, g, seasons 2024-25 and 2025-26 together against the four seasons 2020-21 to 2023-24", err=r(x.err, 4), n_exposures=int(x.n_exp),
           comparison_min=r(x.comp_min, 4), comparison_max=r(x.comp_max, 4))
    g = t[t.camera == "gaia"].iloc[0]
    gaia = q(r(g.dm, 4), "neighbour, Gaia DR4 G, mean of the usable transits after 2017.5 minus the mean before (positive = fainter)", err=r(g.err, 4), n_epochs=int(g.n_epochs),
             g_std=r(g.g_std, 4), n_after=int(g.n_exp), n_before=int(g.n_exp_ref))
    return {"seasons_vs_2018_19": seas, "largest_abs_season": dict(season=kmax, **seas[kmax]), "block_2020_24_vs_2018_19": b1, "block_2024_26_vs_2020_24": b2, "gaia_dr4": gaia}


# ===================================================================================================== SkyMapper DR4
def skymapper_section():
    """Reads only skymapper_offsets.csv (made by skymapper_photometry.py from the public SkyMapper DR4 TAP service). Windows: pre2017 = year < 2017.5,
    2018-19 = [2018, 2020), 2020-21 = [2020, 2022). Error to quote = null_sd (the same statistic for each comparison star), not phot_err."""
    d = pd.read_csv("skymapper_offsets.csv")
    s = d[(d.row_type == "summary") & (d.star == "target")]
    out = {}
    for band in ("u", "v", "i"):
        for sel in ("all", "ms"):
            x = s[(s.band == band) & (s.selection == sel) & (s.statistic == "2020-21 minus 2018-19")].iloc[0]
            out[f"{band}_{sel}_2020_21_vs_2018_19"] = q(r(x.value, 4), f"SkyMapper {band}, {'all images' if sel == 'all' else 'main-survey images only'}, mean differential mag of the "
                                                         f"2020-21 images minus that of the 2018-19 images (calendar 2018 and 2019); positive = fainter", err=r(x.null_sd, 4),
                                                         n_images_2018_19=int(x.n_images_a), n_images_2020_21=int(x.n_images_b), n_nights_2020_21=int(x.n_nights_b),
                                                         dates_2018_19=str(x.dates_a), dates_2020_21=str(x.dates_b), n_comp_null=int(x.null_n), n_comp_as_large=int(x.null_n_as_large),
                                                         phot_err=r(x.phot_err, 4))
    im = d[(d.row_type == "image") & (d.star == "target") & (d.window == "pre2017") & (d.used == 1)]
    out["images_before_2017_5_used"] = q({b: int((im.band == b).sum()) for b in ("u", "v", "g", "r", "i", "z")},
                                         "Number of usable SkyMapper images of the target per band before 2017.5 (none fall between 2017.5 and 2018.0)")
    ctl = d[(d.row_type == "summary") & d.star.str.startswith("control") & d.band.isin(["u", "v"]) & (d.statistic == "2020-21 minus 2018-19")]
    out["hot_controls_2020_21_vs_2018_19"] = q({f"{x.star} {x.band} {x.selection}": r(x.value, 4) for x in ctl.itertuples()},
                                               "The same statistic for three hot comparison stars (u and v; all images and main-survey only)")
    return out


# ===================================================================================================== other facts quoted in the entry
def other_section():
    """Reads sdss_spectrum.csv, gaia_dr3_neighbours_60arcsec.csv and gaia_dr4_source.csv."""
    sp = pd.read_csv("sdss_spectrum.csv").iloc[0]
    y = 2000.0 + (float(sp.mjd) - 51544.5) / 365.25
    s0 = int(np.floor(y - 0.42))
    nb = pd.read_csv("gaia_dr3_neighbours_60arcsec.csv")
    src = pd.read_csv("gaia_dr4_source.csv").iloc[0]
    oth = nb[nb.source_id != SID].sort_values("sep_arcsec")
    br = oth.loc[oth.phot_g_mean_mag.idxmin()]
    return {"sdss_v_spectrum": q(str(sp.date_obs_utc)[:10], f"Date of the SDSS-V spectrum ({sp.survey}, {sp.observatory}, program {sp.program}, {sp.release}); from sdss_spectrum.csv",
                                 mjd=int(sp.mjd), decimal_year=r(y, 3), asassn_season=f"{s0}-{str(s0 + 1)[2:]}"),
            "neighbour_gaia_dr3": q(int(br.source_id), "Brightest Gaia DR3 star within 60 arcsec of the target (gaia_dr3_neighbours_60arcsec.csv)", g=r(float(br.phot_g_mean_mag), 2),
                                    bp_rp=r(float(br.bp_rp), 2), sep_arcsec=r(float(br.sep_arcsec), 1), target_g_dr3=r(float(nb[nb.source_id == SID].phot_g_mean_mag.iloc[0]), 2),
                                    others=[[int(o.source_id), r(float(o.phot_g_mean_mag), 1), r(float(o.sep_arcsec), 1)] for o in oth.itertuples() if o.source_id != br.source_id])}


def main():
    nums = {"_readme":"Sign: offset in mag, positive = fainter. Each instrument is relative to its own pre-fade level. Epoch = decimal year. "
                       "Every value is computed from the CSV files in this folder by quoted_numbers.py.",
            "gaia_dr4": gaia_section(), "decam": decam_section(), "controls": controls_section(), "asassn": asassn_section(),
            "gaia_in_asassn_seasons": gaia_seasons_section(), "neighbour": neighbour_section(), "skymapper": skymapper_section(), "other": other_section()}
    with open("numbers.json", "w") as f:
        json.dump(nums, f, indent=1, ensure_ascii=False)
        f.write("\n")
    g, dc, c = nums["gaia_dr4"], nums["decam"], nums["controls"]
    print("GAIA DR4 (G)")
    print(f'  transits {g["n_transits"]} ({g["first_transit"]} to {g["last_transit"]}), usable {g["n_transits_usable_G"]}, visits {g["n_visits"]}; DR4 variable flag: {g["phot_variable_flag_dr4"]["value"]}')
    b = g["baseline"]["mag"]
    print(f'  baseline G {b["value"]} +/- {b["err"]} ({b["n_visits"]} visits, {b["first_visit"]} to {b["last_visit"]}); single-visit error {g["baseline"]["single_visit_offset_err"]["value"]}')
    print(f'  last normal visit {g["last_normal_visit"]["value"]} (offset {g["last_normal_visit"]["offset"]}); first faint visit {g["first_faint_visit"]["value"]} (offset {g["first_faint_visit"]["offset"]}); gap {g["gap_days"]["value"]} d; refocus {g["gaia_refocus"]["value"]}')
    v = g["visits_at_least_0_10"]
    print(f'  deepest visit {g["deepest_visit"]["value"]} on {g["deepest_visit"]["visit_date"]}; {v["value"]} visits >= 0.10 ({v["first"]} to {v["last"]}, {v["offset_min"]}-{v["offset_max"]})')
    print(f'  last visit {g["last_visit"]["visit_date"]}: {g["last_visit"]["value"]} +/- {g["last_visit"]["err"]}; last three visits mean {g["last_three_visits_mean"]["value"]}')
    for k, x in g["depth_by_fov_and_band"].items():
        print(f'  depth {k}: {x["value"]} +/- {x["err"]} (n {x["n_before"]} / {x["n_after"]})')
    print("DECAM")
    for band in BANDS:
        x = dc[band]["depth"]
        print(f'  {band}: depth {x["value"]} +/- {x["err"]}  range over configurations {x["range_over_configurations"]}  n {x["n_exposures_before"]}/{x["n_exposures_after"]}  '
              f'target baseline sd {x["target_baseline_scatter"]}  check-star sd {x["check_star_exposure_scatter"]}  after CCDs {x["after_ccds"]}')
    print(f'  griz mean {dc["griz_mean"]["value"]} +/- {dc["griz_mean"]["err"]};  g - z {dc["g_minus_z"]["value"]} +/- {dc["g_minus_z"]["err"]}')
    print("  check-star depth scatter:", {k: (x["value"], x["max_abs"]) for k, x in dc["check_star_depth_scatter"].items()})
    print(f'  onset bracket {dc["onset_bracket"]["value"]}; before {dc["before_window"]["value"]} ({dc["before_window"]["n_exposures"]} exposures); after {dc["after_window"]["value"]} ({dc["after_window"]["n_exposures"]}); '
          f'{dc["after_epochs"]["value"]} epochs {dc["after_epochs"]["group_first_dates"]}; CCDs shared: {dc["ccds_overlap"]["value"]} {dc["ccds_overlap"]["before"]} / {dc["ccds_overlap"]["after"]}')
    cl = dc["colour"]
    print(f'  target BP-RP {cl["value"]}; comparison stars {cl["n_comparison_stars"]} with BP-RP {cl["comparison_min"]} to {cl["comparison_max"]}')
    print("CONTROLS")
    print(f'  {c["n_stars_with_window_shift"]["value"]} stars with a window shift (window from {c["window_start"]["value"]}); {c["n_matched"]["value"]} matched; largest matched shift '
          f'{c["matched_max_shift"]["value"]}; matched at least as large as the target: {c["matched_at_least_target"]["value"]}; all other stars median {c["other_median_shift"]["value"]}, '
          f'robust sd {c["other_robust_sd"]["value"]}; matched median {c["matched_median_shift"]["value"]}, robust sd {c["matched_robust_sd"]["value"]}; target shift {c["target_window_shift"]["value"]}')
    print("ASAS-SN (g unless noted; each against its own reference window, positive = fainter; asassn_seasons.csv)")
    for k, x in nums["asassn"]["seasons_vs_2018_19"].items():
        print(f'  season {k} against 2018-19: {h3(x["value"], True)} +/- {h3(x["err"])}   (g, {x["n_cameras"]} cameras combined; comparison stars {h3(x["comparison_min"], True)} to {h3(x["comparison_max"], True)})')
    for k, lab in (("four_seasons_vs_2018_19", "seasons 2020-21 to 2023-24 together against 2018-19"), ("drop_2024_vs_four_seasons", "seasons 2024-25 and 2025-26 together against 2020-21 to 2023-24")):
        x = nums["asassn"][k]
        pc = x["per_camera_dm_err_nexp"]
        print(f'  {lab}: {h3(x["value"], True)} +/- {h3(x["err"])}   ({x["def"]})')
        print(f'    per camera ({len(pc)}): ' + ", ".join(f'{c} {h3(v_[0], True)}' for c, v_ in pc.items()) + f';  range {h3(min(v_[0] for v_ in pc.values()), True)} to {h3(max(v_[0] for v_ in pc.values()), True)}'
              f';  comparison stars (cameras combined) {h3(x["comparison_min"], True)} to {h3(x["comparison_max"], True)}, {x["n_comp_as_large"]} as large as the star')
    br = nums["asassn"]["drop_bracket"]
    print(f'  drop bracketed by: last well-sampled bright bin ending {br["last_bright"]["last_date"]} ({h3(br["last_bright"]["value"], True)} +/- {h3(br["last_bright"]["err"])} against 2018-19) '
          f'and first well-sampled faint bin from {br["first_faint"]["first_date"]} ({h3(br["first_faint"]["value"], True)} +/- {h3(br["first_faint"]["err"])})')
    x = nums["asassn"]["sparse_bin_july_2024"]
    print(f'  inside the bracket: bin 2024.50-2024.60 (from 2024-07-02): {h3(x["value"], True)} +/- {h3(x["err"])} ({x["n_exposures"]} exposures; {x["def"]})')
    cm = nums["asassn"]["comparison_star_max_abs"]
    print(f'  comparison stars ({cm["n_comparison_stars"]}), same season statistic, largest absolute value {h3(cm["value"])}  ({cm["def"]})')
    for c, x in nums["asassn"]["V_after_vs_before_2017_5"].items():
        print(f'  V band, {"be + bf" if c == "all" else c}, after 2017.55 against before 2017.45: {h3(x["value"], True)} +/- {h3(x["err"])}   (n {x["n_exposures"]} / {x["n_exposures_reference"]}; {x["note"]})')
    x = nums["asassn"]["partial_season_2026_27"]
    pc = x["per_camera_dm_err_nexp"]
    print(f'  partial season 2026-27 against 2018-19 (not quoted as a result): {h3(x["value"], True)} +/- {h3(x["err"])} ({x["n_exposures"]} exposures; comparison stars {h3(x["comparison_min"], True)} to {h3(x["comparison_max"], True)})')
    print('    per camera: ' + ", ".join(f'{c} {h3(v_[0], True)} +/- {h3(v_[1])} ({v_[2]})' for c, v_ in pc.items()))
    print(f'  ASAS-SN pixel {nums["asassn"]["pixel_arcsec"]["value"]:.0f} arcsec (documentation constant)')
    gs = nums["gaia_in_asassn_seasons"]
    print("GAIA DR4 G IN THE ASAS-SN SEASON WINDOWS (visit means; positive = fainter; against season 2018-19 of each survey; gaia_dr4_epoch.csv, asassn_seasons.csv)")
    for k in ("2017-18", "2018-19", "2019-20"):
        x = gs[k]
        if k == "2018-19":
            print(f'  season {k}: {x["n_visits"]} visits ({x["first_visit"]} to {x["last_visit"]}), mean G {x["mean_g"]:.3f}; reference season (0 by construction)')
            continue
        print(f'  season {k}: Gaia {h3(x["value"], True)} +/- {h3(x["err"])} ({x["n_visits"]} visits, {x["n_visits_before_2017_5"]} before 2017.5 and {x["n_visits_after_2017_5"]} after, {x["first_visit"]} to {x["last_visit"]});  '
              f'ASAS-SN g {h3(x["asassn_g"], True)} +/- {h3(x["asassn_err"])};  Gaia minus ASAS-SN {h3(x["gaia_minus_asassn"], True)} +/- {h3(x["gaia_minus_asassn_err"])}')
    x = gs["2017-18"]
    print(f'  season 2017-18 without its {x["n_visits_before_2017_5"]} visits before 2017.5 (the fade had not begun): Gaia {h3(x["mean_g_after_2017_5"] - gs["2018-19"]["mean_g"], True)} against 2018-19 ({x["n_visits_after_2017_5"]} visits, no error computed)')
    o = gs["season_2018_19_offset_from_before_2017_5"]
    print(f'  Gaia season 2018-19 against the visits before 2017.5 (mean G {o["baseline_mean_g"]:.3f}, {o["n_baseline_visits"]} visits): {h3(o["value"], True)} +/- {h3(o["err"])}')
    print(f'  Gaia DR4 last transit {gs["gaia_last_transit"]["value"]} (decimal year {gs["gaia_last_transit"]["decimal_year"]}): season 2019-20 is covered only to that date')
    nb = nums["neighbour"]
    print("NEIGHBOUR (Gaia DR3 4818044770206932608, G 15.8; g unless noted; asassn_neighbour.csv; positive = fainter)")
    m = nb["largest_abs_season"]
    print(f'  largest absolute season offset against 2018-19: season {m["season"]} {h3(m["value"], True)} +/- {h3(m["err"])}   (comparison stars {h3(m["comparison_min"], True)} to {h3(m["comparison_max"], True)}); '
          f'all seasons {min(x["value"] for x in nb["seasons_vs_2018_19"].values()):+.3f} to {max(x["value"] for x in nb["seasons_vs_2018_19"].values()):+.3f}')
    for k, lab in (("block_2020_24_vs_2018_19", "seasons 2020-21 to 2023-24 together against 2018-19"), ("block_2024_26_vs_2020_24", "seasons 2024-25 and 2025-26 together against 2020-21 to 2023-24")):
        x = nb[k]
        print(f'  {lab}: {h3(x["value"], True)} +/- {h3(x["err"])}   (comparison stars {h3(x["comparison_min"], True)} to {h3(x["comparison_max"], True)})')
    x = nb["gaia_dr4"]
    print(f'  Gaia DR4 G: {x["n_epochs"]} epochs, standard deviation {x["g_std"]:.4f}; after 2017.5 minus before: {h3(x["value"], True)} +/- {h3(x["err"])} (n {x["n_after"]} / {x["n_before"]})')
    x = nums["other"]["neighbour_gaia_dr3"]
    print(f'  Gaia DR3 (gaia_dr3_neighbours_60arcsec.csv): brightest star within 60 arcsec is {x["value"]}, G {x["g"]:.2f}, BP-RP {x["bp_rp"]:.2f}, {x["sep_arcsec"]:.1f} arcsec from the target '
          f'(target G {x["target_g_dr3"]:.2f}); the others: ' + "; ".join(f'G {o[1]} at {o[2]} arcsec' for o in x["others"]))
    sm = nums["skymapper"]
    print("SKYMAPPER DR4 (skymapper_offsets.csv; against comparison stars in the same images; positive = fainter; error = scatter of comparison stars put through the same statistic)")
    for b in ("u", "v", "i"):
        for sel in ("all", "ms"):
            x = sm[f"{b}_{sel}_2020_21_vs_2018_19"]
            print(f'  {b} {"all images" if sel == "all" else "main survey"}: 2020-21 minus 2018-19 {h3(x["value"], True)} +/- {h3(x["err"])}  (images {x["n_images_2018_19"]} / {x["n_images_2020_21"]}, '
                  f'2020-21 on {x["n_nights_2020_21"]} nights: {x["dates_2020_21"]}; {x["n_comp_as_large"]} of {x["n_comp_null"]} comparison stars as large; photometric error {h3(x["phot_err"])})')
    print(f'  usable images before 2017.5 per band: {sm["images_before_2017_5_used"]["value"]}')
    print(f'  hot comparison stars, same statistic: ' + ", ".join(f'{k} {h3(v_, True)}' for k, v_ in sm["hot_controls_2020_21_vs_2018_19"]["value"].items()))
    x = nums["other"]["sdss_v_spectrum"]
    print(f'SDSS-V SPECTRUM (sdss_spectrum.csv): {x["value"]} (MJD {x["mjd"]}, decimal year {x["decimal_year"]}), in ASAS-SN season {x["asassn_season"]}')
    print("wrote numbers.json")


if __name__ == "__main__":
    main()
