"""Timing tests on the TESS light curves (parts of checks C3, C5 and C8).

For each object, using the same light-curve code as tess_measure.py:
  1. time of light minimum of the twice-per-orbit signal in every sector;
  2. a period from those minima alone (TESS only), with the other periods
     that fit nearly as well (cycle-count aliases) listed;
  3. for objects with a Gaia DR4 radial-velocity (SB1) orbit: the minima are
     compared with the conjunction times predicted from the Gaia orbit alone
     (PROTOCOL.md, "Phase test"), and with 10,000 random phases;
  4. predicted times of minimum in 2027 (the decisive test, C8);
  5. the deepest dip in the light curve folded on the Gaia period (a limit on
     eclipses), for all sectors together and sector by sector, with an
     injected-eclipse control.

Usage:
  uv run --no-project --with numpy --with astropy python -I checks/tess_ephemeris.py \
      checks/targets.json checks/gaia_catalogue.json <cache_dir> checks/tess_ephemeris.json
"""
import glob
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tesslib as T  # noqa: E402

# Gaia DR4 orbit times are days from J2017.5 = JD 2457936.875 on the TCB time
# scale. TESS times are BJD_TDB - 2457000. TCB runs ahead of TDB by 19.8 s at
# that date, so the reference epoch on the TESS scale is:
REF_BTJD = 936.875 - 19.8 / 86400.0
BTJD_2027 = 2461406.5 - 2457000.0          # 2027-01-01 00:00 is JD 2461406.5
# Formal timing errors are too small (correlated noise). Where several sectors exist the
# factor is measured (2.8 and 5.6 for the two multi-sector matches); otherwise this is used:
DEFAULT_INFLATION = 5.0


def target_lcs(cache, gid, ra, dec):
    lcs = []
    for path in sorted(glob.glob(os.path.join(cache, gid, "s*.fits"))):
        c = T.load_cutout(path)
        if c is None:
            continue
        T.subtract_background(c)
        x, y = T.pixel_of(c, ra, dec)
        lc = T.aperture_lc(c, x, y)
        if lc is not None:
            lcs.append(lc)
    return lcs


def minimum_time(lc, period):
    """Time of minimum of the 2/P component nearest the middle of the sector."""
    t_ref = float(lc["t"].mean())
    coef, err, _ = T.harmonic_fit(lc, 1 / period, t_ref)
    c2, s2 = coef[3], coef[4]
    amp = math.hypot(c2, s2)
    x0 = math.atan2(s2, c2)                       # c2 cos x + s2 sin x = amp cos(x - x0), x = 4 pi (t - t_ref) / P
    t_min = t_ref + (x0 + math.pi) / (4 * math.pi / period)
    half = period / 2
    t_min -= round((t_min - t_ref) / half) * half
    sig = math.hypot(err[3], err[4]) / math.sqrt(2) / amp / (4 * math.pi / period)
    # 1/P component: which of the two minima per orbit is the deeper one
    return {"sector": lc["sector"], "t_min_btjd": t_min, "t_min_formal_err_d": sig, "amp_2f_ppt": 1e3 * amp,
            "amp_1f_ppt": 1e3 * math.hypot(coef[1], coef[2]), "amp_3f_ppt": 1e3 * math.hypot(coef[5], coef[6])}


def period_from_minima(mins, p0, p_err, n_sigma=8, n_grid=40001):
    """Scan trial periods; at each, how well do the minima line up on a P/2 comb?"""
    t = np.array([m["t_min_btjd"] for m in mins])
    s = np.array([m["t_min_formal_err_d"] for m in mins])
    if len(t) < 2:
        return None
    grid = np.linspace(p0 - n_sigma * p_err, p0 + n_sigma * p_err, n_grid)
    chi = np.empty(n_grid)
    for i, p in enumerate(grid):
        ph = ((t - t[0]) / (p / 2)) % 1.0
        ang = 2 * np.pi * ph
        mean = math.atan2(np.sum(np.sin(ang) / s ** 2), np.sum(np.cos(ang) / s ** 2))
        d = (ang - mean + np.pi) % (2 * np.pi) - np.pi
        chi[i] = np.sum((d / (2 * np.pi) * p / 2 / s) ** 2)
    j = int(np.argmin(chi))
    dof = max(len(t) - 2, 1)
    scale = max(chi[j] / dof, 1.0)                # inflate formal errors so the best fit has chi2/dof = 1
    c = chi / scale
    ok = c <= c[j] + 1.0
    lo_i, hi_i = j, j
    while lo_i > 0 and ok[lo_i - 1]:
        lo_i -= 1
    while hi_i < n_grid - 1 and ok[hi_i + 1]:
        hi_i += 1
    # other local minima within delta chi2 < 9 of the best: cycle-count aliases
    alias = []
    for k in range(1, n_grid - 1):
        if c[k] < c[k - 1] and c[k] <= c[k + 1] and c[k] < c[j] + 9 and not (lo_i <= k <= hi_i):
            alias.append({"period_d": float(grid[k]), "delta_chi2": float(c[k] - c[j])})
    # the local minimum nearest the catalogue period, with its own delta chi2 = 1 interval
    loc = [k for k in range(1, n_grid - 1) if c[k] < c[k - 1] and c[k] <= c[k + 1]]
    near = min(loc, key=lambda k: abs(grid[k] - p0)) if loc else j
    a_i = b_i = near
    while a_i > 0 and c[a_i - 1] <= c[near] + 1.0:
        a_i -= 1
    while b_i < n_grid - 1 and c[b_i + 1] <= c[near] + 1.0:
        b_i += 1
    nearest = {"period_d": float(grid[near]), "minus_err_d": float(grid[near] - grid[a_i]),
               "plus_err_d": float(grid[b_i] - grid[near]), "delta_chi2_vs_best": float(c[near] - c[j]),
               "offset_from_catalogue_in_catalogue_sigma": float((grid[near] - p0) / p_err)}
    return {"scan_range_d": [float(grid[0]), float(grid[-1])], "best_period_d": float(grid[j]),
            "solution_nearest_catalogue_period": nearest,
            "minus_err_d": float(grid[j] - grid[lo_i]), "plus_err_d": float(grid[hi_i] - grid[j]),
            "chi2_best_raw": float(chi[j]), "dof": dof, "error_inflation": float(math.sqrt(scale)),
            "n_aliases_within_delta_chi2_9": len(alias), "aliases": alias[:12]}


def conjunctions(orbit):
    """Times (BTJD) of the two conjunctions from a Gaia SB1 orbit, eccentric and circular reading."""
    p, e, w = orbit["period"], orbit["eccentricity"], math.radians(orbit["arg_periastron"])
    t_peri = REF_BTJD + orbit["t_periastron"]
    out = {}
    for name, nu_plus_w in (("conj_a", math.pi / 2), ("conj_b", 3 * math.pi / 2)):
        nu = nu_plus_w - w
        ecc_anom = 2 * math.atan2(math.sqrt(1 - e) * math.sin(nu / 2), math.sqrt(1 + e) * math.cos(nu / 2))
        mean_anom = ecc_anom - e * math.sin(ecc_anom)
        out[name] = t_peri + mean_anom / (2 * math.pi) * p
        out[name + "_circular"] = t_peri + ((nu_plus_w - w) / (2 * math.pi)) * p
    return out


def phase_test(mins, orbit, tess_period=None):
    p, p_err = orbit["period"], orbit["period_error"]
    cj = conjunctions(orbit)
    k_snr = orbit["semi_amplitude_primary"] / orbit["semi_amplitude_primary_error"]
    half = p / 2
    ecc_shift = abs(((cj["conj_a"] - cj["conj_a_circular"] + half / 2) % half) - half / 2)
    sigma0 = math.hypot(p / (2 * math.pi) / k_snr, ecc_shift / 2)       # days, at the Gaia reference epoch
    rows = []
    for m in mins:
        n_orb = (m["t_min_btjd"] - REF_BTJD) / p
        pred_err = math.hypot(sigma0, abs(n_orb) * p_err)
        d = ((m["t_min_btjd"] - cj["conj_a"] + half / 2) % half) - half / 2   # days from nearest conjunction
        tot = math.hypot(pred_err, m["t_min_formal_err_d"])
        rows.append({"sector": m["sector"], "orbits_since_gaia_epoch": round(n_orb, 1),
                     "tess_min_minus_gaia_conjunction_d": d,
                     "same_in_orbital_cycles": d / p, "prediction_err_d": pred_err,
                     "prediction_err_cycles": pred_err / p, "n_sigma": d / tot,
                     "pass_3_sigma": bool(abs(d) <= 3 * tot),
                     # a random phase lands this close or closer with this probability:
                     "chance_of_random_phase_this_close": min(1.0, 2 * abs(d) / half)})
    res = {"conjunction_times_btjd_at_gaia_epoch": cj, "k1_over_error": k_snr,
           "conjunction_err_at_epoch_d": sigma0, "rows": rows,
           "all_pass": all(r["pass_3_sigma"] for r in rows)}
    if tess_period is not None and len(mins) >= 3:
        # Same test without the Gaia period: a straight line through the TESS minima
        # (TESS-only period) is extended back to the Gaia epoch and compared with the conjunction.
        pt = tess_period["best_period_d"]
        t = np.array([m["t_min_btjd"] for m in mins])
        n = np.round((t - t[0]) / (pt / 2))
        w = 1.0 / (np.array([m["t_min_formal_err_d"] for m in mins]) * tess_period["error_inflation"]) ** 2
        a = np.column_stack([np.ones(len(t)), n])
        cov = np.linalg.inv(a.T @ (a * w[:, None]))
        t0, half_p = cov @ (a.T @ (w * t))
        n_ref = round((cj["conj_a"] - t0) / half_p)
        t_at_epoch = t0 + n_ref * half_p
        err = math.sqrt(cov[0, 0] + n_ref ** 2 * cov[1, 1] + 2 * n_ref * cov[0, 1])
        d = t_at_epoch - cj["conj_a"]
        d = ((d + half_p / 2) % half_p) - half_p / 2
        tot = math.hypot(err, sigma0)
        res["at_gaia_epoch_with_tess_period"] = {
            "tess_linear_period_d": float(2 * half_p), "tess_linear_period_err_d": float(2 * math.sqrt(cov[1, 1])),
            "tess_min_minus_gaia_conjunction_d": float(d), "same_in_orbital_cycles": float(d / p),
            "tess_extrapolation_err_d": float(err), "gaia_conjunction_err_d": float(sigma0),
            "n_sigma": float(d / tot), "pass_3_sigma": bool(abs(d) <= 3 * tot),
            "chance_of_random_phase_this_close": float(min(1.0, 2 * abs(d) / half_p)),
            "chance_of_random_phase_within_3_sigma": float(min(1.0, 2 * 3 * tot / half_p))}
    return res


def residual_series(lcs, period):
    """Light curves with the orbital harmonics and slow changes (spots) taken out."""
    ts, ys = [], []
    for lc in lcs:
        y = lc["y"].copy()
        if period <= 5:
            ph = 2 * np.pi * (lc["t"] - lc["t"].mean()) / period
            cols = [np.ones(len(ph))]
            for k in (1, 2, 3):
                cols += [np.cos(k * ph), np.sin(k * ph)]
            a = np.column_stack(cols)
            y = y - a @ np.linalg.lstsq(a, y, rcond=None)[0]
        step = float(np.median(np.diff(lc["t"])))
        half = max(int(round(0.375 / step)), 3)          # 0.75-day running median
        pad = np.pad(y, half, mode="reflect")
        win = np.lib.stride_tricks.sliding_window_view(pad, 2 * half + 1)
        y = y - np.median(win, axis=1)
        ts.append(lc["t"])
        ys.append(y)
    return np.concatenate(ts), np.concatenate(ys)


def fold_dip(lcs, period, width_phase):
    """Deepest running-box dip in the folded residual light curve, and the box-to-box scatter."""
    t, y = residual_series(lcs, period)
    ph = ((t - REF_BTJD) / period) % 1.0
    centres = np.arange(0, 1, width_phase / 2)
    means = []
    for c in centres:
        d = np.abs(((ph - c + 0.5) % 1.0) - 0.5)
        sel = d < width_phase / 2
        means.append(y[sel].mean() if sel.sum() >= 10 else np.nan)
    means = np.array(means)
    good = np.isfinite(means)
    scatter = 1.4826 * np.nanmedian(np.abs(means[good] - np.nanmedian(means[good])))
    j = int(np.nanargmin(means))
    return {"box_width_phase": width_phase, "box_width_hours": width_phase * period * 24,
            "phase_coverage_fraction": float(good.mean()),
            "deepest_box_ppt": float(1e3 * means[j]), "deepest_box_phase": float(centres[j]),
            "box_scatter_ppt": float(1e3 * scatter),
            "deepest_box_in_sigma": float(means[j] / scatter) if scatter > 0 else None,
            "dip_3sigma_limit_ppt": float(3e3 * scatter)}


def injected_dip(lcs, period, width_phase, depth, phase0=0.37):
    """Control: add a box dip of known depth to the light curves, then run the same residual
    and dip search. The dip is added after the cubic detrending, so slow-trend removal is not tested."""
    fake = []
    for lc in lcs:
        ph = ((lc["t"] - REF_BTJD) / period) % 1.0
        d = np.abs(((ph - phase0 + 0.5) % 1.0) - 0.5)
        y = lc["y"] - depth * (d < width_phase / 2)
        fake.append({**lc, "y": y})
    r = fold_dip(fake, period, width_phase)
    found = abs(((r["deepest_box_phase"] - phase0 + 0.5) % 1.0) - 0.5) <= width_phase
    return {"injected_depth_ppt": 1e3 * depth, "found_at_injected_phase": bool(found),
            "recovered_depth_ppt": r["deepest_box_ppt"], "in_sigma": r["deepest_box_in_sigma"]}


def ls_bootstrap(lcs, f0, n_boot=200, half_window=0.06, seed=5):
    """Frequency of the periodogram peak near f0, with a block-bootstrap uncertainty."""
    from astropy.timeseries import LombScargle
    fine = np.linspace(f0 - half_window, f0 + half_window, 2401)
    rng = np.random.default_rng(seed)

    def peak(parts):
        tot = np.zeros(len(fine))
        for t, y in parts:
            tot += LombScargle(t, y).power(fine)
        return float(fine[int(np.argmax(tot))])

    f_obs = peak([(lc["t"], lc["y"]) for lc in lcs])
    blocks = []
    for lc in lcs:
        day = np.floor(lc["t"]).astype(int)
        blocks.append([np.where(day == d)[0] for d in np.unique(day)])
    fs = []
    for _ in range(n_boot):
        parts = []
        for lc, bl in zip(lcs, blocks):
            pick = np.concatenate([bl[i] for i in rng.integers(0, len(bl), len(bl))])
            parts.append((lc["t"][pick], lc["y"][pick]))
        fs.append(peak(parts))
    sd = float(np.std(fs, ddof=1))
    return {"peak_freq_c_per_d": f_obs, "freq_err_c_per_d": sd, "orbital_period_d": 2 / f_obs,
            "orbital_period_err_d": 2 * sd / f_obs ** 2, "n_boot": n_boot,
            "method": "sector periodograms averaged; whole days resampled with replacement"}


def main():
    targets = json.load(open(sys.argv[1], encoding="utf-8"))
    cat = json.load(open(sys.argv[2], encoding="utf-8"))
    cache, out_path = sys.argv[3], sys.argv[4]
    orbits = {}
    for gid, rows in cat["dr4"]["gaiadr4.nss_two_body_orbit"]["rows"].items():
        for r in rows:
            if r.get("nss_solution_type", r.get("solution_type")) == "SB1":
                orbits[gid] = {k: float(r[k]) for k in (
                    "period", "period_error", "t_periastron", "eccentricity", "arg_periastron",
                    "semi_amplitude_primary", "semi_amplitude_primary_error", "center_of_mass_velocity")}
    out = {"ref_epoch_btjd_tdb": REF_BTJD, "objects": {}}
    for gid, tg in targets.items():
        lcs = target_lcs(cache, gid, tg["ra"], tg["dec"])
        p, p_err = tg["period_d"], tg["period_err_d"]
        rec = {"n_sectors": len(lcs), "catalogue_period_d": p}
        if p <= 5:
            pieces = lcs
            if len(lcs) == 1:                       # one sector: split it at its mid-sector gap
                lc = lcs[0]
                pieces = [{**lc, "t": lc["t"][i], "y": lc["y"][i], "e": lc["e"][i]}
                          for i in T.segments(lc["t"]) if len(i) >= 200]
                rec["note"] = f"single sector, split into {len(pieces)} continuous pieces for timing"
            mins = [minimum_time(lc, p) for lc in pieces]
            rec["minima"] = mins
            rec["amp_2f_mean_ppt"] = float(np.mean([m["amp_2f_ppt"] for m in mins]))
            rec["amp_2f_sector_scatter_ppt"] = float(np.std([m["amp_2f_ppt"] for m in mins], ddof=1)) if len(mins) > 1 else None
            # A period scan needs at least three minima; with two, the period is just their spacing.
            rec["tess_only_period"] = period_from_minima(mins, p, p_err) if len(mins) >= 3 else None
            if len(mins) == 2:
                dt = mins[1]["t_min_btjd"] - mins[0]["t_min_btjd"]
                n_half = round(dt / (p / 2))
                sig = DEFAULT_INFLATION * math.hypot(mins[0]["t_min_formal_err_d"], mins[1]["t_min_formal_err_d"])
                rec["period_from_two_minima"] = {
                    "orbital_period_d": 2 * dt / n_half, "orbital_period_err_d": 2 * sig / n_half,
                    "half_cycles_between": n_half, "timing_error_inflation_assumed": DEFAULT_INFLATION}
            if gid in orbits:
                rec["phase_test_vs_gaia_sb1"] = phase_test(mins, orbits[gid], rec["tess_only_period"])
            # predicted minima in 2027, from the last sector's minimum and the Gaia period
            last = max(mins, key=lambda m: m["t_min_btjd"])
            n = math.ceil((BTJD_2027 - last["t_min_btjd"]) / (p / 2))
            t_pred = last["t_min_btjd"] + n * p / 2
            infl = rec["tess_only_period"]["error_inflation"] if rec["tess_only_period"] else DEFAULT_INFLATION
            err = math.hypot(last["t_min_formal_err_d"] * max(infl, 1.0), n / 2 * p_err)
            rec["prediction_2027"] = {"anchor_sector": last["sector"], "first_minimum_of_2027_btjd": t_pred,
                                      "first_minimum_of_2027_bjd_tdb": t_pred + 2457000.0,
                                      "err_d": err, "err_in_half_periods": err / (p / 2),
                                      "then_every_d": p / 2, "period_used": "Gaia DR4 catalogue period",
                                      "timing_error_inflation_used": max(infl, 1.0)}
            ep = rec.get("phase_test_vs_gaia_sb1", {}).get("at_gaia_epoch_with_tess_period")
            tp0 = rec["tess_only_period"]
            if ep and tp0 and tp0["n_aliases_within_delta_chi2_9"] == 0 and rec["phase_test_vs_gaia_sb1"]["all_pass"]:
                # where TESS fixes the period by itself, also predict with the TESS-only period
                hp, hp_err = ep["tess_linear_period_d"] / 2, ep["tess_linear_period_err_d"] / 2
                n2 = math.ceil((BTJD_2027 - last["t_min_btjd"]) / hp)
                rec["prediction_2027_tess_period"] = {
                    "anchor_sector": last["sector"], "anchor_t_min_btjd": last["t_min_btjd"],
                    "half_period_d": hp, "half_period_err_d": hp_err,
                    "first_minimum_of_2027_bjd_tdb": last["t_min_btjd"] + n2 * hp + 2457000.0,
                    "err_d": math.hypot(last["t_min_formal_err_d"] * max(infl, 1.0), n2 * hp_err)}
        width = {True: 0.02, False: 0.01}[p < 5]       # box of 2% of the orbit (1% for the 11-day orbit)
        # Fold on the TESS-only period where TESS fixes it without ambiguity, else on the Gaia period.
        tp = rec.get("tess_only_period")
        use_tess = bool(tp and len(lcs) >= 3 and tp["n_aliases_within_delta_chi2_9"] == 0
                        and tp["minus_err_d"] > 0 and tp["plus_err_d"] > 0 and rec.get(
                            "phase_test_vs_gaia_sb1", {}).get("all_pass", False))
        p_fold = tp["best_period_d"] if use_tess else p
        p_fold_err = max(tp["minus_err_d"], tp["plus_err_d"]) if use_tess else p_err
        span = max(lc["t"].max() for lc in lcs) - min(lc["t"].min() for lc in lcs)
        rec["fold_dip"] = fold_dip(lcs, p_fold, width)
        rec["fold_dip"]["period_used_d"] = p_fold
        rec["fold_dip"]["period_used"] = "TESS-only period" if use_tess else "Gaia DR4 catalogue period"
        # a real dip drifts by this much in phase across the data because the period is uncertain
        rec["fold_dip"]["smear_in_phase_from_period_error"] = float(span / p_fold * p_fold_err / p_fold)
        rec["fold_dip_injection_control"] = [injected_dip(lcs, p_fold, width, d) for d in (0.001, 0.002, 0.005, 0.01)]
        # Sector by sector: a real eclipse repeats at one phase; noise does not.
        by_sector = []
        for lc in lcs:
            r1 = fold_dip([lc], p_fold, width)
            by_sector.append({"sector": lc["sector"], "deepest_box_ppt": r1["deepest_box_ppt"],
                              "deepest_box_phase": r1["deepest_box_phase"]})
        rec["fold_dip_by_sector"] = by_sector
        rec["fold_dip_deepest_single_sector_ppt"] = min(b["deepest_box_ppt"] for b in by_sector)
        ph = sorted(b["deepest_box_phase"] for b in by_sector)
        rec["fold_dip_sector_phases_agree"] = bool(len(ph) > 1 and (ph[-1] - ph[0]) <= 2 * width)
        if gid in orbits:
            cj = conjunctions(orbits[gid])
            rec["conjunction_phases_in_fold"] = [float(((cj[k] - REF_BTJD) / p_fold) % 1.0) for k in ("conj_a", "conj_b")]
        # period from a bootstrap of the periodogram peak (1-day blocks resampled with replacement)
        if p <= 5:
            rec["ls_period_bootstrap"] = ls_bootstrap(lcs, 2 / p)
        out["objects"][gid] = rec
        print(gid, json.dumps({k: rec[k] for k in rec if k not in ("minima",)}, indent=1)[:2500], flush=True)
    json.dump(out, open(out_path, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
