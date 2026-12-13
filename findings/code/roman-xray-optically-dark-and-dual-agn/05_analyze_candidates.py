#!/usr/bin/env python3
"""Analyze all 122 unblinded extragalactic X-ray sources against 442 displaced-sky
null controls and 171 star PSF controls:
  - Channel 2: Optically dark / heavily obscured hard X-ray AGN with calibrated P_chance
  - Channel 1: True two-peaked sub-arcsecond dual-nucleus X-ray AGN (saddle/valley test)
  - Blind positive controls & astrometric offset calibration
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import csv
import json
import math
import pathlib
import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter

WORK = pathlib.Path("work")
CUTOUT_DIR = WORK / "cutouts"
PIX_SCALE = 0.055


def fval(v, default=None):
    try:
        if v is None or v == "":
            return default
        return float(v)
    except Exception:
        return default


def check_dual_peaks_in_cutout(npz_path: pathlib.Path) -> dict:
    """Strict two-peak + saddle/valley test on saved 101x101 multi-band cutouts.
    Distinguishes true resolved dual nuclei (2 distinct maxima with a valley dip)
    from smooth single extended galaxies.
    """
    z = np.load(npz_path, allow_pickle=True)
    meta = json.loads(str(z["meta"]))
    bands = [k.replace("data_", "") for k in z.files if k.startswith("data_")]
    band_res = {}
    for b in bands:
        img = z[f"data_{b}"].astype(np.float64)
        h, w = img.shape
        cy, cx = h // 2, w // 2
        # local bg from outer border
        border = np.concatenate([img[:12, :].ravel(), img[-12:, :].ravel(), img[:, :12].ravel(), img[:, -12:].ravel()])
        border = border[np.isfinite(border)]
        bg = float(np.median(border)) if border.size else 0.0
        mad = float(np.median(np.abs(border - bg))) * 1.4826 if border.size else 1e-3
        mad = max(mad, 1e-5)

        sm = gaussian_filter(np.nan_to_num(img - bg, nan=0.0), 0.8)
        mx = maximum_filter(sm, size=5)
        yy, xx = np.mgrid[0:h, 0:w]
        dist_c = np.hypot(xx - cx, yy - cy)

        # Find all local maxima within 2.0" (36 px) of center with peak SNR > 8
        pks = np.argwhere((sm == mx) & (dist_c <= 36.0) & (sm > 8.0 * mad))
        if len(pks) < 2:
            band_res[b] = {"dual": False, "n_peaks": len(pks)}
            continue
        # Sort peaks by flux
        pk_list = sorted([(float(sm[y, x]), int(x), int(y)) for y, x in pks], reverse=True)
        # Primary peak should be near center (<= 8 px = 0.44")
        p1 = None
        for val, x, y in pk_list:
            if math.hypot(x - cx, y - cy) <= 8.0:
                p1 = (val, x, y)
                break
        if p1 is None:
            band_res[b] = {"dual": False, "n_peaks": len(pks)}
            continue

        # Look for secondary peak separated by 0.25" .. 2.0" (4.5 .. 36 px) with valley dip
        best_pair = None
        for val2, x2, y2 in pk_list:
            if (x2, y2) == (p1[1], p1[2]):
                continue
            sep_px = math.hypot(x2 - p1[1], y2 - p1[2])
            sep_as = sep_px * PIX_SCALE
            if not (0.25 <= sep_as <= 2.0):
                continue
            frat = val2 / p1[0]
            if frat < 0.08:
                continue
            # Sample intensity along line segment between p1 and p2 (excluding endpoints)
            n_pts = max(10, int(sep_px * 3))
            ts = np.linspace(0.15, 0.85, n_pts)
            xs = p1[1] + ts * (x2 - p1[1])
            ys = p1[2] + ts * (y2 - p1[2])
            line_vals = [float(sm[int(round(y)), int(round(x))]) for x, y in zip(xs, ys)]
            saddle = min(line_vals)
            valley_ratio = saddle / min(p1[0], val2)
            if valley_ratio < 0.85:
                pa = (math.degrees(math.atan2(x2 - p1[1], y2 - p1[2])) + 360.0) % 360.0
                cand = {
                    "dual": True,
                    "sep_as": round(sep_as, 3),
                    "pa_deg": round(pa, 1),
                    "peak_ratio": round(frat, 3),
                    "valley_ratio": round(valley_ratio, 3),
                    "p1_snr": round(p1[0] / mad, 1),
                    "p2_snr": round(val2 / mad, 1),
                }
                if best_pair is None or cand["p2_snr"] > best_pair["p2_snr"]:
                    best_pair = cand
        band_res[b] = best_pair if best_pair else {"dual": False, "n_peaks": len(pks)}

    # Check multi-band consistency (>=2 bands show dual with |dsep|<=0.12" and |dPA|<=20 deg)
    dual_bands = [b for b, r in band_res.items() if r.get("dual")]
    consistent = False
    if len(dual_bands) >= 2:
        for i in range(len(dual_bands)):
            for j in range(i + 1, len(dual_bands)):
                r1, r2 = band_res[dual_bands[i]], band_res[dual_bands[j]]
                dsep = abs(r1["sep_as"] - r2["sep_as"])
                dpa = abs(((r1["pa_deg"] - r2["pa_deg"] + 180.0) % 360.0) - 180.0)
                if dsep <= 0.12 and dpa <= 20.0:
                    consistent = True
    return {"meta": meta, "bands": band_res, "dual_bands": dual_bands, "consistent": consistent, "npz": str(npz_path)}


def main():
    real = list(csv.DictReader(open(WORK / "unblind_real.csv")))
    null = list(csv.DictReader(open(WORK / "unblind_null4x.csv")))
    stars = list(csv.DictReader(open(WORK / "star_psf_controls.csv")))

    print(f"=== DATASET SUMMARY ===")
    print(f"Real unblinded extragalactic X-ray sources: {len(real)}")
    print(f"4x Displaced-sky null controls:             {len(null)}")
    print(f"Held-out single-star PSF controls:          {len(stars)}")

    # 1. Astrometric lock summary (REAL vs NULL4x)
    real_det = [r for r in real if fval(r["red_snr"], 0) >= 10.0]
    null_det = [r for r in null if fval(r["red_snr"], 0) >= 10.0]
    real_sub1 = [r for r in real_det if fval(r["sep_xray_nir_as"], 99) <= 1.0]
    null_sub1 = [r for r in null_det if fval(r["sep_xray_nir_as"], 99) <= 1.0]
    real_csc_sub05 = [r for r in real_det if r["mission"] == "csc" and fval(r["sep_xray_nir_as"], 99) <= 0.5]
    null_csc_sub05 = [r for r in null_det if r["mission"] == "csc" and fval(r["sep_xray_nir_as"], 99) <= 0.5]
    print(f"\n=== ASTROMETRIC LOCK (REAL vs 4x DISPLACED NULL) ===")
    print(f"NIR SNR>=10 within search circle: REAL {len(real_det)}/{len(real)} ({100*len(real_det)/len(real):.1f}%) vs NULL {len(null_det)}/{len(null)} ({100*len(null_det)/len(null):.1f}%)")
    print(f"NIR SNR>=10 within <=1.0\":        REAL {len(real_sub1)}/{len(real)} ({100*len(real_sub1)/len(real):.1f}%) vs NULL {len(null_sub1)}/{len(null)} ({100*len(null_sub1)/len(null):.1f}%)")
    n_csc_real = sum(1 for r in real if r["mission"] == "csc")
    n_csc_null = sum(1 for r in null if r["mission"] == "csc")
    print(f"Chandra NIR SNR>=10 within <=0.5\": REAL {len(real_csc_sub05)}/{n_csc_real} ({100*len(real_csc_sub05)/max(1,n_csc_real):.1f}%) vs NULL {len(null_csc_sub05)}/{n_csc_null} ({100*len(null_csc_sub05)/max(1,n_csc_null):.1f}%)")

    # 2. Exact displaced-sky surface density calibration for Channel 2
    # Total area searched across all 442 null circles:
    total_null_area_as2 = 0.0
    for r in null:
        pe = fval(r["pos_err_1sig"], 1.5)
        rs = min(3.5, max(1.8, 2.5 * pe))
        total_null_area_as2 += math.pi * rs * rs
    print(f"\nTotal 4x displaced-sky control area surveyed: {total_null_area_as2:.1f} arcsec^2")

    # Channel 2 candidates: Gaia-dark (n_gaia_2p5==0), NIR SNR>=10, red_mag <= 24.0,
    # color_062_red >= 2.5 (or >= 2.2 if red_band==f158), AND sep <= max(1.5", 2.5*pos_err)
    ch2_cands = []
    for r in real:
        if int(r["n_gaia_2p5"]) != 0:
            continue
        snr = fval(r["red_snr"], 0.0)
        mag = fval(r["red_mag"], 99.0)
        col = fval(r["color_062_red"], -99.0)
        sep = fval(r["sep_xray_nir_as"], 99.0)
        pe = fval(r["pos_err_1sig"], 1.5)
        col_thresh = 2.5 if r["red_band"] in ("f213", "f184") else 2.2
        r_match = max(1.5, 2.5 * pe)
        if snr >= 10.0 and mag <= 24.0 and col >= col_thresh and sep <= r_match:
            # Compute empirical surface density of null sources AT LEAST as bright (mag<=mag+0.25) AND AT LEAST as red (col>=col-0.25)
            n_like = sum(
                1 for nr in null
                if fval(nr["red_snr"], 0.0) >= 10.0
                and fval(nr["red_mag"], 99.0) <= mag + 0.25
                and fval(nr["color_062_red"], -99.0) >= col - 0.25
            )
            # Conservative upper bound if n_like==0 -> use 1.0/area
            sigma_as2 = max(n_like, 1.0) / total_null_area_as2
            r_eff = max(sep, pe, 0.30)  # conservative effective radius
            p_chance = 1.0 - math.exp(-math.pi * r_eff * r_eff * sigma_as2)
            # Also compute X-ray to NIR flux ratio: f_NIR (erg/s/cm2) = nu * F_nu
            # nu(F213)=1.41e14 Hz, nu(F158)=1.90e14 Hz; F_nu(AB) = 3631e-23 * 10^(-0.4*m)
            nu = 1.41e14 if r["red_band"] == "f213" else (1.63e14 if r["red_band"] == "f184" else 1.90e14)
            f_nir = nu * 3631e-23 * (10.0 ** (-0.4 * mag))
            fx = fval(r["flux_cgs"], None)
            log_fx_fnir = round(math.log10(fx / f_nir), 2) if (fx and fx > 0 and f_nir > 0) else None
            r2 = dict(r)
            r2["n_null_like"] = n_like
            r2["p_chance"] = round(p_chance, 5)
            r2["log_fx_fnir"] = log_fx_fnir if log_fx_fnir is not None else ""
            ch2_cands.append(r2)

    ch2_cands.sort(key=lambda x: (x["p_chance"], -fval(x["color_062_red"], 0)))
    ch2_pass = [r for r in ch2_cands if r["p_chance"] < 0.02]
    print(f"\n=== CHANNEL 2: OPTICALLY DARK / OBSCURED X-RAY AGN ===")
    print(f"Candidates meeting color/SNR/match cuts: {len(ch2_cands)} -> passing P_chance < 0.02: {len(ch2_pass)}")
    for r in ch2_cands[:20]:
        print(f"  {r['name']:24s} {r['cell']:18s} {r['mission']:6s} err={r['pos_err_1sig']:>5s} sep={r['sep_xray_nir_as']:>5s}\" "
              f"{r['red_band']}={r['red_mag']:>6s} col={r['color_062_red']:>5s} f062det={r['f062_det']} "
              f"HR={str(r['hr']):>6s} log(fX/fNIR)={str(r['log_fx_fnir']):>5s} P_ch={r['p_chance']:.4f} (n_null={r['n_null_like']})")

    if ch2_cands:
        with open(WORK / "channel2_candidates.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(ch2_cands[0].keys()))
            w.writeheader()
            w.writerows(ch2_cands)

    # 3. Channel 1: Strict two-peak + valley-dip dual-nucleus search on all saved cutouts
    print(f"\n=== CHANNEL 1: STRICT TWO-PEAK + VALLEY-DIP DUAL-NUCLEUS X-RAY AGN ===")
    npz_files = sorted(CUTOUT_DIR.glob("*.npz"))
    print(f"Inspecting {len(npz_files)} saved multi-band cutouts...")
    dual_hits = []
    for p in npz_files:
        res = check_dual_peaks_in_cutout(p)
        if res["consistent"]:
            m = res["meta"]
            sep_x = fval(m["sep_xray_nir_as"], 99.0)
            pe = fval(m["pos_err_1sig"], 1.5)
            if sep_x <= max(1.8, 2.5 * pe):
                dual_hits.append(res)
                b_str = " | ".join(
                    f"{b}:sep={r['sep_as']}\" PA={r['pa_deg']}° rat={r['peak_ratio']} val={r['valley_ratio']}"
                    for b, r in res["bands"].items() if r.get("dual")
                )
                print(f"  DUAL: {m['name']:24s} {m['cell']:18s} {m['mission']:6s} sep_x={sep_x:.2f}\" err={pe:.2f}\" HR={m['hr']} -> {b_str}")

    print(f"Total multi-band consistent two-peak dual-nucleus X-ray AGN candidates: {len(dual_hits)}")
    (WORK / "channel1_dual_candidates.json").write_text(json.dumps(dual_hits, indent=2))


if __name__ == "__main__":
    main()
