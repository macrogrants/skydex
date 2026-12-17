#!/usr/bin/env python3
"""Zero-dependency stdlib verifier for Rubin Gal-Plane TNO J1907-2327.

Recomputes TAI->UTC timestamps, AB magnitudes, angular motion, IAU H-G absolute
magnitudes (H_r, H_V), albedo-dependent diameters, empirical global false-alarm
expectation, and 2027 Rubin opposition recovery box extents directly from the
committed astrometry.csv and orbit_and_recovery.json tables.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys


def hg_phase_mag(alpha_deg: float, g_slope: float = 0.15) -> float:
    """IAU two-parameter H-G phase brightening correction (mag)."""
    half_rad = 0.5 * math.radians(alpha_deg)
    t = math.tan(half_rad)
    phi1 = math.exp(-3.33 * (t ** 0.63))
    phi2 = math.exp(-1.87 * (t ** 1.22))
    return -2.5 * math.log10((1.0 - g_slope) * phi1 + g_slope * phi2)


def diameter_km(h_v: float, p_v: float) -> float:
    """Standard radiometric diameter conversion D = 1329 / sqrt(p_V) * 10^(-0.2 H_V)."""
    return (1329.0 / math.sqrt(p_v)) * (10.0 ** (-0.2 * h_v))


def main() -> int:
    here = pathlib.Path(__file__).resolve().parent
    ast_path = here / "astrometry.csv"
    orb_path = here / "orbit_and_recovery.json"

    with ast_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    with orb_path.open("r", encoding="utf-8") as f:
        orb = json.load(f)

    assert len(rows) == 3, f"Expected 3 epochs, found {len(rows)}"

    # 1. Verify TAI->UTC, photometry, blank-sky template, and flags
    mjds_utc: list[float] = []
    ras: list[float] = []
    decs: list[float] = []
    mags: list[float] = []
    for row in rows:
        mjd_tai = float(row["midpointMjdTai"])
        mjd_utc = float(row["mjd_utc"])
        dt_sec = (mjd_tai - mjd_utc) * 86400.0
        assert abs(dt_sec - 37.0) < 1e-4, f"TAI-UTC mismatch: {dt_sec}"

        flux = float(row["psfFlux_nJy"])
        ferr = float(row["psfFluxErr_nJy"])
        tflux = float(row["templateFlux_nJy"])
        mag_calc = -2.5 * math.log10(flux * 1e-9 / 3631.0)
        merr_calc = (2.5 / math.log(10.0)) * (ferr / flux)
        assert abs(mag_calc - float(row["r_mag_ab"])) < 1e-5
        assert abs(merr_calc - float(row["r_mag_err"])) < 1e-5
        assert abs(tflux) / flux < 0.05, "Template flux too bright for blank sky"
        assert float(row["reliability"]) > 0.998
        assert row["isDipole"] == "False" and row["isNegative"] == "False"
        assert row["pixelFlags"] == "False"

        mjds_utc.append(mjd_utc)
        ras.append(float(row["ra_deg"]))
        decs.append(float(row["dec_deg"]))
        mags.append(mag_calc)

    span_d = mjds_utc[-1] - mjds_utc[0]
    assert abs(span_d - orb["arc"]["span_days"]) < 1e-4

    # 2. Verify sky motion rate (retrograde opposition TNO signature)
    cos_dec = math.cos(math.radians(sum(decs) / 3.0))
    dra_as_per_day = (ras[-1] - ras[0]) * cos_dec * 3600.0 / span_d
    ddec_as_per_day = (decs[-1] - decs[0]) * 3600.0 / span_d
    rate_as_per_hr = math.hypot(dra_as_per_day, ddec_as_per_day) / 24.0
    assert dra_as_per_day < -60.0 and -75.0 < dra_as_per_day, f"Unexpected dRA/dt: {dra_as_per_day}"
    assert 2.5 < rate_as_per_hr < 3.5, f"Unexpected total rate: {rate_as_per_hr}"

    # 3. Independently recompute H_r, H_V, and diameters
    phot = orb["photometry_and_size"]
    g_slope = float(phot["phase_slope_G"])
    v_minus_r = float(phot["assumed_V_minus_r"])
    h_r_calc: list[float] = []
    for mag, r_h, delta, alpha in zip(
        mags, phot["r_helio_au"], phot["delta_au"], phot["phase_deg"]
    ):
        ph = hg_phase_mag(alpha, g_slope)
        h_r = mag - 5.0 * math.log10(r_h * delta) - ph
        h_r_calc.append(h_r)

    h_r_med = sorted(h_r_calc)[1]
    h_r_mean = sum(h_r_calc) / 3.0
    h_v_med = h_r_med + v_minus_r
    h_v_mean = h_r_mean + v_minus_r
    assert abs(h_r_med - phot["H_r_median"]) < 1e-3
    assert abs(h_r_mean - phot["H_r_mean"]) < 1e-3
    assert abs(h_v_med - phot["H_V_median"]) < 1e-3
    assert abs(h_v_mean - phot["H_V_mean"]) < 1e-3

    d_lo_mean = diameter_km(h_v_mean, 0.20)
    d_hi_med = diameter_km(h_v_med, 0.04)
    assert abs(d_lo_mean - phot["diameter_km_canonical_range_pV_020_to_004"][0]) < 0.2
    assert abs(d_hi_med - phot["diameter_km_canonical_range_pV_020_to_004"][1]) < 0.2

    # 4. Independently recompute empirical global FAP
    fap = orb["empirical_fap"]
    area_cone = math.pi * (fap["cone_radius_arcsec"] / 3600.0) ** 2
    r_min_as, r_max_as = fap["annulus_dt12_arcsec"]
    a12_retro = math.pi * ((r_max_as ** 2 - r_min_as ** 2) / (3600.0 ** 2)) * fap["retrograde_sector_fraction"]
    a3_tol = math.pi * ((fap["third_night_tol_arcsec"] / 3600.0) ** 2)
    n_seeds = fap["priority_a_seed_count"]

    c_strict = fap["strict_counts_in_cone"]
    c_clean = fap["clean_mag_le_22_counts_in_cone"]
    e_false_strict = n_seeds * ((c_strict[1] / area_cone) * a12_retro) * ((c_strict[2] / area_cone) * a3_tol)
    e_false_clean = n_seeds * ((c_clean[1] / area_cone) * a12_retro) * ((c_clean[2] / area_cone) * a3_tol)
    assert abs(e_false_strict - fap["E_false_global_strict"]) / fap["E_false_global_strict"] < 0.02
    assert abs(e_false_clean - fap["E_false_global_clean22"]) / fap["E_false_global_clean22"] < 0.02

    # 5. Verify 2027-07-15 recovery box extent and exact nominal ephemeris parity
    box = orb["recovery_box_2027_07_15_rubin_x05"]
    ephem_0715 = [e for e in orb["ephemeris_2027_rubin"] if e["date_utc"] == "2027-07-15"][0]
    assert abs(box["ra_nom_deg"] - ephem_0715["ra_nom"]) < 1e-6
    assert abs(box["dec_nom_deg"] - ephem_0715["dec_nom"]) < 1e-6
    box_ra_am = (box["ra_box_deg"][1] - box["ra_box_deg"][0]) * math.cos(math.radians(box["dec_nom_deg"])) * 60.0
    box_dec_am = (box["dec_box_deg"][1] - box["dec_box_deg"][0]) * 60.0
    assert 35.0 <= box_ra_am <= 45.0 and 4.0 <= box_dec_am <= 6.0

    print("VERIFIED: rubin-galplane-tno-j1907-2327 (T2_priorityA_galplane_0009)")
    print(f"  Arc: 3 r-band nights, span = {span_d:.4f} d, motion = ({dra_as_per_day:.2f}, {ddec_as_per_day:.2f}) arcsec/d ({rate_as_per_hr:.2f} arcsec/hr)")
    print(f"  Photometry: r = {min(mags):.3f}-{max(mags):.3f} AB, H_r = {h_r_med:.3f} (med) / {h_r_mean:.3f} (mean), H_V = {h_v_med:.3f}-{h_v_mean:.3f}")
    print(f"  Diameter (p_V = 0.20-0.04): {d_lo_mean:.1f}-{d_hi_med:.1f} km")
    print(f"  Empirical global FAP (13,437 seeds): E_false = {e_false_strict:.2e} (strict) to {e_false_clean:.2e} (clean<=22)")
    print(f"  2027-07-15 Rubin recovery box: {box_ra_am:.1f}' x {box_dec_am:.1f}' centered at ({box['ra_nom_deg']:.4f}, {box['dec_nom_deg']:.4f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
