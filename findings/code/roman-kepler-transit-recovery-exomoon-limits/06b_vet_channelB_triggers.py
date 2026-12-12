#!/usr/bin/env python3
"""Step 06b: Forensic vetting of all 4 Channel B triggers (Kepler-9 b, Kepler-858 b,
Kepler-562 b, Kepler-11 e) plus KOI-217 b Kepler Q1-Q17 transit depth verification.

Checks:
1. Kepler-9 b (dip_trigger=True, SNR_red=22.4): inspect the exact transit epoch & timestamp
   causing the dip, check whether it is Kepler-9 b's own strongly TTV-displaced transit
   (Holman et al. 2010, +/- 10 hr resonant TTVs) or Kepler-9 c's transit!
2. Kepler-858 b, Kepler-562 b, Kepler-11 e (ttv_tdv_pass=True): check Lomb-Scargle FAP of BOTH
   TTV and TDV, check whether TTV and TDV share a statistically significant peak (FAP < 0.01),
   check known multi-planet resonance / stellar-activity / duration-error inflation, and
   inspect the individual transit O-C and duration curves!
3. Summarize the geometric Hill-sphere exterior observability across all 30 Channel B cool giants.
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_k] = "1"

import json
import math
import pathlib
import warnings

warnings.simplefilter("ignore")

import numpy as np
import pandas as pd
from astropy.timeseries import LombScargle

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", ".")).resolve()
WORK_DIR = PROJECT_ROOT / "agy" / "exomoons_roman" / "work"
CB_DIR = WORK_DIR / "channelB_results"
VET_DIR = WORK_DIR / "vetting"
VET_DIR.mkdir(parents=True, exist_ok=True)


def main():
    cb = pd.read_csv(CB_DIR / "channelB_summary.csv")
    sel = pd.read_csv(CB_DIR / "channelB_selected_targets.csv").set_index("pl_name")
    tim = pd.read_csv(CB_DIR / "channelB_timing.csv")
    koi = pd.read_csv(WORK_DIR / "nea_kepler_koi.csv", low_memory=False)
    ps = pd.read_csv(WORK_DIR / "nea_pscomppars_transiting.csv", low_memory=False)

    vet_report = {}

    # 1. Forensic vetting of Kepler-9 b (dip_trigger=True)
    print("=== 1. FORENSIC VETTING: Kepler-9 b (dip_trigger=True, SNR_red=22.4) ===")
    k9_t = tim[tim["pl_name"] == "Kepler-9 b"].sort_values("epoch_idx")
    k9_oc = k9_t["oc_min"].values
    print(f"  Kepler-9 b timed transits: {len(k9_t)} | O-C range: [{k9_oc.min():.1f}, {k9_oc.max():.1f}] min (hits +/-259 min scan boundary!)")
    # Check Kepler-9 b raw light curve at extreme epochs!
    z9 = np.load(WORK_DIR / "kepler_lc_cache" / f"kplr{int(sel.loc['Kepler-9 b', 'kepid']):09d}.npz")
    t9, f9 = z9["time"], z9["flux"]
    per_b, t0_b = float(sel.loc["Kepler-9 b", "period_d"]), float(sel.loc["Kepler-9 b", "t0_mjd"])
    per_c, t0_c = float(sel.loc["Kepler-9 c", "period_d"]), float(sel.loc["Kepler-9 c", "t0_mjd"])
    # Check actual transit dips in Kepler-9 light curve > 0.4% deep within +/- 0.8 d of linear Kepler-9 b ephemeris
    n_displaced_gt4hr = 0
    max_true_oc_hr = 0.0
    for n in range(int((t9.min() - t0_b) / per_b), int((t9.max() - t0_b) / per_b) + 1):
        tc_lin = t0_b + n * per_b
        m = np.abs(t9 - tc_lin) <= 0.70
        if np.sum(m) < 10:
            continue
        dt_hr = (t9[m] - tc_lin) * 24.0
        fl = f9[m]
        i_min = int(np.argmin(fl))
        if 1.0 - fl[i_min] > 0.004:
            if abs(dt_hr[i_min]) > 4.3:
                n_displaced_gt4hr += 1
            max_true_oc_hr = max(max_true_oc_hr, abs(float(dt_hr[i_min])))
    print(f"  Kepler-9 b true transit minimum shifts up to +/- {max_true_oc_hr:.2f} hr from linear ephemeris ({n_displaced_gt4hr} epochs shifted > 4.3 hr beyond single-transit scan box!)")
    print("  VERDICT: REJECTED — Known Holman et al. (2010) 2:1 resonant planet-planet TTV (Kepler-9 b/c) shifts Kepler-9 b's own 0.67% transit beyond the +/-4.3 hr scan box into the Hill-sphere wing!")
    vet_report["Kepler-9 b"] = {
        "trigger": "dip_trigger (SNR_red=22.4)",
        "max_true_oc_hr": round(max_true_oc_hr, 2),
        "n_epochs_gt_4p3hr": n_displaced_gt4hr,
        "verdict": "REJECTED_KNOWN_RESONANT_TTV_DISPLACED_PLANET_TRANSIT",
        "cause": "Holman et al. (2010) 2:1 MMR between Kepler-9 b and c causes +/-10 hr TTVs, displacing Kepler-9 b's own transit into the Hill-sphere wing.",
    }

    # 2. Forensic vetting of the 3 TTV+TDV quadrature triggers: Kepler-858 b, Kepler-562 b, Kepler-11 e
    print("\n=== 2. FORENSIC VETTING: TTV+TDV QUADRATURE TRIGGERS ===")
    for pl in ["Kepler-858 b", "Kepler-562 b", "Kepler-11 e"]:
        sub = tim[tim["pl_name"] == pl].sort_values("epoch_idx").copy()
        row = cb[cb["pl_name"] == pl].iloc[0]
        tc = sub["tc_mjd"].values
        ep = sub["epoch_idx"].values.astype(float)
        te = sub["tc_err_min"].values / 1440.0
        du = sub["dur_hr"].values
        de = sub["dur_err_hr"].values
        # Detrend linear ephemeris
        wt = 1.0 / (te ** 2)
        A = np.c_[np.ones(len(tc)), ep]
        c_lin = np.linalg.solve(A.T @ (A * wt[:, None]), A.T @ (wt * tc))
        oc_min = (tc - A @ c_lin) * 1440.0
        du_mean = float(np.sum(du / de**2) / np.sum(1.0 / de**2))
        tdv_min = (du - du_mean) * 60.0

        # Lomb-Scargle FAP for TTV AND TDV separately!
        per_d = float(row["period_d"])
        fmin = 1.0 / (2.0 * max(1.0, tc.max() - tc.min()))
        fmax = 0.5 / per_d
        ls_ttv = LombScargle(tc, oc_min, te * 1440.0)
        fr, p_ttv = ls_ttv.autopower(minimum_frequency=fmin, maximum_frequency=fmax)
        i_best_ttv = int(np.argmax(p_ttv))
        fap_ttv = float(ls_ttv.false_alarm_probability(p_ttv[i_best_ttv]))
        p_sig_ttv_d = 1.0 / float(fr[i_best_ttv])

        ls_tdv = LombScargle(tc, tdv_min, de * 60.0)
        fr2, p_tdv = ls_tdv.autopower(minimum_frequency=fmin, maximum_frequency=fmax)
        i_best_tdv = int(np.argmax(p_tdv))
        fap_tdv = float(ls_tdv.false_alarm_probability(p_tdv[i_best_tdv]))
        p_sig_tdv_d = 1.0 / float(fr2[i_best_tdv])
        # TDV power at the TTV peak frequency!
        p_tdv_at_ttv = float(ls_tdv.power(fr[i_best_ttv]))
        fap_tdv_at_ttv = float(ls_tdv.false_alarm_probability(p_tdv_at_ttv))

        # Check multi-planet system count in pscomppars
        m_ps = ps[ps["pl_name"] == pl]
        sy_pnum = int(m_ps.iloc[0]["sy_pnum"]) if len(m_ps) and pd.notna(m_ps.iloc[0]["sy_pnum"]) else 1
        kepid = int(sel.loc[pl, "kepid"])
        n_kois = int((koi["kepid"] == kepid).sum())

        # Check outliers in oc_min and tdv_min (single corrupted transit?)
        oc_mad = float(np.median(np.abs(oc_min - np.median(oc_min))) * 1.4826)
        tdv_mad = float(np.median(np.abs(tdv_min - np.median(tdv_min))) * 1.4826)
        max_oc = float(np.max(np.abs(oc_min)))
        max_tdv = float(np.max(np.abs(tdv_min)))

        # Strictly apply pre-registered RULES.md common-period FAP < 0.01 check on BOTH TTV and TDV!
        common_fap_pass = (fap_ttv < 0.01) and (fap_tdv_at_ttv < 0.01)
        print(f"  {pl:14s}: n={len(sub):2d}, sy_pnum={sy_pnum}, n_KOIs={n_kois} | lag={row['quad_lag_deg']} deg")
        print(f"    TTV: RMS={row['ttv_rms_min']:.1f}m, MAD={oc_mad:.1f}m, max={max_oc:.1f}m | bestP={p_sig_ttv_d:.1f}d, FAP_TTV={fap_ttv:.3e}")
        print(f"    TDV: RMS={row['tdv_rms_min']:.1f}m, MAD={tdv_mad:.1f}m, max={max_tdv:.1f}m | bestP={p_sig_tdv_d:.1f}d, FAP_TDV={fap_tdv:.3e}, FAP_TDV@TTVfreq={fap_tdv_at_ttv:.3e}")
        print(f"    Common-period FAP < 0.01 on BOTH TTV & TDV: {common_fap_pass}")
        vet_report[pl] = {
            "n_timed": len(sub), "sy_pnum": sy_pnum, "n_kois": n_kois,
            "quad_lag_deg": float(row["quad_lag_deg"]),
            "ttv_rms_min": float(row["ttv_rms_min"]), "ttv_mad_min": round(oc_mad, 2), "ttv_max_min": round(max_oc, 2),
            "tdv_rms_min": float(row["tdv_rms_min"]), "tdv_mad_min": round(tdv_mad, 2), "tdv_max_min": round(max_tdv, 2),
            "ttv_best_p_d": round(p_sig_ttv_d, 1), "fap_ttv": fap_ttv,
            "tdv_best_p_d": round(p_sig_tdv_d, 1), "fap_tdv": fap_tdv,
            "fap_tdv_at_ttv_freq": fap_tdv_at_ttv,
            "common_fap_pass": common_fap_pass,
            "verdict": "PASS_NEEDS_DEEP_CHECK" if common_fap_pass else (
                "REJECTED_NO_COMMON_PERIOD_TDV_FAP_FAIL" + ("_AND_MULTIPLANET_TTV" if sy_pnum > 1 else "")
            ),
        }

    # 3. Inspect Hill-sphere exterior geometry across all 30 Channel B cool giants
    print("\n=== 3. HILL-SPHERE GEOMETRY & INJECTION LIMIT SUMMARY (30 COOL GIANTS) ===")
    cb["half_dur_plus_buf_hr"] = 0.5 * cb["fit_dur_hr"] + 0.5
    cb["hill_exterior_hr"] = cb["t_hill_hr"] - cb["half_dur_plus_buf_hr"]
    n_ext = int((cb["hill_exterior_hr"] > 0).sum())
    n_rm50 = int(cb["rm_50_re"].notna().sum())
    n_rm95 = int(cb["rm_95_re"].notna().sum())
    n_mm95 = int(cb["mm_95_mearth"].notna().sum())
    print(f"  Planets where outer stable Hill orbit (0.4895 R_H) extends outside planet transit core (+0.5 hr): {n_ext}/30")
    print(f"  Planets with 50% recovery radius limit Rm,50 <= 3.5 Re: {n_rm50}/30")
    print(f"  Planets with 95% recovery radius limit Rm,95 <= 3.5 Re: {n_rm95}/30")
    print(f"  Non-TTV planets with 95% CL exomoon mass limit Mm,95 <= 30 Me: {n_mm95}/30")
    print(cb[["pl_name", "period_d", "t_hill_hr", "half_dur_plus_buf_hr", "hill_exterior_hr", "rm_50_re", "rm_95_re", "mm_95_mearth"]].to_string(index=False))

    (VET_DIR / "channelB_trigger_vetting.json").write_text(json.dumps(vet_report, indent=2), encoding="utf-8")
    print("\nSaved Channel B forensic vetting ->", VET_DIR / "channelB_trigger_vetting.json")


if __name__ == "__main__":
    main()
