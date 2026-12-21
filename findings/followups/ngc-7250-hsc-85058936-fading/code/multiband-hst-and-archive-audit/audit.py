#!/usr/bin/env python3
"""Reproduce the multi-band HST SED fit, fade metrics, and archive audit summary
for HSC 85058936 in NGC 7250 (parent finding: ngc-7250-hsc-85058936-fading).

Runs completely offline using only the Python standard library and the attached
CSV tables (`photometry.csv` and `archive_sweep.csv`).
"""
from __future__ import annotations

import argparse
import csv
import math
import pathlib
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
PHOT_CSV = HERE / "photometry.csv"
ARCHIVE_CSV = HERE / "archive_sweep.csv"

# Target & host parameters (NGC 7250; distance modulus mu = 31.48, d = 19.8 Mpc)
RA_DEG = 334.5835550279823
DEC_DEG = 40.54672060869576
DIST_MPC = 19.8
MPC_CM = 3.085677581491367e24
RSUN_CM = 6.957e10
LSUN_ERG_S = 3.828e33
H_CGS = 6.62607015e-27
C_CGS = 2.99792458e10
K_CGS = 1.380649e-16
SIGMA_SB = 5.670374419e-5

# Effective pivot wavelengths (Angstrom) and MW extinction A_lambda for E(B-V) = 0.153
BAND_PARAMS = {
    "F555W": (5308.0, 0.48),
    "F814W": (8024.0, 0.27),
    "F160W": (15369.0, 0.09),
}


def flux_njy_to_ab(flux_njy: float) -> float:
    return -2.5 * math.log10(flux_njy * 1e-9 / 3631.0)


def deredden_njy(flux_njy: float, a_mag: float) -> float:
    return flux_njy * (10.0 ** (0.4 * a_mag))


def planck_fnu_cgs(lam_ang: float, temp_k: float) -> float:
    """Monochromatic surface flux pi * B_nu(T) in erg s^-1 cm^-2 Hz^-1."""
    lam_cm = lam_ang * 1e-8
    nu = C_CGS / lam_cm
    x = (H_CGS * nu) / (K_CGS * temp_k)
    b_nu = (2.0 * H_CGS * (nu ** 3) / (C_CGS ** 2)) / math.expm1(x)
    return math.pi * b_nu


def fit_blackbody_3band(
    obs_njy: dict[str, float],
    err_njy: dict[str, float],
    dist_mpc: float = DIST_MPC,
) -> dict[str, float]:
    """Grid + golden-section refinement for a 3-band dereddened blackbody SED."""
    bands = ["F555W", "F814W", "F160W"]
    d_cm = dist_mpc * MPC_CM
    y = [deredden_njy(obs_njy[b], BAND_PARAMS[b][1]) for b in bands]
    dy = [deredden_njy(err_njy[b], BAND_PARAMS[b][1]) for b in bands]
    lams = [BAND_PARAMS[b][0] for b in bands]

    def eval_temp(temp_k: float) -> tuple[float, float]:
        # Model flux in nJy for R_* = 1 R_sun: F_nu = (R/d)^2 * pi * B_nu * 1e32
        m = [((RSUN_CM / d_cm) ** 2) * planck_fnu_cgs(lam, temp_k) * 1e32 for lam in lams]
        # Optimal scale s = (R_* / R_sun)^2 analytically by weighted least squares
        num = sum((yi * mi) / (si * si) for yi, mi, si in zip(y, m, dy))
        den = sum((mi * mi) / (si * si) for mi, si in zip(m, dy))
        scale = num / den
        chi2 = sum(((yi - scale * mi) / si) ** 2 for yi, mi, si in zip(y, m, dy))
        return chi2, math.sqrt(max(scale, 0.0))

    best_t = 3000.0
    best_chi2 = float("inf")
    best_r = 0.0
    for t in range(1800, 6001, 5):
        c2, r_sun = eval_temp(float(t))
        if c2 < best_chi2:
            best_chi2, best_t, best_r = c2, float(t), r_sun

    # Fine 0.5 K scan around grid minimum
    t0 = best_t
    for i in range(-20, 21):
        t = t0 + 0.5 * i
        c2, r_sun = eval_temp(t)
        if c2 < best_chi2:
            best_chi2, best_t, best_r = c2, t, r_sun

    l_erg_s = 4.0 * math.pi * ((best_r * RSUN_CM) ** 2) * SIGMA_SB * (best_t ** 4)
    l_lsun = l_erg_s / LSUN_ERG_S
    m_bol = 4.74 - 2.5 * math.log10(l_lsun)
    return {
        "T_eff_K": best_t,
        "R_rsun": best_r,
        "L_lsun": l_lsun,
        "log_L": math.log10(l_lsun),
        "M_bol": m_bol,
        "chi2": best_chi2,
    }


def load_photometry() -> list[dict[str, str]]:
    with PHOT_CSV.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_archive_sweep() -> list[dict[str, str]]:
    with ARCHIVE_CSV.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def run_offline() -> None:
    phot = load_photometry()
    arch = load_archive_sweep()

    f350 = [r for r in phot if r["filter"] == "F350LP"]
    f475 = [r for r in phot if r["filter"] == "F475X"]
    f555 = [r for r in phot if r["filter"] == "F555W"]
    f814 = [r for r in phot if r["filter"] == "F814W"]
    f160 = [r for r in phot if r["filter"] == "F160W"]

    # Weighted-mean F160W across the 3 Roll-B visits
    w_sum = sum(1.0 / (float(r["err_njy"]) ** 2) for r in f160)
    f160_mean = sum(float(r["flux_njy"]) / (float(r["err_njy"]) ** 2) for r in f160) / w_sum
    f160_err = math.sqrt(1.0 / w_sum)
    f160_snr = f160_mean / f160_err

    # 74-day F350LP swing
    f350_first = float(f350[0]["flux_njy"])
    f350_peak = max(float(r["flux_njy"]) for r in f350)
    f350_last = float(f350[-1]["flux_njy"])

    # F555W Sep 28 -> Nov 24 jump
    f555_sep, e555_sep = float(f555[0]["flux_njy"]), float(f555[0]["err_njy"])
    f555_nov, e555_nov = float(f555[1]["flux_njy"]), float(f555[1]["err_njy"])
    f555_jump_sigma = (f555_nov - f555_sep) / math.hypot(e555_sep, e555_nov)

    # F814W peak vs 2015 and 2023 3-sigma limit
    f814_peak = max(float(r["flux_njy"]) for r in f814 if r["date_utc"].startswith("2013"))
    f814_2015 = float([r for r in f814 if r["date_utc"].startswith("2015")][0]["flux_njy"])
    f814_2023_row = [r for r in f814 if r["date_utc"].startswith("2023")][0]
    f814_2023_lim = float(f814_2023_row["limit_3sigma_njy"])
    fade_ratio = f814_peak / f814_2023_lim
    fade_mag = 2.5 * math.log10(fade_ratio)

    # Blue F475X limit colors
    f475_lim = float(f475[0]["limit_3sigma_njy"])
    f475_ab = flux_njy_to_ab(f475_lim)

    # 3-band RSG blackbody fits (Sep/Oct vs Late-Nov)
    sed_early = fit_blackbody_3band(
        {"F555W": 62.7, "F814W": 600.0, "F160W": f160_mean},
        {"F555W": 8.2, "F814W": 20.0, "F160W": f160_err},
    )
    sed_late = fit_blackbody_3band(
        {"F555W": 116.5, "F814W": 580.0, "F160W": f160_mean},
        {"F555W": 7.6, "F814W": 20.0, "F160W": f160_err},
    )

    print("=== HSC 85058936 (NGC 7250) Multi-Band HST & Archive Audit ===")
    print(f"Photometry rows: {len(phot)} ({len(f350)} F350LP, {len(f475)} F475X, {len(f555)} F555W, {len(f814)} F814W, {len(f160)} F160W)")
    print(f"F350LP 74-day swing: {f350_first:.1f} -> {f350_peak:.1f} (+{100*(f350_peak/f350_first - 1):.1f}%) -> {f350_last:.1f} nJy ({100*(f350_last/f350_peak - 1):.1f}%)")
    print(f"F555W Sep->Nov jump: {f555_sep:.1f} -> {f555_nov:.1f} nJy (+{100*(f555_nov/f555_sep - 1):.1f}%, +{f555_jump_sigma:.1f} sigma)")
    print(f"F475X 3-sigma limit: < {f475_lim:.1f} nJy (AB > {f475_ab:.2f}; F475X-F814W > +{f475_ab - flux_njy_to_ab(573.0):.2f})")
    print(f"F160W combined (3 visits): {f160_mean:.1f} +/- {f160_err:.1f} nJy (+{f160_snr:.1f} sigma, AB = {flux_njy_to_ab(f160_mean):.2f})")
    print(f"F814W fade: {f814_peak:.1f} -> {f814_2015:.1f} nJy (2015, {100*(f814_2015/f814_peak - 1):.1f}%) -> < {f814_2023_lim:.1f} nJy (2023 3-sigma, AB > {flux_njy_to_ab(f814_2023_lim):.2f}, > {fade_mag:.2f} mag, > {fade_ratio:.1f}x)")
    print()
    print("Dereddened 3-band blackbody SED (d = 19.8 Mpc, MW E(B-V) = 0.153):")
    print(f"  Sep/Oct 2013 : T_eff = {sed_early['T_eff_K']:.0f} K, R = {sed_early['R_rsun']:.0f} R_sun, L = {sed_early['L_lsun']:.2e} L_sun (log L = {sed_early['log_L']:.2f}, M_bol = {sed_early['M_bol']:.2f}, chi2 = {sed_early['chi2']:.2f})")
    print(f"  Late-Nov 2013: T_eff = {sed_late['T_eff_K']:.0f} K, R = {sed_late['R_rsun']:.0f} R_sun, L = {sed_late['L_lsun']:.2e} L_sun (log L = {sed_late['log_L']:.2f}, M_bol = {sed_late['M_bol']:.2f}, chi2 = {sed_late['chi2']:.2f})")
    print()
    print(f"Archive sweep rows: {len(arch)}")
    for row in arch:
        print(f"  - [{row['coverage_status']}] {row['facility_instrument']} ({row['date_range']}): {row['obs_or_frame_ids']}")


def check_live_smoka_and_hla() -> None:
    """Optional live check: verify HLA cutout endpoint and test whether NAOJ SMOKA is reachable."""
    hla_url = (
        "https://hla.stsci.edu/cgi-bin/fitscut.cgi?"
        + urllib.parse.urlencode({"red": "ic130a020", "ra": f"{RA_DEG:.6f}", "dec": f"{DEC_DEG:.6f}", "size": "16"})
    )
    print(f"Checking HLA fitscut endpoint ({hla_url}) ...")
    try:
        req = urllib.request.Request(hla_url, method="HEAD", headers={"User-Agent": "skydex-audit/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            print(f"  HLA status: HTTP {resp.status}")
    except Exception as exc:
        print(f"  HLA check failed: {exc}")

    smoka_url = "https://smoka.nao.ac.jp/"
    print(f"Checking NAOJ SMOKA availability ({smoka_url}) ...")
    try:
        req = urllib.request.Request(smoka_url, method="HEAD", headers={"User-Agent": "skydex-audit/1.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            print(f"  SMOKA status: HTTP {resp.status} — SMOKA is reachable! Retrieve Subaru/FOCAS FCSA00157671-78 and query post-2016 HSC + 2012-2026 MOIRCS/IRCS.")
    except Exception as exc:
        print(f"  SMOKA still unreachable ({exc}) — NAOJ ADAC security suspension remains active.")


def main() -> int:
    ap = argparse.ArgumentParser(description="Reproduce the HSC 85058936 multi-band HST and archive audit.")
    ap.add_argument("--live", action="store_true", help="Also ping HLA fitscut and NAOJ SMOKA availability.")
    args = ap.parse_args()
    run_offline()
    if args.live:
        print()
        check_live_smoka_and_hla()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
