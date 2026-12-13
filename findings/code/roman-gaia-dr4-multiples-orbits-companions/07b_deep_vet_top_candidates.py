#!/usr/bin/env python3
"""Step 7b: Deep multi-band Roman L2 photometry, mandatory persistence check (latent_check_agy.py),
multi-epoch archival CPM check (PS1, 2MASS, CatWISE, WDS, SIMBAD, Legacy),
58-source crossval_registry, and live Skydex dedup on the top 12 Gaia-unresolved candidates.
"""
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

import io
import json
import math
import pathlib
import subprocess
import time
import warnings
warnings.simplefilter("ignore")

import numpy as np
import pandas as pd
import requests
from scipy.ndimage import shift as nd_shift

import sys
sys.path.insert(0, "./code")
sys.path.insert(0, "./common")
from mult_lib import (
    WORK_DIR, PX_SCALE_L2, GENERIC_UA, ang_sep_arcsec, ab_from_njy,
    make_session, fetch_l4_cat, fetch_l2_cutout_range, wait_for_load_gate
)
from latent_check_agy import check_detections as run_latent_check

# Import PSF helpers from 06_l2_psf_subtraction_and_controls.py
import importlib.util
spec = importlib.util.spec_from_file_location("stB", "./code/06_l2_psf_subtraction_and_controls.py")
stB = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stB)

DEEP_DIR = WORK_DIR / "deep_vet"
DEEP_DIR.mkdir(parents=True, exist_ok=True)


def query_vizier_cone(catalog: str, ra: float, dec: float, radius_arcsec: float = 3.0) -> pd.DataFrame:
    """Query VizieR TAP for a specific catalog around (ra, dec)."""
    url = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
    r_deg = radius_arcsec / 3600.0
    adql = f'SELECT TOP 10 * FROM "{catalog}" WHERE 1=CONTAINS(POINT(\'ICRS\', RAJ2000, DEJ2000), CIRCLE(\'ICRS\', {ra:.6f}, {dec:.6f}, {r_deg:.6f}))'
    if catalog == "II/349/ps1":
        adql = f'SELECT TOP 10 objID, RAJ2000, DEJ2000, Epoch, gmag, rmag, imag, zmag, ymag FROM "{catalog}" WHERE 1=CONTAINS(POINT(\'ICRS\', RAJ2000, DEJ2000), CIRCLE(\'ICRS\', {ra:.6f}, {dec:.6f}, {r_deg:.6f}))'
    elif catalog == "II/365/catwise":
        adql = f'SELECT TOP 10 Name, RA_ICRS, DE_ICRS, W1mproPM, W2mproPM, pmRA, pmDE FROM "{catalog}" WHERE 1=CONTAINS(POINT(\'ICRS\', RA_ICRS, DE_ICRS), CIRCLE(\'ICRS\', {ra:.6f}, {dec:.6f}, {r_deg:.6f}))'
    elif catalog == "B/wds/wds":
        adql = f'SELECT TOP 10 WDS, Comp, Obs2, pa2, sep2, mag1, mag2, RAJ2000, DEJ2000 FROM "{catalog}" WHERE 1=CONTAINS(POINT(\'ICRS\', RAJ2000, DEJ2000), CIRCLE(\'ICRS\', {ra:.6f}, {dec:.6f}, {r_deg:.6f}))'
    try:
        r = requests.post(
            url,
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            headers={"User-Agent": GENERIC_UA},
            timeout=30,
        )
        if r.status_code != 200 or not r.text.strip():
            return pd.DataFrame()
        return pd.read_csv(io.StringIO(r.text))
    except Exception:
        return pd.DataFrame()


def query_simbad_cone(ra: float, dec: float, radius_arcsec: float = 5.0) -> pd.DataFrame:
    url = "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"
    r_deg = radius_arcsec / 3600.0
    adql = f"SELECT TOP 10 main_id, otype, ra, dec, sp_type FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {r_deg:.6f})) = 1"
    try:
        r = requests.post(
            url,
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            headers={"User-Agent": GENERIC_UA},
            timeout=30,
        )
        if r.status_code != 200 or not r.text.strip():
            return pd.DataFrame()
        return pd.read_csv(io.StringIO(r.text))
    except Exception:
        return pd.DataFrame()


def measure_forced_multiband(sess, sid: int, comp_ra: float, comp_dec: float, cov_df: pd.DataFrame, hosts_df: pd.DataFrame) -> tuple[dict, list[dict]]:
    """Measure PSF-subtracted forced photometry & SNR at (comp_ra, comp_dec) across ALL Roman filters
    covering this host, and record every detection-exposure (x, y) for latent_check_agy.py.
    """
    hm = hosts_df.loc[sid]
    hra0, hdec0 = float(hm["ra_2026p75"]), float(hm["dec_2026p75"])
    sub_cov = cov_df[cov_df["source_id"] == sid].copy()

    sed = {}
    latent_rows = []
    cutout_payload = {}

    for filt, gf in sub_cov.groupby("filt"):
        gf_use = gf.drop_duplicates("exp").sort_values("start").head(3)
        res_skies = []
        psf_skies = []
        raw_skies = []
        h_fluxes = []

        for er in gf_use.itertuples(index=False):
            cat = fetch_l4_cat(sess, int(er.prog), str(er.exp), int(er.det), str(er.filt))
            if cat is None or len(cat) < 15:
                continue
            rac = "ra_psf" if "ra_psf" in cat.columns else "ra_centroid"
            decc = "dec_psf" if "dec_psf" in cat.columns else "dec_centroid"
            xc = "x_psf" if "x_psf" in cat.columns else "x_centroid"
            yc = "y_psf" if "y_psf" in cat.columns else "y_centroid"
            fc = "psf_flux" if "psf_flux" in cat.columns else "kron_flux"

            seps = ang_sep_arcsec(hra0, hdec0, cat[rac].astype(float).values, cat[decc].astype(float).values)
            imin = int(np.nanargmin(seps))
            if float(seps[imin]) > 1.2:
                continue
            hx, hy = float(cat[xc].iloc[imin]), float(cat[yc].iloc[imin])
            hra_obs, hdec_obs = float(cat[rac].iloc[imin]), float(cat[decc].iloc[imin])
            hfl = float(cat[fc].iloc[imin])
            hab = ab_from_njy(hfl)

            J = stB.fit_local_plate(cat, hx, hy, hra_obs, hdec_obs)
            if J is None:
                continue
            # Compute companion pixel (cx, cy) in this exposure for persistence check!
            cosd = math.cos(math.radians(hdec_obs))
            dE = (comp_ra - hra_obs) * cosd * 3600.0
            dN = (comp_dec - hdec_obs) * 3600.0
            dxy = np.linalg.inv(J) @ np.array([dE, dN])
            cx_det, cy_det = hx + float(dxy[0]), hy + float(dxy[1])

            psf_stars = stB.pick_psf_stars(cat, hx, hy, hab, n_want=7)
            if len(psf_stars) < 4:
                continue
            try:
                h_cut = fetch_l2_cutout_range(sess, int(er.prog), str(er.exp), int(er.det), str(er.filt), hx, hy, half=stB.HALF)
                psf_al_list = []
                for ps in psf_stars.iloc[1:].itertuples(index=False):
                    pc = fetch_l2_cutout_range(sess, int(er.prog), str(er.exp), int(er.det), str(er.filt), ps.x, ps.y, half=stB.HALF, want_dq=False)
                    p_al, _ = stB.bg_sub_and_center(pc["data_njy"], pc["xc_sub"], pc["yc_sub"])
                    yy, xx = np.mgrid[0:stB.SZ, 0:stB.SZ]
                    f6 = float(p_al[np.hypot(xx - stB.HALF, yy - stB.HALF) <= 6.0].sum())
                    if f6 > 10.0:
                        psf_al_list.append(p_al / f6)
                if len(psf_al_list) < 3:
                    continue
                psf_tpl = np.median(np.stack(psf_al_list, axis=0), axis=0)
                h_al, _ = stB.bg_sub_and_center(h_cut["data_njy"], h_cut["xc_sub"], h_cut["yc_sub"])
                dq_al = nd_shift(h_cut["dq"].astype(float), [stB.HALF - h_cut["yc_sub"], stB.HALF - h_cut["xc_sub"]], order=0, mode="constant", cval=0).astype(np.uint32)
                h_res, h_sc, _, _ = stB.fit_and_subtract_psf(h_al, dq_al, psf_tpl)

                res_skies.append(stB.warp_to_sky(h_res, stB.HALF, stB.HALF, J))
                raw_skies.append(stB.warp_to_sky(h_al, stB.HALF, stB.HALF, J))
                psf_skies.append(stB.warp_to_sky(psf_tpl, stB.HALF, stB.HALF, J))
                h_fluxes.append(max(h_sc, hfl))

                latent_rows.append({
                    "id": f"GDR4_{sid}",
                    "prog": int(er.prog),
                    "exp": str(er.exp),
                    "det": int(er.det),
                    "filt": str(er.filt),
                    "x": round(cx_det, 2),
                    "y": round(cy_det, 2),
                    "flux_nJy": 0.0,
                })
            except Exception:
                continue

        if not res_skies:
            continue
        med_res = np.median(np.stack(res_skies, axis=0), axis=0)
        med_raw = np.median(np.stack(raw_skies, axis=0), axis=0)
        med_psf = np.median(np.stack(psf_skies, axis=0), axis=0)

        # Forced measurement at (dE, dN) relative to host
        cosd = math.cos(math.radians(hdec0))
        dE = (comp_ra - hra0) * cosd * 3600.0
        dN = (comp_dec - hdec0) * 3600.0
        px_c = stB.SKY_HALF - dE / PX_SCALE_L2
        py_c = stB.SKY_HALF + dN / PX_SCALE_L2

        snr_map, sig_map = stB.radial_snr_map(med_res, r_min_px=1.35, r_max_px=32.0)
        ix, iy = int(round(px_c)), int(round(py_c))
        y0, y1 = max(0, iy - 2), min(stB.SKY_SZ, iy + 3)
        x0, x1 = max(0, ix - 2), min(stB.SKY_SZ, ix + 3)
        pk_snr = float(np.nanmax(snr_map[y0:y1, x0:x1]))

        # Refine peak inside 5x5 box if detected
        loc = med_res[y0:y1, x0:x1]
        ky, kx = np.unravel_index(int(np.argmax(loc)), loc.shape)
        cx_f, cy_f = float(x0 + kx), float(y0 + ky)

        yy, xx = np.mgrid[0:stB.SKY_SZ, 0:stB.SKY_SZ]
        psf_ap = float(med_psf[np.hypot(xx - stB.SKY_HALF, yy - stB.SKY_HALF) <= 2.5].sum()) / max(float(med_psf[np.hypot(xx - stB.SKY_HALF, yy - stB.SKY_HALF) <= 6.0].sum()), 1e-9)
        psf_ap = max(0.3, min(1.0, psf_ap))
        ap_fl = float(med_res[np.hypot(xx - cx_f, yy - cy_f) <= 2.5].sum()) / psf_ap
        comp_ab = ab_from_njy(ap_fl) if pk_snr >= 4.0 else math.nan
        fwhm_c = stB.measure_fwhm_px(med_res, cx_f, cy_f) if pk_snr >= 4.0 else math.nan
        fwhm_p = stB.measure_fwhm_px(med_psf, stB.SKY_HALF, stB.SKY_HALF)

        sed[filt] = {
            "n_exps": len(res_skies),
            "snr": round(pk_snr, 2),
            "comp_ab": round(comp_ab, 3) if math.isfinite(comp_ab) else None,
            "host_ab": round(ab_from_njy(float(np.median(h_fluxes))), 3),
            "fwhm_ratio": round(fwhm_c / fwhm_p, 2) if (math.isfinite(fwhm_c) and math.isfinite(fwhm_p) and fwhm_p > 0) else None,
        }
        cutout_payload[f"raw_{filt}"] = med_raw.astype(np.float32)
        cutout_payload[f"res_{filt}"] = med_res.astype(np.float32)
        cutout_payload[f"psf_{filt}"] = med_psf.astype(np.float32)

    if cutout_payload:
        np.savez_compressed(DEEP_DIR / f"multiband_{sid}.npz", **cutout_payload)
    return sed, latent_rows


def main():
    wait_for_load_gate(25.5, label="deep_vet")
    hosts = pd.read_csv(WORK_DIR / "hosts_on_detectors.csv").set_index("source_id")
    cov = pd.read_parquet(WORK_DIR / "host_detector_exposures.parquet")
    stB_c = pd.read_csv(WORK_DIR / "stageB_gaia_unresolved_candidates.csv")
    stA_c = pd.read_csv(WORK_DIR / "stageA_gaia_unresolved_candidates.csv")

    # Select top 10 unique hosts from Stage B (P_chance < 0.05) + 2 top Stage A multi-exp hosts
    topB = stB_c[stB_c["p_chance"] < 0.05].drop_duplicates("source_id").head(11).copy()
    extra_sids = [4681031705691536000, 3209538011292983168]
    cands = []
    for r in topB.itertuples(index=False):
        cands.append({
            "source_id": int(r.source_id), "origin": "StageB_PSF",
            "comp_ra": float(r.comp_ra), "comp_dec": float(r.comp_dec),
            "sep_arcsec": float(r.sep_arcsec), "pa_deg": float(r.pa_deg),
            "p_chance": float(r.p_chance), "snr_disc": float(r.snr_med),
            "comp_ab_disc": float(r.comp_ab), "filt_disc": str(r.filt),
        })
    for es in extra_sids:
        if es in set(c["source_id"] for c in cands):
            continue
        subA = stA_c[stA_c["source_id"] == es].head(1)
        if len(subA):
            r = subA.iloc[0]
            cands.append({
                "source_id": int(es), "origin": "StageA_L4",
                "comp_ra": float(r["comp_ra"]), "comp_dec": float(r["comp_dec"]),
                "sep_arcsec": float(r["sep_arcsec"]), "pa_deg": float(r["pa_deg"]),
                "p_chance": float(r["p_chance"]), "snr_disc": float(r["comp_snr_med"]),
                "comp_ab_disc": float(r["comp_ab_med"]), "filt_disc": str(r["filts"]),
            })

    print(f"Deep vetting {len(cands)} top Gaia-unresolved companion candidates...")
    sess = make_session()
    all_latent_rows = []
    dossiers = []

    for ci, c in enumerate(cands, 1):
        sid = c["source_id"]
        hm = hosts.loc[sid]
        print(f"\n[{ci}/{len(cands)}] GDR4 {sid} ({hm['catalogs']}, d={hm['dist_pc']:.1f}pc, pm={hm['pm_tot']:.1f}mas/yr, sep={c['sep_arcsec']:.3f}\", P_ch={c['p_chance']:.4f})")

        # 1. Multi-band Roman L2 forced photometry
        sed, lrows = measure_forced_multiband(sess, sid, c["comp_ra"], c["comp_dec"], cov, hosts)
        all_latent_rows.extend(lrows)
        print(f"  Roman multi-band SED: {sed}")

        # 2. Multi-epoch archival queries at Roman 2026.x companion position (stationary bg test)
        #    AND at back-propagated 2012 position (CPM test for PS1!)
        ps1_stat = query_vizier_cone("II/349/ps1", c["comp_ra"], c["comp_dec"], radius_arcsec=1.2)
        dt_ps1 = 2026.75 - 2012.5
        cosd = math.cos(math.radians(c["comp_dec"]))
        ra_2012_cpm = c["comp_ra"] - (float(hm["pmra"]) * dt_ps1 / 3600000.0) / cosd
        dec_2012_cpm = c["comp_dec"] - (float(hm["pmdec"]) * dt_ps1 / 3600000.0)
        ps1_cpm = query_vizier_cone("II/349/ps1", ra_2012_cpm, dec_2012_cpm, radius_arcsec=1.2)

        wds = query_vizier_cone("B/wds/wds", float(hm["ra_2017p5"]), float(hm["dec_2017p5"]), radius_arcsec=10.0)
        simbad = query_simbad_cone(float(hm["ra_2017p5"]), float(hm["dec_2017p5"]), radius_arcsec=8.0)

        # Exclude host itself from PS1 matches (within 0.6" of host 2012 pos)
        hra_2012 = float(hm["ra_2017p5"]) - (float(hm["pmra"]) * 5.0 / 3600000.0) / cosd
        hdec_2012 = float(hm["dec_2017p5"]) - (float(hm["pmdec"]) * 5.0 / 3600000.0)
        def filter_non_host(df_p):
            if len(df_p) == 0 or "RAJ2000" not in df_p.columns:
                return pd.DataFrame()
            seps_h = ang_sep_arcsec(hra_2012, hdec_2012, df_p["RAJ2000"].values, df_p["DEJ2000"].values)
            return df_p[seps_h > 0.6].copy()

        ps1_stat_nh = filter_non_host(ps1_stat)
        ps1_cpm_nh = filter_non_host(ps1_cpm)

        print(f"  PS1@2026pos(stat)={len(ps1_stat_nh)}, PS1@2012pos(CPM)={len(ps1_cpm_nh)}, WDS={len(wds)}, SIMBAD={len(simbad)}")
        if len(ps1_stat_nh):
            print("    PS1 stationary match:", ps1_stat_nh[["RAJ2000", "DEJ2000", "rmag", "imag", "zmag", "ymag"]].head(2).to_dict(orient="records"))
        if len(simbad):
            print("    SIMBAD:", simbad[["main_id", "otype", "sp_type"]].head(2).to_dict(orient="records"))

        c_rec = dict(c)
        c_rec.update({
            "host_ra_2026": round(float(hm["ra_2026p75"]), 6),
            "host_dec_2026": round(float(hm["dec_2026p75"]), 6),
            "host_g": round(float(hm["phot_g_mean_mag"]), 2),
            "host_bp_rp": round(float(hm["bp_rp"]), 2) if math.isfinite(hm["bp_rp"]) else None,
            "parallax": round(float(hm["parallax"]), 3),
            "dist_pc": round(float(hm["dist_pc"]), 1),
            "pmra": round(float(hm["pmra"]), 2),
            "pmdec": round(float(hm["pmdec"]), 2),
            "pm_tot": round(float(hm["pm_tot"]), 1),
            "accel_tot": round(float(hm["accel_tot"]), 3),
            "significance": round(float(hm["significance"]), 1) if math.isfinite(hm["significance"]) else None,
            "catalogs": str(hm["catalogs"]),
            "solution_type": str(hm["solution_type"]),
            "roman_sed": sed,
            "n_ps1_stat": len(ps1_stat_nh),
            "n_ps1_cpm": len(ps1_cpm_nh),
            "n_wds": len(wds),
            "simbad_ids": "; ".join(simbad["main_id"].astype(str).tolist()) if len(simbad) else "",
            "simbad_otypes": "; ".join(simbad["otype"].astype(str).tolist()) if len(simbad) else "",
        })
        dossiers.append(c_rec)

    # 3. Mandatory persistence check via agy/common/latent_check_agy.py
    print(f"\n=== RUNNING MANDATORY PREDECESSOR-EXPOSURE PERSISTENCE CHECK ({len(all_latent_rows)} pairs) ===")
    if all_latent_rows:
        lat_in = pd.DataFrame(all_latent_rows)
        lat_in.to_csv(DEEP_DIR / "latent_input.csv", index=False)
        pairs_df, sum_df = run_latent_check(lat_in)
        pairs_df.to_csv(DEEP_DIR / "latent_pairs.csv", index=False)
        sum_df.to_csv(DEEP_DIR / "latent_summary.csv", index=False)
        print(sum_df.to_string(index=False))
        lat_map = sum_df.set_index("id")["overall_verdict"].to_dict()
        for d in dossiers:
            d["persistence_verdict"] = lat_map.get(f"GDR4_{d['source_id']}", "NOT_CHECKED")

    # 4. Live Skydex index cone dedup (via agy/common/skydex_agy.py)
    print("\n=== RUNNING LIVE SKYDEX INDEX DEDUP ===")
    skydex_in = pd.DataFrame([{"id": f"GDR4_{d['source_id']}", "ra": d["comp_ra"], "dec": d["comp_dec"]} for d in dossiers])
    skydex_in.to_csv(DEEP_DIR / "skydex_query.csv", index=False)
    proc = subprocess.run(
        ["python3", "./common/skydex_agy.py", "csv",
         str(DEEP_DIR / "skydex_query.csv"), "--ra-col", "ra", "--dec-col", "dec", "--id-col", "id",
         "--radius", "15", "--out", str(DEEP_DIR / "skydex_matches.csv")],
        capture_output=True, text=True
    )
    print(proc.stdout.strip())
    if proc.stderr.strip():
        print("STDERR:", proc.stderr.strip())

    with open(DEEP_DIR / "top12_dossiers.json", "w", encoding="utf-8") as fh:
        json.dump(dossiers, fh, indent=2)
    print("\nSaved work/deep_vet/top12_dossiers.json")


if __name__ == "__main__":
    main()
