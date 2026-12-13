#!/usr/bin/env python3
"""Analyze Roman L4 cross-match results for real radio sources vs 4x displaced-sky null controls.
Computes:
  1. Empirical P_chance(r, mag) from 4x displaced-sky null controls
  2. Blind positive controls (bright radio galaxies/quasars across COSMOS/ELAIS-N1/EDFS/1020/1023/1084)
  3. Channel 1 candidates: Optically dark / IFRS & high-z obscured radio galaxies (real vs 4x null)
  4. Channel 2 candidates: Sub-arcsecond (0.25"-2.0") multi-core radio-loud AGN / lensed radio sources
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import math
import pathlib
import numpy as np
import pandas as pd

WORK_DIR = pathlib.Path(".")
RED_FILTS = ("f158", "f184", "f213")
OPT_FILTS = ("f062", "f087")


def ang_sep_arcsec(ra1, dec1, ra2, dec2):
    a1, d1, a2, d2 = map(math.radians, (float(ra1), float(dec1), float(ra2), float(dec2)))
    s = math.sin((d2 - d1) / 2.0) ** 2 + math.cos(d1) * math.cos(d2) * math.sin((a2 - a1) / 2.0) ** 2
    return math.degrees(2.0 * math.asin(min(1.0, math.sqrt(s)))) * 3600.0


def abmag_to_mJy(abmag: float) -> float:
    return 10.0 ** ((16.4 - float(abmag)) / 2.5)


def search_radius_for_survey(survey: str) -> float:
    if survey == "VLASS":
        return 1.5
    if survey in ("LoTSS", "RACS-mid"):
        return 2.5
    return 3.0


def main():
    mdf = pd.read_csv(WORK_DIR / "radio_master_catalog.csv")
    cov = pd.read_csv(WORK_DIR / "roman_l4_coverage.csv")
    mch = pd.read_csv(WORK_DIR / "roman_l4_matches.csv")

    print(f"Loaded: radio={len(mdf)}, coverage_rows={len(cov)}, match_rows={len(mch)}")

    # Map radio metadata
    rmeta = mdf.set_index("radio_id").to_dict(orient="index")

    # Deduplicate coverage per (point_id, filt)
    cov_pf = cov.groupby(["point_id", "radio_id", "is_null", "filt"]).first().reset_index()
    cov_filts = cov_pf.groupby("point_id")["filt"].apply(set).to_dict()
    cov_progs = cov.groupby("point_id")["prog"].apply(lambda s: ",".join(str(x) for x in sorted(set(s)))).to_dict()

    # Keep only good detections (finite kron_abmag, det_sig >= 5)
    good = mch[(mch["kron_abmag"].notna()) & (mch["kron_abmag"] > 10) & (mch["kron_abmag"] < 30) & (mch["det_sig"] >= 5.0)].copy()

    # 1. Empirical null calibration: background surface density of red sources & optically dark red sources
    red_pts_null = [pid for pid, fs in cov_filts.items() if ("_N" in pid) and (fs & set(RED_FILTS))]
    optred_pts_null = [pid for pid, fs in cov_filts.items() if ("_N" in pid) and (fs & set(RED_FILTS)) and ("f062" in fs)]
    red_pts_real = [pid for pid, fs in cov_filts.items() if ("_N" not in pid) and (fs & set(RED_FILTS))]
    optred_pts_real = [pid for pid, fs in cov_filts.items() if ("_N" not in pid) and (fs & set(RED_FILTS)) and ("f062" in fs)]

    print(f"\nCovered in RED (F158/184/213): real={len(red_pts_real)}, null={len(red_pts_null)}")
    print(f"Covered in F062 + RED:         real={len(optred_pts_real)}, null={len(optred_pts_null)}")

    # Best (closest) match per (point_id, filt)
    best_pf = good.sort_values(["sep_arcsec", "det_sig"], ascending=[True, False]).drop_duplicates(subset=["point_id", "filt"])

    # Compute empirical P_chance(r, m_red < m_cut) from null controls
    null_red = best_pf[(best_pf["is_null"]) & (best_pf["filt"].isin(RED_FILTS))].sort_values("sep_arcsec").drop_duplicates("point_id")
    real_red = best_pf[(~best_pf["is_null"]) & (best_pf["filt"].isin(RED_FILTS))].sort_values("sep_arcsec").drop_duplicates("point_id")

    print("\n=== NULL CONTROL CALIBRATION: P_chance(r, m_red) ===")
    n_null_red = max(1, len(red_pts_null))
    cal_rows = []
    for rad in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
        for mcut in (20.0, 22.0, 23.5, 25.0, 30.0):
            nhit = ((null_red["sep_arcsec"] <= rad) & (null_red["kron_abmag"] <= mcut)).sum()
            rhit = ((real_red["sep_arcsec"] <= rad) & (real_red["kron_abmag"] <= mcut)).sum()
            p_null = nhit / n_null_red
            p_real = rhit / max(1, len(red_pts_real))
            cal_rows.append({"r_arcsec": rad, "m_cut": mcut, "n_null_hit": int(nhit), "n_null_tot": n_null_red,
                             "P_chance_emp": round(p_null, 5), "n_real_hit": int(rhit), "n_real_tot": len(red_pts_real),
                             "P_real": round(p_real, 5)})
            if mcut in (22.0, 25.0):
                print(f"  r<={rad:.1f}\" m<={mcut:4.1f}: real={rhit:4d}/{len(red_pts_real)} ({100*p_real:5.1f}%) | null={nhit:4d}/{n_null_red} ({100*p_null:5.2f}%)")
    pd.DataFrame(cal_rows).to_csv(WORK_DIR / "null_calibration_pchance.csv", index=False)

    # 2. Blind Positive Controls: bright radio sources (S_ref >= 10 mJy) matched within 0.6" (VLASS) or 1.5" (other)
    pos_rows = []
    for r in real_red.itertuples():
        rm = rmeta[r.radio_id]
        max_r = 0.6 if rm["anchor_survey"] == "VLASS" else 1.5
        if rm["S_ref_mJy"] >= 10.0 and r.sep_arcsec <= max_r and r.kron_abmag <= 21.5:
            pos_rows.append({
                "radio_id": r.radio_id, "anchor_survey": rm["anchor_survey"], "anchor_name": rm["anchor_name"],
                "field_id": rm["field_id"], "prog": r.prog, "ra": rm["ra"], "dec": rm["dec"],
                "S_ref_mJy": rm["S_ref_mJy"], "alpha_radio": rm["alpha_radio"],
                "filt": r.filt, "sep_arcsec": r.sep_arcsec, "kron_abmag": r.kron_abmag, "det_sig": r.det_sig,
            })
    pos_df = pd.DataFrame(pos_rows).sort_values("S_ref_mJy", ascending=False)
    pos_df.to_csv(WORK_DIR / "blind_positive_controls.csv", index=False)
    vlass_pos = pos_df[pos_df["anchor_survey"] == "VLASS"]
    print(f"\n=== BLIND POSITIVE CONTROLS ===")
    print(f"Recovered bright (S>=10 mJy, m<=21.5) radio galaxies/QSOs: {len(pos_df)} across {pos_df['prog'].nunique() if len(pos_df) else 0} Roman programs")
    if len(vlass_pos):
        print(f"  VLASS positive controls (n={len(vlass_pos)}): median sep = {vlass_pos['sep_arcsec'].median():.3f}\" (IQR: {vlass_pos['sep_arcsec'].quantile(0.25):.3f}\"-{vlass_pos['sep_arcsec'].quantile(0.75):.3f}\")")
        print(vlass_pos.head(8)[["radio_id", "anchor_name", "prog", "S_ref_mJy", "alpha_radio", "sep_arcsec", "filt", "kron_abmag"]].to_string(index=False))

    # 3. CHANNEL 1 — IFRS / Optically Dark Radio Galaxies (evaluate identically on real & 4x null!)
    # Build per-point summary across filters
    # For each point_id with a red detection inside survey search radius:
    ch1_all = []
    # Index optical matches by point_id for fast lookup
    opt_by_pt = {}
    for r in good[good["filt"].isin(OPT_FILTS)].itertuples():
        opt_by_pt.setdefault(r.point_id, []).append(r)

    red_good = good[(good["filt"].isin(RED_FILTS)) & (good["det_sig"] >= 7.0)].copy()
    # Pick best red match per point_id (closest within search radius, preferring longest wavelength)
    filt_rank = {"f213": 0, "f184": 1, "f158": 2}
    red_good["frank"] = red_good["filt"].map(filt_rank)
    red_good = red_good.sort_values(["sep_arcsec", "frank"]).drop_duplicates(subset=["point_id"])

    for r in red_good.itertuples():
        rm = rmeta[r.radio_id]
        rmax = search_radius_for_survey(rm["anchor_survey"])
        if r.sep_arcsec > rmax:
            continue
        # Flux cut from RULES.md
        s_vlass = rm["S_3GHz_mJy"]
        s_rmid = rm["S_1368MHz_mJy"]
        s_rlow = rm["S_888MHz_mJy"]
        s_lotss = rm["S_144MHz_mJy"]
        pass_flux = (
            (pd.notna(s_vlass) and s_vlass >= 2.0) or
            (pd.notna(s_rmid) and s_rmid >= 5.0) or
            (pd.notna(s_rlow) and s_rlow >= 5.0) or
            (pd.notna(s_lotss) and s_lotss >= 10.0)
        )
        if not pass_flux:
            continue

        s_nir_mJy = abmag_to_mJy(r.kron_abmag)
        # Use highest-frequency radio flux for conservative S_radio / S_NIR ratio
        s_rad = rm["S_ref_mJy"]
        ratio = s_rad / max(s_nir_mJy, 1e-9)
        if ratio < 300.0:  # record >= 300, flag >= 500 as strict RULES.md IFRS
            continue

        # Check F062 / F087 coverage and detection within 1.0" of the red Roman counterpart!
        fs = cov_filts.get(r.point_id, set())
        has_f062_cov = "f062" in fs
        has_f087_cov = "f087" in fs

        f062_mag, f087_mag = np.nan, np.nan
        for om in opt_by_pt.get(r.point_id, []):
            d_opt = ang_sep_arcsec(r.ra_rom, r.dec_rom, om.ra_rom, om.dec_rom)
            if d_opt <= 1.0:
                if om.filt == "f062" and (np.isnan(f062_mag) or om.kron_abmag < f062_mag):
                    f062_mag = om.kron_abmag
                if om.filt == "f087" and (np.isnan(f087_mag) or om.kron_abmag < f087_mag):
                    f087_mag = om.kron_abmag

        # Optically dark condition:
        # Either F062 covered and undetected, OR F062 > 25.0 and (F062 - F_red) > 3.0
        if has_f062_cov:
            opt_dark = np.isnan(f062_mag) or (f062_mag > 25.0 and (f062_mag - r.kron_abmag) > 3.0)
        elif has_f087_cov:
            opt_dark = np.isnan(f087_mag) or (f087_mag > 24.5 and (f087_mag - r.kron_abmag) > 2.5)
        else:
            opt_dark = False  # require Roman optical coverage for primary Channel 1

        if not opt_dark:
            continue

        # Also check how many red bands detected within 0.6" of this Roman position
        red_bands_det = []
        red_mags = {}
        sub_m = good[(good["point_id"] == r.point_id) & (good["filt"].isin(RED_FILTS))]
        for sm in sub_m.itertuples():
            if ang_sep_arcsec(r.ra_rom, r.dec_rom, sm.ra_rom, sm.dec_rom) <= 0.6:
                if sm.filt not in red_mags or sm.kron_abmag < red_mags[sm.filt]:
                    red_mags[sm.filt] = sm.kron_abmag
        red_bands_det = sorted(red_mags.keys())

        ch1_all.append({
            "point_id": r.point_id, "radio_id": r.radio_id, "is_null": r.is_null,
            "anchor_survey": rm["anchor_survey"], "anchor_name": rm["anchor_name"],
            "field_id": rm["field_id"], "progs": cov_progs.get(r.point_id, ""),
            "ra_radio": rm["ra"], "dec_radio": rm["dec"],
            "ra_rom": r.ra_rom, "dec_rom": r.dec_rom, "sep_arcsec": r.sep_arcsec,
            "S_3GHz_mJy": s_vlass, "S_1368MHz_mJy": s_rmid, "S_888MHz_mJy": s_rlow, "S_144MHz_mJy": s_lotss,
            "S_ref_mJy": s_rad, "nu_ref_GHz": rm["nu_ref_GHz"], "alpha_radio": rm["alpha_radio"],
            "red_filt": r.filt, "red_abmag": r.kron_abmag, "red_abmag_err": r.kron_abmag_err,
            "f158_mag": red_mags.get("f158", np.nan), "f184_mag": red_mags.get("f184", np.nan), "f213_mag": red_mags.get("f213", np.nan),
            "n_red_bands": len(red_bands_det),
            "f062_cov": has_f062_cov, "f062_mag": f062_mag, "f087_mag": f087_mag,
            "S_nir_uJy": round(s_nir_mJy * 1e3, 3), "S_rad_to_nir": round(ratio, 1),
            "det_sig": r.det_sig, "fwhm_px": r.fwhm_px, "ellip": r.ellip, "is_extended": r.is_extended,
            "exp": r.exp, "det": r.det, "x_centroid": r.x_centroid, "y_centroid": r.y_centroid,
            "strict_ifrs": ratio >= 500.0,
        })

    ch1_df = pd.DataFrame(ch1_all)
    ch1_real = ch1_df[~ch1_df["is_null"]].copy() if len(ch1_df) else pd.DataFrame()
    ch1_null = ch1_df[ch1_df["is_null"]].copy() if len(ch1_df) else pd.DataFrame()

    # Compute exact empirical P_chance for Channel 1 (strict IFRS, ratio >= 500)
    n_null_optred = max(1, len(optred_pts_null))
    print("\n=== CHANNEL 1: OPTICALLY DARK / IFRS CANDIDATES (REAL vs 4x NULL) ===")
    for label, sub_r, sub_n in [
        ("All optical-dark R>=300", ch1_real, ch1_null),
        ("Strict IFRS R>=500", ch1_real[ch1_real["strict_ifrs"]] if len(ch1_real) else ch1_real, ch1_null[ch1_null["strict_ifrs"]] if len(ch1_null) else ch1_null),
        ("Strict IFRS R>=500 & n_red>=2", ch1_real[(ch1_real["strict_ifrs"]) & (ch1_real["n_red_bands"] >= 2)] if len(ch1_real) else ch1_real,
         ch1_null[(ch1_null["strict_ifrs"]) & (ch1_null["n_red_bands"] >= 2)] if len(ch1_null) else ch1_null),
        ("Strict IFRS R>=500 & VLASS (r<=1.5\")", ch1_real[(ch1_real["strict_ifrs"]) & (ch1_real["anchor_survey"] == "VLASS")] if len(ch1_real) else ch1_real,
         ch1_null[(ch1_null["strict_ifrs"]) & (ch1_null["anchor_survey"] == "VLASS")] if len(ch1_null) else ch1_null),
    ]:
        nr = len(sub_r)
        nn = len(sub_n)
        exp_fp = nn / 4.0
        print(f"  {label:38s}: real={nr:3d} | 4x_null={nn:3d} (expected FP={exp_fp:.2f})")

    if len(ch1_real):
        # Assign per-source empirical P_chance based on null rate of optically dark red sources
        # Surface density of optically dark red sources (m <= 25) from 4x null controls:
        # Each null point searched area pi * rmax^2; compute total area searched by null controls!
        null_area_arcsec2 = 0.0
        for pid in optred_pts_null:
            rid = pid.split("_N")[0]
            rmax = search_radius_for_survey(rmeta[rid]["anchor_survey"])
            null_area_arcsec2 += math.pi * (rmax ** 2)
        sigma_optdark = len(ch1_null) / max(null_area_arcsec2, 1.0)
        ch1_real["P_chance_optdark"] = [round(1.0 - math.exp(-math.pi * (s ** 2) * sigma_optdark), 5) for s in ch1_real["sep_arcsec"]]
        ch1_real = ch1_real.sort_values(["strict_ifrs", "n_red_bands", "S_rad_to_nir"], ascending=[False, False, False])
        ch1_real.to_csv(WORK_DIR / "ch1_ifrs_candidates_raw.csv", index=False)
        print(f"\nEmpirical optically-dark surface density from 4x null: {sigma_optdark:.5f} / arcsec^2")
        print("\nTop 20 Channel 1 IFRS candidates:")
        cols = ["radio_id", "anchor_survey", "progs", "sep_arcsec", "S_ref_mJy", "alpha_radio", "red_filt", "red_abmag", "n_red_bands", "f062_mag", "S_rad_to_nir", "P_chance_optdark"]
        print(ch1_real.head(20)[cols].to_string(index=False))

    # 4. CHANNEL 2 — Sub-Arcsecond Multi-Core Radio-Loud AGN / Lensed Radio Candidates (0.25"-2.0")
    ch2_pairs = []
    # Check each point_id in its best red filter for pairs of L4 sources separated by 0.25"-2.0"
    for (pid, filt), g in good[good["filt"].isin(RED_FILTS)].groupby(["point_id", "filt"]):
        if len(g) < 2:
            continue
        rm = rmeta[g.iloc[0]["radio_id"]]
        rmax = 2.0 if rm["anchor_survey"] == "VLASS" else 2.5
        sub = g[(g["sep_arcsec"] <= rmax) & (g["det_sig"] >= 8.0) & (g["kron_abmag"] <= 24.0)].sort_values("sep_arcsec")
        if len(sub) < 2:
            continue
        # Deduplicate same source across multiple exposures in same filter (within 0.20")
        uniq = []
        for row in sub.itertuples():
            if all(ang_sep_arcsec(row.ra_rom, row.dec_rom, u.ra_rom, u.dec_rom) > 0.20 for u in uniq):
                uniq.append(row)
        if len(uniq) < 2:
            continue
        c1, c2 = uniq[0], uniq[1]
        pair_sep = ang_sep_arcsec(c1.ra_rom, c1.dec_rom, c2.ra_rom, c2.dec_rom)
        if 0.25 <= pair_sep <= 2.0 and abs(c1.kron_abmag - c2.kron_abmag) <= 2.5:
            ch2_pairs.append({
                "point_id": pid, "radio_id": c1.radio_id, "is_null": c1.is_null,
                "anchor_survey": rm["anchor_survey"], "anchor_name": rm["anchor_name"],
                "progs": cov_progs.get(pid, ""), "filt": filt,
                "ra_radio": rm["ra"], "dec_radio": rm["dec"],
                "S_ref_mJy": rm["S_ref_mJy"], "alpha_radio": rm["alpha_radio"],
                "c1_sep": c1.sep_arcsec, "c2_sep": c2.sep_arcsec, "pair_sep_arcsec": round(pair_sep, 3),
                "c1_mag": c1.kron_abmag, "c2_mag": c2.kron_abmag, "dmag": round(abs(c1.kron_abmag - c2.kron_abmag), 3),
                "c1_ra": c1.ra_rom, "c1_dec": c1.dec_rom, "c2_ra": c2.ra_rom, "c2_dec": c2.dec_rom,
                "exp": c1.exp, "det": c1.det,
            })
    ch2_df = pd.DataFrame(ch2_pairs)
    if len(ch2_df):
        # Count how many red filters confirm each pair
        ch2_real = ch2_df[~ch2_df["is_null"]].copy()
        ch2_null = ch2_df[ch2_df["is_null"]].copy()
        n_real_u = ch2_real["point_id"].nunique()
        n_null_u = ch2_null["point_id"].nunique()
        print(f"\n=== CHANNEL 2: 0.25\"-2.0\" MULTI-CORE RADIO PAIRS (REAL vs 4x NULL) ===")
        print(f"  Unique radio sources with 0.25\"-2.0\" pair: real={n_real_u} | 4x_null={n_null_u} (expected FP={n_null_u/4.0:.2f})")
        # Rank by multi-band confirmation, tight pair_sep, and bright radio flux
        nb = ch2_real.groupby("radio_id")["filt"].nunique().rename("n_red_confirm")
        ch2_best = ch2_real.sort_values(["pair_sep_arcsec", "c1_sep"]).drop_duplicates("radio_id").merge(nb, on="radio_id")
        ch2_best = ch2_best.sort_values(["n_red_confirm", "S_ref_mJy"], ascending=[False, False])
        ch2_best.to_csv(WORK_DIR / "ch2_multicore_candidates_raw.csv", index=False)
        print("\nTop 15 Channel 2 multi-core radio-loud candidates:")
        cols2 = ["radio_id", "anchor_survey", "progs", "S_ref_mJy", "alpha_radio", "pair_sep_arcsec", "c1_sep", "c1_mag", "c2_mag", "dmag", "n_red_confirm"]
        print(ch2_best.head(15)[cols2].to_string(index=False))


if __name__ == "__main__":
    main()
