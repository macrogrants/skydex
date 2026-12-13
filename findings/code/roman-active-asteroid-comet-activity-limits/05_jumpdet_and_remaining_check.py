#!/usr/bin/env python3
"""Measure exact romancal JUMP_DET (DQ bit 0x0004) core-pixel fractions on representative
trailed vs untrailed moving objects & positive control C/2024 R4, inspect the two remaining
single-exposure 1086 directed-tail cases (53514 & 65372), and compute exact closest approach
of interstellar object 3I/ATLAS (C/2025 N1) & all 2024-2026 comets to Roman commissioning footprints.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import json
import math
import pathlib
import sys
import warnings

warnings.simplefilter("ignore")

import asdf
import numpy as np
import pandas as pd
from astropy.time import Time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comet_utils as cu

WORK = cu.WORK_DIR
TMP_CAL = WORK / "tmp_cal"
TMP_CAL.mkdir(parents=True, exist_ok=True)


def check_jump_det_benchmark():
    """Download L2 _cal.asdf temporarily for 9 benchmark targets, measure exact JUMP_DET (0x0004)
    core pixel fraction inside r <= 4 px and r <= r_in, inspect 53514 & 65372 stamps, and delete _cal.asdf!
    """
    df = pd.read_csv(WORK / "master_coma_measurements.csv")
    r4 = pd.read_csv(WORK / "posctrl_C2024R4_measurements.csv")
    all_df = pd.concat([r4, df], ignore_index=True)

    wanted = [
        ("C/2024 R4 (PANSTARRS) [POSITIVE CONTROL]", "r0108702036001001016_0001"),
        ("658 Asteria (A908 BL)", "r0102005010001001001_0001"),
        ("12697 Verhaeren (1989 SK3)", "r0102003006001002001_0001"),
        ("52128 (4693 P-L)", "r0102003006001005001_0001"),
        ("117447 (2005 AX46)", "r0108303005001003008_0001"),
        ("3026 Sarastro (1977 TA1)", "r0104902002001001001_0002"),
        ("53514 (2000 AS136)", "r0108601001001001006_0001"),
        ("65372 (2002 PX46)", "r0108601001001001006_0001"),
        ("TRK1083_1733", "r0108301001001001001_0017"),
    ]

    rows = []
    for nm, exp in wanted:
        sub = all_df[(all_df["name"] == nm) & (all_df["exp"] == exp)]
        if len(sub) == 0:
            sub = all_df[all_df["name"] == nm].head(1)
        if len(sub) == 0:
            continue
        r = sub.iloc[0]
        prog = int(r["prog"])
        det = str(r["det"]).lower()
        filt = str(r["filt"]).lower()
        stem = f"{r['exp']}_{det}_{filt}"
        cal_key = f"roman/public/{prog:04d}/L2/{stem}_cal.asdf"
        cal_p = TMP_CAL / f"jd_{stem}_cal.asdf"
        try:
            cu.fetch_roman_fast(cal_key, cal_p, retries=2, timeout=180)
            with asdf.open(str(cal_p)) as af:
                ro = af["roman"]
                dq = np.asarray(ro["dq"], dtype=np.uint32)
                img = np.asarray(ro["data"], dtype=np.float32)
                nres = int(ro["meta"]["exposure"].get("nresultants", -1))
                ma_name = str(ro["meta"]["exposure"].get("ma_table_name", ""))
        finally:
            cal_p.unlink(missing_ok=True)

        tx, ty = int(round(float(r["x_pix"]))), int(round(float(r["y_pix"])))
        yy, xx = np.mgrid[-20:21, -20:21]
        rr = np.hypot(xx, yy)
        dq_sub = dq[ty - 20 : ty + 21, tx - 20 : tx + 21]
        img_sub = img[ty - 20 : ty + 21, tx - 20 : tx + 21]
        rin = float(r["r_in_px"])

        m4 = rr <= 4.0
        min_r = rr <= rin
        mout = (rr >= rin + 2.0) & (rr <= 16.0)
        jd_frac_4 = float(np.mean((dq_sub[m4] & 4) > 0))
        jd_frac_in = float(np.mean((dq_sub[min_r] & 4) > 0))
        jd_frac_out = float(np.mean((dq_sub[mout] & 4) > 0))
        sat_frac_4 = float(np.mean((dq_sub[m4] & 2) > 0))
        rows.append({
            "name": nm,
            "prog": prog,
            "exp": str(r["exp"]),
            "det": det,
            "filt": filt,
            "ma_table": ma_name,
            "nresultants": nres,
            "ab_in": round(float(r["ab_in"]), 2),
            "L_trail_px": round(float(r["L_trail_px"]), 2),
            "dG_mot": round(float(r["dG_mot"]), 3),
            "Z_G": round(float(r["Z_G"]), 1),
            "jumpdet_frac_r4": round(jd_frac_4, 3),
            "jumpdet_frac_rin": round(jd_frac_in, 3),
            "jumpdet_frac_outer": round(jd_frac_out, 3),
            "sat_frac_r4": round(sat_frac_4, 3),
        })
        if nm in ("53514 (2000 AS136)", "65372 (2002 PX46)"):
            print(f"\n--- 2D stamp check for {nm} ({stem}, L={r['L_trail_px']}px, dG={r['dG_mot']}) ---", flush=True)
            s25 = img_sub[8:33, 8:33] - np.nanmedian(img_sub[rr >= 16])
            chars = " .:-=+*#%@"
            mx = max(float(np.nanmax(s25)), 1e-6)
            for row_p in s25:
                print("  " + "".join(chars[int(np.clip(math.sqrt(max(0.0, float(v)) / mx) * (len(chars) - 1), 0, len(chars) - 1))] for v in row_p))

    jdf = pd.DataFrame(rows)
    jdf.to_csv(WORK / "jumpdet_benchmark.csv", index=False)
    print("\n=== ROMANCAL JUMP_DET (0x0004) CORE-SUPPRESSION BENCHMARK ===", flush=True)
    print(jdf.to_string(index=False), flush=True)


def check_iso_and_2025_2026_closest():
    """Compute exact closest angular approach of 3I/ATLAS (C/2025 N1) & top 2024-2026 comets to ALL 53 Roman programs."""
    cat = pd.read_parquet(WORK / "channelB_A1_catalog.parquet")
    visits = pd.read_csv(cu.VISIT_INDEX_CSV, low_memory=False)
    visits = visits[visits["exposure_type"] == "WFI_IMAGE"].reset_index(drop=True)
    mjds_day, R_l2_day = cu.get_daily_roman_approx_table(61296, 61386)

    # Check 3I/ATLAS (C/2025 N1), 1I, 2I, and ALL 2025-2026 SBDB comets (channel B_*)
    sub = cat[
        (cat["full_name"].str.contains("2025 N1|Borisov|Oumuamua", case=False, na=False))
        | (cat["channel"].str.startswith("B_") & (cat["first_obs"].astype(str) >= "2025-01-01"))
    ].copy()
    ra_v = np.radians(visits["ra_ref"].values)
    dec_v = np.radians(visits["dec_ref"].values)
    u_v = np.column_stack([np.cos(dec_v) * np.cos(ra_v), np.cos(dec_v) * np.sin(ra_v), np.sin(dec_v)])
    mjd_v = visits["mjd_mid"].values

    out = []
    for _, r in sub.iterrows():
        if pd.isna(r["tp"]) or pd.isna(r["q"]):
            continue
        r0, v0 = cu.elements_to_perihelion_state(np.array([r["q"]]), np.array([r["e"]]), np.array([r["i"]]), np.array([r["om"]]), np.array([r["w"]]))
        t0 = float(r["tp"]) - 2400000.5
        best_sep = 180.0
        best_row = None
        for d_i, day in enumerate(mjds_day):
            mv = np.abs(mjd_v - day) <= 0.6
            if not np.any(mv):
                continue
            rb, _ = cu.kepler_vec(r0, v0, np.array([day - t0]))
            dv = rb[0] - R_l2_day[d_i]
            dl = float(np.linalg.norm(dv))
            u_b = dv / dl
            dots = u_v[mv] @ u_b
            mx_i = int(np.argmax(dots))
            sep = math.degrees(math.acos(max(-1.0, min(1.0, float(dots[mx_i])))))
            if sep < best_sep:
                best_sep = sep
                vr = visits[mv].iloc[mx_i]
                best_row = (int(vr["prog"]), str(vr["visit"]), round(day, 1), round(float(np.linalg.norm(rb[0])), 2), round(dl, 2))
        if best_row:
            out.append({
                "full_name": r["full_name"], "class": r["class"], "e": round(float(r["e"]), 4),
                "first_obs": r["first_obs"], "min_sep_deg": round(best_sep, 2),
                "closest_prog": best_row[0], "closest_visit": best_row[1],
                "mjd": best_row[2], "r_h_au": best_row[3], "delta_au": best_row[4],
            })
    odf = pd.DataFrame(out).sort_values("min_sep_deg").reset_index(drop=True)
    odf.to_csv(WORK / "comets_2025_2026_iso_closest.csv", index=False)
    print("\n=== CLOSEST APPROACHES OF 2025-2026 COMETS & INTERSTELLAR OBJECTS TO ALL 53 ROMAN PROGRAMS ===", flush=True)
    print("Total 2025-2026 comets + ISOs checked:", len(odf), flush=True)
    print("Top 10 closest approaches:", flush=True)
    print(odf.head(10).to_string(index=False), flush=True)
    iso = odf[odf["full_name"].str.contains("2025 N1|Borisov|Oumuamua", case=False, na=False)]
    print("\nInterstellar objects (1I, 2I, 3I/ATLAS = C/2025 N1):", flush=True)
    print(iso.to_string(index=False), flush=True)


if __name__ == "__main__":
    cu.wait_for_load_gate(25.5, label="05_jumpdet")
    check_jump_det_benchmark()
    check_iso_and_2025_2026_closest()
