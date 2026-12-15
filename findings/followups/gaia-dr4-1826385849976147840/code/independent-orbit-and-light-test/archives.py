"""Repeat the Gaia 1826385849976147840 archive search. A failed request is not an empty result."""

import requests, csv, io
from pathlib import Path

root = Path(__file__).resolve().parent
sid = 1826385849976147840
cone = "1=contains(point('ICRS',ra,dec),circle('ICRS',299.158955,20.454659,0.002))"
box = "ra between 299.1569 and 299.1610 and dec between 20.4526 and 20.4567"
esa = "https://gea.esac.esa.int/tap-server/tap/sync"
sdss = "https://skyserver.sdss.org/dr17/SkyServerWS/SearchTools/SqlSearch"


def query(url, sql):
    if url == sdss:
        r = requests.get(url, params=dict(cmd=sql, format="csv"), timeout=120)
    else:
        params = dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=sql)
        r = (
            requests.post(url, data=params, timeout=180)
            if url == esa
            else requests.get(url, params=params, timeout=120)
        )
    r.raise_for_status()
    text = r.content.decode("utf-8-sig").strip()
    if not text or text.startswith("<"):
        raise ValueError(text[:300])
    return list(csv.DictReader(io.StringIO(text.removeprefix("#Table1").lstrip())))


if __name__ == "__main__":
    for table in [
        "gaiadr3.ravedr6_best_neighbour",
        "gaiadr4.nss_acceleration_astro",
        "gaiadr4.nss_two_body_orbit",
        "gaiadr4.nss_two_body_orbit_supp",
        "gaiadr4.rvs_two_body_orbit",
    ]:
        print(table, query(esa, f"select source_id from {table} where source_id={sid}"))
    for table, cols in [
        (
            "gaiadr4.nss_two_body_orbit",
            "period,period_error,eccentricity,eccentricity_error,t_periastron,t_periastron_error,inclination,semi_amplitude_primary,semi_major_axis",
        ),
        ("gaiadr3.gaia_source", "radial_velocity,radial_velocity_error,rv_nb_transits"),
        (
            "gaiadr4.gaia_source",
            "parallax,tentative_parallax_bias,ag,ap_origin,teff,logg,bp_rp,ebpminrp",
        ),
        ("gaiadr4.nss_masses", "m1,m2,fluxratio,fluxratio_lower,fluxratio_upper"),
        ("gaiadr4.ap_rvs", "teff_gspspec,logg_gspspec,logg_gspspec_calib"),
        ("gaiadr4.ap_xp", "mass_flame,radius_flame,teff_gspphot,logg_gspphot"),
        ("gaiadr4.all_source_rvs", "rv_template_teff,rv_nb_transits"),
    ]:
        print(table, query(esa, f"select {cols} from {table} where source_id={sid}"))
    for table in ["external.lamost_dr9_lrs", "external.lamost_dr9_mrs"]:
        print(table, query(esa, f"select top 5 ra,dec from {table} where " + cone))
    for table in ["apogeeVisit", "specobjall"]:
        print(table, query(sdss, f"select top 10 ra,dec from {table} where " + box))
    print(
        "GALAH",
        query(
            "https://datacentral.org.au/vo/tap/sync",
            "select top 10 sobject_id,ra,dec from galah_dr4.mainspectable where " + box,
        ),
    )
    print(
        "AllWISE",
        query(
            "https://irsa.ipac.caltech.edu/TAP/sync",
            "select ra,dec,w1mpro,w1sigmpro,w3mpro,w3sigmpro,ph_qual from allwise_p3as_psd where "
            + cone,
        ),
    )
