#!/usr/bin/env python3
"""Build family-L sky-cell master source catalogues, metadata tables, and 24x24
overlap-weighted sky-area coverage grids for:
  - 1089 (from local read-only cached sky-cell parquets if available, else public S3;
          7-band NGC 1433 background prefixes 053m50, 056m46, 057m50, excluding R < 4.5' of NGC 1433)
  - 1023 (from public S3; 8-band high-|b| prefixes 205p50, 209p50, 220p53)
  - 1009 (from public S3; 8-band high-|b| prefixes 075m57, 243p53, 245p57, 248p53, 253p34, 256p34)
  - 1093 (from public S3; 8-band high-|b| prefixes 253p34, 256p34)
Also computes exact overlap-weighted searchable area grids for 1084, 1062, and 1020
from their cached read-only cell catalogues/metadata.

Identifies family-L cells (code_version 1.2.0, east-left) on the first catalogue header
of each cell and skips mirrored family-R cells prior to full fetch, cutting I/O in half
and writing zero intermediate per-cell parquet dumps (< 250 MB retained disk).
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
from concurrent.futures import ThreadPoolExecutor
import glob
import io
import math
import pathlib
import re
import sys
import time
import warnings

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import requests
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

warnings.simplefilter("ignore")
pa.set_cpu_count(1)
pa.set_io_thread_count(1)

HERE = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT = pathlib.Path(os.environ.get("ROMAN_SKY_ROOT", str(HERE.parents[2])))
WORK = HERE.parent / "work"
BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "roman-agy-research/1.0"}

ORDER = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
PS_DEG = 0.055 / 3600.0
SEED_SN = 5.0
LINK_PX = 3.0
MATCH_PX = 4.5
BLUE_VETO_PX = 0.60 / 0.055  # 10.91 px = 0.60 arcsec
EDGE_PX = 100
NG = 24
TILE_DEG2 = (4800 * 0.055 / 3600.0) ** 2

PROG_PREFIXES: dict[str, set[str] | None] = {
    "1089": {"053m50", "056m46", "057m50"},
    "1023": {"205p50", "209p50", "220p53"},
    "1009": {"075m57", "243p53", "245p57", "248p53", "253p34", "256p34"},
    "1093": {"253p34", "256p34"},
}

NGC1433_RA = 55.5065
NGC1433_DEC = -47.2219
NGC1433_RAD_ARCSEC = 4.5 * 60.0  # 270 arcsec


def ang_sep_arcsec_vec(ra1: np.ndarray, dec1: np.ndarray, ra0: float, dec0: float) -> np.ndarray:
    a1 = np.radians(ra1)
    d1 = np.radians(dec1)
    a0 = math.radians(ra0)
    d0 = math.radians(dec0)
    s = np.sin((d1 - d0) / 2.0) ** 2 + np.cos(d1) * math.cos(d0) * np.sin((a1 - a0) / 2.0) ** 2
    return np.degrees(2.0 * np.arcsin(np.clip(np.sqrt(s), 0.0, 1.0))) * 3600.0


def cell_family_from_wcs(ra_ref: float, dec_ref: float, x_ref: float, ra_c: float, dec_c: float) -> str:
    a0, d0 = math.radians(ra_ref), math.radians(dec_ref)
    a, d = math.radians(ra_c), math.radians(dec_c)
    cosc = math.sin(d0) * math.sin(d) + math.cos(d0) * math.cos(d) * math.cos(a - a0)
    xi = math.degrees(math.cos(d) * math.sin(a - a0) / cosc) / PS_DEG
    if abs(x_ref - xi - 2499.5) < 3.0:
        return "L"
    if abs(x_ref + xi - 2499.5) < 3.0:
        return "R"
    return "?"


def pix2sky_tan(ra_ref: float, dec_ref: float, x_ref: float, y_ref: float, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    a0, d0 = math.radians(ra_ref), math.radians(dec_ref)
    xi = -np.radians((np.asarray(x, float) - x_ref) * PS_DEG)
    eta = np.radians((np.asarray(y, float) - y_ref) * PS_DEG)
    den = math.cos(d0) - eta * math.sin(d0)
    a = a0 + np.arctan2(xi, den)
    d = np.arctan2((math.sin(d0) + eta * math.cos(d0)) * np.cos(a - a0), den)
    return np.degrees(a) % 360.0, np.degrees(d)


def sky2pix_tan(ra_ref: float, dec_ref: float, x_ref: float, y_ref: float, ra: np.ndarray, dec: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    a0, d0 = math.radians(ra_ref), math.radians(dec_ref)
    a, d = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    cosc = math.sin(d0) * np.sin(d) + math.cos(d0) * np.cos(d) * np.cos(a - a0)
    xi = np.cos(d) * np.sin(a - a0) / cosc
    eta = (math.cos(d0) * np.sin(d) - math.sin(d0) * np.cos(d) * np.cos(a - a0)) / cosc
    return x_ref - np.degrees(xi) / PS_DEG, y_ref + np.degrees(eta) / PS_DEG


def fetch_bytes(sess: requests.Session, key: str) -> bytes:
    last_err = None
    for attempt in range(5):
        try:
            r = sess.get(BUCKET + key, timeout=180)
            r.raise_for_status()
            return r.content
        except Exception as exc:
            last_err = exc
            time.sleep(1.0 + attempt)
    raise RuntimeError(f"Failed fetching {key}: {last_err}")


def parse_cat_bytes(raw: bytes, key: str, cell: str, visit: str, filt: str) -> tuple[pd.DataFrame, dict]:
    t = pq.read_table(io.BytesIO(raw))
    md = {
        a.decode(): b.decode()
        for a, b in (t.schema.metadata or {}).items()
        if a.startswith(b"roman.meta") and len(b) < 300
    }
    names = set(t.schema.names)
    cols_f64 = ["ra", "dec"]
    cols_f32 = [
        "x_centroid", "y_centroid", "fwhm", "fluxfrac_radius_50",
        "aper02_flux", "aper02_flux_err", "aper04_flux", "aper04_flux_err",
        "psf_flux",
    ]
    cols_oth = ["is_extended", "image_flags"]
    d = {}
    for c in cols_f64:
        d[c] = t.column(c).to_numpy(zero_copy_only=False).astype("f8")
    for c in cols_f32:
        d[c] = t.column(c).to_numpy(zero_copy_only=False).astype("f4") if c in names else np.full(t.num_rows, np.nan, "f4")
    for c in cols_oth:
        d[c] = t.column(c).to_numpy(zero_copy_only=False) if c in names else np.zeros(t.num_rows, "i4")
    df = pd.DataFrame(d)
    df["visit"] = visit
    df["filt"] = filt
    mrow = {
        "cell": cell,
        "visit": visit,
        "filt": filt,
        "nsrc": t.num_rows,
        "exptime": float(md.get("roman.meta.coadd_info.exposure_time") or 0.0),
        "t_first": md.get("roman.meta.coadd_info.time_first", ""),
        "t_last": md.get("roman.meta.coadd_info.time_last", ""),
        "t_mean": md.get("roman.meta.coadd_info.time_mean", ""),
        "x_ref": float(md.get("roman.meta.wcsinfo.x_ref") or 2499.5),
        "y_ref": float(md.get("roman.meta.wcsinfo.y_ref") or 2499.5),
        "ra_ref": float(md.get("roman.meta.wcsinfo.ra_ref") or 0.0),
        "dec_ref": float(md.get("roman.meta.wcsinfo.dec_ref") or 0.0),
        "ra_c": float(md.get("roman.meta.wcsinfo.ra") or 0.0),
        "dec_c": float(md.get("roman.meta.wcsinfo.dec") or 0.0),
        "key": key,
    }
    return df, mrow


def build_cell_master_and_grid(
    prog: str,
    cell: str,
    D: pd.DataFrame,
    cell_meta: list[dict],
) -> tuple[pd.DataFrame | None, dict]:
    """Process one family-L sky cell into its master source table + 24x24 area grid dict."""
    D = D[np.isfinite(D["x_centroid"]) & np.isfinite(D["y_centroid"])].reset_index(drop=True)
    mjd_map = {}
    expt_map = {}
    for r in cell_meta:
        try:
            tm = pd.to_datetime(r["t_mean"]).to_julian_date() - 2400000.5 if r["t_mean"] else np.nan
        except Exception:
            tm = np.nan
        mjd_map[(r["visit"], r["filt"])] = tm
        expt_map[(r["visit"], r["filt"])] = float(r["exptime"])

    g1 = 100.0 + (np.arange(NG) + 0.5) * 4800.0 / NG
    gx, gy = [a.ravel() for a in np.meshgrid(g1, g1)]
    w0 = cell_meta[0]
    gra, gdec = pix2sky_tan(w0["ra_ref"], w0["dec_ref"], w0["x_ref"], w0["y_ref"], gx, gy)
    gdict: dict[str, np.ndarray] = {
        "cell": np.repeat(cell, len(gx)),
        "x": gx,
        "y": gy,
        "ra": gra,
        "dec": gdec,
    }
    for f in ORDER:
        gdict["n_" + f] = np.zeros(len(gx), dtype="i2")
        gdict["t_" + f] = np.zeros(len(gx), dtype="f4")

    # Exclude NGC 1433 bright interior (R < 4.5') in program 1089
    if prog == "1089":
        g_keep = ang_sep_arcsec_vec(gra, gdec, NGC1433_RA, NGC1433_DEC) >= NGC1433_RAD_ARCSEC
    else:
        g_keep = np.ones(len(gx), dtype=bool)
    gdict["keep_mask"] = g_keep

    for (visit, filt), g in D.groupby(["visit", "filt"], sort=False):
        if filt not in ORDER or len(g) < 3:
            continue
        rcov = float(np.clip(math.sqrt(8.0 * 2.5e7 / (math.pi * len(g))), 6.0 / 0.055, 20.0 / 0.055))
        tr = cKDTree(g[["x_centroid", "y_centroid"]].to_numpy("f8"))
        cov_g = (tr.query_ball_point(np.c_[gx, gy], rcov, return_length=True) >= 2) & g_keep
        gdict["n_" + filt] += cov_g.astype("i2")
        gdict["t_" + filt] += (cov_g * expt_map.get((visit, filt), 0.0)).astype("f4")

    if len(D) == 0:
        return None, gdict

    with np.errstate(divide="ignore", invalid="ignore"):
        D["sn2"] = D["aper02_flux"] / D["aper02_flux_err"]
    seed_mask = (
        D["filt"].isin(ORDER)
        & (D["sn2"] >= SEED_SN)
        & (D["x_centroid"] >= EDGE_PX)
        & (D["x_centroid"] < 5000 - EDGE_PX)
        & (D["y_centroid"] >= EDGE_PX)
        & (D["y_centroid"] < 5000 - EDGE_PX)
    )
    if prog == "1089":
        seed_mask &= ang_sep_arcsec_vec(D["ra"].to_numpy("f8"), D["dec"].to_numpy("f8"), NGC1433_RA, NGC1433_DEC) >= NGC1433_RAD_ARCSEC

    seed = D[seed_mask]
    if len(seed) < 1:
        return None, gdict

    xy = seed[["x_centroid", "y_centroid"]].to_numpy("f8")
    pr = cKDTree(xy).query_pairs(LINK_PX, output_type="ndarray")
    n = len(xy)
    if len(pr) > 0:
        nc, lab = connected_components(
            coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(n, n)),
            directed=False,
        )
    else:
        nc, lab = n, np.arange(n)

    w = np.clip(seed["sn2"].to_numpy("f8"), 1.0, 50.0) ** 2
    sw = np.bincount(lab, w, nc)
    mx = np.bincount(lab, w * xy[:, 0], nc) / sw
    my = np.bincount(lab, w * xy[:, 1], nc) / sw
    mra = np.bincount(lab, w * seed["ra"].to_numpy("f8"), nc) / sw
    mdec = np.bincount(lab, w * seed["dec"].to_numpy("f8"), nc) / sw

    M = pd.DataFrame({
        "prog": prog,
        "cell": cell,
        "x": mx,
        "y": my,
        "ra": mra,
        "dec": mdec,
        "nseed": np.bincount(lab, minlength=nc),
    })
    mxy = np.c_[mx, my]

    acc = {
        f: {
            "ncov": np.zeros(nc, "i2"),
            "ndet": np.zeros(nc, "i2"),
            "nsn5": np.zeros(nc, "i2"),
            "nb6": np.zeros(nc, "i2"),  # count of S/N>=4 detections within 0.6'' (blue neighbour veto!)
            "sw2": np.zeros(nc, "f8"),
            "sf2": np.zeros(nc, "f8"),
            "sw4": np.zeros(nc, "f8"),
            "sf4": np.zeros(nc, "f8"),
            "snmax": np.zeros(nc, "f4"),
            "t0": np.full(nc, np.inf),
            "t1": np.full(nc, -np.inf),
            "tc0": np.full(nc, np.inf),
            "tc1": np.full(nc, -np.inf),
            "expcov": np.zeros(nc, "f8"),
            "r50": np.zeros(nc, "f8"),
            "fw": np.zeros(nc, "f8"),
            "ext": np.zeros(nc, "f8"),
            "swt": np.zeros(nc, "f8"),
            "psf": np.zeros(nc, "f8"),
            "flag": np.zeros(nc, "i4"),
        }
        for f in ORDER
    }

    for (visit, filt), g in D.groupby(["visit", "filt"], sort=False):
        if filt not in acc or len(g) < 3:
            continue
        a = acc[filt]
        gxy = g[["x_centroid", "y_centroid"]].to_numpy("f8")
        tr = cKDTree(gxy)
        rcov = float(np.clip(math.sqrt(8.0 * 2.5e7 / (math.pi * len(g))), 6.0 / 0.055, 20.0 / 0.055))
        cov = tr.query_ball_point(mxy, rcov, return_length=True) >= 2
        tm = mjd_map.get((visit, filt), np.nan)
        a["ncov"] += cov
        a["expcov"] += cov * expt_map.get((visit, filt), 0.0)
        a["tc0"] = np.where(cov, np.minimum(a["tc0"], tm), a["tc0"])
        a["tc1"] = np.where(cov, np.maximum(a["tc1"], tm), a["tc1"])

        # Check 0.60'' neighbour detections at S/N >= 4.0
        g_sn4 = g[g["sn2"] >= 4.0]
        if len(g_sn4) > 0:
            d_nb, _ = cKDTree(g_sn4[["x_centroid", "y_centroid"]].to_numpy("f8")).query(mxy, distance_upper_bound=BLUE_VETO_PX)
            a["nb6"] += np.isfinite(d_nb).astype("i2")

        dist, idx_g = tr.query(mxy, distance_upper_bound=MATCH_PX)
        ok = np.isfinite(dist)
        j = idx_g[ok]
        f2 = g["aper02_flux"].to_numpy("f8")[j]
        e2 = g["aper02_flux_err"].to_numpy("f8")[j]
        f4 = g["aper04_flux"].to_numpy("f8")[j]
        e4 = g["aper04_flux_err"].to_numpy("f8")[j]
        good = np.isfinite(f2) & np.isfinite(e2) & (e2 > 0) & np.isfinite(f4) & np.isfinite(e4) & (e4 > 0)
        idx = np.where(ok)[0][good]
        f2, e2, f4, e4, j = f2[good], e2[good], f4[good], e4[good], j[good]
        a["ndet"][idx] += 1
        a["sw2"][idx] += 1.0 / (e2 ** 2)
        a["sf2"][idx] += f2 / (e2 ** 2)
        a["sw4"][idx] += 1.0 / (e4 ** 2)
        a["sf4"][idx] += f4 / (e4 ** 2)
        sn = (f2 / e2).astype("f4")
        a["snmax"][idx] = np.maximum(a["snmax"][idx], sn)
        a["nsn5"][idx] += (sn >= 5.0)
        a["t0"][idx] = np.minimum(a["t0"][idx], tm)
        a["t1"][idx] = np.maximum(a["t1"][idx], tm)
        wt = 1.0 / (e2 ** 2)
        a["swt"][idx] += wt
        a["r50"][idx] += wt * np.nan_to_num(g["fluxfrac_radius_50"].to_numpy("f8")[j])
        a["fw"][idx] += wt * np.nan_to_num(g["fwhm"].to_numpy("f8")[j])
        a["ext"][idx] += wt * np.nan_to_num(g["is_extended"].to_numpy("f8")[j])
        a["psf"][idx] += wt * np.nan_to_num(g["psf_flux"].to_numpy("f8")[j])
        a["flag"][idx] |= g["image_flags"].to_numpy("i8")[j].astype("i4")

    for f in ORDER:
        a = acc[f]
        if a["ncov"].max() == 0:
            continue
        with np.errstate(divide="ignore", invalid="ignore"):
            M["ncov_" + f] = a["ncov"]
            M["ndet_" + f] = a["ndet"]
            M["nsn5_" + f] = a["nsn5"]
            M["nb6_" + f] = a["nb6"]
            M["exp_" + f] = a["expcov"].astype("f4")
            M["f2_" + f] = (a["sf2"] / a["sw2"]).astype("f4")
            M["e2_" + f] = (1.0 / np.sqrt(a["sw2"])).astype("f4")
            M["f4_" + f] = (a["sf4"] / a["sw4"]).astype("f4")
            M["e4_" + f] = (1.0 / np.sqrt(a["sw4"])).astype("f4")
            M["snmax_" + f] = a["snmax"]
            M["t0_" + f] = a["t0"]
            M["t1_" + f] = a["t1"]
            M["tc0_" + f] = a["tc0"]
            M["tc1_" + f] = a["tc1"]
            M["r50_" + f] = (a["r50"] / a["swt"]).astype("f4")
            M["fwhm_" + f] = (a["fw"] / a["swt"]).astype("f4")
            M["ext_" + f] = (a["ext"] / a["swt"]).astype("f4")
            M["psf_" + f] = (a["psf"] / a["swt"]).astype("f4")
            M["flag_" + f] = a["flag"]
    return M, gdict


def summarize_area_grid(prog: str, grid_rows: list[dict], cell_wcs_df: pd.DataFrame) -> pd.DataFrame:
    """Apply multi-cell projection-overlap 1/mult weighting and compute searchable areas."""
    G = pd.concat([pd.DataFrame(g) for g in grid_rows], ignore_index=True)
    C = cell_wcs_df.drop_duplicates("cell").set_index("cell")
    med_cd = math.cos(math.radians(float(C["dec_c"].median())))
    ctree = cKDTree(np.c_[C["ra_c"].to_numpy("f8") * med_cd, C["dec_c"].to_numpy("f8")])

    mult = np.ones(len(G), dtype="f8")
    for cell, idx in G.groupby("cell").groups.items():
        c = C.loc[cell]
        near = ctree.query_ball_point([float(c["ra_c"]) * med_cd, float(c["dec_c"])], 0.14)
        ra_sub = G.loc[idx, "ra"].to_numpy("f8")
        dec_sub = G.loc[idx, "dec"].to_numpy("f8")
        m_sub = np.ones(len(idx), dtype="f8")
        for j in near:
            o = C.index[j]
            if o == cell:
                continue
            oc = C.loc[o]
            ox, oy = sky2pix_tan(float(oc["ra_ref"]), float(oc["dec_ref"]), float(oc["x_ref"]), float(oc["y_ref"]), ra_sub, dec_sub)
            m_sub += ((ox >= 100.0) & (ox < 4900.0) & (oy >= 100.0) & (oy < 4900.0)).astype("f8")
        mult[idx] = m_sub
    G["w"] = np.where(G["keep_mask"], 1.0 / mult, 0.0)

    area_dir = WORK / "areas"
    area_dir.mkdir(parents=True, exist_ok=True)
    G.to_parquet(area_dir / f"area_grid_{prog}.parquet", index=False)

    a1 = TILE_DEG2 / (NG ** 2)
    out = []
    have = [f for f in ORDER if ("n_" + f in G) and (G["n_" + f] > 0).any()]
    for f in have:
        k = (G["n_" + f] > 0) & G["keep_mask"]
        t = G.loc[k, "t_" + f]
        out.append({
            "prog": prog,
            "subset": f"band_{f}",
            "area_deg2": round(float(G.loc[k, "w"].sum() * a1), 4),
            "exp_median_s": round(float(t.median()), 1) if len(t) else 0.0,
            "nvisit_median": round(float(G.loc[k, "n_" + f].median()), 1) if len(t) else 0.0,
        })
    for D in ("f106", "f129"):
        if D not in have:
            continue
        red = [f for f in have if ORDER.index(f) > ORDER.index(D)]
        blue = [f for f in have if ORDER.index(f) <= ORDER.index(D)]
        k_drop = (G["n_" + D] > 0) & (np.array([G["n_" + f] > 0 for f in red]).sum(axis=0) >= 2) & G["keep_mask"]
        k_allblue = k_drop & np.array([G["n_" + b] > 0 for b in blue]).all(axis=0)
        out.append({
            "prog": prog,
            "subset": f"chanA_{D}_drop_2red",
            "area_deg2": round(float(G.loc[k_drop, "w"].sum() * a1), 4),
            "exp_median_s": round(float(G.loc[k_drop, "t_" + D].median()), 1) if k_drop.any() else 0.0,
            "nvisit_median": round(float(G.loc[k_drop, "n_" + D].median()), 1) if k_drop.any() else 0.0,
        })
        out.append({
            "prog": prog,
            "subset": f"chanA_{D}_drop_allblue_2red",
            "area_deg2": round(float(G.loc[k_allblue, "w"].sum() * a1), 4),
            "exp_median_s": round(float(G.loc[k_allblue, "t_" + D].median()), 1) if k_allblue.any() else 0.0,
            "nvisit_median": round(float(G.loc[k_allblue, "n_" + D].median()), 1) if k_allblue.any() else 0.0,
        })
    # Channel B searchable area (F087 + F106 + F158 + F184 [+ F213 if present])
    req_b = [f for f in ("f087", "f106", "f158", "f184") if f in have]
    if len(req_b) == 4:
        kb = np.array([G["n_" + f] > 0 for f in req_b]).all(axis=0) & G["keep_mask"]
        out.append({
            "prog": prog,
            "subset": "chanB_balmer_f087_to_f184",
            "area_deg2": round(float(G.loc[kb, "w"].sum() * a1), 4),
            "exp_median_s": round(float(G.loc[kb, "t_f184"].median()), 1) if kb.any() else 0.0,
            "nvisit_median": round(float(G.loc[kb, "n_f184"].median()), 1) if kb.any() else 0.0,
        })
        if "f213" in have:
            kb2 = kb & (G["n_f213"] > 0)
            out.append({
                "prog": prog,
                "subset": "chanB_balmer_with_f213",
                "area_deg2": round(float(G.loc[kb2, "w"].sum() * a1), 4),
                "exp_median_s": round(float(G.loc[kb2, "t_f213"].median()), 1) if kb2.any() else 0.0,
                "nvisit_median": round(float(G.loc[kb2, "n_f213"].median()), 1) if kb2.any() else 0.0,
            })
    df_area = pd.DataFrame(out)
    df_area.to_csv(area_dir / f"area_{prog}.csv", index=False)
    return df_area


def run_from_local_cache_1089() -> None:
    """Build 1089 master & area from read-only cached work/highz/cat/1089/ if present."""
    cat_dir = PROJECT_ROOT / "work" / "highz" / "cat" / "1089"
    if not cat_dir.exists():
        run_from_s3("1089", max_vis_per_filt=8)
        return
    ms = glob.glob(str(cat_dir / "meta_*.csv"))
    meta_all = pd.concat([pd.read_csv(f) for f in ms], ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
    meta_all["visit"] = meta_all["visit"].astype(str)
    meta_all["filt"] = meta_all["filt"].astype(str)
    prefs = PROG_PREFIXES["1089"]
    meta_all = meta_all[meta_all["cell"].str[:6].isin(prefs)].copy()

    # Determine family L cells
    cell_fam = {}
    for cell, g in meta_all.groupby("cell"):
        r0 = g.iloc[0]
        cell_fam[cell] = cell_family_from_wcs(float(r0.ra_ref), float(r0.dec_ref), float(r0.x_ref), float(r0.ra_c), float(r0.dec_c))
    l_cells = sorted([c for c, fm in cell_fam.items() if fm == "L"])
    print(f"[1089] local cache: {len(l_cells)} family-L cells in 7-band prefixes {sorted(prefs)}", flush=True)

    meta_l = meta_all[meta_all["cell"].isin(l_cells)].copy()
    (WORK / "cat_meta").mkdir(parents=True, exist_ok=True)
    meta_l.to_csv(WORK / "cat_meta" / "1089_meta.csv", index=False)

    masters = []
    grids = []
    for ic, cell in enumerate(l_cells):
        p_cell = cat_dir / f"{cell}.parquet"
        if not p_cell.exists():
            continue
        D = pd.read_parquet(p_cell)
        D["visit"] = D["visit"].astype(str)
        D["filt"] = D["filt"].astype(str)
        cmeta = meta_l[meta_l["cell"] == cell].to_dict("records")
        M, gd = build_cell_master_and_grid("1089", cell, D, cmeta)
        grids.append(gd)
        if M is not None:
            masters.append(M)
        if (ic + 1) % 30 == 0 or ic == len(l_cells) - 1:
            print(f"[1089] {ic+1}/{len(l_cells)} cells processed", flush=True)

    (WORK / "master").mkdir(parents=True, exist_ok=True)
    df_m = pd.concat(masters, ignore_index=True)
    df_m.to_parquet(WORK / "master" / "1089_0.parquet", index=False)
    df_a = summarize_area_grid("1089", grids, meta_l)
    print(f"[1089] saved {len(df_m)} master sources. Area summary:\n{df_a.to_string(index=False)}", flush=True)


def run_from_s3(prog: str, max_vis_per_filt: int = 6, io_threads: int = 6) -> None:
    """Stream family-L sky-cell L4 parquets from public S3 and build master + area grid."""
    out_m = WORK / "master" / f"{prog}_0.parquet"
    if out_m.exists() and (WORK / "areas" / f"area_{prog}.csv").exists():
        print(f"[{prog}] master and area already built at {out_m}; skipping.", flush=True)
        return

    prefs = PROG_PREFIXES.get(prog)
    pat = re.compile(rf"^roman/public/{prog}/L4/r\d{{5}}_p_v(\d{{14}})_(\d{{3}}[mp]\d{{2}}x\d+y\d+)_(f\d{{3}})_cat\.parquet$")
    groups: dict[str, list[tuple[str, str, str]]] = collections.defaultdict(list)
    with open(PROJECT_ROOT / "data" / "index" / "keys.tsv", "r", encoding="utf-8") as fh:
        prefix_str = f"roman/public/{prog}/L4/r"
        for ln in fh:
            if not ln.startswith(prefix_str):
                continue
            k = ln.split("\t")[0]
            m = pat.match(k)
            if m:
                vis, cell, filt = m.groups()
                if prefs is None or cell[:6] in prefs:
                    groups[cell].append((k, vis, filt))

    all_cells = sorted(groups.keys())
    print(f"[{prog}] found {len(all_cells)} candidate sky cells (L+R) in prefixes {prefs}", flush=True)

    sess = requests.Session()
    sess.headers.update(UA)
    masters = []
    grids = []
    meta_rows = []
    n_fam_l = 0
    n_fam_r = 0
    t0 = time.time()

    with ThreadPoolExecutor(max_workers=io_threads) as ex:
        for ic, cell in enumerate(all_cells):
            items = groups[cell]
            # Require at least 6 distinct filters in this cell
            filts_here = {it[2] for it in items}
            if len(filts_here) < 6:
                continue
            # Probe first catalogue to check family L vs R before downloading all visits!
            k0, v0, f0 = items[0]
            raw0 = fetch_bytes(sess, k0)
            df0, mr0 = parse_cat_bytes(raw0, k0, cell, v0, f0)
            fam = cell_family_from_wcs(mr0["ra_ref"], mr0["dec_ref"], mr0["x_ref"], mr0["ra_c"], mr0["dec_c"])
            if fam != "L":
                n_fam_r += 1
                continue
            n_fam_l += 1

            # Group remaining items by filter and cap at max_vis_per_filt visits per filter
            by_f: dict[str, list[tuple[str, str, str]]] = collections.defaultdict(list)
            for it in items[1:]:
                by_f[it[2]].append(it)
            keep_rest = []
            # Count f0 already fetched
            for flt, lst in by_f.items():
                cap = max_vis_per_filt - (1 if flt == f0 else 0)
                if cap > 0:
                    keep_rest.extend(sorted(lst)[:cap])

            raws = list(ex.map(lambda it: fetch_bytes(sess, it[0]), keep_rest))
            dfs = [df0]
            cmeta = [mr0]
            for (k_i, v_i, f_i), raw_i in zip(keep_rest, raws):
                df_i, mr_i = parse_cat_bytes(raw_i, k_i, cell, v_i, f_i)
                dfs.append(df_i)
                cmeta.append(mr_i)
            meta_rows.extend(cmeta)
            D = pd.concat(dfs, ignore_index=True)
            M, gd = build_cell_master_and_grid(prog, cell, D, cmeta)
            grids.append(gd)
            if M is not None:
                masters.append(M)
            if n_fam_l % 25 == 0:
                print(
                    f"[{prog}] scanned {ic+1}/{len(all_cells)} (fam_L={n_fam_l}, skipped_R={n_fam_r}) "
                    f"elapsed={time.time()-t0:.0f}s",
                    flush=True,
                )

    (WORK / "cat_meta").mkdir(parents=True, exist_ok=True)
    (WORK / "master").mkdir(parents=True, exist_ok=True)
    meta_df = pd.DataFrame(meta_rows)
    meta_df.to_csv(WORK / "cat_meta" / f"{prog}_meta.csv", index=False)
    df_m = pd.concat(masters, ignore_index=True) if masters else pd.DataFrame()
    df_m.to_parquet(out_m, index=False)
    df_a = summarize_area_grid(prog, grids, meta_df)
    print(
        f"[{prog}] DONE in {time.time()-t0:.0f}s: fam_L={n_fam_l}, skipped_R={n_fam_r}, "
        f"master_sources={len(df_m)}\n{df_a.to_string(index=False)}",
        flush=True,
    )


def compute_cached_areas_only(prog: str) -> None:
    """Compute exact searchable area summary for cached 1084, 1062, or 1020."""
    out_a = WORK / "areas" / f"area_{prog}.csv"
    if out_a.exists():
        print(f"[{prog}] area already exists at {out_a}", flush=True)
        return
    cat_dir = PROJECT_ROOT / "work" / "highz" / "cat" / prog
    ms = glob.glob(str(cat_dir / "meta_*.csv"))
    meta_all = pd.concat([pd.read_csv(f) for f in ms], ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
    meta_all["visit"] = meta_all["visit"].astype(str)
    meta_all["filt"] = meta_all["filt"].astype(str)

    cell_fam = {}
    for cell, g in meta_all.groupby("cell"):
        r0 = g.iloc[0]
        cell_fam[cell] = cell_family_from_wcs(float(r0.ra_ref), float(r0.dec_ref), float(r0.x_ref), float(r0.ra_c), float(r0.dec_c))
    l_cells = sorted([c for c, fm in cell_fam.items() if fm == "L"])
    meta_l = meta_all[meta_all["cell"].isin(l_cells)].copy()

    g1 = 100.0 + (np.arange(NG) + 0.5) * 4800.0 / NG
    gx, gy = [a.ravel() for a in np.meshgrid(g1, g1)]
    expt_map = {(r.cell, str(r.visit), str(r.filt)): float(r.exptime) for r in meta_l.itertuples()}
    grids = []
    for ic, cell in enumerate(l_cells):
        p_cell = cat_dir / f"{cell}.parquet"
        if not p_cell.exists():
            continue
        r0 = meta_l[meta_l["cell"] == cell].iloc[0]
        gra, gdec = pix2sky_tan(float(r0.ra_ref), float(r0.dec_ref), float(r0.x_ref), float(r0.y_ref), gx, gy)
        from astropy.coordinates import SkyCoord
        import astropy.units as u
        b_gal = np.abs(SkyCoord(gra * u.deg, gdec * u.deg).galactic.b.deg)
        g_keep = b_gal >= 20.0
        gd: dict[str, np.ndarray] = {
            "cell": np.repeat(cell, len(gx)),
            "x": gx,
            "y": gy,
            "ra": gra,
            "dec": gdec,
            "keep_mask": g_keep,
        }
        for f in ORDER:
            gd["n_" + f] = np.zeros(len(gx), dtype="i2")
            gd["t_" + f] = np.zeros(len(gx), dtype="f4")
        D = pd.read_parquet(p_cell, columns=["x_centroid", "y_centroid", "visit", "filt"])
        D["visit"] = D["visit"].astype(str)
        D["filt"] = D["filt"].astype(str)
        D = D[np.isfinite(D["x_centroid"])]
        for (vis, flt), g in D.groupby(["visit", "filt"], sort=False):
            if flt not in ORDER or len(g) < 3:
                continue
            rcov = float(np.clip(math.sqrt(8.0 * 2.5e7 / (math.pi * len(g))), 6.0 / 0.055, 20.0 / 0.055))
            cov = (cKDTree(g[["x_centroid", "y_centroid"]].to_numpy("f8")).query_ball_point(np.c_[gx, gy], rcov, return_length=True) >= 2) & g_keep
            gd["n_" + flt] += cov.astype("i2")
            gd["t_" + flt] += (cov * expt_map.get((cell, vis, flt), 0.0)).astype("f4")
        grids.append(gd)
    df_a = summarize_area_grid(prog, grids, meta_l)
    print(f"[{prog}] cached area summary:\n{df_a.to_string(index=False)}", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prog", required=True, help="1089, 1023, 1009, 1093, or area:1084 / area:1062 / area:1020")
    ap.add_argument("--maxvis", type=int, default=6)
    a = ap.parse_args()
    if a.prog.startswith("area:"):
        compute_cached_areas_only(a.prog.split(":", 1)[1])
    elif a.prog == "1089":
        run_from_local_cache_1089()
    else:
        run_from_s3(a.prog, max_vis_per_filt=a.maxvis)


if __name__ == "__main__":
    main()
