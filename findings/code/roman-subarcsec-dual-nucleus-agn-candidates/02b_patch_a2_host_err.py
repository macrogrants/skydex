#!/usr/bin/env python3
"""Amendment A2 Re-evaluation: Recompute outer-host centroid uncertainty (`err_host_arcsec`)
using the centrosymmetric opposite-sector uncertainty formula in `roman_pixlib.measure_outer_host_centroid`
for all A2 pin-eligible AGN (`off_pin_host >= 0.11"`) and all control samples, then re-run
Stage 3 cut-flow identically on real AGN and controls and save A2 survivor `.npz` stamps.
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

from collections import defaultdict
import concurrent.futures
import datetime as dt
import math
import pathlib
import sys
from typing import Any

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
MODULE_DIR = HERE.parent
WORK = MODULE_DIR / "work"
STAMPS_A = WORK / "stamps_a"
STAMPS_A.mkdir(parents=True, exist_ok=True)

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from roman_pixlib import (
    LocalEPSF,
    RemoteL2Cal,
    measure_outer_host_centroid,
    tan_offsets_arcsec,
)


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ang_sep_arcsec(ra1, dec1, ra2, dec2) -> float:
    xi, eta = tan_offsets_arcsec(ra2, dec2, float(ra1), float(dec1))
    return float(math.hypot(float(np.ravel(xi)[0]), float(np.ravel(eta)[0])))


def pa_east_of_north_deg(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    xi, eta = tan_offsets_arcsec(ra2, dec2, ra1, dec1)
    return float(math.degrees(math.atan2(float(np.ravel(xi)[0]), float(np.ravel(eta)[0]))) % 360.0)


def main():
    mdf = pd.read_parquet(WORK / "channel_a_measurements.parquet")
    parents = pd.read_parquet(WORK / "agn_parents_covered.parquet")
    p_map = parents.set_index("agn_id")

    # Identify all A2 pin-eligible AGN with off_pin_host >= 0.11" + CID-42 + all controls
    target_ids = set()
    for oid, g in mdf[mdf["kind"] == "agn_nir"].groupby("id"):
        gc = g[(~g["sat_core"]) & (g["tie_n"] >= 6) & (g["tie_rms"] <= 0.035)].sort_values("snr_tot", ascending=False)
        if len(gc) == 0 or not bool(gc.iloc[0]["is_resolved_host"]):
            continue
        if oid not in p_map.index:
            continue
        pm = p_map.loc[oid]
        has_pin = (
            (bool(pm["has_gaia_dr4_agn"]) and float(pm["err_gaia_arcsec"]) <= 0.025 and float(pm.get("gaia_plx_sn", 0.0)) < 3.0 and float(pm.get("gaia_pm_sn", 0.0)) < 3.0)
            or (bool(pm["has_vlass_clean"]) and float(pm["err_vlass_arcsec"]) <= 0.20)
            or (bool(pm["has_chandra"]) and float(pm["err_chandra_arcsec"]) <= 0.25)
        )
        if has_pin and float(gc["off_pin_host_arcsec"].max()) >= 0.11:
            target_ids.add(oid)
    target_ids.add("AGN_10949")  # Blind positive control CID-42

    sub_idx = mdf.index[mdf["id"].isin(target_ids) | mdf["kind"].isin(["ctrl_star", "ctrl_gal"])].tolist()
    frame_groups: dict[tuple[int, str, str, str], list[int]] = defaultdict(list)
    for ridx in sub_idx:
        r = mdf.loc[ridx]
        frame_groups[(int(r["prog"]), str(r["exp"]), str(r["det"]), str(r["filt"]))].append(ridx)

    print(f"[{utc_now()}] Amendment A2: Re-measuring outer host centroid uncertainty across {len(frame_groups)} L2 frames ({len(sub_idx)} rows)...", flush=True)

    def _fetch_one(item):
        (prog, exp, det, filt), idxs = item
        try:
            cal = RemoteL2Cal(prog, exp, det, filt)
            cuts = [(i_r, cal.cutout(float(mdf.loc[i_r, "x_det"]), float(mdf.loc[i_r, "y_det"]), half=32)) for i_r in idxs]
            return (prog, exp, det, filt), cal.epsf_name, cuts, None
        except Exception as exc:
            return (prog, exp, det, filt), None, [], exc

    saved_stamps: dict[str, dict[str, Any]] = defaultdict(dict)
    items = sorted(frame_groups.items())
    updated = 0
    for b0 in range(0, len(items), 30):
        batch = items[b0 : b0 + 30]
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
            for (prog, exp, det, filt), epsf_name, cuts, err_f in ex.map(_fetch_one, batch):
                if err_f is not None:
                    continue
                for ridx, cut in cuts:
                    if cut is None:
                        continue
                    row = mdf.loc[ridx]
                    psf = LocalEPSF(epsf_name, float(row["x_det"]), float(row["y_det"]))
                    hm = measure_outer_host_centroid(cut["data"], cut["err"], cut["dq"], psf, cut["xc"], cut["yc"])
                    if not hm.get("ok") or not np.isfinite(hm.get("err_host_px", float("nan"))):
                        continue
                    ps = float(row["pix_scale"])
                    mdf.at[ridx, "err_host_arcsec"] = round(float(hm["err_host_px"]) * ps, 4)
                    if np.isfinite(hm.get("ann_drift_px", float("nan"))):
                        mdf.at[ridx, "ann_drift_arcsec"] = round(float(hm["ann_drift_px"]) * ps, 4)
                    updated += 1
                    if str(row["kind"]).startswith("agn_"):
                        saved_stamps[str(row["id"])][f"{filt}_{exp}_{det}"] = {
                            "data": cut["data"].astype(np.float32),
                            "err": cut["err"].astype(np.float32),
                            "dq": cut["dq"].astype(np.uint16),
                            "xc": float(cut["xc"]),
                            "yc": float(cut["yc"]),
                            "x1": float(cut["xc"]),
                            "y1": float(cut["yc"]),
                            "x2": float("nan"),
                            "y2": float("nan"),
                            "cx_host": float(hm.get("cx_host", np.nan)),
                            "cy_host": float(hm.get("cy_host", np.nan)),
                        }
        if (b0 + 30) % 180 == 0 or (b0 + 30) >= len(items):
            print(f"  [{utc_now()}] Processed {min(b0 + 30, len(items))}/{len(items)} L2 frames (updated={updated})", flush=True)

    mdf.to_parquet(WORK / "channel_a_measurements.parquet", index=False)

    # Re-evaluate Stage 3 A2 cut-flow identically on real_agn, ctrl_gaia_single_star, ctrl_matched_nonagn_gal
    def eval_a2_sample(sub_nir: pd.DataFrame, sample_label: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        counts: dict[str, Any] = {"channel": "A2_offset_smbh", "sample": sample_label, "N_measured": sub_nir["id"].nunique()}
        a2_pin_ok, a2_off_ok, a2_sig_ok, a2_sym_ok, a2_rep_ok, survivors = [], [], [], [], [], []

        for oid, g in sub_nir.groupby("id"):
            g_clean = g[(~g["sat_core"]) & (g["tie_n"] >= 6) & (g["tie_rms"] <= 0.035)].sort_values("snr_tot", ascending=False)
            if len(g_clean) == 0:
                continue
            lead = g_clean.iloc[0]

            if sample_label == "real_agn":
                if not bool(lead["is_resolved_host"]):
                    continue
                pm = parents.iloc[int(lead["p_idx"])]
                pin_tier = None
                if bool(pm["has_gaia_dr4_agn"]) and float(pm["err_gaia_arcsec"]) <= 0.025 and float(pm.get("gaia_plx_sn", 0.0)) < 3.0 and float(pm.get("gaia_pm_sn", 0.0)) < 3.0:
                    ra_pin, dec_pin, sig_pin = float(pm["ra_gaia"]), float(pm["dec_gaia"]), float(pm["err_gaia_arcsec"])
                    if ang_sep_arcsec(ra_pin, dec_pin, float(lead["ra1"]), float(lead["dec1"])) <= 0.085:
                        pin_tier = "Tier1_GaiaDR4"
                        min_off = 0.12
                if pin_tier is None and bool(pm["has_vlass_clean"]) and float(pm["err_vlass_arcsec"]) <= 0.20:
                    ra_pin, dec_pin, sig_pin = float(pm["ra_vlass"]), float(pm["dec_vlass"]), float(pm["err_vlass_arcsec"])
                    pin_tier = "Tier2_VLASS3GHz"
                    min_off = 0.45
                if pin_tier is None and bool(pm["has_chandra"]) and float(pm["err_chandra_arcsec"]) <= 0.25:
                    ra_pin, dec_pin, sig_pin = float(pm["ra_chandra"]), float(pm["dec_chandra"]), float(pm["err_chandra_arcsec"])
                    pin_tier = "Tier2_ChandraCSC"
                    min_off = 0.45
                if pin_tier is None:
                    continue
            elif sample_label == "ctrl_gaia_single_star":
                ra_pin, dec_pin, sig_pin = float(lead["ra1"]), float(lead["dec1"]), 0.005
                pin_tier = "Ctrl_Star"
                min_off = 0.12
            else:
                if not bool(lead["is_resolved_host"]):
                    continue
                ra_pin, dec_pin, sig_pin = float(lead["ra1"]), float(lead["dec1"]), 0.015
                pin_tier = "Ctrl_GalPeak"
                min_off = 0.12

            a2_pin_ok.append(oid)
            exp_offs = []
            for _, erow in g_clean.iterrows():
                if sample_label == "ctrl_gaia_single_star":
                    off_v = float(erow["off_c1_pin_arcsec"])
                    sig_tot = math.sqrt(0.005 ** 2 + float(erow["tie_rms"]) ** 2)
                    drift_v = 0.0
                else:
                    if not np.isfinite(erow["ra_host"]):
                        continue
                    off_v = ang_sep_arcsec(ra_pin, dec_pin, float(erow["ra_host"]), float(erow["dec_host"]))
                    sig_tot = math.sqrt(sig_pin ** 2 + float(erow["tie_rms"]) ** 2 + float(erow["err_host_arcsec"]) ** 2)
                    drift_v = float(erow["ann_drift_arcsec"])
                exp_offs.append((off_v, off_v / max(sig_tot, 1e-4), sig_tot, drift_v, erow))

            if not exp_offs:
                continue
            off0, snr_off0, sig0, drift0, r0 = exp_offs[0]
            if not (min_off <= off0 <= 1.50):
                continue
            a2_off_ok.append(oid)
            if snr_off0 < 5.0:
                continue
            a2_sig_ok.append(oid)
            if drift0 > 0.35 * off0:
                continue
            a2_sym_ok.append(oid)

            if sample_label == "real_agn":
                good_e = [x for x in exp_offs if x[1] >= 4.0 and abs(x[0] - off0) <= max(0.25 * off0, 0.04)]
                if len(exp_offs) < 2 or len(good_e) < 2:
                    continue
            a2_rep_ok.append(oid)

            pm_d = parents.iloc[int(r0["p_idx"])].to_dict() if int(r0["p_idx"]) >= 0 else {}
            pa_off = pa_east_of_north_deg(float(r0["ra_host"]), float(r0["dec_host"]), ra_pin, dec_pin) if np.isfinite(r0["ra_host"]) else float("nan")
            survivors.append({
                "id": oid,
                "pin_tier": pin_tier,
                "field_id": r0["field_id"],
                "prog": int(r0["prog"]),
                "filt": r0["filt"],
                "n_exp_confirm": len(exp_offs),
                "ra_agn_pin": round(ra_pin, 6),
                "dec_agn_pin": round(dec_pin, 6),
                "ra_host_outer": round(float(r0["ra_host"]), 6) if np.isfinite(r0["ra_host"]) else float("nan"),
                "dec_host_outer": round(float(r0["dec_host"]), 6) if np.isfinite(r0["dec_host"]) else float("nan"),
                "offset_arcsec": round(off0, 4),
                "offset_err_arcsec": round(sig0, 4),
                "offset_snr": round(snr_off0, 2),
                "pa_agn_from_host_deg": round(pa_off, 2) if np.isfinite(pa_off) else float("nan"),
                "ann_drift_arcsec": round(drift0, 4),
                "tie_rms_mas": round(float(r0["tie_rms"]) * 1000.0, 2),
                "ab_tot": round(float(r0["ab_tot"]), 3),
                "f_outer_frac": round(float(r0["f_outer_frac"]), 3),
                "agn_cats": pm_d.get("cats", ""),
                "best_ident": pm_d.get("best_ident", ""),
                "z_best": pm_d.get("z_best", float("nan")),
                "exp_lead": r0["exp"],
                "det_lead": r0["det"],
                "x_det": r0["x_det"],
                "y_det": r0["y_det"],
            })

        counts.update({
            "A2.1_valid_astrom_pin_host": len(a2_pin_ok),
            "A2.1b_offset_0p12_1p50": len(a2_off_ok),
            "A2.2_offset_snr_ge_5": len(a2_sig_ok),
            "A2.3_outer_isophote_sym": len(a2_sym_ok),
            "A2.4_multi_exp_repeat": len(a2_rep_ok),
        })
        return counts, survivors

    c_real, surv_real = eval_a2_sample(mdf[mdf["kind"] == "agn_nir"], "real_agn")
    c_star, surv_star = eval_a2_sample(mdf[mdf["kind"] == "ctrl_star"], "ctrl_gaia_single_star")
    c_gal, surv_gal = eval_a2_sample(mdf[mdf["kind"] == "ctrl_gal"], "ctrl_matched_nonagn_gal")

    cf_old = pd.read_csv(WORK / "channel_a_cutflow.csv")
    cf_a1 = cf_old[cf_old["channel"] == "A1_dual_nucleus"].copy()
    cf_new = pd.concat([cf_a1, pd.DataFrame([c_real, c_star, c_gal])], ignore_index=True)
    cf_new.to_csv(WORK / "channel_a_cutflow.csv", index=False)
    pd.DataFrame(surv_real).to_csv(WORK / "channel_a2_survivors_raw.csv", index=False)

    keep_ids = {s["id"] for s in surv_real} | {"AGN_10949"}
    for sid in keep_ids:
        npz_p = STAMPS_A / f"{sid}.npz"
        if sid in saved_stamps and not npz_p.exists():
            out_d = {}
            for k, v in saved_stamps[sid].items():
                out_d[f"{k}_data"] = v["data"]
                out_d[f"{k}_err"] = v["err"]
                out_d[f"{k}_dq"] = v["dq"]
                out_d[f"{k}_meta"] = np.array([v["xc"], v["yc"], v["x1"], v["y1"], v["x2"], v["y2"], v["cx_host"], v["cy_host"]], dtype=np.float64)
            np.savez_compressed(npz_p, **out_d)

    print(f"\n[{utc_now()}] === UPDATED CHANNEL A CUT-FLOW (WITH AMENDMENT A2) ===", flush=True)
    print(cf_new.to_string(index=False), flush=True)
    print(f"A2 raw real survivors: {len(surv_real)} (star ctrl: {len(surv_star)}, matched non-AGN gal ctrl: {len(surv_gal)})", flush=True)
    cid_m = mdf[(mdf["id"] == "AGN_10949") & (mdf["kind"] == "agn_nir")]
    print("CID-42 (AGN_10949) updated A2 metrics; recovered_in_A2 =", any(s["id"] == "AGN_10949" for s in surv_real))
    if len(cid_m):
        print(cid_m[["exp", "filt", "off_pin_host_arcsec", "err_host_arcsec", "ann_drift_arcsec"]].to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
