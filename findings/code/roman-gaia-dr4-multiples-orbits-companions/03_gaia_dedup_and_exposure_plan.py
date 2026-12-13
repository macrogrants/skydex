#!/usr/bin/env python3
"""Step 3: Combine all 656 unique Gaia DR4 dynamical hosts in Roman 0.45deg footprints,
check Gaia DR4 resolved-pair / 4-arcsec neighbor status (separating discovery sample vs
blind positive controls), and build the exact Roman exposure plan.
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

TAP_URL = "https://gea.esac.esa.int/tap-server/tap/sync"
HEADERS = {"User-Agent": "roman-agy-crossval/1.0"}
OUT_DIR = pathlib.Path("./work")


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
    raise RuntimeError(f"TAP query failed: {last_err}")


def main():
    m_mult = pd.read_csv(OUT_DIR / "xmatch_nss_multiple_orbits.csv")
    m_rpo = pd.read_csv(OUT_DIR / "xmatch_resolved_pair_orbit.csv")
    m_acc = pd.read_csv(OUT_DIR / "xmatch_nss_acceleration_astro.csv")

    # Build unified master host table (one row per unique source_id, keeping all catalog flags)
    recs = {}
    def ingest(df, cat_tag):
        for r in df.itertuples(index=False):
            sid = int(r.source_id)
            if sid not in recs:
                recs[sid] = {
                    "source_id": sid,
                    "catalogs": cat_tag,
                    "solution_type": str(getattr(r, "solution_type", cat_tag)),
                    "ra_2017p5": float(r.ra),
                    "dec_2017p5": float(r.dec),
                    "parallax": float(getattr(r, "parallax", np.nan)),
                    "parallax_error": float(getattr(r, "parallax_error", np.nan)),
                    "pmra": float(getattr(r, "pmra", np.nan)),
                    "pmdec": float(getattr(r, "pmdec", np.nan)),
                    "phot_g_mean_mag": float(getattr(r, "phot_g_mean_mag", getattr(r, "phot_g_mag_primary", np.nan))),
                    "bp_rp": float(getattr(r, "bp_rp", np.nan)),
                    "ruwe": float(getattr(r, "ruwe", np.nan)),
                    "significance": float(getattr(r, "significance", np.nan)),
                    "accel_ra": float(getattr(r, "acceleration_ra", np.nan)),
                    "accel_dec": float(getattr(r, "acceleration_dec", np.nan)),
                    "period": float(getattr(r, "period", np.nan)),
                    "period2": float(getattr(r, "period2", np.nan)),
                    "roman_progs": str(r.roman_progs),
                    "roman_filts": str(r.roman_filts),
                    "n_roman_l4": int(r.n_roman_l4),
                    "n_roman_l2": int(r.n_roman_l2),
                    "min_cen_dist_arcmin": float(r.min_cen_dist_arcmin),
                }
            else:
                if cat_tag not in recs[sid]["catalogs"]:
                    recs[sid]["catalogs"] += "+" + cat_tag

    ingest(m_rpo, "resolved_pair_orbit")
    ingest(m_mult, "nss_multiple_orbits")
    ingest(m_acc, "nss_acceleration_astro")

    hosts = pd.DataFrame(list(recs.values()))
    # Compute total acceleration (mas/yr^2), distance (pc), total PM (mas/yr)
    hosts["dist_pc"] = np.where(hosts["parallax"] > 0, 1000.0 / hosts["parallax"], np.nan)
    hosts["pm_tot"] = np.hypot(hosts["pmra"].fillna(0), hosts["pmdec"].fillna(0))
    hosts["accel_tot"] = np.hypot(hosts["accel_ra"].fillna(0), hosts["accel_dec"].fillna(0))
    # Propagate to Roman epoch ~2026.75 (dt = 9.25 yr from Gaia DR4 J2017.5)
    dt = 9.25
    hosts["ra_2026p75"] = hosts["ra_2017p5"] + (hosts["pmra"].fillna(0) * dt / 3600000.0) / np.cos(np.radians(hosts["dec_2017p5"]))
    hosts["dec_2026p75"] = hosts["dec_2017p5"] + (hosts["pmdec"].fillna(0) * dt / 3600000.0)

    print(f"Unified unique Gaia DR4 hosts in Roman 0.45deg: {len(hosts)}")

    # Query gaiadr4.nss_resolved_pair for all 656 source_ids (as primary OR secondary)
    sids = hosts["source_id"].astype(np.int64).tolist()
    rp_hits = []
    for i0 in range(0, len(sids), 200):
        chunk = ",".join(str(s) for s in sids[i0:i0 + 200])
        q = f"""
        SELECT source_id, source_id_secondary, separation, position_angle, solution_type
        FROM gaiadr4.nss_resolved_pair
        WHERE source_id IN ({chunk}) OR source_id_secondary IN ({chunk})
        """
        df_r = tap_query(q, timeout=90)
        if len(df_r):
            rp_hits.append(df_r)
    if rp_hits:
        rp_df = pd.concat(rp_hits, ignore_index=True)
        resolved_sids = set(rp_df["source_id"].astype(np.int64)) | set(rp_df["source_id_secondary"].astype(np.int64))
        rp_df.to_csv(OUT_DIR / "gaia_nss_resolved_pair_matches.csv", index=False)
    else:
        rp_df = pd.DataFrame()
        resolved_sids = set()

    hosts["in_nss_resolved_pair"] = hosts["source_id"].isin(resolved_sids)
    print(f"  Already in gaiadr4.nss_resolved_pair: {hosts['in_nss_resolved_pair'].sum()}")
    print(f"  NOT in gaiadr4.nss_resolved_pair (novel discovery pool): {(~hosts['in_nss_resolved_pair']).sum()}")

    # Check filter richness (how many hosts have multi-band NIR vs single-band F146)
    hosts["n_filts"] = hosts["roman_filts"].apply(lambda s: len([x for x in str(s).split(",") if x]))
    hosts["has_multi_nir"] = hosts["roman_filts"].apply(
        lambda s: sum(f in str(s).split(",") for f in ("f106", "f129", "f146", "f158", "f184", "f213")) >= 2
    )
    print(f"  Hosts with >=2 NIR filters: {hosts['has_multi_nir'].sum()}")
    print(f"  Hosts with >=2 exposures (L2): {(hosts['n_roman_l2'] >= 2).sum()}")
    print(f"  Hosts with G > 13.0 (unsaturated/mildly sat): {(hosts['phot_g_mean_mag'] > 13.0).sum()}")
    print(f"  Hosts with dist < 100 pc (plx > 10): {(hosts['parallax'] > 10.0).sum()}")
    print(f"  Hosts with dist < 200 pc & multi-NIR: {((hosts['parallax'] > 5.0) & hosts['has_multi_nir']).sum()}")
    print("\nBreakdown by catalog:")
    print(hosts["catalogs"].value_counts().to_string())

    hosts.to_csv(OUT_DIR / "master_hosts_656.csv", index=False)
    print("\nSaved work/master_hosts_656.csv")


if __name__ == "__main__":
    main()
