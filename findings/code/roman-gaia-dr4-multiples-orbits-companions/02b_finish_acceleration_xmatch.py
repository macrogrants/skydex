#!/usr/bin/env python3
"""Step 2b: Fast query of gaiadr4.nss_acceleration_astro (parallax > 5 mas)
across all Roman sky clusters without joining gaia_source during the spatial scan,
then enrich matched source_ids from gaia_source.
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


def tap_query(adql: str, timeout: int = 90, retries: int = 3) -> pd.DataFrame:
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
    valid = rp.dropna(subset=["ra_cen", "dec_cen"]).copy()
    xyz = radec_to_xyz(valid["ra_cen"].values, valid["dec_cen"].values)
    used = np.zeros(len(valid), dtype=bool)
    clusters = []
    wfi_pad = 0.48
    for i in range(len(valid)):
        if used[i]:
            continue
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
    rp_ra = rp["ra_cen"].values
    rp_dec = rp["dec_cen"].values
    rp_has_l4 = rp["has_l4"].values
    rp_has_l2 = rp["has_l2"].values

    for idx, h in enumerate(hits):
        if not h:
            continue
        sub_progs = sorted(set(str(rp_prog[j]) for j in h))
        sub_filts = sorted(set(str(rp_filt[j]).lower() for j in h))
        n_l4 = int(sum(bool(rp_has_l4[j]) for j in h))
        n_l2 = int(sum(bool(rp_has_l2[j]) for j in h))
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
    rp_img = rp[rp["exposure_type"].astype(str).str.upper() == "WFI_IMAGE"].dropna(subset=["ra_cen", "dec_cen"]).reset_index(drop=True)
    rp_xyz = radec_to_xyz(rp_img["ra_cen"].values, rp_img["dec_cen"].values)
    tree = cKDTree(rp_xyz)

    clusters = build_sky_clusters(rp_img, cluster_rad_deg=2.0)
    print(f"Querying nss_acceleration_astro (parallax > 5) across {len(clusters)} sky clusters (no join)...")
    acc_dfs = []
    # Query in batches of 4 circles without joining gaia_source -> super fast
    batch_size = 4
    for b0 in range(0, len(clusters), batch_size):
        batch = clusters[b0:b0 + batch_size]
        conds = " OR ".join(
            f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.5f}, {dec:.5f}, {rad:.4f}))"
            for (ra, dec, rad) in batch
        )
        q = f"""
        SELECT source_id, solution_type, ra, dec, parallax, parallax_error,
               pmra, pmdec, acceleration_ra, acceleration_ra_error,
               acceleration_dec, acceleration_dec_error,
               derivative_acceleration_ra, derivative_acceleration_dec,
               significance, gof, ruwe AS nss_ruwe, tuwe, blended, flags
        FROM gaiadr4.nss_acceleration_astro
        WHERE parallax > 5.0 AND ({conds})
        """
        df_b = tap_query(q, timeout=120)
        if len(df_b):
            acc_dfs.append(df_b)
        if (b0 // batch_size + 1) % 5 == 0 or b0 + batch_size >= len(clusters):
            print(f"  Batch {b0//batch_size + 1}/{(len(clusters)+batch_size-1)//batch_size}: cumulative={sum(len(x) for x in acc_dfs)}")

    df_acc = pd.concat(acc_dfs, ignore_index=True).drop_duplicates(subset=["source_id"]).reset_index(drop=True)
    df_acc["catalog"] = "nss_acceleration_astro"
    m_acc = crossmatch_to_roman(df_acc, rp_img, tree, match_deg=0.45)
    print(f"Matched nss_acceleration_astro (plx>5) in Roman 0.45deg: {len(m_acc)} (from {len(df_acc)} in clusters)")

    # Enrich matched rows with gaia_source phot_g_mean_mag, bp_rp, ruwe
    if len(m_acc) > 0:
        sids = m_acc["source_id"].astype(np.int64).unique().tolist()
        g_dfs = []
        for i0 in range(0, len(sids), 200):
            chunk = ",".join(str(s) for s in sids[i0:i0 + 200])
            qg = f"SELECT source_id, phot_g_mean_mag, bp_rp, ruwe FROM gaiadr4.gaia_source WHERE source_id IN ({chunk})"
            g_dfs.append(tap_query(qg, timeout=90))
        g_df = pd.concat(g_dfs, ignore_index=True)
        m_acc = m_acc.merge(g_df, on="source_id", how="left")

    m_acc.to_csv(OUT_DIR / "xmatch_nss_acceleration_astro.csv", index=False)
    print("Saved work/xmatch_nss_acceleration_astro.csv")

    # Also check how many are in gaiadr4.nss_resolved_pair (known Gaia-resolved binaries)
    m_mult = pd.read_csv(OUT_DIR / "xmatch_nss_multiple_orbits.csv")
    m_rpo = pd.read_csv(OUT_DIR / "xmatch_resolved_pair_orbit.csv")
    print("\n=== ALL-CATALOG SUMMARY (0.45 deg pre-filter) ===")
    print(f"  nss_multiple_orbits(+supp)     : {len(m_mult)}")
    print(f"  resolved_pair_orbit            : {len(m_rpo)}")
    print(f"  nearest_stars_dynamics         : 0")
    print(f"  nss_acceleration_astro (plx>5) : {len(m_acc)}")
    if len(m_acc):
        print(f"    of which significance > 20   : {(m_acc['significance'] > 20).sum()}")
        print(f"    of which parallax > 10 (<100pc): {(m_acc['parallax'] > 10).sum()}")


if __name__ == "__main__":
    main()
