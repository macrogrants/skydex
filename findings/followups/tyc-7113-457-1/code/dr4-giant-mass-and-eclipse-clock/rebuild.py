#!/usr/bin/env python3
"""Rebuild the input tables of audit.py from the archives (network). Optional: audit.py runs
offline from the committed tables.

  python3 rebuild.py catalog      Gaia DR4/DR3 TAP rows -> catalog.csv, neighbours.csv
  python3 rebuild.py epochs       Gaia DR4 DataLink epoch photometry and RVS parameters
                                  -> gaia_epoch_phot.csv, rv_epochs.csv (DR4 columns)
  python3 rebuild.py albireo      albireo velocities from the RVS epoch spectra -> rv_epochs.csv
                                  (needs ALBIREO_REPO pointing at albireo, commit 02dd285, with
                                  the BOSZ 2024 node Teff 4000, log g 1.0, [M/H] -0.5)
  python3 rebuild.py asassn FILE  nightly medians from an ASAS-SN Sky Patrol V3 SP3-CSV light
                                  curve -> asassn_nightly.csv. The file used is data/asassn_lc.csv
                                  of github.com/AutoPasha/tyc7113-dark-companion (commit 4d2bf92),
                                  star_id 113562644, release 85548276addd484b
  python3 rebuild.py priority     GitHub creation time of the prior-ellipsoidal-asassn repository

nssvet_summary.csv comes from nssvet (private; branch rv-curves-period-aliases, commit eca3a4a):
  nssvet vet --tables-dir <TAP rows> --epochs <DataLink dir> --out vet.csv
"""
import csv
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SID = 5588248714102218496
RA, DEC = 113.158067, -35.335205
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
DATALINK = "https://gea.esac.esa.int/data-server/data"

COLUMNS = {
    "gaiadr4.gaia_source": "source_id phot_g_mean_mag bp_rp parallax parallax_error tentative_parallax_bias "
                           "radial_velocity radial_velocity_error radial_velocity_origin vbroad vbroad_error vbroad_nb_transits",
    "gaiadr4.nss_two_body_orbit": "solution_id solution_type period period_error t_periastron t_periastron_error eccentricity "
                                  "eccentricity_error inclination inclination_error arg_periastron arg_periastron_error "
                                  "semi_major_axis semi_major_axis_error parallax parallax_error center_of_mass_velocity "
                                  "center_of_mass_velocity_error semi_amplitude_primary semi_amplitude_primary_error "
                                  "significance gof flags",
    "gaiadr4.nss_masses": "m1 m1_lower m1_upper m2 m2_lower m2_upper fluxratio fluxratio_lower fluxratio_upper "
                          "combination_method m1_ref flag",
    "gaiadr4.ap_xp": "teff_gspphot teff_gspphot_lower teff_gspphot_upper logg_gspphot logg_gspphot_lower logg_gspphot_upper "
                     "mh_gspphot ag_gspphot ag_gspphot_lower ag_gspphot_upper distance_gspphot distance_gspphot_lower "
                     "distance_gspphot_upper lum_flame lum_flame_lower lum_flame_upper radius_flame radius_flame_lower "
                     "radius_flame_upper mass_flame mass_flame_lower mass_flame_upper bc_flame bc_flame_lower "
                     "bc_flame_upper teff_flame_model",
    "gaiadr4.ap_rvs": "teff_gspspec_calib teff_gspspec_lower_calib teff_gspspec_upper_calib logg_gspspec_calib "
                      "logg_gspspec_lower_calib logg_gspspec_upper_calib mh_gspspec_calib teff_gspspec_ann logg_gspspec_ann",
    "gaiadr4.vari_long_period_variable": "model_phot_num_frequencies model_phot_frequency model_g_amplitude",
    "gaiadr3.astrophysical_parameters": "teff_gspphot logg_gspphot mh_gspphot ag_gspphot distance_gspphot radius_gspphot "
                                        "radius_flame lum_flame mass_flame",
    "gaiadr3.nss_two_body_orbit": "nss_solution_type period period_error eccentricity semi_amplitude_primary "
                                  "semi_amplitude_primary_error",
}


def tap(adql, tries=6):
    body = urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql)).encode()
    for a in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(TAP, data=body), timeout=300) as r:
                return list(csv.DictReader(io.StringIO(r.read().decode())))
        except Exception as exc:  # timeouts and 5xx
            print(f"TAP try {a + 1}: {exc}", file=sys.stderr)
            time.sleep(5 * 2 ** a)
    raise RuntimeError("TAP failed")


def catalog():
    rows = []
    for table, cols in COLUMNS.items():
        r = tap(f"SELECT {', '.join(cols.split())} FROM {table} WHERE source_id = {SID}")
        assert len(r) == 1, (table, len(r))
        rows += [(table, c, r[0][c]) for c in cols.split()]
    for r in tap(f"SELECT classifier_name, classifier_best_class_name, classifier_best_class_prob, prob_lpv, prob_ell "
                 f"FROM gaiadr4.vari_classifier_result WHERE source_id = {SID}"):
        rows += [(f"gaiadr4.vari_classifier_result[{r['classifier_name']}]", c, r[c])
                 for c in ("classifier_best_class_name", "classifier_best_class_prob", "prob_lpv", "prob_ell")]
    with open(os.path.join(HERE, "catalog.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["table", "column", "value"])
        w.writerows(rows)
    nb = tap(f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, "
             f"DISTANCE(POINT(ra, dec), POINT({RA}, {DEC})) * 3600 AS sep_arcsec FROM gaiadr4.gaia_source "
             f"WHERE 1 = CONTAINS(POINT(ra, dec), CIRCLE({RA}, {DEC}, {20.5 / 3600})) ORDER BY sep_arcsec")
    with open(os.path.join(HERE, "neighbours.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(nb[0]))
        w.writeheader()
        w.writerows(nb)


def datalink(rtype):
    body = urllib.parse.urlencode(dict(VALID_DATA="false", ID=str(SID), RELEASE="Gaia DR4", FORMAT="csv",
                                       DATA_STRUCTURE="DATAMODEL_STANDARD", RETRIEVAL_TYPE=rtype,
                                       USE_ZIP_ALWAYS="true")).encode()
    with urllib.request.urlopen(urllib.request.Request(DATALINK, data=body), timeout=600) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    name = [n for n in z.namelist() if n.endswith(".csv")][0]
    lines = [ln for ln in z.read(name).decode().splitlines() if not ln.startswith("#")]
    return list(csv.DictReader(lines))


def epochs():
    ph = datalink("EPOCH_PHOTOMETRY")
    out = []
    for r in ph:
        row = {"transit_id": r["transit_id"]}
        for b in ("g", "bp", "rp"):
            t = r[f"{b}_obs_time"]
            row[f"{b}_bjd_tdb"] = f"{float(t) + 2455197.5:.6f}" if t not in ("", "nan", "NaN") else ""
            row[f"{b}_flux"], row[f"{b}_flux_error"] = r[f"{b}_flux"], r[f"{b}_flux_error"]
        out.append(row)
    with open(os.path.join(HERE, "gaia_epoch_phot.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    rv = datalink("EPOCH_PARAMETERS_RVS_SINGLE")
    path = os.path.join(HERE, "rv_epochs.csv")
    old = {}
    if os.path.exists(path):
        old = {r["transit_id"]: r for r in csv.DictReader(open(path))}
    rows = []
    for r in sorted(rv, key=lambda r: float(r["obs_time_rv"])):
        o = old.get(r["transit_id"], {})
        rows.append({"transit_id": r["transit_id"], "bjd_tdb": f"{float(r['obs_time_rv']) + 2455197.5:.6f}",
                     "rv_dr4": r["radial_velocity"], "rv_dr4_err": r["radial_velocity_error"],
                     "rv_dr4_valid": r["rv_validity_flag"], "rv_albireo": o.get("rv_albireo", ""),
                     "rv_albireo_err": o.get("rv_albireo_err", ""), "deblended_ccds": o.get("deblended_ccds", ""),
                     "fov": o.get("fov", "")})
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def albireo():
    repo = os.environ["ALBIREO_REPO"]
    sys.path.insert(0, os.path.join(repo, "scripts"))
    import gaia_dr4_rv_quality as rvq        # fetches EPOCH_SPECTRUM_RVS into its own cache
    m = rvq.measure_source(SID, (4000.0, 1.0, -0.5))
    assert m["status"] == "ok", m["status"]
    by_id = {str(t): i for i, t in enumerate(m["transit_id"])}
    path = os.path.join(HERE, "rv_epochs.csv")
    rows = list(csv.DictReader(open(path)))
    for r in rows:
        i = by_id[r["transit_id"]]
        r["rv_albireo"] = f"{m['t_velocity'][i]:.4f}"
        r["rv_albireo_err"] = f"{m['t_sigma'][i]:.4f}"
        r["deblended_ccds"], r["fov"] = int(m["deblended_ccds"][i]), int(m["fov"][i])
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def asassn(sp3):
    """Quality 0, detected; flux over the median of each camera and band, in percent; nightly
    medians (night = floor(BJD - 0.5)) with at least 2 points; camera-band sets of >= 20 points."""
    rows = [r for r in csv.DictReader(ln for ln in open(sp3) if not ln.startswith("#"))
            if r["quality"] == "0" and r["detected"] == "1" and r["flux"]]
    groups = {}
    for r in rows:
        groups.setdefault((r["camera"], r["band"]), []).append(r)
    out = []
    for (cam, band), g in sorted(groups.items()):
        if len(g) < 20:
            continue
        f = np.array([float(r["flux"]) for r in g])
        t = np.array([float(r["bjd"]) for r in g])
        d = (f / np.median(f) - 1) * 100
        night = np.floor(t - 0.5)
        for n in np.unique(night):
            m = night == n
            if m.sum() >= 2:
                out.append((round(t[m].mean(), 5), round(float(np.median(d[m])), 4), band, cam, int(m.sum())))
    out.sort(key=lambda r: (r[2], r[3], r[0]))
    with open(os.path.join(HERE, "asassn_nightly.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["bjd", "dflux_pct", "band", "camera", "n_points"])
        w.writerows(out)


def priority():
    req = urllib.request.Request("https://api.github.com/repos/AutoPasha/tyc7113-dark-companion",
                                 headers={"User-Agent": "skydex-followup", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        meta = json.load(r)
    print("created_at", meta["created_at"], "pushed_at", meta["pushed_at"])


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    {"catalog": catalog, "epochs": epochs, "albireo": albireo, "priority": priority,
     "asassn": lambda: asassn(sys.argv[2])}.get(step, lambda: print(__doc__))()
