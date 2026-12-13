#!/usr/bin/env python3
"""02b_vet_channel_d_ellipsoidal.py: Execute pre-registered Cut D3 (Contact-Binary, Roche-Lobe
Overflow, Odd-Harmonic Grazing-Eclipse, IPD Blend, and Catalogued Eclipsing-Binary Veto)
symmetrically across REAL and CTRL_1..4 on the 30 Cut-D2 passers in
work/channel_D_ellipsoidal_in_roman.csv, and append D3 to work/cut_flow_real_vs_ctrl.csv.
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

import csv
import io
import json
import math
import re
from typing import Any

import numpy as np
import pandas as pd
import requests

from bh_lib import (
    GENERIC_UA,
    PM_MASS,
    PM_MG,
    PM_RAD,
    PM_TEFF,
    WORK_DIR,
    tap_adql_csv,
    wait_for_load_gate,
)

VIZIER_CFA = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
SAMPLES = ["REAL", "CTRL_1", "CTRL_2", "CTRL_3", "CTRL_4"]


def parse_h6(s: Any) -> np.ndarray | None:
    if not isinstance(s, str) or not s.strip():
        return None
    nums = re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", s)
    return np.array([float(x) for x in nums[:6]], float) if len(nums) >= 6 else None


def eggleton_rl1_over_a(q_m2_over_m1: float) -> float:
    q = max(float(q_m2_over_m1), 1e-3)
    q13 = q ** (1.0 / 3.0)
    qm23 = q ** (-2.0 / 3.0)
    return (0.49 * qm23) / (0.6 * qm23 + math.log(1.0 + q13))


def check_vsx_eb(sess: requests.Session, ra: float, dec: float, rad_as: float = 5.0) -> str:
    """Return VSX variable type if classified in AAVSO VSX within rad_as, else ''."""
    try:
        r = sess.get(
            VIZIER_CFA,
            params={"-source": "B/vsx/vsx", "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": f"{rad_as:.1f}", "-out": "Name,Type,Period", "-out.max": "3"},
            timeout=15,
        )
        if r.status_code != 200:
            return ""
        lines = [ln for ln in r.text.splitlines() if ln.strip() and not ln.startswith("#") and not ln.startswith("-")]
        for ln in lines[2:]:
            parts = [x.strip() for x in ln.split("\t")]
            if len(parts) >= 2 and parts[1] and parts[1] != "Type":
                return f"{parts[0]}({parts[1]})"
        return ""
    except Exception:
        return ""


def main() -> None:
    wait_for_load_gate(25.5, label="02b_vet_channel_d")
    p_d = WORK_DIR / "channel_D_ellipsoidal_in_roman.csv"
    df = pd.read_csv(p_d, dtype={"source_id": np.int64})
    d2 = df[df["pass_D2"] == True].copy().reset_index(drop=True)
    print(f"[02b_vet_channel_d] Evaluating Cut D3 on {len(d2)} Cut-D2 passers across REAL + CTRL_1..4...", flush=True)

    sids = sorted(set(d2["source_id"].astype(np.int64).tolist()))
    id_sql = ", ".join(str(x) for x in sids)

    # Check schemas for vari_eclipsing_binary and ap_xp columns
    schemas = json.loads((WORK_DIR / "gaia_dr4_schemas.json").read_text())
    has_veb = "gaiadr4.vari_eclipsing_binary" in schemas.get("key_table_schemas", {}) or any(
        t.get("table_name") == "gaiadr4.vari_eclipsing_binary" for t in schemas.get("all_gaiadr4_tables", [])
    )

    ap_rows = tap_adql_csv(
        f"SELECT source_id, teff_gspphot, logg_gspphot, ag_gspphot, abp_gspphot, arp_gspphot, radius_gspphot, mass_flame, radius_flame "
        f"FROM gaiadr4.ap_xp WHERE source_id IN ({id_sql})"
    ) if sids else []
    ap_map = {int(r["source_id"]): r for r in ap_rows}

    eb_set: set[int] = set()
    if has_veb and sids:
        try:
            eb_rows = tap_adql_csv(f"SELECT source_id FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({id_sql})")
            eb_set = {int(r["source_id"]) for r in eb_rows}
        except Exception:
            pass

    sess = requests.Session()
    sess.headers["User-Agent"] = GENERIC_UA

    vet_rows = []
    d3_counts = {s: 0 for s in SAMPLES}
    for r in d2.to_dict(orient="records"):
        sid = int(r["source_id"])
        ap = ap_map.get(sid, {})
        per_d = float(r["period"])
        plx_zp = max(float(r["parallax"]) + 0.025, 0.05)
        gmag = float(r["phot_g_mean_mag"])
        ag = float(ap["ag_gspphot"]) if ap.get("ag_gspphot") not in (None, "", "nan") else 0.0
        mg0 = gmag - max(0.0, ag) + 5.0 * math.log10(plx_zp) - 10.0

        # Primary radius & mass estimate
        r1_cat = None
        for rk in ("radius_flame", "radius_gspphot"):
            if ap.get(rk) not in (None, "", "nan"):
                r1_cat = float(ap[rk])
                break
        m1_cat = float(ap["mass_flame"]) if ap.get("mass_flame") not in (None, "", "nan") else None

        m1_pm = float(np.interp(mg0, PM_MG[::-1], PM_MASS[::-1]))
        r1_pm = float(np.interp(m1_pm, PM_MASS, PM_RAD))
        # If star is much brighter than ZAMS (evolved subgiant/giant, M_G0 < 3.5), estimate R1 from (M_G0, Teff)
        teff = float(ap["teff_gspphot"]) if ap.get("teff_gspphot") not in (None, "", "nan") else float(np.interp(m1_pm, PM_MASS, PM_TEFF))
        # Bolometric luminosity approx from M_G0 relative to Sun (M_G_sun = 4.67, Teff_sun = 5772 K)
        r1_lum = (10.0 ** (-0.2 * (mg0 - 4.67))) * ((5772.0 / max(teff, 3000.0)) ** 2)

        m1_est = m1_cat if (m1_cat and m1_cat > 0.1) else (1.1 if mg0 < 3.0 else m1_pm)
        r1_est = r1_cat if (r1_cat and r1_cat > 0.1) else max(r1_pm, 0.85 * r1_lum)

        q_f = max(float(r["q_min_flux"]), 1.0)
        p_yr = per_d / 365.25
        a_tot_rsun = (((m1_est * (1.0 + q_f)) * (p_yr ** 2)) ** (1.0 / 3.0)) * 215.032
        rl1_rsun = a_tot_rsun * eggleton_rl1_over_a(q_f)
        roche_fill = r1_est / max(rl1_rsun, 1e-4)

        # Harmonic eclipse / odd-asymmetry diagnostics
        h6 = parse_h6(r.get("harmonic_model_params_g"))
        if h6 is not None:
            a1_amp = math.hypot(h6[0], h6[3])
            a2_amp = max(math.hypot(h6[1], h6[4]), 1e-6)
            a3_amp = math.hypot(h6[2], h6[5])
            odd1_rat = a1_amp / a2_amp
            odd3_rat = a3_amp / a2_amp
        else:
            odd1_rat = odd3_rat = 0.0

        ipd_harm = float(r["ipd_gof_harmonic_amplitude"]) if pd.notna(r.get("ipd_gof_harmonic_amplitude")) else 0.0
        in_gaia_eb = sid in eb_set
        vsx_hit = check_vsx_eb(sess, float(r["ra"]), float(r["dec"]), 5.0)
        is_vsx_eb = any(tok in vsx_hit.upper() for tok in ("EW", "EB", "EA", "EC", "ESD", "ED", "ECLIP"))

        reasons = []
        if per_d < 0.35:
            reasons.append(f"ULTRASHORT_W_UMA_PERIOD({per_d:.3f}d<0.35d)")
        if roche_fill > 1.05:
            reasons.append(f"ROCHE_OVERFLOW(R1/RL1={roche_fill:.2f}>1.05)")
        if ipd_harm > 0.15:
            reasons.append(f"IPD_BLEND_ELONGATION(ipd_harm={ipd_harm:.2f}>0.15)")
        if odd1_rat > 0.25 or odd3_rat > 0.12:
            reasons.append(f"ECLIPSE_HARMONIC_ASYM(a1/a2={odd1_rat:.2f},a3/a2={odd3_rat:.2f})")
        if in_gaia_eb:
            reasons.append("IN_GAIA_DR4_VARI_ECLIPSING_BINARY")
        if is_vsx_eb:
            reasons.append(f"VSX_ECLIPSING_BINARY({vsx_hit})")

        pass_d3 = len(reasons) == 0
        if pass_d3:
            d3_counts[str(r["sample"])] += 1

        rec = dict(r)
        rec["mg0_est"] = round(mg0, 3)
        rec["teff_est_k"] = round(teff, 0)
        rec["m1_est_msun"] = round(m1_est, 3)
        rec["r1_est_rsun"] = round(r1_est, 3)
        rec["rl1_rsun"] = round(rl1_rsun, 3)
        rec["roche_fill_factor"] = round(roche_fill, 3)
        rec["odd1_over_a2"] = round(odd1_rat, 3)
        rec["odd3_over_a2"] = round(odd3_rat, 3)
        rec["in_gaia_vari_eb"] = in_gaia_eb
        rec["vsx_match"] = vsx_hit
        rec["pass_D3"] = pass_d3
        rec["veto_reasons_D3"] = ";".join(reasons) if reasons else "PASS_D3"
        vet_rows.append(rec)

    out_df = pd.DataFrame(vet_rows)
    if len(out_df):
        out_df["source_id"] = pd.array([int(x["source_id"]) for x in vet_rows], dtype="int64")
    out_df.to_csv(WORK_DIR / "channel_D_d3_vetted.csv", index=False)

    ctrl_vals = [d3_counts[f"CTRL_{k}"] for k in (1, 2, 3, 4)]
    print(
        f"  [D_ELLIPSOIDAL:D3] REAL={d3_counts['REAL']:5d} | CTRL_mean={np.mean(ctrl_vals):7.2f} +- {np.std(ctrl_vals, ddof=1):5.2f} "
        f"(4x={sum(ctrl_vals):5d}) | Contact/Roche-overflow, IPD-blend, eclipse-harmonic & Gaia/VSX EB veto",
        flush=True,
    )

    # Update cut_flow_real_vs_ctrl.csv if present
    cf_p = WORK_DIR / "cut_flow_real_vs_ctrl.csv"
    if cf_p.exists():
        cf = pd.read_csv(cf_p)
        cf = cf[~((cf["channel"] == "D_ELLIPSOIDAL") & (cf["cut_id"] == "D3"))].copy()
        d3_row = pd.DataFrame([{
            "channel": "D_ELLIPSOIDAL",
            "cut_id": "D3",
            "description": "Contact/Roche-overflow (R1/RL1<=1.05, P>=0.35d), ipd_harm<=0.15, odd-harmonic & Gaia/VSX EB veto",
            "REAL": d3_counts["REAL"],
            "CTRL_mean": round(float(np.mean(ctrl_vals)), 2),
            "CTRL_std": round(float(np.std(ctrl_vals, ddof=1)), 2),
            "CTRL_sum_4x": int(sum(ctrl_vals)),
            "CTRL_1": d3_counts["CTRL_1"],
            "CTRL_2": d3_counts["CTRL_2"],
            "CTRL_3": d3_counts["CTRL_3"],
            "CTRL_4": d3_counts["CTRL_4"],
        }])
        cf = pd.concat([cf, d3_row], ignore_index=True)
        cf.to_csv(cf_p, index=False)

    real_d3 = [x for x in vet_rows if x["sample"] == "REAL" and x["pass_D3"]]
    print(f"  REAL Cut-D3 survivors: {len(real_d3)}", flush=True)
    for x in real_d3:
        print(f"    Gaia DR4 {x['source_id']} | progs={x['progs']} ({x['filts']}) | P={x['period']:.4f}d | G={x['phot_g_mean_mag']:.2f} | q_flux={x['q_min_flux']:.2f} (1s={x['q_min_1sigma_flux']:.2f}) | fill={x['roche_fill_factor']:.2f} | VSX='{x['vsx_match']}'", flush=True)


if __name__ == "__main__":
    main()
