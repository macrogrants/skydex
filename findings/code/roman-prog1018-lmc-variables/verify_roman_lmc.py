#!/usr/bin/env python3
"""Standalone pure-stdlib verifier for Roman Program 1018 LMC variable stars bundle.

Verifies all 4 targets in results.json and the SIMBAD cone results in owed_checks.json:
  1. WFI13-083136 (unconfirmed 52.20 min delta Scuti / SX Phe candidate)
  2. WFI08-060166 (unconfirmed 62.75 min delta Scuti candidate)
  3. WFI05-017523 (eclipsing-binary period-ladder refinement, P = 19.760 d / N)
  4. WFI08-039894 (eclipsing-binary period-doubling refinement, P = 17.41 h)

Run: python3 -I verify_roman_lmc.py
Zero third-party imports, zero network access, zero file writes.
"""

import json
import math
import os
import statistics
import sys


def solve_3x3(a, b):
    """Gaussian elimination with partial pivoting for a 3x3 linear system."""
    m = [row[:] + [rhs] for row, rhs in zip(a, b)]
    for col in range(3):
        piv = max(range(col, 3), key=lambda r: abs(m[r][col]))
        m[col], m[piv] = m[piv], m[col]
        if abs(m[col][col]) < 1e-15:
            raise ValueError("Singular matrix")
        for r in range(col + 1, 3):
            fac = m[r][col] / m[col][col]
            for c in range(col, 4):
                m[r][c] -= fac * m[col][c]
    x = [0.0, 0.0, 0.0]
    for r in range(2, -1, -1):
        s = m[r][3] - sum(m[r][c] * x[c] for c in range(r + 1, 3))
        x[r] = s / m[r][r]
    return x


def invert_3x3(a):
    cols = []
    for i in range(3):
        e = [1.0 if j == i else 0.0 for j in range(3)]
        cols.append(solve_3x3(a, e))
    return [[cols[c][r] for c in range(3)] for r in range(3)]


def sin_fit(t_hr, y, period_hr):
    n = len(t_hr)
    w = 2.0 * math.pi / period_hr
    xtx = [[0.0] * 3 for _ in range(3)]
    xty = [0.0] * 3
    for ti, yi in zip(t_hr, y):
        row = (1.0, math.cos(w * ti), math.sin(w * ti))
        for r in range(3):
            xty[r] += row[r] * yi
            for c in range(3):
                xtx[r][c] += row[r] * row[c]
    beta = solve_3x3(xtx, xty)
    y_mean = sum(y) / n
    ss_res = 0.0
    ss_tot = 0.0
    for ti, yi in zip(t_hr, y):
        pred = beta[0] + beta[1] * math.cos(w * ti) + beta[2] * math.sin(w * ti)
        ss_res += (yi - pred) ** 2
        ss_tot += (yi - y_mean) ** 2
    s2 = ss_res / max(1, n - 3)
    inv = invert_3x3(xtx)
    c, s = beta[1], beta[2]
    amp = math.hypot(c, s)
    da_dc, da_ds = c / amp, s / amp
    var_amp = s2 * (
        da_dc * da_dc * inv[1][1]
        + da_ds * da_ds * inv[2][2]
        + 2.0 * da_dc * da_ds * inv[1][2]
    )
    amp_err = math.sqrt(max(0.0, var_amp))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    return {
        "semi_amplitude": amp,
        "semi_amplitude_err": amp_err,
        "snr": amp / amp_err if amp_err > 0 else 0.0,
        "r2": r2,
    }


def check_close(label, got, exp, tol):
    if abs(got - exp) > tol:
        raise AssertionError(f"{label}: got {got:.6f}, expected {exp:.6f} (tol {tol})")


SIMBAD_CONE_ARCSEC = 10.0
SIMBAD_NO_MATCH_WITHIN_ARCSEC = 8.2


def simbad_cone_results(owed, expected_targets):
    """Return a per-target SIMBAD note and every in-cone separation, read from owed_checks.json.

    The cones are not empty: unrelated catalogued stars can lie inside 10 arcsec. The statement
    checked here is that no SIMBAD object lies within 8.2 arcsec of any target.
    """
    done = {
        c["target_id"]: c
        for c in owed["owed_checks_done"]
        if c["check"].startswith("SIMBAD") and c["status"] == "DONE"
    }
    missing = set(expected_targets) - set(done)
    assert not missing, f"Missing SIMBAD cone result: {missing}"
    notes = {}
    seps = []
    for target in expected_targets:
        rec = done[target]
        assert rec["search_radius_arcsec"] == SIMBAD_CONE_ARCSEC, f"{target}: unexpected SIMBAD cone radius"
        assert rec["matches_within_2_arcsec"] == 0, f"{target}: SIMBAD object within 2 arcsec"
        assert rec["matches_within_10_arcsec"] == len(rec["matches"]), f"{target}: SIMBAD match count mismatch"
        target_seps = sorted(m["sep_arcsec"] for m in rec["matches"])
        for match in rec["matches"]:
            assert 0.0 <= match["sep_arcsec"] <= SIMBAD_CONE_ARCSEC, f"{target}: SIMBAD match outside the cone"
            assert match["otype"] == "LP*" and match["main_id"].startswith("OGLE LMC-LPV-"), (
                f"{target}: SIMBAD match {match['main_id']} is not an OGLE long-period variable"
            )
        seps.extend(target_seps)
        if target_seps:
            floor_tenth = math.floor(target_seps[0] * 10.0) / 10.0
            notes[target] = f"SIMBAD: none within {floor_tenth:.1f} arcsec ({len(target_seps)} OGLE LPV in cone)"
        else:
            notes[target] = f"SIMBAD: none within {SIMBAD_CONE_ARCSEC:.0f} arcsec"
    seps.sort()
    assert all(s >= SIMBAD_NO_MATCH_WITHIN_ARCSEC for s in seps), (
        f"A SIMBAD object lies within {SIMBAD_NO_MATCH_WITHIN_ARCSEC} arcsec of a target"
    )
    return notes, seps


def verify_pulsator(data, expected_id, expected_n_main, expected_n_nov17, p1006_tol_frac, simbad_note):
    assert data["target_id"] == expected_id
    mlc = data["main_light_curve"]
    t_m = mlc["hours"]
    y_m = mlc["relative_flux"]
    assert len(t_m) == len(y_m) == mlc["n_valid"] == expected_n_main
    check_close(f"{expected_id} main span_hours", t_m[-1] - t_m[0], mlc["span_hours"], 1e-3)

    msum = data["main_visit_l4_summary"]
    p_m = msum["best_period_hr"]
    fit_m = sin_fit(t_m, y_m, p_m)
    check_close(f"{expected_id} main semi_amplitude", fit_m["semi_amplitude"], msum["sinusoid_fit"]["semi_amplitude"], 1e-4)
    check_close(f"{expected_id} main semi_amplitude_err", fit_m["semi_amplitude_err"], msum["sinusoid_fit"]["semi_amplitude_err"], 1e-4)
    check_close(f"{expected_id} main snr", fit_m["snr"], msum["sinusoid_fit"]["snr"], 0.1)
    check_close(f"{expected_id} main r2", fit_m["r2"], msum["sinusoid_fit"]["r2"], 1e-4)

    # Thirds amplitude modulation
    t_min, t_max = min(t_m), max(t_m)
    step = (t_max - t_min) / 3.0
    for i, seg in enumerate(msum["amplitude_thirds"]):
        lo = t_min + i * step
        hi = t_min + (i + 1) * step + (1e-9 if i == 2 else 0.0)
        ts = [ti for ti in t_m if lo <= ti <= hi]
        ys = [yi for ti, yi in zip(t_m, y_m) if lo <= ti <= hi]
        assert len(ts) == seg["n"], f"{expected_id} segment {i+1} n mismatch"
        ft = sin_fit(ts, ys, p_m)
        check_close(f"{expected_id} third {i+1} amp", ft["semi_amplitude"], seg["semi_amplitude"], 1e-4)

    # Half-split amplitude ratio
    mid = 0.5 * (t_min + t_max)
    f_h1 = sin_fit([ti for ti in t_m if ti < mid], [yi for ti, yi in zip(t_m, y_m) if ti < mid], p_m)
    f_h2 = sin_fit([ti for ti in t_m if ti >= mid], [yi for ti, yi in zip(t_m, y_m) if ti >= mid], p_m)
    check_close(f"{expected_id} half_split_amp_ratio", f_h1["semi_amplitude"] / f_h2["semi_amplitude"], msum["half_split_amp_ratio"], 0.01)

    # Phase-folded bins
    n_bins = len(data["phase_folded_main"])
    for b in data["phase_folded_main"]:
        idx = int(round(b["phase"] * n_bins - 0.5))
        lo, hi = idx / n_bins, (idx + 1) / n_bins
        vals = [yi for ti, yi in zip(t_m, y_m) if lo <= ((ti / p_m) % 1.0) < hi]
        assert len(vals) == b["n"]
        check_close(f"{expected_id} phase bin {idx}", statistics.mean(vals), b["flux"], 1e-4)

    # Nov 17 visit
    elc = data["nov17_light_curve"]
    t_e = elc["hours"]
    y_e = elc["relative_flux"]
    assert len(t_e) == len(y_e) == elc["n_valid"] == expected_n_nov17
    esum = data["nov17_visit_summary"]
    fit_e = sin_fit(t_e, y_e, esum["best_period_hr"])
    check_close(f"{expected_id} nov17 semi_amplitude", fit_e["semi_amplitude"], esum["sinusoid_fit"]["semi_amplitude"], 1e-4)
    check_close(f"{expected_id} nov17 r2", fit_e["r2"], esum["sinusoid_fit"]["r2"], 1e-4)

    # Program 1006 period consistency
    p1006 = data["program_1006_cross_epoch"]["period_min"]
    assert abs(p1006 - msum["best_period_min"]) / msum["best_period_min"] < p1006_tol_frac

    print(
        f"PASS {expected_id} | Main: P={msum['best_period_min']:.2f} min, "
        f"A={fit_m['semi_amplitude']:.4f}+/-{fit_m['semi_amplitude_err']:.4f} (S/N {fit_m['snr']:.1f}, N={len(t_m)}) | "
        f"Nov17: P={esum['best_period_min']:.2f} min, A={fit_e['semi_amplitude']:.4f} (N={len(t_e)}) | "
        f"Prog1006: P={p1006:.2f} min | {simbad_note}"
    )


def verify_wfi05_017523(data, simbad_note):
    assert data["target_id"] == "WFI05-017523"
    assert data["prior_claim"]["doi"] == "10.5281/zenodo.25406915"
    assert data["prior_claim"]["author"] == "Prashanth BN"

    mlc = data["main_light_curve"]
    t = mlc["hours"]
    y = mlc["relative_flux"]
    assert len(t) == len(y) == mlc["n_valid"] == 646
    check_close("WFI05-017523 main span_hours", t[-1] - t[0], mlc["span_hours"], 1e-3)

    msum = data["main_visit_l4_summary"]
    oot = [yi for ti, yi in zip(t, y) if ti > 6.5]
    w_lo, w_hi = msum["flat_bottom_window_h"]
    flat = [yi for ti, yi in zip(t, y) if w_lo < ti < w_hi]
    assert len(oot) == msum["oot_n"]
    assert len(flat) == msum["flat_bottom_n"]

    oot_med = statistics.median(oot)
    oot_std = statistics.stdev(oot)
    flat_med = statistics.median(flat)
    flat_err = statistics.stdev(flat) / math.sqrt(len(flat))
    depth_frac = (oot_med - flat_med) / oot_med
    depth_err = flat_err / oot_med
    snr = depth_frac / depth_err

    check_close("WFI05-017523 oot_median_rel_flux", oot_med, msum["oot_median_rel_flux"], 1e-4)
    check_close("WFI05-017523 oot_std_rel_flux", oot_std, msum["oot_std_rel_flux"], 1e-4)
    check_close("WFI05-017523 flat_bottom_median_rel_flux", flat_med, msum["flat_bottom_median_rel_flux"], 1e-4)
    check_close("WFI05-017523 l4_fractional_depth", depth_frac, msum["l4_fractional_depth"], 1e-4)
    check_close("WFI05-017523 l4_depth_percent", depth_frac * 100.0, msum["l4_depth_percent"], 0.02)
    check_close("WFI05-017523 l4_depth_snr", snr, msum["l4_depth_snr"], 0.2)

    ladder = data["period_ladder"]
    baseline = ladder["tc_1018_mjd"] - ladder["tc_1006_mjd"]
    check_close("WFI05-017523 baseline_days", baseline, ladder["baseline_days"], 1e-4)
    assert len(ladder["allowed_periods"]) == 17
    for row in ladder["allowed_periods"]:
        check_close(f"WFI05-017523 P(N={row['N']})", baseline / row["N"], row["period_d"], 1e-4)

    print(
        f"PASS WFI05-017523 | L4 depth={depth_frac*100:.2f}%+/-{depth_err*100:.2f}% (S/N {snr:.1f}, N={len(t)}) | "
        f"Baseline={baseline:.4f} d ({len(ladder['N_allowed'])} allowed N) | Prior: {data['prior_claim']['doi']} | {simbad_note}"
    )


def verify_wfi08_039894(data, simbad_note):
    assert data["target_id"] == "WFI08-039894"
    assert data["prior_claim"]["doi"] == "10.5281/zenodo.25322565"
    assert data["prior_claim"]["author"] == "Prashanth BN"

    mlc = data["main_light_curve"]
    t = mlc["hours"]
    y = mlc["relative_flux"]
    assert len(t) == len(y) == mlc["n_valid"] == 646
    check_close("WFI08-039894 main span_hours", t[-1] - t[0], mlc["span_hours"], 1e-3)

    msum = data["main_visit_l4_summary"]
    orb = data["orbital_solution"]
    minima = orb["minima_hours_into_visit"]
    oot = [yi for ti, yi in zip(t, y) if all(abs(ti - tc) > 2.0 for tc in minima)]
    assert len(oot) == msum["oot_n"]
    oot_med = statistics.median(oot)
    check_close("WFI08-039894 oot_median_rel_flux", oot_med, msum["oot_median_rel_flux"], 1e-4)

    depths = []
    errs = []
    for dip in msum["eclipses"]:
        tc = dip["tc_hours"]
        vals = [yi for ti, yi in zip(t, y) if abs(ti - tc) < 0.25]
        assert len(vals) == dip["n_in_core"]
        med_v = statistics.median(vals)
        err_v = statistics.stdev(vals) / math.sqrt(len(vals))
        d_frac = (oot_med - med_v) / oot_med
        d_err = err_v / oot_med
        check_close(f"WFI08-039894 dip {dip['index']} depth", d_frac, dip["l4_fractional_depth"], 1e-4)
        depths.append(d_frac)
        errs.append(d_err)

    prim_mean = 0.5 * (depths[0] + depths[2])
    prim_err = 0.5 * math.hypot(errs[0], errs[2])
    diff_frac = prim_mean - depths[1]
    diff_err = math.hypot(prim_err, errs[1])
    diff_sigma = diff_frac / diff_err
    check_close("WFI08-039894 l4_odd_even_depth_diff_percent", diff_frac * 100.0, msum["l4_odd_even_depth_diff_percent"], 0.05)
    check_close("WFI08-039894 l4_odd_even_sigma", diff_sigma, msum["l4_odd_even_sigma"], 0.3)
    assert diff_sigma > 15.0, "Expected strong odd-even depth alternation"

    check_close("WFI08-039894 spacing 1-2", minima[1] - minima[0], orb["spacings_h"][0], 1e-3)
    check_close("WFI08-039894 spacing 2-3", minima[2] - minima[1], orb["spacings_h"][1], 1e-3)
    check_close("WFI08-039894 orbital_period_d", orb["true_orbital_period_h"] / 24.0, orb["true_orbital_period_d"], 1e-4)
    assert abs(orb["true_orbital_period_d"] / orb["published_half_period_d"] - 2.0) < 0.01

    p_orb = orb["true_orbital_period_h"]
    t0 = minima[0]
    n_bins = 40
    y_norm = [yi / oot_med for yi in y]
    for b in data["phase_folded_true_period"]:
        idx = int(round(b["phase"] * n_bins - 0.5))
        lo, hi = idx / n_bins, (idx + 1) / n_bins
        vals = [yi for ti, yi in zip(t, y_norm) if lo <= (((ti - t0) / p_orb) % 1.0) < hi]
        assert len(vals) == b["n"]
        check_close(f"WFI08-039894 phase bin {idx}", statistics.mean(vals), b["flux"], 1e-4)

    print(
        f"PASS WFI08-039894 | True P={orb['true_orbital_period_h']:.2f} h ({orb['true_orbital_period_d']:.4f} d) vs published 8.73 h | "
        f"L4 odd-even diff={diff_frac*100:.2f}%+/-{diff_err*100:.2f}% ({diff_sigma:.1f} sigma; L2: 22 sigma) | "
        f"Prior: {data['prior_claim']['doi']} | {simbad_note}"
    )


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results.json"), "r", encoding="utf-8") as f:
        bundle = json.load(f)
    with open(os.path.join(here, "owed_checks.json"), "r", encoding="utf-8") as f:
        owed = json.load(f)

    assert bundle["bundle_id"] == "roman-prog1018-lmc-variables"
    assert owed["simbad_owed"] is False
    assert owed["owed_checks"] == []

    expected_targets = ["WFI13-083136", "WFI08-060166", "WFI05-017523", "WFI08-039894"]
    simbad_notes, simbad_seps = simbad_cone_results(owed, expected_targets)

    targets = bundle["targets"]
    verify_pulsator(targets["WFI13-083136"], "WFI13-083136", 638, 214, 0.01, simbad_notes["WFI13-083136"])
    verify_pulsator(targets["WFI08-060166"], "WFI08-060166", 646, 171, 0.03, simbad_notes["WFI08-060166"])
    verify_wfi05_017523(targets["WFI05-017523"], simbad_notes["WFI05-017523"])
    verify_wfi08_039894(targets["WFI08-039894"], simbad_notes["WFI08-039894"])

    in_cone = "no SIMBAD object inside the cones"
    if simbad_seps:
        in_cone = (
            f"{len(simbad_seps)} unrelated OGLE long-period variables at "
            f"{simbad_seps[0]:.2f} to {simbad_seps[-1]:.2f} arcsec"
        )
    print(
        f"ALL 4 TARGETS VERIFIED | ZERO DRIFT | no SIMBAD match within {SIMBAD_NO_MATCH_WITHIN_ARCSEC} arcsec "
        f"(IDIA TAP {SIMBAD_CONE_ARCSEC:.0f} arcsec cone; {in_cone})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
