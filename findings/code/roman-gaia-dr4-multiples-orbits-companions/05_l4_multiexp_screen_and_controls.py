#!/usr/bin/env python3
"""Step 5 (Stage A): Multi-exposure Roman L4 catalog companion screen (0.15"-3.50")
across ALL 399 detector-covered Gaia DR4 dynamical hosts (366 novel discovery + 33 blind positive controls),
with 20x displaced-sky chance-alignment controls per host on the exact same detectors.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import math
import pathlib
import time
import numpy as np
import pandas as pd

import sys
sys.path.insert(0, "./code")
from mult_lib import (
    WORK_DIR, ang_sep_arcsec, pos_angle_deg, ab_from_njy,
    make_session, fetch_l4_cat, wait_for_load_gate
)

FILT_PRIORITY = ["f158", "f213", "f129", "f184", "f146", "f106", "f087", "f062"]


def select_exposures_for_hosts(cov: pd.DataFrame, max_per_filt: int = 3, max_total: int = 8) -> pd.DataFrame:
    """Pick up to max_per_filt dithered exposures per filter (up to max_total per host),
    preferring NIR bands and spreading across visits/dithers.
    """
    keep_rows = []
    for sid, g in cov.groupby("source_id"):
        if g["exp"].nunique() < 2:
            continue
        chosen = []
        # Sort filters by priority
        avail_filts = sorted(
            g["filt"].unique(),
            key=lambda f: FILT_PRIORITY.index(f) if f in FILT_PRIORITY else 99
        )
        for f in avail_filts:
            gf = g[g["filt"] == f].sort_values("start")
            # Take up to max_per_filt evenly spaced exposures
            if len(gf) <= max_per_filt:
                sub = gf
            else:
                idx = np.linspace(0, len(gf) - 1, max_per_filt).round().astype(int)
                sub = gf.iloc[idx]
            chosen.append(sub)
            if sum(len(x) for x in chosen) >= max_total:
                break
        if chosen:
            c_df = pd.concat(chosen, ignore_index=True).head(max_total)
            keep_rows.append(c_df)
    return pd.concat(keep_rows, ignore_index=True)


def main():
    wait_for_load_gate(25.5, label="stageA_l4")
    hosts = pd.read_csv(WORK_DIR / "hosts_on_detectors.csv")
    hosts = hosts[hosts["n_det_exps"] >= 2].reset_index(drop=True)
    cov = pd.read_parquet(WORK_DIR / "host_detector_exposures.parquet")
    cov = cov[cov["source_id"].isin(set(hosts["source_id"]))].copy()

    plan = select_exposures_for_hosts(cov, max_per_filt=3, max_total=8)
    unique_files = plan[["prog", "exp", "det", "filt"]].drop_duplicates().reset_index(drop=True)
    print(f"Stage A L4 screen: {hosts['source_id'].nunique()} hosts, {len(plan)} host-exposures, {len(unique_files)} unique L4 parquet files")

    host_map = hosts.set_index("source_id").to_dict(orient="index")
    sess = make_session()
    rng = np.random.default_rng(20261213)

    det_rows = []       # host & neighbor detections per exposure
    host_pix_rows = []  # exact (x, y, flux) of every host per exposure
    ctrl_rows = []      # displaced-sky control detections (20 offsets per host-exposure)

    t0 = time.time()
    n_ok = 0
    n_miss = 0
    # Group plan by unique L4 file so each parquet is downloaded ONCE
    for fi, ((prog, exp, det, filt), grp) in enumerate(plan.groupby(["prog", "exp", "det", "filt"]), 1):
        if fi % 50 == 0:
            wait_for_load_gate(25.5, label="stageA_l4")
            print(f"  [{fi}/{len(unique_files)}] ok={n_ok} miss={n_miss} dets={len(det_rows)} elapsed={time.time()-t0:.0f}s", flush=True)

        cat = fetch_l4_cat(sess, int(prog), str(exp), int(det), str(filt))
        if cat is None or len(cat) == 0:
            n_miss += 1
            continue
        n_ok += 1

        # Identify coordinate & flux columns
        ra_c = "ra_psf" if "ra_psf" in cat.columns else "ra_centroid"
        dec_c = "dec_psf" if "dec_psf" in cat.columns else "dec_centroid"
        x_c = "x_psf" if "x_psf" in cat.columns else "x_centroid"
        y_c = "y_psf" if "y_psf" in cat.columns else "y_centroid"
        f_c = "psf_flux" if "psf_flux" in cat.columns else "kron_flux"
        fe_c = "psf_flux_err" if "psf_flux_err" in cat.columns else ("kron_flux_err" if "kron_flux_err" in cat.columns else None)
        sharp_c = "sharpness" if "sharpness" in cat.columns else None
        flag_c = "image_flags" if "image_flags" in cat.columns else None

        ra_arr = cat[ra_c].astype(float).values
        dec_arr = cat[dec_c].astype(float).values
        x_arr = cat[x_c].astype(float).values
        y_arr = cat[y_c].astype(float).values
        fl_arr = cat[f_c].astype(float).values
        fle_arr = cat[fe_c].astype(float).values if fe_c else np.full(len(cat), np.nan)
        sh_arr = cat[sharp_c].astype(float).values if sharp_c else np.full(len(cat), np.nan)
        fg_arr = cat[flag_c].values if flag_c else np.zeros(len(cat), dtype=int)

        valid_m = np.isfinite(ra_arr) & np.isfinite(dec_arr) & np.isfinite(x_arr) & np.isfinite(y_arr)
        ra_arr, dec_arr = ra_arr[valid_m], dec_arr[valid_m]
        x_arr, y_arr = x_arr[valid_m], y_arr[valid_m]
        fl_arr, fle_arr = fl_arr[valid_m], fle_arr[valid_m]
        sh_arr, fg_arr = sh_arr[valid_m], fg_arr[valid_m]

        for r in grp.itertuples(index=False):
            sid = int(r.source_id)
            hm = host_map[sid]
            hra, hdec = float(hm["ra_2026p75"]), float(hm["dec_2026p75"])
            cosd = math.cos(math.radians(hdec))

            # Fast box prefilter (10 arcsec)
            dra = (ra_arr - hra) * cosd * 3600.0
            ddec = (dec_arr - hdec) * 3600.0
            box = (np.abs(dra) <= 6.0) & (np.abs(ddec) <= 6.0)
            idx_box = np.where(box)[0]
            if len(idx_box) == 0:
                continue

            seps = ang_sep_arcsec(hra, hdec, ra_arr[idx_box], dec_arr[idx_box])
            i_min = int(np.argmin(seps))
            host_sep = float(seps[i_min])
            host_idx = int(idx_box[i_min])
            if host_sep > 1.2:
                # Host itself not in L4 (maybe saturated core); still record nearest or skip host_pix
                hx, hy = np.nan, np.nan
                h_ab = np.nan
                h_ra_obs, h_dec_obs = hra, hdec
            else:
                hx, hy = float(x_arr[host_idx]), float(y_arr[host_idx])
                h_ab = ab_from_njy(float(fl_arr[host_idx]))
                h_ra_obs, h_dec_obs = float(ra_arr[host_idx]), float(dec_arr[host_idx])
                host_pix_rows.append({
                    "source_id": sid, "prog": int(prog), "exp": str(exp), "det": int(det),
                    "filt": str(filt), "start": str(r.start), "exptime": float(r.exptime),
                    "roll_ref": float(r.roll_ref), "x": hx, "y": hy,
                    "ra_obs": h_ra_obs, "dec_obs": h_dec_obs, "host_sep_gaia": round(host_sep, 4),
                    "host_ab": round(h_ab, 3) if math.isfinite(h_ab) else np.nan,
                    "host_flux_nJy": float(fl_arr[host_idx]),
                })

            # Measure neighbors 0.15" - 3.50" from host position (h_ra_obs, h_dec_obs)
            seps_obs = ang_sep_arcsec(h_ra_obs, h_dec_obs, ra_arr[idx_box], dec_arr[idx_box])
            for k_loc, cat_i in enumerate(idx_box):
                if host_sep <= 1.2 and cat_i == host_idx:
                    continue
                sep_a = float(seps_obs[k_loc])
                if 0.15 <= sep_a <= 3.50:
                    fl = float(fl_arr[cat_i])
                    fle = float(fle_arr[cat_i])
                    snr = fl / fle if (math.isfinite(fl) and math.isfinite(fle) and fle > 0) else np.nan
                    ab = ab_from_njy(fl)
                    pa = pos_angle_deg(h_ra_obs, h_dec_obs, float(ra_arr[cat_i]), float(dec_arr[cat_i]))
                    det_rows.append({
                        "source_id": sid, "prog": int(prog), "exp": str(exp), "det": int(det),
                        "filt": str(filt), "start": str(r.start),
                        "comp_ra": float(ra_arr[cat_i]), "comp_dec": float(dec_arr[cat_i]),
                        "comp_x": float(x_arr[cat_i]), "comp_y": float(y_arr[cat_i]),
                        "sep_arcsec": round(sep_a, 4), "pa_deg": round(pa, 2),
                        "comp_flux_nJy": fl, "comp_ab": round(ab, 3) if math.isfinite(ab) else np.nan,
                        "comp_snr": round(snr, 2) if math.isfinite(snr) else np.nan,
                        "sharpness": round(float(sh_arr[cat_i]), 3) if math.isfinite(sh_arr[cat_i]) else np.nan,
                        "image_flags": int(fg_arr[cat_i]),
                        "host_ab": round(h_ab, 3) if math.isfinite(h_ab) else np.nan,
                    })

            # 20 displaced-sky controls (20"-60" offset in pixels on the same detector)
            if math.isfinite(hx) and math.isfinite(hy):
                for ci in range(20):
                    ang = rng.uniform(0, 2 * math.pi)
                    rad_px = rng.uniform(180.0, 540.0)  # 20"-60"
                    cx = np.clip(hx + rad_px * math.cos(ang), 60.0, 4028.0)
                    cy = np.clip(hy + rad_px * math.sin(ang), 60.0, 4028.0)
                    dpx = np.hypot(x_arr - cx, y_arr - cy)
                    # 0.15" - 3.50" in native 0.11"/px is 1.36 - 31.82 px
                    m_c = (dpx >= 1.36) & (dpx <= 31.82)
                    if np.any(m_c):
                        for ci_idx in np.where(m_c)[0]:
                            ab_c = ab_from_njy(float(fl_arr[ci_idx]))
                            if math.isfinite(ab_c):
                                ctrl_rows.append({
                                    "source_id": sid, "exp": str(exp), "filt": str(filt),
                                    "ctrl_id": ci, "sep_arcsec": round(float(dpx[ci_idx]) * 0.11, 3),
                                    "comp_ab": round(ab_c, 3),
                                })

    print(f"Done! L4 files ok={n_ok}, miss={n_miss}, host_pix={len(host_pix_rows)}, raw_dets={len(det_rows)}, ctrl_hits={len(ctrl_rows)}")
    df_hp = pd.DataFrame(host_pix_rows)
    df_det = pd.DataFrame(det_rows)
    df_ctrl = pd.DataFrame(ctrl_rows)

    df_hp.to_parquet(WORK_DIR / "stageA_host_pixels.parquet", index=False)
    df_det.to_parquet(WORK_DIR / "stageA_raw_neighbors.parquet", index=False)
    df_ctrl.to_parquet(WORK_DIR / "stageA_displaced_controls.parquet", index=False)

    # Aggregate multi-exposure confirmed neighbors (>= 2 independent exposures within 0.15")
    cand_rows = []
    if len(df_det):
        for sid, g in df_det.groupby("source_id"):
            # Cluster detections on sky within 0.18"
            used = np.zeros(len(g), dtype=bool)
            g = g.reset_index(drop=True)
            hm = host_map[sid]
            # Local background density from displaced controls for this host
            c_sub = df_ctrl[df_ctrl["source_id"] == sid] if len(df_ctrl) else pd.DataFrame()
            n_ctrl_exp = max(1, df_hp[df_hp["source_id"] == sid]["exp"].nunique()) * 20

            for i in range(len(g)):
                if used[i]:
                    continue
                seps_i = ang_sep_arcsec(g["comp_ra"].iloc[i], g["comp_dec"].iloc[i], g["comp_ra"].values, g["comp_dec"].values)
                m_cl = (~used) & (seps_i <= 0.18)
                used[m_cl] = True
                cl = g[m_cl]
                n_exps = cl["exp"].nunique()
                if n_exps < 2:
                    continue
                med_sep = float(cl["sep_arcsec"].median())
                med_pa = float(cl["pa_deg"].median())
                med_ab = float(cl["comp_ab"].median())
                med_snr = float(cl["comp_snr"].median())
                filts = sorted(cl["filt"].unique())
                # Filter-wise median AB mag
                f_mags = {f: round(float(cl[cl["filt"] == f]["comp_ab"].median()), 3) for f in filts}
                # Empirical P_chance from displaced-sky controls (sources <= med_ab + 0.5 mag within 3.5")
                if len(c_sub):
                    n_bg = int((c_sub["comp_ab"] <= med_ab + 0.5).sum())
                    # Density per sq arcsec: each control circle has area pi * (3.5^2 - 0.15^2) = 38.414 arcsec^2
                    sigma_bg = n_bg / (n_ctrl_exp * math.pi * (3.5**2 - 0.15**2))
                else:
                    sigma_bg = 0.0
                p_chance = 1.0 - math.exp(-math.pi * (med_sep ** 2) * sigma_bg)

                dist_pc = float(hm["dist_pc"]) if math.isfinite(hm["dist_pc"]) else np.nan
                a_proj_au = med_sep * dist_pc if math.isfinite(dist_pc) else np.nan
                abs_ab = med_ab - 5.0 * math.log10(dist_pc / 10.0) if (math.isfinite(dist_pc) and dist_pc > 0) else np.nan

                cand_rows.append({
                    "source_id": int(sid),
                    "catalogs": hm["catalogs"],
                    "solution_type": hm["solution_type"],
                    "in_nss_resolved_pair": bool(hm["in_nss_resolved_pair"]),
                    "host_g": round(float(hm["phot_g_mean_mag"]), 2) if math.isfinite(hm["phot_g_mean_mag"]) else np.nan,
                    "host_bp_rp": round(float(hm["bp_rp"]), 2) if math.isfinite(hm["bp_rp"]) else np.nan,
                    "parallax": round(float(hm["parallax"]), 3) if math.isfinite(hm["parallax"]) else np.nan,
                    "dist_pc": round(dist_pc, 1) if math.isfinite(dist_pc) else np.nan,
                    "pm_tot": round(float(hm["pm_tot"]), 1),
                    "accel_tot": round(float(hm["accel_tot"]), 3),
                    "significance": round(float(hm["significance"]), 1) if math.isfinite(hm["significance"]) else np.nan,
                    "comp_ra": round(float(cl["comp_ra"].median()), 6),
                    "comp_dec": round(float(cl["comp_dec"].median()), 6),
                    "sep_arcsec": round(med_sep, 3),
                    "pa_deg": round(med_pa, 1),
                    "a_proj_au": round(a_proj_au, 1) if math.isfinite(a_proj_au) else np.nan,
                    "n_exps": int(n_exps),
                    "n_filts": len(filts),
                    "filts": ",".join(filts),
                    "comp_ab_med": round(med_ab, 3),
                    "comp_abs_ab": round(abs_ab, 2) if math.isfinite(abs_ab) else np.nan,
                    "comp_snr_med": round(med_snr, 1) if math.isfinite(med_snr) else np.nan,
                    "sharpness_med": round(float(cl["sharpness"].median()), 3) if cl["sharpness"].notna().any() else np.nan,
                    "p_chance": round(p_chance, 5),
                    "progs": ",".join(str(x) for x in sorted(cl["prog"].unique())),
                    "filt_mags": str(f_mags),
                })

    df_cand = pd.DataFrame(cand_rows)
    if len(df_cand):
        df_cand = df_cand.sort_values(["in_nss_resolved_pair", "p_chance", "sep_arcsec"]).reset_index(drop=True)
    df_cand.to_csv(WORK_DIR / "stageA_multiexp_candidates.csv", index=False)

    print("\n=== STAGE A MULTI-EXPOSURE L4 SUMMARY ===")
    print(f"Total hosts with L4 pixel positions: {df_hp['source_id'].nunique()}")
    print(f"Total >=2-exp neighbor detections (0.15\"-3.50\"): {len(df_cand)}")
    if len(df_cand):
        pos_ctrl = df_cand[df_cand["in_nss_resolved_pair"]]
        novel = df_cand[~df_cand["in_nss_resolved_pair"]]
        print(f"  Blind positive controls recovered (in nss_resolved_pair): {pos_ctrl['source_id'].nunique()} / {hosts['in_nss_resolved_pair'].sum()}")
        print(f"  Novel discovery pool neighbor detections: {len(novel)} around {novel['source_id'].nunique()} hosts")
        print(f"    with P_chance < 0.01: {(novel['p_chance'] < 0.01).sum()}")
        print(f"    with P_chance < 0.05: {(novel['p_chance'] < 0.05).sum()}")
        print(f"    with sep < 1.5\" & P_chance < 0.01: {((novel['sep_arcsec'] < 1.5) & (novel['p_chance'] < 0.01)).sum()}")
        print(f"    with >=2 filters & P_chance < 0.05: {((novel['n_filts'] >= 2) & (novel['p_chance'] < 0.05)).sum()}")


if __name__ == "__main__":
    main()
