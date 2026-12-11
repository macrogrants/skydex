"""Every number the write-up of KUV 21168+7338 quotes. Reads only the CSV files in this folder; prints them and writes numbers.json.

Usage:  uv run --with numpy --with pandas python quoted_numbers.py        (no network)
Dependencies: numpy, pandas. Sign convention everywhere: offset in magnitudes, POSITIVE = FAINTER.
Each quantity is {"value", "err", "def"}; "err" is a 1-sigma uncertainty (null where none applies); extra keys give ranges, counts and dates.
Gaia and ZTF offsets are each relative to that instrument's own level (Gaia: the mean of the visits 2015.55-2017.95; ZTF: differences between
the 2018.20-2018.45 and 2018.55-2018.90 windows, because ZTF has no data before 2018.2). The ZTF series is put on Gaia's scale only in section
"recovery", with a fit to the overlap.
Bootstrap resamples use fixed seeds, so the numbers are reproducible; the bootstrap errors vary in the last digit with the seed.
"""
import json
import os

import numpy as np
import pandas as pd

from visit_metrics import visits, tcb_date, mjd_date

os.chdir(os.path.dirname(os.path.abspath(__file__)))
TID = 2274129833990167680
PRE = (2015.55, 2017.95)
WIN = {"A": (2018.0, 2018.4), "B": (2018.55, 2018.9), "C": (2018.9, 2019.5), "D": (2019.5, 2020.1)}
ZA, ZB = (2018.20, 2018.45), (2018.55, 2018.90)       # ZTF windows before and after the drop


def q(value, definition, err=None, **extra):
    d = {"value": None if value is None or (isinstance(value, float) and not np.isfinite(value)) else value, "err": err, "def": definition}
    d.update(extra)
    return d


def r(x, n=4):
    return None if x is None or not np.isfinite(x) else round(float(x), n)


def mm(x, n=1):
    """magnitudes -> millimagnitudes, rounded"""
    return r(1e3 * x, n)


def inwin(yr, w):
    return (yr >= w[0]) & (yr < w[1])


def boot_mean_diff(a, b, rng, n=4000):
    a, b = np.asarray(a, float), np.asarray(b, float)
    s = [rng.choice(b, len(b)).mean() - rng.choice(a, len(a)).mean() for _ in range(n)]
    return float(b.mean() - a.mean()), float(np.std(s))


# ===================================================================================================== Gaia DR4
def gaia_section():
    d = pd.read_csv("gaia_dr4_epoch.csv")
    d["yr"] = d.decimal_year
    src = pd.read_csv("gaia_dr4_source.csv").iloc[0]
    t = d[d.g_ok == 1].copy()
    # BP/RP: drop values more than 0.2 mag from the band median (gross outliers), as in the checks of the rulings
    for b in ("bp_mag", "rp_mag"):
        m = t[b].median()
        t.loc[(t[b] - m).abs() > 0.2, b] = np.nan
    v = visits(t.assign(time_tcb_d=t.time_tcb_d))
    out = {"n_transits": int(len(d)), "n_transits_usable_G": int(len(t)), "n_visits": int(len(v)),
           "first_transit": tcb_date(d.time_tcb_d.min()), "last_transit": tcb_date(d.time_tcb_d.max()),
           "dr3_phot_variable_flag": q(str(src.dr3_phot_variable_flag), "phot_variable_flag of the star in Gaia DR3 (gaia_dr4_source.csv; DR3 used data to 2017-05)")}
    # ---- levels
    pre_t, pre_v = t[inwin(t.yr, PRE)], v[inwin(v.yr, PRE)]
    mg = float(pre_t.g_mag.mean())
    mv = float(pre_v.m.mean())
    sdv = float(pre_v.m.std(ddof=1))
    sdt = float(pre_t.g_mag.std(ddof=1))
    out["pre_level"] = q(r(mg, 4), "Mean G of the usable transits 2015.55-2017.95", err=r(sdt / np.sqrt(len(pre_t)), 4), n_transits=int(len(pre_t)),
                         transit_scatter_mmag=mm(sdt), n_visits=int(len(pre_v)), visit_mean=r(mv, 4), visit_scatter_mmag=mm(sdv),
                         first_visit=tcb_date(pre_v.t.iloc[0]), last_visit=tcb_date(pre_v.t.iloc[-1]))

    def lvl(x):
        x = np.asarray(x, float)
        x = x[np.isfinite(x)]
        return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x))), len(x)

    L = {}
    for band, col, vcol in (("G", "g_mag", "m"), ("BP", "bp_mag", "bp"), ("RP", "rp_mag", "rp")):
        for k, w in {"pre": PRE, **WIN}.items():
            L[(band, k)] = (lvl(t[inwin(t.yr, w)][col]), lvl(v[inwin(v.yr, w)][vcol]))
    wlab = {k: f"{w[0]}-{w[1]}" for k, w in WIN.items()}
    for k in WIN:
        (mt, st, nt), (mvv, sv, nv) = L[("G", k)]
        (pt, spt, npt), (pv, spv, npv) = L[("G", "pre")]
        out[f"G_{k}_minus_pre"] = {
            "transit": q(mm(mt - pt), f"Mean G of usable transits in window {k} ({wlab[k]}) minus the pre-2018 transit mean, mmag; error = standard errors in quadrature",
                         err=mm(np.hypot(st, spt)), n_transits=nt),
            "visit": q(mm(mvv - pv), f"Mean of the visit G values in window {k} minus the pre-2018 visit mean, mmag; error = the star's own pre-2018 visit scatter x sqrt(1/n + 1/n_pre)",
                       err=mm(sdv * np.sqrt(1 / nv + 1 / npv)), n_visits=nv)}
    # B minus A
    (At, sAt, nAt), (Av, sAv, nAv) = L[("G", "A")]
    (Bt, sBt, nBt), (Bv, sBv, nBv) = L[("G", "B")]
    out["G_B_minus_A"] = {"transit": q(mm(Bt - At), "Window B minus window A, transit means, mmag", err=mm(np.hypot(sAt, sBt))),
                          "visit": q(mm(Bv - Av), "Window B minus window A, visit means, mmag; error = the star's own pre-2018 visit scatter x sqrt(1/nA + 1/nB); "
                                     "the standard errors of the visit means in quadrature give the larger value in err_own_sem",
                                     err=mm(sdv * np.sqrt(1 / nAv + 1 / nBv)), err_own_sem=mm(np.hypot(sAv, sBv)))}
    vA, vB = v[inwin(v.yr, WIN["A"])], v[inwin(v.yr, WIN["B"])]
    out["every_B_visit_fainter_than_every_A_visit"] = q(bool(vB.m.min() > vA.m.max()), "Faintest A visit and brightest B visit",
                                                        faintest_A=r(vA.m.max(), 4), brightest_B=r(vB.m.min(), 4))
    # the two visits either side of the gap
    last_a = v[v.yr < 2018.5].iloc[-1]
    first_b = v[v.yr >= 2018.5].iloc[0]
    out["visits_around_drop"] = q(mm(first_b.m - last_a.m), "G of the first visit after 2018.5 minus the last visit before, mmag (adjacent visits)",
                                  last_before=tcb_date(last_a.t), first_after=tcb_date(first_b.t), n_days=r(first_b.t - last_a.t, 1))
    # BP and RP, B minus A
    for band in ("BP", "RP"):
        (a_t, sa_t, _), (a_v, sa_v, _) = L[(band, "A")]
        (b_t, sb_t, _), (b_v, sb_v, _) = L[(band, "B")]
        out[f"{band}_B_minus_A"] = {"transit": q(mm(b_t - a_t), f"{band}: window B minus window A, transit means, mmag", err=mm(np.hypot(sa_t, sb_t))),
                                    "visit": q(mm(b_v - a_v), f"{band}: window B minus window A, visit means, mmag", err=mm(np.hypot(sa_v, sb_v)))}
    dbp, ebp = L[("BP", "B")][0][0] - L[("BP", "A")][0][0], np.hypot(L[("BP", "A")][0][1], L[("BP", "B")][0][1])
    drp, erp = L[("RP", "B")][0][0] - L[("RP", "A")][0][0], np.hypot(L[("RP", "A")][0][1], L[("RP", "B")][0][1])
    out["BP_RP_ratio"] = q(r(dbp / drp, 2), "BP depth over RP depth (transit means, window B minus window A)",
                           err=r(abs(dbp / drp) * np.hypot(ebp / abs(dbp), erp / abs(drp)), 2))
    # field of view, B minus A (transits)
    fov = {}
    for f in (1, 2):
        x = t[t.fov == f]
        a, b = x[inwin(x.yr, WIN["A"])].g_mag, x[inwin(x.yr, WIN["B"])].g_mag
        fov[f] = q(mm(b.mean() - a.mean()), f"Window B minus window A, G transits of field of view {f}, mmag", n_A=int(len(a)), n_B=int(len(b)))
    out["G_B_minus_A_by_fov"] = fov
    # the early visits that are left out of the baseline
    early = v[(v.yr > 2014.5) & (v.yr < 2015.55)]
    out["visits_before_baseline"] = [{"date": tcb_date(x.t), "G_minus_pre_mmag": mm(x.m - mg), "BP_minus_pre_median_mmag":
                                      mm(x.bp - float(pre_t.bp_mag.median())) if np.isfinite(x.bp) else None} for x in early.itertuples()]
    out["visit_offsets_2018_on"] = [[tcb_date(x.t), mm(x.m - mg)] for x in v[v.yr >= 2018.0].itertuples()]
    out["last_visit"] = q(mm(v.m.iloc[-1] - mg), "Last Gaia DR4 visit minus the pre-2018 transit mean, mmag", date=tcb_date(v.t.iloc[-1]))
    return out, v, mg


# ===================================================================================================== Gaia controls
def controls_section():
    C = pd.read_csv("gaia_controls_hot.csv")
    me = C[C.source_id == TID].iloc[0]
    H = C[(C.source_id != TID) & (C.BR <= -0.3) & C.G.between(13.5, 16.5)].copy()
    for k in ("BA", "AP", "BP"):
        H["z" + k] = H[k] / (H.sd_pre * np.sqrt(1 / H.nA + 1 / H.nB if k == "BA" else 1 / H.nA + 1 / H.nP if k == "AP" else 1 / H.nB + 1 / H.nP))
    zme = me.BA / (me.sd_pre * np.sqrt(1 / me.nA + 1 / me.nB))
    ba = 1e3 * H.BA
    med = float(ba.median())
    rsd = float(1.4826 * np.median(np.abs(ba - med)))
    near = H[H.G.between(14.3, 15.3)]
    o = {"n_hot_controls": int(len(H)),
         "definition": q(None, "Hot white dwarfs of the same Gaia DR4 epoch-photometry sample: BP-RP <= -0.3 and G 13.5-16.5, at least 8 visits in 2015.55-2017.95 and 2 visits in each of windows A and B; "
                               "same visit rule and windows as the star; the target is not in the control set"),
         "B_minus_A_median_mmag": q(r(med, 1), "Median over the controls of window B minus window A (visit means)"),
         "B_minus_A_robust_sd_mmag": q(r(rsd, 1), "1.4826 x median absolute deviation of the same quantity"),
         "star_B_minus_A_mmag": q(mm(me.BA), "The star's value"),
         "controls_with_B_minus_A_at_least_star": int((H.BA >= me.BA).sum()),
         "star_z": q(r(zme, 1), "B minus A over (the star's own pre-2018 visit scatter x sqrt(1/nA + 1/nB))"),
         "highest_control_z": q(r(float(H.zBA.max()), 1), "Same z for the most extreme brightening-to-fading control (largest z)"),
         "controls_with_z_at_least_star": int((H.zBA >= zme).sum()),
         "star_pre_visit_scatter_mmag": q(mm(me.sd_pre), "Visit-to-visit standard deviation 2015.55-2017.95"),
         "controls_G14p3_15p3": q(int(len(near)), "Controls with G 14.3-15.3: median visit scatter (mmag) in value2, number noisier than the star in value3",
                                  median_scatter_mmag=mm(float(near.sd_pre.median())), n_noisier_than_star=int((near.sd_pre >= me.sd_pre).sum())),
         "star_A_minus_pre_mmag": q(mm(me.AP), "Window A (2018.0-2018.4) minus the pre-2018 level, visit means"),
         "controls_as_bright_in_A": int((H.AP <= me.AP).sum())}
    return o


# ===================================================================================================== ZTF
def nightly(E, col, am=None, k=0.0):
    x = E.assign(v=E[col] - k * (E.X - 1.5)) if am else E.assign(v=E[col])
    n = x.groupby("night").agg(v=("v", "mean"), mjd=("mjd", "mean"), X=("X", "mean"), n=("v", "size"))
    n["yr"] = 2000.0 + (n.mjd - 51544.5) / 365.25
    return n


def amfit(E):
    """Airmass slope of the target-minus-ensemble offset, fitted outside 2018.45-2018.95 with a free offset per half-year."""
    yrs = 2000.0 + (E.mjd.to_numpy() - 51544.5) / 365.25
    y, X = E.dT.to_numpy(), E.X.to_numpy()
    ok = np.isfinite(y) & ~((yrs > 2018.45) & (yrs < 2018.95))
    h = np.floor((yrs[ok] - 2018.0) * 2).astype(int)
    Zm = pd.get_dummies(h).astype(float).values
    A = np.hstack([Zm, (X[ok] - 1.5)[:, None]])
    cf, *_ = np.linalg.lstsq(A, y[ok], rcond=None)
    res = y[ok] - A @ cf
    cov = res.var(ddof=A.shape[1]) * np.linalg.inv(A.T @ A)
    return float(cf[-1]), float(np.sqrt(cov[-1, -1]))


def ztf_section(vis, mg):
    E = pd.read_csv("ztf_target_exposures.csv")
    S = pd.read_csv("ztf_comp_summary.csv")
    rng = np.random.default_rng(11)
    out = {}
    nights, kk = {}, {}
    for band in "gr":
        e = E[E.band == band].reset_index(drop=True)
        k, ke = amfit(e)
        kk[band] = k
        comps = S[(S.band == band) & (S.is_target == 0)]
        tgt = S[(S.band == band) & (S.is_target == 1)].iloc[0]
        o = {"n_exposures": int(len(e)), "n_comparison_stars": int(len(comps)),
             "target_g_minus_r": q(r(tgt.gr, 3), "g-r of the star from its own ZTF median magnitudes"),
             "comparison_g_minus_r_range": q([r(comps.gr.min(), 2), r(comps.gr.max(), 2)], "Range of g-r of the comparison stars of this band"),
             "airmass_slope_mmag": q(mm(k), "Airmass slope of target-minus-ensemble (mmag per airmass), free offset per half-year, fitted outside 2018.45-2018.95", err=mm(ke)),
             "mean_airmass_A_B": [r(e[inwin(2000 + (e.mjd - 51544.5) / 365.25, ZA)].X.mean(), 3), r(e[inwin(2000 + (e.mjd - 51544.5) / 365.25, ZB)].X.mean(), 3)]}
        # comparison-star prediction of the airmass slope at the star's colour
        pc = np.polyfit(comps.gr.to_numpy(), comps.airmass_slope.to_numpy(), 1)
        o["airmass_slope_predicted_from_comparison_colour_mmag"] = q(mm(np.polyval(pc, tgt.gr)), "Linear fit of the comparison stars' own airmass slopes against g-r, evaluated at the star's g-r")
        for lab, col, am in (("differential", "dT", False), ("differential_airmass_corrected", "dT", True), ("target_only", "T", False)):
            n = nightly(e, col, am, k)
            a, b = n.v[inwin(n.yr, ZA)].to_numpy(), n.v[inwin(n.yr, ZB)].to_numpy()
            dm, s = boot_mean_diff(a, b, rng)
            o[f"step_{lab}"] = q(mm(dm), {"differential": "Mean of the nightly offsets of the star minus the comparison-star ensemble in window 2018.55-2018.90 minus 2018.20-2018.45, mmag (bootstrap over nights)",
                                          "differential_airmass_corrected": "The same after removing the fitted airmass term",
                                          "target_only": "The star's own colour-corrected magnitudes with no comparison stars"}[lab],
                                 err=mm(s), n_nights_A=int(len(a)), n_nights_B=int(len(b)))
        # comparison stars: same windows, same estimator, no bootstrap
        for lab, col in (("no_airmass", "step_no_airmass"), ("airmass_corrected", "step_airmass_corrected")):
            st = comps[col].dropna().to_numpy()
            tv = (o["step_differential"] if lab == "no_airmass" else o["step_differential_airmass_corrected"])["value"] / 1e3
            o[f"comparison_steps_{lab}"] = q(int(len(st)), "Number of comparison stars with a step; the step of each, mmag: sd in value 'sd_mmag'",
                                             sd_mmag=mm(st.std(ddof=0)), mean_mmag=mm(st.mean()), n_as_large_as_star=int((np.abs(st) >= abs(tv)).sum()),
                                             max_abs_mmag=mm(np.abs(st).max()))
        out[band] = o
        nights[band] = nightly(e, "dT", True, k)
    # ---- date of the drop in r: single-step fit to nightly means of the differential offsets (no airmass term), MJD 58190-58450
    er = E[E.band == "r"]
    n = nightly(er, "dT")
    x = n[(n.mjd > 58190) & (n.mjd < 58450)].sort_values("mjd")
    tt, vv = x.mjd.to_numpy(), x.v.to_numpy()
    best = []
    for j in range(4, len(vv) - 3):
        res = np.r_[vv[:j] - vv[:j].mean(), vv[j:] - vv[j:].mean()]
        best.append((float(np.sum(res ** 2)), j))
    c0, j0 = min(best)
    s2 = c0 / (len(vv) - 2)
    null = float(np.sum((vv - vv.mean()) ** 2))
    allc = S[S.is_target == 0]
    out["comparison_redder_than_star"] = q([r(allc.gr.min() - float(S[S.is_target == 1].gr.iloc[0]), 2), r(allc.gr.max() - float(S[S.is_target == 1].gr.iloc[0]), 2)],
                                           "Range over all comparison stars (both bands) of (their g-r minus the star's g-r), mag")
    out["r"]["drop_date"] = q(None, "Single-step fit to the nightly means of the differential r offsets (MJD 58190-58450): the step lies between the last night before it and the first night after",
                              last_night_before=mjd_date(tt[j0 - 1]), first_night_after=mjd_date(tt[j0]), mjd_before=r(tt[j0 - 1], 2), mjd_after=r(tt[j0], 2),
                              fitted_step_mmag=mm(vv[j0:].mean() - vv[:j0].mean()), night_scatter_mmag=mm(np.sqrt(s2)), delta_chi2_vs_no_step=r((null - c0) / s2, 0))
    # ---- Gaia against ZTF r (and g): visits 2018.15-2020.1, ZTF nights within 15 days
    pre_v = vis[inwin(vis.yr, PRE)].m.mean()
    V = vis.assign(dG=1e3 * (vis.m - pre_v), mjd=vis.t + 2455197.5 - 2400000.5)
    cmp_ = {}
    rng2 = np.random.default_rng(3)
    for band in "rg":
        N = nights[band].reset_index()
        N["v"] = 1e3 * (N.v - N.v.median())
        rows = []
        for _, rr in V[(V.yr > 2018.15) & (V.yr < 2020.1)].iterrows():
            m = (N.mjd - rr.mjd).abs() <= 15
            if m.sum() >= 2:
                rows.append(dict(yr=rr.yr, dG=rr.dG, z=N.v[m].mean()))
        M = pd.DataFrame(rows)
        p = np.polyfit(M.z, M.dG, 1)
        bs = []
        for _ in range(4000):
            i = rng2.integers(0, len(M), len(M))
            xx = M.iloc[i]
            if xx.z.std() > 0:
                bs.append(np.polyfit(xx.z, xx.dG, 1))
        bs = np.array(bs)
        res = M.dG - np.polyval(p, M.z)
        cmp_[band] = dict(M=M, p=p, bs=bs)
        out[band]["gaia_vs_ztf"] = q(r(p[0], 2), "Slope of Gaia G offset (mmag, from the visit means) against the ZTF nightly offset averaged over +-15 days of each visit (mmag, relative to the ZTF median); 1 = same amplitude",
                                     slope_16_84=[r(float(np.percentile(bs[:, 0], 16)), 2), r(float(np.percentile(bs[:, 0], 84)), 2)], offset_mmag=r(p[1], 1),
                                     correlation=r(float(np.corrcoef(M.z, M.dG)[0, 1]), 2), residual_rms_mmag=r(float(res.std()), 1), n_visits=int(len(M)))
    # ---- recovery: half-year means of the ZTF r nightly offsets on Gaia's scale
    N = nights["r"].copy()
    N["z"] = 1e3 * (N.v - N.v.median())
    p, bs = cmp_["r"]["p"], cmp_["r"]["bs"]
    rows = []
    for h0 in np.arange(2018.5, 2026.0, 0.5):
        x = N.z[(N.yr >= h0) & (N.yr < h0 + 0.5)]
        if len(x) < 5:
            continue
        mean, sem = float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))
        pred = np.polyval(p, mean)
        sd_fit = float(np.std(bs[:, 0] * mean + bs[:, 1]))
        rows.append(dict(start=float(h0), nights=int(len(x)), ztf_r_mmag=r(mean, 1), on_gaia_scale_mmag=r(pred, 1), err_mmag=r(float(np.hypot(sd_fit, p[0] * sem)), 1)))
    late = N.z[(N.yr >= 2022.0) & (N.yr < 2026.0)]
    pred_late = float(np.polyval(p, late.mean()))
    sd_late = float(np.hypot(np.std(bs[:, 0] * late.mean() + bs[:, 1]), p[0] * late.std(ddof=1) / np.sqrt(len(late))))
    out["recovery"] = {"half_years": rows,
                       "mean_2022_to_2025": q(r(pred_late, 1), "Mean of the ZTF r nightly offsets 2022.0-2026.0, mapped to Gaia's scale with the fit above; mmag, positive = fainter than the Gaia 2015.55-2017.95 level",
                                              err=r(sd_late, 1), n_nights=int(len(late)))}
    return out


def population_section():
    P = pd.read_csv("ztf_hot_population.csv")
    me = P[P.source_id == TID].set_index("band").dm
    H = P[P.source_id != TID]
    rng = np.random.default_rng(5)
    o = {"definition": q(None, "ZTF light curves of white dwarfs with ZTF g-r < -0.3 and G < 17.5 in other fields: the same step (nightly means 2018.55-2018.90 minus 2018.20-2018.45, colour term applied), at least 3 nights in each window")}
    for b in "gr":
        x = 1e3 * H[H.band == b].dm.to_numpy()
        med = float(np.median(x))
        bse = float(np.std([np.median(rng.choice(x, len(x))) for _ in range(2000)]))
        o[b] = q(int(len(x)), "Number of light curves; median step in value 'median_mmag'", median_mmag=r(med, 1), median_err_mmag=r(bse, 1),
                 robust_sd_mmag=r(float(1.4826 * np.median(np.abs(x - med))), 1), n_at_least_star=int((x >= 1e3 * me[b]).sum()), star_step_mmag=mm(me[b]),
                 n_stars=int(H[H.band == b].source_id.nunique()))
    return o


# ===================================================================================================== ASAS-SN
# Reads ONLY asassn_nightly_offsets.csv (built by asassn_photometry.py). One row = one camera-night; dm columns are the nightly mean of
# -2.5 log10(f_star / sum f_refs), the target against the 8 comparison stars and each comparison star against the other 7.
# Only changes within one camera are meaningful (cameras differ by 0.04-0.08 mag on this very blue star). Positive = fainter.
AS_PRE, AS_POST = (58027, 58312), (58316, 58484)    # MJD: 2017-10-01 to 2018-07-12 inclusive, 2018-07-17 to 2018-12-31 inclusive (upper edges exclusive)
AS_STEP = (58200, 58450)                            # MJD range of the one-step date scan


def asassn_section():
    T = pd.read_csv("asassn_nightly_offsets.csv")
    cols = [c for c in T.columns if c.startswith("dm_")]          # target first, then the 8 comparison stars
    assert cols[0].startswith("dm_target_") and len(cols) == 9
    mjd_date_s = lambda m: str(pd.Timestamp("1858-11-17") + pd.Timedelta(days=float(m)))[:10]
    rng = np.random.default_rng(20261210)

    def win(cam, w):
        return T[(T.camera == cam) & (T.mjd >= w[0]) & (T.mjd < w[1])]

    def change(cam, a, b, nboot=4000):
        """level(b) - level(a) of each of the 9 columns; level = unweighted mean of nightly means; error = bootstrap over nights of both windows"""
        A, B = win(cam, a)[cols].to_numpy(), win(cam, b)[cols].to_numpy()
        d = B.mean(0) - A.mean(0)
        bs = np.array([B[rng.integers(0, len(B), len(B))].mean(0) - A[rng.integers(0, len(A), len(A))].mean(0) for _ in range(nboot)])
        return d, bs.std(0), len(A), len(B)

    o = {"windows": q(None, "Windows are MJD ranges, lower edge included: before = 58027-58312 (2017-10-01 to 2018-07-12), after = 58316-58484 (2018-07-17 to 2018-12-31). "
                            "Nights = exposures of one camera with gaps of 0.3 d or less. Window level = unweighted mean of nightly means.",
                     before_mjd=list(AS_PRE), after_mjd=list(AS_POST))}
    cmp_g = None
    for cam, key, band in (("br", "g_camera_br", "g"), ("bb", "V_camera_bb", "V")):
        d, e, na, nb = change(cam, AS_PRE, AS_POST)
        o[key] = q(r(d[0]), f"Camera {cam} ({band}): level of the star against the sum of the 8 comparison stars in 2018-07-17..2018-12-31 minus the level in 2017-10-01..2018-07-12, "
                           "mag, positive = fainter; error = bootstrap over nights (4000 resamples, fixed seed), both windows resampled",
                   err=r(e[0]), n_nights_before=na, n_nights_after=nb, n_exposures_before=int(win(cam, AS_PRE).n_exp.sum()), n_exposures_after=int(win(cam, AS_POST).n_exp.sum()))
        o[key + "_comparison_stars"] = q(r(float(np.abs(d[1:]).max())), f"Camera {cam}: largest absolute change of any of the 8 comparison stars between the same two windows "
                                         "(each comparison star against the other 7, same estimator), mag",
                                         changes=[r(x) for x in d[1:]], errs=[r(x) for x in e[1:]], rms=r(float(np.sqrt(np.mean(d[1:] ** 2)))))
    # one-step date scan on the br and bb nights, as in the judge's step profile: per-camera constant + a step at t0 (the same for both cameras), weights from
    # a per-camera night scatter a / n_exp estimated from the residuals of the best fit (two passes), t0 on a daily grid
    S = T[T.camera.isin(["br", "bb"]) & (T.mjd >= AS_STEP[0]) & (T.mjd < AS_STEP[1])]
    y = S[cols[0]].to_numpy()
    cam1 = [(S.camera == c).to_numpy().astype(float) for c in ("br", "bb")]
    t0s = np.arange(AS_STEP[0] + 20, AS_STEP[1] - 20 + 1, 1.0)

    def fit(t0, sig):
        A = np.c_[cam1[0], cam1[1], (S.mjd.to_numpy() >= t0).astype(float)]
        w = 1 / sig
        coef = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)[0]
        return float((((y - A @ coef) * w) ** 2).sum()), float(coef[-1]), A @ coef

    sig = np.ones(len(S))
    n_exp = S.n_exp.to_numpy()
    for _ in range(2):
        chi = [fit(t, sig)[0] for t in t0s]
        res = y - fit(t0s[int(np.argmin(chi))], sig)[2]
        for c in cam1:
            m = c == 1
            sig[m] = np.sqrt(np.mean(res[m] ** 2 * n_exp[m]) / n_exp[m])
    chi = np.array([fit(t, sig)[0] for t in t0s])
    ib = int(np.argmin(chi))
    prof = chi - chi[ib]
    ok = t0s[prof <= 4]
    o["step_date"] = q(mjd_date_s(t0s[ib]), "One-step fit to the star's nightly values of cameras br and bb (MJD 58200-58450; separate constant per camera, common step at date t0, "
                       "daily grid; weights from the per-camera night scatter scaled by 1/n_exp); value = best t0; range_2sigma = dates with chi2 within 4 of the minimum",
                       err=None, best_mjd=float(t0s[ib]), step_mag=r(fit(t0s[ib], sig)[1]), range_2sigma=[mjd_date_s(ok.min()), mjd_date_s(ok.max())],
                       range_2sigma_mjd=[float(ok.min()), float(ok.max())], dchi2_no_step=r(float((((y - np.c_[cam1[0], cam1[1]] @ np.linalg.lstsq(np.c_[cam1[0], cam1[1]] / sig[:, None], y / sig, rcond=None)[0]) / sig) ** 2).sum() - chi[ib]), 1),
                       n_nights=len(S))
    o["_step_profile"] = {"t0_mjd": t0s.tolist(), "dchi2": [r(x, 4) for x in prof]}
    # half-year levels in camera br against the br level of 2017-10-01..2018-07-12, to the end of 2021 (br is not used later: from late 2022 it reads the star
    # 0.02-0.05 mag brighter than ZTF g, probably a camera effect)
    R = win("br", AS_PRE)[cols].mean()
    B = T[T.camera == "br"].copy()
    B["half"] = np.floor((2000.0 + (B.mjd - 51544.5) / 365.25) * 2) / 2
    lev = {}
    for h, g in B.groupby("half"):
        if h < 2017.5 or h >= 2022.0:
            continue
        d = g[cols].mean() - R
        se = float(g[cols[0]].std(ddof=1) / np.sqrt(len(g))) if len(g) > 1 else None
        lev[f"{h:.1f}"] = q(r(float(d.iloc[0])), "Camera br: star's level in the half-year starting at the key (decimal year) minus its br level 2017-10-01..2018-07-12, mag, positive = fainter; "
                            "err = standard error of the nightly means in the half-year (the pre-drop level's own error is not included)",
                            err=r(se), n_nights=len(g), comparison_rms=r(float(np.sqrt(np.mean(d.iloc[1:].to_numpy() ** 2)))))
    o["half_year_levels_br"] = lev
    return o


def asassn_late_section():
    """Why ASAS-SN levels after 2021 are not used (entry, 'Left out'). Reads asassn_nightly_offsets.csv and, for camera br against ZTF g,
    ztf_target_exposures.csv. Offsets in mag, positive = fainter."""
    T = pd.read_csv("asassn_nightly_offsets.csv")
    cols = [c for c in T.columns if c.startswith("dm_")]
    T["yr"] = 2000.0 + (T.mjd - 51544.5) / 365.25
    T["half"] = np.floor(T.yr * 2) / 2
    o, rows = {}, []
    for cam, halves in (("bB", np.arange(2018.5, 2022.5, 0.5)), ("cB", np.arange(2023.0, 2027.0, 0.5))):
        for h in halves:
            a, b = T[(T.camera == "br") & (T.half == h)], T[(T.camera == cam) & (T.half == h)]
            if len(a) >= 5 and len(b) >= 5:
                d = (b[cols].mean() - a[cols].mean()).to_numpy()
                rows.append(dict(camera=cam, half=float(h), star=r(d[0]), comp_median=r(float(np.median(d[1:])))))
    st = [abs(x["star"]) for x in rows]
    o["camera_offsets"] = q([min(st), max(st)], "Range of |star level in camera bB or cB minus star level in camera br| in the same half-year (half-years with at least 5 nights "
                            "in both), mag; comp_median_max_abs = largest |median over the 8 comparison stars of the same offset|",
                            comp_median_max_abs=max(abs(x["comp_median"]) for x in rows), rows=rows)
    e = pd.read_csv("ztf_target_exposures.csv")
    e = e[e.band == "g"].reset_index(drop=True)
    n = nightly(e, "dT", True, amfit(e)[0])
    zg = n.v.groupby(np.floor(n.yr * 2) / 2).mean() - n.v[inwin(n.yr, ZA)].mean()
    B = T[T.camera == "br"]
    bg = B[cols[0]].groupby(B.half).mean() - B[(B.mjd >= AS_PRE[0]) & (B.mjd < AS_PRE[1])][cols[0]].mean()
    dd = (bg - zg).dropna()
    late = dd[dd.index >= 2022.5]
    o["br_minus_ztf_g"] = q(None, "Half-years: camera br level of the star minus its 2017-10-01..2018-07-12 level, minus the ZTF g level (nightly offsets with the airmass "
                            "correction of section ztf, minus their 2018.20-2018.45 mean); negative = br reads the star brighter than ZTF g",
                            before_2022_max_abs=r(float(dd[dd.index < 2022.0].abs().max())), from_2022h2_range=[r(float(late.min())), r(float(late.max()))],
                            half_years={f"{k:.1f}": r(float(v)) for k, v in dd.items()})
    T["Y"] = np.floor(T.yr).astype(int)
    T["doy"] = (T.yr - T.Y) * 365.25
    late26 = {}
    for cam in ("br", "cB"):
        S = T[(T.camera == cam) & (T.Y == 2026)]
        a, b = S[S.doy < 270], S[(S.doy >= 270) & (S.doy < 330)]
        d = (b[cols].mean() - a[cols].mean()).to_numpy()
        late26[cam] = q(r(d[0]), f"Camera {cam}, 2026: days 270-330 of the year minus days 0-270 (found after looking at the data; not counted), mag; "
                        "err = standard errors of the nightly means in quadrature", err=r(float(np.hypot(a[cols[0]].std() / np.sqrt(len(a)), b[cols[0]].std() / np.sqrt(len(b))))),
                        comp_max_abs=r(float(np.abs(d[1:]).max())), nights=[int(len(a)), int(len(b))], after_first_last=[mjd_date(b.mjd.min()), mjd_date(b.mjd.max())])
    o["late_2026"] = late26
    return o


if __name__ == "__main__":
    gaia, vis, mg = gaia_section()
    out = {"_note": "Offsets in magnitudes or millimagnitudes as labelled; positive = fainter. See the module docstring.",
           "gaia_dr4": gaia, "gaia_controls": controls_section(), "ztf": ztf_section(vis, mg), "ztf_hot_population": population_section(),
           "asassn": asassn_section()}
    out["asassn"]["after_2021"] = asassn_late_section()
    json.dump(out, open("numbers.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    g = gaia
    print("Gaia DR4:", g["n_transits"], "transits,", g["n_transits_usable_G"], "usable,", g["n_visits"], "visits,", g["first_transit"], "to", g["last_transit"])
    pl = g["pre_level"]
    print(f"  pre level G {pl['value']}  visit scatter {pl['visit_scatter_mmag']} mmag ({pl['n_visits']} visits), transit scatter {pl['transit_scatter_mmag']} ({pl['n_transits']})")
    for k in WIN:
        a, b = g[f"G_{k}_minus_pre"]["transit"], g[f"G_{k}_minus_pre"]["visit"]
        print(f"  window {k}: transits {a['value']:+.1f} +/- {a['err']:.1f} (n {a['n_transits']})   visits {b['value']:+.1f} +/- {b['err']:.1f} (n {b['n_visits']})")
    for k in ("G_B_minus_A", "BP_B_minus_A", "RP_B_minus_A"):
        print(f"  {k}: transits {g[k]['transit']['value']:+.1f} +/- {g[k]['transit']['err']:.1f}   visits {g[k]['visit']['value']:+.1f} +/- {g[k]['visit']['err']:.1f}")
    print("  comparison stars redder than the star by", out["ztf"]["comparison_redder_than_star"]["value"])
    print("  BP/RP ratio", g["BP_RP_ratio"]["value"], "+/-", g["BP_RP_ratio"]["err"], "| by field of view", {k: v["value"] for k, v in g["G_B_minus_A_by_fov"].items()})
    print("  every B visit fainter than every A visit:", g["every_B_visit_fainter_than_every_A_visit"])
    print("  visits around the drop:", g["visits_around_drop"])
    print("  visits before the baseline:", g["visits_before_baseline"])
    print("Controls:", json.dumps(out["gaia_controls"], default=str)[:1800])
    for b in "gr":
        z = out["ztf"][b]
        print(f"ZTF {b}: {z['n_exposures']} exposures, {z['n_comparison_stars']} comparison stars (g-r {z['comparison_g_minus_r_range']['value']}, star {z['target_g_minus_r']['value']}); airmass slope {z['airmass_slope_mmag']['value']} +/- {z['airmass_slope_mmag']['err']} (comparison-colour prediction {z['airmass_slope_predicted_from_comparison_colour_mmag']['value']})")
        for lab in ("differential", "differential_airmass_corrected", "target_only"):
            s = z[f"step_{lab}"]
            print(f"   {lab}: {s['value']:+.1f} +/- {s['err']:.1f} mmag (nights {s['n_nights_A']}, {s['n_nights_B']})")
        for lab in ("no_airmass", "airmass_corrected"):
            c = z[f"comparison_steps_{lab}"]
            print(f"   comparison stars {lab}: n {c['value']}, sd {c['sd_mmag']}, as large as star {c['n_as_large_as_star']}, max |step| {c['max_abs_mmag']}")
        print("   Gaia vs ZTF:", z["gaia_vs_ztf"])
    print("ZTF r drop date:", out["ztf"]["r"]["drop_date"])
    print("Recovery:", json.dumps(out["ztf"]["recovery"], default=str))
    print("Hot population:", json.dumps(out["ztf_hot_population"], default=str))
    a = out["asassn"]
    print("ASAS-SN (asassn_nightly_offsets.csv only; positive = fainter; changes within one camera only):")
    for k, lab in (("g_camera_br", "g, camera br"), ("V_camera_bb", "V, camera bb")):
        v = a[k]
        print(f"  {lab}: after minus before {v['value']:+.3f} +/- {v['err']:.3f} mag (nights {v['n_nights_before']} before, {v['n_nights_after']} after)")
        c = a[k + "_comparison_stars"]
        print(f"    comparison stars, largest |change| {c['value']:.3f} mag; changes {c['changes']}")
    sd = a["step_date"]
    print(f"  one-step date: best {sd['value']} (MJD {sd['best_mjd']:.0f}), 2-sigma {sd['range_2sigma'][0]} to {sd['range_2sigma'][1]}, step {sd['step_mag']:+.3f} mag, dchi2 vs no step {sd['dchi2_no_step']}")
    print("  camera br, half-year level minus pre-drop level:", {k: f"{v['value']:+.3f}" + (f" +/- {v['err']:.3f}" if k == "2021.5" else "") for k, v in a["half_year_levels_br"].items()})
    L = a["after_2021"]
    print(f"  after 2021 (not used): star, camera bB or cB minus br, same half-year: |offset| {L['camera_offsets']['value'][0]:.3f} to {L['camera_offsets']['value'][1]:.3f} mag; "
          f"median comparison star at most {L['camera_offsets']['comp_median_max_abs']:.3f}")
    bz = L["br_minus_ztf_g"]
    print(f"    camera br minus ZTF g, half-years: before 2022 within +/-{bz['before_2022_max_abs']:.3f}; from 2022.5 {bz['from_2022h2_range'][0]:+.3f} to {bz['from_2022h2_range'][1]:+.3f} mag")
    for cam, v in L["late_2026"].items():
        print(f"    2026 days 270-330 minus 0-270 (post hoc), camera {cam}: {v['value']:+.3f} +/- {v['err']:.3f} mag (nights {v['nights']}, after {v['after_first_last'][0]} to {v['after_first_last'][1]}; comparison stars max {v['comp_max_abs']:.3f})")
    print("wrote numbers.json")
