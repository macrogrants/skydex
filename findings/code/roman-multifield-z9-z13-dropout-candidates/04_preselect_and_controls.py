#!/usr/bin/env python3
"""Stage A1 (Channel A: z ~ 8.5-13.5 F106 & F129 Dropouts) and Stage B1 (Channel B:
z ~ 2.5-5.0 Resolved Massive Quiescent / Strong-Balmer-Break Galaxies) catalogue
pre-selection across all target programs, PLUS:
  - Empirical Control 1b: Reversed-filter-order dropout pre-selection (exact same code)
  - Empirical Control 2:  Flux-shuffled colour controls (5 Monte Carlo realizations)
  - Local empirical PSF reference stars in candidate cells
  - Positive-control table of the 10 published PR 627 z = 7-8 F087 dropouts

Reads frozen parameters strictly from work/rules_config.json.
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

import glob
import json
import math
import pathlib
import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy.spatial import cKDTree

HERE = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT = pathlib.Path(os.environ.get("ROMAN_SKY_ROOT", str(HERE.parents[2])))
WORK = HERE.parent / "work"

RULES = json.loads((WORK / "rules_config.json").read_text(encoding="utf-8"))
EE = json.loads((WORK / "ee_fractions.json").read_text(encoding="utf-8"))

ORDER = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
PS_DEG = 0.055 / 3600.0
ALL_PROGS = ["1084", "1062", "1089", "1020", "1023", "1009", "1093"]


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


def load_program_master(prog: str) -> pd.DataFrame:
    """Load family-L, |b| >= 20 deg master catalogue for prog."""
    own_files = sorted(glob.glob(str(WORK / "master" / f"{prog}_*.parquet")))
    if own_files:
        M = pd.concat([pd.read_parquet(f) for f in own_files], ignore_index=True)
    else:
        ro_files = sorted(glob.glob(str(PROJECT_ROOT / "work" / "highz" / "master" / f"{prog}_*.parquet")))
        if not ro_files:
            raise FileNotFoundError(f"No master files found for {prog}")
        M = pd.concat([pd.read_parquet(f) for f in ro_files], ignore_index=True)
        # Filter strictly to family-L cells
        ms = glob.glob(str(PROJECT_ROOT / "work" / "highz" / "cat" / prog / "meta_*.csv"))
        meta = pd.concat([pd.read_csv(f) for f in ms], ignore_index=True).drop_duplicates("cell")
        l_cells = {
            str(r.cell)
            for r in meta.itertuples()
            if cell_family_from_wcs(float(r.ra_ref), float(r.dec_ref), float(r.x_ref), float(r.ra_c), float(r.dec_c)) == "L"
        }
        M = M[M["cell"].isin(l_cells)].reset_index(drop=True)

    # Enforce Galactic latitude |b| >= 20 deg per cell median
    cell_med = M.groupby("cell")[["ra", "dec"]].median()
    sc = SkyCoord(cell_med["ra"].to_numpy("f8") * u.deg, cell_med["dec"].to_numpy("f8") * u.deg)
    valid_cells = set(cell_med.index[np.abs(sc.galactic.b.deg) >= RULES["gal_b_min_deg"]])
    M = M[M["cell"].isin(valid_cells)].reset_index(drop=True)
    M["prog"] = str(prog)
    return M


def check_quad_and_0p6_blue_veto_cached(df_cand: pd.DataFrame, prog: str, is_chan_a: bool = True) -> pd.Series:
    """For cached programs (1084, 1062, 1020) whose pre-built master lacked nb6_<f>,
    check 0.60'' blue neighbour veto (S/N >= 4.0) and four-quadrant drop coverage
    directly on the local read-only cell parquets.
    For newly built masters (1089, 1023, 1009, 1093), nb6_<f> is already stored in M!
    """
    if len(df_cand) == 0:
        return pd.Series([], dtype=bool)
    cat_dir = PROJECT_ROOT / "work" / "highz" / "cat" / prog
    if not cat_dir.exists():
        # Already checked via nb6_<f> columns during 02_build_masters.py
        return pd.Series(np.ones(len(df_cand), dtype=bool), index=df_cand.index)

    keep = pd.Series(np.ones(len(df_cand), dtype=bool), index=df_cand.index)
    rad_px = RULES["channel_A"]["cat_blue_veto_rad_arcsec"] / 0.055
    sn_cut = RULES["channel_A"]["cat_blue_veto_sn"]

    for cell, g_cand in df_cand.groupby("cell"):
        p_cell = cat_dir / f"{cell}.parquet"
        if not p_cell.exists():
            continue
        cat = pd.read_parquet(
            p_cell,
            columns=["x_centroid", "y_centroid", "visit", "filt", "aper02_flux", "aper02_flux_err"],
        )
        cat["filt"] = cat["filt"].astype(str)
        cat["visit"] = cat["visit"].astype(str)
        cat = cat[np.isfinite(cat["x_centroid"]) & np.isfinite(cat["y_centroid"])]
        with np.errstate(divide="ignore", invalid="ignore"):
            cat["sn2"] = cat["aper02_flux"] / cat["aper02_flux_err"]

        by_f = {f: sub for f, sub in cat.groupby("filt")}
        trees_sn4 = {}
        for flt, sb in by_f.items():
            sb4 = sb[sb["sn2"] >= sn_cut]
            if len(sb4) > 0:
                trees_sn4[flt] = (cKDTree(sb4[["x_centroid", "y_centroid"]].to_numpy("f8")), sb4["aper02_flux"].to_numpy("f8"))

        for idx, row in g_cand.iterrows():
            rl = dict(x.split(">") for x in str(row["relabel"]).split(";") if ">" in x)
            inv = {lab: tr for tr, lab in rl.items()}
            px, py = float(row["x"]), float(row["y"])

            if is_chan_a:
                D = str(row["drop"])
                tD = inv.get(D, D)
                sub_d = by_f.get(tD)
                if sub_d is None or len(sub_d) < 8:
                    keep.loc[idx] = False
                    continue
                q_ok = False
                for _, gv in sub_d.groupby("visit"):
                    if len(gv) < 8:
                        continue
                    rq = float(np.clip(1.66 * math.sqrt(8.0 * 2.5e7 / (math.pi * len(gv))), 8.0 / 0.055, 30.0 / 0.055))
                    dx = gv["x_centroid"].to_numpy("f8") - px
                    dy = gv["y_centroid"].to_numpy("f8") - py
                    in_r = (dx * dx + dy * dy) <= (rq * rq)
                    if (
                        (in_r & (dx >= 0) & (dy >= 0)).any()
                        and (in_r & (dx < 0) & (dy >= 0)).any()
                        and (in_r & (dx >= 0) & (dy < 0)).any()
                        and (in_r & (dx < 0) & (dy < 0)).any()
                    ):
                        q_ok = True
                        break
                if not q_ok:
                    keep.loc[idx] = False
                    continue

                bluer_labs = ORDER[: ORDER.index(D)]
                bad_nb = False
                for bl in bluer_labs:
                    tb = inv.get(bl)
                    if tb and tb in trees_sn4:
                        d_min, _ = trees_sn4[tb][0].query([px, py], distance_upper_bound=rad_px)
                        if math.isfinite(float(d_min)):
                            bad_nb = True
                            break
                if not bad_nb and tD in trees_sn4:
                    hits_d = trees_sn4[tD][0].query_ball_point([px, py], 0.50 / 0.055)
                    if hits_d:
                        fref_raw = float(row.get("f2_" + str(row["ref"]), 0.0))
                        if float(trees_sn4[tD][1][hits_d].max()) >= 0.30 * fref_raw:
                            bad_nb = True
                if bad_nb:
                    keep.loc[idx] = False
    return keep


def apply_euclid_q1_vis_veto_1062(df_cand: pd.DataFrame) -> pd.Series:
    """In 1062 (EDFS), check cached read-only Euclid Q1 MER catalogue (VIS optical veto S/N >= 3 within 0.35'')."""
    euc_files = sorted(glob.glob(str(PROJECT_ROOT / "work" / "highz" / "ext" / "euclid" / "*.parquet")))
    if not euc_files or len(df_cand) == 0:
        return pd.Series(np.ones(len(df_cand), dtype=bool), index=df_cand.index)
    sample_cols = pd.read_parquet(euc_files[0]).columns.tolist()
    ra_c = "ra" if "ra" in sample_cols else sample_cols[0]
    dec_c = "dec" if "dec" in sample_cols else sample_cols[1]
    vis_f = [c for c in sample_cols if "vis" in c.lower() and "flux" in c.lower() and "err" not in c.lower()]
    vis_e = [c for c in sample_cols if "vis" in c.lower() and "err" in c.lower()]
    if not vis_f or not vis_e:
        return pd.Series(np.ones(len(df_cand), dtype=bool), index=df_cand.index)
    E = pd.concat([pd.read_parquet(f, columns=[ra_c, dec_c, vis_f[0], vis_e[0]]) for f in euc_files], ignore_index=True)
    cd = math.cos(math.radians(float(df_cand["dec"].median())))
    tr = cKDTree(np.c_[E[ra_c].to_numpy("f8") * cd, E[dec_c].to_numpy("f8")])
    q_xy = np.c_[df_cand["ra"].to_numpy("f8") * cd, df_cand["dec"].to_numpy("f8")]
    dist, idx_e = tr.query(q_xy, distance_upper_bound=0.35 / 3600.0)
    clean = np.ones(len(df_cand), dtype=bool)
    for i in range(len(df_cand)):
        if np.isfinite(dist[i]):
            vf = float(E[vis_f[0]].iloc[idx_e[i]])
            ve = float(E[vis_e[0]].iloc[idx_e[i]])
            if np.isfinite(vf) and np.isfinite(ve) and ve > 0 and (vf / ve) >= 3.0:
                clean[i] = False
    return pd.Series(clean, index=df_cand.index)


def prepare_master_arrays(M: pd.DataFrame, have: list[str]) -> pd.DataFrame:
    M = M.copy()
    for f in have:
        for pre in ("ncov_", "ndet_", "nsn5_", "nb6_", "f2_", "e2_", "f4_", "e4_", "fwhm_", "r50_", "ext_"):
            if pre + f not in M.columns:
                M[pre + f] = 0 if pre in ("ncov_", "ndet_", "nsn5_", "nb6_") else np.nan
        d = M[(M["ndet_" + f] > 0) & np.isfinite(M["e2_" + f]) & (M["e2_" + f] > 0)]
        g = d.groupby("cell")["e2_" + f].agg(["median", "size"])
        M["sig_" + f] = M["cell"].map(g["median"].where(g["size"] >= 5)).astype("f8")
        M["ee2_" + f] = float(EE[f][1])
        M["ee4_" + f] = float(EE[f][2])

    # Amendment 4: Compute 3D unit-sphere bright-star diffraction-spike / halo exclusion mask once per program
    fmax_all = np.max(
        [
            np.maximum(
                np.nan_to_num(M["f2_" + f].to_numpy("f8"), nan=0.0) / float(EE[f][1]),
                np.nan_to_num(M["f4_" + f].to_numpy("f8"), nan=0.0) / float(EE[f][2]),
            )
            for f in have
        ],
        axis=0,
    )
    f_15p5 = 10.0 ** (-0.4 * (float(RULES.get("bright_star_r18_mag", 15.5)) - 31.4))
    f_17p5 = 10.0 ** (-0.4 * (float(RULES.get("bright_star_r10_mag", 17.5)) - 31.4))
    ra_r = np.radians(M["ra"].to_numpy("f8"))
    dec_r = np.radians(M["dec"].to_numpy("f8"))
    xyz = np.c_[np.cos(dec_r) * np.cos(ra_r), np.cos(dec_r) * np.sin(ra_r), np.sin(dec_r)]
    clean_halo = np.ones(len(M), dtype=bool)
    if (fmax_all >= f_15p5).any():
        tr15 = cKDTree(xyz[fmax_all >= f_15p5])
        ch18 = 2.0 * math.sin(math.radians(float(RULES.get("bright_star_r18_arcsec", 18.0)) / 3600.0) / 2.0)
        d15, _ = tr15.query(xyz, distance_upper_bound=ch18)
        clean_halo &= ~np.isfinite(d15)
    if (fmax_all >= f_17p5).any():
        tr17 = cKDTree(xyz[fmax_all >= f_17p5])
        ch10 = 2.0 * math.sin(math.radians(float(RULES.get("bright_star_r10_arcsec", 10.0)) / 3600.0) / 2.0)
        d17, _ = tr17.query(xyz, distance_upper_bound=ch10)
        clean_halo &= ~np.isfinite(d17)
    M["clean_halo"] = clean_halo
    return M


def permute_master(M: pd.DataFrame, have: list[str], mapping_rows: np.ndarray) -> pd.DataFrame:
    S = M.copy()
    prefixes = ("ncov_", "ndet_", "nsn5_", "nb6_", "f2_", "e2_", "f4_", "e4_", "fwhm_", "r50_", "ext_", "sig_", "ee2_", "ee4_")
    for pre in prefixes:
        arr = np.array([M[pre + f].to_numpy() for f in have]).T
        perm = np.take_along_axis(arr, mapping_rows, axis=1)
        for j, f in enumerate(have):
            S[pre + f] = perm[:, j]
    return S


def select_channel_A(M: pd.DataFrame, prog: str, have: list[str], mode_tag: str) -> tuple[pd.DataFrame, dict]:
    """Apply frozen Stage A1 selection for F106 and F129 ultra-high-z dropouts."""
    ca = RULES["channel_A"]
    if prog in ("1020", "1009"):
        sn_red_min = ca.get("cat_sn_red_min_ultrawide", 10.0)
    elif prog in ("1084", "1062", "1089"):
        sn_red_min = ca["cat_sn_red_min_deep"]
    else:
        sn_red_min = ca["cat_sn_red_min_wide"]
    mag_max = ca["mag_ref_max"][prog]
    f_min_njy = 10.0 ** (-0.4 * (mag_max - 31.4))

    n = len(M)
    cov = {f: M["ncov_" + f].to_numpy() > 0 for f in have}
    ndet = {f: M["ndet_" + f].to_numpy() for f in have}
    nb6 = {f: M["nb6_" + f].to_numpy() for f in have}
    F2 = {f: np.nan_to_num(M["f2_" + f].to_numpy("f8"), nan=0.0) for f in have}
    E2 = {f: np.where(np.isfinite(M["e2_" + f]) & (M["e2_" + f] > 0), M["e2_" + f].to_numpy("f8"), np.inf) for f in have}
    EE2 = {f: M["ee2_" + f].to_numpy("f8") for f in have}

    chosen_drop = np.full(n, "", dtype=object)
    chosen_ref = np.full(n, "", dtype=object)
    funnel = {"prog": prog, "mode": mode_tag, "n_master": n}

    for D in ("f129", "f106"):
        if D not in have:
            continue
        d_idx = ORDER.index(D)
        bluer = [f for f in have if ORDER.index(f) < d_idx]
        red = [f for f in have if ORDER.index(f) > d_idx]
        if len(red) < 2:
            continue

        # A1.1 Coverage: D covered + ALL bluer bands covered (or 1084 F087/1036 core)
        c_ok = cov[D].copy()
        if prog == "1084":
            in_1036_box = (M["ra"].to_numpy("f8") >= 263.85) & (M["ra"].to_numpy("f8") <= 264.95) & (M["dec"].to_numpy("f8") >= 72.80) & (M["dec"].to_numpy("f8") <= 73.36)
            c_ok &= cov.get("f087", np.zeros(n, bool)) | in_1036_box
        elif bluer:
            c_ok &= np.array([cov[b] for b in bluer]).all(axis=0)
        funnel[f"{D}_1_cov"] = int(c_ok.sum())

        # A1.2 >=2 distinct red bands with S/N >= sn_red_min, repeated across visits, both non-hot-pixel PSF size
        sn_r = np.array([np.where(cov[f] & (ndet[f] > 0), F2[f] / E2[f], 0.0) for f in red])
        ncv_r = np.array([M["ncov_" + f].to_numpy() for f in red])
        ndt_r = np.array([ndet[f] for f in red])
        fw_r = np.array([M["fwhm_" + f].to_numpy("f8") for f in red])
        r5_r = np.array([M["r50_" + f].to_numpy("f8") for f in red])
        rep_r = (
            (sn_r >= sn_red_min)
            & (ndt_r >= np.minimum(2, ncv_r))
            & (fw_r >= ca["cat_fwhm_min_arcsec"])
            & (r5_r >= ca["cat_r50_min_arcsec"])
        )
        c_ok &= rep_r.sum(axis=0) >= 2

        # Break-adjacent reference band matching Stage A2.4 (never F213 alone!)
        if D == "f106":
            adj_bands = [b for b in ("f129", "f158") if b in red]
        else:
            adj_bands = [b for b in ("f158", "f184") if b in red]
        adj_idx = [red.index(b) for b in adj_bands]
        sn_adj = sn_r[adj_idx]
        ibest_sub = sn_adj.argmax(axis=0)
        ibest = np.array(adj_idx)[ibest_sub]
        ar = np.arange(n)
        fref_ee = np.array([F2[f] / EE2[f] for f in red])[ibest, ar]
        f_max_njy = 10.0 ** (-0.4 * (float(ca.get("mag_ref_min", 20.0)) - 31.4))
        c_ok &= (sn_adj.max(axis=0) >= sn_red_min) & (fref_ee >= f_min_njy) & (fref_ee <= f_max_njy) & M["clean_halo"].to_numpy(bool)

        # Require flat-UV pair detected: (F158 & F184) OR (for F129 drop at z>11.4: F184 & F213)
        has_158_184 = (rep_r[red.index("f158")] & rep_r[red.index("f184")]) if ("f158" in red and "f184" in red) else np.zeros(n, bool)
        has_184_213 = (rep_r[red.index("f184")] & rep_r[red.index("f213")]) if (D == "f129" and "f184" in red and "f213" in red) else np.zeros(n, bool)
        c_ok &= has_158_184 | has_184_213

        # Break measurability precut against cell 2*sig_D using Stage A2.4 threshold for the chosen adjacent band
        ref_names = np.array(red, dtype=object)[ibest]
        if D == "f106":
            brk_req_arr = np.where(ref_names == "f129", 1.50, 1.80)
        else:
            brk_req_arr = np.where(ref_names == "f158", 1.45, 1.80)
        lim_d_ee = 2.0 * M["sig_" + D].to_numpy("f8") / EE2[D]
        pmarg = float(ca.get("precut_margin", 0.95))
        c_ok &= np.isfinite(lim_d_ee) & (fref_ee >= pmarg * (10.0 ** (0.4 * brk_req_arr)) * lim_d_ee)
        funnel[f"{D}_2_red_sn_mag"] = int(c_ok.sum())

        # A1.3 Reference detfrac >= 0.5
        det_ok = ndt_r[ibest, ar] >= ca["cat_detfrac_min"] * ncv_r[ibest, ar]
        c_ok &= det_ok
        funnel[f"{D}_3_not_hotpix"] = int(c_ok.sum())

        # A1.4 Blue catalogue veto
        for b in bluer:
            c_ok &= (~cov[b]) | ((ndet[b] == 0) & (nb6[b] == 0)) | ((F2[b] / E2[b] < ca["cat_blue_veto_sn"]) & (nb6[b] == 0))
        c_ok &= (ndet[D] == 0) | ((F2[D] / EE2[D]) < 0.30 * fref_ee)
        funnel[f"{D}_4_blue_cat_veto"] = int(c_ok.sum())

        # A1.5 Loose UV continuum slope pre-filter (including F129 - F184 <= 1.35 for F106 dropouts!)
        for fa, fb, max_c, abs_flag in (("f158", "f184", 0.60, True), ("f184", "f213", 0.60, True), ("f129", "f184", 1.35, False)):
            if not abs_flag and D != "f106":
                continue
            if fa in red and fb in red:
                both = cov[fa] & cov[fb] & (ndet[fa] > 0) & (ndet[fb] > 0) & (F2[fa] / E2[fa] >= 3.5) & (F2[fb] / E2[fb] >= 3.5)
                with np.errstate(divide="ignore", invalid="ignore"):
                    col = np.where(both, -2.5 * np.log10(np.clip(F2[fa] / EE2[fa], 1e-9, None) / np.clip(F2[fb] / EE2[fb], 1e-9, None)), 0.0)
                    ecol = np.where(both, 1.0857 * np.hypot(E2[fa] / np.clip(F2[fa], 1e-9, None), E2[fb] / np.clip(F2[fb], 1e-9, None)), 0.0)
                val_c = np.abs(col) if abs_flag else col
                c_ok &= ~(both & (val_c - 1.5 * ecol > max_c))
        funnel[f"{D}_5_uv_slope"] = int(c_ok.sum())

        take = c_ok & (chosen_drop == "")
        chosen_drop[take] = D
        chosen_ref[take] = np.array(red, dtype=object)[ibest[take]]

    sel = M[chosen_drop != ""].copy()
    sel["drop"] = chosen_drop[chosen_drop != ""]
    sel["ref"] = chosen_ref[chosen_drop != ""]
    sel["mode"] = mode_tag
    funnel["n_stageA1_raw"] = len(sel)
    return sel, funnel


def select_channel_B(M: pd.DataFrame, prog: str, have: list[str], mode_tag: str) -> tuple[pd.DataFrame, dict]:
    """Apply frozen Stage B1 selection for z ~ 2.5-5.0 resolved massive quiescent / strong-Balmer-break galaxies."""
    cb = RULES["channel_B"]
    n = len(M)
    funnel = {"prog": prog, "mode": mode_tag, "n_master": n}
    req = ["f087", "f106", "f158", "f184"]
    if not all(f in have for f in req):
        funnel["n_stageB1"] = 0
        return M.iloc[:0].copy(), funnel

    has_f213 = "f213" in have
    cov = {f: M["ncov_" + f].to_numpy() > 0 for f in have}
    ndet = {f: M["ndet_" + f].to_numpy() for f in have}
    F4 = {f: np.nan_to_num(M["f4_" + f].to_numpy("f8"), nan=0.0) for f in have}
    E4 = {f: np.where(np.isfinite(M["e4_" + f]) & (M["e4_" + f] > 0), M["e4_" + f].to_numpy("f8"), np.inf) for f in have}
    F2 = {f: np.nan_to_num(M["f2_" + f].to_numpy("f8"), nan=0.0) for f in have}
    E2 = {f: np.where(np.isfinite(M["e2_" + f]) & (M["e2_" + f] > 0), M["e2_" + f].to_numpy("f8"), np.inf) for f in have}
    EE4 = {f: M["ee4_" + f].to_numpy("f8") for f in have}

    # B1.1 Coverage & High-S/N F184 (+ F213 or F158) in 19.5 <= m_F184 <= 24.2
    c_ok = cov["f087"] & cov["f106"] & cov["f158"] & cov["f184"]
    if "f062" in have:
        c_ok &= cov["f062"]
    if has_f213:
        c_ok &= cov["f213"]
    funnel["B_1_cov"] = int(c_ok.sum())

    sn184 = np.where(ndet["f184"] > 0, F2["f184"] / E2["f184"], 0.0)
    f184_ee4 = F4["f184"] / EE4["f184"]
    with np.errstate(divide="ignore", invalid="ignore"):
        m184 = np.where(f184_ee4 > 0, 31.4 - 2.5 * np.log10(f184_ee4), 99.0)
    m_f184_lim = cb.get("mag_f184_max_by_prog", {}).get(prog, cb["mag_f184_max"])
    c_ok &= (sn184 >= cb["cat_sn_f184_min"]) & (m184 >= cb["mag_f184_min"]) & (m184 <= m_f184_lim)
    if has_f213:
        sn213 = np.where(ndet["f213"] > 0, F2["f213"] / E2["f213"], 0.0)
        c_ok &= sn213 >= 12.0
    else:
        sn158 = np.where(ndet["f158"] > 0, F2["f158"] / E2["f158"], 0.0)
        c_ok &= sn158 >= 12.0
    c_ok &= ndet["f184"] >= np.maximum(1, 0.5 * M["ncov_f184"].to_numpy())
    c_ok &= M["clean_halo"].to_numpy(bool)
    funnel["B_2_sn_mag"] = int(c_ok.sum())

    # B1.2 Spatially resolved pre-screen (strictly excluding point sources / brown dwarfs / LRDs)
    r50 = M["r50_f184"].to_numpy("f8")
    fwhm = M["fwhm_f184"].to_numpy("f8")
    cog = np.where((F2["f184"] > 0) & (F4["f184"] > 0), (F4["f184"] / EE4["f184"]) / np.clip(F2["f184"] / float(EE["f184"][1]), 1e-9, None), 0.0)
    c_ok &= (r50 >= cb["cat_r50_min_arcsec"]) & (r50 <= 1.2) & (fwhm >= cb["cat_fwhm_min_arcsec"]) & (cog >= cb.get("cat_cog_min", 1.08))
    funnel["B_3_resolved"] = int(c_ok.sum())

    # B1.3 Balmer/4000A break + turnover curvature pre-screen (with 0.25 mag margin for forced pixel stage B2)
    def flux_or_2sig(f: str) -> np.ndarray:
        lim = 2.0 * M["sig_" + f].to_numpy("f8") * (float(EE[f][2]) / float(EE[f][1])) / EE4[f]
        val = np.where(ndet[f] > 0, F4[f] / EE4[f], 0.0)
        return np.maximum(val, np.where(np.isfinite(lim) & (lim > 0), lim, 1e-3))

    with np.errstate(divide="ignore", invalid="ignore"):
        c_106_184 = -2.5 * np.log10(flux_or_2sig("f106") / np.clip(f184_ee4, 1e-6, None))
        c_087_158 = -2.5 * np.log10(flux_or_2sig("f087") / np.clip(F4["f158"] / EE4["f158"], 1e-6, None))
        c_158_184 = -2.5 * np.log10(np.clip(F4["f158"] / EE4["f158"], 1e-6, None) / np.clip(f184_ee4, 1e-6, None))
        if "f062" in have:
            c_062_184 = -2.5 * np.log10(flux_or_2sig("f062") / np.clip(f184_ee4, 1e-6, None))
        else:
            c_062_184 = np.full(n, 9.9)

        if has_f213:
            f213_ee4 = np.clip(F4["f213"] / EE4["f213"], 1e-6, None)
            c_184_213 = -2.5 * np.log10(np.clip(f184_ee4, 1e-6, None) / f213_ee4)
            c_106_213 = -2.5 * np.log10(flux_or_2sig("f106") / f213_ee4)
            c_129_213 = -2.5 * np.log10(flux_or_2sig("f129") / f213_ee4) if "f129" in have else c_106_213
            blo = (
                (c_106_184 >= cb["blo_f106_f184_min"] - 0.20)
                & (c_087_158 >= cb["blo_f087_f158_min"] - 0.20)
                & (c_062_184 >= cb["blo_f062_f184_min"] - 0.25)
                & (c_184_213 <= cb["blo_f184_f213_max"] + 0.15)
                & ((c_106_184 - 2.2 * c_184_213) >= cb["blo_curv_f213_min"] - 0.20)
            )
            bhi = (
                (c_106_213 >= cb["bhi_f106_f213_min"] - 0.25)
                & (c_129_213 >= cb["bhi_f129_f213_min"] - 0.20)
                & (c_062_184 >= 3.4)
                & (c_184_213 <= cb["bhi_f184_f213_max"] + 0.15)
            )
            brk_ok = blo | bhi
        else:
            # 6-band field (1062, 1084): z ~ 2.4-3.0 regime (plus 1084 inside 1036 gets F213 measured in Stage B2!)
            in_1036_box = (
                (prog == "1084")
                & (M["ra"].to_numpy("f8") >= 263.85)
                & (M["ra"].to_numpy("f8") <= 264.95)
                & (M["dec"].to_numpy("f8") >= 72.80)
                & (M["dec"].to_numpy("f8") <= 73.36)
            )
            blo_no213 = (
                (c_106_184 >= cb["blo_f106_f184_min"] - 0.15)
                & (c_087_158 >= cb["blo_f087_f158_min"] - 0.15)
                & (c_062_184 >= cb["blo_f062_f184_min"] - 0.20)
                & (c_158_184 <= cb["blo_f158_f184_nof213_max"] + 0.10)
                & ((c_087_158 - 2.5 * c_158_184) >= cb["blo_curv_nof213_min"] - 0.15)
            )
            blo_1036 = in_1036_box & (c_106_184 >= cb["blo_f106_f184_min"] - 0.15) & (c_087_158 >= cb["blo_f087_f158_min"] - 0.15) & (c_158_184 <= 1.35)
            brk_ok = blo_no213 | blo_1036

    c_ok &= brk_ok
    funnel["n_stageB1"] = int(c_ok.sum())
    sel = M[c_ok].copy()
    sel["mode"] = mode_tag
    return sel, funnel


def pick_reference_stars(M: pd.DataFrame, target_cells: set[str], prog: str, max_per_cell: int = 8) -> pd.DataFrame:
    """Select unsaturated clean point-source reference stars in the candidate sky cells."""
    f_ref = "f184" if "f2_f184" in M.columns else "f158"
    sub = M[M["cell"].isin(target_cells)].copy()
    if len(sub) == 0:
        return sub
    f2 = sub["f2_" + f_ref].to_numpy("f8") / float(EE[f_ref][1])
    with np.errstate(divide="ignore", invalid="ignore"):
        mag = np.where(f2 > 0, 31.4 - 2.5 * np.log10(f2), 99.0)
    r50 = sub["r50_" + f_ref].to_numpy("f8")
    ext = sub["ext_" + f_ref].to_numpy("f8")
    sn = np.where(sub["e2_" + f_ref] > 0, sub["f2_" + f_ref] / sub["e2_" + f_ref], 0.0)
    st_mask = (mag >= 20.2) & (mag <= 23.0) & (r50 >= 0.092) & (r50 <= 0.118) & (ext <= 0.1) & (sn >= 40.0)
    stars = sub[st_mask].copy()
    stars["mag_ref"] = mag[st_mask]
    stars = stars.sort_values("mag_ref").groupby("cell").head(max_per_cell).reset_index(drop=True)
    stars.insert(0, "cid", [f"STAR_{prog}_{r.cell}_{int(round(r.x)):04d}_{int(round(r.y)):04d}" for r in stars.itertuples()])
    return stars[["cid", "prog", "cell", "x", "y", "ra", "dec", "mag_ref"]]


def build_pr627_positive_control() -> pd.DataFrame:
    """Load the 10 published PR 627 z = 7-8 F087 dropouts as our blind positive-control table."""
    p_csv = (
        PROJECT_ROOT
        / "agy"
        / "common"
        / "skydex_mirror"
        / "findings"
        / "code"
        / "roman-pfac-edfs-z7-dropout-candidates"
        / "candidates_final.csv"
    )
    df = pd.read_csv(p_csv)
    out = []
    for i, r in df.iterrows():
        prog = str(r.get("prog", "1084" if float(r["dec"]) > 0 else "1062"))
        out.append({
            "cid": f"POSCTRL_{i+1:02d}_{r.get('name', '').replace(' ', '_')}",
            "name": r.get("name", f"PR627_{i+1}"),
            "prog": prog,
            "cell": r.get("cell", ""),
            "x": float(r.get("x", np.nan)),
            "y": float(r.get("y", np.nan)),
            "ra": float(r["ra"]),
            "dec": float(r["dec"]),
            "z_pr627": float(r.get("z_best", r.get("z_phot", 7.2))),
        })
    res = pd.DataFrame(out)
    (WORK / "presel").mkdir(parents=True, exist_ok=True)
    res.to_csv(WORK / "presel" / "positive_ctrl_pr627.csv", index=False)
    return res


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--progs", default=",".join(ALL_PROGS))
    args = ap.parse_args()
    run_progs = [p.strip() for p in args.progs.split(",") if p.strip()]

    (WORK / "presel").mkdir(parents=True, exist_ok=True)

    chanA_funnels = []
    chanB_funnels = []
    all_chanA_real = []
    all_chanA_rev = []
    all_chanA_shuf = []
    all_chanB_real = []
    all_stars = []

    for prog in run_progs:
        rng = np.random.default_rng(20261212 + (ALL_PROGS.index(prog) if prog in ALL_PROGS else int(prog)))
        M_raw = load_program_master(prog)
        have = [f for f in ORDER if ("ncov_" + f in M_raw.columns) and (M_raw["ncov_" + f].max() > 0)]
        nf = len(have)
        n = len(M_raw)
        M = prepare_master_arrays(M_raw, have)
        ident_str = ";".join(f"{f}>{f}" for f in have)

        # --- CHANNEL A: Real ---
        ca_real, fa_real = select_channel_A(M, prog, have, "real")
        ca_real["relabel"] = ident_str
        k_q = check_quad_and_0p6_blue_veto_cached(ca_real, prog, is_chan_a=True)
        ca_real = ca_real[k_q].reset_index(drop=True)
        fa_real["n_after_quad_0p6"] = len(ca_real)
        if prog == "1062" and len(ca_real) > 0:
            k_euc = apply_euclid_q1_vis_veto_1062(ca_real)
            ca_real = ca_real[k_euc].reset_index(drop=True)
        fa_real["n_stageA1_final"] = len(ca_real)
        fa_real["n_f106_drop"] = int((ca_real["drop"] == "f106").sum()) if len(ca_real) else 0
        fa_real["n_f129_drop"] = int((ca_real["drop"] == "f129").sum()) if len(ca_real) else 0
        ca_real.insert(0, "cid", [f"CA_{prog}_{r.cell}_{int(round(r.x)):04d}_{int(round(r.y)):04d}" for r in ca_real.itertuples()])
        ca_real.to_csv(WORK / "presel" / f"chanA_{prog}_real.csv", index=False)
        all_chanA_real.append(ca_real)
        chanA_funnels.append(fa_real)

        # --- CHANNEL A: Reversed-Filter Control ---
        mir = np.tile(np.arange(nf)[::-1], (n, 1))
        M_rev = permute_master(M, have, mir)
        ca_rev, fa_rev = select_channel_A(M_rev, prog, have, "reversed")
        ca_rev["relabel"] = ";".join(f"{have[nf - 1 - j]}>{have[j]}" for j in range(nf))
        k_qr = check_quad_and_0p6_blue_veto_cached(ca_rev, prog, is_chan_a=True)
        ca_rev = ca_rev[k_qr].reset_index(drop=True)
        fa_rev["n_after_quad_0p6"] = len(ca_rev)
        fa_rev["n_stageA1_final"] = len(ca_rev)
        fa_rev["n_f106_drop"] = int((ca_rev["drop"] == "f106").sum()) if len(ca_rev) else 0
        fa_rev["n_f129_drop"] = int((ca_rev["drop"] == "f129").sum()) if len(ca_rev) else 0
        ca_rev.insert(0, "cid", [f"CAREV_{prog}_{r.cell}_{int(round(r.x)):04d}_{int(round(r.y)):04d}" for r in ca_rev.itertuples()])
        ca_rev.to_csv(WORK / "presel" / f"chanA_{prog}_reversed.csv", index=False)
        all_chanA_rev.append(ca_rev)
        chanA_funnels.append(fa_rev)

        # --- CHANNEL A & B: Flux-Shuffled Controls (5 realizations; exact mathematical pre-subset to sources whose max flux across ALL filters can pass mag_max!) ---
        f_min_shuf = min(
            10.0 ** (-0.4 * (RULES["channel_A"]["mag_ref_max"][prog] - 31.4)),
            10.0 ** (-0.4 * (RULES["channel_B"]["mag_f184_max"] - 31.4)),
        ) * 0.95
        fmax_any = np.max(
            [
                np.maximum(
                    np.nan_to_num(M["f2_" + f].to_numpy("f8"), nan=0.0) / float(EE[f][1]),
                    np.nan_to_num(M["f4_" + f].to_numpy("f8"), nan=0.0) / float(EE[f][2]),
                )
                for f in have
            ],
            axis=0,
        )
        M_sub = M[fmax_any >= f_min_shuf].reset_index(drop=True)
        n_sub = len(M_sub)
        cov_mat = np.array([M_sub["ncov_" + f].to_numpy() > 0 for f in have]).T
        ncv_tot = cov_mat.sum(axis=1)
        shuf_counts_a = []
        shuf_counts_b = []
        shuf_sample_a = None
        for irep in range(5):
            keyr = rng.random((n_sub, nf))
            keyr[~cov_mat] = 2.0
            srt = np.argsort(keyr, axis=1)
            mp = np.tile(np.arange(nf), (n_sub, 1))
            for i_nc in np.unique(ncv_tot):
                if i_nc < 2:
                    continue
                ridx = np.where(ncv_tot == i_nc)[0]
                covidx = np.array([np.where(c)[0] for c in cov_mat[ridx]])
                mp[ridx[:, None], covidx] = srt[ridx, :i_nc]
            M_sh = permute_master(M_sub, have, mp)
            ca_sh, _ = select_channel_A(M_sh, prog, have, f"shuffled_{irep}")
            if len(ca_sh) > 0:
                ca_sh["relabel"] = [";".join(f"{have[mp[idx_orig, j]]}>{have[j]}" for j in range(nf)) for idx_orig in ca_sh.index]
                k_qs = check_quad_and_0p6_blue_veto_cached(ca_sh, prog, is_chan_a=True)
                ca_sh = ca_sh[k_qs].reset_index(drop=True)
            shuf_counts_a.append(len(ca_sh))
            if irep == 0:
                ca_sh.insert(0, "cid", [f"CASHUF_{prog}_{r.cell}_{int(round(r.x)):04d}_{int(round(r.y)):04d}" for r in ca_sh.itertuples()])
                shuf_sample_a = ca_sh

            cb_sh, _ = select_channel_B(M_sh, prog, have, f"shuffled_{irep}")
            shuf_counts_b.append(len(cb_sh))

        if shuf_sample_a is not None:
            shuf_sample_a.to_csv(WORK / "presel" / f"chanA_{prog}_shuffled0.csv", index=False)
            all_chanA_shuf.append(shuf_sample_a)
        chanA_funnels.append({
            "prog": prog,
            "mode": "shuffled_5x_mean",
            "n_master": n,
            "n_stageA1_final": round(float(np.mean(shuf_counts_a)), 2),
            "shuffled_std": round(float(np.std(shuf_counts_a)), 2),
        })

        # --- CHANNEL B: Real ---
        cb_real, fb_real = select_channel_B(M, prog, have, "real")
        cb_real["relabel"] = ident_str
        if prog == "1062" and len(cb_real) > 0:
            # Tag Euclid VIS SNR if any (not vetoing weak rest-UV unless m062-m184 < 3.0 in pixel stage)
            pass
        cb_real.insert(0, "cid", [f"CB_{prog}_{r.cell}_{int(round(r.x)):04d}_{int(round(r.y)):04d}" for r in cb_real.itertuples()])
        cb_real.to_csv(WORK / "presel" / f"chanB_{prog}_real.csv", index=False)
        all_chanB_real.append(cb_real)
        fb_real["shuffled_5x_mean"] = round(float(np.mean(shuf_counts_b)), 2)
        fb_real["shuffled_5x_std"] = round(float(np.std(shuf_counts_b)), 2)
        chanB_funnels.append(fb_real)

        # Reference stars in all cells with a Channel A or Channel B candidate
        t_cells = set(ca_real["cell"].unique()) | set(cb_real["cell"].unique())
        st_p = WORK / "presel" / f"stars_ref_{prog}.csv"
        if t_cells:
            pick_reference_stars(M, t_cells, prog).to_csv(st_p, index=False)
        elif st_p.exists():
            st_p.unlink()

        pd.DataFrame([r for r in chanA_funnels if r["prog"] == prog]).to_csv(WORK / "presel" / f"funnelA_{prog}.csv", index=False)
        pd.DataFrame([r for r in chanB_funnels if r["prog"] == prog]).to_csv(WORK / "presel" / f"funnelB_{prog}.csv", index=False)

        print(
            f"[{prog}] master={n:7d} | ChanA real={len(ca_real):3d} (F106={fa_real['n_f106_drop']}, F129={fa_real['n_f129_drop']}), "
            f"rev={len(ca_rev):3d}, shuf={np.mean(shuf_counts_a):.1f}+-{np.std(shuf_counts_a):.1f} | "
            f"ChanB real={len(cb_real):3d}, shuf={np.mean(shuf_counts_b):.1f}+-{np.std(shuf_counts_b):.1f}",
            flush=True,
        )

    # Aggregate across all programs processed so far
    def _agg(pattern: str, out_fn: str) -> None:
        fs = sorted(glob.glob(str(WORK / "presel" / pattern)))
        dfs = [pd.read_csv(f, dtype={"prog": str}) for f in fs if os.path.getsize(f) > 5]
        if dfs:
            pd.concat(dfs, ignore_index=True).to_csv(WORK / "presel" / out_fn, index=False)

    _agg("funnelA_*.csv", "funnel_chanA_stageA1.csv")
    _agg("funnelB_*.csv", "funnel_chanB_stageB1.csv")
    _agg("chanA_*_real.csv", "all_chanA_real.csv")
    _agg("chanA_*_reversed.csv", "all_chanA_reversed.csv")
    _agg("chanA_*_shuffled0.csv", "all_chanA_shuffled0.csv")
    _agg("chanB_*_real.csv", "all_chanB_real.csv")
    _agg("stars_ref_[0-9]*.csv", "stars_ref_all.csv")

    pos = build_pr627_positive_control()
    print(f"Prepared {len(pos)} PR 627 z=7-8 positive controls -> work/presel/positive_ctrl_pr627.csv", flush=True)


if __name__ == "__main__":
    main()
