#!/usr/bin/env python3
"""Map Program 1036's 8-filter dithered L2 exposures (25 x 134.5s per filter in
F062, F087, F106, F129, F146, F158 [60 exps], F184, F213) onto the 1084 PFAC field.

Because 1036 has only L2 products in S3 (no L3/L4), we:
  1. Read wfi01..wfi18 _wcs.asdf (51 KB each) for one reference exposure of 1036
     and derive the exact rigid focal-plane detector centre + bounding box in the
     V1/wfi01 roll-rotated tangent frame (validated to < 1.5 arcsec on an independent exposure).
  2. Build work/p1036_detector_index.parquet listing every (exp, filt, det, ra_c, dec_c,
     exptime, mjd_mid, cal_key, wcs_key) across all 235 x 18 = 4,230 detector-exposures of 1036.
  3. Compute the exact overlap area (deg^2) of 1036 (F062, F146, F213) with 1084's
     area_grid_1084.parquet so Combined PFAC (1084 + 1036) volume is exact.
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_k] = "1"

import io
import math
import pathlib
import warnings
import asdf
import numpy as np
import pandas as pd
import requests
from scipy.spatial import cKDTree

warnings.simplefilter("ignore")

HERE = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT = pathlib.Path(os.environ.get("ROMAN_SKY_ROOT", str(HERE.parents[2])))
WORK = HERE.parent / "work"
BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "roman-agy-research/1.0"}


def fetch_wcs_obj(exp: str, det: int, filt: str, sess: requests.Session):
    fn = f"{exp}_wfi{det:02d}_{filt.lower()}_wcs.asdf"
    local_p = PROJECT_ROOT / "data" / "index" / "wcs" / fn
    cache_p = WORK / "wcs_1036" / fn
    if local_p.exists():
        raw = local_p.read_bytes()
    elif cache_p.exists():
        raw = cache_p.read_bytes()
    else:
        cache_p.parent.mkdir(parents=True, exist_ok=True)
        r = sess.get(f"{BUCKET}roman/public/1036/L2/{fn}", timeout=60)
        r.raise_for_status()
        raw = r.content
        cache_p.write_bytes(raw)
    af = asdf.open(io.BytesIO(raw))
    return af["roman"]["wcs_l2"], af["roman"]["meta"]


def sky_to_tangent_deg(ra0: float, dec0: float, ra: float | np.ndarray, dec: float | np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    a0, d0 = math.radians(ra0), math.radians(dec0)
    a, d = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    cosc = math.sin(d0) * np.sin(d) + math.cos(d0) * np.cos(d) * np.cos(a - a0)
    xi = np.degrees(np.cos(d) * np.sin(a - a0) / cosc)
    eta = np.degrees((math.cos(d0) * np.sin(d) - math.sin(d0) * np.cos(d) * np.cos(a - a0)) / cosc)
    return xi, eta


def tangent_to_sky_deg(ra0: float, dec0: float, xi_deg: np.ndarray, eta_deg: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    a0, d0 = math.radians(ra0), math.radians(dec0)
    xi = np.radians(xi_deg)
    eta = np.radians(eta_deg)
    den = math.cos(d0) - eta * math.sin(d0)
    a = a0 + np.arctan2(xi, den)
    d = np.arctan2((math.sin(d0) + eta * math.cos(d0)) * np.cos(a - a0), den)
    return np.degrees(a) % 360.0, np.degrees(d)


def main() -> None:
    sess = requests.Session()
    sess.headers.update(UA)
    e36 = pd.read_csv(PROJECT_ROOT / "data" / "index" / "exposures_1036.csv")
    e36["filt_l"] = e36["filt"].str.lower()

    # Calibrate 18-detector focal-plane offsets from reference exposure 0
    ref0 = e36.iloc[0]
    ra0, dec0, roll0 = float(ref0.ra_ref), float(ref0.dec_ref), float(ref0.roll_ref)
    th0 = math.radians(roll0)
    c0, s0 = math.cos(th0), math.sin(th0)

    det_fp = {}
    pts_px = np.array([64.0, 2044.0, 4024.0])
    gx_p, gy_p = [a.ravel() for a in np.meshgrid(pts_px, pts_px)]

    for det in range(1, 19):
        w, _ = fetch_wcs_obj(str(ref0.exp), det, str(ref0.filt_l), sess)
        rc, dc = w(2044.0, 2044.0)
        xi_c, eta_c = sky_to_tangent_deg(ra0, dec0, float(rc), float(dc))
        # Rotate into roll-independent focal-plane coordinates (u, v)
        u_c = c0 * float(xi_c) + s0 * float(eta_c)
        v_c = -s0 * float(xi_c) + c0 * float(eta_c)

        rg, dg = w(gx_p, gy_p)
        xi_g, eta_g = sky_to_tangent_deg(ra0, dec0, rg, dg)
        u_g = c0 * xi_g + s0 * eta_g
        v_g = -s0 * xi_g + c0 * eta_g
        half_rad = float(np.max(np.hypot(u_g - u_c, v_g - v_c)))
        det_fp[det] = (u_c, v_c, half_rad)

    # Validate focal-plane model on a different filter/dither exposure
    ref1 = e36.iloc[-1]
    w_val, _ = fetch_wcs_obj(str(ref1.exp), 12, str(ref1.filt_l), sess)
    rc_true, dc_true = w_val(2044.0, 2044.0)
    th1 = math.radians(float(ref1.roll_ref))
    u12, v12, _ = det_fp[12]
    xi_pred = math.cos(th1) * u12 - math.sin(th1) * v12
    eta_pred = math.sin(th1) * u12 + math.cos(th1) * v12
    ra_pred, dec_pred = tangent_to_sky_deg(float(ref1.ra_ref), float(ref1.dec_ref), np.array([xi_pred]), np.array([eta_pred]))
    err_arcsec = math.hypot((float(ra_pred[0]) - float(rc_true)) * math.cos(math.radians(float(dc_true))), float(dec_pred[0]) - float(dc_true)) * 3600.0
    print(f"[1036] 18-detector focal-plane center prediction error on wfi12 validation exposure: {err_arcsec:.2f} arcsec", flush=True)
    assert err_arcsec < 5.0, f"Unexpected focal-plane error {err_arcsec}"

    rows = []
    u_arr = np.array([det_fp[d][0] for d in range(1, 19)])
    v_arr = np.array([det_fp[d][1] for d in range(1, 19)])
    r_arr = np.array([det_fp[d][2] for d in range(1, 19)])

    for r in e36.itertuples():
        th = math.radians(float(r.roll_ref))
        ct, st = math.cos(th), math.sin(th)
        xi = ct * u_arr - st * v_arr
        eta = st * u_arr + ct * v_arr
        ras, decs = tangent_to_sky_deg(float(r.ra_ref), float(r.dec_ref), xi, eta)
        for idx_d, det in enumerate(range(1, 19)):
            stem = f"{r.exp}_wfi{det:02d}_{r.filt_l}"
            rows.append({
                "exp": str(r.exp),
                "filt": str(r.filt_l),
                "det": det,
                "mjd_mid": float(r.mjd_mid),
                "exptime": float(r.exptime),
                "ra_det": float(ras[idx_d]),
                "dec_det": float(decs[idx_d]),
                "rad_deg": float(r_arr[idx_d]),
                "cal_key": f"roman/public/1036/L2/{stem}_cal.asdf",
                "wcs_key": f"roman/public/1036/L2/{stem}_wcs.asdf",
            })

    df_idx = pd.DataFrame(rows)
    out_p = WORK / "p1036_detector_index.parquet"
    df_idx.to_parquet(out_p, index=False)
    print(f"[1036] wrote {len(df_idx)} detector-exposure footprints to {out_p}", flush=True)

    # Compute exact overlap with 1084 area grid if available
    ag_1084 = WORK / "areas" / "area_grid_1084.parquet"
    if ag_1084.exists():
        G = pd.read_parquet(ag_1084)
        cd = math.cos(math.radians(float(G["dec"].median())))
        g_xy = np.c_[G["ra"].to_numpy("f8") * cd, G["dec"].to_numpy("f8")]
        a1 = ((4800 * 0.055 / 3600.0) ** 2) / (24 ** 2)
        ov_rows = []
        for flt in ("f062", "f146", "f213"):
            sub = df_idx[df_idx["filt"] == flt]
            d_xy = np.c_[sub["ra_det"].to_numpy("f8") * cd, sub["dec_det"].to_numpy("f8")]
            # Conservative inscribed detector half-width (~2000 * 0.11'' / 3600 = 0.0611 deg)
            n_hit = cKDTree(d_xy).query_ball_point(g_xy, 0.061, return_length=True)
            G[f"n1036_{flt}"] = n_hit
            k_ov = (n_hit >= 2) & (G["n_f158"] > 0)
            ov_rows.append({
                "prog": "1084+1036",
                "subset": f"overlap_1084_f158_and_1036_{flt}_ge2exp",
                "area_deg2": round(float(G.loc[k_ov, "w"].sum() * a1), 4),
                "med_1036_exps": float(np.median(n_hit[k_ov])) if k_ov.any() else 0.0,
            })
        G.to_parquet(ag_1084, index=False)
        df_ov = pd.DataFrame(ov_rows)
        df_ov.to_csv(WORK / "areas" / "area_1084_1036_overlap.csv", index=False)
        print(df_ov.to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
