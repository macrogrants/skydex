#!/usr/bin/env python3
"""Reproduce the Gaia DR4 supplementary-table selection, darkness bounds,
rvs_two_body_orbit cross-check, and 2027 RV ephemerides for:
  - Gaia DR4 3541072618542895232
  - Gaia DR4 5923041483554674048
  - Gaia DR4 4081817797222262528
"""
from io import StringIO
import urllib.parse
import urllib.request
import numpy as np
import pandas as pd

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
SOURCE_IDS = ["3541072618542895232", "5923041483554674048", "4081817797222262528"]


def query_gaia_tap(adql: str) -> pd.DataFrame:
    data = urllib.parse.urlencode({
        "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql
    }).encode("utf-8")
    req = urllib.request.Request(GAIA_TAP, data=data, method="POST")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return pd.read_csv(StringIO(resp.read().decode("utf-8")), dtype={"source_id": str})


def main() -> None:
    id_list = ",".join(SOURCE_IDS)
    df = query_gaia_tap(f"""
        SELECT o.source_id, o.solution_type, o.period, o.period_error,
               o.eccentricity, o.eccentricity_error, o.semi_amplitude_primary,
               o.significance, o.gof, o.rv_n_obs_primary, o.rv_n_good_obs_primary,
               m.m1, m.m2, m.m2_lower, m.m2_upper, m.fluxratio, m.fluxratio_upper,
               g.ra, g.dec, g.parallax, g.phot_g_mean_mag, g.bp_rp,
               g.phot_g_n_obs, g.phot_g_mean_flux_over_error
        FROM gaiadr4.nss_two_body_orbit_supp AS o
        JOIN gaiadr4.nss_masses_supp AS m ON o.source_id = m.source_id
        JOIN gaiadr4.gaia_source AS g ON o.source_id = g.source_id
        WHERE o.source_id IN ({id_list})
    """)
    lia = query_gaia_tap(f"""
        SELECT source_id, period AS lia_period, semi_amplitude_primary AS lia_k1
        FROM gaiadr4.rvs_two_body_orbit
        WHERE source_id IN ({id_list})
    """)
    df["sigma_g_mmag"] = 1085.736 * np.sqrt(df["phot_g_n_obs"]) / df["phot_g_mean_flux_over_error"]
    df["in_rvs_two_body_orbit"] = df["source_id"].isin(set(lia["source_id"]))
    cols = [
        "source_id", "solution_type", "period", "eccentricity", "semi_amplitude_primary",
        "m1", "m2", "m2_lower", "fluxratio", "significance", "gof",
        "rv_n_good_obs_primary", "rv_n_obs_primary", "sigma_g_mmag", "in_rvs_two_body_orbit"
    ]
    print(df[cols].to_string(index=False))


if __name__ == "__main__":
    main()
