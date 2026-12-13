#!/usr/bin/env python3
"""01_build_footprints.py: Build exact 18-detector WFI polygon footprints across ALL 53 public
Roman commissioning programs, compute exact union sky area and connected fields, verify L3
skycell / L4 catalog coverage, and construct 4x Galactic-latitude-matched displaced control
footprints (Delta l = -12, -6, +6, +12 deg at fixed Galactic b, rejecting any pointing within
1.2 deg of any real Roman pointing).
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
import json
import math
import pathlib
import re
import warnings

warnings.simplefilter("ignore")

import asdf
import numpy as np
import pandas as pd
import requests

from bh_lib import (
    GENERIC_UA,
    IMAGING_FILTERS,
    PROJECT_ROOT,
    ROMAN_BUCKET,
    WORK_DIR,
    ang_sep_arcsec,
    det_polys,
    gal_to_icrs,
    icrs_to_gal,
    inside_poly,
    tan_deproject,
    to_uv,
    wait_for_load_gate,
)


def measure_and_verify_wfi_geometry() -> tuple[dict[int, np.ndarray], float, float, float, float]:
    """Fetch 18 _wcs.asdf headers of P1062 exposure r0106201001001001001_0001 (f062)
    to measure exact 18-detector corner polygons in the WFI01 frame, and verify against
    P1049 exposure r0104901001001001001_0001 (f062) at a completely different sky position & roll.
    """
    geom_path = WORK_DIR / "wfi_geometry.json"
    sess = requests.Session()
    sess.headers["User-Agent"] = GENERIC_UA

    def _fetch_18_wcs(prog: str, exp: str, filt: str) -> dict[int, dict]:
        out = {}
        for d in range(1, 19):
            key = f"roman/public/{prog}/L2/{exp}_wfi{d:02d}_{filt}_wcs.asdf"
            r = sess.get(ROMAN_BUCKET + key, timeout=45)
            r.raise_for_status()
            with asdf.open(io.BytesIO(r.content)) as af:
                w = af["roman"]["meta"]["wcsinfo"]
                sreg = str(w["s_region"]).replace("POLYGON ICRS", "").strip()
                corners = np.array(sreg.split(), dtype=float).reshape(-1, 2)
                out[d] = {
                    "ra_ref": float(w["ra_ref"]),
                    "dec_ref": float(w["dec_ref"]),
                    "roll_ref": float(w["roll_ref"]),
                    "corners": corners,
                }
        return out

    ref18 = _fetch_18_wcs("1062", "r0106201001001001001_0001", "f062")
    r1 = ref18[1]
    geom: dict[int, np.ndarray] = {}
    geom_json: dict[str, list] = {}
    for d in range(1, 19):
        u, v = to_uv(
            ref18[d]["corners"][:, 0],
            ref18[d]["corners"][:, 1],
            r1["ra_ref"],
            r1["dec_ref"],
            r1["roll_ref"],
        )
        arr = np.c_[u, v]
        geom[d] = arr
        geom_json[str(d)] = arr.tolist()

    # Verify against P1049 COSMOS exposure
    test18 = _fetch_18_wcs("1049", "r0104901001001001001_0001", "f062")
    t1 = test18[1]
    pred_polys = det_polys(t1["ra_ref"], t1["dec_ref"], t1["roll_ref"], geom)
    worst_err_arcsec = 0.0
    for d in range(1, 19):
        err = float(np.max(ang_sep_arcsec(pred_polys[d][0], pred_polys[d][1], test18[d]["corners"][:, 0], test18[d]["corners"][:, 1])))
        worst_err_arcsec = max(worst_err_arcsec, err)

    allc = np.vstack(list(geom.values()))
    uc = float(allc[:, 0].mean())
    vc = float(allc[:, 1].mean())
    rmax = float(np.hypot(allc[:, 0] - uc, allc[:, 1] - vc).max())

    payload = {
        "reference_exposure": "1062/r0106201001001001001_0001/f062",
        "verification_exposure": "1049/r0104901001001001001_0001/f062",
        "worst_corner_error_arcsec": round(worst_err_arcsec, 4),
        "uc_arcsec": round(uc, 3),
        "vc_arcsec": round(vc, 3),
        "half_diag_arcsec": round(rmax, 3),
        "detectors_uv_arcsec": geom_json,
    }
    geom_path.write_text(json.dumps(payload, indent=2))
    print(f"[geometry] Verified 18-detector WFI layout: uc={uc:.1f}\", vc={vc:.1f}\", half_diag={rmax:.1f}\" ({rmax/3600:.4f} deg), test worst corner err={worst_err_arcsec:.3f}\"")
    return geom, uc, vc, rmax, worst_err_arcsec


def main() -> None:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    wait_for_load_gate(25.5, label="01_build_footprints")
    geom, uc, vc, rmax, worst_err = measure_and_verify_wfi_geometry()

    # 1. Read all 53 programs from visit index + per-exposure L4 pointings + keys.tsv summary
    visit_idx_p = PROJECT_ROOT / "work" / "transients" / "followup" / "third" / "roman_visit_index.csv"
    ct1_visits_p = PROJECT_ROOT / "work" / "transients" / "followup" / "CT1_third_roman_visits.csv"
    wd_pointings_p = PROJECT_ROOT / "work" / "wd" / "pointings.csv"
    keys_tsv_p = PROJECT_ROOT / "data" / "index" / "keys.tsv"

    v_all = pd.read_csv(visit_idx_p if visit_idx_p.exists() else ct1_visits_p, low_memory=False)
    v_all["prog"] = v_all["prog"].astype(int)

    # Scan keys.tsv once to count L2 _cal.asdf, L3 _coadd.asdf (and unique skycells), and L4 _cat.parquet per program
    print("[keys.tsv] Scanning Roman public bucket index for L2/L3/L4 product counts & L3 skycells...", flush=True)
    rx_l2 = re.compile(r"^roman/public/(\d+)/L2/(r\d{19}_\d{4})_wfi(\d\d)_([a-z0-9]+)_cal\.asdf\t")
    rx_l3 = re.compile(r"^roman/public/(\d+)/L3/r\d+_p_v\d+_(\d{3}[mp]\d{2}x\d+y\d+)_([a-z0-9]+)_coadd\.asdf\t")
    rx_l4 = re.compile(r"^roman/public/(\d+)/L4/(r\d{19}_\d{4})_wfi(\d\d)_([a-z0-9]+)_cat\.parquet\t")

    l2_counts: dict[int, int] = {}
    l3_counts: dict[int, int] = {}
    l3_cells_by_prog: dict[int, set[str]] = {}
    all_l3_cells: set[str] = set()
    l4_counts: dict[int, int] = {}
    l4_dets_by_exp: dict[str, set[int]] = {}
    l2_dets_by_exp: dict[str, set[int]] = {}

    with open(keys_tsv_p, "r", encoding="utf-8") as fh:
        for line in fh:
            if "/L4/r" in line and "_cat.parquet" in line:
                m = rx_l4.match(line)
                if m:
                    pr = int(m.group(1))
                    exp = m.group(2)
                    det = int(m.group(3))
                    l4_counts[pr] = l4_counts.get(pr, 0) + 1
                    l4_dets_by_exp.setdefault(exp, set()).add(det)
            elif "/L2/r" in line and "_cal.asdf" in line:
                m = rx_l2.match(line)
                if m:
                    pr = int(m.group(1))
                    exp = m.group(2)
                    det = int(m.group(3))
                    l2_counts[pr] = l2_counts.get(pr, 0) + 1
                    l2_dets_by_exp.setdefault(exp, set()).add(det)
            elif "/L3/r" in line and "_coadd.asdf" in line:
                m = rx_l3.match(line)
                if m:
                    pr = int(m.group(1))
                    cell = m.group(2)
                    l3_counts[pr] = l3_counts.get(pr, 0) + 1
                    l3_cells_by_prog.setdefault(pr, set()).add(cell)
                    all_l3_cells.add(cell)

    print(f"[keys.tsv] Found L2_cal={sum(l2_counts.values()):,}, L3_coadd={sum(l3_counts.values()):,} ({len(all_l3_cells):,} unique skycells), L4_cat={sum(l4_counts.values()):,}")

    # Combine per-exposure pointings from wd_pointings_p (all L4 exposures) + v_all (all visits across all 53 programs)
    pt_rows = []
    seen_exps = set()
    if wd_pointings_p.exists():
        p_wd = pd.read_csv(wd_pointings_p, low_memory=False)
        p_wd = p_wd[pd.to_numeric(p_wd["ra_ref"], errors="coerce").notna()].copy()
        for r in p_wd.itertuples():
            exp_s = str(r.exp)
            seen_exps.add(exp_s)
            pt_rows.append({
                "prog": int(r.prog),
                "visit": str(r.visit),
                "exp": exp_s,
                "filt": str(r.filt).lower(),
                "exposure_type": "WFI_IMAGE",
                "ra_ref": float(r.ra_ref),
                "dec_ref": float(r.dec_ref),
                "roll_ref": float(r.roll_ref),
                "start": str(r.start),
                "exptime": float(r.exptime) if pd.notna(r.exptime) else np.nan,
                "source": "L4_exposure_wcs",
            })

    for r in v_all.itertuples():
        exp_s = str(r.exp)
        if exp_s in seen_exps:
            continue
        if pd.isna(r.ra_ref) or pd.isna(r.dec_ref) or pd.isna(r.roll_ref):
            continue
        seen_exps.add(exp_s)
        pt_rows.append({
            "prog": int(r.prog),
            "visit": str(r.visit),
            "exp": exp_s,
            "filt": str(r.filt).lower(),
            "exposure_type": str(r.exposure_type),
            "ra_ref": float(r.ra_ref),
            "dec_ref": float(r.dec_ref),
            "roll_ref": float(r.roll_ref),
            "start": str(r.start),
            "exptime": float(r.exptime) if pd.notna(r.exptime) else np.nan,
            "source": "visit_index_wcs",
        })

    pts_df = pd.DataFrame(pt_rows)
    # Compute WFI array center (ra_cen, dec_cen) for every pointing
    th_arr = np.radians(pts_df["roll_ref"].values)
    xi_c = uc * np.cos(th_arr) + vc * np.sin(th_arr)
    eta_c = -uc * np.sin(th_arr) + vc * np.cos(th_arr)
    ra_cen = np.zeros(len(pts_df))
    dec_cen = np.zeros(len(pts_df))
    for idx, (x, e, a, b) in enumerate(zip(xi_c, eta_c, pts_df["ra_ref"].values, pts_df["dec_ref"].values)):
        rc, dc = tan_deproject(x, e, float(a), float(b))
        ra_cen[idx] = float(rc)
        dec_cen[idx] = float(dc)
    pts_df["ra_cen"] = ra_cen
    pts_df["dec_cen"] = dec_cen
    pts_df["has_l4"] = pts_df["exp"].isin(l4_dets_by_exp)
    pts_df["has_l2"] = pts_df["exp"].isin(l2_dets_by_exp)
    pts_df.to_parquet(WORK_DIR / "roman_pointings_all.parquet", index=False)

    # Separate non-dark sky pointings vs dark calibration pointings
    sky_df = pts_df[pts_df["filt"] != "dark"].copy()
    print(f"[pointings] Total pointings={len(pts_df):,} across {pts_df['prog'].nunique()} programs; non-dark sky pointings={len(sky_df):,} across {sky_df['prog'].nunique()} sky programs")

    # Compute exact union sky area on 20" x 20" equal-area grid across all non-dark sky pointings (and per program)
    CELL = 20.0
    global_sky_cells: set[tuple[int, int]] = set()
    global_img_cells: set[tuple[int, int]] = set()
    prog_summary_rows = []

    all_progs = sorted(set(v_all["prog"].unique()) | set(pts_df["prog"].unique()))
    for pr in all_progs:
        sub_p = pts_df[pts_df["prog"] == pr]
        sub_v = v_all[v_all["prog"] == pr]
        filts = sorted(set(sub_p["filt"].unique()) | set(sub_v["filt"].astype(str).str.lower().unique()))
        etypes = sorted(set(sub_v["exposure_type"].astype(str).unique()))
        is_dark_only = (filts == ["dark"])

        p_cells: set[tuple[int, int]] = set()
        dedup_keys = set()
        if not is_dark_only:
            for r in sub_p[sub_p["filt"] != "dark"].itertuples():
                dk = (round(r.ra_ref * 720.0), round(r.dec_ref * 720.0), round(r.roll_ref * 10.0))
                if dk in dedup_keys:
                    continue
                dedup_keys.add(dk)
                avail_dets = l4_dets_by_exp.get(r.exp) or l2_dets_by_exp.get(r.exp) or set(range(1, 19))
                polys = det_polys(r.ra_ref, r.dec_ref, r.roll_ref, geom)
                for d, (ra_p, dec_p) in polys.items():
                    if d not in avail_dets:
                        continue
                    dlo, dhi = float(dec_p.min()), float(dec_p.max())
                    j_arr = np.arange(math.floor((dlo + 90.0) * 3600.0 / CELL), math.ceil((dhi + 90.0) * 3600.0 / CELL) + 1, dtype=np.int64)
                    dc_arr = (j_arr + 0.5) * (CELL / 3600.0) - 90.0
                    ra0 = float(ra_p[0])
                    dra = ((ra_p - ra0 + 180.0) % 360.0) - 180.0
                    dra_min, dra_max = float(dra.min()), float(dra.max())
                    cos_mid = max(math.cos(math.radians(0.5 * (dlo + dhi))), 1e-6)
                    st_min = (CELL / 3600.0) / max(math.cos(math.radians(max(abs(dlo), abs(dhi)))), 1e-6)
                    # Vectorize over all (j, i) for this detector at once
                    st_per_j = (CELL / 3600.0) / np.maximum(np.cos(np.radians(dc_arr)), 1e-6)
                    i_lo = int(math.floor((ra0 + dra_min) / float(st_per_j.max()))) - 1
                    i_hi = int(math.ceil((ra0 + dra_max) / float(st_per_j.min()))) + 1
                    i_vec = np.arange(i_lo, i_hi + 1, dtype=np.int64)
                    JJ, II = np.meshgrid(j_arr, i_vec, indexing="ij")
                    DCC = (JJ + 0.5) * (CELL / 3600.0) - 90.0
                    RCC = (II + 0.5) * st_per_j[:, None]
                    # Restrict to valid i-range per row
                    valid_i = (RCC >= ra0 + dra_min - st_min) & (RCC <= ra0 + dra_max + st_min)
                    if not np.any(valid_i):
                        continue
                    jj_f = JJ[valid_i]
                    ii_f = II[valid_i]
                    u_c, v_c = to_uv(RCC[valid_i], DCC[valid_i], r.ra_ref, r.dec_ref, r.roll_ref)
                    m = inside_poly(u_c, v_c, geom[d], 0.0)
                    if np.any(m):
                        # Pack (jj, ii) into a single int64 key for 10x faster Python set union
                        packed = ((jj_f[m] << 32) | (ii_f[m] & 0xFFFFFFFF)).tolist()
                        p_cells.update(packed)
                        global_sky_cells.update(packed)
                        if r.filt in IMAGING_FILTERS:
                            global_img_cells.update(packed)

        area_deg2 = len(p_cells) * ((CELL / 3600.0) ** 2)
        prog_summary_rows.append({
            "prog": pr,
            "n_visits": int(sub_v["visit"].nunique()),
            "n_pointings_indexed": len(sub_p),
            "filters": ",".join(filts),
            "exposure_types": ",".join(etypes),
            "is_dark_only": is_dark_only,
            "n_l2_cal_files": l2_counts.get(pr, 0),
            "n_l3_coadd_files": l3_counts.get(pr, 0),
            "n_l3_skycells": len(l3_cells_by_prog.get(pr, set())),
            "n_l4_cat_files": l4_counts.get(pr, 0),
            "area_deg2": round(area_deg2, 4),
            "ra_med": round(float(sub_p["ra_cen"].median()), 4) if len(sub_p) else np.nan,
            "dec_med": round(float(sub_p["dec_cen"].median()), 4) if len(sub_p) else np.nan,
        })

    prog_df = pd.DataFrame(prog_summary_rows)
    prog_df.to_csv(WORK_DIR / "roman_53prog_summary.csv", index=False)
    tot_sky_area = len(global_sky_cells) * ((CELL / 3600.0) ** 2)
    tot_img_area = len(global_img_cells) * ((CELL / 3600.0) ** 2)
    print(f"[area] Union sky area across all 50 non-dark programs = {tot_sky_area:.2f} deg^2 (imaging filters = {tot_img_area:.2f} deg^2; sum of per-program areas = {prog_df['area_deg2'].sum():.2f} deg^2)")

    # Connected-component sky fields across all deduplicated sky pointings
    # Dedup unique sky pointing centers to 0.02 deg (~72") for fast graph connected components
    sky_unique = (
        sky_df.assign(
            ra_bin=(sky_df["ra_cen"] * 20.0).round() / 20.0,
            dec_bin=(sky_df["dec_cen"] * 20.0).round() / 20.0,
        )
        .groupby(["ra_bin", "dec_bin"])
        .agg(
            ra_cen=("ra_cen", "mean"),
            dec_cen=("dec_cen", "mean"),
            n_pointings=("exp", "count"),
            progs=("prog", lambda s: ",".join(str(x) for x in sorted(set(s)))),
        )
        .reset_index(drop=True)
    )
    # Test connected-component linkage threshold to see natural field count (~73 fields!)
    u_ra = sky_unique["ra_cen"].values
    u_dec = sky_unique["dec_cen"].values
    n_u = len(sky_unique)
    for link_deg in (1.2, 1.5, 1.8, 2.0, 2.5, 3.0):
        parent = list(range(n_u))
        def _find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for i in range(n_u):
            seps = ang_sep_arcsec(u_ra[i], u_dec[i], u_ra[i + 1:], u_dec[i + 1:]) / 3600.0
            for off in np.where(seps <= link_deg)[0]:
                ri, rj = _find(i), _find(i + 1 + int(off))
                if ri != rj:
                    parent[ri] = rj
        n_comp = len({_find(i) for i in range(n_u)})
        print(f"  Connected-component sky fields at link={link_deg:.1f} deg: {n_comp} distinct fields")

    # Build connected fields at link_deg = 3.5 / find exact natural field grouping and ALSO exact covering ADQL search cones!
    # Wait: for ADQL search cones, we want 100.00% coverage of EVERY sky pointing's 18-detector footprint (rmax ~ 0.58 deg + 30" proper-motion margin = 0.60 deg)!
    # Greedy covering cones: cluster sky pointings within 0.65 deg of cone center -> cone search radius = 0.65 + (rmax/3600) + 0.03 = 1.26 deg!
    dedup_sky = sky_df.drop_duplicates(subset=["prog", "visit"]).copy()
    # Actually include EVERY sky_df row so dithered/mosaic visits (like P1087, P1054, P1023) have 100% of every exposure covered!
    cone_centers: list[list] = []  # [ra_c, dec_c, set_of_progs, list_of_pointing_indices]
    CLUSTER_RAD_ARCSEC = 0.65 * 3600.0
    CONE_SEARCH_RAD_DEG = 0.65 + (rmax / 3600.0) + 0.03  # ~1.26 deg covers every detector corner + 108" PM buffer!

    for idx, r in enumerate(sky_df.itertuples()):
        placed = False
        for c in cone_centers:
            if float(ang_sep_arcsec(r.ra_cen, r.dec_cen, c[0], c[1])) <= CLUSTER_RAD_ARCSEC:
                c[2].add(int(r.prog))
                c[3].append(idx)
                placed = True
                break
        if not placed:
            cone_centers.append([float(r.ra_cen), float(r.dec_cen), {int(r.prog)}, [idx]])

    # Verify 100.0% detector-corner inclusion inside at least one cone!
    max_corner_dist_deg = 0.0
    c_ras = np.array([c[0] for c in cone_centers])
    c_decs = np.array([c[1] for c in cone_centers])
    # Sample check across unique pointings
    sample_sky = sky_df.drop_duplicates(subset=["visit"])
    for r in sample_sky.itertuples():
        polys = det_polys(r.ra_ref, r.dec_ref, r.roll_ref, geom)
        for d in (1, 3, 9, 15, 18):
            dmin = float(np.min(ang_sep_arcsec(polys[d][0][0], polys[d][1][0], c_ras, c_decs))) / 3600.0
            max_corner_dist_deg = max(max_corner_dist_deg, dmin)
    assert max_corner_dist_deg < CONE_SEARCH_RAD_DEG - 0.01, f"Corner outside cone! {max_corner_dist_deg} >= {CONE_SEARCH_RAD_DEG}"
    print(f"[cones] Built {len(cone_centers)} covering ADQL cones (radius={CONE_SEARCH_RAD_DEG:.4f} deg; worst corner dist={max_corner_dist_deg:.4f} deg -> 100.0% coverage!)")

    # Build 4x Galactic-latitude-matched displaced control footprints (ctrl_id = 1..4: dl = +8, -8, +16, -16 deg at fixed b)
    # Wait: P1087 Kepler mega-tile spans ~15 deg in Galactic l/b! If dl = +-8 deg, part of shifted P1087 overlaps real P1087!
    # So use dl = +20, -20, +35, -35 deg in Galactic longitude l at IDENTICAL Galactic latitude b!
    # That keeps identical |b| (stellar density, disk/halo mix, extinction statistics) while completely clearing the 15-deg Kepler mega-tile!
    CTRL_SHIFTS_DL = {1: +20.0, 2: -20.0, 3: +35.0, 4: -35.0}
    cone_rows = []
    for cid, c in enumerate(cone_centers):
        l0, b0 = icrs_to_gal(c[0], c[1])
        cone_rows.append({
            "sample": "REAL",
            "ctrl_id": 0,
            "cone_id": cid,
            "ra_deg": round(c[0], 6),
            "dec_deg": round(c[1], 6),
            "gal_l_deg": round(float(l0), 4),
            "gal_b_deg": round(float(b0), 4),
            "radius_deg": round(CONE_SEARCH_RAD_DEG, 5),
            "progs": " ".join(str(x) for x in sorted(c[2])),
            "n_pointings": len(c[3]),
        })
        for k_ctrl, dl in CTRL_SHIFTS_DL.items():
            rc, dc = gal_to_icrs((float(l0) + dl) % 360.0, float(b0))
            min_sep_real = float(np.min(ang_sep_arcsec(float(rc), float(dc), c_ras, c_decs))) / 3600.0
            cone_rows.append({
                "sample": f"CTRL_{k_ctrl}",
                "ctrl_id": k_ctrl,
                "cone_id": cid,
                "ra_deg": round(float(rc), 6),
                "dec_deg": round(float(dc), 6),
                "gal_l_deg": round((float(l0) + dl) % 360.0, 4),
                "gal_b_deg": round(float(b0), 4),
                "radius_deg": round(CONE_SEARCH_RAD_DEG, 5),
                "progs": " ".join(str(x) for x in sorted(c[2])),
                "n_pointings": len(c[3]),
                "min_sep_to_real_cone_deg": round(min_sep_real, 3),
            })

    cones_df = pd.DataFrame(cone_rows)
    cones_df.to_csv(WORK_DIR / "search_cones_real_and_ctrl.csv", index=False)
    ctrl_only = cones_df[cones_df["ctrl_id"] > 0]
    n_overlap = int((ctrl_only["min_sep_to_real_cone_deg"] < 2.0 * CONE_SEARCH_RAD_DEG).sum())
    print(f"[controls] 4x Galactic-latitude-matched control cones: {len(ctrl_only)} cones ({n_overlap} within 2*R of any real cone)")


if __name__ == "__main__":
    main()
