"""End-to-end live reproducible 3D orbital, spectroscopic, photometric, and imaging analysis
for TYC 8586-3216-1 (Gaia DR4 5317110899047503232 / TIC 122417196 / 2MASS J08544531-5509368).

Usage:
  python3 -I findings/code/tyc-8586-3216-1/reproduce.py            # full live archive run
  python3 -I findings/code/tyc-8586-3216-1/reproduce.py --offline  # offline verification from data_bundle.json

Dependencies:
  Offline mode: numpy, scipy, astropy, matplotlib, pillow
  Live mode:    also duckdb, requests

Outputs:
  findings/code/tyc-8586-3216-1/data_bundle.json
  findings/code/tyc-8586-3216-1/results.json
  findings/assets/tyc-8586-3216-1/cutout.webp
  findings/assets/tyc-8586-3216-1/figure.webp
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
import time
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

SID = 5317110899047503232
UA = {"User-Agent": "skydex-tyc-8586-3216-1-reproduce/1.1"}
S3 = "https://gaia-dr4.eu-1.cdn77-storage.com/"

CODE_DIR = Path(__file__).resolve().parent
REPO_ROOT = CODE_DIR.parents[2]
ASSET_DIR = REPO_ROOT / "findings" / "assets" / "tyc-8586-3216-1"
ASSET_DIR.mkdir(parents=True, exist_ok=True)

# Pecaut & Mamajek (2013; v2022.04.16) empirical main-sequence Gaia M_G vs mass (Msun)
PM_MASS = np.array([0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20, 1.25, 1.35, 1.45, 1.55, 1.65, 1.80, 2.00, 2.20, 2.50])
PM_MG = np.array([9.40, 8.40, 7.45, 6.55, 5.73, 5.03, 4.71, 4.17, 3.63, 3.48, 3.19, 2.90, 2.61, 2.32, 1.84, 1.26, 0.82, 0.30])


def ms_mg(mass_msun: float) -> float:
    return float(np.interp(mass_msun, PM_MASS, PM_MG))


def sid_to_quat(s: int) -> str:
    hp12 = s >> 35
    base = hp12 >> 24
    rem = hp12 & ((1 << 24) - 1)
    digits = "".join(reversed([str((rem >> (2 * i)) & 3) for i in range(12)]))
    return {10: "A", 11: "B"}.get(base, str(base)) + digits


def mjd_to_jyear(mjd: float) -> float:
    return 2000.0 + (mjd - 51544.5) / 365.25


def mjd_to_iso_date(mjd: float) -> str:
    from astropy.time import Time
    return Time(mjd, format="mjd", scale="utc").iso[:10]


def solve_E(M: np.ndarray, e: float) -> np.ndarray:
    E = M.copy()
    for _ in range(18):
        E = E - (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
    return E


def solve_m2(m1: float, rhs: float) -> float:
    lo, hi = 0.01, 100.0
    for _ in range(64):
        mid = 0.5 * (lo + hi)
        if (mid**3) / ((m1 + mid) ** 2) < rhs:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def fetch_live_bundle() -> tuple[dict, dict]:
    """Fetch all live public archive inputs and return (data_bundle, fits_imgs)."""
    import duckdb
    import requests
    from astropy.io import fits
    from astropy.wcs import WCS

    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    qstr = sid_to_quat(SID)

    def fetch_table(pref: str, cols: str = "*"):
        for L in range(7, 0, -1):
            r = requests.get(S3 + f"?prefix={pref}region={qstr[:L]}/", timeout=20, headers=UA)
            if r.status_code != 200:
                continue
            ks = [S3 + k for k in re.findall(r"<Key>([^<]+)</Key>", r.text) if k.endswith(".parquet")]
            if ks:
                rel = con.execute(f"SELECT {cols} FROM read_parquet({ks}) WHERE source_id = {SID}")
                return [d[0] for d in rel.description], rel.fetchall(), ks
        return None, None, []

    print("[1/7] Fetching Gaia DR4 astrometry, spectroscopy, photometry, and catalog audit...", flush=True)
    # Query all 10 Gaia DR4 orbital/binary tables + exoplanet table; never turn missing tables into 0
    orbit_table_counts: dict[str, int | str] = {}
    for pref in [
        "Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit/data/",
        "Gaia/gdr4/Non-single_stars/NssTwoBodyOrbitSupp/data/",
        "Gaia/gdr4/Non-single_stars/NssMasses/data/",
        "Gaia/gdr4/Non-single_stars/NssMassesSupp/data/",
        "Gaia/gdr4/Non-single_stars/NssMultipleOrbits/data/",
        "Gaia/gdr4/Non-single_stars/NssMultipleOrbitsSupp/data/",
        "Gaia/gdr4/Non-single_stars/NssResolvedPair/data/",
        "Gaia/gdr4/Spectroscopy/RvsTwoBodyOrbit/data/",
        "Gaia/gdr4/Spectroscopy/RvsEpochParametersDouble/data/",
    ]:
        tname = pref.split("/")[3]
        cols_t, rows_t, ks_t = fetch_table(pref, "count(*)")
        if not ks_t or rows_t is None:
            raise RuntimeError(f"Failed to locate regional parquet shard for {tname} (region {qstr})")
        orbit_table_counts[tname] = int(rows_t[0][0])

    bh_cnt = con.execute(
        f"SELECT count(*) FROM read_parquet('{S3}Gaia/gdr4/Performance_verification/BhTwoBodyOrbit/data/BhTwoBodyOrbit.parquet') WHERE source_id={SID}"
    ).fetchall()[0][0]
    orbit_table_counts["BhTwoBodyOrbit"] = int(bh_cnt)

    # Also check GaiaExoplanetCandidates directly on CDN77
    r_ex = requests.get(S3 + "?prefix=Gaia/gdr4/Performance_verification/GaiaExoplanetCandidates/data/", timeout=20, headers=UA)
    ex_ks = [S3 + k for k in re.findall(r"<Key>([^<]+)</Key>", r_ex.text) if k.endswith(".parquet")]
    if ex_ks:
        ex_cnt = con.execute(f"SELECT count(*) FROM read_parquet({ex_ks}) WHERE source_id={SID}").fetchall()[0][0]
        orbit_table_counts["GaiaExoplanetCandidates"] = int(ex_cnt)
    else:
        orbit_table_counts["GaiaExoplanetCandidates"] = "not_checked"

    asa_cols, asa_rows, _ = fetch_table(
        "Gaia/gdr4/All-source/AllSourceAstrometry/data/",
        "ra, dec, parallax, parallax_error, tentative_parallax_bias, pmra, pmdec, ruwe, "
        "astrometric_excess_noise, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, "
        "blended_transits, matched_multi_peak_transits, visibility_periods_used, "
        "sea_num_components, quality_flag, spurious_class, unreliable_astrometry",
    )
    asa = dict(zip(asa_cols, asa_rows[0]))

    acc_cols, acc_rows, _ = fetch_table(
        "Gaia/gdr4/Non-single_stars/NssAccelerationAstro/data/",
        "solution_type, ra, dec, parallax, parallax_error, pmra, pmdec, "
        "acceleration_ra, acceleration_ra_error, acceleration_dec, acceleration_dec_error, "
        "derivative_acceleration_ra, derivative_acceleration_ra_error, "
        "derivative_acceleration_dec, derivative_acceleration_dec_error, significance, gof, ruwe, tuwe",
    )
    nss_acc = dict(zip(acc_cols, acc_rows[0]))

    sp_cols, sp_rows, _ = fetch_table(
        "Gaia/gdr4/SpuriousSignal/data/",
        "astro_circ_freq, astro_circ_freq_fap, astro_circ_scanangle_freq_fap, "
        "astro_scanangle_ampl35, astro_scanangle_sig35, astro_scanangle_red_chi2, phot_g_scanangle_red_chi2",
    )
    spurious = dict(zip(sp_cols, sp_rows[0]))

    gs_cols, gs_rows, gs_ks = fetch_table(
        "Gaia/gdr4/GaiaSource/data/",
        "phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp",
    )
    gs_phot = dict(zip(gs_cols, gs_rows[0]))
    ra0_as, dec0_as = float(asa["ra"]), float(asa["dec"])
    cosd_as = math.cos(math.radians(dec0_as))
    nb_rows = con.execute(
        f"SELECT source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec FROM read_parquet({gs_ks}) "
        f"WHERE ra BETWEEN {ra0_as - 0.025} AND {ra0_as + 0.025} AND dec BETWEEN {dec0_as - 0.015} AND {dec0_as + 0.015}"
    ).fetchall()
    neighbors = []
    for n in nb_rows:
        sep = 3600.0 * math.hypot((n[1] - ra0_as) * cosd_as, n[2] - dec0_as)
        if 0.01 < sep <= 50.0:
            neighbors.append({
                "source_id": int(n[0]),
                "ra": float(n[1]),
                "dec": float(n[2]),
                "sep_arcsec": round(sep, 2),
                "g_mag": round(float(n[3]), 3),
                "parallax": round(float(n[4]), 3) if n[4] is not None else None,
            })
    neighbors.sort(key=lambda x: x["sep_arcsec"])

    ap_rvs_c, ap_rvs_r, _ = fetch_table(
        "Gaia/gdr4/Astrophysical_parameters/ApRvs/data/",
        "teff_gspspec_calib, teff_gspspec_lower_calib, teff_gspspec_upper_calib, "
        "logg_gspspec_calib, logg_gspspec_lower_calib, logg_gspspec_upper_calib, "
        "mh_gspspec_calib, mh_gspspec_lower_calib, mh_gspspec_upper_calib, radius_flame_spec",
    )
    ap_rvs = dict(zip(ap_rvs_c, ap_rvs_r[0]))
    ap_xp_c, ap_xp_r, _ = fetch_table(
        "Gaia/gdr4/Astrophysical_parameters/ApXp/data/",
        "teff_gspphot, logg_gspphot, mh_gspphot, ag_gspphot, ebpminrp_gspphot",
    )
    ap_xp = dict(zip(ap_xp_c, ap_xp_r[0]))
    _, mc_r, _ = fetch_table("Gaia/gdr4/Astrophysical_parameters/McmcSamplesGspPhot/data/", "mass, radius, logage, absmag_g")
    mc_mass = np.asarray(mc_r[0][0], float)
    mc_rad = np.asarray(mc_r[0][1], float)
    mc_absmag = np.asarray(mc_r[0][3], float)
    gsp_mcmc = {
        "mass_p16": round(float(np.percentile(mc_mass, 16)), 3),
        "mass_p50": round(float(np.percentile(mc_mass, 50)), 3),
        "mass_p84": round(float(np.percentile(mc_mass, 84)), 3),
        "radius_p50": round(float(np.percentile(mc_rad, 50)), 2),
        "absmag_g_p50": round(float(np.percentile(mc_absmag, 50)), 3),
    }

    _, ast_rows, _ = fetch_table(
        "Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/data/",
        "transit_id, ra0, dec0, obs_time_tcb, scan_pos_angle, parallax_factor_al, "
        "centroid_pos_al, centroid_pos_error_al, used_by_agis_al",
    )
    ast_rows.sort(key=lambda r: r[0])
    ra0_ref, dec0_ref = float(ast_rows[0][1]), float(ast_rows[0][2])
    transits = []
    for row in ast_rows:
        c = np.asarray(row[6], float)
        e = np.asarray(row[7], float)
        u = np.asarray(row[8], bool)
        ok = u & np.isfinite(c) & np.isfinite(e) & (e > 0)
        if not ok.any():
            continue
        wt = 1.0 / (e[ok] ** 2)
        t_mjd = float(np.mean(np.asarray(row[3], float)[ok]) / 86400e9) + 55197.0
        pa = np.asarray(row[4], float)
        psi_deg = float(np.mean(pa[ok])) if pa.ndim > 0 else float(pa)
        pfa = np.asarray(row[5], float)
        pf = float(np.mean(pfa[ok])) if pfa.ndim > 0 else float(pfa)
        w_al = float(np.sum(wt * c[ok]) / np.sum(wt))
        err_al = float(1.0 / np.sqrt(np.sum(wt)))
        transits.append({
            "mjd": round(t_mjd, 5),
            "psi_deg": round(psi_deg, 4),
            "pf": round(pf, 6),
            "w_al": round(w_al, 5),
            "err_al": round(err_al, 5),
        })
    transits.sort(key=lambda x: x["mjd"])

    _, rv_rows, _ = fetch_table(
        "Gaia/gdr4/Spectroscopy/RvsEpochParametersSingle/data/",
        "obs_time_rv + 55197.0 AS mjd, radial_velocity, radial_velocity_error, rv_validity_flag, rv_assumed_sb2",
    )
    rv_epochs = []
    sb2_count = 0
    for mjd, rv, err, valid, sb2 in sorted(rv_rows, key=lambda r: r[0]):
        if valid and rv is not None and err is not None and np.isfinite(rv) and np.isfinite(err) and err < 8.0:
            rv_epochs.append({"mjd": round(float(mjd), 5), "rv": round(float(rv), 4), "err": round(float(err), 4)})
            if sb2:
                sb2_count += 1

    _, rspec_rows, _ = fetch_table(
        "Gaia/gdr4/Spectroscopy/RvsMeanSpectrum/data/",
        "combined_transits, combined_ccds, deblended_ccds, is_contaminated, flux, flux_error",
    )
    ct, cc, dc, ic, fl, fe = rspec_rows[0]
    fl = np.asarray(fl, float)
    fe = np.asarray(fe, float)
    wl_nm = np.linspace(846.0, 870.0, len(fl))
    rvs_spec = {
        "combined_transits": int(ct),
        "combined_ccds": int(cc),
        "deblended_ccds": int(dc),
        "is_contaminated": bool(ic),
        "median_snr_per_pix": round(float(np.nanmedian(fl / fe)), 1),
        "wl_nm_ds": [round(float(x), 3) for x in wl_nm[::2]],
        "flux_ds": [round(float(x), 4) for x in fl[::2]],
    }

    _, ep_rows, _ = fetch_table("Gaia/gdr4/Photometry/EpochPhotometry/data/", "g_obs_time, g_mag")
    g_mags = np.array([r[1] for r in ep_rows if r[1] is not None and np.isfinite(r[1])])
    gaia_phot_summary = {
        "n_g_epochs": int(len(g_mags)),
        "g_median": round(float(np.median(g_mags)), 4),
        "g_std_mmag": round(float(np.std(g_mags) * 1000.0), 2),
        "g_ptp_mmag": round(float(np.ptp(g_mags) * 1000.0), 2),
    }

    print("[2/7] Fetching 2MASS (1998.91) & AllWISE (IRSA TAP with Harvard VizieR fallback)...", flush=True)
    def irsa_csv_try(query: str, expected_col: str) -> dict | None:
        for attempt in range(2):
            try:
                resp = requests.post(
                    "https://irsa.ipac.caltech.edu/TAP/sync",
                    data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query},
                    timeout=12,
                    headers=UA,
                )
                if resp.status_code == 200 and resp.text.startswith(expected_col):
                    rows = list(csv.DictReader(io.StringIO(resp.text)))
                    if rows:
                        return rows[0]
            except Exception:
                pass
            time.sleep(1.0)
        return None

    def vizier_cfa_row(source: str, out_cols: str) -> dict:
        resp = requests.get(
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",
            params={"-source": source, "-c": f"{ra0_ref:.6f} {dec0_ref:+.6f}", "-c.rs": "6", "-out": out_cols},
            timeout=20,
            headers=UA,
        )
        resp.raise_for_status()
        lines = [l for l in resp.text.splitlines() if l and not l.startswith("#")]
        if len(lines) < 4:
            raise RuntimeError(f"VizieR CfA {source} returned no rows")
        hdr = [c.strip() for c in lines[0].split("\t")]
        vals = [c.strip() for c in lines[3].split("\t")]
        return dict(zip(hdr, vals))

    q2m = f"SELECT TOP 1 designation, ra, dec, jdate, j_m, j_cmsig, h_m, h_cmsig, k_m, k_cmsig FROM fp_psc WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra0_ref:.6f},{dec0_ref:.6f},0.0015))=1"
    tm = irsa_csv_try(q2m, "designation")
    if tm is not None:
        twomass = {
            "designation": "2MASS J" + tm["designation"],
            "ra": float(tm["ra"]), "dec": float(tm["dec"]),
            "mjd": round(float(tm["jdate"]) - 2400000.5, 4),
            "j_mag": float(tm["j_m"]), "j_err": float(tm["j_cmsig"]),
            "h_mag": float(tm["h_m"]), "h_err": float(tm["h_cmsig"]),
            "k_mag": float(tm["k_m"]), "k_err": float(tm["k_cmsig"]),
        }
    else:
        vz = vizier_cfa_row("II/246/out", "RAJ2000,DEJ2000,2MASS,JD,Jmag,e_Jmag,Hmag,e_Hmag,Kmag,e_Kmag")
        twomass = {
            "designation": "2MASS J" + vz["2MASS"],
            "ra": float(vz["RAJ2000"]), "dec": float(vz["DEJ2000"]),
            "mjd": round(float(vz["JD"]) - 2400000.5, 4),
            "j_mag": float(vz["Jmag"]), "j_err": float(vz["e_Jmag"]),
            "h_mag": float(vz["Hmag"]), "h_err": float(vz["e_Hmag"]),
            "k_mag": float(vz["Kmag"]), "k_err": float(vz["e_Kmag"]),
        }

    qaw = f"SELECT TOP 1 designation, ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro, w3mpro, w3sigmpro, w4mpro FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra0_ref:.6f},{dec0_ref:.6f},0.0015))=1"
    aw = irsa_csv_try(qaw, "designation")
    if aw is not None:
        allwise = {
            "designation": "WISEA " + aw["designation"],
            "w1": float(aw["w1mpro"]), "w1_err": float(aw["w1sigmpro"]),
            "w2": float(aw["w2mpro"]), "w2_err": float(aw["w2sigmpro"]),
            "w3": float(aw["w3mpro"]), "w3_err": float(aw["w3sigmpro"]),
        }
    else:
        vz = vizier_cfa_row("II/328/allwise", "AllWISE,W1mag,e_W1mag,W2mag,e_W2mag,W3mag,e_W3mag")
        allwise = {
            "designation": "WISEA " + vz["AllWISE"],
            "w1": float(vz["W1mag"]), "w1_err": float(vz["e_W1mag"]),
            "w2": float(vz["W2mag"]), "w2_err": float(vz["e_W2mag"]),
            "w3": float(vz["W3mag"]), "w3_err": float(vz["e_W3mag"]),
        }

    print("[3/7] Fetching SkyMapper DR4 u,v,g,r,i,z photometry + FITS cutouts...", flush=True)
    qsm = (
        "SELECT TOP 3 object_id, raj2000, dej2000, u_psf, e_u_psf, v_psf, e_v_psf, "
        "g_psf, e_g_psf, r_psf, e_r_psf, i_psf, e_i_psf, z_psf, e_z_psf, flags FROM dr4.master "
        f"WHERE 1=CONTAINS(POINT('ICRS', raj2000, dej2000), CIRCLE('ICRS', {ra0_ref:.6f}, {dec0_ref:.6f}, 0.002))"
    )
    sm_row = list(csv.DictReader(io.StringIO(requests.post("https://api.skymapper.nci.org.au/public/tap/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": qsm}, timeout=30, headers=UA).text)))[0]
    skymapper = {
        "object_id": sm_row["object_id"],
        "u": float(sm_row["u_psf"]), "e_u": float(sm_row["e_u_psf"]),
        "v": float(sm_row["v_psf"]), "e_v": float(sm_row["e_v_psf"]),
        "g": float(sm_row["g_psf"]), "e_g": float(sm_row["e_g_psf"]),
        "r": float(sm_row["r_psf"]), "e_r": float(sm_row["e_r_psf"]),
        "i": float(sm_row["i_psf"]), "e_i": float(sm_row["e_i_psf"]),
        "z": float(sm_row["z_psf"]), "e_z": float(sm_row["e_z_psf"]),
        "flags": int(sm_row["flags"]),
    }

    siap_url = f"https://api.skymapper.nci.org.au/public/siap/dr4/query?POS={ra0_ref},{dec0_ref}&SIZE=0.025&BAND=g,r,i&FORMAT=image/fits&INTERSECT=covers&RESPONSEFORMAT=CSV"
    siap_rows = list(csv.DictReader(io.StringIO(requests.get(siap_url, timeout=30, headers=UA).text)))
    fits_imgs = {}
    wcs_check = {}
    for band in ("g", "r", "i"):
        b_rows = [r for r in siap_rows if r.get("band") == band]
        shallow = [r for r in b_rows if 4.0 <= float(r.get("exptime") or 999) <= 45.0]
        chosen = sorted(shallow, key=lambda r: -float(r["exptime"]))[0] if shallow else sorted(b_rows, key=lambda r: float(r.get("exptime") or 999))[0]
        rf = requests.get(chosen["get_fits"], timeout=30, headers=UA)
        with fits.open(io.BytesIO(rf.content)) as hdul:
            img = np.asarray(hdul[0].data, float)
            w = WCS(hdul[0].header)
            fits_imgs[band] = {"img": img, "wcs": w, "exptime": float(chosen.get("exptime") or 0)}
            shifts = []
            for nb in [x for x in neighbors if 14.0 <= x["g_mag"] <= 18.0 and 8.0 <= x["sep_arcsec"] <= 35.0][:6]:
                px, py = w.world_to_pixel_values(nb["ra"], nb["dec"])
                ix, iy = int(round(float(px))), int(round(float(py)))
                if 6 <= ix < img.shape[1] - 6 and 6 <= iy < img.shape[0] - 6:
                    sub = img[iy - 4:iy + 5, ix - 4:ix + 5]
                    sub_pos = np.maximum(sub - np.nanmedian(sub), 0.0)
                    if sub_pos.sum() > 0:
                        yy, xx = np.mgrid[iy - 4:iy + 5, ix - 4:ix + 5]
                        shifts.append((float((xx * sub_pos).sum() / sub_pos.sum()) - float(px),
                                       float((yy * sub_pos).sum() / sub_pos.sum()) - float(py)))
            if shifts:
                wcs_check[band] = {
                    "n_stars": len(shifts),
                    "dx_px": round(float(np.median([s[0] for s in shifts])), 2),
                    "dy_px": round(float(np.median([s[1] for s in shifts])), 2),
                    "exptime_s": float(chosen.get("exptime") or 0),
                }

    print("[4/7] Fetching ASAS-SN V3 8.5-yr light curve + prior-art checks (SB9, Paliwal)...", flush=True)
    rlc = requests.get("https://asassn-v3.ifa.hawaii.edu/v3/stars/102454597/lc?format=csv", timeout=35, headers=UA)
    lc_lines = [l for l in rlc.text.splitlines() if l and not l.startswith("#")]
    asassn_pts = []
    for row in csv.DictReader(io.StringIO("\n".join(lc_lines))):
        if row["quality"] == "0" and row["detected"] == "1" and row["band"] == "g":
            asassn_pts.append((float(row["bjd"]) - 2400000.5, float(row["mag"]), float(row["mag_err"])))
    asassn_pts.sort()
    as_mjd = np.array([p[0] for p in asassn_pts])
    as_mag = np.array([p[1] for p in asassn_pts])
    nightly = {}
    for mjd, mag, _ in asassn_pts:
        nightly.setdefault(int(mjd), []).append(mag)
    asassn_nightly = [[k, round(float(np.median(v)), 4)] for k, v in sorted(nightly.items())]
    asassn_summary = {
        "star_id": 102454597,
        "name": "AV3_085445.30-550936.8",
        "n_clean_g": int(len(as_mag)),
        "n_nights": int(len(asassn_nightly)),
        "mjd_min": round(float(as_mjd.min()), 2),
        "mjd_max": round(float(as_mjd.max()), 2),
        "span_yr": round(float((as_mjd.max() - as_mjd.min()) / 365.25), 2),
        "g_median": round(float(np.median(as_mag)), 4),
        "g_std_mmag": round(float(np.std(as_mag) * 1000.0), 1),
        "g_p05": round(float(np.percentile(as_mag, 5)), 3),
        "g_p95": round(float(np.percentile(as_mag, 95)), 3),
        "nightly_mjd_mag": asassn_nightly,
    }

    # Live prior-art checks with explicit status handling (non-complete status -> "not_run")
    prior_checks: dict[str, dict] = {}
    # SB9 via Harvard VizieR mirror + Capella control
    try:
        r_sb9 = requests.get(
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",
            params={"-source": "B/sb9/main", "-c": f"{ra0_ref:.5f} {dec0_ref:+.5f}", "-c.rm": "5"},
            timeout=15,
            headers=UA,
        )
        r_ctrl = requests.get(
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",
            params={"-source": "B/sb9/main", "-c": "79.1723 +45.9980", "-c.rm": "5"},
            timeout=15,
            headers=UA,
        )
        if r_sb9.status_code == 200 and r_ctrl.status_code == 200:
            t_rows = [l for l in r_sb9.text.splitlines() if l and not l.startswith("#") and not l.startswith("-")]
            c_rows = [l for l in r_ctrl.text.splitlines() if l and not l.startswith("#") and not l.startswith("-")]
            # Header + units = 2 lines when rows exist; 0 lines when empty
            n_t = max(0, len(t_rows) - 2) if t_rows else 0
            n_c = max(0, len(c_rows) - 2) if c_rows else 0
            prior_checks["sb9_cfa"] = {"status": "checked" if n_c > 0 else "not_run", "target_rows": n_t, "capella_ctrl_rows": n_c}
        else:
            prior_checks["sb9_cfa"] = {"status": "not_run"}
    except Exception:
        prior_checks["sb9_cfa"] = {"status": "not_run"}

    # Paliwal Zenodo 24764959 live check
    try:
        rz = requests.get("https://zenodo.org/api/records/24764959", timeout=15, headers=UA)
        if rz.status_code == 200:
            csv_files = [f for f in rz.json().get("files", []) if f["key"].endswith(".csv")]
            if csv_files:
                rf = requests.get(csv_files[0]["links"]["self"], timeout=20, headers=UA)
                if rf.status_code == 200:
                    prior_checks["paliwal_zenodo_24764959"] = {
                        "status": "checked",
                        "file": csv_files[0]["key"],
                        "n_rows": max(0, len(rf.text.splitlines()) - 1),
                        "matched": str(SID) in rf.text,
                    }
                else:
                    prior_checks["paliwal_zenodo_24764959"] = {"status": "not_run"}
            else:
                prior_checks["paliwal_zenodo_24764959"] = {"status": "not_run"}
        else:
            prior_checks["paliwal_zenodo_24764959"] = {"status": "not_run"}
    except Exception:
        prior_checks["paliwal_zenodo_24764959"] = {"status": "not_run"}

    bundle = {
        "source_id": SID,
        "ra0_ref": ra0_ref,
        "dec0_ref": dec0_ref,
        "orbit_table_counts": orbit_table_counts,
        "asa": asa,
        "nss_acc": nss_acc,
        "spurious": spurious,
        "gs_phot": gs_phot,
        "ap_rvs": ap_rvs,
        "ap_xp": ap_xp,
        "gsp_mcmc": gsp_mcmc,
        "neighbors_top8": neighbors[:8],
        "transits": transits,
        "rv_epochs": rv_epochs,
        "rv_sb2_count": sb2_count,
        "rvs_spec": rvs_spec,
        "gaia_phot_summary": gaia_phot_summary,
        "twomass": twomass,
        "allwise": allwise,
        "skymapper": skymapper,
        "wcs_check": wcs_check,
        "asassn_summary": asassn_summary,
        "prior_checks": prior_checks,
        "galex_status": "not_run_no_ais_coverage",
    }
    return bundle, fits_imgs


def collapse_visits(transits: list[dict], gap_d: float = 1.5) -> list[dict]:
    visits = []
    cur = [transits[0]]
    for tr in transits[1:]:
        if tr["mjd"] - cur[-1]["mjd"] < gap_d:
            cur.append(tr)
        else:
            visits.append(cur)
            cur = [tr]
    visits.append(cur)
    return [
        {"visit_id": vid, "n_tr": len(grp), "mjd_mean": round(float(np.mean([g["mjd"] for g in grp])), 4), "transits": grp}
        for vid, grp in enumerate(visits)
    ]


def run_orbit_analysis(bundle: dict) -> dict:
    """Coupled 3D Campbell analysis with calibrated jitter, self-consistent luminous-companion
    joint fits, true M2 profile likelihood, leak-free CV, and 500-draw visit-block bootstrap.
    """
    print("[5/7] Running coupled 3D Campbell suite, luminous-companion joint grid, CV, and 500-draw bootstrap...", flush=True)
    transits = bundle["transits"]
    visits = collapse_visits(transits, gap_d=1.5)
    rv_ep = bundle["rv_epochs"]
    ra0_ref, dec0_ref = bundle["ra0_ref"], bundle["dec0_ref"]
    cosd = math.cos(math.radians(dec0_ref))
    tm = bundle["twomass"]
    zp_bias = float(bundle["asa"]["tentative_parallax_bias"])

    logg_spec = float(bundle["ap_rvs"]["logg_gspspec_calib"])
    rad_spec = float(bundle["ap_rvs"]["radius_flame_spec"])
    m1_spec = round((10.0 ** logg_spec / 27420.0) * (rad_spec ** 2), 3)
    m1_gsp = float(bundle["gsp_mcmc"]["mass_p50"])

    t_a = np.array([x["mjd"] for x in transits], float)
    psi_r = np.radians(np.array([x["psi_deg"] for x in transits], float))
    pf = np.array([x["pf"] for x in transits], float)
    wal = np.array([x["w_al"] for x in transits], float)
    eal = np.array([x["err_al"] for x in transits], float)
    dt_yr = (t_a - 57936.0) / 365.25
    s_p, c_p = np.sin(psi_r), np.cos(psi_r)
    # Astrometric per-transit jitter tuned so reduced chi2 ~ 1
    jit_ast = 0.018
    W = 1.0 / np.sqrt(eal**2 + jit_ast**2)

    t_rv = np.array([x["mjd"] for x in rv_ep], float)
    v_rv = np.array([x["rv"] for x in rv_ep], float)
    e_rv = np.maximum(np.array([x["err"] for x in rv_ep], float), 0.5)

    mjd_2m = tm["mjd"]
    dt_2m = (mjd_2m - 57936.0) / 365.25
    dx_2m = (tm["ra"] - ra0_ref) * 3.6e6 * cosd
    dy_2m = (tm["dec"] - dec0_ref) * 3.6e6
    sig_2m = 80.0

    X5 = np.column_stack([s_p, c_p, pf, dt_yr * s_p, dt_yr * c_p])
    b5, *_ = np.linalg.lstsq(X5 * W[:, None], wal * W, rcond=None)
    rms_5p_ast = float(np.std(wal - X5 @ b5))
    chi2_5p_ast = float(np.sum(((wal - X5 @ b5) * W) ** 2))

    def fit_coupled(
        idx_a: np.ndarray,
        idx_r: np.ndarray,
        fix_dark: bool = True,
        use_2m: bool = True,
        zp_val: float = zp_bias,
        add_h8: bool = False,
        P_fixed_yr: float | None = None,
        M2_fixed: tuple[float, float] | None = None,
        fdil_fixed: float | None = None,
        dx2_override: float | None = None,
        dy2_override: float | None = None,
        p_init: np.ndarray | None = None,
    ):
        ta_, sp_, cp_, pf_, dt_, wal_, W_ = t_a[idx_a], s_p[idx_a], c_p[idx_a], pf[idx_a], dt_yr[idx_a], wal[idx_a], W[idx_a]
        psi_sub = psi_r[idx_a]
        tr_, vr_, er_ = t_rv[idx_r], v_rv[idx_r], e_rv[idx_r]
        cols5 = [sp_, cp_, pf_, dt_ * sp_, dt_ * cp_]
        if add_h8:
            for k_h in (2, 3, 4, 5):
                cols5.extend([np.sin(k_h * psi_sub), np.cos(k_h * psi_sub)])
        X_base = np.column_stack(cols5)
        n_lin = X_base.shape[1]

        dx2_u = dx_2m if dx2_override is None else dx2_override
        dy2_u = dy_2m if dy2_override is None else dy2_override
        if use_2m:
            r_ra = np.zeros(n_lin); r_ra[0] = 1.0; r_ra[3] = dt_2m
            r_dc = np.zeros(n_lin); r_dc[1] = 1.0; r_dc[4] = dt_2m
            X_all_base = np.vstack([X_base, r_ra, r_dc])
            y_all = np.concatenate([wal_, [dx2_u, dy2_u]])
            W_all = np.concatenate([W_, [1.0 / sig_2m, 1.0 / sig_2m]])
        else:
            X_all_base, y_all, W_all = X_base, wal_, W_

        def unpack(p):
            if P_fixed_yr is not None:
                P_d = P_fixed_yr * 365.25
                Tp, e, inc, w, Om, K, gam = p[:7]
                fdil = (1.0 if fdil_fixed is None else fdil_fixed) if fix_dark else p[7]
            else:
                P_d, Tp, e, inc, w, Om, K, gam = p[:8]
                fdil = (1.0 if fdil_fixed is None else fdil_fixed) if fix_dark else p[8]
            if M2_fixed is not None:
                m1_f, m2_f = M2_fixed
                fM_f = (m2_f**3) / ((m1_f + m2_f) ** 2)
                K = ((2.0 * np.pi * 1.3271244e20 / (P_d * 86400.0)) ** (1.0 / 3.0)) * abs(math.sin(inc)) * (fM_f ** (1.0 / 3.0)) / math.sqrt(max(1e-6, 1.0 - e * e)) / 1000.0
            return P_d, Tp, e, inc, w, Om, K, gam, fdil

        def eval_model(p):
            P_d, Tp, e, inc, w, Om, K, gam, fdil = unpack(p)
            M = 2.0 * np.pi * ((ta_ - Tp) / P_d)
            E = solve_E(M, e)
            X, Y = np.cos(E) - e, np.sqrt(max(1e-6, 1.0 - e * e)) * np.sin(E)
            a1_au = (K * 1000.0) * (P_d * 86400.0) * math.sqrt(max(1e-6, 1.0 - e * e)) / (2.0 * np.pi * max(abs(math.sin(inc)), 0.05) * 1.4959787e11)
            cw, sw, cO, sO, ci = math.cos(w), math.sin(w), math.cos(Om), math.sin(Om), math.cos(inc)
            uA, uB = fdil * a1_au * (cw * cO - sw * sO * ci), fdil * a1_au * (cw * sO + sw * cO * ci)
            uF, uG = fdil * a1_au * (-sw * cO - cw * sO * ci), fdil * a1_au * (-sw * sO + cw * cO * ci)
            orb_g = uA * X * cp_ + uB * X * sp_ + uF * Y * cp_ + uG * Y * sp_
            X_eff = X_all_base.copy()
            X_eff[:len(ta_), 2] += orb_g
            y_eff = y_all.copy()
            if zp_val != 0.0:
                y_eff[:len(ta_)] += zp_val * orb_g
            if use_2m:
                M2 = 2.0 * np.pi * ((mjd_2m - Tp) / P_d)
                E2 = float(solve_E(np.array([M2]), e)[0])
                X2, Y2 = math.cos(E2) - e, math.sqrt(max(1e-6, 1.0 - e * e)) * math.sin(E2)
                o_ra = uB * X2 + uG * Y2
                o_dc = uA * X2 + uF * Y2
                X_eff[-2, 2] += o_ra
                X_eff[-1, 2] += o_dc
                if zp_val != 0.0:
                    y_eff[-2] += zp_val * o_ra
                    y_eff[-1] += zp_val * o_dc
            b_lin, *_ = np.linalg.lstsq(X_eff * W_all[:, None], y_eff * W_all, rcond=None)
            r_ast = (y_eff - X_eff @ b_lin) * W_all
            Mr = 2.0 * np.pi * ((tr_ - Tp) / P_d)
            Er = solve_E(Mr, e)
            nur = 2.0 * np.arctan2(np.sqrt(1.0 + e) * np.sin(0.5 * Er), np.sqrt(1.0 - e) * np.cos(0.5 * Er))
            v_mod = gam + K * (np.cos(nur + w) + e * np.cos(w))
            r_rv = (vr_ - v_mod) / er_
            return np.concatenate([r_ast, r_rv]), b_lin, v_mod, y_eff - X_eff @ b_lin

        def res_only(p):
            return eval_model(p)[0]

        lo = ([57936.0 - 15000, 0.01, 0.15, -np.pi, -np.pi, 1.0, -300.0] if P_fixed_yr is not None else [1000.0, 57936.0 - 15000, 0.01, 0.15, -np.pi, -np.pi, 1.0, -300.0]) + ([] if fix_dark else [0.10])
        hi = ([57936.0 + 15000, 0.88, np.pi - 0.15, np.pi, np.pi, 120.0, 300.0] if P_fixed_yr is not None else [15000.0, 57936.0 + 15000, 0.88, np.pi - 0.15, np.pi, np.pi, 120.0, 300.0]) + ([] if fix_dark else [1.50])

        if p_init is not None:
            sol = least_squares(res_only, np.clip(p_init, np.array(lo) + 1e-4, np.array(hi) - 1e-4), bounds=(lo, hi), max_nfev=260)
            r_vec, b_lin, v_mod, raw_ast_res = eval_model(sol.x)
            return float(np.sum(r_vec**2)), sol.x, b_lin, raw_ast_res, v_mod

        best = (1e18, None)
        v_med = float(np.median(vr_))
        P_seeds = [P_fixed_yr] if P_fixed_yr is not None else [7.5, 10.5]
        for Pg in P_seeds:
            for i0 in (1.0, 2.0):
                for Om0 in (-1.5, 1.5):
                    p0 = ([57936.0, 0.42, i0, 0.5, Om0, 10.8, v_med] if P_fixed_yr is not None else [Pg * 365.25, 57936.0, 0.42, i0, 0.5, Om0, 10.8, v_med]) + ([] if fix_dark else [0.85])
                    try:
                        sol = least_squares(res_only, p0, bounds=(lo, hi), max_nfev=220)
                        c = float(2.0 * sol.cost)
                        if c < best[0]:
                            best = (c, sol.x)
                    except Exception:
                        pass
        r_vec, b_lin, v_mod, raw_ast_res = eval_model(best[1])
        return float(np.sum(r_vec**2)), best[1], b_lin, raw_ast_res, v_mod

    def extract_metrics(chi2, p, b_lin, raw_ast_res, v_mod, fix_dark=True, zp_val=zp_bias, use_2m=True, P_fixed_yr=None, M2_fixed=None, fdil_fixed=None):
        if P_fixed_yr is not None:
            P_d = P_fixed_yr * 365.25; Tp, e, inc, w, Om, K, gam = p[:7]
            fdil = (1.0 if fdil_fixed is None else fdil_fixed) if fix_dark else p[7]
        else:
            P_d, Tp, e, inc, w, Om, K, gam = p[:8]
            fdil = (1.0 if fdil_fixed is None else fdil_fixed) if fix_dark else p[8]
        if M2_fixed is not None:
            m1_f, m2_f = M2_fixed
            fM_f = (m2_f**3) / ((m1_f + m2_f) ** 2)
            K = ((2.0 * np.pi * 1.3271244e20 / (P_d * 86400.0)) ** (1.0 / 3.0)) * abs(math.sin(inc)) * (fM_f ** (1.0 / 3.0)) / math.sqrt(max(1e-6, 1.0 - e * e)) / 1000.0
        P_yr = float(P_d / 365.25)
        plx_raw = float(b_lin[2])
        plx_true = float(plx_raw - zp_val)
        fM_rv = float(((1.0 - e * e) ** 1.5) * (P_d * 86400.0) * ((K * 1000.0) ** 3) / (2.0 * np.pi * 1.3271244e20))
        a1_au = float((K * 1000.0) * (P_d * 86400.0) * math.sqrt(max(1e-6, 1.0 - e * e)) / (2.0 * np.pi * max(abs(math.sin(inc)), 0.05) * 1.4959787e11))
        a0_mas = float(fdil * a1_au * plx_true)
        n_ast = len(t_a)
        rms_ast = float(np.std(raw_ast_res[:n_ast]))
        rms_rv = float(np.sqrt(np.mean((v_rv - v_mod) ** 2)))
        chi2_ast = float(np.sum((raw_ast_res[:n_ast] * W) ** 2))
        chi2_rv = float(np.sum(((v_rv - v_mod) / e_rv) ** 2))
        n_pts = n_ast + len(t_rv) + (2 if use_2m else 0)
        n_par = len(b_lin) + (7 if P_fixed_yr else 8) + (0 if fix_dark else 1) - (1 if M2_fixed else 0)
        dof = n_pts - n_par
        return {
            "chi2": round(float(chi2), 2), "chi2_ast": round(chi2_ast, 2), "chi2_rv": round(chi2_rv, 2),
            "dof": int(dof), "rchi2": round(float(chi2 / max(dof, 1)), 3),
            "P_yr": round(P_yr, 3), "P_d": round(float(P_d), 1), "Tp_mjd": round(float(Tp), 2),
            "e": round(float(e), 4), "i_deg": round(float(math.degrees(inc)), 2),
            "w_deg": round(float(math.degrees(w)), 2), "Om_deg": round(float(math.degrees(Om)), 2),
            "K_kms": round(float(K), 3), "gamma_kms": round(float(gam), 3),
            "fdil": round(float(fdil), 3), "rho_Kobs_Kdark": round(float(1.0 / fdil), 3),
            "plx_raw_mas": round(plx_raw, 4), "plx_true_mas": round(plx_true, 4),
            "d_pc": round(1000.0 / plx_true, 1),
            "a1_au": round(a1_au, 3), "a0_mas": round(a0_mas, 3),
            "fM_rv_msun": round(fM_rv, 4),
            "M2_m1_spec": round(float(solve_m2(m1_spec, fM_rv / (math.sin(inc) ** 3))), 3),
            "M2_m1_gsp": round(float(solve_m2(m1_gsp, fM_rv / (math.sin(inc) ** 3))), 3),
            "M2_m1_1p3": round(float(solve_m2(1.30, fM_rv / (math.sin(inc) ** 3))), 3),
            "M2_m1_1p5": round(float(solve_m2(1.50, fM_rv / (math.sin(inc) ** 3))), 3),
            "rms_ast_mas": round(rms_ast, 4), "rms_rv_kms": round(rms_rv, 3),
            "b_lin": [round(float(x), 5) for x in b_lin[:5]],
        }

    all_a, all_r = np.arange(len(t_a)), np.arange(len(t_rv))

    # Main models
    c_zp, p_zp, b_zp, ra_zp, vm_zp = fit_coupled(all_a, all_r, fix_dark=True, use_2m=True, zp_val=zp_bias)
    m_zp = extract_metrics(c_zp, p_zp, b_zp, ra_zp, vm_zp, fix_dark=True, zp_val=zp_bias, use_2m=True)

    c_raw, p_raw, b_raw, ra_raw, vm_raw = fit_coupled(all_a, all_r, fix_dark=True, use_2m=True, zp_val=0.0, p_init=p_zp)
    m_raw = extract_metrics(c_raw, p_raw, b_raw, ra_raw, vm_raw, fix_dark=True, zp_val=0.0, use_2m=True)

    c_free, p_free, b_free, ra_free, vm_free = fit_coupled(all_a, all_r, fix_dark=False, use_2m=True, zp_val=zp_bias)
    m_free = extract_metrics(c_free, p_free, b_free, ra_free, vm_free, fix_dark=False, zp_val=zp_bias, use_2m=True)

    # Photocenter-dilution alpha profile
    alpha_profile = []
    for alp in [0.30, 0.50, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20]:
        ca, _, _, _, _ = fit_coupled(all_a, all_r, fix_dark=True, fdil_fixed=alp, use_2m=True, zp_val=zp_bias, p_init=p_zp)
        alpha_profile.append({"alpha": alp, "rho": round(1.0 / alp, 3), "chi2": round(ca, 2), "dchi2_vs_free": round(ca - c_free, 2)})

    # Self-consistent luminous-companion joint fit: alpha = 1 - beta*(M1+M2)/M2
    # where beta = F_comp,G / F_tot,G from Pecaut & Mamajek (2013; v2022.04.16) M_G(M)
    dm = 5.0 * math.log10(m_zp["d_pc"]) - 5.0
    mg_tot_system = float(bundle["gs_phot"]["phot_g_mean_mag"]) - dm - float(bundle["ap_xp"]["ag_gspphot"])
    luminous_joint = {"mg_tot_system": round(mg_tot_system, 3), "by_m1": {}}
    m2_lum_grid = [1.15, 1.25, 1.35, 1.45, 1.55, 1.65, 1.80, 2.00, 2.20]
    for m1_lbl, m1_val in [("1.20", 1.20), ("1.45", m1_spec), ("1.81", m1_gsp)]:
        single_rows, pair_rows = [], []
        for mode, out_list in [("single_ms", single_rows), ("equal_pair", pair_rows)]:
            for m2_v in m2_lum_grid:
                mg_c = ms_mg(m2_v) if mode == "single_ms" else (ms_mg(0.5 * m2_v) - 0.7526)
                beta = 10.0 ** (-0.4 * (mg_c - mg_tot_system))
                if beta >= 0.99:
                    continue
                alpha = 1.0 - beta * (m1_val + m2_v) / m2_v
                if alpha <= 0.02:
                    continue
                best_c = 1e18
                best_p = None
                for pmul in (0.85, 1.0, 1.30):
                    p_try = p_zp.copy()
                    p_try[0] *= pmul
                    cl, pl, _, _, _ = fit_coupled(
                        all_a, all_r, fix_dark=True, fdil_fixed=alpha, use_2m=True, zp_val=zp_bias,
                        M2_fixed=(m1_val, m2_v), p_init=p_try,
                    )
                    if cl < best_c:
                        best_c, best_p = cl, pl
                out_list.append({
                    "M2": m2_v, "beta_G": round(beta, 4), "alpha": round(alpha, 3),
                    "P_yr": round(float(best_p[0] / 365.25), 2),
                    "chi2": round(float(best_c), 2),
                    "dchi2_vs_unseen": round(float(best_c - c_zp), 2),
                })
        # Also test conservative +0.35 mag fainter ZAMS offset for single MS stars at M2 in [1.25, 1.65]
        zams_min_dchi2 = 1e18
        for m2_v in [1.25, 1.35, 1.45, 1.55, 1.65]:
            beta_z = 10.0 ** (-0.4 * ((ms_mg(m2_v) + 0.35) - mg_tot_system))
            alpha_z = 1.0 - beta_z * (m1_val + m2_v) / m2_v
            if alpha_z <= 0.02:
                continue
            cl, _, _, _, _ = fit_coupled(
                all_a, all_r, fix_dark=True, fdil_fixed=alpha_z, use_2m=True, zp_val=zp_bias,
                M2_fixed=(m1_val, m2_v), p_init=p_zp,
            )
            zams_min_dchi2 = min(zams_min_dchi2, float(cl - c_zp))

        best_single_all = min(single_rows, key=lambda r: r["chi2"])
        single_125_165 = [r for r in single_rows if 1.25 <= r["M2"] <= 1.65]
        best_single_125_165 = min(single_125_165, key=lambda r: r["chi2"])
        best_pair = min(pair_rows, key=lambda r: r["chi2"])
        luminous_joint["by_m1"][m1_lbl] = {
            "m1_msun": m1_val,
            "best_single_ms_1p25_1p65": best_single_125_165,
            "best_single_ms_all": best_single_all,
            "zams_fainter_0p35mag_min_dchi2_1p25_1p65": round(zams_min_dchi2, 2),
            "best_equal_pair": best_pair,
            "single_ms_grid": single_rows,
            "equal_pair_grid": pair_rows,
        }

    # Robustness suite
    c_no2m, p_no2m, b_no2m, ra_no2m, vm_no2m = fit_coupled(all_a, all_r, fix_dark=True, use_2m=False, zp_val=zp_bias, p_init=p_zp)
    m_no2m = extract_metrics(c_no2m, p_no2m, b_no2m, ra_no2m, vm_no2m, fix_dark=True, zp_val=zp_bias, use_2m=False)

    c_h8, p_h8, b_h8, ra_h8, vm_h8 = fit_coupled(all_a, all_r, fix_dark=True, use_2m=True, zp_val=zp_bias, add_h8=True, p_init=p_zp)
    m_h8 = extract_metrics(c_h8, p_h8, b_h8, ra_h8, vm_h8, fix_dark=True, zp_val=zp_bias, use_2m=True)

    ia_d1 = np.where(t_a >= 57388.0)[0]; ir_d1 = np.where(t_rv >= 57388.0)[0]
    _, p_d1, _, _, _ = fit_coupled(ia_d1, ir_d1, fix_dark=True, use_2m=True, zp_val=zp_bias, p_init=p_zp)
    fM_d1 = float(((1 - p_d1[2]**2)**1.5) * (p_d1[0]*86400) * ((p_d1[6]*1000)**3) / (2*np.pi*1.3271244e20))

    ia_d2 = np.where(t_a <= 58484.0)[0]; ir_d2 = np.where(t_rv <= 58484.0)[0]
    _, p_d2, _, _, _ = fit_coupled(ia_d2, ir_d2, fix_dark=True, use_2m=True, zp_val=zp_bias, p_init=p_zp)
    fM_d2 = float(((1 - p_d2[2]**2)**1.5) * (p_d2[0]*86400) * ((p_d2[6]*1000)**3) / (2*np.pi*1.3271244e20))

    # True M2-fixed profile likelihood (minimized over P and all other parameters at each fixed M2)
    m2_grid = [1.10, 1.20, 1.30, 1.40, 1.50, 1.65, 1.80, 2.00, 2.25, 2.50]
    m2_profile = {"M1_spec": [], "M1_gsp": []}
    for key, m1_v in [("M1_spec", m1_spec), ("M1_gsp", m1_gsp)]:
        for m2_t in m2_grid:
            cm, pm, _, _, _ = fit_coupled(all_a, all_r, fix_dark=True, use_2m=True, zp_val=zp_bias, M2_fixed=(m1_v, m2_t), p_init=p_zp)
            dchi2 = max(0.0, float(cm - c_zp))
            m2_profile[key].append({
                "M2": m2_t, "P_yr": round(float(pm[0] / 365.25), 2),
                "chi2": round(float(cm), 2), "dchi2": round(dchi2, 2),
            })

    # White-dwarf comparison at M2 = 1.40 Msun
    wd_excl = {}
    for label_m1, m1_t in [("M1_spec", m1_spec), ("M1_gsp", m1_gsp), ("1.30", 1.30)]:
        c_wd, _, _, _, _ = fit_coupled(all_a, all_r, fix_dark=True, use_2m=True, zp_val=zp_bias, M2_fixed=(m1_t, 1.40), p_init=p_zp)
        dchi2 = max(0.0, float(c_wd - c_zp))
        wd_excl[label_m1] = {"m1_msun": m1_t, "chi2_wd140": round(float(c_wd), 2), "delta_chi2": round(dchi2, 2), "sigma": round(math.sqrt(dchi2), 2)}

    # Period uniqueness profile
    period_profile = []
    for Py in [4.0, 5.0, 6.0, 7.0, 8.0, 8.85, 10.0, 12.0, 15.0, 20.0]:
        cp, _, _, _, _ = fit_coupled(all_a, all_r, fix_dark=True, use_2m=True, zp_val=zp_bias, P_fixed_yr=Py)
        period_profile.append({"P_yr": Py, "chi2": round(float(cp), 2), "dchi2": round(float(cp - c_zp), 2)})

    # Calendar-blocked 5-fold CV (shared MJD cuts, intact visits, blind multi-start init)
    v_mjds = np.array([v["mjd_mean"] for v in visits])
    cut_mjds = np.percentile(v_mjds, [0, 20, 40, 60, 80, 100])
    cut_mjds[0] -= 10.0; cut_mjds[-1] += 10.0
    visit_ids_per_tr = np.concatenate([np.full(v["n_tr"], v["visit_id"], dtype=int) for v in visits])
    cv_ast_res, cv_rv_res = [], []
    for k in range(5):
        lo_m, hi_m = cut_mjds[k], cut_mjds[k + 1]
        te_v = np.where((v_mjds >= lo_m) & (v_mjds < hi_m))[0]
        te_a = np.where(np.isin(visit_ids_per_tr, te_v))[0]
        tr_a = np.where(~np.isin(visit_ids_per_tr, te_v))[0]
        te_r = np.where((t_rv >= lo_m) & (t_rv < hi_m))[0]
        tr_r = np.where(~((t_rv >= lo_m) & (t_rv < hi_m)))[0]
        if len(te_a) == 0 or len(te_r) == 0:
            continue
        _, pk, bk, _, _ = fit_coupled(tr_a, tr_r, fix_dark=True, use_2m=True, zp_val=zp_bias, p_init=None)
        P_d, Tp, e, inc, w, Om, K, gam = pk[:8]
        Mt = 2.0 * np.pi * ((t_a[te_a] - Tp) / P_d)
        Et = solve_E(Mt, e)
        Xt, Yt = np.cos(Et) - e, np.sqrt(max(1e-6, 1.0 - e * e)) * np.sin(Et)
        a1_au = (K * 1000.0) * (P_d * 86400.0) * math.sqrt(max(1e-6, 1.0 - e * e)) / (2.0 * np.pi * max(abs(math.sin(inc)), 0.05) * 1.4959787e11)
        cw, sw, cO, sO, ci = math.cos(w), math.sin(w), math.cos(Om), math.sin(Om), math.cos(inc)
        uA, uB = a1_au * (cw * cO - sw * sO * ci), a1_au * (cw * sO + sw * cO * ci)
        uF, uG = a1_au * (-sw * cO - cw * sO * ci), a1_au * (-sw * sO + cw * cO * ci)
        orb_t = (bk[2] - zp_bias) * (uA * Xt * c_p[te_a] + uB * Xt * s_p[te_a] + uF * Yt * c_p[te_a] + uG * Yt * s_p[te_a])
        cv_ast_res.extend((wal[te_a] - (X5[te_a] @ bk[:5] + orb_t)).tolist())
        Mrt = 2.0 * np.pi * ((t_rv[te_r] - Tp) / P_d)
        Ert = solve_E(Mrt, e)
        nurt = 2.0 * np.arctan2(np.sqrt(1.0 + e) * np.sin(0.5 * Ert), np.sqrt(1.0 - e) * np.cos(0.5 * Ert))
        cv_rv_res.extend((v_rv[te_r] - (gam + K * (np.cos(nurt + w) + e * np.cos(w)))).tolist())

    ast_cv_rms = float(np.sqrt(np.mean(np.array(cv_ast_res) ** 2)))
    rv_cv_rms = float(np.sqrt(np.mean(np.array(cv_rv_res) ** 2)))
    cv_summary = {
        "n_folds": 5,
        "protocol": "calendar-blocked shared MJD cuts, intact Gaia visits, blind multi-start init",
        "ast_cv_rms_mas": round(ast_cv_rms, 4),
        "ast_improvement_factor": round(rms_5p_ast / ast_cv_rms, 1),
        "rv_cv_rms_kms": round(rv_cv_rms, 3),
        "rv_raw_std_kms": round(float(np.std(v_rv)), 2),
        "rv_improvement_factor": round(float(np.std(v_rv)) / rv_cv_rms, 1),
    }

    # 500-draw visit-block bootstrap with 2MASS ±80 mas jitter, ZP ±0.015 mas systematic, and assumed M1 range
    visit_idx_lists = [np.where(visit_ids_per_tr == v["visit_id"])[0] for v in visits]
    rng = np.random.default_rng(20261224)
    boot_rows = []
    mjd_2027_0, mjd_2027_5 = 61406.0, 61588.0
    for _ in range(500):
        v_pick = rng.integers(0, len(visit_idx_lists), len(visit_idx_lists))
        ia = np.concatenate([visit_idx_lists[i] for i in v_pick])
        ir = rng.integers(0, len(t_rv), len(t_rv))
        dx2_j = dx_2m + float(rng.normal(0.0, sig_2m))
        dy2_j = dy_2m + float(rng.normal(0.0, sig_2m))
        zp_j = zp_bias + float(rng.normal(0.0, 0.015))
        m1_draw = float(rng.uniform(1.30, 1.85))
        try:
            _, pb, _, _, _ = fit_coupled(
                ia, ir, fix_dark=True, use_2m=True, zp_val=zp_j,
                dx2_override=dx2_j, dy2_override=dy2_j, p_init=p_zp,
            )
            P_d, Tp, e, inc, w, Om, K, gam = pb[:8]
            fM = float(((1 - e * e) ** 1.5) * (P_d * 86400) * ((K * 1000) ** 3) / (2 * np.pi * 1.3271244e20))
            m2_spec = solve_m2(m1_spec, fM / (math.sin(inc) ** 3))
            m2_gsp = solve_m2(m1_gsp, fM / (math.sin(inc) ** 3))
            m2_marg = solve_m2(m1_draw, fM / (math.sin(inc) ** 3))
            rv_f = []
            for mf in (mjd_2027_0, mjd_2027_5):
                Mf = 2.0 * np.pi * ((mf - Tp) / P_d)
                Ef = float(solve_E(np.array([Mf]), e)[0])
                nuf = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(0.5 * Ef), math.sqrt(1 - e) * math.cos(0.5 * Ef))
                rv_f.append(gam + K * (math.cos(nuf + w) + e * math.cos(w)))
            boot_rows.append((P_d / 365.25, e, math.degrees(inc), K, fM, m2_spec, m2_gsp, m2_marg, rv_f[0], rv_f[1]))
        except Exception:
            pass
    B = np.array(boot_rows)
    boot_stats = {}
    for j, nm in enumerate(["P_yr", "e", "i_deg", "K_kms", "fM_msun", "M2_m1_spec", "M2_m1_gsp", "M2_m1_marg_1p3_1p85", "RV_2027_0", "RV_2027_5"]):
        p5, p16, p50, p84, p95 = np.percentile(B[:, j], [5, 16, 50, 84, 95])
        boot_stats[nm] = {"p05": round(float(p5), 3), "p16": round(float(p16), 3), "p50": round(float(p50), 3), "p84": round(float(p84), 3), "p95": round(float(p95), 3)}

    # Approximate SkyMapper u/g flux decomposition (F_obs = F_giant + F_comp)
    # Uses Pecaut & Mamajek (2013) MS magnitudes plus approximate SkyMapper u (350 nm) Balmer-jump offsets
    sm = bundle["skymapper"]
    u_obs, v_obs, g_obs = sm["u"], sm["v"], sm["g"]
    Au_sm, Ag_sm = 0.88, 0.62
    sed_models = {}
    for nm, Mg_c, Mu_sm_c in [
        ("single_MS_1.85Msun_A5V", 1.70, 3.10),
        ("single_MS_1.65Msun_A8V", 2.25, 3.70),
        ("single_MS_1.45Msun_F3V", 3.15, 4.40),
        ("inner_binary_0.80+0.80Msun_K0V", 4.98, 6.45),  # two 0.80 Msun K0V dwarfs (M_g ~ 5.73 each -> 4.98 combined)
    ]:
        g_c = dm + Mg_c + Ag_sm
        u_c = dm + Mu_sm_c + Au_sm
        fg_obs = 10.0 ** (-0.4 * (g_c - g_obs))
        fu_obs = 10.0 ** (-0.4 * (u_c - u_obs))
        if fu_obs < 0.99 and fg_obs < 0.99:
            u_giant_req = u_obs - 2.5 * math.log10(1.0 - fu_obs)
            g_giant_req = g_obs - 2.5 * math.log10(1.0 - fg_obs)
            giant_ug_req = round(u_giant_req - g_giant_req, 2)
            verdict_sed = "EXCLUDED_IMPOSSIBLE_GIANT_COLOR" if giant_ug_req > 3.25 else (
                "DISFAVORED_TENSION" if giant_ug_req > 2.95 else "PHOTOMETRICALLY_VIABLE"
            )
        else:
            giant_ug_req = None
            verdict_sed = "EXCLUDED_EXCEEDS_TOTAL_OBSERVED_U_FLUX"
        sed_models[nm] = {
            "comp_g_mag": round(g_c, 2),
            "comp_u_sm_mag": round(u_c, 2),
            "frac_of_obs_g_pct": round(100.0 * fg_obs, 1),
            "frac_of_obs_u_pct": round(100.0 * fu_obs, 1),
            "implied_giant_u_minus_g": giant_ug_req,
            "verdict": verdict_sed,
        }

    # Vacuum rest-frame Ca II 866.452 nm wing asymmetry (Gaia DR4 RvsMeanSpectrum is already rest-frame)
    wl = np.array(bundle["rvs_spec"]["wl_nm_ds"])
    fl = np.array(bundle["rvs_spec"]["flux_ds"])
    wl_c = 866.452
    m_l = (wl >= wl_c - 0.35) & (wl <= wl_c - 0.08)
    m_r = (wl >= wl_c + 0.08) & (wl <= wl_c + 0.35)
    wing_asym = round(float(np.mean(fl[m_r]) - np.mean(fl[m_l])), 4)

    return {
        "jit_ast_mas": jit_ast,
        "jit_ast_note": "tuned so reduced chi2 is near 1",
        "m1_ap_rvs_spec_msun": m1_spec,
        "m1_gspphot_mcmc_msun": m1_gsp,
        "n_raw_transits": len(t_a),
        "n_visits": len(visits),
        "n_rv_epochs": len(t_rv),
        "ast_span_yr": round(float((t_a.max() - t_a.min()) / 365.25), 2),
        "ast_span_months": round(float((t_a.max() - t_a.min()) / 30.4375), 1),
        "rv_span_yr": round(float((t_rv.max() - t_rv.min()) / 365.25), 2),
        "ast_start_utc": mjd_to_iso_date(float(t_a.min())),
        "ast_end_utc": mjd_to_iso_date(float(t_a.max())),
        "rv_start_utc": mjd_to_iso_date(float(t_rv.min())),
        "rv_end_utc": mjd_to_iso_date(float(t_rv.max())),
        "twomass_utc": mjd_to_iso_date(mjd_2m),
        "baseline_5param_ast_rms_mas": round(rms_5p_ast, 4),
        "baseline_5param_ast_chi2": round(chi2_5p_ast, 1),
        "delta_chi2_vs_5param": round(chi2_5p_ast - m_zp["chi2_ast"], 1),
        "model_unseen_zp": m_zp,
        "model_unseen_raw_plx": m_raw,
        "model_free_fdil_zp": m_free,
        "alpha_profile": alpha_profile,
        "luminous_companion_joint_fit": luminous_joint,
        "robustness": {
            "gaia_only_no_2mass": {"P_yr": float(m_no2m["P_yr"]), "M2_m1_spec": float(m_no2m["M2_m1_spec"]), "M2_m1_gsp": float(m_no2m["M2_m1_gsp"]), "chi2": float(m_no2m["chi2"])},
            "with_H8_scan_harmonics": {"P_yr": float(m_h8["P_yr"]), "M2_m1_spec": float(m_h8["M2_m1_spec"]), "M2_m1_gsp": float(m_h8["M2_m1_gsp"]), "chi2": float(m_h8["chi2"]), "delta_chi2_8param": round(float(m_zp["chi2"] - m_h8["chi2"]), 2)},
            "drop_first_year": {"P_yr": round(float(p_d1[0] / 365.25), 2), "M2_m1_spec": round(float(solve_m2(m1_spec, fM_d1 / (math.sin(p_d1[3])**3))), 3), "M2_m1_gsp": round(float(solve_m2(m1_gsp, fM_d1 / (math.sin(p_d1[3])**3))), 3)},
            "drop_last_year": {"P_yr": round(float(p_d2[0] / 365.25), 2), "M2_m1_spec": round(float(solve_m2(m1_spec, fM_d2 / (math.sin(p_d2[3])**3))), 3), "M2_m1_gsp": round(float(solve_m2(m1_gsp, fM_d2 / (math.sin(p_d2[3])**3))), 3)},
        },
        "wd_1p40_comparison": wd_excl,
        "m2_profile_exact": m2_profile,
        "period_profile": period_profile,
        "blocked_5fold_cv": cv_summary,
        "visit_bootstrap": {"n_resamples": int(len(B)), "includes_2mass_80mas_and_zp_0p015mas": True, "stats": boot_stats},
        "sed_flux_budget": {
            "dm_mag": round(dm, 2),
            "u_minus_g_obs": round(u_obs - g_obs, 2),
            "v_minus_g_obs": round(v_obs - g_obs, 2),
            "approx_giant_u_minus_g_note": "approximate K1-K2III reddened u-g (~+2.7 mag for Teff~4657 K, E(B-V)~0.18; not a fitted model)",
            "models": sed_models,
        },
        "rvs_ca2_866_rest_wing_asym": wing_asym,
        "fit_params_zp": [float(x) for x in p_zp],
        "b_lin_zp": [float(x) for x in b_zp[:5]],
    }


def make_visuals(bundle: dict, fits_imgs: dict, results: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    print("[6/7] Rendering cutout.webp (SkyMapper DR4 i/r/g) and 4-panel figure.webp...", flush=True)

    if fits_imgs and all(b in fits_imgs for b in ("g", "r", "i")):
        ra0, dec0 = bundle["ra0_ref"], bundle["dec0_ref"]
        half = 60
        rgb = np.zeros((2 * half, 2 * half, 3), float)
        for ch, b in enumerate(("i", "r", "g")):
            img = fits_imgs[b]["img"]
            w = fits_imgs[b]["wcs"]
            px, py = w.world_to_pixel_values(ra0, dec0)
            ix, iy = int(round(float(px))), int(round(float(py)))
            sub = img[iy - half:iy + half, ix - half:ix + half].copy()
            cd = w.pixel_scale_matrix
            if cd[1, 1] < 0:
                sub = sub[::-1, :]
            if cd[0, 0] > 0:
                sub = sub[:, ::-1]
            bg = np.nanpercentile(sub, 20)
            hi = np.nanpercentile(sub, 99.6)
            scaled = np.arcsinh(np.maximum(sub - bg, 0.0) / max((hi - bg) * 0.03, 1.0))
            scaled /= max(np.nanpercentile(scaled, 99.8), 1e-6)
            rgb[:, :, ch] = np.clip(scaled, 0.0, 1.0)

        fig, ax = plt.subplots(figsize=(5.12, 5.12), dpi=100)
        fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
        ax.imshow(rgb, origin="lower", interpolation="nearest")
        ax.axis("off")
        cx, cy = half, half
        for dx, dy in [(-14, 0), (14, 0), (0, -14), (0, 14)]:
            ax.plot([cx + dx * 0.45, cx + dx], [cy + dy * 0.45, cy + dy], color="#22d3ee", lw=1.8)
        ax.plot([10, 30], [10, 10], color="white", lw=2.5)
        ax.text(20, 14, '10"', color="white", ha="center", va="bottom", fontsize=10, fontweight="bold")
        ax.annotate("", xy=(106, 114), xytext=(106, 98), arrowprops=dict(arrowstyle="->", color="white", lw=1.6))
        ax.text(106, 115, "N", color="white", ha="center", va="bottom", fontsize=9, fontweight="bold")
        ax.annotate("", xy=(90, 98), xytext=(106, 98), arrowprops=dict(arrowstyle="->", color="white", lw=1.6))
        ax.text(88, 98, "E", color="white", ha="right", va="center", fontsize=9, fontweight="bold")
        ax.text(6, 114, 'TYC 8586-3216-1  |  SkyMapper DR4 irg (60" x 60")', color="white", ha="left", va="top", fontsize=9, fontweight="bold",
                bbox=dict(facecolor="black", alpha=0.55, edgecolor="none", pad=2.5))
        tmp_png = CODE_DIR / "_tmp_cutout.png"
        fig.savefig(tmp_png, dpi=100)
        plt.close(fig)
        Image.open(tmp_png).convert("RGB").save(ASSET_DIR / "cutout.webp", format="WEBP", quality=86)
        tmp_png.unlink()

    # 4-panel verification figure
    m = results["model_unseen_zp"]
    p = results["fit_params_zp"]
    P_d, Tp, e, inc, w, Om, K, gam = p[:8]
    plx_true = m["plx_true_mas"]
    a1_au = m["a1_au"]
    cw, sw, cO, sO, ci = math.cos(w), math.sin(w), math.cos(Om), math.sin(Om), math.cos(inc)
    A = a1_au * plx_true * (cw * cO - sw * sO * ci)
    B = a1_au * plx_true * (cw * sO + sw * cO * ci)
    F = a1_au * plx_true * (-sw * cO - cw * sO * ci)
    G = a1_au * plx_true * (-sw * sO + cw * cO * ci)

    fig, axes = plt.subplots(2, 2, figsize=(11.2, 8.3), dpi=130)
    fig.patch.set_facecolor("white")

    # Panel A: Sky-plane orbit
    ax = axes[0, 0]
    t_orb = np.linspace(0, P_d, 400) + Tp
    E_orb = solve_E(2 * np.pi * (t_orb - Tp) / P_d, e)
    X_o, Y_o = np.cos(E_orb) - e, np.sqrt(1 - e * e) * np.sin(E_orb)
    ax.plot(B * X_o + G * Y_o, A * X_o + F * Y_o, color="#1e293b", lw=1.6, ls="--", label=f"Full 3D orbit (P = {m['P_yr']:.2f} yr)")

    t_gaia = np.linspace(min(x["mjd"] for x in bundle["transits"]), max(x["mjd"] for x in bundle["transits"]), 150)
    E_g = solve_E(2 * np.pi * (t_gaia - Tp) / P_d, e)
    X_g, Y_g = np.cos(E_g) - e, np.sqrt(1 - e * e) * np.sin(E_g)
    ax.plot(B * X_g + G * Y_g, A * X_g + F * Y_g, color="#059669", lw=3.0, alpha=0.85, label=f"Gaia DR4 arc ({results['ast_span_yr']:.2f} yr)")

    b_lin = np.array(results["b_lin_zp"], float)
    t_tr = np.array([x["mjd"] for x in bundle["transits"]], float)
    psi_tr = np.radians(np.array([x["psi_deg"] for x in bundle["transits"]], float))
    pf_tr = np.array([x["pf"] for x in bundle["transits"]], float)
    wal_tr = np.array([x["w_al"] for x in bundle["transits"]], float)
    dt_tr = (t_tr - 57936.0) / 365.25
    sp_tr, cp_tr = np.sin(psi_tr), np.cos(psi_tr)
    E_tr = solve_E(2 * np.pi * (t_tr - Tp) / P_d, e)
    X_tr, Y_tr = np.cos(E_tr) - e, np.sqrt(1 - e * e) * np.sin(E_tr)
    ra_tr, dec_tr = B * X_tr + G * Y_tr, A * X_tr + F * Y_tr
    w_lin = b_lin[0] * sp_tr + b_lin[1] * cp_tr + b_lin[2] * pf_tr + b_lin[3] * dt_tr * sp_tr + b_lin[4] * dt_tr * cp_tr
    res_al = wal_tr - (w_lin + ra_tr * sp_tr + dec_tr * cp_tr)
    ax.scatter(ra_tr + res_al * sp_tr, dec_tr + res_al * cp_tr, s=14, color="#f59e0b", edgecolor="#78350f", lw=0.4, zorder=5,
               label=f"1D AL transits proj. (n={len(t_tr)}, RMS={m['rms_ast_mas']:.3f} mas)")
    ax.plot(0, 0, "+", color="#dc2626", ms=9, mew=1.8, label="Barycenter")
    ax.set_xlim(3.2, -1.6)
    ax.set_ylim(-2.65, 3.0)
    ax.set_aspect("equal", "box")
    ax.set_xlabel(r"$\Delta\alpha^*$ (mas, East left)", fontsize=9.5)
    ax.set_ylabel(r"$\Delta\delta$ (mas, North up)", fontsize=9.5)
    ax.set_title(f"(A) Sky-Plane Photocenter Orbit ($a_0$ = {m['a0_mas']:.2f} mas, $i$ = {m['i_deg']:.1f}°)", fontsize=10, fontweight="bold")
    ax.legend(fontsize=7.3, loc="lower left", frameon=True)
    ax.grid(alpha=0.25)

    # Panel B: Radial velocity curve + 2027 plateau note
    ax = axes[0, 1]
    rv_ep = bundle["rv_epochs"]
    yr_rv = np.array([mjd_to_jyear(x["mjd"]) for x in rv_ep])
    v_rv = np.array([x["rv"] for x in rv_ep])
    e_rv = np.array([x["err"] for x in rv_ep])
    mjd_line = np.linspace(56800.0, 63600.0, 500)  # extend to ~2033 to show next ~2032 dip!
    yr_line = np.array([mjd_to_jyear(x) for x in mjd_line])
    E_l = solve_E(2 * np.pi * (mjd_line - Tp) / P_d, e)
    nu_l = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(0.5 * E_l), np.sqrt(1 - e) * np.cos(0.5 * E_l))
    v_line = gam + K * (np.cos(nu_l + w) + e * np.cos(w))
    ax.plot(yr_line, v_line, color="#2563eb", lw=2.0, label=f"Coupled 3D fit (K₁ = {m['K_kms']:.2f} km/s)")
    ax.errorbar(yr_rv, v_rv, yerr=e_rv, fmt="o", color="#111827", ms=4.2, elinewidth=1.0, capsize=2,
                label=f"Gaia DR4 RVS (n = {len(rv_ep)}, RMS = {m['rms_rv_kms']:.2f} km/s)")
    rv27 = results["visit_bootstrap"]["stats"]["RV_2027_0"]
    ax.errorbar([2027.0], [rv27["p50"]], yerr=[[rv27["p50"] - rv27["p05"]], [rv27["p95"] - rv27["p50"]]],
                fmt="s", color="#dc2626", ms=6, elinewidth=2.0, capsize=4, zorder=6,
                label=f"2027.0 plateau: {rv27['p50']:+.1f} [{rv27['p05']:+.1f}, {rv27['p95']:+.1f}] km/s")
    ax.set_ylim(10.5, 45.5)
    ax.set_xlabel("Year (UTC)", fontsize=9.5)
    ax.set_ylabel("Radial Velocity (km/s)", fontsize=9.5)
    ax.set_title("(B) Gaia DR4 RVS Velocities & Next Dip (~2032)", fontsize=10, fontweight="bold")
    ax.legend(fontsize=7.3, loc="lower left", frameon=True)
    ax.grid(alpha=0.25)

    # Panel C: True M2-fixed profile likelihood (unseen vs equal-mass pair vs single MS)
    ax = axes[1, 0]
    p_spec = results["m2_profile_exact"]["M1_spec"]
    p_gsp = results["m2_profile_exact"]["M1_gsp"]
    ax.plot([x["M2"] for x in p_spec], [x["dchi2"] for x in p_spec], "s-", color="#059669", lw=2.0,
            label=f"Unseen, M₁ = {results['m1_ap_rvs_spec_msun']:.2f} M☉ (ApRvs)")
    ax.plot([x["M2"] for x in p_gsp], [x["dchi2"] for x in p_gsp], "o-", color="#2563eb", lw=2.0,
            label=f"Unseen, M₁ = {results['m1_gspphot_mcmc_msun']:.2f} M☉ (GSP-Phot)")
    eq_spec = results["luminous_companion_joint_fit"]["by_m1"]["1.45"]["equal_pair_grid"]
    ax.plot([x["M2"] for x in eq_spec], [x["dchi2_vs_unseen"] for x in eq_spec], "^:", color="#d97706", lw=1.6, ms=5,
            label=f"Equal-mass pair, M₁ = {results['m1_ap_rvs_spec_msun']:.2f} M☉")
    ax.axvline(1.40, color="#dc2626", ls=":", lw=1.8, label="1.40 M☉ WD Chandrasekhar limit")
    ax.axhline(9.0, color="#64748b", ls="--", lw=1.0, label="Δχ² = 9 (3σ)")
    ax.set_ylim(-3, 35)
    ax.set_xlim(1.05, 2.55)
    ax.set_xlabel(r"Fixed Companion Mass $M_2$ ($M_\odot$)", fontsize=9.5)
    ax.set_ylabel(r"True Profiled $\Delta\chi^2$ (minimized over $P$)", fontsize=9.5)
    s_min_145 = results["luminous_companion_joint_fit"]["by_m1"]["1.45"]["best_single_ms_1p25_1p65"]["dchi2_vs_unseen"]
    ax.set_title(f"(C) Unseen vs. Pair Mass Profile (Single MS Δχ² ≥ +{s_min_145:.0f})", fontsize=9.8, fontweight="bold")
    ax.legend(fontsize=7.0, loc="upper right", frameon=True)
    ax.grid(alpha=0.25)

    # Panel D: Rest-frame Ca II triplet + ASAS-SN V3 inset
    ax = axes[1, 1]
    wl = np.array(bundle["rvs_spec"]["wl_nm_ds"])
    fl = np.array(bundle["rvs_spec"]["flux_ds"])
    ax.plot(wl, fl, color="#1e293b", lw=1.1,
            label=f"Gaia DR4 RvsMeanSpectrum (S/N={bundle['rvs_spec']['median_snr_per_pix']}/pix, asym={results['rvs_ca2_866_rest_wing_asym']:+.3f})")
    ax.set_ylim(0.18, 1.62)
    ax.set_xlim(846.0, 870.0)
    ax.set_xlabel("Vacuum Rest Wavelength (nm)  [Ca II Triplet]", fontsize=9.5)
    ax.set_ylabel("Normalized Flux", fontsize=9.5)
    ax.set_title("(D) Single-Lined Ca II Triplet & 8.5-yr ASAS-SN V3", fontsize=10, fontweight="bold")
    ax.legend(fontsize=7.2, loc="lower left", frameon=True)
    ax.grid(alpha=0.25)
    ax_in = ax.inset_axes([0.11, 0.74, 0.85, 0.20])
    as_n = bundle["asassn_summary"]["nightly_mjd_mag"]
    ax_in.scatter([mjd_to_jyear(x[0]) for x in as_n], [x[1] for x in as_n], s=2.2, color="#0284c7", alpha=0.65)
    ax_in.invert_yaxis()
    ax_in.set_ylim(12.22, 11.92)
    ax_in.tick_params(labelsize=6.8, pad=1.5)
    ax_in.set_ylabel("g mag", fontsize=7)
    ax_in.set_title(f"ASAS-SN V3 g-band (n={bundle['asassn_summary']['n_clean_g']}, σ={bundle['asassn_summary']['g_std_mmag']} mmag, non-eclipsing)", fontsize=7.2, pad=2)

    fig.suptitle(
        f"TYC 8586-3216-1 (Gaia DR4 {SID}) · P = {m['P_yr']:.2f} yr · Unseen Companion "
        f"M₂ = {m['M2_m1_spec']:.2f} M☉ (M₁={results['m1_ap_rvs_spec_msun']:.2f}) / "
        f"{m['M2_m1_gsp']:.2f} M☉ (M₁={results['m1_gspphot_mcmc_msun']:.2f})",
        fontsize=10.2,
        fontweight="bold",
        y=0.985,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    tmp_fig = CODE_DIR / "_tmp_figure.png"
    fig.savefig(tmp_fig, dpi=130)
    plt.close(fig)
    Image.open(tmp_fig).convert("RGB").save(ASSET_DIR / "figure.webp", format="WEBP", quality=85)
    tmp_fig.unlink()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="Reproduce offline from frozen data_bundle.json")
    args = ap.parse_args()

    bundle_path = CODE_DIR / "data_bundle.json"
    if args.offline:
        bundle = json.loads(bundle_path.read_text())
        fits_imgs = {}
    else:
        bundle, fits_imgs = fetch_live_bundle()
        bundle_path.write_text(json.dumps(bundle, indent=2, default=str))

    results = run_orbit_analysis(bundle)
    make_visuals(bundle, fits_imgs, results)

    full_out = {
        "source_id": SID,
        "identifiers": [
            "TYC 8586-3216-1",
            "Gaia DR4 5317110899047503232",
            "Gaia DR3 5317110899047503232",
            "TIC 122417196",
            bundle["twomass"]["designation"],
            bundle["allwise"]["designation"],
            "UCAC4 175-023054",
            bundle["asassn_summary"]["name"],
        ],
        "orbit_table_counts": bundle["orbit_table_counts"],
        "asa": {k: (round(float(v), 5) if isinstance(v, float) else v) for k, v in bundle["asa"].items()},
        "nss_acc": {k: (round(float(v), 5) if isinstance(v, float) else v) for k, v in bundle["nss_acc"].items()},
        "spurious": {k: (round(float(v), 5) if isinstance(v, float) else v) for k, v in bundle["spurious"].items()},
        "gs_phot": {k: round(float(v), 4) for k, v in bundle["gs_phot"].items()},
        "ap_rvs": {k: (round(float(v), 3) if v is not None else None) for k, v in bundle["ap_rvs"].items()},
        "ap_xp": {k: round(float(v), 3) for k, v in bundle["ap_xp"].items()},
        "gsp_mcmc": bundle["gsp_mcmc"],
        "twomass": bundle["twomass"],
        "allwise": bundle["allwise"],
        "skymapper": bundle["skymapper"],
        "wcs_check": bundle["wcs_check"],
        "prior_checks": bundle.get("prior_checks", {}),
        "galex_status": bundle.get("galex_status", "not_run"),
        "gaia_phot_summary": bundle["gaia_phot_summary"],
        "asassn_summary": {k: v for k, v in bundle["asassn_summary"].items() if k != "nightly_mjd_mag"},
        "rvs_spec_summary": {k: v for k, v in bundle["rvs_spec"].items() if not k.endswith("_ds")},
        "nearest_neighbor": bundle["neighbors_top8"][0] if bundle["neighbors_top8"] else None,
        "orbit_analysis": {k: v for k, v in results.items() if k not in ("fit_params_zp", "b_lin_zp")},
    }
    (CODE_DIR / "results.json").write_text(json.dumps(full_out, indent=2, default=str))

    m = results["model_unseen_zp"]
    bs = results["visit_bootstrap"]["stats"]
    lj = results["luminous_companion_joint_fit"]["by_m1"]
    print("\n[7/7] === CALIBRATED SUMMARY ===", flush=True)
    print(f"  P = {m['P_yr']:.3f} yr (boot 90%=[{bs['P_yr']['p05']:.2f}, {bs['P_yr']['p95']:.2f}]; drop-1st={results['robustness']['drop_first_year']['P_yr']}y, drop-last={results['robustness']['drop_last_year']['P_yr']}y)")
    print(f"  e = {m['e']:.3f} | i = {m['i_deg']:.1f} deg | K1 = {m['K_kms']:.2f} km/s | a0 = {m['a0_mas']:.3f} mas | d={m['d_pc']:.0f} pc")
    print(f"  chi2 = {m['chi2']:.2f} / {m['dof']} dof (rchi2 = {m['rchi2']:.3f}, jit_ast={results['jit_ast_mas']} tuned) | rms_ast = {m['rms_ast_mas']:.4f} mas | rms_rv = {m['rms_rv_kms']:.3f} km/s")
    print(f"  M2(ApRvs M1={results['m1_ap_rvs_spec_msun']:.2f}) = {m['M2_m1_spec']:.3f} [90%: {bs['M2_m1_spec']['p05']:.2f}-{bs['M2_m1_spec']['p95']:.2f}] | WD1.40: {results['wd_1p40_comparison']['M1_spec']}")
    print(f"  M2(GSP   M1={results['m1_gspphot_mcmc_msun']:.2f}) = {m['M2_m1_gsp']:.3f} [90%: {bs['M2_m1_gsp']['p05']:.2f}-{bs['M2_m1_gsp']['p95']:.2f}] | WD1.40: {results['wd_1p40_comparison']['M1_gsp']}")
    print(f"  M2(1.30) WD1.40: {results['wd_1p40_comparison']['1.30']}")
    print(f"  Free fdil: alpha={results['model_free_fdil_zp']['fdil']}, dchi2={round(m['chi2']-results['model_free_fdil_zp']['chi2'],2)}, M2={results['model_free_fdil_zp']['M2_m1_spec']}/{results['model_free_fdil_zp']['M2_m1_gsp']}")
    for k in ("1.20", "1.45", "1.81"):
        print(f"  Luminous joint M1={k}: best single MS(1.25-1.65) dchi2={lj[k]['best_single_ms_1p25_1p65']['dchi2_vs_unseen']:+.1f} (ZAMS+0.35: {lj[k]['zams_fainter_0p35mag_min_dchi2_1p25_1p65']:+.1f}) | best equal pair M2={lj[k]['best_equal_pair']['M2']} dchi2={lj[k]['best_equal_pair']['dchi2_vs_unseen']:+.2f}")


if __name__ == "__main__":
    main()
