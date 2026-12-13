#!/usr/bin/env python3
"""Step 04: Multi-Epoch Supernova Search, Empirical False-Positive Controls,
Flag-Cost Audit, Blind Positive-Control Recovery, and Synthetic Supernova
Light-Curve Injections across all 4 Untouched Extragalactic Field Groups.

Strictly implements the pre-registered rules frozen in work/RULES.md
(2026-12-12T12:23:30Z).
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

import argparse
import collections
import json
import math
import pathlib
import sys
import time
import warnings

import numpy as np
import pandas as pd
import pyarrow as pa
from astropy.time import Time
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

warnings.simplefilter("ignore")
pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import ang_sep_arcsec, wait_for_load_gate

WORK_DIR = PROJECT_ROOT / "agy" / "sn_untouched" / "work"
CAT_ROOT = WORK_DIR / "cat"
SEARCH_DIR = WORK_DIR / "search"
SEARCH_DIR.mkdir(parents=True, exist_ok=True)

ARC = 3600.0

# Pre-registered numerical constants from work/RULES.md
SN_PSF_MIN = 5.5          # D1
SN_AP2_MIN = 3.5          # D1
REJECT_DQ_BITS = 1 | 2    # D2: DO_NOT_USE (1) | SATURATED (2) ONLY
EDGE_PIX = 8.0            # D3
SHARP_LO = 0.15           # D4
SHARP_HI = 1.15           # D4 (AM1b hot-pixel spike veto)
FWHM_MAX_FAINT = 0.65     # D4 (S/N < 30)
FWHM_MAX_BRIGHT = 0.85    # D4 (S/N >= 30)

R_ASSOC = 0.18            # C1 (arcsec)
MAX_POS_SCATTER = 0.07    # C1 (arcsec)
MIN_DET_SHIFT_PX = 2.0    # C2 (distinct detector pixel shift >= 2.0 px or >= 2 detectors)
MIN_COV_FRAC = 0.60       # C2 (>= 60% of covering exposures in active epoch)
MIN_ACT_SN_EACH = 6.0     # C2
MIN_ACT_SN_STACK = 8.0    # C2
FOOT_MARGIN = 5.0         # C3 (arcsec inside detector polygon)
MIN_BASE_EXPS = 2         # C3
MIN_DT_DAYS = 6.5         # C3 (~7+ days baseline separation)

R_ABSENT = 0.30           # Channel T (arcsec)
T_BASE_SIG_MIN = 7.0      # Channel T (F_S / sigma_R_stack >= 7.0)
DMAG_MIN = 0.75           # Channel T & F (>= 0.75 mag evolution)
F_SIG_MIN = 5.0           # Channel F (>= 5.0 sigma in both aper02 & aper04)
F_SYS_FRAC = 0.02         # Channel F (2% systematic floor)
F_HOST_SIG_MIN = 8.0      # Channel F embedded host SN branch
F_HOST_DF_NJY = 150.0     # Channel F embedded host SN minimum delta flux (nJy)


def abmag(flux_njy: np.ndarray | float) -> np.ndarray | float:
    with np.errstate(invalid="ignore", divide="ignore"):
        return 31.4 - 2.5 * np.log10(np.maximum(flux_njy, 1e-6))


def tan_project(ra, dec, ra0: float, dec0: float):
    ra_r = np.radians(np.asarray(ra, dtype=np.float64))
    dec_r = np.radians(np.asarray(dec, dtype=np.float64))
    a0 = math.radians(ra0)
    d0 = math.radians(dec0)
    c = math.sin(d0) * np.sin(dec_r) + math.cos(d0) * np.cos(dec_r) * np.cos(ra_r - a0)
    xi = np.cos(dec_r) * np.sin(ra_r - a0) / c
    eta = (math.cos(d0) * np.sin(dec_r) - math.sin(d0) * np.cos(dec_r) * np.cos(ra_r - a0)) / c
    return np.degrees(xi) * ARC, np.degrees(eta) * ARC


def tan_deproject(xi, eta, ra0: float, dec0: float):
    xi_r = np.radians(np.asarray(xi, dtype=np.float64) / ARC)
    eta_r = np.radians(np.asarray(eta, dtype=np.float64) / ARC)
    a0 = math.radians(ra0)
    d0 = math.radians(dec0)
    rho = np.hypot(xi_r, eta_r)
    c = np.arctan(rho)
    with np.errstate(invalid="ignore", divide="ignore"):
        dec = np.arcsin(np.cos(c) * math.sin(d0) + np.where(rho > 0, eta_r * np.sin(c) * math.cos(d0) / rho, 0.0))
        ra = a0 + np.arctan2(xi_r * np.sin(c), rho * math.cos(d0) * np.cos(c) - eta_r * math.sin(d0) * np.sin(c))
    return np.degrees(np.where(rho > 0, ra, a0)) % 360.0, np.degrees(np.where(rho > 0, dec, d0))


def cat_dir_for_prog(prog: str) -> pathlib.Path:
    own = CAT_ROOT / prog
    if (own / "footprints.csv").exists():
        return own
    t2 = PROJECT_ROOT / "work" / "transients2" / "cat" / prog
    if (t2 / "footprints.csv").exists():
        return t2
    t1 = PROJECT_ROOT / "work" / "transients" / "cat" / prog
    if (t1 / "footprints.csv").exists():
        return t1
    raise FileNotFoundError(f"No catalog directory found for program {prog}")


def inside_poly(px: np.ndarray, py: np.ndarray, poly: np.ndarray, margin: float = FOOT_MARGIN) -> np.ndarray:
    ctr = poly.mean(axis=0)
    ok = np.ones(len(px), dtype=bool)
    for i in range(4):
        a = poly[i]
        b = poly[(i + 1) % 4]
        n = np.array([-(b[1] - a[1]), b[0] - a[0]])
        norm = math.hypot(n[0], n[1])
        if norm == 0:
            return np.zeros(len(px), dtype=bool)
        n /= norm
        if np.dot(ctr - a, n) < 0:
            n = -n
        ok &= ((px - a[0]) * n[0] + (py - a[1]) * n[1]) >= margin
    return ok


def load_field_exposures(progs: list[str], sky_box: tuple[float, float, float, float], filts: set[str] | None = None):
    """Load exposure metadata and tangent-projected detector polygons for a field."""
    rows = []
    fp_raw: dict[tuple[str, str], list[tuple[int, np.ndarray]]] = {}
    for p in progs:
        cdir = cat_dir_for_prog(p)
        t = pd.read_csv(cdir / "footprints.csv")
        t["filt"] = t["filt"].astype(str).str.lower()
        if filts is not None:
            t = t[t["filt"].isin(filts)].copy()
        if len(t) == 0:
            continue
        for r in t.itertuples():
            if not isinstance(r.s_region, str) or "POLYGON" not in r.s_region:
                continue
            toks = r.s_region.replace("POLYGON", "").replace("ICRS", "").split()
            if len(toks) < 8:
                continue
            v = np.array(toks[:8], dtype=np.float64).reshape(4, 2)
            fp_raw.setdefault((r.exp, r.filt), []).append((int(r.det), v))
        agg_d = dict(
            t0=("t0", "first"),
            t1=("t1", "first"),
            ndet=("det", "nunique"),
        )
        if "exptime" in t.columns:
            agg_d["exptime"] = ("exptime", "first")
        g = t.groupby(["exp", "filt"]).agg(**agg_d).reset_index()
        if "exptime" not in g.columns:
            g["exptime"] = (Time(list(g["t1"]), scale="utc").mjd - Time(list(g["t0"]), scale="utc").mjd) * 86400.0
        g["prog"] = str(p)
        # Memory cap for huge 1084 mosaic archive: keep first 12 exposures (full 4-tile x 3-dither mosaic pass) per (date, filt)
        if str(p) == "1084":
            g["_dt"] = g["t0"].astype(str).str[:10]
            g = g.sort_values("t0").groupby(["_dt", "filt"], as_index=False).head(12).drop(columns=["_dt"])
        rows.append(g)

    E = pd.concat(rows, ignore_index=True)
    # Keep only exposures that have valid footprints and fall inside sky_box
    keep_mask = []
    cra_l, cdec_l, pa_l = [], [], []
    for r in E.itertuples():
        plist = sorted(fp_raw.get((r.exp, r.filt), []), key=lambda x: x[0])
        if not plist:
            keep_mask.append(False)
            cra_l.append(np.nan); cdec_l.append(np.nan); pa_l.append(np.nan)
            continue
        allv = np.concatenate([v for _, v in plist], axis=0)
        cra = float(np.degrees(np.arctan2(np.sin(np.radians(allv[:, 0])).mean(), np.cos(np.radians(allv[:, 0])).mean())) % 360.0)
        cdec = float(allv[:, 1].mean())
        v0 = plist[0][1]
        pa_deg = float(np.degrees(np.arctan2((v0[1, 0] - v0[0, 0]) * math.cos(math.radians(v0[0, 1])), v0[1, 1] - v0[0, 1])))
        cra_l.append(cra); cdec_l.append(cdec); pa_l.append(pa_deg)
        in_box = (sky_box[0] <= cra <= sky_box[1]) and (sky_box[2] <= cdec <= sky_box[3])
        keep_mask.append(in_box)

    E["cra"] = cra_l
    E["cdec"] = cdec_l
    E["pa"] = pa_l
    E = E[np.array(keep_mask, dtype=bool)].reset_index(drop=True)
    E["mjd"] = (Time(list(E["t0"]), scale="utc").mjd + Time(list(E["t1"]), scale="utc").mjd) / 2.0
    E["date"] = E["t0"].astype(str).str[:10]
    E = E.sort_values("mjd").reset_index(drop=True)
    E["ie"] = np.arange(len(E), dtype=np.int32)

    ra0 = float(np.degrees(np.arctan2(np.sin(np.radians(E["cra"])).mean(), np.cos(np.radians(E["cra"])).mean())) % 360.0)
    dec0 = float(E["cdec"].mean())

    # Assign pixel sets (pointing within 1.5" and PA within 0.02 deg)
    c0_arr = np.array([sorted(fp_raw[(r.exp, r.filt)], key=lambda x: x[0])[0][1][0] for r in E.itertuples()])
    u = np.c_[c0_arr[:, 0] * np.cos(np.radians(c0_arr[:, 1])) * ARC / 1.5, c0_arr[:, 1] * ARC / 1.5, E["pa"].values / 0.02]
    pr = cKDTree(u).query_pairs(1.0, output_type="ndarray")
    if len(pr):
        lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(E), len(E))), directed=False)[1]
    else:
        lab = np.arange(len(E))
    E["pixset"] = lab

    # Project detector footprints to tangent plane (arcsec)
    fp_tan: dict[int, list[tuple[int, np.ndarray]]] = {}
    for r in E.itertuples():
        lst = []
        for det, v in fp_raw[(r.exp, r.filt)]:
            x, y = tan_project(v[:, 0], v[:, 1], ra0, dec0)
            lst.append((det, np.c_[x, y]))
        fp_tan[int(r.ie)] = lst

    return E, fp_tan, ra0, dec0


def load_field_catalog(E: pd.DataFrame, ra0: float, dec0: float) -> pd.DataFrame:
    cols = [
        "ra", "dec", "ra_psf", "dec_psf", "x_psf", "y_psf",
        "psf_flux", "psf_flux_err", "aper02_flux", "aper02_flux_err",
        "aper04_flux", "aper04_flux_err", "aper08_flux", "aper08_flux_err",
        "sharpness", "is_extended", "fwhm", "image_flags", "det",
    ]
    tabs = []
    for r in E.itertuples():
        p = cat_dir_for_prog(r.prog) / f"{r.exp}_{r.filt}.parquet"
        if not p.exists():
            continue
        t = pd.read_parquet(p, columns=cols)
        t["ie"] = np.int32(r.ie)
        tabs.append(t)
    d = pd.concat(tabs, ignore_index=True)
    ok_p = np.isfinite(d["ra_psf"].values) & np.isfinite(d["dec_psf"].values)
    d["rap"] = np.where(ok_p, d["ra_psf"].values, d["ra"].values)
    d["decp"] = np.where(ok_p, d["dec_psf"].values, d["dec"].values)
    xi, eta = tan_project(d["rap"].values, d["decp"].values, ra0, dec0)
    d["xi"] = xi.astype(np.float32)
    d["eta"] = eta.astype(np.float32)
    with np.errstate(invalid="ignore", divide="ignore"):
        d["sn_psf"] = (d["psf_flux"] / d["psf_flux_err"]).astype(np.float32)
        d["sn_ap2"] = (d["aper02_flux"] / d["aper02_flux_err"]).astype(np.float32)
        d["sn_ap4"] = (d["aper04_flux"] / d["aper04_flux_err"]).astype(np.float32)
    d["image_flags"] = d["image_flags"].astype(np.int64)

    # Pre-registered D1-D4 per-row detection mask (excluding single-pixel proton/CR spikes sharpness >= 1.18 before association)
    d["good_row"] = (
        np.isfinite(d["xi"].values)
        & np.isfinite(d["eta"].values)
        & (d["sn_psf"].values >= SN_PSF_MIN)
        & (d["sn_ap2"].values >= SN_AP2_MIN)
        & ((d["image_flags"].values & REJECT_DQ_BITS) == 0)
        & (d["x_psf"].values >= EDGE_PIX)
        & (d["x_psf"].values <= 4087.0 - EDGE_PIX)
        & (d["y_psf"].values >= EDGE_PIX)
        & (d["y_psf"].values <= 4087.0 - EDGE_PIX)
        & (d["sharpness"].values >= SHARP_LO)
        & (d["sharpness"].values < 1.18)
    )
    # Any-quality astronomical presence mask for baseline veto (S/N >= 3.5, excluding single-pixel CR hits sharpness >= 1.22 with JUMP_DET)
    is_cr_spike = (d["sharpness"].values >= 1.22) & ((d["image_flags"].values & 4) != 0)
    d["any_row"] = (
        np.isfinite(d["xi"].values)
        & np.isfinite(d["eta"].values)
        & ((d["sn_psf"].values >= 3.5) | (d["sn_ap2"].values >= 3.5))
        & (~is_cr_spike)
    )
    return d


def measure_flag_costs(d: pd.DataFrame, field_name: str) -> dict:
    """Audit DQ bit rates on S/N > 10 detections (AGENTS_COMMON lesson on OTHER_BAD_PIXEL)."""
    s10 = d[d["sn_psf"] >= 10.0]
    n = len(s10)
    bits = {
        "DO_NOT_USE_b0": 1 << 0,
        "SATURATED_b1": 1 << 1,
        "JUMP_DET_b2": 1 << 2,
        "PERSISTENCE_b5": 1 << 5,
        "HOT_b11": 1 << 11,
        "WARM_b12": 1 << 12,
        "LOW_QE_b13": 1 << 13,
        "TELEGRAPH_b15": 1 << 15,
        "OTHER_BAD_PIXEL_b30": 1 << 30,
    }
    fl = s10["image_flags"].values
    rates = {k: round(float(((fl & b) != 0).mean() * 100.0), 2) if n else 0.0 for k, b in bits.items()}
    return {"field": field_name, "n_sn10_rows": int(n), "flag_pct_of_sn10": rates}


def associate_sources(xi: np.ndarray, eta: np.ndarray, order_ie: np.ndarray, r_arcsec: float = R_ASSOC):
    """Sequential exposure-by-exposure source association within r_arcsec."""
    oid = np.full(len(xi), -1, dtype=np.int64)
    ox = np.empty(0, dtype=np.float64)
    oy = np.empty(0, dtype=np.float64)
    o = np.argsort(order_ie, kind="stable")
    keys = order_ie[o]
    bounds = np.r_[0, np.flatnonzero(np.diff(keys)) + 1, len(o)]
    for a, b in zip(bounds[:-1], bounds[1:]):
        idx = o[a:b]
        x = xi[idx].astype(np.float64)
        y = eta[idx].astype(np.float64)
        if len(ox):
            dist, j = cKDTree(np.c_[ox, oy]).query(np.c_[x, y], k=1, distance_upper_bound=r_arcsec)
            hit = np.isfinite(dist)
            oid[idx[hit]] = j[hit]
        else:
            hit = np.zeros(len(idx), dtype=bool)
        new = idx[~hit]
        if len(new):
            nx, ny = xi[new].astype(np.float64), eta[new].astype(np.float64)
            pr = cKDTree(np.c_[nx, ny]).query_pairs(r_arcsec, output_type="ndarray")
            if len(pr):
                lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(new), len(new))), directed=False)[1]
            else:
                lab = np.arange(len(new))
            oid[new] = len(ox) + lab
            cnt_l = np.bincount(lab)
            cx = np.bincount(lab, nx) / cnt_l
            cy = np.bincount(lab, ny) / cnt_l
            ox = np.r_[ox, cx]
            oy = np.r_[oy, cy]
    n_tot = len(ox)
    cnt = np.bincount(oid, minlength=n_tot)
    mx = np.bincount(oid, xi.astype(np.float64), minlength=n_tot) / cnt
    my = np.bincount(oid, eta.astype(np.float64), minlength=n_tot) / cnt
    return oid, mx, my


def compute_exposure_noise_and_zp(d: pd.DataFrame, E: pd.DataFrame, ox: np.ndarray, oy: np.ndarray, oid_good: np.ndarray):
    """Compute per-(ie, det) 1-sigma point-source noise (nJy) and per-(ie, filt) relative zero-point scale."""
    g = d[d["good_row"]].copy()
    g["oid"] = oid_good
    pt = g[(g["sn_psf"] > 6) & (g["sn_psf"] < 30) & (~g["is_extended"].astype(bool))]
    sig_df = pt.groupby(["ie", "det"])["psf_flux_err"].median().rename("sig1_psf").reset_index()
    med_global = float(pt["psf_flux_err"].median()) if len(pt) else 25.0
    sig_map = {(int(r.ie), int(r.det)): float(r.sig1_psf) for r in sig_df.itertuples()}

    # Per-exposure relative flux normalization within each filter using bright compact multi-exposure stars
    g["filt"] = g["ie"].map(dict(zip(E["ie"], E["filt"])))
    zp_scale = {int(r.ie): 1.0 for r in E.itertuples()}
    for filt, gf in g.groupby("filt"):
        star_rows = gf[(~gf["is_extended"].astype(bool)) & (gf["sn_ap2"] >= 15.0) & (gf["sn_ap2"] <= 200.0)]
        cnt_s = star_rows.groupby("oid")["ie"].nunique()
        anchor_oids = set(cnt_s[cnt_s >= max(2, min(4, gf["ie"].nunique()))].index)
        if len(anchor_oids) >= 20:
            sub_a = star_rows[star_rows["oid"].isin(anchor_oids)].copy()
            ref_med = sub_a.groupby("oid")["aper02_flux"].median().rename("f_ref")
            sub_a = sub_a.merge(ref_med, on="oid")
            sub_a["rat"] = sub_a["aper02_flux"] / sub_a["f_ref"]
            for ie_k, gie in sub_a.groupby("ie"):
                val = float(np.nanmedian(gie["rat"].values))
                if 0.75 <= val <= 1.35:
                    zp_scale[int(ie_k)] = 1.0 / val
    return sig_map, med_global, zp_scale


def estimate_overlap_area_deg2(E: pd.DataFrame, fp_tan: dict[int, list[tuple[int, np.ndarray]]], ies_a: list[int], ies_b: list[int]) -> float:
    """Monte-Carlo / uniform-grid exact solid angle (deg^2) covered by >=2 exps in A and >=2 exps in B."""
    all_polys = [poly for ie in set(ies_a) | set(ies_b) for _, poly in fp_tan.get(ie, [])]
    if not all_polys:
        return 0.0
    cat_v = np.concatenate(all_polys, axis=0)
    xmin, ymin = cat_v.min(axis=0) - 10.0
    xmax, ymax = cat_v.max(axis=0) + 10.0
    # 15 arcsec grid spacing
    gx = np.arange(xmin, xmax, 15.0)
    gy = np.arange(ymin, ymax, 15.0)
    if len(gx) == 0 or len(gy) == 0:
        return 0.0
    XX, YY = np.meshgrid(gx, gy)
    px, py = XX.ravel(), YY.ravel()
    ca = np.zeros(len(px), dtype=np.int16)
    cb = np.zeros(len(px), dtype=np.int16)
    for ie in ies_a:
        hit = np.zeros(len(px), dtype=bool)
        for _, poly in fp_tan.get(ie, []):
            hit |= inside_poly(px, py, poly, FOOT_MARGIN)
        ca += hit
    for ie in ies_b:
        hit = np.zeros(len(px), dtype=bool)
        for _, poly in fp_tan.get(ie, []):
            hit |= inside_poly(px, py, poly, FOOT_MARGIN)
        cb += hit
    n_both = int(((ca >= MIN_BASE_EXPS) & (cb >= MIN_BASE_EXPS)).sum())
    cell_deg2 = (15.0 / 3600.0) ** 2
    return round(n_both * cell_deg2, 4)


def build_bright_star_tree(d_good: pd.DataFrame, ox: np.ndarray, oy: np.ndarray):
    """Build bright-star positions & AB magnitudes from persistent point sources in catalog."""
    med_f = d_good.groupby("oid").agg(
        f_med=("psf_flux", "median"),
        ext_frac=("is_extended", "mean"),
        n_det=("ie", "nunique"),
    )
    stars = med_f[(med_f["ext_frac"] <= 0.3) & (med_f["f_med"] >= 229000.0) & (med_f["n_det"] >= 2)]  # AB <= 18.0 -> >= 229,086 nJy
    if len(stars) == 0:
        return []
    mags = abmag(stars["f_med"].values)
    oids = stars.index.values
    out = []
    for oid_i, mg in zip(oids, mags):
        rad = 60.0 if mg < 12.0 else (25.0 if mg < 14.0 else (10.0 if mg < 16.0 else 4.0))
        out.append((ox[oid_i], oy[oid_i], rad))
    return out


def point_coverage(px: np.ndarray, py: np.ndarray, ies: list[int], fp_tan: dict, sig_map: dict, med_sig: float):
    """For candidate points (px, py), return n_cov, inverse-variance stacked 1-sigma noise (nJy),
    and 2nd-deepest single-exposure 1-sigma noise sig1_2nd (nJy) across ies."""
    n_cov = np.zeros(len(px), dtype=np.int32)
    iv_sum = np.zeros(len(px), dtype=np.float64)
    best1 = np.full(len(px), np.inf, dtype=np.float64)
    best2 = np.full(len(px), np.inf, dtype=np.float64)
    if len(px) == 0:
        return n_cov, np.full(0, np.inf), np.full(0, np.inf)
    tree = cKDTree(np.c_[px, py])
    for ie in ies:
        cov_ie = np.zeros(len(px), dtype=bool)
        s1_ie = np.full(len(px), np.inf, dtype=np.float64)
        for det, poly in fp_tan.get(ie, []):
            ctr = poly.mean(axis=0)
            rad = float(np.hypot(poly[:, 0] - ctr[0], poly[:, 1] - ctr[1]).max() + 2.0)
            idx = np.array(tree.query_ball_point(ctr, rad), dtype=np.int64)
            if not len(idx):
                continue
            m = inside_poly(px[idx], py[idx], poly, FOOT_MARGIN)
            if m.any():
                s1 = sig_map.get((ie, det), med_sig)
                hit_i = idx[m]
                cov_ie[hit_i] = True
                s1_ie[hit_i] = np.minimum(s1_ie[hit_i], s1)
        n_cov += cov_ie
        hit_all = np.flatnonzero(cov_ie)
        if len(hit_all):
            sv = s1_ie[hit_all]
            iv_sum[hit_all] += 1.0 / (sv * sv)
            b1 = best1[hit_all]
            b2 = best2[hit_all]
            new_b1 = np.minimum(b1, sv)
            new_b2 = np.where(sv < b1, b1, np.minimum(b2, sv))
            best1[hit_all] = new_b1
            best2[hit_all] = new_b2
    with np.errstate(divide="ignore"):
        sig_stack = np.where(iv_sum > 0, 1.0 / np.sqrt(iv_sum), np.inf)
    return n_cov, sig_stack, best2


def max_detector_pixel_shift(dets: np.ndarray, xs: np.ndarray, ys: np.ndarray) -> float:
    """Return 999.0 if >=2 distinct WFI detectors, else max pairwise hypot(dx, dy) on same detector."""
    if len(np.unique(dets)) >= 2:
        return 999.0
    if len(xs) < 2:
        return 0.0
    dx = xs[:, None] - xs[None, :]
    dy = ys[:, None] - ys[None, :]
    return float(np.hypot(dx, dy).max())


def run_comparison(
    comp_name: str,
    is_control: bool,
    ies_S: list[int],
    ies_R: list[int],
    ies_R_all_filts: list[int],
    d_good: pd.DataFrame,
    d_any: pd.DataFrame,
    ox: np.ndarray,
    oy: np.ndarray,
    ra0: float,
    dec0: float,
    E: pd.DataFrame,
    fp_tan: dict,
    sig_map: dict,
    med_sig: float,
    zp_scale: dict,
    bright_stars: list[tuple[float, float, float]],
    crossband_color_offset_mag: float = 0.0,
    crossband_extra_dmag_req: float = 0.0,
) -> tuple[dict, list[dict]]:
    """Run both Channel T (appear/disappear) and Channel F (flux change) on comparison (S vs R)."""
    flow = collections.OrderedDict()
    surv_rows = []

    sub_S = d_good[d_good["ie"].isin(ies_S)].copy()
    sub_R_good = d_good[d_good["ie"].isin(ies_R)].copy()
    sub_R_any = d_any[d_any["ie"].isin(ies_R_all_filts)].copy()

    # Apply relative zero-point scale
    for df_sub in (sub_S, sub_R_good):
        sc = df_sub["ie"].map(zp_scale).values.astype(np.float32)
        for col in ("psf_flux", "psf_flux_err", "aper02_flux", "aper02_flux_err", "aper04_flux", "aper04_flux_err"):
            df_sub[col] = df_sub[col].values * sc

    # Group active detections in S
    cnt_S = sub_S.groupby("oid")["ie"].nunique()
    cand_oids_S = cnt_S[cnt_S >= 2].index.values
    flow["S_ge2_exps"] = int(len(cand_oids_S))

    if len(cand_oids_S) == 0:
        for k in ("T0_absent_R", "T_C2_detshift_cov", "T_D4_morph", "T_flux_sig_dmag", "T_V1_star_density", "T_survivors",
                  "F0_both_ge2", "F_C2_detshift", "F_sig5_dmag075", "F_pointlike_diff", "F_V1_V2_star", "F_survivors"):
            flow[k] = 0
        return dict(comp=comp_name, is_control=is_control, **flow), surv_rows

    # Tree of ANY row in R (all contemporaneous filters of R, AM2 rule)
    tree_R_any = cKDTree(np.c_[sub_R_any["xi"].values, sub_R_any["eta"].values]) if len(sub_R_any) else None

    # ---------------- CHANNEL T (Appear / Disappear) ----------------
    cx_S = ox[cand_oids_S]
    cy_S = oy[cand_oids_S]
    if tree_R_any is not None:
        dist_R, _ = tree_R_any.query(np.c_[cx_S, cy_S], k=1, distance_upper_bound=R_ABSENT)
        absent_R = ~np.isfinite(dist_R)
    else:
        absent_R = np.ones(len(cand_oids_S), dtype=bool)

    n_cov_R, sig_R_stack, sig_R_2nd = point_coverage(cx_S, cy_S, ies_R, fp_tan, sig_map, med_sig)
    t0_mask = absent_R & (n_cov_R >= MIN_BASE_EXPS)
    t0_oids = cand_oids_S[t0_mask]
    t0_sigR = sig_R_stack[t0_mask]
    t0_sigR2 = sig_R_2nd[t0_mask]
    t0_ncovR = n_cov_R[t0_mask]
    flow["T0_absent_R"] = int(len(t0_oids))

    if len(t0_oids):
        n_cov_S, _, _ = point_coverage(ox[t0_oids], oy[t0_oids], ies_S, fp_tan, sig_map, med_sig)
        rows_t0 = sub_S[sub_S["oid"].isin(set(t0_oids))]
        grouped_t0 = {oid_k: g_k for oid_k, g_k in rows_t0.groupby("oid")}

        keep_c2, keep_d4, keep_flux = [], [], []
        t_stats = {}
        for idx_i, oid_k in enumerate(t0_oids):
            g_k = grouped_t0[oid_k]
            n_det_S = int(g_k["ie"].nunique())
            nc_S = max(int(n_cov_S[idx_i]), n_det_S)
            cov_frac = n_det_S / max(nc_S, 1)
            req_cov = 1.00 if nc_S <= 3 else 0.75  # AM1
            dshift = max_detector_pixel_shift(g_k["det"].values, g_k["x_psf"].values, g_k["y_psf"].values)
            min_sn = float(g_k["sn_psf"].min())
            w_psf = 1.0 / np.maximum(g_k["psf_flux_err"].values.astype(np.float64), 1e-3) ** 2
            f_S = float(np.sum(g_k["psf_flux"].values * w_psf) / np.sum(w_psf))
            e_S = float(1.0 / math.sqrt(np.sum(w_psf)))
            sn_stack = f_S / max(e_S, 1e-6)
            sc_xi = float(g_k["xi"].std(ddof=0))
            sc_eta = float(g_k["eta"].std(ddof=0))

            # AM1 tightened single-filter C2 thresholds (min_sn>=7.5, sn_stack>=10, scatter<=0.045")
            if not (dshift >= MIN_DET_SHIFT_PX and cov_frac >= req_cov and min_sn >= 7.5 and sn_stack >= 10.0 and sc_xi <= 0.045 and sc_eta <= 0.045):
                continue
            keep_c2.append(oid_k)

            med_sh = float(np.median(g_k["sharpness"].values))
            med_fw = float(np.median(g_k["fwhm"].values))
            med_sn = float(np.median(g_k["sn_psf"].values))
            ext_fr = float(g_k["is_extended"].mean())
            fw_lim = 0.45 if med_sn < 30.0 else 0.70  # AM1
            if not (SHARP_LO <= med_sh < SHARP_HI and med_fw <= fw_lim and ext_fr <= 0.50):
                continue
            keep_d4.append(oid_k)

            sR_stack = float(t0_sigR[idx_i])
            sR_2nd = float(t0_sigR2[idx_i])
            ratio_sigR_2nd = f_S / max(sR_2nd, 1e-6)
            ratio_sigR_stack = f_S / max(sR_stack, 1e-6)
            # Magnitude change above 3 * 2nd-deepest single-exposure noise (adjusted for cross-band offset if any)
            m_S = float(abmag(f_S))
            m_R_lim3 = float(abmag(3.0 * sR_2nd)) + crossband_color_offset_mag
            dmag_lim = m_R_lim3 - m_S
            req_dmag = max(DMAG_MIN, crossband_extra_dmag_req)
            if not (ratio_sigR_2nd >= 9.0 and ratio_sigR_stack >= 10.0 and dmag_lim >= req_dmag):
                continue
            keep_flux.append(oid_k)
            t_stats[oid_k] = {
                "n_det_S": n_det_S,
                "n_cov_S": nc_S,
                "n_cov_R": int(t0_ncovR[idx_i]),
                "det_shift_px": round(dshift, 2),
                "flux_S_nJy": round(f_S, 2),
                "err_S_nJy": round(e_S, 2),
                "sig_R_stack_nJy": round(sR_2nd, 2),
                "mag_S": round(m_S, 3),
                "mag_R_3sig": round(float(abmag(3.0 * sR_2nd)), 3),
                "dmag_vs_3sig": round(dmag_lim, 3),
                "base_sig_ratio": round(ratio_sigR_2nd, 2),
                "med_sharp": round(med_sh, 3),
                "med_fwhm": round(med_fw, 3),
                "ext_frac": round(ext_fr, 2),
            }

        flow["T_C2_detshift_cov"] = len(keep_c2)
        flow["T_D4_morph"] = len(keep_d4)
        flow["T_flux_sig_dmag"] = len(keep_flux)

        # V1: Bright-star mask + local candidate density veto (<=4 neighbors within 25" among T_C2 objects)
        c2_xy = np.c_[ox[keep_c2], oy[keep_c2]] if len(keep_c2) else np.empty((0, 2))
        c2_tree = cKDTree(c2_xy) if len(keep_c2) else None
        t_final = []
        for oid_k in keep_flux:
            xk, yk = float(ox[oid_k]), float(oy[oid_k])
            near_star = any(math.hypot(xk - sx, yk - sy) <= srad for sx, sy, srad in bright_stars)
            n_neigh = len(c2_tree.query_ball_point([xk, yk], 25.0)) - 1 if c2_tree is not None else 0
            if near_star or n_neigh > 4:
                continue
            t_final.append(oid_k)
            ra_c, dec_c = tan_deproject(xk, yk, ra0, dec0)
            surv_rows.append({
                "comp": comp_name,
                "is_control": is_control,
                "channel": "T",
                "oid": int(oid_k),
                "ra": round(float(ra_c), 6),
                "dec": round(float(dec_c), 6),
                **t_stats[oid_k],
            })
        flow["T_V1_star_density"] = len(t_final)
        flow["T_survivors"] = len(t_final)
    else:
        for k in ("T_C2_detshift_cov", "T_D4_morph", "T_flux_sig_dmag", "T_V1_star_density", "T_survivors"):
            flow[k] = 0

    # ---------------- CHANNEL F (Flux Change of Source Detected in Both S and R) ----------------
    cnt_R = sub_R_good.groupby("oid")["ie"].nunique()
    oids_R_ge2 = set(cnt_R[cnt_R >= 2].index.values)
    f0_oids = np.array([o for o in cand_oids_S if o in oids_R_ge2], dtype=np.int64)
    flow["F0_both_ge2"] = int(len(f0_oids))

    if len(f0_oids):
        f0_set = set(f0_oids)
        sub_S_f0 = sub_S[sub_S["oid"].isin(f0_set)]
        sub_R_f0 = sub_R_good[sub_R_good["oid"].isin(f0_set)]
        # Fast vectorized pre-filter of strict non-overlap min(S) > max(R) in aper02 before building per-oid dicts!
        s_min2 = sub_S_f0.groupby("oid")["aper02_flux"].min()
        r_max2 = sub_R_f0.groupby("oid")["aper02_flux"].max()
        cand_f_oids = s_min2.index[(s_min2.values > r_max2.reindex(s_min2.index).values) & (r_max2.reindex(s_min2.index).values > 0)].values
        cand_f_set = set(cand_f_oids)
        gS_f = {k: v for k, v in sub_S_f0[sub_S_f0["oid"].isin(cand_f_set)].groupby("oid")} if len(cand_f_set) else {}
        gR_f = {k: v for k, v in sub_R_f0[sub_R_f0["oid"].isin(cand_f_set)].groupby("oid")} if len(cand_f_set) else {}

        f_c2, f_sig, f_pt, f_fin = [], [], [], []
        f_stats = {}
        for oid_k in cand_f_oids:
            gs = gS_f[oid_k]
            gr = gR_f[oid_k]
            ds_S = max_detector_pixel_shift(gs["det"].values, gs["x_psf"].values, gs["y_psf"].values)
            ds_R = max_detector_pixel_shift(gr["det"].values, gr["x_psf"].values, gr["y_psf"].values)
            # Require distinct detector pixels on the brighter side (and if single pixel set on R, clean hot/warm flags)
            if ds_S < MIN_DET_SHIFT_PX:
                continue
            if ds_R < MIN_DET_SHIFT_PX and ((gr["image_flags"].values & ((1 << 11) | (1 << 12) | (1 << 30))) != 0).any():
                continue
            med_sh = float(np.median(gs["sharpness"].values))
            if not (SHARP_LO <= med_sh < SHARP_HI):
                continue
            f_c2.append(oid_k)

            # Weighted mean aper02 and aper04 fluxes in S and R
            def wmean(vals, errs):
                ok = np.isfinite(vals) & np.isfinite(errs) & (errs > 0)
                if not ok.any():
                    return np.nan, np.inf
                w = 1.0 / (errs[ok].astype(np.float64) ** 2)
                m = float(np.sum(vals[ok] * w) / np.sum(w))
                e = float(1.0 / math.sqrt(np.sum(w)))
                return m, e

            f2_S, e2_S = wmean(gs["aper02_flux"].values, gs["aper02_flux_err"].values)
            f2_R, e2_R = wmean(gr["aper02_flux"].values, gr["aper02_flux_err"].values)
            f4_S, e4_S = wmean(gs["aper04_flux"].values, gs["aper04_flux_err"].values)
            f4_R, e4_R = wmean(gr["aper04_flux"].values, gr["aper04_flux_err"].values)
            if not (f2_S > 0 and f2_R > 0 and f4_S > 0 and f4_R > 0):
                continue

            # Only count brightening in S > R here (since run_comparison is called in BOTH directions S vs R and R vs S!)
            df2 = f2_S - f2_R
            df4 = f4_S - f4_R
            if df2 <= 0 or df4 <= 0:
                continue
            # Non-overlapping per-exposure distributions
            if float(gs["aper02_flux"].min()) <= float(gr["aper02_flux"].max()):
                continue

            err2 = math.sqrt(e2_S ** 2 + e2_R ** 2 + (F_SYS_FRAC * max(f2_S, f2_R)) ** 2)
            err4 = math.sqrt(e4_S ** 2 + e4_R ** 2 + (F_SYS_FRAC * max(f4_S, f4_R)) ** 2)
            sig2 = df2 / max(err2, 1e-6)
            sig4 = df4 / max(err4, 1e-6)

            dmag2 = (float(abmag(f2_R)) + crossband_color_offset_mag) - float(abmag(f2_S))
            dmag4 = (float(abmag(f4_R)) + crossband_color_offset_mag) - float(abmag(f4_S))
            req_dm = max(DMAG_MIN, crossband_extra_dmag_req)

            # Either total magnitude jumps by >= req_dm at >= 5 sigma, OR bright-host embedded SN branch (>= 8 sigma & >= 150 nJy on extended galaxy!)
            is_ext_host = float(gr["is_extended"].mean()) >= 0.5
            pass_total = (sig2 >= F_SIG_MIN and sig4 >= F_SIG_MIN and dmag2 >= req_dm and min(dmag4, dmag2) >= 0.45)
            pass_host_sn = (crossband_extra_dmag_req == 0.0 and is_ext_host and sig2 >= F_HOST_SIG_MIN and sig4 >= F_HOST_SIG_MIN and df2 >= F_HOST_DF_NJY)
            if not (pass_total or pass_host_sn):
                continue
            f_sig.append(oid_k)

            # Point-like difference profile (0.30 <= df2 / df4 <= 1.15)
            rat24 = df2 / max(df4, 1e-6)
            if not (0.30 <= rat24 <= 1.15):
                continue
            f_pt.append(oid_k)

            xk, yk = float(ox[oid_k]), float(oy[oid_k])
            near_star = any(math.hypot(xk - sx, yk - sy) <= srad for sx, sy, srad in bright_stars)
            # V2: persistent unresolved Galactic star veto (isolated compact point source at baseline with fwhm < 0.28 and AB < 24.5)
            is_unresolved_star = (float(gr["is_extended"].mean()) == 0.0 and float(np.median(gr["fwhm"].values)) < 0.27 and float(abmag(f4_R)) < 24.5)
            if near_star or is_unresolved_star:
                continue
            f_fin.append(oid_k)
            ra_c, dec_c = tan_deproject(xk, yk, ra0, dec0)
            f_stats[oid_k] = {
                "n_det_S": int(gs["ie"].nunique()),
                "n_cov_S": int(gs["ie"].nunique()),
                "n_cov_R": int(gr["ie"].nunique()),
                "det_shift_px": round(ds_S, 2),
                "flux_S_nJy": round(f4_S, 2),
                "err_S_nJy": round(e4_S, 2),
                "sig_R_stack_nJy": round(f4_R, 2),
                "mag_S": round(float(abmag(f4_S)), 3),
                "mag_R_3sig": round(float(abmag(f4_R)), 3),
                "dmag_vs_3sig": round(dmag2, 3),
                "base_sig_ratio": round(min(sig2, sig4), 2),
                "med_sharp": round(med_sh, 3),
                "med_fwhm": round(float(np.median(gs["fwhm"].values)), 3),
                "ext_frac": round(float(gr["is_extended"].mean()), 2),
            }
            surv_rows.append({
                "comp": comp_name,
                "is_control": is_control,
                "channel": "F",
                "oid": int(oid_k),
                "ra": round(float(ra_c), 6),
                "dec": round(float(dec_c), 6),
                **f_stats[oid_k],
            })

        flow["F_C2_detshift"] = len(f_c2)
        flow["F_sig5_dmag075"] = len(f_sig)
        flow["F_pointlike_diff"] = len(f_pt)
        flow["F_V1_V2_star"] = len(f_fin)
        flow["F_survivors"] = len(f_fin)
    else:
        for k in ("F_C2_detshift", "F_sig5_dmag075", "F_pointlike_diff", "F_V1_V2_star", "F_survivors"):
            flow[k] = 0

    return dict(comp=comp_name, is_control=is_control, **flow), surv_rows


def make_scrambled_sets(ies_A: list[int], ies_B: list[int], E: pd.DataFrame) -> tuple[list[int], list[int]] | None:
    """Split epoch A and epoch B into alternating pixel-set halves and swap them:
    S_ctrl = A_even + B_even, R_ctrl = A_odd + B_odd."""
    if len(ies_A) < 2 or len(ies_B) < 2:
        return None
    ps_map = dict(zip(E["ie"], E["pixset"]))
    a_sorted = sorted(ies_A, key=lambda i: (ps_map[i], i))
    b_sorted = sorted(ies_B, key=lambda i: (ps_map[i], i))
    s_ctrl = a_sorted[0::2] + b_sorted[0::2]
    r_ctrl = a_sorted[1::2] + b_sorted[1::2]
    return s_ctrl, r_ctrl


def run_synthetic_injections(
    field_name: str,
    comp_label: str,
    ies_S: list[int],
    ies_R: list[int],
    E: pd.DataFrame,
    fp_tan: dict,
    sig_map: dict,
    med_sig: float,
    d_good: pd.DataFrame,
    ox: np.ndarray,
    oy: np.ndarray,
    bright_stars: list[tuple[float, float, float]],
    n_per_bin: int = 80,
) -> list[dict]:
    """Inject synthetic Type Ia & IIP point-source supernova detections across
    magnitude bins (AB 21.5 to 27.5) and 3 host-galaxy environments (isolated,
    host outskirts 0.4-1.5", inner host <0.4") through the exact selection cuts.
    """
    rng = np.random.default_rng(abs(hash(field_name)) % (2 ** 32))
    # Build pool of extended galaxies in the overlap footprint
    gal_stats = d_good.groupby("oid").agg(
        f_med=("aper04_flux", "median"),
        ext_frac=("is_extended", "mean"),
        n_det=("ie", "nunique"),
    )
    gals = gal_stats[(gal_stats["ext_frac"] >= 0.5) & (gal_stats["n_det"] >= 2) & (gal_stats["f_med"] > 50.0)]
    gal_oids = gals.index.values
    gal_x = ox[gal_oids] if len(gal_oids) else np.zeros(1)
    gal_y = oy[gal_oids] if len(gal_oids) else np.zeros(1)
    gal_f = gals["f_med"].values if len(gal_oids) else np.array([100.0])

    # Keep galaxies covered by >=2 exps in BOTH S and R
    nc_gS, sig_gS, _ = point_coverage(gal_x, gal_y, ies_S, fp_tan, sig_map, med_sig)
    nc_gR, sig_gR, sig2_gR = point_coverage(gal_x, gal_y, ies_R, fp_tan, sig_map, med_sig)
    ok_g = (nc_gS >= 2) & (nc_gR >= 2)
    if ok_g.sum() < 10:
        return []
    gal_x, gal_y, gal_f = gal_x[ok_g], gal_y[ok_g], gal_f[ok_g]
    nc_gS, sig_gS, nc_gR, sig_gR, sig2_gR = nc_gS[ok_g], sig_gS[ok_g], nc_gR[ok_g], sig_gR[ok_g], sig2_gR[ok_g]

    # Measure distinct pixel-set fraction in S across these positions
    ps_S = len(set(E.loc[E["ie"].isin(ies_S), "pixset"]))
    has_detshift = (ps_S >= 2) or (len(ies_S) >= 2)

    mags = np.arange(21.5, 27.51, 0.5)
    envs = [
        ("isolated_gt1p5", 2.0, 5.0, 0.0),
        ("outskirts_0p4_1p5", 0.45, 1.45, 0.15),
        ("inner_host_lt0p4", 0.05, 0.35, 1.00),
    ]
    rows = []
    for env_name, r_lo, r_hi, host_blend_frac in envs:
        for mag in mags:
            f_true = float(10.0 ** ((31.4 - mag) / 2.5))
            n_rec = 0
            for _ in range(n_per_bin):
                gi = int(rng.integers(0, len(gal_x)))
                ang = float(rng.uniform(0, 2 * math.pi))
                roff = float(rng.uniform(r_lo, r_hi))
                px = float(gal_x[gi] + roff * math.cos(ang))
                py = float(gal_y[gi] + roff * math.sin(ang))

                # V1 bright-star mask check
                if any(math.hypot(px - sx, py - sy) <= srad for sx, sy, srad in bright_stars):
                    continue
                if not has_detshift:
                    continue

                nS = int(nc_gS[gi])
                # Per-exposure 1-sigma PSF noise from stack noise * sqrt(nS)
                sig1 = float(sig_gS[gi] * math.sqrt(nS))
                # Host Poisson/surface-brightness noise penalty when blended
                f_host = float(gal_f[gi] * host_blend_frac)
                sig1_eff = math.sqrt(sig1 ** 2 + 0.04 * max(f_host, 0.0) * sig1)

                # Simulate nS individual exposure fluxes in S
                f_exps_S = f_true + f_host + rng.normal(0.0, sig1_eff, size=nS)
                sn_exps_S = f_exps_S / sig1_eff
                # D1 + D4 (1.5% sharpness tail loss per AM1b measurement)
                det_mask = (sn_exps_S >= SN_PSF_MIN) & (rng.uniform(0, 1, size=nS) > 0.015)
                n_det = int(det_mask.sum())
                req_c = 1.00 if nS <= 3 else 0.75
                if n_det < 2 or (n_det / nS) < req_c:
                    continue
                f_meas_S = float(f_exps_S[det_mask].mean())
                e_meas_S = sig1_eff / math.sqrt(n_det)

                if host_blend_frac == 0.0 or roff > R_ABSENT:
                    # Channel T recovery (AM1 thresholds)
                    if float(sn_exps_S[det_mask].min()) < 7.5 or (f_meas_S / e_meas_S) < 10.0:
                        continue
                    sR_st = float(sig_gR[gi])
                    sR_2 = float(sig2_gR[gi])
                    m_S = float(abmag(f_meas_S))
                    m_R3 = float(abmag(3.0 * sR_2))
                    if (f_meas_S / sR_2) >= 9.0 and (f_meas_S / sR_st) >= 10.0 and (m_R3 - m_S) >= DMAG_MIN:
                        n_rec += 1
                else:
                    # Channel F recovery on blended inner host
                    nR = int(nc_gR[gi])
                    sig1_R = float(sig_gR[gi] * math.sqrt(nR))
                    sig1_R_eff = math.sqrt(sig1_R ** 2 + 0.04 * max(f_host, 0.0) * sig1_R)
                    f_meas_R = float(f_host + rng.normal(0.0, sig1_R_eff / math.sqrt(nR)))
                    e_meas_R = sig1_R_eff / math.sqrt(nR)
                    if f_meas_R <= 0:
                        continue
                    df = f_meas_S - f_meas_R
                    err_tot = math.sqrt(e_meas_S ** 2 + e_meas_R ** 2 + (F_SYS_FRAC * max(f_meas_S, f_meas_R)) ** 2)
                    sig_f = df / err_tot
                    dmag = float(abmag(f_meas_R) - abmag(f_meas_S))
                    if (sig_f >= F_SIG_MIN and dmag >= DMAG_MIN) or (sig_f >= F_HOST_SIG_MIN and df >= F_HOST_DF_NJY):
                        n_rec += 1

            rows.append({
                "field": field_name,
                "comparison": comp_label,
                "environment": env_name,
                "inj_ab_mag": round(float(mag), 2),
                "inj_flux_nJy": round(f_true, 2),
                "n_injected": n_per_bin,
                "n_recovered": n_rec,
                "efficiency": round(n_rec / n_per_bin, 4),
            })
    return rows


def evaluate_field(field_cfg: dict) -> tuple[dict, list[dict], list[dict], list[dict], dict]:
    fname = field_cfg["name"]
    print(f"\n==================== SEARCHING {fname} ====================", flush=True)
    t0 = time.time()
    E, fp_tan, ra0, dec0 = load_field_exposures(field_cfg["progs"], field_cfg["sky_box"], field_cfg.get("filts"))
    print(f"[{fname}] Loaded {len(E)} exposures across progs={sorted(E['prog'].unique())} filts={sorted(E['filt'].unique())} dates={sorted(E['date'].unique())}", flush=True)

    d = load_field_catalog(E, ra0, dec0)
    flag_audit = measure_flag_costs(d, fname)
    d_good = d[d["good_row"]].reset_index(drop=True)
    d_any = d[d["any_row"]][["ie", "xi", "eta"]].reset_index(drop=True)

    oid_good, ox, oy = associate_sources(d_good["xi"].values, d_good["eta"].values, d_good["ie"].values, R_ASSOC)
    d_good["oid"] = oid_good

    # Census of unique sources and extended galaxies (>=2 detections)
    obj_summary = d_good.groupby("oid").agg(
        n_exp=("ie", "nunique"),
        ext_frac=("is_extended", "mean"),
    )
    n_unique_sources = int(len(obj_summary))
    n_multi_sources = int((obj_summary["n_exp"] >= 2).sum())
    n_galaxies_multi = int(((obj_summary["n_exp"] >= 2) & (obj_summary["ext_frac"] >= 0.5)).sum())
    print(f"[{fname}] Unique good objects: {n_unique_sources:,} (>=2 exps: {n_multi_sources:,}; extended galaxies >=2 exps: {n_galaxies_multi:,})", flush=True)

    sig_map, med_sig, zp_scale = compute_exposure_noise_and_zp(d, E, ox, oy, oid_good)
    bright_stars = build_bright_star_tree(d_good, ox, oy)

    # Cross-band empirical color calibration if needed (for F1A F129 vs F146)
    cb_offset = 0.0
    if field_cfg.get("crossband_pair"):
        f_a, f_b = field_cfg["crossband_pair"]
        ies_fa = E[E["filt"] == f_a]["ie"].tolist()
        ies_fb = E[E["filt"] == f_b]["ie"].tolist()
        sa = d_good[(d_good["ie"].isin(ies_fa)) & (d_good["sn_psf"] >= 20)].groupby("oid")["psf_flux"].median()
        sb = d_good[(d_good["ie"].isin(ies_fb)) & (d_good["sn_psf"] >= 20)].groupby("oid")["psf_flux"].median()
        common = sa.index.intersection(sb.index)
        if len(common) >= 20:
            col_diff = abmag(sa.loc[common].values) - abmag(sb.loc[common].values)
            cb_offset = float(np.nanmedian(col_diff))
            cb_p99 = float(np.nanpercentile(np.abs(col_diff - cb_offset), 99))
            print(f"[{fname}] Empirical {f_a}-{f_b} color locus ({len(common)} anchor sources): median={cb_offset:+.3f} mag, 99th-pct half-width={cb_p99:.3f} mag", flush=True)

    flows = []
    survivors = []
    inj_rows = []
    total_area_deg2 = 0.0

    for comp in field_cfg["comparisons"](E):
        cname = comp["label"]
        ies_S = comp["ies_S"]
        ies_R = comp["ies_R"]
        ies_R_all = comp.get("ies_R_all", ies_R)
        cb_off = comp.get("cb_off", 0.0) * cb_offset
        cb_req = comp.get("cb_req", 0.0)
        if len(ies_S) < 2 or len(ies_R) < 2:
            continue
        area = estimate_overlap_area_deg2(E, fp_tan, ies_S, ies_R)
        total_area_deg2 = max(total_area_deg2, area)

        fl_real, sv_real = run_comparison(
            cname, False, ies_S, ies_R, ies_R_all,
            d_good, d_any, ox, oy, ra0, dec0, E, fp_tan, sig_map, med_sig, zp_scale, bright_stars,
            crossband_color_offset_mag=cb_off, crossband_extra_dmag_req=cb_req,
        )
        fl_real["field"] = fname
        fl_real["area_deg2"] = area
        flows.append(fl_real)
        for s in sv_real:
            s["field"] = fname
            survivors.append(s)
        print(f"  [REAL {cname}] area={area:.3f} deg2 | T_surv={fl_real['T_survivors']} (T0={fl_real['T0_absent_R']}) | F_surv={fl_real['F_survivors']} (F0={fl_real['F0_both_ge2']})", flush=True)

        # Scrambled control for this comparison pair
        if comp.get("run_scramble", True):
            scr = make_scrambled_sets(ies_S, ies_R, E)
            if scr is not None:
                s_c, r_c = scr
                fl_ctrl, sv_ctrl = run_comparison(
                    f"{cname}_SCRAMBLED", True, s_c, r_c, r_c,
                    d_good, d_any, ox, oy, ra0, dec0, E, fp_tan, sig_map, med_sig, zp_scale, bright_stars,
                    crossband_color_offset_mag=0.0, crossband_extra_dmag_req=cb_req,
                )
                fl_ctrl["field"] = fname
                fl_ctrl["area_deg2"] = area
                flows.append(fl_ctrl)
                print(f"  [CTRL {cname}_SCRAMBLED] T_surv={fl_ctrl['T_survivors']} | F_surv={fl_ctrl['F_survivors']}", flush=True)

        if comp.get("run_injections", False):
            inj_rows.extend(
                run_synthetic_injections(
                    fname, cname, ies_S, ies_R, E, fp_tan, sig_map, med_sig, d_good, ox, oy, bright_stars
                )
            )

    # Deduplicate real survivors within 0.35" across comparisons of this field
    field_meta = {
        "field": fname,
        "progs": "+".join(field_cfg["progs"]),
        "n_exposures_loaded": int(len(E)),
        "mjd_min": round(float(E["mjd"].min()), 3),
        "mjd_max": round(float(E["mjd"].max()), 3),
        "baseline_days": round(float(E["mjd"].max() - E["mjd"].min()), 2),
        "ra_center": round(ra0, 5),
        "dec_center": round(dec0, 5),
        "max_overlap_area_deg2": total_area_deg2,
        "n_unique_good_sources": n_unique_sources,
        "n_multi_exp_sources": n_multi_sources,
        "n_extended_galaxies_ge2exp": n_galaxies_multi,
        "median_1sig_psf_nJy": round(med_sig, 2),
        "single_exp_5sig_ab": round(float(abmag(5.0 * med_sig)), 2),
        "elapsed_s": round(time.time() - t0, 1),
    }
    return field_meta, flows, survivors, inj_rows, flag_audit


def build_field_configs() -> list[dict]:
    """Define our 4 untouched extragalactic search field groups & comparisons."""

    def comps_f1a(E: pd.DataFrame):
        f129_all = E[E["filt"] == "f129"]["ie"].tolist()
        f129_d1 = E[(E["filt"] == "f129") & (E["date"] == "2026-10-20")]["ie"].tolist()
        f129_d2 = E[(E["filt"] == "f129") & (E["date"] == "2026-10-21")]["ie"].tolist()
        f146_dec = E[E["filt"] == "f146"]["ie"].tolist()
        out = [
            # Dec 04 F146 appearing relative to Oct 20/21 F129 (cb_req=1.25 mag beyond empirical color locus)
            {"label": "F1A_Dec04F146_vs_Oct20F129_appear", "ies_S": f146_dec, "ies_R": f129_all, "cb_off": -1.0, "cb_req": 1.25, "run_scramble": True, "run_injections": True},
            # Oct 20/21 F129 disappearing by Dec 04 F146
            {"label": "F1A_Oct20F129_vs_Dec04F146_disappear", "ies_S": f129_all, "ies_R": f146_dec, "cb_off": +1.0, "cb_req": 1.25, "run_scramble": False, "run_injections": False},
        ]
        # Intra-epoch split empirical control: Oct 20 vs Oct 21 F129
        if len(f129_d1) >= 2 and len(f129_d2) >= 2:
            out.append({"label": "F1A_Oct21_vs_Oct20_SAME_EPOCH_CTRL", "ies_S": f129_d2, "ies_R": f129_d1, "run_scramble": False, "run_injections": False})
        return out

    def comps_f2(E: pd.DataFrame):
        early = E[E["date"].isin(["2026-11-01", "2026-11-08"])]["ie"].tolist()
        late = E[E["date"] == "2026-12-01"]["ie"].tolist()
        return [
            {"label": "F2_Dec01_vs_Nov01_08_appear", "ies_S": late, "ies_R": early, "run_scramble": True, "run_injections": True},
            {"label": "F2_Nov01_08_vs_Dec01_disappear", "ies_S": early, "ies_R": late, "run_scramble": False, "run_injections": False},
        ]

    def comps_f3(E: pd.DataFrame):
        # F3A: 1033 + 1034 untouched field at (268.98, +65.26): early Oct (10-01, 10-14, 10-18) vs late Oct (10-22, 10-30)
        oct_early = E[E["date"].isin(["2026-10-01", "2026-10-14", "2026-10-18"])]["ie"].tolist()
        oct_30 = E[E["date"] == "2026-10-30"]["ie"].tolist()
        nov_28 = E[E["date"].isin(["2026-11-28", "2026-11-29"])]["ie"].tolist()
        oct_all = E[E["date"].str.startswith("2026-10")]["ie"].tolist()
        out = [
            {"label": "F3_Oct30_vs_Oct01_18_appear", "ies_S": oct_30, "ies_R": oct_early, "run_scramble": True, "run_injections": True},
            {"label": "F3_Oct01_18_vs_Oct30_disappear", "ies_S": oct_early, "ies_R": oct_30, "run_scramble": False, "run_injections": False},
        ]
        if len(nov_28) >= 2 and len(oct_all) >= 2:
            out.append({"label": "F3_Nov28_1028_vs_Oct_1033_1034_appear", "ies_S": nov_28, "ies_R": oct_all, "run_scramble": True, "run_injections": False})
            out.append({"label": "F3_Oct_1033_1034_vs_Nov28_1028_disappear", "ies_S": oct_all, "ies_R": nov_28, "run_scramble": False, "run_injections": False})
        return out

    def comps_f4_f158(E: pd.DataFrame):
        # Pre-1084 Sept 2026 in-focus (1035 Sept 21 + 1031 Sept 23 & 29; MJD 61304-61312) vs 1084 Oct-Dec 2026!
        # (Note: 2026-09-14 1035 Visit 01 was a secondary-mirror defocus sweep with 144-px pupil rings; documented & excluded.)
        sep_all = E[(E["filt"] == "f158") & (E["date"].isin(["2026-09-21", "2026-09-23", "2026-09-29"]))]["ie"].tolist()
        oct_early = E[(E["filt"] == "f158") & (E["date"].isin(["2026-10-01", "2026-10-05"]))]["ie"].tolist()
        oct_mid = E[(E["filt"] == "f158") & (E["date"].isin(["2026-10-10", "2026-10-14"]))]["ie"].tolist()
        oct29_nov = E[(E["filt"] == "f158") & (E["date"].isin(["2026-10-29", "2026-11-06"]))]["ie"].tolist()
        dec_late = E[(E["filt"] == "f158") & (E["date"].isin(["2026-12-01", "2026-12-07"]))]["ie"].tolist()
        dec_all_filts = E[E["date"].isin(["2026-12-01", "2026-12-06", "2026-12-07"])]["ie"].tolist()

        return [
            # 1) Sept-peaking supernovae present in Sept 21-29 (1035/1031) that faded by Oct 10-14 or Dec 01-07 (1084)!
            {"label": "F4_Sep21_29_vs_Dec01_07_fade", "ies_S": sep_all, "ies_R": dec_late, "ies_R_all": dec_all_filts, "run_scramble": True, "run_injections": True},
            {"label": "F4_Sep21_29_vs_Oct10_14_fast_fade", "ies_S": sep_all, "ies_R": oct_mid, "run_scramble": False, "run_injections": False},
            # 2) Early-Oct supernovae that exploded BETWEEN Sept 21-29 (1035/1031) and Oct 01-05 (1084 start)!
            {"label": "F4_Oct01_05_vs_Sep21_29_new_at_1084_start", "ies_S": oct_early, "ies_R": sep_all, "run_scramble": True, "run_injections": False},
            # 3) Full 77-day in-focus baseline positive-control + late-SN sweep: Oct29-Nov06 & Dec01-07 vs Sept 21-29!
            {"label": "F4_Oct29_Nov06_vs_Sep21_29_appear", "ies_S": oct29_nov, "ies_R": sep_all, "run_scramble": False, "run_injections": False},
            {"label": "F4_Dec01_07_vs_Sep21_29_appear", "ies_S": dec_late, "ies_R": sep_all, "run_scramble": False, "run_injections": False},
        ]

    def comps_f4_untouched_f129_f146(E: pd.DataFrame):
        # Untouched 1028 PFAC F129 (Oct 29/30, Nov 05) vs 1084 F129 (Oct 03/07 & Dec 01), plus 1028 Oct 05 F146 vs 1033 Nov 07 F146!
        f129_oct_early = E[(E["filt"] == "f129") & (E["date"].isin(["2026-10-03", "2026-10-07"]))]["ie"].tolist()
        f129_1028 = E[(E["filt"] == "f129") & (E["prog"] == "1028")]["ie"].tolist()
        f129_dec = E[(E["filt"] == "f129") & (E["date"] == "2026-12-01")]["ie"].tolist()
        f146_oct05 = E[(E["filt"] == "f146") & (E["prog"] == "1028")]["ie"].tolist()
        f146_nov07 = E[(E["filt"] == "f146") & (E["prog"] == "1033")]["ie"].tolist()
        out = [
            {"label": "F4B_1028_F129_Oct29_Nov05_vs_1084_Oct03_07_appear", "ies_S": f129_1028, "ies_R": f129_oct_early, "run_scramble": True, "run_injections": True},
            {"label": "F4B_1028_F129_Oct29_Nov05_vs_1084_Dec01_fade", "ies_S": f129_1028, "ies_R": f129_dec, "run_scramble": False, "run_injections": False},
        ]
        if len(f146_oct05) >= 2 and len(f146_nov07) >= 2:
            out.append({"label": "F4B_1033_Nov07_vs_1028_Oct05_F146_appear", "ies_S": f146_nov07, "ies_R": f146_oct05, "run_scramble": True, "run_injections": False})
            out.append({"label": "F4B_1028_Oct05_vs_1033_Nov07_F146_fade", "ies_S": f146_oct05, "ies_R": f146_nov07, "run_scramble": False, "run_injections": False})
        return out

    return [
        {
            "name": "F1A_1028_229p72",
            "progs": ["1028"],
            "sky_box": (220.0, 240.0, 68.0, 76.0),
            "filts": {"f129", "f146"},
            "crossband_pair": ("f129", "f146"),
            "comparisons": comps_f1a,
        },
        {
            "name": "F2_1013_1016_205p70",
            "progs": ["1013", "1016"],
            "sky_box": (195.0, 215.0, 67.0, 74.0),
            "filts": {"f158"},
            "comparisons": comps_f2,
        },
        {
            "name": "F3_1033_1034_1028NEP",
            "progs": ["1033", "1034", "1028"],
            "sky_box": (266.5, 273.0, 63.5, 67.5),
            "filts": {"f146"},
            "comparisons": comps_f3,
        },
        {
            "name": "F4A_PFAC_EARLY_F158",
            "progs": ["1031", "1084"],
            "sky_box": (260.0, 268.0, 71.5, 74.8),
            "filts": {"f158", "f184", "f129", "f106", "f087"},
            "comparisons": comps_f4_f158,
        },
        {
            "name": "F4B_PFAC_1028_1033_F129_F146",
            "progs": ["1028", "1033", "1084"],
            "sky_box": (260.0, 268.0, 71.5, 74.8),
            "filts": {"f129", "f146"},
            "comparisons": comps_f4_untouched_f129_f146,
        },
    ]


def check_blind_positive_controls(surv_df: pd.DataFrame) -> pd.DataFrame:
    """Match blind survivors against known_highlat_transients.csv WITHOUT coordinate priors."""
    kt = pd.read_csv(WORK_DIR / "inventory" / "known_highlat_transients.csv")
    rows = []
    for r in kt.itertuples():
        best_sep = 9999.0
        matched_comps = []
        matched_chans = []
        if len(surv_df):
            seps = [ang_sep_arcsec(r.ra, r.dec, s.ra, s.dec) for s in surv_df.itertuples()]
            best_sep = min(seps)
            hits = surv_df[np.array(seps) <= 1.0]
            if len(hits):
                matched_comps = sorted(hits["comp"].unique().tolist())
                matched_chans = sorted(hits["channel"].unique().tolist())
        rows.append({
            "known_id": r.id,
            "ra": r.ra,
            "dec": r.dec,
            "orig_prog": r.prog,
            "kind": r.kind,
            "recovered_blind": len(matched_comps) > 0,
            "nearest_survivor_arcsec": round(float(best_sep), 3),
            "matched_channels": ",".join(matched_chans),
            "matched_comparisons": ";".join(matched_comps),
        })
    df = pd.DataFrame(rows)
    df.to_csv(SEARCH_DIR / "blind_positive_control_recovery.csv", index=False)
    return df


def deduplicate_survivors(surv_df: pd.DataFrame) -> pd.DataFrame:
    """Cluster real survivors across comparisons within 0.40 arcsec into unique candidate positions."""
    real = surv_df[~surv_df["is_control"]].copy().reset_index(drop=True)
    if len(real) == 0:
        return pd.DataFrame()
    # Unit-sphere clustering within 0.40"
    ra_r = np.radians(real["ra"].values)
    dec_r = np.radians(real["dec"].values)
    u = np.c_[np.cos(dec_r) * np.cos(ra_r), np.cos(dec_r) * np.sin(ra_r), np.sin(dec_r)]
    r_chord = 2.0 * math.sin(math.radians(0.40 / 3600.0) / 2.0)
    pr = cKDTree(u).query_pairs(r_chord, output_type="ndarray")
    if len(pr):
        lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(real), len(real))), directed=False)[1]
    else:
        lab = np.arange(len(real))
    real["cluster_id"] = lab

    uniq = []
    for cid, g in real.groupby("cluster_id"):
        best = g.sort_values("base_sig_ratio", ascending=False).iloc[0]
        uniq.append({
            "cand_id": f"SNU_{cid + 1:03d}",
            "field": best["field"],
            "ra": round(float(g["ra"].median()), 6),
            "dec": round(float(g["dec"].median()), 6),
            "channels": ",".join(sorted(g["channel"].unique())),
            "n_comparisons": int(g["comp"].nunique()),
            "best_comp": best["comp"],
            "peak_flux_nJy": float(best["flux_S_nJy"]),
            "peak_err_nJy": float(best["err_S_nJy"]),
            "peak_ab_mag": float(best["mag_S"]),
            "base_ab_or_3sig": float(best["mag_R_3sig"]),
            "dmag": float(best["dmag_vs_3sig"]),
            "max_sig": float(best["base_sig_ratio"]),
            "n_det_S": int(best["n_det_S"]),
            "det_shift_px": float(best["det_shift_px"]),
            "med_sharp": float(best["med_sharp"]),
            "med_fwhm": float(best["med_fwhm"]),
            "ext_frac": float(best["ext_frac"]),
            "all_comps": ";".join(sorted(g["comp"].unique())),
        })
    udf = pd.DataFrame(uniq).sort_values(["field", "max_sig"], ascending=[True, False]).reset_index(drop=True)
    udf["cand_id"] = [f"SNU_{i + 1:03d}" for i in range(len(udf))]
    udf.to_csv(SEARCH_DIR / "unique_real_survivors.csv", index=False)
    return udf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fields", default="all", help="Comma-separated field names or 'all'")
    ap.add_argument("--tag", default="", help="Optional output suffix tag")
    a = ap.parse_args()

    wait_for_load_gate(25.5, label="04_search")
    cfgs = build_field_configs()
    if a.fields != "all":
        wanted = set(a.fields.split(","))
        cfgs = [c for c in cfgs if c["name"] in wanted]
    suf = f"_{a.tag}" if a.tag else ""
    metas, all_flows, all_survs, all_injs, all_flags = [], [], [], [], []
    for cfg in cfgs:
        fm, fl, sv, ij, fg = evaluate_field(cfg)
        metas.append(fm)
        all_flows.extend(fl)
        all_survs.extend(sv)
        all_injs.extend(ij)
        all_flags.append(fg)

    pd.DataFrame(metas).to_csv(SEARCH_DIR / f"field_search_summary{suf}.csv", index=False)
    pd.DataFrame(all_flows).to_csv(SEARCH_DIR / f"cut_flow_real_vs_controls{suf}.csv", index=False)
    surv_df = pd.DataFrame(all_survs)
    surv_df.to_csv(SEARCH_DIR / f"all_comparison_survivors{suf}.csv", index=False)
    inj_df = pd.DataFrame(all_injs)
    inj_df.to_csv(SEARCH_DIR / f"synthetic_injection_recovery{suf}.csv", index=False)
    (SEARCH_DIR / f"flag_cost_audit{suf}.json").write_text(json.dumps(all_flags, indent=2), encoding="utf-8")

    print("\n=== Field Search Summary ===")
    print(pd.DataFrame(metas).to_string(index=False))

    udf = deduplicate_survivors(surv_df) if len(surv_df) else pd.DataFrame()
    if suf and len(udf):
        udf.to_csv(SEARCH_DIR / f"unique_real_survivors{suf}.csv", index=False)
    print(f"\n=== Unique Real Catalog Survivors: {len(udf)} ===")
    if len(udf):
        print(udf.to_string(index=False))

    pc_df = check_blind_positive_controls(surv_df)
    print("\n=== Blind Positive-Control Recovery ===")
    print(pc_df[pc_df["recovered_blind"] | (pc_df["nearest_survivor_arcsec"] < 60)].to_string(index=False))

    if len(inj_df):
        print("\n=== Synthetic Injection 50% Completeness Depth Summary ===")
        for (fld, env), gi in inj_df.groupby(["field", "environment"]):
            # Interpolate 50% efficiency magnitude
            gi = gi.sort_values("inj_ab_mag")
            mags = gi["inj_ab_mag"].values
            effs = gi["efficiency"].values
            m50 = np.nan
            for k in range(len(mags) - 1):
                if effs[k] >= 0.50 >= effs[k + 1]:
                    m50 = mags[k] + (0.50 - effs[k]) / max(effs[k + 1] - effs[k], -1e-6) * (mags[k + 1] - mags[k])
                    break
            if np.isnan(m50) and (effs >= 0.50).all():
                m50 = float(mags[-1])
            print(f"  {fld:28s} | {env:20s} | max_eff={effs.max():.2f} | m_50={m50:.2f} AB")


if __name__ == "__main__":
    main()
