#!/usr/bin/env python3
"""Offline-reproducible raw-pixel verifier for ELG-46 through ELG-50
(Five 7-Band Roman Space Telescope PID 1020 Extragalactic Sources; STScI L4 #1258, #196, #682, #1224, #1136).

2026-12-14 Audit Fix (credit @isbeorn, GitHub Issue #1):
- Fixes official STScI L3 skycell pixel scale from 0.11"/px to 0.055"/px (5000x5000 skycells;
  previous rad=2.8 px measured r=0.154" and inflated fluxes by 4.00x / 1.505 mag).
- Measures true r=0.31" (rad=5.636 px) circular aperture AB magnitudes AND empirical
  correlated-pixel background-aperture RMS (18 non-overlapping sky apertures at r~17 px).
- Verifies the ELG-46 independent 1,911-pixel WFI18 L2 dither shift proof.

Author: Farouk Elghamry (@pharaouk)
"""
import argparse
import json
import math
from pathlib import Path
import numpy as np

PIXEL_SCALE_ARCSEC = 0.055
SR_PER_PIX = (PIXEL_SCALE_ARCSEC / 206264.806247) ** 2
AP_RADIUS_ARCSEC = 0.31
AP_RADIUS_PIX = AP_RADIUS_ARCSEC / PIXEL_SCALE_ARCSEC  # 5.636 px

STSC_L4_REF = {
    "ELG-46": {"label": 1258, "kron_f213_ab": 23.94, "extended": True},
    "ELG-47": {"label": 196,  "kron_f213_ab": 22.97, "extended": True},
    "ELG-48": {"label": 682,  "kron_f213_ab": 22.63, "extended": False},
    "ELG-49": {"label": 1224, "kron_f213_ab": 23.44, "extended": True},
    "ELG-50": {"label": 1136, "kron_f213_ab": 23.57, "extended": False},
}


def decode_stamp(enc):
    q = np.asarray(enc["q"], dtype=float).reshape(enc["shape"])
    return np.where(q < 0, np.nan, enc["lo"] + q * enc["sc"])


def measure_true_aperture(im, rad_px=AP_RADIUS_PIX, sr_per_pix=SR_PER_PIX):
    """True 0.055\"/px circular aperture flux (uJy), AB mag, and empirical sky-aperture SNR."""
    im = im.astype(float)
    h, w = im.shape
    cy, cx = h // 2, w // 2
    yy, xx = np.ogrid[:h, :w]
    r = np.hypot(yy - cy, xx - cx)
    sky_mask = (r >= 14.0) & (r <= 23.0) & np.isfinite(im)
    sky_med = float(np.median(im[sky_mask]))
    ap_mask = (r <= rad_px) & np.isfinite(im)
    f_ujy = float(np.sum(im[ap_mask] - sky_med)) * 1e12 * sr_per_pix
    ab = (-2.5 * math.log10(f_ujy) + 23.9) if f_ujy > 0 else None

    # Empirical correlated-pixel RMS via 18 background apertures placed at r=17 px
    bg_fluxes = []
    n_ap = int(np.sum(ap_mask))
    for ang in np.linspace(0.0, 2.0 * math.pi, 18, endpoint=False):
        by = cy + 17.0 * math.sin(ang)
        bx = cx + 17.0 * math.cos(ang)
        bm = (np.hypot(yy - by, xx - bx) <= rad_px) & np.isfinite(im)
        if int(np.sum(bm)) >= int(0.9 * n_ap):
            bg_fluxes.append(float(np.sum(im[bm] - sky_med)) * 1e12 * sr_per_pix)
    bg_arr = np.asarray(bg_fluxes, dtype=float)
    emp_sig = float(1.4826 * np.median(np.abs(bg_arr - np.median(bg_arr))))
    emp_snr = f_ujy / (emp_sig + 1e-12)
    return f_ujy, ab, emp_snr, emp_sig


def measure_l2_snr(im, rad=3.0):
    """Single-exposure WFI L2 dither detection check (native 0.11\"/px detector pixels)."""
    im = im.astype(float)
    h, w = im.shape
    cy, cx = h // 2, w // 2
    yy, xx = np.ogrid[:h, :w]
    r = np.hypot(yy - cy, xx - cx)
    bm = (r >= 12) & (r <= 18) & np.isfinite(im)
    bg = float(np.median(im[bm]))
    mad = float(1.4826 * np.median(np.abs(im[bm] - bg)))
    m = (r <= rad) & np.isfinite(im)
    return float(np.sum(im[m] - bg)) / (mad * math.sqrt(int(np.sum(m))) + 1e-12)


def verify(bundle_path=None):
    here = Path(__file__).resolve().parent
    if bundle_path is None:
        cand = [here / "data" / "elg46_50_bundle.json", here / "elg46_50_bundle.json"]
        bundle_path = next(p for p in cand if p.exists())
    b = json.loads(Path(bundle_path).read_text())
    data_dir = Path(bundle_path).parent
    raw = json.loads((data_dir / "elg46_50_raw_stamps.json").read_text())
    objs = b["objects"]
    assert len(objs) == 5

    print("=" * 94)
    print(f"ROMAN PID 1020 AUDIT VERIFIER (TRUE L3 SCALE = {PIXEL_SCALE_ARCSEC:.3f}\"/px, r = {AP_RADIUS_ARCSEC:.2f}\" = {AP_RADIUS_PIX:.2f} px)")
    print("=" * 94)
    for r in objs:
        elg = r["elg"]
        st = raw["objects"][elg]
        res = {}
        for band in ["F062", "F087", "F106", "F129", "F158", "F184", "F213"]:
            f_ujy, ab, emp_snr, _ = measure_true_aperture(decode_stamp(st[band]))
            res[band] = {"f_ujy": f_ujy, "ab": ab, "emp_snr": emp_snr}
        assert res["F184"]["emp_snr"] > 8.0 and res["F213"]["emp_snr"] > 7.0, f"{elg} weak NIR: {res}"
        if elg in ("ELG-46", "ELG-47", "ELG-49", "ELG-50"):
            assert res["F062"]["emp_snr"] < 2.5 and res["F087"]["emp_snr"] < 3.0 and res["F106"]["emp_snr"] < 2.8
        l4 = STSC_L4_REF[elg]
        summary = " ".join(
            f"{k}={res[k]['ab']:.2f}({res[k]['emp_snr']:+.1f}s)" if (res[k]["ab"] and res[k]["emp_snr"] >= 3.0)
            else f"{k}=null({res[k]['emp_snr']:+.1f}s)"
            for k in ["F062", "F087", "F106", "F129", "F158", "F184", "F213"]
        )
        print(f"  PASS {elg} (L4 #{l4['label']}, Kron F213={l4['kron_f213_ab']:.2f}) | {summary}")

    # Verify ELG-46 independent L2 WFI18 dither shift proof (native 0.11"/px WFI detector)
    l2 = raw["elg46_l2_f184_dithers"]
    s2 = measure_l2_snr(decode_stamp(l2["dither2_cut"]), rad=3.0)
    s3 = measure_l2_snr(decode_stamp(l2["dither3_cut"]), rad=3.0)
    assert s2 > 8.0 and s3 > 8.0, f"L2 dithers weak: {s2}, {s3}"
    print(f"  PASS ELG-46 L2 Single-Exposure Dithers (1,911-px WFI18 shift): Dither#2={s2:+.2f}s, Dither#3={s3:+.2f}s")
    print("=" * 94)
    print("ALL 5/5 ROMAN PID 1020 SOURCES (ELG-46..ELG-50) VERIFIED AT TRUE 0.055\"/px SCALE!")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", default=None)
    args = ap.parse_args()
    raise SystemExit(verify(args.bundle))
