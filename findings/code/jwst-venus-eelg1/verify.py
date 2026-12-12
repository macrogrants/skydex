#!/usr/bin/env python3
"""
Zero-dependency Python standard library verifier for JWST-VENUS-EELG1 (jwst-venus-eelg1).
Run with: python3 -I findings/code/jwst-venus-eelg1/verify.py

Recomputes 7-band AB magnitudes, sawtooth nebular emission-line excesses
(F200W +1.61 mag, F277W +0.87 mag, F444W +0.86 mag), continuum-only vs EELG
chi^2 significance, extended empirical field-PSF ratios, Stage-2 F444W/F356W
four-dither stability with edge-margin check, and exact Skydex card + asset parity.
"""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
SUMMARY_PATH = CODE_DIR / "summary.json"
REPO_ROOT = CODE_DIR.parent.parent.parent
CARD_PATH = REPO_ROOT / "findings" / "jwst-venus-eelg1.md"

BANDS = ("F090W", "F115W", "F150W", "F200W", "F277W", "F356W", "F444W")
LAM_UM = {
    "F090W": 0.901,
    "F115W": 1.154,
    "F150W": 1.501,
    "F200W": 1.990,
    "F277W": 2.786,
    "F356W": 3.563,
    "F444W": 4.421,
}


def abmag_from_njy(f_njy: float) -> float:
    return -2.5 * math.log10(f_njy * 1e-9) + 8.90


def fit_powerlaw_chi2(phot: dict[str, dict[str, float]], sys_floor: float = 0.05) -> float:
    """Best-fit single power-law continuum chi^2 over all 7 bands with a systematic floor."""
    lams = [LAM_UM[b] for b in BANDS]
    fs = [phot[b]["flux_njy"] for b in BANDS]
    sigs = [math.hypot(phot[b]["flux_err_njy"], sys_floor * phot[b]["flux_njy"]) for b in BANDS]
    best = 1e99
    for k in range(-40, 81):
        alpha = k * 0.05
        basis = [x ** alpha for x in lams]
        num = sum((b * y) / (s * s) for b, y, s in zip(basis, fs, sigs))
        den = sum((b / s) ** 2 for b, s in zip(basis, sigs))
        amp = num / den
        chi2 = sum(((y - amp * b) / s) ** 2 for y, b, s in zip(fs, basis, sigs))
        if chi2 < best:
            best = chi2
    return best


def main() -> None:
    s = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    phot = s["photometry_7band"]
    pred = s["eelg_model_pred_flux_njy"]
    psf = s["psf_comparison_clean"]
    dith = s["stage2_dithers"]

    print(f"=== Verifying {s['designation']} ({s['id']}) ===")

    # 1. 7-band AB magnitudes and sawtooth emission-line excesses
    for b in BANDS:
        m_calc = abmag_from_njy(phot[b]["flux_njy"])
        assert abs(m_calc - phot[b]["abmag"]) < 0.015, f"{b} AB mismatch: {m_calc:.3f}"
    jump_200 = phot["F150W"]["abmag"] - phot["F200W"]["abmag"]
    jump_277 = phot["F356W"]["abmag"] - phot["F277W"]["abmag"]
    jump_444 = phot["F356W"]["abmag"] - phot["F444W"]["abmag"]
    assert abs(jump_200 - s["sawtooth_excesses_mag"]["F150W_m_F200W"]) < 0.005
    assert abs(jump_277 - s["sawtooth_excesses_mag"]["F356W_m_F277W"]) < 0.005
    assert abs(jump_444 - s["sawtooth_excesses_mag"]["F356W_m_F444W"]) < 0.005
    assert phot["F200W"]["snr"] > 115.0 and phot["F444W"]["snr"] > 60.0
    print(
        f"  [PASS] Sawtooth SED: F200W={phot['F200W']['abmag']:.3f} (+{jump_200:.2f} mag, {phot['F200W']['snr']:.1f}sig), "
        f"F277W +{jump_277:.2f} mag, F444W +{jump_444:.2f} mag ({phot['F444W']['snr']:.1f}sig)"
    )

    # 2. Pure-stdlib continuum-only rejection vs EELG model (explicit 4%-floor and 5%-floor checks)
    mf = s["model_falsification"]
    chi2_cont_4 = fit_powerlaw_chi2(phot, sys_floor=0.04)
    sigs_4 = [math.hypot(phot[b]["flux_err_njy"], 0.04 * phot[b]["flux_njy"]) for b in BANDS]
    chi2_eelg_4 = sum(((phot[b]["flux_njy"] - pred[b]) / sg) ** 2 for b, sg in zip(BANDS, sigs_4))
    delta_chi2_4 = chi2_cont_4 - chi2_eelg_4
    assert abs(chi2_cont_4 - mf["continuum_only_chi2"]) < 0.25
    assert abs(chi2_eelg_4 - mf["eelg_model_chi2_4pct"]) < 0.15
    assert abs(delta_chi2_4 - mf["delta_chi2_4pct"]) < 0.25

    chi2_cont_5 = fit_powerlaw_chi2(phot, sys_floor=0.05)
    assert abs(chi2_cont_5 - mf["continuum_only_chi2_5pct"]) < 0.25
    plat_lo, plat_hi = mf["eelg_z2p7_3p43_plateau_chi2_range"]
    d5_lo = chi2_cont_5 - plat_hi
    d5_hi = chi2_cont_5 - plat_lo
    assert abs(d5_lo - mf["delta_chi2_5pct_plateau_range"][0]) < 0.25
    assert abs(d5_hi - mf["delta_chi2_5pct_plateau_range"][1]) < 0.25
    print(
        f"  [PASS] Nebular excess: 4%-floor continuum chi2={chi2_cont_4:.2f} vs EELG chi2={chi2_eelg_4:.2f} "
        f"(Delta={delta_chi2_4:.2f}); 5%-floor continuum chi2={chi2_cont_5:.2f} vs plateau {plat_lo:.2f}-{plat_hi:.2f} "
        f"(Delta={d5_lo:.1f}-{d5_hi:.1f})"
    )

    # 3. Extended core empirical field-PSF check
    for b, row in psf.items():
        assert abs(row["target_fwhm_arcsec"] / row["field_psf_fwhm_arcsec"] - row["ratio"]) < 0.002
        assert 1.09 <= row["ratio"] <= 1.18
    print(
        f"  [PASS] Resolved core PSF ratios: F150W={psf['F150W']['ratio']:.3f}, F200W={psf['F200W']['ratio']:.3f}, "
        f"F356W={psf['F356W']['ratio']:.3f}, F444W={psf['F444W']['ratio']:.3f}"
    )

    # 4. Stage-2 4-dither verification & edge-margin roll-off check
    exps = dith["F444W"]["exposures"]
    assert len(exps) == 4
    assert len({(round(e["x_det"], 1), round(e["y_det"], 1)) for e in exps}) == 4
    assert all(e["dq_center"] == 0 for e in exps)
    std_444 = statistics.pstdev([e["ab_mag_r020"] for e in exps])
    assert abs(std_444 - dith["F444W"]["mag_std"]) < 0.002
    edge_diff = abs(statistics.mean([exps[2]["ab_mag_r020"], exps[3]["ab_mag_r020"]]) - statistics.mean([exps[0]["ab_mag_r020"], exps[1]["ab_mag_r020"]]))
    assert edge_diff < 0.04, f"Unexpected edge roll-off: {edge_diff:.3f}"
    std_356 = statistics.pstdev(dith["F356W"]["dither_mags"])
    assert abs(std_356 - dith["F356W"]["mag_std"]) < 0.003
    print(
        f"  [PASS] Stage-2 Dithers: 4/4 unique pos, 4/4 DQ=0, F444W std={std_444:.3f} mag "
        f"(edge delta={edge_diff:.3f} mag), F356W std={std_356:.3f} mag, astro_rms={dith['F444W']['astro_rms_mas']} mas"
    )

    # 5. Card & WebP asset parity check
    if CARD_PATH.is_file():
        card_txt = CARD_PATH.read_text(encoding="utf-8")
        assert f"ra_deg: {s['ra_deg']}" in card_txt
        assert f"dec_deg: {s['dec_deg']}" in card_txt
        assert f"epoch_mjd: {s['epoch_mjd']}" in card_txt
        for b in BANDS:
            pat = f"[{LAM_UM[b]}, {phot[b]['abmag']}]"
            assert pat in card_txt, f"Missing SED point {pat} in card"
            pred_ab = round(abmag_from_njy(pred[b]), 3)
            pat_m = f"[{LAM_UM[b]}, {pred_ab}]"
            assert pat_m in card_txt, f"Missing EELG model point {pat_m} in card"
        for asset_rel in s["assets"]:
            ap = REPO_ROOT / asset_rel
            assert ap.is_file(), f"Missing asset {asset_rel}"
            sz = ap.stat().st_size
            assert sz <= 153600, f"Asset {asset_rel} exceeds 150 KB ({sz} bytes)"
        print(f"  [PASS] Card parity and {len(s['assets'])} WebP assets (<=150 KB each) verified")

    print("ALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
