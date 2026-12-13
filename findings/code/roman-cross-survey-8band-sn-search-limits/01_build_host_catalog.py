#!/usr/bin/env python3
"""01_build_host_catalog.py: Build footprint-verified Parent Extragalactic Host Galaxy Catalog (Tier-A + Tier-L)
and full Legacy Survey DR10/DR9-North in-footprint reference catalog across all 8 high-b multi-band Roman fields
using static NERSC Tractor brick FITS files (fast, reproducible, zero dynamic-viewer bottlenecks).
"""
from __future__ import annotations
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import concurrent.futures
import gzip
import io
import json
import math
import pathlib
import sys
import threading
import time
import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from scipy.spatial import cKDTree

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", pathlib.Path.cwd())).resolve()
sys.path.insert(0, str(PROJECT_ROOT / "agy/common"))
from agy_lib import wait_for_load_gate, ang_sep_arcsec
from crossval_registry import vizier_cone_tsv, SDSS_SQL_URL

WORK_DIR = PROJECT_ROOT / "agy/sn_cross_survey/work"
BRICK_CACHE = WORK_DIR / "legacy_brick_cache"
BRICK_CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "roman-agy-research/1.0"}
NERSC = "https://portal.nersc.gov/cfs/cosmo/data/legacysurvey"


def tan_xy_vec(ra_deg: np.ndarray, dec_deg: np.ndarray, ra0: float, dec0: float) -> tuple[np.ndarray, np.ndarray]:
    a = np.radians(ra_deg)
    d = np.radians(dec_deg)
    a0 = math.radians(ra0)
    d0 = math.radians(dec0)
    c = math.sin(d0) * np.sin(d) + math.cos(d0) * np.cos(d) * np.cos(a - a0)
    xi = np.degrees(np.cos(d) * np.sin(a - a0) / c)
    eta = np.degrees((math.cos(d0) * np.sin(d) - math.sin(d0) * np.cos(d) * np.cos(a - a0)) / c)
    return xi, eta


def ab_mag_from_nmgy(flux: np.ndarray) -> np.ndarray:
    out = np.full(len(flux), 99.0, dtype=np.float32)
    m = np.isfinite(flux) & (flux > 1e-4)
    out[m] = (22.5 - 2.5 * np.log10(flux[m])).astype(np.float32)
    return out


def depth_5sig_from_ivar(psfdepth: np.ndarray) -> np.ndarray:
    out = np.full(len(psfdepth), np.nan, dtype=np.float32)
    m = np.isfinite(psfdepth) & (psfdepth > 0)
    out[m] = (22.5 - 2.5 * np.log10(5.0 / np.sqrt(psfdepth[m]))).astype(np.float32)
    return out


def unit_xyz(ra_deg: np.ndarray, dec_deg: np.ndarray) -> np.ndarray:
    r = np.radians(ra_deg)
    d = np.radians(dec_deg)
    cd = np.cos(d)
    return np.column_stack([cd * np.cos(r), cd * np.sin(r), np.sin(d)])


def find_intersecting_bricks(sc_df: pd.DataFrame) -> list[tuple[str, str, str]]:
    """Find exact static bricks (field, release_path, brickname) intersecting our 3,450 multi-band skycells."""
    bricks_json = WORK_DIR / "intersecting_bricks.json"
    if bricks_json.exists():
        return [tuple(x) for x in json.loads(bricks_json.read_text())]

    # Download all-sky brick grid once + survey-bricks-dr10-south & survey-bricks-dr9-north lists
    r_all = requests.get(f"{NERSC}/dr9/survey-bricks.fits.gz", headers=UA, timeout=45)
    r_all.raise_for_status()
    with fits.open(io.BytesIO(gzip.decompress(r_all.content))) as h:
        d = h[1].data
        bnames = np.array([str(x).strip() for x in d["BRICKNAME"]])
        ra1 = np.asarray(d["RA1"], dtype=np.float64)
        ra2 = np.asarray(d["RA2"], dtype=np.float64)
        dec1 = np.asarray(d["DEC1"], dtype=np.float64)
        dec2 = np.asarray(d["DEC2"], dtype=np.float64)

    r_s = requests.get(f"{NERSC}/dr10/south/survey-bricks-dr10-south.fits.gz", headers=UA, timeout=45)
    with fits.open(io.BytesIO(gzip.decompress(r_s.content))) as hs:
        south_set = {str(x).strip() for x in hs[1].data["brickname"]}

    r_n = requests.get(f"{NERSC}/dr9/north/survey-bricks-dr9-north.fits.gz", headers=UA, timeout=45)
    with fits.open(io.BytesIO(gzip.decompress(r_n.content))) as hn:
        north_set = {str(x).strip() for x in hn[1].data["brickname"]}

    out: list[tuple[str, str, str]] = []
    seen = set()
    buf = 0.006  # ~21.6" buffer for boundary PM stars
    for fld, g in sc_df.groupby("field"):
        # Coarse field filter first
        f_rmin, f_rmax = float(g["ra_min"].min()) - buf, float(g["ra_max"].max()) + buf
        f_dmin, f_dmax = float(g["dec_min"].min()) - buf, float(g["dec_max"].max()) + buf
        cand_idx = np.where((ra2 >= f_rmin) & (ra1 <= f_rmax) & (dec2 >= f_dmin) & (dec1 <= f_dmax))[0]
        sc_rmin = g["ra_min"].to_numpy(float) - buf
        sc_rmax = g["ra_max"].to_numpy(float) + buf
        sc_dmin = g["dec_min"].to_numpy(float) - buf
        sc_dmax = g["dec_max"].to_numpy(float) + buf
        for idx in cand_idx:
            hit = np.any((ra2[idx] >= sc_rmin) & (ra1[idx] <= sc_rmax) & (dec2[idx] >= sc_dmin) & (dec1[idx] <= sc_dmax))
            if not hit:
                continue
            bn = bnames[idx]
            # Prefer dr10/south for Dec < 32.375 if present, else dr9/north
            dec_mid = 0.5 * (dec1[idx] + dec2[idx])
            if dec_mid < 32.375 and bn in south_set:
                rel = "dr10/south"
            elif bn in north_set:
                rel = "dr9/north"
            elif bn in south_set:
                rel = "dr10/south"
            else:
                continue
            if (fld, bn) not in seen:
                seen.add((fld, bn))
                out.append((fld, rel, bn))

    bricks_json.write_text(json.dumps(out, indent=2))
    return out


_tls = threading.local()


def fetch_brick(item: tuple[str, str, str]) -> pd.DataFrame:
    fld, rel, bn = item
    cache_p = BRICK_CACHE / f"{fld}_{rel.replace('/', '_')}_{bn}.parquet"
    if cache_p.exists():
        return pd.read_parquet(cache_p)

    if not hasattr(_tls, "sess"):
        s = requests.Session()
        s.headers.update(UA)
        _tls.sess = s

    url = f"{NERSC}/{rel}/tractor/{bn[:3]}/tractor-{bn}.fits"
    raw = None
    for attempt in range(4):
        try:
            resp = _tls.sess.get(url, timeout=90)
            if resp.status_code == 200:
                raw = resp.content
                break
            elif resp.status_code == 404:
                df_e = pd.DataFrame()
                df_e.to_parquet(cache_p, index=False)
                return df_e
        except Exception:
            pass
        time.sleep(1.5 * (attempt + 1))

    if not raw or raw[:6] != b"SIMPLE":
        return pd.DataFrame()

    cols_keep = [
        "release", "brickid", "brickname", "objid", "brick_primary", "maskbits", "fitbits",
        "type", "ra", "dec", "ebv", "mjd_min", "mjd_max", "ref_cat", "ref_id",
        "pmra", "pmdec", "parallax", "pmra_ivar", "pmdec_ivar", "parallax_ivar", "ref_epoch",
        "gaia_phot_g_mean_mag", "gaia_phot_bp_mean_mag", "gaia_phot_rp_mean_mag",
        "flux_g", "flux_r", "flux_i", "flux_z", "flux_w1", "flux_w2",
        "flux_ivar_g", "flux_ivar_r", "flux_ivar_i", "flux_ivar_z", "flux_ivar_w1", "flux_ivar_w2",
        "mw_transmission_g", "mw_transmission_r", "mw_transmission_i", "mw_transmission_z",
        "nobs_g", "nobs_r", "nobs_i", "nobs_z",
        "psfsize_g", "psfsize_r", "psfsize_i", "psfsize_z",
        "psfdepth_g", "psfdepth_r", "psfdepth_i", "psfdepth_z",
        "sersic", "shape_r", "shape_e1", "shape_e2",
    ]

    with fits.open(io.BytesIO(raw)) as hdul:
        tab = hdul[1].data
        if tab is None or len(tab) == 0:
            df_e = pd.DataFrame()
            df_e.to_parquet(cache_p, index=False)
            return df_e
        names_map = {n.lower(): n for n in tab.names}
        bp_col = names_map.get("brick_primary")
        mask_bp = np.asarray(tab[bp_col], dtype=bool) if bp_col else np.ones(len(tab), dtype=bool)
        if not np.any(mask_bp):
            df_e = pd.DataFrame()
            df_e.to_parquet(cache_p, index=False)
            return df_e

        data = {}
        for c in cols_keep:
            actual = names_map.get(c)
            if actual is None:
                continue
            arr = tab[actual][mask_bp]
            if arr.dtype.kind in ("S", "U", "O"):
                data[c] = [x.decode("utf-8", "ignore").strip() if isinstance(x, (bytes, bytearray)) else str(x).strip() for x in arr]
            else:
                data[c] = np.asarray(arr, dtype=arr.dtype.newbyteorder("="))
        # Ensure missingflux_i in dr9/north is filled with 0
        for b in ("i",):
            if f"flux_{b}" not in data:
                data[f"flux_{b}"] = np.zeros(int(mask_bp.sum()), dtype=np.float32)
                data[f"flux_ivar_{b}"] = np.zeros(int(mask_bp.sum()), dtype=np.float32)
                data[f"psfdepth_{b}"] = np.zeros(int(mask_bp.sum()), dtype=np.float32)
                data[f"psfsize_{b}"] = np.zeros(int(mask_bp.sum()), dtype=np.float32)
        df = pd.DataFrame(data)
        df["field"] = fld
        df.to_parquet(cache_p, index=False)
        return df


def assign_skycells(df: pd.DataFrame, sc_records: list[dict]) -> pd.DataFrame:
    n = len(df)
    best_margin_px = np.full(n, -9999.0, dtype=np.float32)
    primary_sc = [""] * n
    all_scs: list[list[str]] = [[] for _ in range(n)]
    n_roman_filts = np.zeros(n, dtype=np.int16)

    ra_arr = df["ra"].to_numpy(dtype=np.float64)
    dec_arr = df["dec"].to_numpy(dtype=np.float64)
    fld_arr = df["field"].to_numpy()

    by_fld: dict[str, list[dict]] = {}
    for rec in sc_records:
        by_fld.setdefault(rec["field"], []).append(rec)

    for fld, recs in by_fld.items():
        idx_fld = np.where(fld_arr == fld)[0]
        if len(idx_fld) == 0:
            continue
        ra_f = ra_arr[idx_fld]
        dec_f = dec_arr[idx_fld]
        for rec in recs:
            m_box = (
                (ra_f >= rec["ra_min"] - 0.006)
                & (ra_f <= rec["ra_max"] + 0.006)
                & (dec_f >= rec["dec_min"] - 0.006)
                & (dec_f <= rec["dec_max"] + 0.006)
            )
            if not np.any(m_box):
                continue
            sub_idx = idx_fld[m_box]
            xi_d, eta_d = tan_xy_vec(ra_arr[sub_idx], dec_arr[sub_idx], rec["ra0"], rec["dec0"])
            sc_deg = rec["scale"]
            if rec["par_x"] == -1:
                px = rec["x0_proj"] - xi_d / sc_deg
            else:
                px = rec["x0_proj"] + xi_d / sc_deg
            py = rec["y0_proj"] + eta_d / sc_deg
            nx, ny = rec["nx"], rec["ny"]
            margin = np.minimum(np.minimum(px, nx - 1.0 - px), np.minimum(py, ny - 1.0 - py))
            inside = margin >= -300.0
            if not np.any(inside):
                continue
            hit_idx = sub_idx[inside]
            hit_m = margin[inside]
            sc_name = rec["skycell"]
            nf = rec["n_filters"]
            for k, mg in zip(hit_idx, hit_m):
                if mg >= 0.0:
                    all_scs[k].append(sc_name)
                    if nf > n_roman_filts[k]:
                        n_roman_filts[k] = nf
                if mg > best_margin_px[k]:
                    best_margin_px[k] = float(mg)
                    if mg >= 0.0:
                        primary_sc[k] = sc_name

    df = df.copy()
    df["primary_skycell"] = primary_sc
    df["all_skycells"] = [",".join(x) for x in all_scs]
    df["margin_px"] = best_margin_px
    df["n_roman_filters"] = n_roman_filts
    return df


def main():
    wait_for_load_gate(25.5, label="01_build_host_catalog")
    sc_records = json.loads((WORK_DIR / "skycells_multiband.json").read_text())
    sc_df = pd.DataFrame(sc_records)

    bricks = find_intersecting_bricks(sc_df)
    n_south = sum(1 for _, r, _ in bricks if r == "dr10/south")
    n_north = sum(1 for _, r, _ in bricks if r == "dr9/north")
    print(f"Found {len(bricks)} static Legacy Survey bricks intersecting the 8 fields (dr10/south={n_south}, dr9/north={n_north})...", flush=True)

    t0 = time.time()
    dfs = []
    # Polite 4 static-file HTTP threads (AGENTS_COMMON line 70: max 4 concurrent requests to any non-Roman host)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for idx, df_b in enumerate(ex.map(fetch_brick, bricks), 1):
            if len(df_b):
                dfs.append(df_b)
            if idx % 25 == 0 or idx == len(bricks):
                print(f"  fetched {idx}/{len(bricks)} bricks in {time.time()-t0:.1f}s (non-empty={len(dfs)})...", flush=True)

    full = pd.concat(dfs, ignore_index=True)
    full["ls_uid"] = full["release"].astype(str) + "_" + full["brickid"].astype(str) + "_" + full["objid"].astype(str)
    full = full.drop_duplicates(subset=["ls_uid", "field"]).reset_index(drop=True)
    print(f"Total unique brick_primary Legacy sources across intersecting bricks: {len(full)}", flush=True)

    for b in ("g", "r", "i", "z", "w1", "w2"):
        fc = f"flux_{b}"
        if fc in full.columns:
            full[f"mag_{b}"] = ab_mag_from_nmgy(full[fc].to_numpy(dtype=np.float64))
            iv = full[f"flux_ivar_{b}"].to_numpy(dtype=np.float64)
            full[f"snr_{b}"] = (full[fc].to_numpy(dtype=np.float64) * np.sqrt(np.maximum(iv, 0.0))).astype(np.float32)
    for b in ("g", "r", "i", "z"):
        dc = f"psfdepth_{b}"
        if dc in full.columns:
            full[f"depth5_{b}"] = depth_5sig_from_ivar(full[dc].to_numpy(dtype=np.float64))

    full = assign_skycells(full, sc_records)
    in_fp = full[full["margin_px"] >= -300.0].reset_index(drop=True)
    print(f"Sources inside >=3-filter Roman skycells (+16.5\" buffer): {len(in_fp)} (strictly inside >=0 px: {int((in_fp['margin_px'] >= 0).sum())})", flush=True)
    in_fp.to_parquet(WORK_DIR / "legacy_in_footprint.parquet", index=False)

    bad_mask = (1 << 1) | (1 << 2) | (1 << 3) | (1 << 4) | (1 << 10)
    plx_snr = np.abs(in_fp["parallax"].fillna(0.0).to_numpy(float)) * np.sqrt(np.maximum(in_fp["parallax_ivar"].fillna(0.0).to_numpy(float), 0.0))
    pm_snr = np.hypot(
        in_fp["pmra"].fillna(0.0).to_numpy(float) * np.sqrt(np.maximum(in_fp["pmra_ivar"].fillna(0.0).to_numpy(float), 0.0)),
        in_fp["pmdec"].fillna(0.0).to_numpy(float) * np.sqrt(np.maximum(in_fp["pmdec_ivar"].fillna(0.0).to_numpy(float), 0.0)),
    )
    m_host = (
        (in_fp["margin_px"] >= 90.9)
        & (in_fp["type"].isin(["EXP", "DEV", "SER", "REX"]))
        & (in_fp["shape_r"] >= 0.35)
        & ((in_fp["mag_r"] <= 21.5) | (in_fp["mag_z"] <= 21.0))
        & ((in_fp["maskbits"].astype(np.int64) & bad_mask) == 0)
        & (plx_snr < 3.0)
        & (pm_snr < 3.0)
    )
    hosts_a = in_fp[m_host].copy().reset_index(drop=True)
    hosts_a["host_tier"] = "Tier-A"
    hosts_a["r_search_min_as"] = 0.25
    hosts_a["r_search_max_as"] = np.minimum(12.0, np.maximum(6.0, 3.0 * hosts_a["shape_r"].astype(float))).round(3)

    print(f"\nTier-A Resolved Extragalactic Host Galaxies (C0_HOSTS): {len(hosts_a)}")
    for fld, g in hosts_a.groupby("field"):
        print(f"  {fld:22s}: {len(g):5d} hosts (median mag_r={g['mag_r'].median():.2f}, median R_eff={g['shape_r'].median():.2f}\")")

    # Query Tier-L Extended Nearby Galaxies from HyperLEDA (VII/237/pgc)
    tier_l_rows = []
    for fld, g in sc_df.groupby("field"):
        ra_c = float(g["ra_center"].median())
        dec_c = float(g["dec_center"].median())
        seps = [ang_sep_arcsec(ra_c, dec_c, float(r.ra_center), float(r.dec_center)) for r in g.itertuples()]
        rad_as = min(7200.0, max(seps) + 300.0)
        try:
            pgc_rows = vizier_cone_tsv("VII/237/pgc", ra_c, dec_c, radius_arcsec=rad_as, max_rows=500, timeout=30)
            for r in pgc_rows:
                try:
                    ra_g = float(r.get("_RAJ2000") or 0)
                    dec_g = float(r.get("_DEJ2000") or 0)
                    logd25 = float(r.get("logD25") or 0)
                    r25_as = 3.0 * (10.0 ** logd25) if logd25 > 0 else 0.0
                    if r25_as > 10.0:
                        tier_l_rows.append({
                            "field": fld,
                            "pgc_name": r.get("PGC", "") or r.get("ANames", ""),
                            "alt_name": r.get("ANames", ""),
                            "ra": ra_g,
                            "dec": dec_g,
                            "r25_as": round(r25_as, 2),
                        })
                except Exception:
                    pass
        except Exception as exc:
            print(f"  HyperLEDA query warning on {fld}: {exc}")

    df_l = pd.DataFrame(tier_l_rows)
    if len(df_l):
        df_l = assign_skycells(df_l, sc_records)
        keep_l = []
        for idx, r in df_l.iterrows():
            if r["margin_px"] >= 0:
                keep_l.append(True)
            else:
                g_sc = sc_df[sc_df["field"] == r["field"]]
                dmin = min(ang_sep_arcsec(r["ra"], r["dec"], float(s.ra_center), float(s.dec_center)) for s in g_sc.itertuples())
                keep_l.append(dmin <= 195.0 + 1.5 * r["r25_as"])
        df_l = df_l[keep_l].drop_duplicates(subset=["pgc_name"]).reset_index(drop=True)
        df_l["r_search_min_as"] = 0.50
        df_l["r_search_max_as"] = np.minimum(120.0, 1.5 * df_l["r25_as"]).round(2)
    print(f"Tier-L Extended Nearby HyperLEDA Galaxies (R25 > 10\"): {len(df_l)}")
    if len(df_l):
        print(df_l[["field", "pgc_name", "alt_name", "ra", "dec", "r25_as", "r_search_max_as", "primary_skycell"]].head(15).to_string(index=False))

    # Enrich Tier-A hosts with SDSS DR18 spectroscopic redshifts (northern fields)
    hosts_a["z_spec"] = np.nan
    hosts_a["z_spec_src"] = ""
    for fld, g in sc_df.groupby("field"):
        dec_c = float(g["dec_center"].median())
        if dec_c < -10.0:
            continue
        ra_min, ra_max = float(g["ra_min"].min()), float(g["ra_max"].max())
        dec_min, dec_max = float(g["dec_min"].min()), float(g["dec_max"].max())
        sql = (
            f"SELECT TOP 5000 ra, dec, z, zErr, class "
            f"FROM SpecObj "
            f"WHERE ra BETWEEN {ra_min:.4f} AND {ra_max:.4f} "
            f"AND dec BETWEEN {dec_min:.4f} AND {dec_max:.4f} "
            f"AND zWarning = 0 AND z > 0.0005 AND class = 'GALAXY'"
        )
        try:
            resp = requests.get(SDSS_SQL_URL, params={"cmd": sql, "format": "json"}, headers=UA, timeout=30)
            if resp.status_code == 200:
                js = resp.json()
                rows = js[0].get("Rows", []) if isinstance(js, list) and js else []
                if rows:
                    s_df = pd.DataFrame(rows)
                    tree = cKDTree(unit_xyz(s_df["ra"].to_numpy(float), s_df["dec"].to_numpy(float)))
                    h_idx = hosts_a.index[hosts_a["field"] == fld].to_numpy()
                    if len(h_idx):
                        d_chord, nn = tree.query(unit_xyz(hosts_a.loc[h_idx, "ra"].to_numpy(float), hosts_a.loc[h_idx, "dec"].to_numpy(float)), k=1)
                        sep_as = np.degrees(2.0 * np.arcsin(np.minimum(1.0, d_chord / 2.0))) * 3600.0
                        matched = sep_as <= 2.0
                        for hi, ni in zip(h_idx[matched], nn[matched]):
                            hosts_a.at[hi, "z_spec"] = float(s_df.iloc[ni]["z"])
                            hosts_a.at[hi, "z_spec_src"] = "SDSS_DR18"
                    print(f"  SDSS DR18 spec-z in {fld}: {len(rows)} spectra, matched {int(matched.sum()) if len(h_idx) else 0} Tier-A hosts", flush=True)
        except Exception as exc:
            print(f"  SDSS DR18 warning on {fld}: {exc}", flush=True)

    # Reverse-Control A archival PSF pool near Tier-A hosts
    m_psf_pool = (
        (in_fp["margin_px"] >= 90.9)
        & (in_fp["type"] == "PSF")
        & ((in_fp["maskbits"].astype(np.int64) & bad_mask) == 0)
        & (((in_fp["mag_r"] <= 22.8) & (in_fp["snr_r"] >= 6.0)) | ((in_fp["mag_z"] <= 22.8) & (in_fp["snr_z"] >= 6.0)))
        & (plx_snr < 3.0)
        & (pm_snr < 3.0)
    )
    psf_fp = in_fp[m_psf_pool].copy().reset_index(drop=True)

    if len(hosts_a) and len(psf_fp):
        h_tree = cKDTree(unit_xyz(hosts_a["ra"].to_numpy(float), hosts_a["dec"].to_numpy(float)))
        rmax_chord = 2.0 * math.sin(math.radians(12.0 / 3600.0) / 2.0)
        p_xyz = unit_xyz(psf_fp["ra"].to_numpy(float), psf_fp["dec"].to_numpy(float))
        rev_rows = []
        for pi, hits in enumerate(h_tree.query_ball_point(p_xyz, rmax_chord)):
            if not hits:
                continue
            best_sep = 999.0
            best_hi = -1
            for hi in hits:
                sep = ang_sep_arcsec(psf_fp.at[pi, "ra"], psf_fp.at[pi, "dec"], hosts_a.at[hi, "ra"], hosts_a.at[hi, "dec"])
                if 0.25 <= sep <= hosts_a.at[hi, "r_search_max_as"] and sep < best_sep:
                    best_sep = sep
                    best_hi = hi
            if best_hi >= 0:
                r_dict = psf_fp.iloc[pi].to_dict()
                r_dict["host_ls_uid"] = hosts_a.at[best_hi, "ls_uid"]
                r_dict["host_ra"] = hosts_a.at[best_hi, "ra"]
                r_dict["host_dec"] = hosts_a.at[best_hi, "dec"]
                r_dict["host_mag_r"] = hosts_a.at[best_hi, "mag_r"]
                r_dict["host_shape_r"] = hosts_a.at[best_hi, "shape_r"]
                r_dict["host_sep_as"] = round(best_sep, 3)
                rev_rows.append(r_dict)
        df_rev = pd.DataFrame(rev_rows)
    else:
        df_rev = pd.DataFrame()

    hosts_a.to_parquet(WORK_DIR / "hosts_tierA.parquet", index=False)
    df_l.to_parquet(WORK_DIR / "hosts_tierL.parquet", index=False)
    df_rev.to_parquet(WORK_DIR / "reverse_control_pool.parquet", index=False)
    print(f"DONE in {time.time()-t0:.1f}s! Saved Tier-A hosts ({len(hosts_a)}), Tier-L hosts ({len(df_l)}), Reverse-Control archival PSF pool ({len(df_rev)})!", flush=True)


if __name__ == "__main__":
    main()
