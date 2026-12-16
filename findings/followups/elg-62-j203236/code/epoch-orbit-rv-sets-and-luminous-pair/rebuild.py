#!/usr/bin/env python3
"""Rebuild the input tables of audit.py from the ESA Gaia archive (network; standard library + numpy).

    python3 rebuild.py catalog    Gaia DR4/DR3 rows -> catalog.csv; pre-Gaia rows -> anchors_raw.csv
    python3 rebuild.py epochs     DataLink EPOCH_ASTROMETRY -> transits.csv,
                                  EPOCH_PARAMETERS_RVS_SINGLE -> rv_epochs.csv (DR4 columns)
    python3 rebuild.py albireo    albireo velocities from EPOCH_SPECTRUM_RVS -> rv_epochs.csv
                                  (needs ALBIREO_REPO = an albireo checkout, commit 02dd285, and the
                                  BOSZ 2024 template node named below)

The pre-Gaia catalogues are the copies the Gaia archive hosts for its cross-matches (public.tycho2,
gaiadr1.ucac4_original_valid, gaiadr1.urat1_original_valid, gaiadr1.tmass_original_valid,
gaiadr1.allwise_original_valid). Catalogue values are written as the archive returns them.
"""
import csv
import io
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = {
    "name": "ELG-62 (TYC 2697-828-1)",
    "sid": 2056931379332889728,
    "ra": 308.15328592,
    "dec": 36.28559164,
    "P_ref_yr": 12,
    "P_min_yr": 6,
    "P_sens_max_yr": 20,
    "variants": [
        [
            "all anchors",
            None
        ],
        [
            "no UCAC4",
            "UCAC4"
        ],
        [
            "no URAT1",
            "URAT1"
        ],
        [
            "no Tycho-2",
            "Tycho-2"
        ],
        [
            "floors x2",
            "floors x2"
        ]
    ],
    "P_starts_yr": [
        7,
        9,
        12,
        18
    ],
    "M2_grid": [
        1.0,
        1.2,
        1.4,
        1.6,
        1.8,
        2.0,
        2.3,
        2.6,
        3.0,
        3.5,
        4.0
    ],
    "also_spec_mass": False,
    "page_M2": 3.08,
    "rv_legend_loc": "lower left",
    "anchors": [
        "Tycho-2"
    ],
    "albireo_node": [
        6500.0,
        4.0,
        0.0
    ]
}
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
DATALINK = "https://gea.esac.esa.int/data-server/data"
SID = CFG["sid"]


def tap(q, tries=6):
    body = urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q)).encode()
    for a in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(TAP, data=body), timeout=300) as r:
                return list(csv.DictReader(io.StringIO(r.read().decode())))
        except Exception as exc:
            print(f"TAP try {a + 1}: {exc}", file=sys.stderr)
            time.sleep(5 * 2 ** a)
    raise RuntimeError(q)


def datalink(rtype):
    body = urllib.parse.urlencode(dict(VALID_DATA="false", ID=str(SID), RELEASE="Gaia DR4", FORMAT="csv",
                                       DATA_STRUCTURE="DATAMODEL_STANDARD", RETRIEVAL_TYPE=rtype, USE_ZIP_ALWAYS="true")).encode()
    with urllib.request.urlopen(urllib.request.Request(DATALINK, data=body), timeout=600) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    name = [n for n in z.namelist() if n.endswith(".csv")][0]
    return list(csv.DictReader(ln for ln in z.read(name).decode().splitlines() if not ln.startswith("#")))


def write(name, rows, fields):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


CATALOG = {
    "gaiadr4.gaia_source": "phot_g_mean_mag bp_rp",
    "gaiadr4.all_source_astrometry": "ra ra_error dec dec_error parallax parallax_error pmra pmra_error pmdec pmdec_error "
                                     "tentative_parallax_bias ruwe astrometric_excess_noise astrometric_gof_al astrometric_matched_transits",
    "gaiadr4.nss_acceleration_astro": "solution_type significance ruwe astrometric_jitter parallax parallax_error pmra pmdec "
                                      "acceleration_ra acceleration_ra_error acceleration_dec acceleration_dec_error "
                                      "derivative_acceleration_ra derivative_acceleration_ra_error derivative_acceleration_dec derivative_acceleration_dec_error",
    "gaiadr4.nss_non_linear_spectro": "solution_type subtype rv_n_good_obs_primary mean_velocity first_derivative_velocity "
                                      "first_derivative_velocity_error second_derivative_velocity second_derivative_velocity_error",
    "gaiadr4.ap_xp": "teff_gspphot logg_gspphot mh_gspphot mass_flame mass_flame_lower mass_flame_upper lum_flame radius_flame",
    "gaiadr4.ap_rvs": "teff_gspspec_calib logg_gspspec_calib mh_gspspec_calib mass_flame_spec",
    "gaiadr3.gaia_source": "ruwe astrometric_excess_noise pmra pmdec",
    "gaiadr3.nss_acceleration_astro": "nss_solution_type significance pmra pmdec accel_ra accel_ra_error accel_dec accel_dec_error",
}
ANCHOR_FIELDS = ["catalog", "ra_deg", "dec_deg", "ref_epoch_yr", "mean_epoch_ra_yr", "mean_epoch_dec_yr", "pmra", "pmdec",
                 "err_ra_mas", "err_dec_mas", "floor_mas", "use_pm", "pm_err_ra", "pm_err_dec"]


def jd_to_yr(jd):
    return 2000.0 + (float(jd) - 2451545.0) / 365.25


def catalog():
    rows = []
    for table, cols in CATALOG.items():
        r = tap(f"SELECT {', '.join(cols.split())} FROM {table} WHERE source_id = {SID}")
        if not r:
            continue
        rows += [dict(table=table, column=k, value=r[0][k]) for k in cols.split()]
    ea = datalink("EPOCH_ASTROMETRY")
    rows += [dict(table="epoch_astrometry", column=k, value=ea[0][k]) for k in ("ra0", "dec0")]
    write("catalog.csv", rows, ["table", "column", "value"])
    ra, dec = CFG["ra"], CFG["dec"]
    cone = lambda t: f"SELECT * FROM {t} WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, 0.0015))"
    out = []
    if "Tycho-2" in CFG["anchors"]:
        t = tap(cone("public.tycho2"))[0]
        out.append(dict(catalog="Tycho-2", ra_deg=t["ra_mdeg"], dec_deg=t["de_mdeg"], ref_epoch_yr=2000.0, mean_epoch_ra_yr=t["ep_ra_m"],
                        mean_epoch_dec_yr=t["ep_de_m"], pmra=t["pm_ra"], pmdec=t["pm_de"], err_ra_mas=t["e_ra_mdeg"], err_dec_mas=t["e_de_mdeg"],
                        floor_mas=0, use_pm=1, pm_err_ra=t["e_pm_ra"], pm_err_dec=t["e_pm_de"]))
    u = tap(cone("gaiadr1.ucac4_original_valid"))[0]
    out.append(dict(catalog="UCAC4", ra_deg=u["ra"], dec_deg=u["dec"], ref_epoch_yr=2000.0, mean_epoch_ra_yr=u["mean_epoch_ra"],
                    mean_epoch_dec_yr=u["mean_epoch_dec"], pmra=u["pmra"], pmdec=u["pmde"], err_ra_mas=u["ra_error_mean_epoch"],
                    err_dec_mas=u["dec_error_mean_epoch"], floor_mas=10, use_pm=0, pm_err_ra="", pm_err_dec=""))
    u = tap(cone("gaiadr1.urat1_original_valid"))[0]
    out.append(dict(catalog="URAT1", ra_deg=u["ra"], dec_deg=u["dec"], ref_epoch_yr=u["epoch"], mean_epoch_ra_yr=u["epoch"], mean_epoch_dec_yr=u["epoch"],
                    pmra=0, pmdec=0, err_ra_mas=float(u["ra_error"]) * 1e3, err_dec_mas=float(u["dec_error"]) * 1e3, floor_mas=10, use_pm=0, pm_err_ra="", pm_err_dec=""))
    u = tap(cone("gaiadr1.tmass_original_valid"))[0]
    y = jd_to_yr(u["j_date"])
    out.append(dict(catalog="2MASS", ra_deg=u["ra"], dec_deg=u["dec"], ref_epoch_yr=y, mean_epoch_ra_yr=y, mean_epoch_dec_yr=y, pmra=0, pmdec=0,
                    err_ra_mas=float(u["err_maj"]) * 1e3, err_dec_mas=float(u["err_maj"]) * 1e3, floor_mas=20, use_pm=0, pm_err_ra="", pm_err_dec=""))
    u = tap(cone("gaiadr1.allwise_original_valid"))[0]
    y = jd_to_yr(float(u["w1mjd_mean"]) + 2400000.5)
    out.append(dict(catalog="AllWISE", ra_deg=u["ra"], dec_deg=u["dec"], ref_epoch_yr=y, mean_epoch_ra_yr=y, mean_epoch_dec_yr=y, pmra=0, pmdec=0,
                    err_ra_mas=float(u["ra_error"]) * 1e3, err_dec_mas=float(u["dec_error"]) * 1e3, floor_mas=20, use_pm=0, pm_err_ra="", pm_err_dec=""))
    write("anchors_raw.csv", out, ANCHOR_FIELDS)


def _arr(cell):
    s = str(cell).strip().strip("()")
    if s == "":
        return np.full(10, np.nan)
    return np.array([np.nan if x.strip() in ("", "null", "NaN", "nan") else (1.0 if x.strip() == "true" else 0.0 if x.strip() == "false" else float(x))
                     for x in s.split(",")])


def transits(rows):
    """Per-CCD AF centroids used by AGIS -> one along-scan point per transit (inverse-variance means; the sky
    mapper is never used; CCDs > 1060.74 mas from the transit median are dropped). Times: (obs_time_tcb +
    obs_time_bary_corr) in ns since J2010.0 TCB -> days from J2017.5."""
    out = []
    for r in rows:
        w, e, tt = _arr(r["centroid_pos_al"]), _arr(r["centroid_pos_error_al"]), _arr(r["obs_time_tcb"])
        psi, used, cf = _arr(r["scan_pos_angle"]), _arr(r["used_by_agis_al"]) > 0.5, np.nan_to_num(_arr(r["colour_factor_al"]))
        ok = used & np.isfinite(w) & np.isfinite(e) & (e > 0) & np.isfinite(tt)
        ok[0] = False
        if not ok.any():
            continue
        ok &= np.abs(w - np.median(w[ok])) <= 1060.74
        exn = float(r["agis_source_excess_noise"] or 0.0)
        res = {}
        for lab, var in (("s", e ** 2), ("s_agis", e ** 2 + exn ** 2)):
            iv = np.where(ok, 1.0 / var, 0.0)
            res[lab] = (iv, iv.sum())
        iv, siv = res["s"]
        wm = lambda x: float(np.sum(np.where(ok, x, 0.0) * iv) / siv)
        t_ref = np.nanmin(np.where(ok, tt, np.nan))
        t_ns = t_ref + wm(tt - t_ref)
        rad = np.radians(psi)
        out.append(dict(transit_id=r["transit_id"], t=-2739.375 + (t_ns + float(r["obs_time_bary_corr"] or 0.0)) / 86400e9,
                        psi=math.degrees(math.atan2(wm(np.sin(rad)), wm(np.cos(rad)))), pf=float(r["parallax_factor_al"]),
                        w=wm(w), s=1 / math.sqrt(siv), s_agis=1 / math.sqrt(res["s_agis"][1]), cf=wm(cf), n=int(ok.sum())))
    out.sort(key=lambda d: d["t"])
    return out


def epochs():
    ea = datalink("EPOCH_ASTROMETRY")
    tr = transits(ea)
    for d in tr:
        for k in ("t", "psi", "pf", "w", "s", "s_agis", "cf"):
            d[k] = f"{d[k]:.9g}" if k != "t" else f"{d[k]:.8f}"
    write("transits.csv", tr, ["transit_id", "t", "psi", "pf", "w", "s", "s_agis", "cf", "n"])
    rv = datalink("EPOCH_PARAMETERS_RVS_SINGLE")
    path = os.path.join(HERE, "rv_epochs.csv")
    old = {r["transit_id"]: r for r in csv.DictReader(open(path))} if os.path.exists(path) else {}
    rows = []
    for r in sorted(rv, key=lambda r: float(r["obs_time_rv"])):
        if r["rv_validity_flag"] != "true" or r["radial_velocity"] in ("", "NaN"):
            continue
        o = old.get(r["transit_id"], {})
        rows.append(dict(transit_id=r["transit_id"], t=f"{float(r['obs_time_rv']) - 2739.375:.6f}", rv_dr4=r["radial_velocity"],
                         rv_dr4_err=r["radial_velocity_error"], outlier_status=r["outlier_status"], rv_albireo=o.get("rv_albireo", ""),
                         rv_albireo_err=o.get("rv_albireo_err", ""), deblended_ccds=o.get("deblended_ccds", ""), fov=o.get("fov", "")))
    write("rv_epochs.csv", rows, ["transit_id", "t", "rv_dr4", "rv_dr4_err", "outlier_status", "rv_albireo", "rv_albireo_err", "deblended_ccds", "fov"])


def albireo():
    sys.path.insert(0, os.path.join(os.environ["ALBIREO_REPO"], "scripts"))
    sys.path.insert(0, os.path.join(os.environ["ALBIREO_REPO"], "src"))
    import gaia_dr4_rv_quality as rvq
    m = rvq.measure_source(SID, tuple(CFG["albireo_node"]))
    idx = {str(t): i for i, t in enumerate(m["transit_id"])}
    path = os.path.join(HERE, "rv_epochs.csv")
    rows = list(csv.DictReader(open(path)))
    for r in rows:
        i = idx[r["transit_id"]]
        r.update(rv_albireo=f"{m['t_velocity'][i]:.4f}", rv_albireo_err=f"{m['t_sigma'][i]:.4f}",
                 deblended_ccds=int(m["deblended_ccds"][i]), fov=int(m["fov"][i]))
    write("rv_epochs.csv", rows, list(rows[0]))


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    {"catalog": catalog, "epochs": epochs, "albireo": albireo}.get(step, lambda: print(__doc__))()
