#!/usr/bin/env python3
"""
Reproduce & verify the three Roman PID 1089 transient/variable candidates:
  1. Roman SN J034145.20-472204.8 (APP_02, flagship supernova candidate)
  2. Roman TR J034230.18-472551.4 (RISE_11, rising NIR extragalactic transient candidate)
  3. Roman VAR J034207.29-471209.5 (PT_11, fading luminous massive variable candidate in NGC 1433)

Usage:
  # Verify blackbody fit, L3-vs-L4 calibration cross-check, split-half flux consistency,
  # and 2.74 h astrometric motion limit directly from the bundled derived tables:
  python3 findings/code/roman-j034145-472204-sn/reproduce_verify.py

  # Re-stream public Roman PID 1089 L3 skycell coadds and raw L2 calibrated frames
  # anonymously from s3://stpubdata/roman/public/1089/ (requires asdf, gwcs, numpy):
  python3 findings/code/roman-j034145-472204-sn/reproduce_verify.py --fetch-s3
"""
from __future__ import annotations

import argparse
import csv
import math
import pathlib
import tempfile
import urllib.request
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
S3_BASE = "https://stpubdata.s3.amazonaws.com"

# Roman L3 skycell pixel scale is 0.055"/px (2x oversampled from WFI native 0.11"/px):
#   Omega_pix = (0.055 / 206264.806247)^2 = 7.1095e-14 sr
#   1 MJy/sr = 1e15 nJy/sr  =>  71.101 nJy per (MJy/sr) per L3 pixel.
MJYSR_TO_NJY_L3 = (0.055 / 206264.806247) ** 2 * 1e15

# Empirical E2/E1b bright-star throughput ratio correcting Commissioning ice buildup between
# 2026-11-05 (v03033) and 2026-11-16/17 (v05033):
ICE_E2_E1B = {
    "f062": 0.9006,
    "f087": 1.0166,
    "f106": 1.0140,
    "f129": 1.0212,
    "f158": 1.0173,
    "f184": 1.0050,
    "f213": 1.0120,
}

# Public Roman PID 1089 L3 skycell keys for flagship Roman SN J034145.20-472204.8 (056m46x58y28)
SN_L3_KEYS = [
    ("F062", "f062", 0.620, "roman/public/1089/L3/r01089_p_v03033001005001_056m46x58y28_f062_coadd.asdf",
                            "roman/public/1089/L3/r01089_p_v05033001005001_056m46x58y28_f062_coadd.asdf"),
    ("F087", "f087", 0.869, "roman/public/1089/L3/r01089_p_v03033001003001_056m46x58y28_f087_coadd.asdf",
                            "roman/public/1089/L3/r01089_p_v05033001003001_056m46x58y28_f087_coadd.asdf"),
    ("F106", "f106", 1.060, "roman/public/1089/L3/r01089_p_v03033001006001_056m46x58y28_f106_coadd.asdf",
                            "roman/public/1089/L3/r01089_p_v05033001006001_056m46x58y28_f106_coadd.asdf"),
    ("F129", "f129", 1.293, "roman/public/1089/L3/r01089_p_v03033001007001_056m46x58y28_f129_coadd.asdf",
                            "roman/public/1089/L3/r01089_p_v05033001007001_056m46x58y28_f129_coadd.asdf"),
    ("F158", "f158", 1.577, "roman/public/1089/L3/r01089_p_v03033001001001_056m46x58y28_f158_coadd.asdf",
                            "roman/public/1089/L3/r01089_p_v05033001001001_056m46x58y28_f158_coadd.asdf"),
    ("F184", "f184", 1.842, "roman/public/1089/L3/r01089_p_v03033001002001_056m46x58y28_f184_coadd.asdf",
                            "roman/public/1089/L3/r01089_p_v05033001002001_056m46x58y28_f184_coadd.asdf"),
    ("F213", "f213", 2.125, "roman/public/1089/L3/r01089_p_v03033001004001_056m46x58y28_f213_coadd.asdf",
                            "roman/public/1089/L3/r01089_p_v05033001004001_056m46x58y28_f213_coadd.asdf"),
]

SN_L2_KEYS = [
    ("E1_Nov05", "roman/public/1089/L2/r0108903033001006001_0001_wfi11_f106_cal.asdf"),
    ("E2_Nov17_d1", "roman/public/1089/L2/r0108905033001006001_0001_wfi11_f106_cal.asdf"),
    ("E2_Nov17_d2", "roman/public/1089/L2/r0108905033001006001_0006_wfi11_f106_cal.asdf"),
    ("E2_Nov17_d3", "roman/public/1089/L2/r0108905033001006001_0011_wfi11_f106_cal.asdf"),
]


def bb_fnu(lam_um: np.ndarray, scale: float, temp_k: float) -> np.ndarray:
    x = 14387.76877 / (lam_um * temp_k)
    return scale / (lam_um ** 3 * np.expm1(x))


def verify_local_tables() -> None:
    with open(HERE / "seven_band_photometry.csv", newline="", encoding="utf-8") as f:
        sed = list(csv.DictReader(f))
    with open(HERE / "j034145_exposures.csv", newline="", encoding="utf-8") as f:
        exps = list(csv.DictReader(f))

    print(f"L3 pixel solid-angle factor (0.055\"/px): {MJYSR_TO_NJY_L3:.3f} nJy/(MJy/sr)")
    print("\n=== 1. Calibrated 7-Band L3 Difference Photometry Summary ===")
    for name in [
        "Roman SN J034145.20-472204.8",
        "Roman TR J034230.18-472551.4",
        "Roman VAR J034207.29-471209.5",
    ]:
        rows = [r for r in sed if r["designation"] == name]
        print(f"\n{name} (skycell {rows[0]['skycell']}):")
        for r in rows:
            print(
                f"  {r['filter']} ({r['pivot_um']} um): "
                f"E1={float(r['m1_ab']):5.2f} -> E2={float(r['m2_ab']):5.2f} AB | "
                f"diff={float(r['df_njy']):+6.1f} +/- {float(r['df_err_njy']):4.1f} nJy "
                f"(SNR={float(r['snr_diff']):+5.1f}, dmag={float(r['dmag']):+.2f})"
            )

    # Observed-frame blackbody profile fit on Roman SN J034145 difference SED
    sn_rows = [r for r in sed if r["designation"] == "Roman SN J034145.20-472204.8"]
    lam = np.array([float(r["pivot_um"]) for r in sn_rows])
    y = np.array([float(r["df_njy"]) for r in sn_rows])
    ye = np.array([float(r["df_err_njy"]) for r in sn_rows])
    temps = np.linspace(3000.0, 20000.0, 1701)
    chi2s = np.empty_like(temps)
    for i, temp in enumerate(temps):
        b = bb_fnu(lam, 1.0, float(temp))
        scale = float(np.sum(y * b / ye ** 2) / np.sum(b ** 2 / ye ** 2))
        chi2s[i] = float(np.sum(((y - scale * b) / ye) ** 2))
    j = int(np.argmin(chi2s))
    t_best = float(temps[j])
    cmin = float(chi2s[j])
    dof = len(lam) - 2
    in_scaled = temps[chi2s <= cmin + cmin / dof]
    t_sig = 0.5 * float(in_scaled[-1] - in_scaled[0])
    print("\n=== 2. Observed-Frame Blackbody Fit (Roman SN J034145 Difference Flux) ===")
    print(f"  T_obs = {t_best:.0f} +/- {t_sig:.0f} K (chi2 = {cmin:.2f} / dof = {dof}, scaled 1-sigma)")

    # Cross-check L3 fluxes against STScI L4 aper02_flux, split-half, and astrometric motion
    clean = [r for r in exps if int(r["clean"]) == 1]
    sn_by_f = {r["filter"]: float(r["f2_njy"]) for r in sn_rows}
    print(f"\n=== 3. STScI L4 Single-Exposure Verification (N={len(clean)} clean exposures) ===")
    for fl in ["F062", "F087", "F106", "F129", "F158"]:
        vals = np.array([float(r["aper02_flux_njy"]) for r in clean if r["filter"] == fl])
        med = float(np.median(vals))
        sem = float(np.std(vals, ddof=1) / math.sqrt(len(vals)))
        print(f"  {fl}: N={len(vals):2d} L4 aper02 med={med:5.1f} +/- {sem:4.1f} nJy | L3 r=0.192\"={sn_by_f[fl]:5.1f} nJy")

    print("\n=== 4. Split-Half Flux Consistency (Even vs Odd Exposures) ===")
    for fl in ["F106", "F129", "F158"]:
        ev = np.array([float(r["aper02_flux_njy"]) for r in clean if r["filter"] == fl and int(r["exp"]) % 2 == 0])
        od = np.array([float(r["aper02_flux_njy"]) for r in clean if r["filter"] == fl and int(r["exp"]) % 2 == 1])
        print(
            f"  {fl}: even N={len(ev)} med={np.median(ev):.1f} nJy | "
            f"odd N={len(od)} med={np.median(od):.1f} nJy"
        )

    t_arr = np.array([float(r["mjd_approx"]) for r in clean])
    t_hr = (t_arr - t_arr.min()) * 24.0
    ra_arr = np.array([float(r["ra"]) for r in clean])
    dec_arr = np.array([float(r["dec"]) for r in clean])
    ra0, dec0 = float(np.median(ra_arr)), float(np.median(dec_arr))
    dra = (ra_arr - ra0) * math.cos(math.radians(dec0)) * 3600.0
    ddec = (dec_arr - dec0) * 3600.0
    p_ra, cov_ra = np.polyfit(t_hr, dra, 1, cov=True)
    p_dec, cov_dec = np.polyfit(t_hr, ddec, 1, cov=True)
    v_ra, e_ra = float(p_ra[0]), math.sqrt(float(cov_ra[0, 0]))
    v_dec, e_dec = float(p_dec[0]), math.sqrt(float(cov_dec[0, 0]))
    lim_2sig = math.hypot(v_ra, v_dec) + 2.0 * math.hypot(e_ra, e_dec)
    print("\n=== 5. Stationary Astrometric Motion Check (2.74 h baseline) ===")
    print(f"  Median ICRS: RA={ra0:.6f}, Dec={dec0:.6f} (RMS={np.std(dra)*1000:.1f} x {np.std(ddec)*1000:.1f} mas)")
    print(f"  dRA/dt={v_ra:+.4f}+/-{e_ra:.4f}\"/h, dDec/dt={v_dec:+.4f}+/-{e_dec:.4f}\"/h -> 2-sigma limit < {lim_2sig:.4f}\"/h")


def fetch_and_remeasure_s3() -> None:
    import asdf  # optional dependency for live S3 re-measurement

    ra, dec = 55.438349, -47.368011
    half = 35
    yy, xx = np.mgrid[-half:half + 1, -half:half + 1]
    rr = np.hypot(xx, yy)
    ap = rr <= 3.5
    sky = (rr >= 12.0) & (rr <= 22.0)

    print("\n=== Streaming Roman PID 1089 L3 Coadds from Public STScI S3 ===")
    with tempfile.TemporaryDirectory() as tmp:
        for fl_u, fl_l, _lam, k1, k2 in SN_L3_KEYS:
            p1 = pathlib.Path(tmp) / f"{fl_l}_e1.asdf"
            p2 = pathlib.Path(tmp) / f"{fl_l}_e2.asdf"
            urllib.request.urlretrieve(f"{S3_BASE}/{k1}", p1)
            urllib.request.urlretrieve(f"{S3_BASE}/{k2}", p2)
            with asdf.open(p1, memmap=False) as af1, asdf.open(p2, memmap=False) as af2:
                w1, w2 = af1["roman"]["meta"]["wcs"], af2["roman"]["meta"]["wcs"]
                x1, y1 = w1.world_to_pixel_values(ra, dec)
                x2, y2 = w2.world_to_pixel_values(ra, dec)
                ix1, iy1 = int(round(float(x1))), int(round(float(y1)))
                ix2, iy2 = int(round(float(x2))), int(round(float(y2)))
                d1 = np.array(af1["roman"]["data"][iy1 - half:iy1 + half + 1, ix1 - half:ix1 + half + 1], dtype=np.float32)
                d2 = np.array(af2["roman"]["data"][iy2 - half:iy2 + half + 1, ix2 - half:ix2 + half + 1], dtype=np.float32)
            s1 = d1 - np.nanmedian(d1[sky])
            s2 = (d2 - np.nanmedian(d2[sky])) / ICE_E2_E1B[fl_l]
            diff = s2 - s1
            f1 = float(np.nansum(s1[ap])) * MJYSR_TO_NJY_L3
            f2 = float(np.nansum(s2[ap])) * MJYSR_TO_NJY_L3
            df = f2 - f1
            mad = 1.4826 * float(np.nanmedian(np.abs(diff[sky] - np.nanmedian(diff[sky])))) * MJYSR_TO_NJY_L3
            err = mad * math.sqrt(int(ap.sum()))
            print(f"  {fl_u}: E1={f1:5.1f} nJy -> E2={f2:5.1f} nJy | diff={df:+6.1f} +/- {err:4.1f} nJy (SNR={df/err:+5.1f})")

        print("\n=== Streaming Raw L2 F106 Exposures (DQ Bitmask Proof) ===")
        yy2, xx2 = np.mgrid[-15:16, -15:16]
        rr2 = np.hypot(xx2, yy2)
        for tag, key in SN_L2_KEYS:
            pl2 = pathlib.Path(tmp) / f"{tag}.asdf"
            urllib.request.urlretrieve(f"{S3_BASE}/{key}", pl2)
            with asdf.open(pl2, memmap=False) as af:
                wcs = af["roman"]["meta"]["wcs"]
                x, y = wcs.world_to_pixel_values(ra, dec)
                ix, iy = int(round(float(x))), int(round(float(y)))
                sub = np.array(af["roman"]["data"][iy - 15:iy + 16, ix - 15:ix + 16], dtype=np.float32)
                dq = np.array(af["roman"]["dq"][iy - 15:iy + 16, ix - 15:ix + 16], dtype=np.uint32)
                dq3 = int(np.bitwise_or.reduce(dq[14:17, 14:17].ravel()))
                bg = float(np.nanmedian(sub[(rr2 >= 9) & (rr2 <= 14)]))
                mad = 1.4826 * float(np.nanmedian(np.abs(sub[(rr2 >= 9) & (rr2 <= 14)] - bg)))
                apf = float(np.nansum((sub - bg)[rr2 <= 3.0]))
                snr = apf / (mad * math.sqrt(int((rr2 <= 3.0).sum())) + 1e-12)
                print(f"  {tag:11s}: det=({float(x):7.2f},{float(y):7.2f}) | 3x3_DQ_OR={dq3} | SNR={snr:+5.1f}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify Roman PID 1089 transient/variable candidates.")
    ap.add_argument("--fetch-s3", action="store_true", help="Stream public Roman L3/L2 ASDF files from STScI S3.")
    args = ap.parse_args()
    verify_local_tables()
    if args.fetch_s3:
        fetch_and_remeasure_s3()


if __name__ == "__main__":
    main()
