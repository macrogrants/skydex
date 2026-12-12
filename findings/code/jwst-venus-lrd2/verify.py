#!/usr/bin/env python3
"""
Zero-dependency Python standard library verifier for JWST-VENUS-LRD2 (jwst-venus-lrd2).
Run with: python3 -I findings/code/jwst-venus-lrd2/verify.py

Recomputes AB magnitudes from audited nanojansky fluxes, diagnostic colors,
UV spectral slopes (beta_UV), dual-component astrometric separation and PA,
empirical field-PSF ratios, Stage-2 F444W/F356W dither stability (including
Dither #4 core-NaN dip disclosure), and point-for-point Skydex card + asset parity.
"""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
SUMMARY_PATH = CODE_DIR / "summary.json"
REPO_ROOT = CODE_DIR.parent.parent.parent
CARD_PATH = REPO_ROOT / "findings" / "jwst-venus-lrd2.md"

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


def fit_beta_uv(bands: tuple[str, ...], fluxes: dict[str, float], errs: dict[str, float]) -> float:
    """Weighted log-log power-law fit f_lambda ~ lambda^beta (f_nu ~ lambda^(beta+2))."""
    xs = [math.log10(LAM_UM[b]) for b in bands]
    ys = [math.log10(fluxes[b]) for b in bands]
    ws = [1.0 / ((errs[b] / (fluxes[b] * math.log(10.0))) ** 2) for b in bands]
    wsum = sum(ws)
    xbar = sum(w * x for w, x in zip(ws, xs)) / wsum
    ybar = sum(w * y for w, y in zip(ws, ys)) / wsum
    num = sum(w * (x - xbar) * (y - ybar) for w, x, y in zip(ws, xs, ys))
    den = sum(w * (x - xbar) ** 2 for w, x in zip(ws, xs))
    return (num / den) - 2.0


def main() -> None:
    s = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    c1 = s["components"]["comp1_red_lrd_core_ene"]
    c2 = s["components"]["comp2_blue_uv_companion_wsw"]
    psf = s["psf_comparison_clean"]
    dith = s["stage2_dithers"]

    print(f"=== Verifying {s['designation']} ({s['id']}) ===")

    # 1. Comp 1 AB magnitudes, F090W 3-sigma dropout, colors, and beta_UV
    for b in ("F115W", "F150W", "F200W", "F277W", "F356W", "F444W"):
        m_calc = abmag_from_njy(c1["photometry_njy"][b])
        assert abs(m_calc - c1["abmag"][b]) < 0.015, f"Comp 1 {b} AB mismatch: {m_calc:.3f}"
    ul_c1 = abmag_from_njy(3.0 * c1["photometry_err_njy"]["F090W"])
    assert abs(ul_c1 - c1["F090W_3sig_ul_clean"]) < 0.03, f"Comp 1 F090W UL mismatch: {ul_c1:.2f}"
    assert c1["photometry_njy"]["F090W"] < 0.0
    c_277_444 = c1["abmag"]["F277W"] - c1["abmag"]["F444W"]
    c_356_444 = c1["abmag"]["F356W"] - c1["abmag"]["F444W"]
    c_090_115_min = c1["F090W_3sig_ul_clean"] - c1["abmag"]["F115W"]
    assert abs(c_277_444 - c1["F277W_m_F444W"]) < 0.01
    assert abs(c_356_444 - c1["F356W_m_F444W"]) < 0.01
    assert abs(c_090_115_min - c1["F090W_m_F115W_min"]) < 0.01
    beta1 = fit_beta_uv(("F115W", "F150W", "F200W"), c1["photometry_njy"], c1["photometry_err_njy"])
    assert abs(beta1 - c1["beta_uv_115_200"]) < 0.08, f"Comp 1 beta_UV mismatch: {beta1:.2f}"
    print(
        f"  [PASS] Comp 1 Red Core: F444W={c1['abmag']['F444W']:.2f}, "
        f"F356W-F444W=+{c_356_444:.2f}, F277W-F444W=+{c_277_444:.2f}, "
        f"F090W>{ul_c1:.2f} (3sig), beta_UV={beta1:+.2f}"
    )

    # 2. Comp 2 blue UV companion photometry, F090W dropout, and astrometric separation/PA
    for b in ("F115W", "F150W", "F200W"):
        m_calc = abmag_from_njy(c2["photometry_njy_sw"][b])
        assert abs(m_calc - c2["abmag_sw"][b]) < 0.015, f"Comp 2 {b} AB mismatch: {m_calc:.3f}"
    ul_c2 = abmag_from_njy(3.0 * c2["photometry_err_njy_sw"]["F090W"])
    assert abs(ul_c2 - c2["F090W_3sig_ul_clean"]) < 0.03
    assert c2["photometry_njy_sw"]["F090W"] < 0.0
    beta2 = fit_beta_uv(("F115W", "F150W", "F200W"), c2["photometry_njy_sw"], c2["photometry_err_njy_sw"])
    assert abs(beta2 - c2["beta_uv_115_200"]) < 0.08, f"Comp 2 beta_UV mismatch: {beta2:.2f}"

    dra = (c2["ra_deg"] - c1["ra_deg"]) * math.cos(math.radians(c1["dec_deg"])) * 3600.0
    ddec = (c2["dec_deg"] - c1["dec_deg"]) * 3600.0
    sep = math.hypot(dra, ddec)
    pa = (math.degrees(math.atan2(dra, ddec)) + 360.0) % 360.0
    assert abs(sep - c2["sep_arcsec"]) < 0.004, f"Separation mismatch: {sep:.4f}"
    assert abs(pa - c2["pa_deg"]) < 0.6, f"PA mismatch: {pa:.2f}"
    print(
        f"  [PASS] Comp 2 Blue Knot: sep={sep:.4f} arcsec, PA={pa:.1f} deg, "
        f"F115W={c2['abmag_sw']['F115W']:.2f}, F090W>{ul_c2:.2f} (3sig), beta_UV={beta2:+.2f}"
    )

    # 3. Empirical field-PSF comparison
    for b, row in psf.items():
        ratio_calc = row["target_fwhm_arcsec"] / row["field_psf_fwhm_arcsec"]
        assert abs(ratio_calc - row["ratio"]) < 0.002, f"PSF ratio mismatch in {b}"
    assert psf["F444W"]["ratio"] <= 1.05 and psf["F356W"]["ratio"] <= 1.05
    print(f"  [PASS] Clean Field-PSF: F444W ratio={psf['F444W']['ratio']:.3f}, F356W ratio={psf['F356W']['ratio']:.3f}")

    # 4. Stage-2 4-dither verification & Dither #4 core-NaN dip check
    exps = dith["F444W"]["exposures"]
    assert len(exps) == 4
    unique_pos = {(round(e["x_det"], 1), round(e["y_det"], 1)) for e in exps}
    assert len(unique_pos) == 4
    mags_1to3 = [e["ab_mag_r020"] for e in exps[:3]]
    std_1to3 = statistics.stdev(mags_1to3)
    assert abs(std_1to3 - dith["F444W"]["clean_dithers_std"]) < 0.003
    med_356 = statistics.median(dith["F356W"]["dither_mags_r020"])
    assert abs(med_356 - dith["F356W"]["mag_median"]) < 0.002, f"F356W median mismatch: {med_356:.3f}"
    dip_d4 = exps[3]["ab_mag_r020"] - statistics.mean(mags_1to3)
    assert 0.11 <= dip_d4 <= 0.16, f"Unexpected Dither #4 dip: {dip_d4:.3f}"
    print(
        f"  [PASS] Stage-2 F444W Dithers: 4/4 unique positions, Dithers #1-3 std={std_1to3:.3f} mag, "
        f"Dither #4 NaN-core dip=+{dip_d4:.3f} mag, astro_rms={dith['F444W']['astro_rms_mas']} mas"
    )

    # 5. Card & WebP asset parity check
    if CARD_PATH.is_file():
        card_txt = CARD_PATH.read_text(encoding="utf-8")
        assert f"ra_deg: {c1['ra_deg']}" in card_txt
        assert f"dec_deg: {c1['dec_deg']}" in card_txt
        assert f"epoch_mjd: {s['epoch_mjd']}" in card_txt
        for b in ("F115W", "F150W", "F200W", "F277W", "F356W", "F444W"):
            pat = f"[{LAM_UM[b]}, {c1['abmag'][b]}]"
            assert pat in card_txt, f"Missing Comp 1 SED point {pat} in card"
        for b in ("F115W", "F150W", "F200W"):
            pat = f"[{LAM_UM[b]}, {c2['abmag_sw'][b]}]"
            assert pat in card_txt, f"Missing Comp 2 SED point {pat} in card"
        for asset_rel in s["assets"]:
            ap = REPO_ROOT / asset_rel
            assert ap.is_file(), f"Missing asset {asset_rel}"
            sz = ap.stat().st_size
            assert sz <= 153600, f"Asset {asset_rel} exceeds 150 KB ({sz} bytes)"
        print(f"  [PASS] Card parity and {len(s['assets'])} WebP assets (<=150 KB each) verified")

    print("ALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
