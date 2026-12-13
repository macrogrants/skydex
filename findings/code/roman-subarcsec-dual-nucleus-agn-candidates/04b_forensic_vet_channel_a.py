#!/usr/bin/env python3
"""Step 4b: Object-by-Object Forensic Pixel, Gaia DR4 Uncut Astrometry, Spectroscopic/Tractor
Deconvolution, All-Exposure Persistence, and Visual Stamp Audit for all 25 A1 + 4 A2 Raw Survivors.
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

import datetime as dt
import io
import json
import math
import pathlib
import sys
from typing import Any

import numpy as np
import pandas as pd
import requests

HERE = pathlib.Path(__file__).resolve().parent
MODULE_DIR = HERE.parent
ROOT = MODULE_DIR.parents[1]
COMMON_DIR = ROOT / "agy" / "common"
WORK = MODULE_DIR / "work"
VET_WEBP_DIR = WORK / "vetting_stamps_a"
VET_WEBP_DIR.mkdir(parents=True, exist_ok=True)

for p in (HERE, COMMON_DIR, ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import crossval_registry
import latent_check_agy
from webp_plots import render_channel_a_stamp_webp

UA = {"User-Agent": "roman-agy-research/1.0"}
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
DATALAB_TAP = "https://datalab.noirlab.edu/tap/sync"
SIMBAD_TAP = "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sep_arcsec(r1: float, d1: float, r2: float, d2: float) -> float:
    return math.hypot((r1 - r2) * math.cos(math.radians(d1)), d1 - d2) * 3600.0


def tap_csv(url: str, adql: str, timeout: int = 35) -> pd.DataFrame:
    try:
        r = requests.post(
            url,
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            headers=UA,
            timeout=timeout,
        )
        if r.status_code == 200 and r.text.strip() and not r.text.lstrip().startswith("<"):
            return pd.read_csv(io.StringIO(r.text))
    except Exception:
        pass
    return pd.DataFrame()


def query_gaia_dr4_uncut(ra: float, dec: float, rad_arcsec: float = 3.0) -> list[dict[str, Any]]:
    adql = f"""
    SELECT s.source_id, s.ra, s.dec, s.phot_g_mean_mag, s.bp_rp,
           s.parallax, s.parallax_over_error, s.pmra, s.pmra_error, s.pmdec, s.pmdec_error,
           s.ruwe, s.astrometric_excess_noise_sig,
           q.classprob_dsc_combmod_quasar AS p_qso,
           g.classprob_dsc_combmod_galaxy AS p_gal
    FROM gaiadr4.gaia_source AS s
    LEFT JOIN gaiadr4.qso_candidates AS q USING (source_id)
    LEFT JOIN gaiadr4.galaxy_candidates AS g USING (source_id)
    WHERE 1=CONTAINS(POINT('ICRS', s.ra, s.dec), CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {rad_arcsec/3600.0:.7f}))
    """
    df = tap_csv(GAIA_TAP, adql, timeout=30)
    out = []
    for _, r in df.iterrows():
        pm_sn = 0.0
        if pd.notna(r.get("pmra")) and pd.notna(r.get("pmra_error")) and float(r["pmra_error"]) > 0:
            pm_sn = math.hypot(
                float(r["pmra"]) / float(r["pmra_error"]),
                float(r["pmdec"]) / max(float(r["pmdec_error"]), 1e-4),
            )
        plx_sn = abs(float(r["parallax_over_error"])) if pd.notna(r.get("parallax_over_error")) else 0.0
        out.append({
            "source_id": str(r["source_id"]),
            "ra": float(r["ra"]),
            "dec": float(r["dec"]),
            "G": round(float(r["phot_g_mean_mag"]), 2) if pd.notna(r.get("phot_g_mean_mag")) else None,
            "bp_rp": round(float(r["bp_rp"]), 2) if pd.notna(r.get("bp_rp")) else None,
            "plx_sn": round(plx_sn, 2),
            "pm_sn": round(pm_sn, 2),
            "ruwe": round(float(r["ruwe"]), 2) if pd.notna(r.get("ruwe")) else None,
            "aen_sig": round(float(r["astrometric_excess_noise_sig"]), 1) if pd.notna(r.get("astrometric_excess_noise_sig")) else None,
            "p_qso": round(float(r["p_qso"]), 3) if pd.notna(r.get("p_qso")) else None,
            "p_gal": round(float(r["p_gal"]), 3) if pd.notna(r.get("p_gal")) else None,
        })
    return out


def query_ls_dr10_tractor(ra: float, dec: float, rad_arcsec: float = 3.0) -> list[dict[str, Any]]:
    adql = f"""
    SELECT ra, dec, type, flux_g, flux_r, flux_z, flux_w1, flux_w2
    FROM ls_dr10.tractor
    WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {rad_arcsec/3600.0:.7f}))
      AND brick_primary = 1
    """
    df = tap_csv(DATALAB_TAP, adql, timeout=20)
    out = []
    for _, r in df.iterrows():
        fg, fr, fz, fw1, fw2 = [float(r.get(k) or 0.0) for k in ("flux_g", "flux_r", "flux_z", "flux_w1", "flux_w2")]
        rmag = round(22.5 - 2.5 * math.log10(fr), 2) if fr > 0 else None
        w1_w2_ab = round(-2.5 * math.log10(fw1 / fw2), 2) if (fw1 > 0 and fw2 > 0) else None
        # Vega W1 - W2 = AB(W1 - W2) + 0.640
        w1_w2_vega = round(w1_w2_ab + 0.64, 2) if w1_w2_ab is not None else None
        out.append({
            "ra": float(r["ra"]),
            "dec": float(r["dec"]),
            "type": str(r["type"]).strip(),
            "rmag": rmag,
            "w1_w2_vega": w1_w2_vega,
        })
    return out


def query_desi_zpix(ra: float, dec: float, rad_arcsec: float = 3.5) -> list[dict[str, Any]]:
    adql = f"""
    SELECT targetid, mean_fiber_ra AS ra, mean_fiber_dec AS dec, z, zerr, zwarn, spectype, subtype
    FROM desi_dr1.zpix
    WHERE 1=CONTAINS(POINT('ICRS', mean_fiber_ra, mean_fiber_dec), CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {rad_arcsec/3600.0:.7f}))
      AND zcat_primary = 1
    """
    df = tap_csv(DATALAB_TAP, adql, timeout=18)
    out = []
    for _, r in df.iterrows():
        out.append({
            "ra": float(r["ra"]),
            "dec": float(r["dec"]),
            "z": round(float(r["z"]), 5) if pd.notna(r.get("z")) else None,
            "zwarn": int(r["zwarn"]) if pd.notna(r.get("zwarn")) else -1,
            "spectype": str(r.get("spectype") or "").strip(),
            "subtype": str(r.get("subtype") or "").strip(),
        })
    return out


def query_simbad_cone(ra: float, dec: float, rad_arcsec: float = 5.0) -> list[dict[str, Any]]:
    adql = f"""
    SELECT main_id, ra, dec, otype_txt, rvz_redshift
    FROM basic
    WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {rad_arcsec/3600.0:.7f}))
    """
    df = tap_csv(SIMBAD_TAP, adql, timeout=20)
    out = []
    for _, r in df.iterrows():
        out.append({
            "main_id": str(r["main_id"]).strip(),
            "ra": float(r["ra"]),
            "dec": float(r["dec"]),
            "otype": str(r.get("otype_txt") or "").strip(),
            "z": round(float(r["rvz_redshift"]), 5) if pd.notna(r.get("rvz_redshift")) else None,
        })
    return out


def main():
    a1 = pd.read_csv(WORK / "channel_a1_survivors_raw.csv")
    a2 = pd.read_csv(WORK / "channel_a2_survivors_raw.csv")
    mdf = pd.read_parquet(WORK / "channel_a_measurements.parquet")

    # 1. Ensure remaining 3 targets (A2_AGN_04662, PC_CID42, PC_1043_42467) are appended to crossval_56sources
    cv_sum_p = WORK / "crossval_56sources" / "crossval_summary.csv"
    existing_ids = set(pd.read_csv(cv_sum_p)["id"].astype(str)) if cv_sum_p.exists() else set()
    missing_cv = []
    for _, r in a2.iterrows():
        cid = f"A2_{r['id']}"
        if cid not in existing_ids:
            missing_cv.append((cid, float(r["ra_agn_pin"]), float(r["dec_agn_pin"]), "2026-11-15T00:00:00"))
    for cid, ra, dec, u_s in [
        ("PC_CID42", 150.17980, 2.11038, "2026-12-08T03:00:00"),
        ("PC_1043_42467", 294.798146, 46.380844, "2026-10-27T05:30:00"),
    ]:
        if cid not in existing_ids:
            missing_cv.append((cid, ra, dec, u_s))
    if missing_cv:
        print(f"[{utc_now()}] Completing 58-source crossval for {len(missing_cv)} remaining targets...", flush=True)
        extra_df = crossval_registry.crossval_positions(missing_cv, WORK / "crossval_56sources_extra", radius_arcsec=10.0, run_coverage_py=True)
        full_cv = pd.concat([pd.read_csv(cv_sum_p), extra_df], ignore_index=True)
        full_cv.to_csv(cv_sum_p, index=False)

    # 2. Run ALL-EXPOSURE predecessor persistence check for every A1 and A2 survivor
    all_lat_rows = []
    for tag, df in [("A1", a1), ("A2", a2)]:
        for _, r in df.iterrows():
            sub_m = mdf[mdf["id"] == r["id"]]
            for _, mr in sub_m.iterrows():
                all_lat_rows.append({
                    "id": f"{tag}_{r['id']}",
                    "prog": int(mr["prog"]),
                    "exp": str(mr["exp"]),
                    "det": str(mr["det"]),
                    "filt": str(mr["filt"]),
                    "x": float(mr["x_det"]),
                    "y": float(mr["y_det"]),
                })
    print(f"[{utc_now()}] Running all-exposure latent persistence check across {len(all_lat_rows)} exposure detections...", flush=True)
    pairs_all, sum_all = latent_check_agy.check_detections(pd.DataFrame(all_lat_rows))
    pairs_all.to_csv(WORK / "latent_check_all_exp_pairs.csv", index=False)
    sum_all.to_csv(WORK / "latent_check_all_exp_summary.csv", index=False)
    lat_map = dict(zip(sum_all["id"], sum_all["overall_verdict"]))

    # 3. Check Skydex graded_1049.csv if present for AGN_10185
    graded_1049_p = ROOT / "agy/common/skydex_mirror/findings/code/roman-j173416p731800-lens-candidate/graded_1049.csv"
    g1049_note = ""
    if graded_1049_p.exists():
        gdf = pd.read_csv(graded_1049_p)
        for col_ra in ("ra", "RA", "ra_deg"):
            if col_ra in gdf.columns:
                col_dec = "dec" if "dec" in gdf.columns else ("DEC" if "DEC" in gdf.columns else "dec_deg")
                hit = gdf[(np.abs(gdf[col_ra] - 150.5063) < 0.002) & (np.abs(gdf[col_dec] - 2.0582) < 0.002)]
                if len(hit):
                    g1049_note = hit.iloc[0].to_dict()
                break
    if g1049_note:
        print("Skydex graded_1049 match for AGN_10185:", g1049_note, flush=True)

    # 4. Build forensic dossier & render inspection WebP stamps for all 25 A1 + 4 A2 + CID-42
    dossier = []
    for tag, df in [("A1", a1), ("A2", a2)]:
        for _, r in df.iterrows():
            oid = str(r["id"])
            cid = f"{tag}_{oid}"
            ra1 = float(r["ra1"]) if tag == "A1" else float(r["ra_agn_pin"])
            dec1 = float(r["dec1"]) if tag == "A1" else float(r["dec_agn_pin"])
            ra2 = float(r["ra2"]) if tag == "A1" else float(r["ra_host_outer"])
            dec2 = float(r["dec2"]) if tag == "A1" else float(r["dec_host_outer"])

            sub_m = mdf[mdf["id"] == oid]
            xy_span = float(max(sub_m["x_det"].max() - sub_m["x_det"].min(), sub_m["y_det"].max() - sub_m["y_det"].min()))
            n_dets = int(sub_m["det"].nunique())
            filts = ",".join(sorted(sub_m["filt"].unique().tolist()))

            gaia_hits = query_gaia_dr4_uncut(ra1, dec1, 3.0)
            for gh in gaia_hits:
                gh["d1"] = round(sep_arcsec(ra1, dec1, gh["ra"], gh["dec"]), 3)
                gh["d2"] = round(sep_arcsec(ra2, dec2, gh["ra"], gh["dec"]), 3)

            ls_hits = query_ls_dr10_tractor(ra1, dec1, 3.0)
            for lh in ls_hits:
                lh["d1"] = round(sep_arcsec(ra1, dec1, lh["ra"], lh["dec"]), 3)
                lh["d2"] = round(sep_arcsec(ra2, dec2, lh["ra"], lh["dec"]), 3)

            desi_hits = query_desi_zpix(ra1, dec1, 3.5)
            for dh in desi_hits:
                dh["d1"] = round(sep_arcsec(ra1, dec1, dh["ra"], dh["dec"]), 3)
                dh["d2"] = round(sep_arcsec(ra2, dec2, dh["ra"], dh["dec"]), 3)

            sim_hits = query_simbad_cone(ra1, dec1, 5.0)
            for sh in sim_hits:
                sh["d1"] = round(sep_arcsec(ra1, dec1, sh["ra"], sh["dec"]), 3)

            # Check stamp morphology metrics directly from saved .npz
            npz_p = WORK / "stamps_a" / f"{oid}.npz"
            edge_dist = min(float(r["x_det"]), 4088.0 - float(r["x_det"]), float(r["y_det"]), 4088.0 - float(r["y_det"]))
            sub_lbl = (
                f"sep={r['sep_arcsec']}\" fr={r['flux_ratio']} dchi2={r['dchi2']} saddle={r['saddle_ratio']} cats={r['agn_cats']}"
                if tag == "A1"
                else f"off={r['offset_arcsec']}\" ({r['offset_snr']}sig) drift={r['ann_drift_arcsec']}\" cats={r['agn_cats']}"
            )
            render_channel_a_stamp_webp(
                npz_p,
                title=f"{cid} ({r['field_id']} P{r['prog']} {filts}) RA={ra1:.5f} Dec={dec1:+.5f}",
                subtitle=sub_lbl,
                out_webp=VET_WEBP_DIR / f"{cid}.webp",
                mark_dual=(tag == "A1"),
            )

            # Check if ANY Gaia hit within 0.35" of Core 1 or Core 2 is a star (plx_sn >= 3.0 or pm_sn >= 3.0)
            fg_star_flag = any(
                (min(g["d1"], g["d2"]) <= 0.38) and (g["plx_sn"] >= 3.0 or g["pm_sn"] >= 3.0)
                for g in gaia_hits
            )

            rec = {
                "cid": cid,
                "channel": tag,
                "id": oid,
                "field_id": r["field_id"],
                "prog": int(r["prog"]),
                "filts": filts,
                "n_exp_total": len(sub_m),
                "n_dets": n_dets,
                "xy_dither_px": round(xy_span, 1),
                "edge_dist_px": round(edge_dist, 1),
                "latent_all_exp": lat_map.get(cid, ""),
                "ra1": ra1,
                "dec1": dec1,
                "ra2": ra2,
                "dec2": dec2,
                "sep_or_off_arcsec": float(r["sep_arcsec"]) if tag == "A1" else float(r["offset_arcsec"]),
                "flux_ratio_or_snr": float(r["flux_ratio"]) if tag == "A1" else float(r["offset_snr"]),
                "dchi2": float(r["dchi2"]) if tag == "A1" else float("nan"),
                "saddle_ratio": float(r["saddle_ratio"]) if tag == "A1" else float("nan"),
                "dcol_mag": float(r["d_color_2minus1_mag"]) if (tag == "A1" and pd.notna(r["d_color_2minus1_mag"])) else float("nan"),
                "ab_tot": float(r["ab_tot"]),
                "agn_cats": str(r["agn_cats"]),
                "best_ident": str(r["best_ident"]),
                "z_best": r["z_best"],
                "fg_star_gaia_uncut": fg_star_flag,
                "gaia_dr4_json": json.dumps(gaia_hits),
                "ls_dr10_json": json.dumps(ls_hits),
                "desi_dr1_json": json.dumps(desi_hits),
                "simbad_json": json.dumps(sim_hits),
            }
            dossier.append(rec)
            print(
                f"{cid}: dither={xy_span:.1f}px lat={rec['latent_all_exp']} fg_star={fg_star_flag} "
                f"gaia={gaia_hits} desi={desi_hits} ls={ls_hits} simbad={sim_hits}",
                flush=True,
            )

    # Render CID-42 positive control stamp too
    render_channel_a_stamp_webp(
        WORK / "stamps_a" / "AGN_10949.npz",
        title="Blind Positive Control CID-42 (AGN_10949, P1049 COSMOS) RA=150.17980 Dec=+2.11038",
        subtitle="F062 dual core sep=0.494\" fr=0.575 dchi2=101.2; F158 AGN-to-host offset=0.315\"",
        out_webp=VET_WEBP_DIR / "PC_CID42.webp",
        mark_dual=True,
    )

    pd.DataFrame(dossier).to_csv(WORK / "channel_a_forensic_vetting.csv", index=False)
    print(f"[{utc_now()}] Saved work/channel_a_forensic_vetting.csv and {len(dossier)+1} WebP inspection stamps.", flush=True)


if __name__ == "__main__":
    main()
