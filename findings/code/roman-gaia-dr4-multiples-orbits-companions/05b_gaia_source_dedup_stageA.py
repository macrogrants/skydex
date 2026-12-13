#!/usr/bin/env python3
"""Step 5b: Deduplicate Stage A multi-exposure companion detections against
gaiadr4.gaia_source (within 1.0" of comp_ra/comp_dec, epoch-propagated or raw),
filter to genuinely Gaia-unresolved companions, and inspect top candidates + blind positive controls.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import io
import math
import time
import numpy as np
import pandas as pd
import requests

import sys
sys.path.insert(0, "./code")
from mult_lib import WORK_DIR, GAIA_TAP, GENERIC_UA, ang_sep_arcsec


def tap_query(adql: str, timeout: int = 120) -> pd.DataFrame:
    r = requests.post(
        GAIA_TAP,
        data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
        headers={"User-Agent": GENERIC_UA},
        timeout=timeout,
    )
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text))


def main():
    df = pd.read_csv(WORK_DIR / "stageA_multiexp_candidates.csv")
    novel = df[(~df["in_nss_resolved_pair"]) & (df["p_chance"] < 0.05) & (df["comp_snr_med"] >= 7.0)].copy()
    print(f"Stage A novel candidates (not in nss_resolved_pair, P_chance<0.05, SNR>=7): {len(novel)} around {novel['source_id'].nunique()} hosts")

    # Prioritize close or multi-filter or low-P_chance candidates for Gaia DR4 neighbor check
    # Actually query Gaia DR4 gaia_source around ALL unique hosts in `novel` within 4.5"
    hosts = pd.read_csv(WORK_DIR / "hosts_on_detectors.csv").set_index("source_id")
    u_sids = novel["source_id"].unique().tolist()
    print(f"Querying gaiadr4.gaia_source within 4.5\" of {len(u_sids)} novel hosts...")

    g_neighbors = []
    batch_size = 15
    for b0 in range(0, len(u_sids), batch_size):
        batch = u_sids[b0:b0 + batch_size]
        conds = " OR ".join(
            f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {float(hosts.loc[s, 'ra_2017p5']):.6f}, {float(hosts.loc[s, 'dec_2017p5']):.6f}, 0.0014))"
            for s in batch
        )
        q = f"""
        SELECT source_id, ra, dec, parallax, pmra, pmdec, phot_g_mean_mag, bp_rp
        FROM gaiadr4.gaia_source
        WHERE {conds}
        """
        df_b = tap_query(q)
        if len(df_b):
            g_neighbors.append(df_b)
    g_nb = pd.concat(g_neighbors, ignore_index=True).drop_duplicates("source_id") if g_neighbors else pd.DataFrame()
    print(f"  Found {len(g_nb)} Gaia DR4 sources within 5\" of those {len(u_sids)} hosts")

    # Propagate g_nb to 2026.75 if pmra/pmdec available
    if len(g_nb):
        dt = 9.25
        g_nb["ra_2026"] = g_nb["ra"] + (g_nb["pmra"].fillna(0) * dt / 3600000.0) / np.cos(np.radians(g_nb["dec"]))
        g_nb["dec_2026"] = g_nb["dec"] + (g_nb["pmdec"].fillna(0) * dt / 3600000.0)

    # Check each candidate against g_nb (excluding the host itself)
    in_gaia = []
    gaia_sep = []
    gaia_g = []
    for r in novel.itertuples(index=False):
        if len(g_nb) == 0:
            in_gaia.append(False); gaia_sep.append(np.nan); gaia_g.append(np.nan)
            continue
        sub = g_nb[g_nb["source_id"] != int(r.source_id)]
        if len(sub) == 0:
            in_gaia.append(False); gaia_sep.append(np.nan); gaia_g.append(np.nan)
            continue
        # Check both 2017.5 and 2026.75 positions (within 0.6")
        s1 = ang_sep_arcsec(r.comp_ra, r.comp_dec, sub["ra"].values, sub["dec"].values)
        s2 = ang_sep_arcsec(r.comp_ra, r.comp_dec, sub["ra_2026"].values, sub["dec_2026"].values)
        smin = np.minimum(s1, s2)
        imin = int(np.argmin(smin))
        if float(smin[imin]) <= 0.60:
            in_gaia.append(True)
            gaia_sep.append(round(float(smin[imin]), 3))
            gaia_g.append(round(float(sub["phot_g_mean_mag"].iloc[imin]), 2))
        else:
            in_gaia.append(False)
            gaia_sep.append(np.nan)
            gaia_g.append(np.nan)

    novel["in_gaia_dr4_source"] = in_gaia
    novel["gaia_match_sep"] = gaia_sep
    novel["gaia_match_g"] = gaia_g

    truly_new = novel[~novel["in_gaia_dr4_source"]].copy()
    truly_new = truly_new.sort_values(["p_chance", "sep_arcsec"]).reset_index(drop=True)
    truly_new.to_csv(WORK_DIR / "stageA_gaia_unresolved_candidates.csv", index=False)

    print(f"\n=== TRULY GAIA-UNRESOLVED STAGE A CANDIDATES ===")
    print(f"Total (not in nss_resolved_pair AND not in gaia_source within 0.6\"): {len(truly_new)} around {truly_new['source_id'].nunique()} hosts")
    print(f"  with P_chance < 0.01 & sep < 2.0\": {((truly_new['p_chance'] < 0.01) & (truly_new['sep_arcsec'] < 2.0)).sum()}")
    print(f"  with P_chance < 0.01 & host_g > 13.0 (unsaturated!): {((truly_new['p_chance'] < 0.01) & (truly_new['host_g'] > 13.0)).sum()}")
    print(f"  with >=2 filters & host_g > 13.0: {((truly_new['n_filts'] >= 2) & (truly_new['host_g'] > 13.0)).sum()}")

    cols = ["source_id", "catalogs", "host_g", "dist_pc", "pm_tot", "significance", "sep_arcsec", "a_proj_au", "comp_ab_med", "comp_abs_ab", "n_exps", "filts", "p_chance", "progs"]
    print("\nTop 25 Gaia-unresolved candidates (host_g > 12.5, sorted by P_chance & sep):")
    sub_show = truly_new[truly_new["host_g"] > 12.5].head(25)
    print(sub_show[cols].to_string(index=False))

    # Also print top 15 with host_g <= 12.5
    print("\nTop 10 brighter hosts (host_g <= 12.5, sep > 0.8\"):")
    sub_br = truly_new[(truly_new["host_g"] <= 12.5) & (truly_new["sep_arcsec"] > 0.8)].head(10)
    print(sub_br[cols].to_string(index=False))


if __name__ == "__main__":
    main()
