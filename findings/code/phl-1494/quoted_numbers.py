"""Every number the write-up of PHL 1494 (WD J0315-1645, Gaia DR4 5106303390063163008) quotes. Reads only the CSV files in this
folder; prints them and writes numbers.json.

Usage:  uv run --with numpy --with pandas --with scipy python quoted_numbers.py        (no network)
The "asassn" block (ASAS-SN Sky Patrol V3) reads asassn_window_offsets.csv, asassn_checks.csv and asassn_stars.csv.
Dependencies: numpy, pandas, scipy (one F-test). Sign convention everywhere: offset in magnitudes, POSITIVE = FAINTER.
Each quantity is {"value", "err", "def"}; "err" is a 1-sigma uncertainty (null where none applies); extra keys give ranges, counts and dates.
Offsets of different instruments are each relative to that instrument's OWN reference level (stated in each definition).
Bootstrap errors use fixed random seeds, so a rerun gives identical numbers.
"""
import json
import os

import numpy as np
import pandas as pd
from scipy import stats

import analysis as A
from visit_metrics import tcb_date

os.chdir(A.HERE)


def q(value, definition, err=None, **extra):
    if isinstance(value, (np.floating, float)):
        value = None if not np.isfinite(value) else float(value)
    d = {"value": value, "err": err, "def": definition}
    d.update(extra)
    return d


def r(x, n=4):
    return None if x is None or not np.isfinite(x) else round(float(x), n)


def mad_sd(x):
    x = np.asarray(x, float)
    return float(1.4826 * np.median(np.abs(x - np.median(x))))


# ===================================================================================================== star
def star_section():
    s = A.csv("gaia_dr4_source.csv").iloc[0]
    plx, eplx = float(s.parallax_dr4_mas), float(s.parallax_dr4_error_mas)
    G = float(s.phot_g_mean_mag_dr4)
    MG = G + 5 * np.log10(plx) - 10
    eMG = 5 / np.log(10) * eplx / plx
    MG3 = float(s.phot_g_mean_mag_dr3) + 5 * np.log10(float(s.parallax_dr3_mas)) - 10
    plx_sd = lambda M: 10 ** (-(G - M + 5) / 5) * 1000          # parallax (mas) of a star of absolute magnitude M at this G, no extinction
    o = {"gaia_dr4_source_id": q(int(s.source_id), "Gaia DR4 source id"),
         "wdj_name": q(str(s.wdj_name), "Gentile Fusillo et al. 2021 white dwarf catalogue name"),
         "G_dr4": q(r(G, 4), "Gaia DR4 mean G"), "bp_rp_dr4": q(r(float(s.bp_rp_dr4), 3), "Gaia DR4 BP-RP"),
         "parallax_dr4_mas": q(r(plx, 3), "Gaia DR4 parallax (mas)", err=r(eplx, 3)),
         "M_G": q(r(MG, 2), "Absolute G magnitude from the DR4 parallax and mean G, no extinction correction", err=r(eMG, 2)),
         "M_G_dr3": q(r(MG3, 2), "Same from the Gaia DR3 parallax and DR3 mean G"),
         "subdwarf_parallax_range_mas": q([r(plx_sd(3.5), 2), r(plx_sd(5.0), 2)],
                                          "Parallax (mas) a hot subdwarf of M_G 3.5 to 5.0 would have at this G (no extinction)"),
         "subdwarf_parallax_sigma": q(r((plx - plx_sd(5.0)) / eplx, 1), "Distance of the measured DR4 parallax from the subdwarf M_G = 5.0 value, in measurement errors"),
         "gf21_pwd": q(r(float(s.gf21_pwd), 3), "Gentile Fusillo et al. 2021 white-dwarf probability"),
         "gf21_teff_K": q(r(float(s.gf21_teff_H_K), 0), "Gentile Fusillo et al. 2021 hydrogen-atmosphere Teff (published values for this star range from 33,000 to 55,000 K)"),
         "gaia_dr4_vari_summary": q(r(float(s.dr4_vari_summary_std_g_fov), 4), "Gaia DR4 vari_summary standard deviation of the G field-of-view magnitudes (mag)",
                                    n=int(s.dr4_vari_summary_n_g_fov), range_mag=r(float(s.dr4_vari_summary_range_g_fov), 3),
                                    abbe=r(float(s.dr4_vari_summary_abbe_g_fov), 3), std_over_rms_err=r(float(s.dr4_vari_summary_std_over_rms_err), 2),
                                    vari_unsupervised_model=str(s.dr4_vari_unsupervised_model), classifier_best_class=str(s.dr4_classifier_best_class),
                                    classifier_best_prob=r(float(s.dr4_classifier_best_prob), 4))}
    return o


# ===================================================================================================== Gaia DR4
def gaia_section():
    d = A.csv("gaia_dr4_epoch.csv")
    rng = np.random.default_rng(42)
    v = A.gaia_visits(d)
    o = {"n_transits": int(len(d)), "n_transits_usable_G": int(d.g_ok.sum()), "n_visits": int(len(v)),
         "first_transit": tcb_date(d.time_tcb_d.min()), "last_transit": tcb_date(d.time_tcb_d.max())}
    res = {}
    # the two earlier windows are computed (and not claimed) so that the random draws below follow the same sequence as in the original run
    for name, w0, w1 in [("drop_vs_ref", A.REF, A.DROP), ("drop_vs_wide", A.WIDE, A.DROP), ("late_vs_ref", A.REF, A.LATE),
                         ("mid_vs_ref", A.REF, (2015.59, 2016.5)), ("early_vs_ref", A.REF, (2014.5, 2015.59))]:
        dd, e, n1, n0 = A.change(v, w1, w0, nboot=5000, rng=rng)
        res[name] = (dd, e, n1, n0)
    asym = A.change(v, A.DROP, A.REF)[1]
    ref, drop = A.window(v, A.REF), A.window(v, A.DROP)
    dd, e, n1, n0 = res["drop_vs_ref"]
    o["fade"] = q(r(dd), "Median of the visit medians of G in 2018.5-2019.0 minus the same in 2016.5-2018.2 (visit = usable transits at most 1 day apart); bootstrap over visits, 5000 draws",
                  err=r(e), n_visits_drop=n1, n_visits_ref=n0, asymptotic_err=r(asym))
    o["fade_wide_ref"] = q(r(res["drop_vs_wide"][0]), "Same, against the wider reference window 2015.6-2018.2", err=r(res["drop_vs_wide"][1]), n_visits_ref=res["drop_vs_wide"][3])
    o["recovery_2019_3_to_2020_1"] = q(r(res["late_vs_ref"][0]), "Same, window 2019.3-2020.1 against 2016.5-2018.2", err=r(res["late_vs_ref"][1]), n_visits=res["late_vs_ref"][2])
    o["before_2016_5_not_claimed"] = q([r(res["early_vs_ref"][0]), r(res["mid_vs_ref"][0])], "Median visit G in 2014.5-2015.59 and 2015.59-2016.5 minus the reference window. NOT CLAIMED: an early slow trend is not established",
                                       errs=[r(res["early_vs_ref"][1]), r(res["mid_vs_ref"][1])])
    o["reference_G"] = q(r(float(np.median(ref)), 4), "Median visit G in the reference window 2016.5-2018.2", err=r(float(ref.std(ddof=1)), 4),
                         definition_of_err="visit-to-visit standard deviation", range=[r(ref.min()), r(ref.max())], n_visits=int(len(ref)))
    o["drop_visit_range"] = q([r(drop.min()), r(drop.max())], "Range of the visit medians of G in 2018.5-2019.0 (does not overlap the reference range)", n_visits=int(len(drop)))
    o["target_significance"] = q(r(dd / asym, 1), "Fade divided by its asymptotic error (a descriptive ratio, not a probability: the windows were chosen after seeing the star)")
    # onset: last visit before the drop and first visit of the drop
    before = v[v.y < A.DROP[0]].iloc[-1]
    first = v[v.y >= A.DROP[0]].iloc[0]
    o["onset_between_visits"] = q([r(before.y, 3), r(first.y, 3)], "Decimal years of the last visit still at the reference level and of the first visit of the fade (visit mean times)",
                                  dates=[tcb_date((before.y - 2010) * 365.25), tcb_date((first.y - 2010) * 365.25)])
    # per field of view and band
    for fov in (1, 2):
        vf = A.gaia_visits(d[d.fov == fov])
        x = A.change(vf, A.DROP, A.REF, nboot=3000, rng=rng)
        o[f"fade_fov{fov}"] = q(r(x[0], 3), f"Same statistic using only transits of Gaia field of view {fov}", err=r(x[1], 3), n_visits=x[2], n_ref=x[3])
    for band in ("bp", "rp"):
        vb = A.gaia_visits(d, band)
        x = A.change(vb, A.DROP, A.REF, nboot=3000, rng=rng)
        o[f"fade_{band}"] = q(r(x[0], 3), f"Same statistic in {band.upper()} magnitudes", err=r(x[1], 3), n_visits=x[2], n_ref=x[3])
    # neighbours in the same visits
    cm = A.csv("gaia_neighbours_samevisit.csv")
    w = cm[(cm.y >= A.DROP[0]) & (cm.y < A.DROP[1])]
    dr = w["diff"].median() - cm[(cm.y >= A.REF[0]) & (cm.y < A.REF[1])]["diff"].median()
    o["neighbours_common_mode"] = q(r(1000 * w.cm.median(), 1), "Median over the drop-window visits of the median offset of the stars within 3 degrees measured in the same visits, relative to their own reference level (mmag)",
                                    n_neighbours_median=int(cm.n_cmp.median()), target_minus_common_mode_mag=r(dr, 3))
    # hot controls
    c = A.csv("gaia_hot_controls.csv")
    c = c[np.isfinite(c.dd)]
    top = c.sort_values("dd", ascending=False)
    o["hot_controls"] = q(int(len(c)), "Hot white dwarfs of the same Gaia sample with G 16.3-17.7 and BP-RP <= -0.3 and enough visits (the star itself excluded); the same statistic (2018.5-2019.0 against 2016.5-2018.2, visit medians) for each",
                          median_mmag=r(1000 * c.dd.median(), 2), robust_sd_mmag=r(1000 * mad_sd(c.dd), 1),
                          n_larger_than_target=int((c.dd >= dd).sum()), n_at_least_0_05=int((c.dd >= 0.05).sum()),
                          n_with_larger_ratio_to_error=int(((c.dd / c.dd_e) >= dd / asym).sum()))
    o["hot_controls_top"] = [dict(source_id=int(x.source_id), wdj_name=x.wdj_name, G=r(x.phot_g_mean_mag, 2), shift=r(x.dd), err=r(x.dd_e), late_shift_2019_3_to_2020_1=r(x.late), ratio=r(x.dd / x.dd_e, 1))
                             for x in top.head(4).itertuples()]
    return o, v


# ===================================================================================================== ZTF
def ztf_section(gaia_v):
    z = A.csv("ztf_target_epochs.csv")
    rng = np.random.default_rng(7)
    o, night = {}, {}
    lv = {}
    for b in "gr":
        n = A.ztf_nightly(z[z.band == b])
        night[b] = n
        lv[b] = A.ztf_season_levels(n, rng)
    o["season_levels_mmag"] = {b: {str(s): [r(1000 * x[0], 1), r(1000 * x[1], 1), x[2]] for s, x in lv[b].items()} for b in "gr"}
    o["season_levels_def"] = ("Median of the nightly mean differences (target minus the median of the comparison-star ensemble, colour term applied) of each season minus the same median over the "
                              "2021-2024 seasons; [level, bootstrap error, nights], in mmag. Season 2025 = 2025-08-13 to 2025-10-20; 47 (g) and 67 (r) comparison stars")
    o["n_epochs"] = {b: int((z.band == b).sum()) for b in "gr"}
    for b in "gr":
        l18, l24, l25 = lv[b][2018], lv[b][2024], lv[b][2025]
        o[f"ztf_{b}_2018"] = q(r(l18[0], 4), f"ZTF {b}, 2018 season level against the 2021-2024 median", err=r(l18[1], 4), nights=l18[2])
        o[f"ztf_{b}_2024"] = q(r(l24[0], 4), f"ZTF {b}, 2024 season level against the 2021-2024 median", err=r(l24[1], 4), nights=l24[2])
        o[f"ztf_{b}_2025"] = q(r(l25[0], 4), f"ZTF {b}, 2025 season (Aug-Oct 2025) level against the 2021-2024 median", err=r(l25[1], 4), nights=l25[2])
        o[f"ztf_{b}_2025_minus_2024"] = q(r(l25[0] - l24[0], 4), f"ZTF {b}, 2025 season level minus 2024 season level (the 2024 season is the lowest)")
    # the 2025 nights
    n25 = {b: night[b][night[b].season == 2025] for b in "gr"}
    allm = pd.concat([n25[b].mjd for b in "gr"])
    def mjd_date(m):
        import datetime
        return (datetime.datetime(1858, 11, 17) + datetime.timedelta(days=float(m))).strftime("%Y-%m-%d")
    nights_all = sorted(set(np.floor(z[z.season == 2025].mjd).astype(int)))
    both = n25["g"].merge(n25["r"], on="night", suffixes=("_g", "_r"))
    gr = both.diff_g - both.diff_r
    base_b = night["g"][night["g"].season.isin(A.ZTF_BASE)].merge(night["r"][night["r"].season.isin(A.ZTF_BASE)], on="night", suffixes=("_g", "_r"))
    gr0 = base_b.diff_g - base_b.diff_r
    F = float(gr.var(ddof=1) / gr0.var(ddof=1))
    p = float(stats.f.sf(F, len(gr) - 1, len(gr0) - 1))            # one-sided: is the 2025 scatter larger than in 2021-24
    o["nights_2025"] = q(len(nights_all), "Distinct ZTF nights in the 2025 season", first=mjd_date(min(nights_all)), last=mjd_date(max(nights_all)),
                         n_g=int(len(n25["g"])), n_r=int(len(n25["r"])), n_both=int(len(both)),
                         n_values_positive=int((n25["g"]["diff"] > 0).sum() + (n25["r"]["diff"] > 0).sum()), n_values=int(len(n25["g"]) + len(n25["r"])))
    last_before = max(int(m) for m in np.floor(z[z.season == 2024].mjd))
    pre25 = z[(z.mjd > 60000) & (z.season == 2024)]
    o["last_ztf_night_before_2025_season"] = q(mjd_date(last_before), "Last night with a ZTF point before the 2025 season (the onset of the 2025 fade lies after it)")
    o["g_minus_r_nightly"] = q(r(1000 * gr.mean(), 1), "Mean of (g - r) of the nightly differences on the nights with both, 2025 (mmag)", err=r(1000 * gr.std(ddof=1) / np.sqrt(len(gr)), 1),
                               sd_2025_mmag=r(1000 * gr.std(ddof=1), 1), sd_2021_24_mmag=r(1000 * gr0.std(ddof=1), 1), n_nights_2025=int(len(gr)), n_nights_2021_24=int(len(gr0)),
                               f_test_p_one_sided=r(p, 4), correlation_g_r_2025=r(float(np.corrcoef(both.diff_g, both.diff_r)[0, 1]), 2))
    for b in "gr":
        x = n25[b]["diff"].values
        o[f"nightly_sd_{b}_2025_mmag"] = q(r(1000 * x.std(ddof=1), 1), f"Standard deviation of the nightly differences in {b}, 2025 season (mmag)",
                                            sd_2021_24_mmag=r(1000 * night[b][night[b].season.isin(A.ZTF_BASE)]["diff"].std(ddof=1), 1))
    # comparison stars
    for b in "gr":
        C = A.csv("ztf_comp_season_levels.csv")
        C = C[C.band == b]
        t18, t25 = lv[b][2018][0], lv[b][2025][0]
        o[f"comp_stars_{b}"] = q(int(len(C)), f"Comparison stars of the ZTF ensemble in {b} (each measured as if it were the target, against the other stars)",
                                 robust_sd_2018_mmag=r(1000 * mad_sd(C.L18), 1), robust_sd_2025_mmag=r(1000 * mad_sd(C.L25), 1),
                                 max_2018_mmag=r(1000 * C.L18.max(), 1), max_2025_mmag=r(1000 * C.L25.max(), 1),
                                 n_2018_at_least_target=int((C.L18 >= t18).sum()), n_2025_at_least_target=int((C.L25 >= t25).sum()),
                                 n_at_least_half_target_in_both=int(((C.L18 >= t18 / 2) & (C.L25 >= t25 / 2)).sum()))
    # same-length runs in the reference seasons
    for b in "gr":
        n = night[b]
        base = n[n.season.isin(A.ZTF_BASE)].reset_index(drop=True)
        ref = base["diff"].median()
        runs = [base["diff"].values[i:i + 17].mean() - ref for i in range(len(base) - 16) if base.season.values[i:i + 17].min() == base.season.values[i:i + 17].max()]
        lvl = n[n.season == 2025]["diff"].mean() - ref
        o[f"runs_17_nights_{b}"] = q(r(1000 * max(runs), 1), f"Largest mean of any run of 17 consecutive nights inside one of the 2021-2024 seasons, minus the 2021-24 median (mmag, {b})",
                                     n_runs=len(runs), level_2025_mean_mmag=r(1000 * lvl, 1))
    # blue white dwarf controls (other hot white dwarfs, ZTF DR24, same months)
    B = A.csv("ztf_blue_white_dwarf_controls.csv")
    for b in "gr":
        x = B[B.band == b].sort_values("n25", ascending=False).drop_duplicates("source_id")
        o[f"blue_wd_controls_{b}"] = q(int(len(x)), f"Other hot white dwarfs 3.6-18.5 degrees away (G 15.5-17.8, BP-RP < -0.25) observed in the same 2025 months, one light curve per star in {b}",
                                       median_2025_level_mmag=r(1000 * x.L25.median(), 1), median_err_mmag=r(1000 * 1.2533 * mad_sd(x.L25) / np.sqrt(len(x)), 1),
                                       robust_sd_mmag=r(1000 * mad_sd(x.L25), 1), n_at_least_40_mmag=int((x.L25 >= 0.04).sum()))
    # join with Gaia
    nz = pd.concat([night[b].assign(b=b) for b in "gr"])
    nz["y"] = A.year_mjd(nz.mjd)
    rows = []
    for _, g in gaia_v[gaia_v.y > 2018.55].iterrows():
        w = nz[abs(nz.y - g.y) < 20 / 365.25]
        if len(w) >= 3:
            rows.append(dict(y=g.y, gaia=g.m - np.median(A.window(gaia_v, A.REF)), ztf=w["diff"].mean(), se=w["diff"].std(ddof=1) / np.sqrt(len(w))))
    J = pd.DataFrame(rows)
    J["d"] = J.gaia - J.ztf
    pf = np.polyfit(J.ztf, J.gaia, 1)
    first = nz.y.min()
    o["gaia_ztf_join"] = q(r(1000 * J.d.mean(), 1), "Mean of (Gaia fade - ZTF level) over the Gaia visits after 2018.55 that have at least 3 ZTF nightly values within 20 days (mmag; ZTF g and r pooled)",
                           err=r(1000 * J.d.std(ddof=1) / np.sqrt(len(J)), 1), n_pairs=int(len(J)), rms_after_offset_mmag=r(1000 * J.d.std(ddof=1), 1),
                           median_ztf_error_mmag=r(1000 * J.se.median(), 1), slope=r(float(pf[0]), 2), correlation=r(float(np.corrcoef(J.ztf, J.gaia)[0, 1]), 2))
    f30 = nz[nz.y < first + 30 / 365.25]["diff"].mean()
    gm = gaia_v[(gaia_v.y > 2018.5) & (gaia_v.y < 2018.76)]
    o["first_30_days_ztf"] = q(r(1000 * f30, 1), "Mean ZTF difference (g and r nights pooled, against 2021-24) in the first 30 days of ZTF data, from 2018-08-01 on (mmag)",
                               first_night_year=r(first, 3), gaia_same_period_mmag=r(1000 * (gm.m.mean() - np.median(A.window(gaia_v, A.REF))), 1))
    return o


# ===================================================================================================== DECam, SkyMapper, other
def other_section():
    o = {}
    N = A.csv("decam_nsc_2018_exposures.csv")
    for flt in "giz":
        x = N[(N["filter"] == flt) & (N.is_post == 1)]
        t = x[x.is_target == 1].iloc[0]
        nul = x[(x.is_target == 0) & (abs(x.pre_median_mag - t.target_median_mag_all_exposures) < 1.5)]
        pre = N[(N["filter"] == flt) & (N.is_post == 0) & (N.is_target == 1)]
        o[f"decam_nsc_{flt}"] = q(r(t.offset_vs_ensemble, 3), f"DECam (NOIRLab Source Catalog DR2) {flt}: the target's magnitude in the exposure minus its mean over the earlier exposures, after the per-exposure zero point from the other stars; exposure {t.exposure}",
                                  year=float(t.year), n_null_stars=int(len(nul)), null_median=r(nul.offset_vs_ensemble.median(), 4), null_robust_sd=r(mad_sd(nul.offset_vs_ensemble), 4),
                                  null_max=r(nul.offset_vs_ensemble.max(), 3), n_null_at_least_target=int((nul.offset_vs_ensemble >= t.offset_vs_ensemble).sum()),
                                  n_earlier_exposures=int(len(pre)), earlier_offsets_sd=r(pre.offset_vs_ensemble.std(ddof=1), 4), earlier_offsets_range=[r(pre.offset_vs_ensemble.min(), 3), r(pre.offset_vs_ensemble.max(), 3)],
                                  ccd=int(t.ccd), x=int(t.x), y=int(t.y))
    # SkyMapper g
    S = A.csv("skymapper_epochs.csv")
    for lab, same in (("all_pre", False), ("same_exptime_pre", True)):
        st = A.skymapper_change(S, pre_same_exptime=same)[0]
        o[f"skymapper_g_{lab}"] = q(r(st["target"], 3), "SkyMapper DR4 g: mean of the target's two images of 2018.7 and 2019.0 minus its mean in the images before 2016.5, after a per-image zero point from the comparison stars" + (" (same exposure time as the fade images only)" if same else ""),
                                    n_fade_images=st["n_fade"], n_pre_images=st["n_pre"], n_comparison_stars=st["n_comp"], null_median=r(st["null_median"], 3), null_robust_sd=r(st["null_robust_sd"], 3),
                                    n_null_at_least_target=st["n_null_ge_target"], n_noise_matched_stars=st["n_similar_err"], n_noise_matched_at_least_target=st["n_similar_ge_target"])
    # DECam image-level 2025 and 2018
    D = A.csv("decam_image_level_target.csv")
    x25 = D[D.year > 2025]
    good = x25[x25.ccd == 14].iloc[0]
    o["decam_2025_11_02_g"] = q(r(good.offset_from_pre2018_mean, 3), "DECam g exposure of 2025-11-02 (CCD 14, 37 comparison stars): image-level aperture photometry of the target minus its mean before 2018.2; one usable exposure (the other, on CCD 30, has the star 45 pixels from the edge and is not used)",
                                err=r(good.offset_err, 3), systematic_floor_mag=[0.02, 0.04], exposure=str(good.exposure), n_exposures_that_date=int(len(x25)))
    g18 = D[(D.band == "g") & (D.year.between(2018.8, 2018.9))].iloc[0]
    o["decam_image_level_g_2018_85"] = q(r(g18.offset_from_pre2018_mean, 3), "Same image-level pipeline on the g exposure of 2018-11-07; the NSC catalogue gives +0.065 for it, so the g systematic of this pipeline is 0.02-0.04")
    return o


# ===================================================================================================== ZTF science images
def pixel_section():
    dm = A.csv("ztf_pixel_check_diffmags.csv")
    o = {}
    for band in ("zg", "zr"):
        rows = {}
        for sid, g in dm[dm.band == band].groupby("star"):
            st = {}
            for s in (2024, 2025):
                x = g[g.season == s].dmag.dropna().values
                if len(x) >= 3:
                    med = np.median(x)
                    mad = 1.4826 * np.median(abs(x - med)) + 1e-9
                    x = x[abs(x - med) < 4 * mad]
                st[s] = (x.mean(), x.std(ddof=1) / np.sqrt(len(x)), len(x))
            rows[sid] = (st[2025][0] - st[2024][0], float(np.hypot(st[2025][1], st[2024][1])), st[2024][2], st[2025][2])
        T = rows.pop("T")
        ch = np.array([v[0] for v in rows.values()])
        allv = sorted([abs(v[0]) for v in rows.values()] + [abs(T[0])], reverse=True)
        o[f"pixel_check_{band}"] = q(r(T[0], 3), f"ZTF science-image aperture photometry (1.5 FWHM), {band}: target minus a leave-one-out ensemble of isolated check stars, 2025 season mean minus 2024 season mean (4-sigma MAD clipping; positive = fainter in 2025)",
                                     err=r(T[1], 3), n_exposures_2024=T[2], n_exposures_2025=T[3], n_check_stars=int(len(ch)), check_mean=r(ch.mean(), 4), check_sd=r(ch.std(ddof=1), 3),
                                     check_largest_abs=r(max(abs(ch)), 3), target_rank_by_abs_change=1 + int((np.array(allv) > abs(T[0])).sum()))
    sc = A.csv("ztf_pixel_check_season_change.csv")
    for band in ("zg", "zr"):
        t = sc[(sc.band == band) & (sc.star == "T")]
        o[f"pixel_check_{band}_by_aperture"] = q([r(x, 3) for x in t.delta_2025_minus_2024], f"Same change for apertures of {list(t.aperture_fwhm)} FWHM (read from the table, not recomputed)", aperture_fwhm=[float(a) for a in t.aperture_fwhm],
                                                  errs=[r(x, 3) for x in t.err])
    return o


WINDOWS = {"aug_oct_2025": ("2025-08-13", "2025-10-20"), "oct2025_feb2026": ("2025-10-23", "2026-02-04"), "aug_oct_2026": ("2026-08-29", "2026-10-07"),
           "oct_nov_2025": ("2025-10-23", "2025-11-11"), "nov_dec_2025": ("2025-11-24", "2025-12-21")}


def _clip(x):
    x = x[np.isfinite(x)]
    if len(x) >= 4:
        med = np.median(x)
        mad = 1.4826 * np.median(abs(x - med)) + 1e-9
        x = x[abs(x - med) < 4 * mad]
    return x


def _offset(g, lo, hi, smax):
    """Mean of the clipped differential magnitudes of one star in a date window (seeing <= smax). The column dmag is already
    normalised to the star's own 2024-season median; the error adds the 2024 standard error."""
    ref = _clip(g[g.season == "2024"].dmag.values)
    x = _clip(g[(g.date >= lo) & (g.date <= hi) & (g.seeing <= smax)].dmag.values)
    return x.mean(), float(np.hypot(x.std(ddof=1) / np.sqrt(len(x)), ref.std(ddof=1) / np.sqrt(len(ref)))), len(x)


def pixel_window_section():
    dm = A.csv("ztf_pixel_2024_26_diffmags.csv")
    o = {}
    new = dm[(dm.star == "T") & (dm.season == "new")]
    o["pixel_new_exposures"] = q(int(len(new)), "Clean public ZTF science images of field 301, rcid 47, 2025-10-23 to 2026-10-07 measured (g and r)",
                                 n_g=int((new.band == "zg").sum()), n_r=int((new.band == "zr").sum()), first=new.date.min(), last=new.date.max(),
                                 last_g=new[new.band == "zg"].date.max(), last_r=new[new.band == "zr"].date.max(),
                                 seeing_range_new=[float(new.seeing.min()), float(new.seeing.max())],
                                 seeing_range_2024_2025_reference=[float(dm[(dm.star == "T") & (dm.season != "new")].seeing.min()), float(dm[(dm.star == "T") & (dm.season != "new")].seeing.max())])
    for band in ("zg", "zr"):
        B = dm[dm.band == band]
        o[f"pixel_n_check_stars_{band}"] = q(int(B[B.star != "T"].star.nunique()), f"Check stars used in {band}")
        res = {}
        for wn, (lo, hi) in WINDOWS.items():
            r_ = {sid: _offset(g, lo, hi, 2.4) for sid, g in B.groupby("star")}
            T = r_.pop("T")
            c = np.array([v[0] for v in r_.values()])
            top = max(r_, key=lambda k: r_[k][0])
            res[wn] = (T, c)
            o[f"pixel_window_{band}_{wn}"] = q(r(T[0], 3), f"Target minus its 2024-season mean, window {lo} to {hi}, {band}, exposures with seeing <= 2.4 arcsec only (4-sigma MAD clipping; each star against the ensemble of the other check stars; positive = fainter). Error combines window and 2024 standard errors",
                                              err=r(T[1], 3), n=T[2], check_min=r(c.min(), 3), check_max=r(c.max(), 3), check_median=r(np.median(c), 4), target_minus_check_median=r(T[0] - np.median(c), 3),
                                              check_with_largest_offset=top, check_largest_offset=r(r_[top][0], 3))
        a, b = res["oct2025_feb2026"][0], res["aug_oct_2026"][0]
        d = a[0] - b[0]
        o[f"pixel_decrease_2026_{band}"] = q(r(d, 3), f"{band}: Oct 2025-Feb 2026 offset minus Aug-Oct 2026 offset (positive = 2026 less faint)",
                                            sigma_with_reference_error=r(d / np.hypot(a[1], b[1]), 2))
    # all check stars of one band that fade by more than 0.03 in any seeing-matched window after 2025-10-20
    for band in ("zg", "zr"):
        mx = max(o[f"pixel_window_{band}_{w}"]["check_max"] for w in ("oct2025_feb2026", "aug_oct_2026"))
        o[f"pixel_check_max_{band}"] = q(mx, f"{band}: largest check-star offset in the two windows after 2025-10-20 (the star itself: see pixel_window_{band}_*)")
    # facts quoted from the independent re-measurement (41 exposures per band, own code, own check stars); its table is not in this package
    o["independent_remeasurement_not_recomputable_here"] = q("see keys", "Values quoted in the entry that come from the other agent's own re-measurement and cannot be recomputed from the tables here",
                                                            exposures_per_band=41, agreement_with_these_numbers_mag=0.014, check_star_g_minus_r_range=[0.5, 1.6], star_g_minus_r=-0.4,
                                                            faint_red_check_star_r_offsets_in_that_pipeline=[0.068, 0.050, 0.033], airmass_sky_colour_term_effect_below_mag=0.01)
    return o


# ===================================================================================================== ASAS-SN
ASASSN_WINDOWS = {"season_2018_19": "2018-07-05..2019-05-15", "season_2019_20": "2019-20 season", "season_2020_21": "2020-21 season",
                  "season_2021_22": "2021-22 season", "season_2022_23": "2022-23 season", "reference_part_1": "2023-07-01..2024-05-15 (REF part 1)",
                  "reference_part_2": "2024-05-16..2025-03-31 (REF part 2)", "window_A": "2025-08-13..2026-03-31 (TEST-A)",
                  "window_B": "2026-07-01..2026-11-18 (TEST-B)"}


def asassn_section():
    """ASAS-SN Sky Patrol V3 g, five cameras. Reads asassn_window_offsets.csv, asassn_checks.csv, asassn_stars.csv only."""
    T = A.csv("asassn_window_offsets.csv")
    C = A.csv("asassn_checks.csv").set_index("name")
    S = A.csv("asassn_stars.csv")
    o = {"n_stars": q(int(len(S)), "Stars in asassn_stars.csv: the target and its comparison stars", comparison_stars=int((S.role == "comp").sum()))}
    ref = "against the reference 2023-07-01 to 2025-03-31 (sky-noise-weighted exposures, five g cameras combined, positive = fainter)"
    allc = T[T.camera == "all"]
    cmax = {}
    for key, w in ASASSN_WINDOWS.items():
        g = allc[allc.window == w]
        t = g[g.role == "target"].iloc[0]
        c = g[g.role == "comparison"].offset_mag
        cmax[key] = float(c.abs().max())
        per = T[(T.window == w) & (T.role == "target") & (T.camera != "all")].set_index("camera")
        csd = {cam: float(T[(T.window == w) & (T.role == "comparison") & (T.camera == cam)].offset_mag.std(ddof=1)) for cam in per.index}
        o[f"offset_{key}"] = q(r(float(t.offset_mag), 4), f"ASAS-SN g offset of the star in {w} {ref}; error = standard deviation of the {len(c)} comparison stars' offsets (each against the other 11)",
                              err=r(float(c.std(ddof=1)), 4), n_exp=int(t.n_exp), n_reference_exp=int(t.n_ref), n_comparison=int(len(c)),
                              comparison_max_abs=r(cmax[key], 4), comparison_mean=r(float(c.mean()), 4),
                              per_camera={cam: r(float(x.offset_mag), 4) for cam, x in per.iterrows()},
                              per_camera_n_exp={cam: int(x.n_exp) for cam, x in per.iterrows()},
                              per_camera_comparison_sd={cam: r(csd[cam], 4) for cam in per.index},
                              per_camera_sigma={cam: r(float(x.offset_mag) / csd[cam], 1) for cam, x in per.iterrows()},
                              cameras_fainter=int((per.offset_mag > 0).sum()), n_cameras=int(len(per)))
    o["comparison_max_abs_test_windows"] = q(r(max(cmax["window_A"], cmax["window_B"]), 4),
                                            "Largest absolute offset of any of the 12 comparison stars in the two windows after 2025-08-13 (camera 'all')")
    o["comparison_max_abs_all_windows"] = q(r(max(cmax.values()), 4), "Same over all nine windows of the table")
    wa, wb = o["offset_window_A"], o["offset_window_B"]
    o["n_cameras_star_fainter_window_A"] = q(wa["cameras_fainter"], "Number of the five g cameras in which the star is fainter than in the reference, window A", of=wa["n_cameras"])
    o["per_camera_sigma_range_window_A"] = q([min(wa["per_camera_sigma"].values()), max(wa["per_camera_sigma"].values())],
                                             "Window A: smallest and largest single-camera offset of the star in units of that camera's comparison-star scatter (standard deviation of the 12 comparison rows of that camera)")
    for key in ("offset_window_B",):
        o["camera_bG_window_B"] = q(o[key]["per_camera"]["bG"], "Offset of the star in camera bG alone, window B, against the reference (sky-noise weighted)", n_exp=o[key]["per_camera_n_exp"]["bG"])
        o["camera_bk_window_B"] = q(o[key]["per_camera"]["bk"], "Offset of the star in camera bk alone, window B, against the reference (sky-noise weighted)", n_exp=o[key]["per_camera_n_exp"]["bk"])
    ch = {"window_A_without_bG": "Window A without camera bG: offset, error = comparison-star scatter, exposures",
          "window_B_without_bG": "Window B without camera bG: offset, error = comparison-star scatter, exposures",
          "window_A_equal_weight": "Window A, every exposure weighted equally",
          "window_B_equal_weight": "Window B, every exposure weighted equally",
          "window_A_dec16_mar31": "2025-12-16 to 2026-03-31 alone (part of window A)"}
    for k, lab in ch.items():
        x = C.loc[k]
        o[k] = q(r(float(x.value_mag), 4), f"{lab} ({x.definition}); error = standard deviation of the comparison stars", err=r(float(x.err_mag), 4), n_exp=int(x.n_exp))
    x = C.loc["median_single_exposure_snr"]
    o["median_single_exposure_snr"] = q(r(float(x.value_mag), 1), "Median of flux/flux_err of the star over all its quality-0 exposures in the five g cameras (a ratio, not magnitudes)", n_exp=int(x.n_exp))
    return o


def main():
    out = {"star": star_section()}
    out["gaia"], v = gaia_section()
    out["ztf"] = ztf_section(v)
    out["other_surveys"] = other_section()
    out["ztf_pixel_check"] = pixel_section()
    out["ztf_pixel_windows"] = pixel_window_section()
    out["asassn"] = asassn_section()
    json.dump(out, open("numbers.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    print(json.dumps(out, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)))


if __name__ == "__main__":
    main()
