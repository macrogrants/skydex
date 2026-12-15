#!/usr/bin/env python3
"""Independent live-archive verification of ELG-58 (TIC 359122543 / Gaia DR4 3956885891574234240).

Queries:
  1. ESA Gaia DR4 TAP (gaia_source, spurious_signal, vari_classifier_result,
     nss_two_body_orbit, vari_compact_companion)
  2. SDSS DR18 SkyServer photometry & spectroscopy flag
  3. Binary mass function & minimum companion mass check
  4. Optional (--tess): live MAST TESScut 11x11 FFI extraction for Sectors 23 & 49
"""
from __future__ import annotations

import argparse
import io
import json
import math
import urllib.parse
import urllib.request
import zipfile

SOURCE_ID = 3956885891574234240
RA_DEG = 194.617367
DEC_DEG = 24.043987
P_ORB_D = 0.29567850
T0_MJD = 59344.987526
T0_BTJD = T0_MJD + 2400000.5 - 2457000.0
K1_KMS = 233.12
M1_MSUN = 0.1823

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
SDSS_SQL = "https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch"
TESSCUT_URL = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"


def gaia_tap(adql: str, timeout: int = 45) -> list[dict]:
    body = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql}
    ).encode("utf-8")
    req = urllib.request.Request(GAIA_TAP, data=body, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        js = json.loads(resp.read().decode("utf-8"))
    cols = [c["name"] for c in js["metadata"]]
    return [dict(zip(cols, row)) for row in js["data"]]


def check_gaia_dr4() -> dict:
    src_rows = gaia_tap(
        f"""
        SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp,
               parallax, parallax_error, tentative_parallax_bias,
               pmra, pmdec, ruwe, visibility_periods_used,
               ipd_frac_multi_peak, astrometric_excess_noise,
               phot_variable_flag
        FROM gaiadr4.gaia_source
        WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {RA_DEG}, {DEC_DEG}, 15.0/3600.0))
        """
    )
    src = [r for r in src_rows if r["source_id"] == SOURCE_ID][0]
    bias = src["tentative_parallax_bias"] or 0.0
    plx_corr = src["parallax"] - bias
    plx_err = src["parallax_error"]
    snr = plx_corr / plx_err
    d_pc = 1000.0 / plx_corr
    d_err_pc = d_pc * (plx_err / plx_corr)

    sp = gaia_tap(
        f"""
        SELECT phot_g_n_obs, phot_g_freq, phot_g_freq_sde,
               phot_g_corr_ipd, phot_g_scanangle_ampl24
        FROM gaiadr4.spurious_signal
        WHERE source_id = {SOURCE_ID}
        """
    )[0]
    expected_2f = 2.0 / P_ORB_D
    ppm = abs(sp["phot_g_freq"] - expected_2f) / expected_2f * 1e6

    vc = gaia_tap(
        f"SELECT prob_solarlike, prob_ell FROM gaiadr4.vari_classifier_result WHERE source_id = {SOURCE_ID}"
    )
    nss_hits = len(gaia_tap(f"SELECT source_id FROM gaiadr4.nss_two_body_orbit WHERE source_id = {SOURCE_ID}"))
    vcc_hits = len(gaia_tap(f"SELECT source_id FROM gaiadr4.vari_compact_companion WHERE source_id = {SOURCE_ID}"))

    return {
        "neighbors_within_15arcsec": len(src_rows) - 1,
        "phot_variable_flag": src["phot_variable_flag"],
        "plx_raw_mas": round(src["parallax"], 4),
        "plx_bias_mas": round(bias, 4),
        "plx_corr_mas": round(plx_corr, 4),
        "plx_err_mas": round(plx_err, 4),
        "plx_snr": round(snr, 2),
        "d_pc": round(d_pc, 2),
        "d_err_pc": round(d_err_pc, 2),
        "ruwe": round(src["ruwe"], 3),
        "visibility_periods_used": src["visibility_periods_used"],
        "ipd_frac_multi_peak": src["ipd_frac_multi_peak"],
        "phot_g_n_obs": sp["phot_g_n_obs"],
        "phot_g_freq_cd": round(sp["phot_g_freq"], 6),
        "expected_2f_cd": round(expected_2f, 6),
        "freq_match_ppm": round(ppm, 2),
        "phot_g_freq_sde": round(sp["phot_g_freq_sde"], 2),
        "phot_g_corr_ipd": round(sp["phot_g_corr_ipd"], 4),
        "phot_g_scanangle_ampl24": round(sp["phot_g_scanangle_ampl24"], 4),
        "vari_classifier_prob_solarlike": round(vc[0]["prob_solarlike"], 4) if vc else None,
        "vari_classifier_prob_ell": round(vc[0]["prob_ell"], 5) if vc else None,
        "nss_two_body_orbit_hits": nss_hits,
        "vari_compact_companion_hits": vcc_hits,
    }


def check_sdss_dr18() -> dict:
    sql = (
        f"SELECT TOP 1 p.objID, p.u, p.err_u, p.g, p.err_g, p.r, p.i, p.z, p.specObjID "
        f"FROM PhotoObjAll p JOIN dbo.fGetNearbyObjEq({RA_DEG}, {DEC_DEG}, 0.05) n ON p.objID = n.objID "
        f"ORDER BY n.distance ASC"
    )
    url = f"{SDSS_SQL}?{urllib.parse.urlencode({'cmd': sql, 'format': 'json'})}"
    try:
        with urllib.request.urlopen(url, timeout=20) as resp:
            js = json.loads(resp.read().decode("utf-8"))
        row = js[0]["Rows"][0]
        u_g = row["u"] - row["g"]
        err_ug = math.hypot(row["err_u"], row["err_g"])
        return {
            "objID": row["objID"],
            "u_minus_g": round(u_g, 3),
            "u_minus_g_err": round(err_ug, 3),
            "specObjID": row["specObjID"],
        }
    except Exception as exc:
        return {"error": str(exc)}


def check_mass_function() -> dict:
    # f(M) = P * K1^3 / (2 * pi * G)
    G_SI = 6.67430e-11
    MSUN_KG = 1.98847e30
    f_m = (P_ORB_D * 86400.0) * ((K1_KMS * 1000.0) ** 3) / (2.0 * math.pi * G_SI * MSUN_KG)
    # Solve M2^3 / (M1 + M2)^2 = f_m for i = 90 deg
    lo, hi = 0.01, 5.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if (mid ** 3) / ((M1_MSUN + mid) ** 2) < f_m:
            lo = mid
        else:
            hi = mid
    return {"f_M_msun": round(f_m, 4), "M2_min_msun": round(0.5 * (lo + hi), 4)}


def check_tesscut() -> dict:
    import numpy as np
    from astropy.io import fits

    def fit_harmonics(time: np.ndarray, dmag: np.ndarray) -> dict:
        phi = ((time - T0_BTJD) / P_ORB_D) % 1.0
        X = np.column_stack([
            np.ones_like(phi),
            np.cos(2 * np.pi * phi),
            np.sin(2 * np.pi * phi),
            np.cos(4 * np.pi * phi),
            np.sin(4 * np.pi * phi),
        ])
        beta, _, _, _ = np.linalg.lstsq(X, dmag, rcond=None)
        sigma = float(np.std(dmag - X @ beta, ddof=5))
        err = np.sqrt(np.diag((sigma ** 2) * np.linalg.inv(X.T @ X)))
        return {
            "n": int(len(time)),
            "rms_mag": round(sigma, 5),
            "a2_cos_mag": round(float(beta[3]), 5),
            "a2_cos_err": round(float(err[3]), 5),
            "a2_cos_snr": round(float(beta[3] / err[3]), 2),
            "a2_sin_snr": round(float(beta[4] / err[4]), 2),
        }

    def detrend(time: np.ndarray, flux: np.ndarray):
        gaps = np.where(np.diff(time) > 0.5)[0] + 1
        mag_res = np.zeros_like(flux)
        keep = np.ones(len(time), dtype=bool)
        for idx in np.split(np.arange(len(time)), gaps):
            if len(idx) < 20:
                keep[idx] = False
                continue
            tc = time[idx] - np.mean(time[idx])
            fc = flux[idx]
            med = np.median(fc)
            mad = np.median(np.abs(fc - med)) * 1.4826
            ok = np.abs(fc - med) < 4.0 * max(mad, 1e-6)
            if np.sum(ok) < 10:
                keep[idx] = False
                continue
            trend = np.polyval(np.polyfit(tc[ok], fc[ok], deg=3), tc)
            ratio = fc / trend
            ok2 = ok & (ratio > 0.5) & (ratio < 1.5)
            keep[idx] = ok2
            mag_res[idx[ok2]] = -2.5 * np.log10(ratio[ok2])
        return time[keep], mag_res[keep]

    sectors_out = {}
    t3_all, m3_all, w3_all = [], [], []
    t1_all, m1_all, w1_all = [], [], []
    for sec in (23, 49):
        url = f"{TESSCUT_URL}?{urllib.parse.urlencode({'ra': RA_DEG, 'dec': DEC_DEG, 'x': 11, 'y': 11, 'sector': sec})}"
        with urllib.request.urlopen(url, timeout=120) as resp:
            zf = zipfile.ZipFile(io.BytesIO(resp.read()))
            fits_name = [n for n in zf.namelist() if n.endswith(".fits")][0]
            with fits.open(io.BytesIO(zf.read(fits_name))) as hdul:
                tab = hdul[1].data
                t = np.asarray(tab["TIME"], dtype=float)
                cube = np.asarray(tab["FLUX"], dtype=float)
                qual = np.asarray(tab["QUALITY"], dtype=int)
        ny, nx = cube.shape[1], cube.shape[2]
        cy, cx = ny // 2, nx // 2
        ap3 = np.sum(cube[:, cy - 1 : cy + 2, cx - 1 : cx + 2], axis=(1, 2))
        ap1 = cube[:, cy, cx]
        yy, xx = np.mgrid[0:ny, 0:nx]
        bg = np.nanmedian(cube[:, (np.abs(yy - cy) >= 3) | (np.abs(xx - cx) >= 3)], axis=1)
        f3, f1 = ap3 - 9.0 * bg, ap1 - bg
        good = (qual == 0) & np.isfinite(t) & np.isfinite(f3) & np.isfinite(f1) & (f3 > 0)
        t3, m3 = detrend(t[good], f3[good])
        t1, m1 = detrend(t[good], f1[good])
        tbg, mbg = detrend(t[good], bg[good] - np.min(bg[good]) + 100.0)
        r3, r1, rbg = fit_harmonics(t3, m3), fit_harmonics(t1, m1), fit_harmonics(tbg, mbg)
        sectors_out[f"S{sec}"] = {"ap3": r3, "ap1": r1, "bg_null_a2_cos_snr": rbg["a2_cos_snr"]}
        t3_all.append(t3); m3_all.append(m3); w3_all.append(np.full(len(t3), 1.0 / (r3["rms_mag"] ** 2)))
        t1_all.append(t1); m1_all.append(m1); w1_all.append(np.full(len(t1), 1.0 / (r1["rms_mag"] ** 2)))

    out = {"sectors": sectors_out}
    for key, ts, ms, ws in (("joint_3x3", t3_all, m3_all, w3_all), ("joint_1x1", t1_all, m1_all, w1_all)):
        t = np.concatenate(ts); m = np.concatenate(ms); w = np.concatenate(ws)
        phi = ((t - T0_BTJD) / P_ORB_D) % 1.0
        X = np.column_stack([
            np.ones_like(phi), np.cos(2 * np.pi * phi), np.sin(2 * np.pi * phi),
            np.cos(4 * np.pi * phi), np.sin(4 * np.pi * phi),
        ])
        cov = np.linalg.inv((X.T * w) @ X)
        beta = cov @ ((X.T * w) @ m)
        err = np.sqrt(np.diag(cov))
        out[key] = {
            "n": int(len(t)),
            "a2_cos_mag": round(float(beta[3]), 5),
            "a2_cos_err": round(float(err[3]), 5),
            "a2_cos_snr": round(float(beta[3] / err[3]), 2),
            "a2_sin_snr": round(float(beta[4] / err[4]), 2),
        }
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent live-archive check of ELG-58.")
    ap.add_argument("--tess", action="store_true", help="Also download & fit MAST TESScut S23+S49 FFIs (requires numpy, astropy).")
    args = ap.parse_args()
    result = {
        "gaia_dr4": check_gaia_dr4(),
        "sdss_dr18": check_sdss_dr18(),
        "mass_function": check_mass_function(),
    }
    if args.tess:
        result["tesscut"] = check_tesscut()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
