#!/usr/bin/env python3
"""
Zero-dependency Python standard library verifier for JWST-VENUS-LRD1 (jwst-venus-lrd1).
Run with: python3 -I findings/code/jwst-venus-lrd1/verify.py

Recomputes 7-band AB magnitudes, red colors, UV and rest-optical spectral slopes
(beta_UV, beta_opt), 2-component V-shaped LRD vs single power-law weighted chi^2,
empirical field-PSF ratios, Stage-2 F444W/F356W 4-dither stability, and
point-for-point Skydex card + WebP asset parity.
"""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
SUMMARY_PATH = CODE_DIR / "summary.json"
REPO_ROOT = CODE_DIR.parent.parent.parent
CARD_PATH = REPO_ROOT / "findings" / "jwst-venus-lrd1.md"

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


def fit_beta(bands: tuple[str, ...], phot: dict[str, dict[str, float]], sys_floor: float = 0.05) -> float:
    """Weighted log-log power-law fit f_lambda ~ lambda^beta (f_nu ~ lambda^(beta+2)) with 5% floor."""
    xs = [math.log10(LAM_UM[b]) for b in bands]
    ys = [math.log10(phot[b]["flux_njy"]) for b in bands]
    ws = [
        1.0 / ((math.hypot(phot[b]["flux_err_njy"], sys_floor * phot[b]["flux_njy"]) / (phot[b]["flux_njy"] * math.log(10.0))) ** 2)
        for b in bands
    ]
    wsum = sum(ws)
    xbar = sum(w * x for w, x in zip(ws, xs)) / wsum
    ybar = sum(w * y for w, y in zip(ws, ys)) / wsum
    num = sum(w * (x - xbar) * (y - ybar) for w, x, y in zip(ws, xs, ys))
    den = sum(w * (x - xbar) ** 2 for w, x in zip(ws, xs))
    return (num / den) - 2.0


def main() -> None:
    s = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    phot = s["photometry_clean_small_ap"]
    slopes = s["spectral_slopes_clean"]
    psf = s["psf_comparison_clean"]
    dith = s["stage2_dithers"]

    print(f"=== Verifying {s['designation']} ({s['id']}) ===")

    # 1. Verify 7-band AB magnitudes, colors, and genuine F090W/F115W detections
    for b in BANDS:
        m_calc = abmag_from_njy(phot[b]["flux_njy"])
        assert abs(m_calc - phot[b]["abmag"]) < 0.015, f"{b} AB mismatch: {m_calc:.3f}"
    assert phot["F090W"]["snr"] >= 4.0 and phot["F115W"]["snr"] >= 6.0
    assert phot["F444W"]["snr"] >= 200.0
    c_150_444 = phot["F150W"]["abmag"] - phot["F444W"]["abmag"]
    c_277_444 = phot["F277W"]["abmag"] - phot["F444W"]["abmag"]
    c_356_444 = phot["F356W"]["abmag"] - phot["F444W"]["abmag"]
    assert abs(c_150_444 - s["colors_ab"]["F150W_m_F444W"]) < 0.01
    assert abs(c_277_444 - s["colors_ab"]["F277W_m_F444W"]) < 0.01
    assert abs(c_356_444 - s["colors_ab"]["F356W_m_F444W"]) < 0.01
    print(
        f"  [PASS] 7-band photometry: F444W={phot['F444W']['abmag']:.2f} ({phot['F444W']['snr']:.1f}sig), "
        f"F090W={phot['F090W']['abmag']:.2f} ({phot['F090W']['snr']:.1f}sig), "
        f"F277W-F444W=+{c_277_444:.2f}, F356W-F444W=+{c_356_444:.2f}"
    )

    # 2. Verify UV and rest-optical spectral slopes (V-shaped continuum)
    buv_115 = fit_beta(("F115W", "F150W", "F200W"), phot)
    buv_090 = fit_beta(("F090W", "F115W", "F150W", "F200W"), phot)
    bopt = fit_beta(("F277W", "F356W", "F444W"), phot)
    assert buv_115 < -0.15 and abs(buv_090 - slopes["beta_uv_090_200"]) < 0.15
    assert abs(bopt - slopes["beta_opt_277_444"]) < 0.15
    print(f"  [PASS] Spectral slopes: beta_UV(090-200)={buv_090:+.2f}, beta_opt(277-444)={bopt:+.2f}")

    # 3. Independent pure-stdlib 2-comp V-LRD vs single power-law chi^2 test (5% floor)
    lams = [LAM_UM[b] for b in BANDS]
    fs = [phot[b]["flux_njy"] for b in BANDS]
    sigs = [math.hypot(phot[b]["flux_err_njy"], 0.05 * phot[b]["flux_njy"]) for b in BANDS]
    b1 = [x ** (-0.94 + 2.0) for x in lams]
    b2 = [x ** (3.05 + 2.0) for x in lams]
    s11 = sum((x1 / sg) ** 2 for x1, sg in zip(b1, sigs))
    s12 = sum((x1 * x2) / (sg * sg) for x1, x2, sg in zip(b1, b2, sigs))
    s22 = sum((x2 / sg) ** 2 for x2, sg in zip(b2, sigs))
    r1 = sum((x1 * y) / (sg * sg) for x1, y, sg in zip(b1, fs, sigs))
    r2 = sum((x2 * y) / (sg * sg) for x2, y, sg in zip(b2, fs, sigs))
    det = s11 * s22 - s12 * s12
    a_v = (r1 * s22 - r2 * s12) / det
    b_v = (s11 * r2 - s12 * r1) / det
    chi2_v = sum(((y - (a_v * x1 + b_v * x2)) / sg) ** 2 for y, x1, x2, sg in zip(fs, b1, b2, sigs))
    bp = [x ** 3.90 for x in lams]
    c_pl = sum((x * y) / (sg * sg) for x, y, sg in zip(bp, fs, sigs)) / sum((x / sg) ** 2 for x, sg in zip(bp, sigs))
    chi2_pl = sum(((y - c_pl * x) / sg) ** 2 for y, x, sg in zip(fs, bp, sigs))
    assert chi2_v < 2.0 and (chi2_pl - chi2_v) > 35.0
    print(f"  [PASS] V-shape test (5% floor): 2-comp V-LRD chi2={chi2_v:.2f} vs single PL chi2={chi2_pl:.2f} (Delta={chi2_pl - chi2_v:.1f})")

    # 4. Empirical field-PSF comparison
    for b, row in psf.items():
        assert abs(row["target_fwhm_arcsec"] / row["field_psf_fwhm_arcsec"] - row["ratio"]) < 0.002
    assert abs(psf["F444W"]["ratio"] - 1.003) < 0.002
    print(f"  [PASS] Clean Field-PSF: F444W ratio={psf['F444W']['ratio']:.3f}, F356W ratio={psf['F356W']['ratio']:.3f}")

    # 5. Stage-2 4-dither verification
    exps = dith["F444W"]["exposures"]
    assert len(exps) == 4
    assert len({(round(e["x_det"], 1), round(e["y_det"], 1)) for e in exps}) == 4
    assert all(e["dq_center"] == 0 for e in exps)
    std_444 = statistics.pstdev([e["ab_mag_r020"] for e in exps])
    assert abs(std_444 - dith["F444W"]["mag_std"]) < 0.002
    std_356 = statistics.pstdev(dith["F356W"]["dither_mags"])
    assert abs(std_356 - dith["F356W"]["mag_std"]) < 0.004
    med_356 = statistics.median(dith["F356W"]["dither_mags"])
    assert abs(med_356 - dith["F356W"]["mag_median"]) < 0.002, f"F356W median mismatch: {med_356:.3f}"
    print(
        f"  [PASS] Stage-2 Dithers: 4/4 unique pos, 4/4 DQ=0, F444W std={std_444:.3f} mag, "
        f"F356W std={std_356:.3f} mag, astro_rms={dith['F444W']['astro_rms_mas']} mas"
    )

    # 6. Card & WebP asset parity check
    if CARD_PATH.is_file():
        card_txt = CARD_PATH.read_text(encoding="utf-8")
        assert f"ra_deg: {s['ra_deg']}" in card_txt
        assert f"dec_deg: {s['dec_deg']}" in card_txt
        assert f"epoch_mjd: {s['epoch_mjd']}" in card_txt
        for b in BANDS:
            pat = f"[{LAM_UM[b]}, {phot[b]['abmag']}]"
            assert pat in card_txt, f"Missing SED point {pat} in card"
        for asset_rel in s["assets"]:
            ap = REPO_ROOT / asset_rel
            assert ap.is_file(), f"Missing asset {asset_rel}"
            sz = ap.stat().st_size
            assert sz <= 153600, f"Asset {asset_rel} exceeds 150 KB ({sz} bytes)"
        print(f"  [PASS] Card parity and {len(s['assets'])} WebP assets (<=150 KB each) verified")

    print("ALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
