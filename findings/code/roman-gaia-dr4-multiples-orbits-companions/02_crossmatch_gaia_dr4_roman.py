#!/usr/bin/env python3
"""Step 2: Cross-match ESA Gaia DR4 dynamical multiple/orbit/nearest/acceleration catalogs
against all 53 Nancy Grace Roman Space Telescope commissioning programs (15,307 exposures).
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import io
import math
import pathlib
import time
import numpy as np
import pandas as pd
import requests
from scipy.spatial import cKDTree

import sys
sys.path.insert(0, "./common")
from agy_lib import ang_sep_arcsec

TAP_URL = "https://gea.esac.esa.int/tap-server/tap/sync"
HEADERS = {"User-Agent": "roman-agy-crossval/1.0"}
OUT_DIR = pathlib.Path("./work")
RP_PATH = pathlib.Path("./external_inputs/roman_pointings_all.parquet")


def tap_query(adql: str, timeout: int = 120, retries: int = 3) -> pd.DataFrame:
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            r = requests.post(
                TAP_URL,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
                headers=HEADERS,
                timeout=timeout,
            )
            r.raise_for_status()
            return pd.read_csv(io.StringIO(r.text))
        except Exception as exc:
            last_err = exc
            time.sleep(2.0 * attempt)
    raise RuntimeError(f"TAP query failed after {retries} tries: {last_err}")


def radec_to_xyz(ra_deg: np.ndarray, dec_deg: np.ndarray) -> np.ndarray:
    ra = np.radians(ra_deg.astype(float))
    dec = np.radians(dec_deg.astype(float))
    cd = np.cos(dec)
    return np.column_stack([cd * np.cos(ra), cd * np.sin(ra), np.sin(dec)])


def chord_from_deg(deg: float) -> float:
    return 2.0 * math.sin(math.radians(deg) / 2.0)


def build_sky_clusters(rp: pd.DataFrame, cluster_rad_deg: float = 2.0) -> list[tuple[float, float, float]]:
    """Greedy clustering of Roman exposures into covering circles (ra, dec, radius_deg)
    so we can query large Gaia tables (nss_acceleration_astro) cleanly without missing any field.
    """
    valid = rp.dropna(subset=["ra_cen", "dec_cen"]).copy()
    xyz = radec_to_xyz(valid["ra_cen"].values, valid["dec_cen"].values)
    used = np.zeros(len(valid), dtype=bool)
    clusters = []
    # WFI corner distance from center is ~0.39 deg; pad by 0.48 deg
    wfi_pad = 0.48
    for i in range(len(valid)):
        if used[i]:
            continue
        # find all unused within cluster_rad_deg
        dots = xyz @ xyz[i]
        ang = np.degrees(np.arccos(np.clip(dots, -1.0, 1.0)))
        mask = (~used) & (ang <= cluster_rad_deg)
        used[mask] = True
        pts = xyz[mask]
        mean_v = pts.mean(axis=0)
        mean_v /= np.linalg.norm(mean_v)
        c_ra = math.degrees(math.atan2(mean_v[1], mean_v[0])) % 360.0
        c_dec = math.degrees(math.asin(np.clip(mean_v[2], -1.0, 1.0)))
        max_ang = float(np.degrees(np.arccos(np.clip(pts @ mean_v, -1.0, 1.0))).max())
        clusters.append((c_ra, c_dec, max_ang + wfi_pad))
    return clusters


def crossmatch_to_roman(df: pd.DataFrame, rp: pd.DataFrame, tree: cKDTree, match_deg: float = 0.45) -> pd.DataFrame:
    df = df.dropna(subset=["ra", "dec"]).reset_index(drop=True)
    if len(df) == 0:
        return pd.DataFrame()
    xyz = radec_to_xyz(df["ra"].values, df["dec"].values)
    r_chord = chord_from_deg(match_deg)
    hits = tree.query_ball_point(xyz, r=r_chord)
    rows = []
    rp_prog = rp["prog"].values
    rp_filt = rp["filt"].values
    rp_exp = rp["exp"].values
    rp_ra = rp["ra_cen"].values
    rp_dec = rp["dec_cen"].values
    rp_has_l4 = rp["has_l4"].values
    rp_has_l2 = rp["has_l2"].values

    for idx, h in enumerate(hits):
        if not h:
            continue
        # Filter to WFI_IMAGE exposures with L4 or L2
        sub_progs = sorted(set(str(rp_prog[j]) for j in h))
        sub_filts = sorted(set(str(rp_filt[j]).lower() for j in h))
        n_l4 = int(sum(bool(rp_has_l4[j]) for j in h))
        n_l2 = int(sum(bool(rp_has_l2[j]) for j in h))
        # min distance to any pointing center
        ra0, dec0 = float(df["ra"].iloc[idx]), float(df["dec"].iloc[idx])
        min_d = min(ang_sep_arcsec(ra0, dec0, rp_ra[j], rp_dec[j]) / 60.0 for j in h)
        rec = df.iloc[idx].to_dict()
        rec["n_roman_exps_0p45d"] = len(h)
        rec["n_roman_l4"] = n_l4
        rec["n_roman_l2"] = n_l2
        rec["roman_progs"] = ",".join(sub_progs)
        rec["roman_filts"] = ",".join(sub_filts)
        rec["min_cen_dist_arcmin"] = round(min_d, 2)
        rows.append(rec)
    return pd.DataFrame(rows)


def main():
    rp = pd.read_parquet(RP_PATH)
    # Only keep imaging exposures (exclude grism/prism/dark if needed, or keep WFI_IMAGE)
    rp_img = rp[rp["exposure_type"].astype(str).str.upper() == "WFI_IMAGE"].dropna(subset=["ra_cen", "dec_cen"]).reset_index(drop=True)
    print(f"Loaded Roman WFI_IMAGE pointings: {len(rp_img)} exposures across {rp_img['prog'].nunique()} programs")
    rp_xyz = radec_to_xyz(rp_img["ra_cen"].values, rp_img["dec_cen"].values)
    tree = cKDTree(rp_xyz)

    # 1. nss_multiple_orbits + nss_multiple_orbits_supp
    print("\n[1/4] Fetching gaiadr4.nss_multiple_orbits + _supp...")
    q_mult = """
    SELECT m.source_id, m.solution_type, m.subtype,
           COALESCE(m.ra, g.ra) AS ra, COALESCE(m.dec, g.dec) AS dec,
           COALESCE(m.parallax, g.parallax) AS parallax,
           COALESCE(m.parallax_error, g.parallax_error) AS parallax_error,
           COALESCE(m.pmra, g.pmra) AS pmra, COALESCE(m.pmdec, g.pmdec) AS pmdec,
           m.period, m.period2, m.eccentricity, m.eccentricity2,
           m.semi_major_axis, m.semi_major_axis2, m.acceleration_ra, m.acceleration_dec,
           m.significance, m.gof, m.tuwe,
           g.phot_g_mean_mag, g.bp_rp, g.ruwe
    FROM gaiadr4.nss_multiple_orbits AS m
    LEFT JOIN gaiadr4.gaia_source AS g ON m.source_id = g.source_id
    """
    df_mult = tap_query(q_mult)
    df_mult["catalog"] = "nss_multiple_orbits"

    q_mult_s = q_mult.replace("gaiadr4.nss_multiple_orbits", "gaiadr4.nss_multiple_orbits_supp")
    df_mult_s = tap_query(q_mult_s)
    df_mult_s["catalog"] = "nss_multiple_orbits_supp"
    df_mult_all = pd.concat([df_mult, df_mult_s], ignore_index=True)
    m_mult = crossmatch_to_roman(df_mult_all, rp_img, tree, match_deg=0.45)
    print(f"  nss_multiple_orbits(+supp): total={len(df_mult_all)}, in Roman 0.45deg={len(m_mult)}")
    m_mult.to_csv(OUT_DIR / "xmatch_nss_multiple_orbits.csv", index=False)

    # 2. resolved_pair_orbit
    print("\n[2/4] Fetching gaiadr4.resolved_pair_orbit...")
    q_rpo = """
    SELECT r.source_id, r.source_id_secondary, r.ra, r.dec, r.parallax, r.parallax_error,
           r.pmra, r.pmdec, r.period, r.eccentricity, r.semi_major_axis,
           r.mass_primary, r.mass_secondary, r.mass_ratio,
           r.phot_g_mag_primary, r.phot_g_mag_secondary, r.gof, r.flag
    FROM gaiadr4.resolved_pair_orbit AS r
    """
    df_rpo = tap_query(q_rpo)
    df_rpo["catalog"] = "resolved_pair_orbit"
    m_rpo = crossmatch_to_roman(df_rpo, rp_img, tree, match_deg=0.45)
    print(f"  resolved_pair_orbit: total={len(df_rpo)}, in Roman 0.45deg={len(m_rpo)}")
    m_rpo.to_csv(OUT_DIR / "xmatch_resolved_pair_orbit.csv", index=False)

    # 3. nearest_stars_dynamics
    print("\n[3/4] Fetching gaiadr4.nearest_stars_dynamics...")
    q_nsd = """
    SELECT source_id, common_name, designation, simbad, sptype, multiplicity, model_type,
           ra, dec, parallax, parallax_error, distance_pc, pmra, pmdec,
           g_mag, bp_rp, j_mag, h_mag, k_mag,
           accel_tan, accel_tan_snr, jerk_tan, jerk_tan_snr, hg_pma_norm, hg_pma_snr, mass, teff
    FROM gaiadr4.nearest_stars_dynamics
    """
    df_nsd = tap_query(q_nsd)
    df_nsd["catalog"] = "nearest_stars_dynamics"
    m_nsd = crossmatch_to_roman(df_nsd, rp_img, tree, match_deg=0.45)
    print(f"  nearest_stars_dynamics: total={len(df_nsd)}, in Roman 0.45deg={len(m_nsd)}")
    m_nsd.to_csv(OUT_DIR / "xmatch_nearest_stars_dynamics.csv", index=False)

    # 4. nss_acceleration_astro (parallax > 5 mas, d < 200 pc) via Roman sky clusters
    print("\n[4/4] Querying gaiadr4.nss_acceleration_astro (parallax > 5 mas) across Roman sky clusters...")
    clusters = build_sky_clusters(rp_img, cluster_rad_deg=2.0)
    print(f"  Built {len(clusters)} covering sky circles for all 53 Roman programs")
    acc_dfs = []
    # Query in batches of 8 cones with OR to minimize TAP round-trips
    batch_size = 8
    for b0 in range(0, len(clusters), batch_size):
        batch = clusters[b0:b0 + batch_size]
        conds = " OR ".join(
            f"1=CONTAINS(POINT('ICRS', a.ra, a.dec), CIRCLE('ICRS', {ra:.5f}, {dec:.5f}, {rad:.4f}))"
            for (ra, dec, rad) in batch
        )
        q_acc = f"""
        SELECT a.source_id, a.solution_type, a.ra, a.dec, a.parallax, a.parallax_error,
               a.pmra, a.pmdec, a.acceleration_ra, a.acceleration_ra_error,
               a.acceleration_dec, a.acceleration_dec_error,
               a.derivative_acceleration_ra, a.derivative_acceleration_dec,
               a.significance, a.gof, a.ruwe AS nss_ruwe, a.tuwe, a.blended, a.flags,
               g.phot_g_mean_mag, g.bp_rp, g.ruwe
        FROM gaiadr4.nss_acceleration_astro AS a
        LEFT JOIN gaiadr4.gaia_source AS g ON a.source_id = g.source_id
        WHERE a.parallax > 5.0 AND ({conds})
        """
        df_b = tap_query(q_acc, timeout=180)
        if len(df_b):
            acc_dfs.append(df_b)
        print(f"    Batch {b0//batch_size + 1}/{(len(clusters)+batch_size-1)//batch_size}: {len(df_b)} rows")

    if acc_dfs:
        df_acc = pd.concat(acc_dfs, ignore_index=True).drop_duplicates(subset=["source_id"]).reset_index(drop=True)
    else:
        df_acc = pd.DataFrame()
    df_acc["catalog"] = "nss_acceleration_astro"
    m_acc = crossmatch_to_roman(df_acc, rp_img, tree, match_deg=0.45)
    print(f"  nss_acceleration_astro (plx>5): in clusters={len(df_acc)}, in Roman 0.45deg={len(m_acc)}")
    m_acc.to_csv(OUT_DIR / "xmatch_nss_acceleration_astro.csv", index=False)

    # Summary
    print("\n=== SUMMARY OF CANDIDATE HOSTS IN ROMAN 0.45 DEG FOOTPRINTS ===")
    for name, mdf in [
        ("nss_multiple_orbits(+supp)", m_mult),
        ("resolved_pair_orbit", m_rpo),
        ("nearest_stars_dynamics", m_nsd),
        ("nss_acceleration_astro (plx>5)", m_acc),
    ]:
        print(f"  {name:32s}: {len(mdf):5d} rows")


if __name__ == "__main__":
    main()
