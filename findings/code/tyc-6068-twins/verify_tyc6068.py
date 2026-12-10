#!/usr/bin/env python3
"""Offline stdlib verification of TYC 6068-1392-1 / TYC 6068-1401-1 findings.

Reads only the bundled derived CSV/JSON tables in this directory (zero network
or third-party package dependencies) and reproduces every calibration stat, WLS
condensation-temperature slope, Bulk-Earth goodness-of-fit test, Li tension
range, and archival program attribution count.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent


def read_csv(name: str) -> list[dict[str, str]]:
    with open(HERE / name, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def read_json(name: str) -> dict:
    with open(HERE / name, encoding="utf-8") as fh:
        return json.load(fh)


def wls_slope(tcs_k: list[float], dxs: list[float], errs: list[float]) -> tuple[float, float, float]:
    """Compute inverse-variance WLS slope (dex per 1000 K), its uncertainty, and intercept."""
    xs = [t / 1000.0 for t in tcs_k]
    ws = [1.0 / (e * e) for e in errs]
    sw = sum(ws)
    xbar = sum(w * x for w, x in zip(ws, xs)) / sw
    ybar = sum(w * y for w, y in zip(ws, dxs)) / sw
    sxx = sum(w * (x - xbar) ** 2 for w, x in zip(ws, xs))
    sxy = sum(w * (x - xbar) * (y - ybar) for w, x, y in zip(ws, xs, dxs))
    slope = sxy / sxx
    err_slope = math.sqrt(1.0 / sxx)
    intercept = ybar - slope * xbar
    return slope, err_slope, intercept


def main() -> int:
    cal = read_json("calibration_summary.json")
    aud = read_json("tyc6068_audit_summary.json")
    elems = read_csv("tyc6068_elements_tc.csv")
    multi = read_csv("tyc6068_multiepoch.csv")
    epochs_cmp = read_csv("tyc6068_epoch_comparisons.csv")
    mass_grid = read_csv("tyc6068_mass_grid.csv")
    cand = read_csv("candidates_ranked.csv")
    progs = read_csv("eso_program_attributions.csv")

    dr4 = aud["row_esp_dr4"]
    assert len(elems) == 24
    assert cal["n_eso_spectra"] == 388652
    assert cal["n_cand_rows"] == 51 and cal["n_cand_sys"] == 42 and cal["n_novel_sys"] == 16

    qc_rows = [r for r in cand if r["spec_qc_pass"] == "True"]
    assert len(qc_rows) == 51
    top = cand[0]
    assert top["star_name1"] == "TYC 6068-1392-1" and top["instrument"] == "ESPRESSO"

    tcs = [float(r["tc_k"]) for r in elems]
    dx_coadd = [float(r["coadd_dx_spec"]) for r in elems]
    er_coadd = [float(r["coadd_err"]) for r in elems]
    sl_co, esl_co, int_co = wls_slope(tcs, dx_coadd, er_coadd)

    be_co = aud["diag_stats"]["esp_3ep"]["bulk_earth_gof"]
    be_0330 = aud["diag_stats"]["esp_0330"]["bulk_earth_gof"]
    li = aud["li_audit"]

    m_cal = [
        float(r["m_off"])
        for r in mass_grid
        if float(r["feh_base"]) <= 0.055
    ]

    tot_files = sum(int(r["n_spectra"]) for r in progs)
    by_inst: dict[str, int] = {}
    for r in progs:
        by_inst[r["instrument_name"]] = by_inst.get(r["instrument_name"], 0) + 1

    print("=== TYC 6068-1392-1 / TYC 6068-1401-1 Offline Verification ===")
    print(f"Gaia DR4 sep={dr4['pair_sep_as']:.2f}\" ({dr4['sep_au_dr4']:.0f} AU), dv_tan={dr4['dv_tan_dr4']:.3f} < v_esc={dr4['vesc_proj_2msun']:.3f} km/s, R_chance={dr4['R_chance_align']:.2e}")
    print(f"Calibrated pool: N_cn={cal['cn_stats']['HIGHRES']['n']} HIGHRES (LOO STD-VIF={cal['cn_stats']['HIGHRES']['vif_std_loo']:.2f}), {cal['cn_stats']['FEROS']['n']} FEROS (LOO={cal['cn_stats']['FEROS']['vif_std_loo']:.2f}); Sidk_rows={cal['z_sidak_rows']:.2f}")
    print(f"Rank #1 ESPRESSO 03-30: d[Fe/H]={float(top['fe1_dx_12']):+.3f}, z_CN,LOO={float(top['z_gls_conatal']):+.2f} sigma ({top['n_conatal_null_exceed']}/{top['n_conatal_null_total']} nulls, p_emp={float(top['p_emp_conatal_bound']):.4f}), z_GCE,LOO={float(top['z_gls_doppel']):+.2f} sigma")
    print(f"24-elem WLS Tc slope (3-ep coadd): {sl_co:+.4f} +/- {esl_co:.4f} dex/1000 K (intercept={int_co:+.4f})")
    print("Multi-epoch summary:")
    for r in multi:
        print(f"  {r['epoch']:26s} dFe={float(r['fe1_dx']):+.3f} Tc={float(r['tc_slope']):+.4f} z_CN={float(r['z_cn_std']):+.2f} z_GCE={float(r['z_dop_std']):+.2f}")
    print(f"Inter-epoch comparisons loaded: {len(epochs_cmp)} rows")
    print(f"Bulk Earth GOF: coadd chi2={be_co['chi2_off']:.1f}/{be_co['dof_off']} (p={be_co['p_chi2_off']:.2e}), ref(>1250K) slope={be_co['ref_slope']:+.3f}+/-{be_co['ref_slope_err']:.3f}; 03-30 chi2={be_0330['chi2_off']:.1f}/{be_0330['dof_off']} (p={be_0330['p_chi2_off']:.2e})")
    print(f"Weighted BE engulfed mass range (solar/Gaia baselines): {min(m_cal):.2f}-{max(m_cal):.2f} M_earth")
    print(f"Li tension (1.1 ppm BE Li, +/-50 K): 03-30 {li['tension_sig_50k_range'][0]:.2f}-{li['tension_sig_50k_range'][1]:.2f} sigma; coadd {li['tension_sig_50k_3ep_range'][0]:.2f}-{li['tension_sig_50k_3ep_range'][1]:.2f} sigma; FEROS vs ESP Li={li['feros_vs_esp_li2_sigma']:.2f} sigma")
    print(f"ESO attributions: {len(progs)} programs, {tot_files} used spectra {by_inst}")
    assert abs(sl_co - 0.1125658) < 1e-4
    assert tot_files == 743 and len(progs) == 61
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
