"""Every number the entry for WD 0618+134 quotes.  Reads ONLY the CSV files in this folder; prints them and writes numbers.json.

Usage:  uv run --with numpy --with pandas python quoted_numbers.py        (no network)
Sign convention: magnitudes, POSITIVE = FAINTER, so the brightening is negative.  Year = 2000.0 + (mjd - 51544.5)/365.25.
Windows.  BASE = 2018.0-2022.0 (ASAS-SN) and 2018.0-2022.48 (ZTF, which starts in 2018.2).  EVENT = 2022.48-2023.48.  The event window was fixed
before the ZTF and comparison-star tests were run, but it came out of a screen of 301 stars, so the ASAS-SN result alone carries a look-elsewhere
penalty.  The calendar windows in section "fine structure" (August 2022, September 2023, ...) were chosen after looking at the nightly values.
Errors are 1 sigma.  Bootstrap errors use fixed seeds.
"""
import json
import os

import numpy as np
import pandas as pd

os.chdir(os.path.dirname(os.path.abspath(__file__)))
TARGET = "3332449083268903296"
CAMS = ["bC", "bG", "bk", "bo", "bs"]
BASE_A, BASE_Z, EVENT = (2018.0, 2022.0), (2018.0, 2022.48), (2022.48, 2023.48)
OUT = {}


def clean(x):
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return x


def put(key, value, definition, err=None, **extra):
    d = {"value": clean(value), "err": clean(err), "def": definition}
    d.update({k: clean(v) for k, v in extra.items()})
    OUT[key] = d
    e = "" if d["err"] is None else f" +/- {d['err']:.4f}" if isinstance(d["value"], float) else ""
    v = f"{d['value']:.4f}" if isinstance(d["value"], float) else str(d["value"])
    ex = "".join(f"  [{k}={clean(x)}]" for k, x in extra.items())
    print(f"{key} = {v}{e}{ex}\n      {definition}")


def date(mjd):
    return pd.to_datetime(float(mjd) + 2400000.5 - 2440587.5, unit="D").strftime("%Y-%m-%d")


def boot_diff(e, b, seed, n):
    rng = np.random.default_rng(seed)
    return float(np.std([np.median(rng.choice(e, len(e))) - np.median(rng.choice(b, len(b))) for _ in range(n)]))


# ================================================================== neighbours (Gaia DR4 cone, 40 arcsec)
def neighbours():
    n = pd.read_csv("neighbours.csv", dtype={"source_id": str})
    o = n[n.source_id != TARGET].sort_values("sep_arcsec")
    put("nb_count", len(o), "Gaia DR4 sources within 40 arcsec other than the star (neighbours.csv)")
    put("nb_nearest_sep", o.sep_arcsec.iloc[0], "Separation of the nearest other Gaia source, arcsec", G=o.phot_g_mean_mag.iloc[0])
    b = o.sort_values("phot_g_mean_mag").iloc[0]
    put("nb_brightest_G", b.phot_g_mean_mag, "G of the brightest other source within 40 arcsec", sep_arcsec=b.sep_arcsec)
    w = o[o.sep_arcsec < 30].sort_values("phot_g_mean_mag").iloc[0]
    put("nb_brightest_within_30", w.phot_g_mean_mag, "G of the brightest other source within 30 arcsec", sep_arcsec=w.sep_arcsec, source_id=w.source_id)
    put("nb_brightest_within_30_flux_ratio", 10 ** (-0.4 * (w.phot_g_mean_mag - n[n.source_id == TARGET].phot_g_mean_mag.iloc[0])), "Gaia G flux of that source divided by the star's G flux", mag_fainter=w.phot_g_mean_mag - n[n.source_id == TARGET].phot_g_mean_mag.iloc[0], bp_rp=w.bp_rp)
    put("nb_within_20_brighter_than_19", int(((o.sep_arcsec < 20) & (o.phot_g_mean_mag < 19)).sum()), "Other sources within 20 arcsec brighter than G 19")
    s = n[n.source_id == TARGET].iloc[0]
    put("star_G", s.phot_g_mean_mag, "Gaia DR4 mean G of the star", bp_rp=s.bp_rp, parallax_mas=s.parallax)
    put("star_gaia_dr4_phot_variable_flag", s.phot_variable_flag, "phot_variable_flag of the star in Gaia DR4 (a classifier label; no period or amplitude is given by it)", ruwe=s.ruwe)
    put("star_distance_pc", 1000.0 / s.parallax, "1000 / parallax (mas), parsec")


# ================================================================== Gaia DR4 epoch photometry
def gaia():
    d = pd.read_csv("gaia_dr4_epoch.csv", dtype={"source_id": str, "transit_id": str})
    u = d[d.g_ok == 1]
    put("gaia_n_transits", len(d), "Gaia DR4 G transits of the star (time column = BJD_TCB - 2455197.5, so MJD = time + 55197.0)", usable=len(u), first_date=date(d.time_tcb_d.min() + 55197.0), last_date=date(d.time_tcb_d.max() + 55197.0))
    put("gaia_mean_G", u.g_mag.mean(), "Mean G of the usable transits", err=u.g_mag.std(ddof=1) / np.sqrt(len(u)), transit_scatter_mmag=1e3 * u.g_mag.std(ddof=1))
    edges = np.arange(u.year.min(), u.year.max() + 0.33, 120 / 365.25)
    u = u.assign(bin=np.digitize(u.year, edges))
    B = u.groupby("bin").agg(m=("g_mag", "mean"), n=("g_mag", "size")).query("n >= 3")
    dev = B.m - u.g_mag.mean()
    put("gaia_120d_bins", len(B), "120-day bins with at least 3 usable transits", max_abs_dev=dev.abs().max(), lo=dev.min(), hi=dev.max())


# ================================================================== ASAS-SN
def asassn():
    a = pd.read_csv("asassn_nightly.csv", dtype={"camera": str, "band": str})
    g = a[a.band == "g"].copy()
    c = pd.read_csv("asassn_blue_controls.csv", dtype={"gaia_id": str, "camera": str})
    s_ = pd.read_csv("screened_targets.csv", dtype={"gid": str})
    put("screen_n", s_.gid.nunique(), "Number of hot white dwarfs whose ASAS-SN light curves were screened for changes after January 2020 (screened_targets.csv, the target list used by build_tables.py)")
    put("as_control_stars", int(c[c.is_target == 0].gaia_id.nunique()), "Other screened hot white dwarfs that have a shift on at least one of the five cameras (asassn_blue_controls.csv)")
    put("as_cameras", ",".join(CAMS), "ASAS-SN g cameras that cover the star in the event season (five units)")
    t = c[c.is_target == 1].set_index("camera")
    for cam in CAMS:
        r = t.loc[cam]
        put(f"as_shift_{cam}", r["shift"], f"Camera {cam}: median of nightly median g magnitudes in 2022.48-2023.48 minus the same in 2018.0-2022.0; bootstrap error (500 draws)",
            err=r.err, n_base=r.n_nights_base, n_event=r.n_nights_event)
    put("as_shift_range", t["shift"].max(), "Smallest-magnitude camera shift (least negative), mag", most_negative=t["shift"].min())
    put("as_pct_range", 100 * (10 ** (-0.4 * t["shift"].max()) - 1), "The same camera shifts as a brightening in flux, percent = 100*(10^(-0.4*shift)-1): smallest", largest=100 * (10 ** (-0.4 * t["shift"].min()) - 1))
    # blue-star null on the same camera
    for cam in CAMS:
        o = c[(c.camera == cam) & (c.is_target == 0) & (c.n_nights_event >= 8)]
        st = t.loc[cam, "shift"]
        med = o["shift"].median()
        mad = 1.4826 * np.median(np.abs(o["shift"] - med))
        dra = np.abs(((o.ra - 95.2 + 180) % 360) - 180)
        near = o[dra < 30]
        put(f"as_null_{cam}", med, f"Camera {cam}: median shift of the other hot white dwarfs on that camera (at least 8 event nights)", n=len(o), robust_sd=mad,
            n_as_bright_as_star=int((o["shift"] <= st).sum()), near_ra_n=len(near), near_ra_median=near["shift"].median())
        put(f"as_rel_{cam}", st - med, f"Camera {cam}: the star's shift minus the median shift of the other hot white dwarfs", err=t.loc[cam, "err"])
    rel = [OUT[f"as_rel_{c_}"]["value"] for c_ in CAMS]
    put("as_rel_range", max(rel), "Least negative of the five shifts relative to the null", most_negative=min(rel))
    ctrl = c[c.gaia_id == "3348071631670500736"].set_index("camera")["shift"]
    put("as_neighbour_ctrl_max_abs", ctrl.abs().max(), "Hot white dwarf Gaia DR4 3348071631670500736, 7.3 deg away, G 13.0, on the same cameras: largest absolute shift", n_cameras=len(ctrl))
    # flux-weighted nightly means (asassn_nightly.csv): same windows, median of nightly means
    base = g[(g.year >= BASE_A[0]) & (g.year < BASE_A[1])].groupby("camera").mag.median()
    g["dm"] = g.mag - g.camera.map(base)
    fw = {}
    for cam in CAMS:
        x = g[g.camera == cam]
        e, b = x[(x.year >= EVENT[0]) & (x.year < EVENT[1])], x[(x.year >= BASE_A[0]) & (x.year < BASE_A[1])]
        fw[cam] = e.mag.median() - b.mag.median()
    put("as_fw_shift_min", min(fw.values()), "Same shift from the flux-weighted nightly means in asassn_nightly.csv: most negative of the five cameras",
        least_negative=max(fw.values()), **{f"cam_{k}": v for k, v in fw.items()})
    # other seasons
    rows = []
    for cam in CAMS:
        x = g[g.camera == cam]
        for y0 in range(2018, 2026):
            s = x[(x.year >= y0 + 0.48) & (x.year < y0 + 1.48)]
            if len(s) >= 8 and not (y0 == 2022):
                rows.append((cam, y0, s.dm.median(), len(s)))
    R = pd.DataFrame(rows, columns=["cam", "y0", "shift", "n"])
    put("as_other_seasons_max_abs", R["shift"].abs().max(), "Largest absolute season shift (median of nightly means against 2018.0-2022.0) of any camera in any other season 2018.48-2026.48 (at least 8 nights)",
        n_cells=len(R), cam=R.loc[R["shift"].abs().idxmax(), "cam"], season=f"{int(R.loc[R['shift'].abs().idxmax(), 'y0'])}-{int(R.loc[R['shift'].abs().idxmax(), 'y0']) + 1}")
    rest = R[~((R.cam == R.loc[R["shift"].abs().idxmax(), "cam"]) & (R.y0 == R.loc[R["shift"].abs().idxmax(), "y0"]))]
    put("as_other_seasons_over_0p02", int((R["shift"].abs() > 0.02).sum()), "Number of those camera-seasons with an absolute shift above 0.02", cells=[f"{r.cam} {int(r.y0)}-{int(r.y0)+1}: {r.shift:+.3f}" for r in R[R["shift"].abs() > 0.02].itertuples()])
    put("as_other_seasons_second_abs", rest["shift"].abs().max(), "Largest absolute season shift once that cell is left out")
    put("as_last_night", date(g.night_mjd.max()), "Last ASAS-SN g night in asassn_nightly.csv")
    # V camera
    v = a[a.band == "V"]
    put("as_V_last_year", v.year.max(), "Last year of the ASAS-SN V data (camera bc); V is not used for the event")


# ================================================================== ZTF
def ztf():
    z = pd.read_csv("ztf_nightly.csv")
    cn = pd.read_csv("ztf_comparison_null.csv", dtype={"oid": str})
    for band in ("g", "r"):
        x = z[z.band == band]
        b, e = x[(x.year >= BASE_Z[0]) & (x.year < BASE_Z[1])], x[(x.year >= EVENT[0]) & (x.year < EVENT[1])]
        S = e.dmag.median() - b.dmag.median()
        put(f"ztf_{band}_shift", S, f"ZTF {band}: median nightly (star minus comparison ensemble) in 2022.48-2023.48 minus the same in 2018.0-2022.48; bootstrap error (1000 draws)",
            err=boot_diff(e.dmag.values, b.dmag.values, 2, 1000), n_base=len(b), n_event=len(e))
        put(f"ztf_{band}_raw_shift", e.mag_raw.median() - b.mag_raw.median(), f"ZTF {band}: the same shift in the star's own magnitudes, no comparison stars")
        put(f"ztf_{band}_ens_shift", e.ens.median() - b.ens.median(), f"ZTF {band}: the same shift of the comparison ensemble itself")
        # airmass
        bl, el = b[b.airmass < 1.5], e[e.airmass < 1.5]
        put(f"ztf_{band}_shift_airmass_lt15", el.dmag.median() - bl.dmag.median(), f"ZTF {band}: shift using only nights with airmass below 1.5", n_base=len(bl), n_event=len(el))
        # comparison null
        c = cn[cn.band == band]
        S_ = c["shift"].values
        put(f"ztf_{band}_null_n", len(c), f"ZTF {band}: comparison stars (same field 512, CCD 9, quadrant 2, within 1 mag of the star) measured as if each were the target",
            sd=S_.std(ddof=1), min=S_.min(), max=S_.max(), max_abs=np.abs(S_).max(), n_at_least_as_large_as_star=int((np.abs(S_) >= abs(S)).sum()),
            n_brightened_by_0p027_or_more=int((S_ <= -0.027).sum()), n_abs_over_0p027=int((np.abs(S_) > 0.027).sum()))
        # other seasons
        x = x.assign(season=np.floor(x.year - 0.48).astype(int))
        med0 = b.dmag.median()
        ss = x.groupby("season").dmag.agg(["median", "size"])
        oth = ss[(ss.index != 2022) & (ss["size"] >= 14) & (ss.index >= 2018)]
        put(f"ztf_{band}_other_seasons", (oth["median"] - med0).abs().max(), f"ZTF {band}: largest absolute season shift in the seasons 2018-19 to 2025-26 other than the event (at least 14 nights; season = year.48 to year+1.48; 2025-26 ends with the data on 2025-10-20)",
            n_seasons=len(oth), lo=(oth["median"] - med0).min(), hi=(oth["median"] - med0).max())
        pre = ss[ss.index == 2017]
        put(f"ztf_{band}_march2018", float(pre["median"].iloc[0] - med0) if len(pre) else None, f"ZTF {band}: median offset of the nights before 2018.48 (March-April 2018)", n=int(pre["size"].iloc[0]) if len(pre) else 0)
    put("ztf_last_night", date(z.night_mjd.max()), "Last ZTF night in ztf_nightly.csv")
    pg, pr = (100 * (10 ** (-0.4 * OUT[f"ztf_{b_}_shift"]["value"]) - 1) for b_ in ("g", "r"))
    put("ztf_pct_g", pg, "ZTF g shift as a brightening in flux, percent = 100*(10^(-0.4*shift)-1)", r=pr)
    # airmass dependence of g in the baseline
    x = z[(z.band == "g") & (z.year >= BASE_Z[0]) & (z.year < BASE_Z[1])]
    m0 = x[x.airmass < 1.5].dmag.median()
    put("ztf_g_base_air_1p6_2p0", x[(x.airmass >= 1.6) & (x.airmass < 2.0)].dmag.median() - m0, "ZTF g baseline: median offset of nights at airmass 1.6-2.0 from nights below 1.5", n=int(((x.airmass >= 1.6) & (x.airmass < 2.0)).sum()))
    put("ztf_g_base_air_gt2", x[x.airmass >= 2.0].dmag.median() - m0, "ZTF g baseline: median offset of nights at airmass 2.0 or more from nights below 1.5", n=int((x.airmass >= 2.0).sum()))
    # r minus g
    S_g, S_r = OUT["ztf_g_shift"], OUT["ztf_r_shift"]
    put("ztf_r_minus_g", S_r["value"] - S_g["value"], "ZTF r shift minus g shift (ZTF only; not interpreted in the entry)", err=float(np.hypot(S_g["err"], S_r["err"])))


# ================================================================== fine structure (windows chosen after looking)
WIN = {"apr_may22": ("2022-04-19", "2022-05-02"), "aug22": ("2022-08-01", "2022-08-31"), "winter": ("2022-09-01", "2023-04-17"),
       "aug23": ("2023-08-01", "2023-09-08"), "sep23": ("2023-09-09", "2023-09-25"), "oct23": ("2023-10-01", "2023-10-31"), "nov23": ("2023-11-03", "2023-12-31")}


def fine():
    a = pd.read_csv("asassn_nightly.csv", dtype={"camera": str, "band": str})
    a = a[a.band == "g"].copy()
    base = a[(a.year >= BASE_A[0]) & (a.year < BASE_A[1])].groupby("camera").mag.median()
    a["dm"] = a.mag - a.camera.map(base)
    a["date"] = [date(m) for m in a.night_mjd]
    z = pd.read_csv("ztf_nightly.csv")
    zb = z[(z.year >= BASE_Z[0]) & (z.year < BASE_Z[1])].groupby("band").dmag.median()
    z["dm"] = z.dmag - z.band.map(zb)
    z["date"] = [date(m) for m in z.night_mjd]
    sd_b = {k: x.dmag.std(ddof=1) / np.sqrt(len(x)) for k, x in z[(z.year >= BASE_Z[0]) & (z.year < BASE_Z[1])].groupby("band")}
    for k, (s, e) in WIN.items():
        xa = a[(a.date >= s) & (a.date <= e)].dm
        put(f"win_{k}_asassn", xa.mean() if len(xa) else None, f"WINDOW {s} to {e} (chosen after looking): ASAS-SN g, mean over all camera-nights of the nightly offset from each camera's own 2018-2022 median; error = standard error of those values",
            err=xa.std(ddof=1) / np.sqrt(len(xa)) if len(xa) > 1 else None, n_camera_nights=len(xa))
        for bd in ("g", "r"):
            y = z[(z.band == bd) & (z.date >= s) & (z.date <= e)].dm
            put(f"win_{k}_ztf_{bd}", y.mean() if len(y) else None, f"WINDOW {s} to {e} (chosen after looking): ZTF {bd}, mean nightly offset of the star-minus-ensemble from its 2018-2022.48 median; error = standard error of the nights",
                err=np.hypot(y.std(ddof=1) / np.sqrt(len(y)), sd_b[bd]) if len(y) > 1 else None, n_nights=len(y))
    # dates
    za = z[(z.date >= "2022-04-01") & (z.date <= "2022-09-30")]
    zg_, zr_ = (za[(za.band == b_) & (za.date < "2022-07-01")] for b_ in ("g", "r"))
    put("ztf_last_night_before_gap_2022", za[za.date < "2022-07-01"].date.max(), "Last ZTF night in spring 2022, and the last night and offset in each band",
        g_date=zg_.date.iloc[-1], dm_g=zg_.dm.iloc[-1], r_date=zr_.date.iloc[-1], dm_r=zr_.dm.iloc[-1])
    put("ztf_first_night_after_gap_2022", za[za.date > "2022-07-01"].date.min(), "First ZTF night after the 2022 solar gap")
    aa = a[(a.date >= "2022-04-01") & (a.date <= "2022-10-31")]
    put("as_first_night_after_gap_2022", aa[aa.date > "2022-06-01"].date.min(), "First ASAS-SN g night after the 2022 solar gap")
    put("ztf_last_bright_night_2023", z[(z.date <= "2023-05-31") & (z.dm < -0.04)].date.max(), "Last ZTF night in spring 2023 with an offset below -0.04 (in either band)")
    put("as_last_bright_night_2023_spring", a[(a.date <= "2023-05-31") & (a.dm < -0.04)].date.max(), "Last ASAS-SN g camera-night in spring 2023 with an offset below -0.04")
    put("n_nights_ztf_event_season", int(len(z[(z.year >= EVENT[0]) & (z.year < EVENT[1])])), "ZTF nights (g plus r) in 2022.48-2023.48")


# ================================================================== ASAS-SN own-field comparison stars, and the G 17.5 neighbour in ZTF
NB_ID = "3332449078970941056"  # the G 17.5 neighbour 22.8 arcsec away
Q3 = {"apr_may22": "Q3 2022-04-19 to 2022-05-02", "aug22": "Q3 2022-08-01 to 2022-08-31", "winter": "Q3 2022-09-01 to 2023-04-17",
      "aug23": "Q3 2023-08-01 to 2023-09-08", "sep23": "Q3 2023-09-09 to 2023-09-25", "oct23": "Q3 2023-10-01 to 2023-10-31",
      "nov23": "Q3 2023-11-03 to 2023-12-31"}


def blend_factor(dm, r):
    """Factor by which a neighbour of flux ratio r (neighbour/star) must brighten to change the blend by dm mag, all its light in the aperture."""
    return 1 + (10 ** (-0.4 * dm) - 1) * (1 + r) / r


def ownfield():
    c = pd.read_csv("asassn_ownfield_comparison.csv").set_index("camera")
    w = pd.read_csv("asassn_ownfield_windows.csv")
    st = pd.read_csv("asassn_comparison_stars.csv", dtype={"source_id": str})
    put("of_n_comp", len(st), "Comparison stars of the star's own ASAS-SN field (asassn_comparison_stars.csv)", bp_rp_min=st.bp_rp.min(), bp_rp_max=st.bp_rp.max(),
        g_min=st.g.min(), g_max=st.g.max(), sep_deg_max=st.sep_deg.max())
    for cam in CAMS + ["combined"]:
        r = c.loc[cam]
        put(f"of_event_{cam}", r.event_minus_base, f"{cam}: ASAS-SN g, star against the comparison stars of its own field in the same exposures, 2022.48-2023.48 minus 2018.0-2022.0 (error = statistical error and comparison-star scatter in quadrature)",
            err=r.event_err, null_sd=r.event_null_sd, n_comps_as_large=int(r.event_comps_as_large_of_12), comp_max_abs=r.event_comp_max_abs,
            camera_nights=int(r.event_camera_nights), exposures=int(r.event_exposures), ensemble_shift=r.comp_ensemble_shift, no_comparison_shift=r.no_comparison_shift)
    put("of_comps_as_large_max", int(c.loc[CAMS + ["combined"], "event_comps_as_large_of_12"].max()), "Largest number of the 12 comparison stars, measured as if each were the target, that shift as much as the star (any camera or combined; 0 means none)")
    put("of_comp_max_combined", c.loc["combined", "event_comp_max_abs"], "Largest absolute event shift of any of the 12 comparison stars, cameras combined", per_camera_max=c.loc[CAMS, "event_comp_max_abs"].max())
    put("of_ensemble_shift_min", c.loc[CAMS, "comp_ensemble_shift"].min(), "The comparison ensemble's own level, event minus base, per camera: smallest", max=c.loc[CAMS, "comp_ensemble_shift"].max())
    put("of_after", c.loc["combined", "after_minus_base"], "2023.85 onwards minus 2018.0-2022.0, cameras combined, against the comparison stars", err=c.loc["combined", "after_err"])
    sea = w[w.window.str.startswith("season") & ~w.window.isin(["season 2022-23", "season 2026-27"])]
    cs = sea[(sea.camera != "combined") & (sea.n_nights >= 8)]
    cb = sea[sea.camera == "combined"]
    put("of_other_seasons_combined_max_abs", cb.value.abs().max(), "Largest absolute shift of any other combined season 2018-19 to 2025-26 against the comparison stars", n_seasons=len(cb), season=cb.loc[cb.value.abs().idxmax(), "window"])
    put("of_other_seasons_camera_max_abs", cs.value.abs().max(), "Largest absolute shift of any camera-season with at least 8 nights, other seasons 2018-19 to 2025-26", n_cells=len(cs),
        cell=f"{cs.loc[cs.value.abs().idxmax(), 'camera']} {cs.loc[cs.value.abs().idxmax(), 'window']}")
    am = w[(w.window == Q3["apr_may22"]) & (w.camera == "combined")].iloc[0]
    put("of_aprmay2022", am.value, "ASAS-SN nights of 2022-04-19 to 05-02 (window chosen after looking) minus 2018.0-2022.0, against the comparison stars, cameras combined", err=am.err_total, camera_nights=int(am.n_nights),
        cameras=",".join(w[(w.window == Q3["apr_may22"]) & (w.camera != "combined")].camera))
    for k, lab in Q3.items():
        r = w[(w.window == lab) & (w.camera == "combined")].iloc[0]
        put(f"of_win_{k}", r.value, f"WINDOW {lab[3:]} (chosen after looking): ASAS-SN g against the comparison stars, cameras combined, minus 2018.0-2022.0", err=r.err_total, n_camera_nights=int(r.n_nights))
    f = w[(w.window.isin([Q3[k] for k in Q3 if k != "apr_may22"])) & (w.camera == "combined")]
    put("of_fine_err_total_min", f.err_total.min(), "Smallest total error among the six fine-structure windows (combined)", max=f.err_total.max(), smallest_n_nights=int(f.n_nights.min()))
    put("of_fine_err_total_max_n", f.loc[f.err_total.idxmax(), "n_nights"], "Camera-nights in the window with the largest total error", second_largest_err_n=f.sort_values("err_total").n_nights.iloc[-2])
    d = [abs(OUT[f"of_win_{k}"]["value"] - OUT[f"win_{k}_asassn"]["value"]) for k in Q3 if k != "apr_may22"]
    put("of_fine_max_change", max(d), "Largest absolute difference, over the six fine-structure windows, between the ASAS-SN value against the comparison stars (combined) and the value against each camera's own usual level (section fine structure)")
    # the neighbour
    n = pd.read_csv("neighbours.csv", dtype={"source_id": str})
    nb, s = n[n.source_id == NB_ID].iloc[0], n[n.source_id == TARGET].iloc[0]
    r = 10 ** (-0.4 * (nb.phot_g_mean_mag - s.phot_g_mean_mag))
    dm, err = c.loc["combined", "event_minus_base"], c.loc["combined", "event_err"]
    put("nb175_flag", nb.phot_variable_flag, "phot_variable_flag of the G 17.5 neighbour in Gaia DR4 (a classifier label)", source_id=NB_ID, sep_arcsec=nb.sep_arcsec, G=nb.phot_g_mean_mag, bp_rp=nb.bp_rp)
    put("nb175_flux_ratio", r, "Gaia G flux of the G 17.5 neighbour divided by the star's G flux")
    put("nb175_factor_needed", blend_factor(dm, r), "Factor by which the neighbour must brighten to change the star's blended ASAS-SN flux by the combined event shift, even with all of the neighbour's light in the aperture: 1 + (10^(-0.4*dm) - 1)*(1 + r)/r",
        mag=2.5 * np.log10(blend_factor(dm, r)), dm_used=dm, at_dm_minus_1sigma=blend_factor(dm + err, r), at_dm_plus_1sigma=blend_factor(dm - err, r))
    put("nb175_factor_check_unity", blend_factor(0.0, r), "Check of the formula: no change in the blend needs a factor of 1")
    chk = (1 + r * blend_factor(dm, r)) / (1 + r)
    put("nb175_factor_check_back", -2.5 * np.log10(chk), "Check of the formula: the blend change that factor gives back (equals the combined event shift)", expected=dm)
    # ZTF of the neighbour
    z = pd.read_csv("ztf_neighbour_nightly.csv")
    rng = {}
    for bd in ("g", "r"):
        x = z[z.band == bd]
        b, e = x[(x.year >= BASE_Z[0]) & (x.year < BASE_Z[1])], x[(x.year >= EVENT[0]) & (x.year < EVENT[1])]
        put(f"nb175_ztf_{bd}_shift", e.mag.median() - b.mag.median(), f"G 17.5 neighbour, ZTF {bd}: median nightly magnitude in 2022.48-2023.48 minus 2018.0-2022.48 (catflags 0); bootstrap error (1000 draws, seed 3)",
            err=boot_diff(e.mag.values, b.mag.values, 3, 1000), n_base=len(b), n_event=len(e))
        x = x.assign(season=np.floor(x.year - 0.48).astype(int))
        ss = x.groupby("season").mag.agg(["median", "size"])
        ss = ss[ss["size"] >= 10]
        put(f"nb175_ztf_{bd}_season_range", ss["median"].max() - ss["median"].min(), f"G 17.5 neighbour, ZTF {bd}: largest minus smallest season median (seasons split at year + 0.48, at least 10 nights)", n_seasons=len(ss), lo=ss["median"].min(), hi=ss["median"].max())


def alerts():
    a = pd.read_csv("ztf_alerts.csv", dtype={"candid": str})
    n = pd.read_csv("neighbours.csv", dtype={"source_id": str})
    s = n[n.source_id == TARGET].iloc[0]
    put("alerts_n", len(a), "ZTF alerts at the star's position (ztf_alerts.csv; from the ALeRCE objects ZTF22abpzqpv and ZTF18acxnygw, each alert counted once)",
        nights=int(a.mjd.astype(int).nunique()), n_g=int((a.band == "g").sum()), n_r=int((a.band == "r").sum()))
    put("alerts_n_positive", int((a.isdiffpos == 1).sum()), "Alerts brighter than the ZTF reference image (isdiffpos = 1)", n_negative=int((a.isdiffpos != 1).sum()))
    put("alerts_first", a.date.min(), "Date of the first alert", last=a.date.max())
    yr = 2000.0 + (a.mjd - 51544.5) / 365.25
    put("alerts_in_event_window", int(((yr >= EVENT[0]) & (yr < EVENT[1])).sum()), "Alerts inside 2022.48-2023.48", after=int((yr >= EVENT[1]).sum()), dates_after=" ".join(a.date[yr >= EVENT[1]]))
    # offset of the alerts from the star, with the star moved by its Gaia DR4 proper motion from 2017.5 to each alert
    dt = yr - 2017.5
    cd = np.cos(np.radians(s.dec))
    ra_s, dec_s = s.ra + s.pmra * dt / 3.6e6 / cd, s.dec + s.pmdec * dt / 3.6e6
    de, dn = (a.ra - ra_s) * cd * 3600.0, (a.dec - dec_s) * 3600.0
    put("alerts_offset_arcsec", float(np.hypot(de.median(), dn.median())), "Offset of the median alert position from the star's position at the alert dates (Gaia DR4 position and proper motion, epoch 2017.5), arcsec",
        east=float(de.median()), north=float(dn.median()), median_of_single_alert_offsets=float(np.median(np.hypot(de, dn))))


if __name__ == "__main__":
    print("# Sign: magnitudes, positive = fainter.\n")
    neighbours()
    gaia()
    asassn()
    ztf()
    fine()
    ownfield()
    alerts()
    json.dump(OUT, open("numbers.json", "w"), indent=1)
    print("\nwrote numbers.json with", len(OUT), "quantities")
