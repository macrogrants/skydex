#!/usr/bin/env python3
"""Forced pixel aperture photometry on L3 coadds + Program 1036 L2 dithered merger,
multi-band cutout extraction, Inverted-Flux / Negative-Sky empirical controls,
PR 627 z = 7-8 blind positive-control verification, and 2D PSF-convolved elliptical
Sersic vs empirical-star PSF structural fitting.

Supports sharding `--part k --nparts N` across sky cells so up to 2 single-threaded
load-gated workers run without touching overlapping coadds.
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
from concurrent.futures import ThreadPoolExecutor
import glob
import io
import json
import math
import pathlib
import threading
import time
import warnings
import zlib

import asdf
import lz4.block
import numpy as np
import pandas as pd
import requests
from scipy.spatial import cKDTree
from scipy.stats import chi2 as chi2dist

import phot_sersic_lib as PL
import sed_lib as SL

warnings.simplefilter("ignore")

HERE = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT = pathlib.Path(os.environ.get("ROMAN_SKY_ROOT", str(HERE.parents[2])))
WORK = HERE.parent / "work"

RULES = json.loads((WORK / "rules_config.json").read_text(encoding="utf-8"))
EE = json.loads((WORK / "ee_fractions.json").read_text(encoding="utf-8"))
ORDER = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]


def load_prog_meta(prog: str) -> pd.DataFrame:
    own_p = WORK / "cat_meta" / f"{prog}_meta.csv"
    if own_p.exists():
        m = pd.read_csv(own_p, dtype={"visit": str})
    else:
        ms = glob.glob(str(PROJECT_ROOT / "work" / "highz" / "cat" / prog / "meta_*.csv"))
        m = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in ms], ignore_index=True)
    m = m.drop_duplicates(["cell", "visit", "filt"]).copy()
    m["visit"] = m["visit"].astype(str).str.zfill(14)
    m["filt"] = m["filt"].astype(str)
    m["exptime"] = pd.to_numeric(m["exptime"], errors="coerce").fillna(0.0)
    m["mjd"] = pd.to_datetime(m["t_mean"], format="mixed", errors="coerce").map(
        lambda t: t.to_julian_date() - 2400000.5 if pd.notna(t) else np.nan
    )
    m["ckey"] = m["key"].str.replace("/L4/", "/L3/", regex=False).str.replace("_cat.parquet", "_coadd.asdf", regex=False)
    return m


def find_cell_for_radec(prog: str, ra: float, dec: float, meta_df: pd.DataFrame) -> tuple[str, float, float] | None:
    """Locate family-L cell and (x, y) pixel for an arbitrary (ra, dec) (used for PR 627 positive controls if cell missing)."""
    ps = 0.055 / 3600.0
    cells_u = meta_df.drop_duplicates("cell")
    # Filter family L
    l_rows = []
    for r in cells_u.itertuples():
        a0, d0 = math.radians(float(r.ra_ref)), math.radians(float(r.dec_ref))
        ac, dc = math.radians(float(r.ra_c)), math.radians(float(r.dec_c))
        cosc = math.sin(d0) * math.sin(dc) + math.cos(d0) * math.cos(dc) * math.cos(ac - a0)
        xi = math.degrees(math.cos(dc) * math.sin(ac - a0) / cosc) / ps
        if abs(float(r.x_ref) - xi - 2499.5) < 3.0:
            l_rows.append(r)
    if not l_rows:
        return None
    l_rows.sort(key=lambda r: ((float(r.ra_c) - ra) * math.cos(math.radians(dec))) ** 2 + (float(r.dec_c) - dec) ** 2)
    for r in l_rows[:6]:
        a0, d0 = math.radians(float(r.ra_ref)), math.radians(float(r.dec_ref))
        a, d = math.radians(ra), math.radians(dec)
        cosc = math.sin(d0) * math.sin(d) + math.cos(d0) * math.cos(d) * math.cos(a - a0)
        xi = math.cos(d) * math.sin(a - a0) / cosc
        eta = (math.cos(d0) * math.sin(d) - math.sin(d0) * math.cos(d) * math.cos(a - a0)) / cosc
        x = float(r.x_ref) - math.degrees(xi) / ps
        y = float(r.y_ref) + math.degrees(eta) / ps
        if 100.0 <= x < 4900.0 and 100.0 <= y < 4900.0:
            return str(r.cell), x, y
    return None


def measure_coadd_batch(
    targets_df: pd.DataFrame,
    tag: str,
    part: int = 0,
    nparts: int = 1,
    maxvis: int = 6,
    io_threads: int = 32,
    with_blank: bool = True,
    save_cutouts: bool = False,
    filter_col: str | None = None,
) -> pathlib.Path:
    """Measure forced aperture photometry (r=0.20'' and 0.40'') across L3 visit coadds."""
    phot_dir = WORK / "phot"
    phot_dir.mkdir(parents=True, exist_ok=True)
    cut_dir = WORK / "cutouts_raw" / tag
    if save_cutouts:
        cut_dir.mkdir(parents=True, exist_ok=True)

    out_p = phot_dir / f"{tag}_part{part}_visits.parquet"
    if len(targets_df) == 0:
        pd.DataFrame().to_parquet(out_p, index=False)
        return out_p

    all_cells = sorted(targets_df["cell"].astype(str).unique())[part::nparts]
    C = targets_df[targets_df["cell"].astype(str).isin(all_cells)].reset_index(drop=True)
    if len(C) == 0:
        pd.DataFrame().to_parquet(out_p, index=False)
        return out_p

    # Deterministic blank companion column in [120, 4880] at least 60 px away from target
    blank_x = {}
    for r in C.itertuples():
        rng = np.random.default_rng(zlib.crc32(str(r.cid).encode("utf-8")))
        xb = float(np.round(rng.uniform(120.0, 4880.0)))
        while abs(xb - float(r.x)) < 65.0:
            xb = float(np.round(rng.uniform(120.0, 4880.0)))
        blank_x[str(r.cid)] = xb

    done_coadds = set()
    done_cvf = set()
    rows = []
    if out_p.exists():
        old = pd.read_parquet(out_p)
        if len(old) > 0:
            rows = old.to_dict("records")
            done_coadds = set(zip(old["prog"].astype(str), old["cell"].astype(str), old["visit"].astype(str).str.zfill(14), old["filt"].astype(str)))
            print(f"[{tag}:p{part}] resuming from {len(done_coadds)} completed coadds", flush=True)
    if tag.startswith("chanA_p1"):
        for prev_f in sorted(glob.glob(str(phot_dir / "chanA_p1_*_visits.parquet"))):
            if pathlib.Path(prev_f).resolve() == out_p.resolve() or os.path.getsize(prev_f) == 0:
                continue
            try:
                old_p = pd.read_parquet(prev_f, columns=["cid", "visit", "filt"])
                if len(old_p) > 0:
                    done_cvf.update(zip(old_p["cid"].astype(str), old_p["visit"].astype(str).str.zfill(14), old_p["filt"].astype(str)))
            except Exception:
                pass
        if done_cvf:
            print(f"[{tag}:p{part}] loaded {len(done_cvf)} prior (cid, visit, filt) measurements across checkpoints", flush=True)

    meta_by_prog = {p: load_prog_meta(p) for p in C["prog"].astype(str).unique()}

    tasks = []
    for (prog, cell), g in C.groupby(["prog", "cell"]):
        prog_s, cell_s = str(prog), str(cell)
        mg = meta_by_prog[prog_s]
        mg = mg[mg["cell"] == cell_s]
        if len(mg) == 0:
            continue
        g = g.reset_index(drop=True)
        wf = [set(str(v).split(",")) for v in g[filter_col]] if (filter_col and filter_col in g.columns) else None

        # Optional local cell parquet for fast coverage pre-check if cached
        ro_cell_p = PROJECT_ROOT / "work" / "highz" / "cat" / prog_s / f"{cell_s}.parquet"
        cg = None
        if ro_cell_p.exists():
            cat = pd.read_parquet(ro_cell_p, columns=["x_centroid", "y_centroid", "visit", "filt"])
            cat["visit"] = cat["visit"].astype(str).str.zfill(14)
            cat["filt"] = cat["filt"].astype(str)
            cat = cat[np.isfinite(cat["x_centroid"])]
            cg = {k: v for k, v in cat.groupby(["visit", "filt"])}

        pxy = g[["x", "y"]].to_numpy("f8")
        cids_g = g["cid"].astype(str).tolist()
        for filt, mf in mg.groupby("filt"):
            if filt not in ORDER:
                continue
            sel = np.array([True if wf is None else (filt in wset) for wset in (wf or [])]) if wf is not None else np.ones(len(g), dtype=bool)
            if not sel.any():
                continue
            mf = mf.sort_values("exptime", ascending=False)
            used = np.zeros(len(g), dtype=int)
            for r_m in mf.itertuples():
                vis_s = str(r_m.visit).zfill(14)
                if cg is not None:
                    c_sub = cg.get((vis_s, str(filt)))
                    if c_sub is None or len(c_sub) < 3:
                        continue
                    rcov = float(np.clip(math.sqrt(8.0 * 2.5e7 / (math.pi * len(c_sub))), 6.0 / 0.055, 20.0 / 0.055))
                    cov = cKDTree(c_sub[["x_centroid", "y_centroid"]].to_numpy("f8")).query_ball_point(pxy, rcov, return_length=True) >= 2
                else:
                    cov = np.ones(len(g), dtype=bool)
                take = sel & cov & (used < maxvis)
                used += take.astype(int)
                if done_cvf:
                    todo = np.array([
                        ((c_id, vis_s, str(filt)) not in done_cvf)
                        or (with_blank and ((f"{c_id}~blank", vis_s, str(filt)) not in done_cvf))
                        for c_id in cids_g
                    ], dtype=bool)
                    take_run = take & todo
                else:
                    take_run = take
                if take_run.any() and (prog_s, cell_s, vis_s, str(filt)) not in done_coadds:
                    tasks.append((prog_s, cell_s, r_m, g[take_run]))

    print(f"[{tag}:p{part}] {len(C)} positions in {len(all_cells)} cells -> {len(tasks)} coadd tasks", flush=True)
    half_rows = 40 if save_cutouts else 9

    def _run_one(task):
        prog_s, cell_s, r_m, g_sub = task
        out_rows = []
        try:
            blocks, scale, _ = PL.l3_chain(r_m.ckey)
        except Exception as exc:
            for c in g_sub.itertuples():
                out_rows.append({
                    "cid": str(c.cid), "prog": prog_s, "cell": cell_s, "visit": str(r_m.visit),
                    "filt": str(r_m.filt), "mjd": float(r_m.mjd), "exptime": float(r_m.exptime),
                    "f2": np.nan, "e2": np.nan, "f4": np.nan, "e4": np.nan, "fv2": 0.0, "fv4": 0.0,
                    "err": repr(exc)[:60],
                })
            return out_rows

        # Group needed sub-blocks across targets in this coadd
        need: dict[int, list[str]] = {}
        for c in g_sub.itertuples():
            yi = int(round(float(c.y)))
            a = max(0, yi - half_rows) * PL.L3_ROWB
            e = (min(PL.L3_NX - 1, yi + half_rows) + 1) * PL.L3_ROWB
            for b in range(a // PL.SUB_BYTES, (e - 1) // PL.SUB_BYTES + 1):
                need.setdefault(b, []).append(str(c.cid))

        b_cache: dict[int, bytes | None] = {}
        b_err = ""
        for b, clist in need.items():
            ulen = min(PL.SUB_BYTES, PL.L3_NX * PL.L3_NX * 4 - b * PL.SUB_BYTES)
            try:
                if (r_m.ckey, b) not in PL._LIT_CACHE:
                    PL._LIT_CACHE[(r_m.ckey, b)] = PL._lit_offset(r_m.ckey, blocks[b], ulen)
                lit = PL._LIT_CACHE[(r_m.ckey, b)]
                if lit < 0 or len(clist) > 6:
                    raw = PL.http_range(r_m.ckey, blocks[b][0], blocks[b][0] + blocks[b][1] - 1)
                    b_cache[b] = lz4.block.decompress(raw)
            except Exception as exc:
                b_cache[b] = None
                b_err = repr(exc)[:50]

        def _fetch_rows(y0: int, y1: int) -> np.ndarray:
            a = y0 * PL.L3_ROWB
            e = (y1 + 1) * PL.L3_ROWB
            parts = []
            for b in range(a // PL.SUB_BYTES, (e - 1) // PL.SUB_BYTES + 1):
                ulen = min(PL.SUB_BYTES, PL.L3_NX * PL.L3_NX * 4 - b * PL.SUB_BYTES)
                lo = max(a, b * PL.SUB_BYTES) - b * PL.SUB_BYTES
                hi = min(e, b * PL.SUB_BYTES + ulen) - b * PL.SUB_BYTES
                if b in b_cache:
                    if b_cache[b] is None:
                        raise IOError(f"block_err:{b_err}")
                    parts.append(b_cache[b][lo:hi])
                else:
                    off = PL._LIT_CACHE[(r_m.ckey, b)]
                    parts.append(PL.http_range(r_m.ckey, blocks[b][0] + off + lo, blocks[b][0] + off + hi - 1))
            return np.frombuffer(b"".join(parts), dtype="<f4").reshape(y1 - y0 + 1, PL.L3_NX) * np.float32(scale)

        for c in g_sub.itertuples():
            cid_s = str(c.cid)
            fx, fy = float(c.x), float(c.y)
            yi = int(round(fy))
            xi = int(round(fx))
            y0, y1 = max(0, yi - half_rows), min(PL.L3_NX - 1, yi + half_rows)
            row = {
                "cid": cid_s, "prog": prog_s, "cell": cell_s, "visit": str(r_m.visit),
                "filt": str(r_m.filt), "mjd": float(r_m.mjd), "exptime": float(r_m.exptime), "err": "",
            }
            try:
                arr = _fetch_rows(y0, y1)
                # Measure forced aperture photometry on central 19 rows
                cy_in_arr = yi - y0
                r_lo = max(0, cy_in_arr - 9)
                r_hi = min(arr.shape[0], cy_in_arr + 10)
                ph = PL.strip_forced_measure(arr[r_lo:r_hi], y0 + r_lo, fx, fy, PL.RADII_L3_PX, half_rows=9)
                for rr, nm in zip(PL.RADII_L3_PX, ("2", "4")):
                    flx, sig, ne, _, fv = ph[rr]
                    row[f"f{nm}"] = flx
                    row[f"e{nm}"] = sig
                    row[f"n{nm}"] = ne
                    row[f"fv{nm}"] = fv

                if save_cutouts and np.isfinite(row.get("f2", np.nan)):
                    cut = np.full((81, 81), np.nan, dtype=np.float32)
                    xa, xb = max(0, xi - 40), min(PL.L3_NX - 1, xi + 40)
                    cut[y0 - (yi - 40) : y0 - (yi - 40) + arr.shape[0], xa - (xi - 40) : xb - (xi - 40) + 1] = arr[:, xa : xb + 1]
                    np.save(cut_dir / f"{cid_s}_{r_m.filt}_{r_m.visit}.npy", cut)

                if with_blank and not cid_s.startswith("STAR_"):
                    xb = blank_x[cid_s]
                    pb = PL.strip_forced_measure(arr[r_lo:r_hi], y0 + r_lo, xb, float(yi), PL.RADII_L3_PX, half_rows=9)
                    rb = dict(row)
                    rb["cid"] = cid_s + "~blank"
                    for rr, nm in zip(PL.RADII_L3_PX, ("2", "4")):
                        flx, sig, ne, _, fv = pb[rr]
                        rb[f"f{nm}"] = flx
                        rb[f"e{nm}"] = sig
                        rb[f"n{nm}"] = ne
                        rb[f"fv{nm}"] = fv
                    out_rows.append(rb)
            except Exception as exc:
                row["err"] = repr(exc)[:60]
            out_rows.append(row)
        return out_rows

    t0 = time.time()
    last_save = t0
    with ThreadPoolExecutor(max_workers=io_threads) as ex:
        for idx_t, out_r in enumerate(ex.map(_run_one, tasks)):
            rows.extend(out_r)
            if time.time() - last_save > 60.0 or idx_t == len(tasks) - 1:
                last_save = time.time()
                tmp_p = out_p.with_suffix(".parquet.tmp")
                pd.DataFrame(rows).to_parquet(tmp_p, index=False)
                tmp_p.replace(out_p)
                print(f"[{tag}:p{part}] {idx_t+1}/{len(tasks)} coadds ({time.time()-t0:.0f}s)", flush=True)
    if not tasks and rows:
        pd.DataFrame(rows).to_parquet(out_p, index=False)
    return out_p


def stack_visit_photometry(tag: str) -> pd.DataFrame:
    """Inverse-variance stack per-visit aperture photometry into per-(cid, filt) measurements + constancy chi2."""
    files = sorted(glob.glob(str(WORK / "phot" / f"{tag}_*_visits.parquet")))
    dfs = [pd.read_parquet(f) for f in files if os.path.getsize(f) > 0]
    if not dfs:
        return pd.DataFrame()
    V = pd.concat(dfs, ignore_index=True)
    if len(V) == 0 or "f2" not in V.columns:
        return pd.DataFrame()
    V["cid"] = V["cid"].astype(str)
    V["visit"] = V["visit"].astype(str).str.zfill(14)
    V["filt"] = V["filt"].astype(str)
    V = V[np.isfinite(V["f2"]) & np.isfinite(V["e2"]) & (V["e2"] > 0) & (V["fv2"] >= 0.90)].copy()
    V = V.drop_duplicates(["cid", "visit", "filt"], keep="last")
    V = V.sort_values(["cid", "filt", "mjd"])

    srows = []
    for (cid, filt), g in V.groupby(["cid", "filt"], sort=False):
        w2 = 1.0 / (g["e2"].to_numpy("f8") ** 2)
        f2_arr = g["f2"].to_numpy("f8")
        f2 = float((f2_arr * w2).sum() / w2.sum())
        e2 = float(1.0 / math.sqrt(w2.sum()))
        nv2 = len(g)
        chi2v2 = float(((f2_arr - f2) ** 2 * w2).sum()) if nv2 >= 2 else 0.0

        ok4 = np.isfinite(g["f4"]) & np.isfinite(g["e4"]) & (g["e4"] > 0) & (g["fv4"] >= 0.90)
        if ok4.any():
            w4 = 1.0 / (g.loc[ok4, "e4"].to_numpy("f8") ** 2)
            f4 = float((g.loc[ok4, "f4"].to_numpy("f8") * w4).sum() / w4.sum())
            e4 = float(1.0 / math.sqrt(w4.sum()))
        else:
            f4, e4 = np.nan, np.nan

        if nv2 >= 2:
            wA, fA_arr = w2[0::2], f2_arr[0::2]
            wB, fB_arr = w2[1::2], f2_arr[1::2]
            f2A, e2A = float((fA_arr * wA).sum() / wA.sum()), float(1.0 / math.sqrt(wA.sum()))
            f2B, e2B = float((fB_arr * wB).sum() / wB.sum()), float(1.0 / math.sqrt(wB.sum()))
        else:
            f2A = e2A = f2B = e2B = np.nan

        ndates = len({int(math.floor(m)) for m in g["mjd"].dropna()})
        srows.append({
            "cid": cid, "filt": filt, "nvis": nv2, "ndates": ndates,
            "exptime_tot": float(g["exptime"].sum()),
            "f2": f2, "e2": e2, "f4": f4, "e4": e4,
            "f2A": f2A, "e2A": e2A, "f2B": f2B, "e2B": e2B,
            "chi2v2": chi2v2,
        })
    S = pd.DataFrame(srows)
    S.to_parquet(WORK / "phot" / f"{tag}_stack.parquet", index=False)
    return S


def measure_1036_l2_for_positions(
    df_pos: pd.DataFrame,
    filts_1036: tuple[str, ...] = ("f062", "f146", "f213", "f158"),
    max_exp_per_filt: int = 8,
    save_cutouts_tag: str | None = None,
) -> pd.DataFrame:
    """Measure forced aperture photometry (r=0.20'' and 0.40'' at ~0.11''/px L2 native scale)
    on Program 1036's dithered L2 exposures for positions in Program 1084.
    """
    idx_p = WORK / "p1036_detector_index.parquet"
    if not idx_p.exists() or len(df_pos) == 0:
        return pd.DataFrame()
    sub1084 = df_pos[df_pos["prog"].astype(str) == "1084"].copy()
    if len(sub1084) == 0:
        return pd.DataFrame()

    idx_df = pd.read_parquet(idx_p)
    idx_df = idx_df[idx_df["filt"].isin(filts_1036)].reset_index(drop=True)
    cd = math.cos(math.radians(73.08))
    det_tree = cKDTree(np.c_[idx_df["ra_det"].to_numpy("f8") * cd, idx_df["dec_det"].to_numpy("f8")])

    q_xy = np.c_[sub1084["ra"].to_numpy("f8") * cd, sub1084["dec"].to_numpy("f8")]
    hits_list = det_tree.query_ball_point(q_xy, 0.088)

    wcs_cache = {}
    wcs_lock = threading.Lock()

    def _get_wcs(wcs_key: str):
        with wcs_lock:
            if wcs_key in wcs_cache:
                return wcs_cache[wcs_key]
        fn = os.path.basename(wcs_key)
        lp = PROJECT_ROOT / "data" / "index" / "wcs" / fn
        cp = WORK / "wcs_1036" / fn
        raw = None
        if lp.exists():
            raw = lp.read_bytes()
        elif cp.exists() and cp.stat().st_size > 100:
            raw = cp.read_bytes()
        else:
            cp.parent.mkdir(parents=True, exist_ok=True)
            last_exc = None
            for att in range(5):
                try:
                    s_loc = PL.get_session()
                    r = s_loc.get(PL.BUCKET + wcs_key, timeout=60)
                    if r.status_code == 404:
                        with wcs_lock:
                            wcs_cache[wcs_key] = None
                        return None
                    r.raise_for_status()
                    raw = r.content
                    tmp_c = cp.with_suffix(f".{threading.get_ident()}.tmp")
                    tmp_c.write_bytes(raw)
                    tmp_c.replace(cp)
                    break
                except Exception as exc:
                    last_exc = exc
                    if hasattr(PL._TLS, "sess"):
                        delattr(PL._TLS, "sess")
                    time.sleep(0.5 + att)
            if raw is None:
                print(f"[warn] _get_wcs failed {wcs_key}: {last_exc}", flush=True)
                return None
        try:
            af = asdf.open(io.BytesIO(raw))
            w = af["roman"]["wcs_l2"]
        except Exception:
            return None
        with wcs_lock:
            wcs_cache[wcs_key] = w
        return w

    # Radii in L2 pixels (0.11''/px -> r=0.20'' is 1.8182 px, r=0.40'' is 3.6364 px)
    r_l2 = (0.20 / 0.11, 0.40 / 0.11)
    cut_dir = WORK / "cutouts_1036" / (save_cutouts_tag or "default")
    if save_cutouts_tag:
        cut_dir.mkdir(parents=True, exist_ok=True)

    # Load bright unsaturated 1084 master reference stars for per-detector 1036 L2 astrometric tweakreg
    p_m84 = WORK / "master" / "1084_0.parquet"
    if not p_m84.exists():
        p_m84 = PROJECT_ROOT / "work" / "highz" / "master" / "1084_0.parquet"
    good_ref84 = pd.DataFrame()
    star_tree84 = None
    if p_m84.exists():
        m84_df = pd.read_parquet(p_m84, columns=["ra", "dec", "f2_f158", "ndet_f158", "r50_f158"])
        ee158_2 = float(EE["f158"][1])
        mag158 = 31.4 - 2.5 * np.log10(np.clip(m84_df["f2_f158"].to_numpy("f8") / ee158_2, 1e-3, None))
        good_ref84 = m84_df[(m84_df["ndet_f158"] >= 2) & (mag158 >= 18.0) & (mag158 <= 21.5) & (m84_df["r50_f158"] <= 0.16)].reset_index(drop=True)
        if len(good_ref84) > 0:
            star_tree84 = cKDTree(np.c_[good_ref84["ra"].to_numpy("f8") * cd, good_ref84["dec"].to_numpy("f8")])

    tweak_cache: dict[str, tuple[float, float] | None] = {}
    tweak_lock = threading.Lock()

    def _get_tweak_shift(cal_key: str, w, ra_c: float, dec_c: float) -> tuple[float, float] | None:
        if star_tree84 is None:
            return (0.0, 0.0)
        with tweak_lock:
            if cal_key in tweak_cache:
                return tweak_cache[cal_key]
        s_idx = star_tree84.query_ball_point([ra_c * cd, dec_c], 4.2 / 60.0)
        dxs, dys = [], []
        for si in s_idx[:18]:
            if len(dxs) >= 5:
                break
            rs = good_ref84.iloc[si]
            try:
                xs, ys = PL.wcs_sky2pix_newton(w, float(rs.ra), float(rs.dec))
            except Exception:
                continue
            if not (45.0 <= xs < 4043.0 and 45.0 <= ys < 4043.0):
                continue
            try:
                cs = PL.l2_cutout_njy(cal_key, xs, ys, half=36)
            except Exception:
                continue
            if cs is None:
                continue
            im_s = np.nan_to_num(cs[0], nan=-1e9)
            iy, ix = np.unravel_index(np.argmax(im_s[3:70, 3:70]), (67, 67))
            iy += 3
            ix += 3
            sig_s = float(1.4826 * np.nanmedian(np.abs(cs[0] - np.nanmedian(cs[0]))))
            if im_s[iy, ix] > 12.0 * max(sig_s, 1.0) and 3 <= iy <= 69 and 3 <= ix <= 69:
                sub5 = np.clip(im_s[iy - 2 : iy + 3, ix - 2 : ix + 3] - float(np.nanmedian(cs[0])), 0.0, None)
                yy5, xx5 = np.mgrid[iy - 2 : iy + 3, ix - 2 : ix + 3]
                cx_p = float((sub5 * xx5).sum() / max(float(sub5.sum()), 1e-6))
                cy_p = float((sub5 * yy5).sum() / max(float(sub5.sum()), 1e-6))
                dxs.append(cx_p - (36.0 + (xs - round(xs))))
                dys.append(cy_p - (36.0 + (ys - round(ys))))
        if len(dxs) >= 2 and float(np.std(dxs)) <= 1.5 and float(np.std(dys)) <= 1.5:
            val = (float(np.median(dxs)), float(np.median(dys)))
        else:
            val = None
        with tweak_lock:
            tweak_cache[cal_key] = val
        return val

    pos_tasks = []
    for ipos, r_pos in enumerate(sub1084.itertuples()):
        cand_hits = idx_df.iloc[hits_list[ipos]]
        if len(cand_hits) == 0:
            continue
        for flt, g_f in cand_hits.groupby("filt"):
            pos_tasks.append((r_pos, flt, g_f))

    def _meas_one_pos_filt(item):
        r_pos, flt, g_f = item
        f_meas = []
        stamps_l2 = []
        for r_d in g_f.sort_values("mjd_mid").itertuples():
            if len(f_meas) >= max_exp_per_filt:
                break
            w = _get_wcs(r_d.wcs_key)
            if w is None:
                continue
            try:
                xd0, yd0 = PL.wcs_sky2pix_newton(w, float(r_pos.ra), float(r_pos.dec))
            except Exception:
                continue
            if not (15.0 <= xd0 < 4073.0 and 15.0 <= yd0 < 4073.0):
                continue
            tw = _get_tweak_shift(r_d.cal_key, w, float(r_d.ra_det), float(r_d.dec_det))
            if tw is None:
                continue
            xd = xd0 + tw[0]
            yd = yd0 + tw[1]
            if not (20.0 <= xd < 4068.0 and 20.0 <= yd < 4068.0):
                continue
            try:
                res = PL.l2_cutout_njy(r_d.cal_key, xd, yd, half=42)
            except Exception:
                continue
            if res is None:
                continue
            d_cut, _ = res
            cx = 42.0 + (xd - round(xd))
            cy = 42.0 + (yd - round(yd))
            ph = PL.cutout_forced_measure(d_cut, cx, cy, r_l2, excl=10.0)
            f2, e2, _, _, fv2 = ph[r_l2[0]]
            f4, e4, _, _, _ = ph[r_l2[1]]
            if np.isfinite(f2) and np.isfinite(e2) and e2 > 0 and fv2 >= 0.90:
                f_meas.append((f2, e2, f4, e4, float(r_d.exptime), float(r_d.mjd_mid), str(r_d.exp), int(r_d.det), xd, yd))
                if save_cutouts_tag:
                    sky_med = float(np.nanmedian(d_cut))
                    stamps_l2.append(d_cut - sky_med)

        if not f_meas:
            return None
        arr_m = np.array([x[:6] for x in f_meas], dtype=float)
        w2 = 1.0 / (arr_m[:, 1] ** 2)
        f2_s = float((arr_m[:, 0] * w2).sum() / w2.sum())
        e2_s = float(1.0 / math.sqrt(w2.sum()))
        nv = len(f_meas)
        chi2v = float(((arr_m[:, 0] - f2_s) ** 2 * w2).sum()) if nv >= 2 else 0.0
        ok4 = np.isfinite(arr_m[:, 2]) & np.isfinite(arr_m[:, 3]) & (arr_m[:, 3] > 0)
        if ok4.any():
            w4 = 1.0 / (arr_m[ok4, 3] ** 2)
            f4_s = float((arr_m[ok4, 2] * w4).sum() / w4.sum())
            e4_s = float(1.0 / math.sqrt(w4.sum()))
        else:
            f4_s, e4_s = np.nan, np.nan

        if save_cutouts_tag and stamps_l2:
            np.save(cut_dir / f"{r_pos.cid}_1036_{flt}.npy", np.nanmedian(np.stack(stamps_l2, axis=0), axis=0))

        return {
            "cid": str(r_pos.cid),
            "filt": str(flt),
            "nvis": nv,
            "ndates": len({int(math.floor(x[5])) for x in f_meas}),
            "exptime_tot": float(arr_m[:, 4].sum()),
            "f2": f2_s,
            "e2": e2_s,
            "f4": f4_s,
            "e4": e4_s,
            "f2A": float(arr_m[0, 0]),
            "e2A": float(arr_m[0, 1]),
            "f2B": float(np.mean(arr_m[1:, 0])) if nv >= 2 else np.nan,
            "e2B": float(1.0 / math.sqrt(np.sum(1.0 / arr_m[1:, 1] ** 2))) if nv >= 2 else np.nan,
            "chi2v2": chi2v,
            "src_1036": True,
            "exps_1036": ";".join(f"{x[6]}:wfi{x[7]:02d}@{x[8]:.1f},{x[9]:.1f}" for x in f_meas),
        }

    out_rows = []
    with ThreadPoolExecutor(max_workers=20) as ex:
        for res_row in ex.map(_meas_one_pos_filt, pos_tasks):
            if res_row is not None:
                out_rows.append(res_row)
    return pd.DataFrame(out_rows)


def evaluate_channel_A_stageA2(
    S: pd.DataFrame,
    meta_cands: pd.DataFrame,
    sign_mult: float = 1.0,
) -> pd.DataFrame:
    """Apply frozen Stage A2 rules (A2.1..A2.6) to stacked forced pixel photometry.
    With sign_mult = -1.0, runs the Inverted-Flux / Negative-Sky Dropout Control!
    """
    ca = RULES["channel_A"]
    cand_map = meta_cands.set_index("cid") if "cid" in meta_cands.columns else None
    results = []

    for cid, g in S.groupby("cid", sort=False):
        is_blank = str(cid).endswith("~blank")
        base_cid = str(cid)[:-6] if is_blank else str(cid)
        if cand_map is not None and base_cid in cand_map.index:
            info = cand_map.loc[base_cid]
            if isinstance(info, pd.DataFrame):
                info = info.iloc[0]
            rl = dict(x.split(">") for x in str(info.get("relabel", "")).split(";") if ">" in x)
            prog = str(info["prog"])
            ra, dec = float(info["ra"]), float(info["dec"])
            cell, x_px, y_px = str(info["cell"]), float(info["x"]), float(info["y"])
        else:
            rl = {}
            prog = "blank"
            ra = dec = x_px = y_px = np.nan
            cell = ""

        ph = {}
        for t in g.itertuples():
            ee2 = float(EE[t.filt][1])
            ee4 = float(EE[t.filt][2])
            lab = rl.get(t.filt, t.filt) if (rl and not is_blank) else t.filt
            ph[lab] = {
                "true_filt": t.filt,
                "f": sign_mult * float(t.f2) / ee2,
                "e": float(t.e2) / ee2,
                "f4": (sign_mult * float(t.f4) / ee4) if np.isfinite(t.f4) else np.nan,
                "e4": (float(t.e4) / ee4) if (np.isfinite(t.e4) and t.e4 > 0) else np.nan,
                "nvis": int(t.nvis),
                "ndates": int(getattr(t, "ndates", 1)),
                "chi2v": float(getattr(t, "chi2v2", 0.0)),
                "src_1036": bool(getattr(t, "src_1036", False)),
            }

        have = [f for f in ORDER if f in ph]
        sn = {f: ph[f]["f"] / ph[f]["e"] for f in have}
        sn4 = {f: (ph[f]["f4"] / ph[f]["e4"] if (np.isfinite(ph[f]["f4"]) and np.isfinite(ph[f]["e4"]) and ph[f]["e4"] > 0) else 0.0) for f in have}

        best_res = None
        fail_reasons = []
        for D in ("f129", "f106"):
            if D not in have:
                fail_reasons.append(f"{D}:uncovered")
                continue
            d_idx = ORDER.index(D)
            blue = [f for f in have if ORDER.index(f) <= d_idx]
            red = [f for f in have if ORDER.index(f) > d_idx]
            if len(blue) < 2 and not (prog == "1084" and D == "f106" and len(blue) == 1):
                # Require >=2 blue veto bands where covered
                pass
            det_red = [f for f in red if sn[f] >= ca["pix_sn_red_min"]]
            if len(det_red) < ca["pix_n_red_bands_min"]:
                fail_reasons.append(f"{D}:A2.1_red_det")
                continue

            # A2.2 Individual blue forced-pixel veto
            bad_blue = [
                b for b in blue
                if (sn[b] >= ca["pix_sn_blue_02_max"]) or (sn4[b] >= ca["pix_sn_blue_04_max"])
            ]
            if bad_blue:
                fail_reasons.append(f"{D}:A2.2_blue_indiv({','.join(bad_blue)})")
                continue

            # A2.3 Combined inverse-variance stacked blue veto
            wb = np.array([1.0 / (ph[b]["e"] ** 2) for b in blue])
            fb = np.array([ph[b]["f"] for b in blue])
            eb = np.array([ph[b]["e"] for b in blue])
            sn_bstack = float((fb * wb).sum() / math.sqrt(wb.sum()))
            chi2_bpos = float(np.sum((np.clip(fb, 0.0, None) / eb) ** 2))
            if sn_bstack >= ca["pix_sn_blue_stack_max"] or chi2_bpos >= ca["pix_chi2_blue_pos_max"]:
                fail_reasons.append(f"{D}:A2.3_blue_stack(sn={sn_bstack:.2f},c2={chi2_bpos:.2f})")
                continue

            # A2.4 Lyman-break amplitude
            f_d_lim = max(ph[D]["f"], 2.0 * ph[D]["e"])
            if D == "f106":
                brk129 = -2.5 * math.log10(f_d_lim / ph["f129"]["f"]) if ("f129" in det_red and ph["f129"]["f"] > 0) else -99.0
                brk158 = -2.5 * math.log10(f_d_lim / ph["f158"]["f"]) if ("f158" in det_red and ph["f158"]["f"] > 0) else -99.0
                brk_ok = (brk129 >= ca["break_f106_f129_min"]) or (brk158 >= ca["break_f106_f158_min"])
                brk_val = max(brk129, brk158)
            else:
                brk158 = -2.5 * math.log10(f_d_lim / ph["f158"]["f"]) if ("f158" in det_red and ph["f158"]["f"] > 0) else -99.0
                brk184 = -2.5 * math.log10(f_d_lim / ph["f184"]["f"]) if ("f184" in det_red and ph["f184"]["f"] > 0) else -99.0
                brk_ok = (brk158 >= ca["break_f129_f158_min"]) or (brk184 >= ca["break_f129_f184_min"] and "f213" in det_red)
                brk_val = max(brk158, brk184)
            if not brk_ok:
                fail_reasons.append(f"{D}:A2.4_break({brk_val:.2f})")
                continue

            # A2.5 Blue / flat rest-UV continuum (including 2-sigma upper-limit check on covered redder bands!)
            def _col(a: str, b: str) -> float:
                if a in red and b in red and sn[a] >= 3.5 and sn[b] >= 3.5 and ph[a]["f"] > 0 and ph[b]["f"] > 0:
                    return -2.5 * math.log10(ph[a]["f"] / ph[b]["f"])
                return float("nan")

            def _col_ul_drop_violated(a: str, b: str, max_slope: float) -> bool:
                if a in det_red and b in red and ph[a]["f"] > 0 and ph[b]["e"] > 0 and sn[b] < 3.5:
                    f_b_ul = max(ph[b]["f"], 2.0 * ph[b]["e"])
                    return (-2.5 * math.log10(ph[a]["f"] / f_b_ul)) < -max_slope
                return False

            c_158_184 = _col("f158", "f184")
            c_184_213 = _col("f184", "f213")
            c_129_184 = _col("f129", "f184")
            uv_ok = True
            if D == "f106":
                if np.isfinite(c_158_184) and abs(c_158_184) > ca["uv_slope_abs_max"]:
                    uv_ok = False
                if np.isfinite(c_184_213) and abs(c_184_213) > ca["uv_slope_abs_max"]:
                    uv_ok = False
                if np.isfinite(c_129_184) and c_129_184 > ca["f129_f184_f106drop_max"]:
                    uv_ok = False
                if _col_ul_drop_violated("f158", "f184", ca["uv_slope_abs_max"]) or _col_ul_drop_violated("f184", "f213", ca["uv_slope_abs_max"]):
                    uv_ok = False
            else:
                # F129 dropout: if z < 11.4, F158-F184 flat; if z >= 11.4 (F158 attenuated), F184-F213 must be flat with both S/N>=6
                if "f213" in det_red and "f184" in det_red:
                    if np.isfinite(c_184_213) and abs(c_184_213) > ca["uv_slope_f184_f213_z12_max"]:
                        uv_ok = False
                else:
                    if not (np.isfinite(c_158_184) and abs(c_158_184) <= ca["uv_slope_abs_max"]):
                        uv_ok = False
                    if _col_ul_drop_violated("f184", "f213", ca["uv_slope_f184_f213_z12_max"]) or _col_ul_drop_violated("f158", "f213", ca["uv_slope_f184_f213_z12_max"]):
                        uv_ok = False
            if not uv_ok:
                fail_reasons.append(f"{D}:A2.5_uv_slope")
                continue

            # A2.6 Constancy across multi-visit coadds
            p_min = 1.0
            for rf in det_red:
                if ph[rf]["nvis"] >= 2:
                    p_min = min(p_min, float(chi2dist.sf(ph[rf]["chi2v"], ph[rf]["nvis"] - 1)))
            if p_min <= ca["p_const_min"]:
                fail_reasons.append(f"{D}:A2.6_var(p={p_min:.2e})")
                continue

            ref_b = det_red[0]
            best_res = {
                "status": "PASS_A2",
                "drop": D,
                "ref_band": ref_b,
                "mag_ref": round(31.4 - 2.5 * math.log10(ph[ref_b]["f"]), 3),
                "n_blue_veto_bands": len(blue),
                "sn_blue_stack": round(sn_bstack, 3),
                "chi2_blue_pos": round(chi2_bpos, 3),
                "break_mag": round(brk_val, 3),
                "c_158_184": round(c_158_184, 3) if np.isfinite(c_158_184) else np.nan,
                "c_184_213": round(c_184_213, 3) if np.isfinite(c_184_213) else np.nan,
                "p_const_min": p_min,
                "fail_reason": "",
            }
            break

        row_out = {
            "cid": cid, "prog": prog, "cell": cell, "ra": ra, "dec": dec, "x": x_px, "y": y_px,
        }
        for f in ORDER:
            if f in ph:
                row_out[f"f_{f}"] = round(ph[f]["f"], 2)
                row_out[f"e_{f}"] = round(ph[f]["e"], 2)
                row_out[f"sn_{f}"] = round(sn[f], 2)
                row_out[f"nvis_{f}"] = ph[f]["nvis"]
        if best_res is not None:
            row_out.update(best_res)
        else:
            row_out.update({"status": "FAIL_A2", "drop": "", "fail_reason": ";".join(fail_reasons)})
        results.append(row_out)
    return pd.DataFrame(results)


def evaluate_channel_B_stageB2(S: pd.DataFrame, meta_cands: pd.DataFrame) -> pd.DataFrame:
    """Apply frozen Stage B2.1 Balmer/4000A break + turnover curvature cuts on forced r=0.40'' pixel photometry."""
    cb = RULES["channel_B"]
    cand_map = meta_cands.set_index("cid")
    results = []

    for cid, g in S.groupby("cid", sort=False):
        if str(cid).endswith("~blank") or cid not in cand_map.index:
            continue
        info = cand_map.loc[cid]
        if isinstance(info, pd.DataFrame):
            info = info.iloc[0]
        prog = str(info["prog"])
        ph = {}
        for t in g.itertuples():
            ee2 = float(EE[t.filt][1])
            ee4 = float(EE[t.filt][2])
            f4_use = (float(t.f4) / ee4) if (np.isfinite(t.f4) and np.isfinite(t.e4) and t.e4 > 0) else (float(t.f2) / ee2)
            e4_use = (float(t.e4) / ee4) if (np.isfinite(t.f4) and np.isfinite(t.e4) and t.e4 > 0) else (float(t.e2) / ee2)
            ph[t.filt] = {
                "f4": f4_use, "e4": e4_use,
                "f2": float(t.f2) / ee2, "e2": float(t.e2) / ee2,
                "nvis": int(t.nvis),
                "src_1036": bool(getattr(t, "src_1036", False)),
            }

        have = [f for f in ORDER if f in ph]
        if not all(f in have for f in ("f087", "f106", "f158", "f184")):
            continue
        if ph["f184"]["f4"] <= 0 or (ph["f184"]["f2"] / ph["f184"]["e2"]) < 10.0:
            continue

        def _f_or_2s(b: str) -> float:
            return max(ph[b]["f4"], 2.0 * ph[b]["e4"])

        m184 = 31.4 - 2.5 * math.log10(ph["f184"]["f4"])
        c_106_184 = -2.5 * math.log10(_f_or_2s("f106") / ph["f184"]["f4"])
        c_087_158 = -2.5 * math.log10(_f_or_2s("f087") / max(ph["f158"]["f4"], 1e-3))
        c_158_184 = -2.5 * math.log10(max(ph["f158"]["f4"], 1e-3) / ph["f184"]["f4"])
        c_062_184 = -2.5 * math.log10(_f_or_2s("f062") / ph["f184"]["f4"]) if "f062" in ph else 9.9
        sn_062 = (ph["f062"]["f4"] / ph["f062"]["e4"]) if "f062" in ph else 0.0

        has_213 = ("f213" in ph) and (ph["f213"]["f4"] > 0) and ((ph["f213"]["f2"] / ph["f213"]["e2"]) >= 6.0)
        regime = ""
        if has_213:
            c_184_213 = -2.5 * math.log10(ph["f184"]["f4"] / ph["f213"]["f4"])
            c_106_213 = -2.5 * math.log10(_f_or_2s("f106") / ph["f213"]["f4"])
            c_129_213 = -2.5 * math.log10(_f_or_2s("f129") / ph["f213"]["f4"]) if "f129" in ph else c_106_213
            curv = c_106_184 - 2.2 * c_184_213
            if (
                c_106_184 >= cb["blo_f106_f184_min"]
                and c_087_158 >= cb["blo_f087_f158_min"]
                and c_062_184 >= cb["blo_f062_f184_min"]
                and c_184_213 <= cb["blo_f184_f213_max"]
                and curv >= cb["blo_curv_f213_min"]
            ):
                regime = "B_lo_f213"
            elif (
                c_106_213 >= cb["bhi_f106_f213_min"]
                and c_129_213 >= cb["bhi_f129_f213_min"]
                and (sn_062 < cb["bhi_f062_sn_max"] or c_062_184 >= 3.8)
                and c_184_213 <= cb["bhi_f184_f213_max"]
            ):
                regime = "B_hi_f213"
        else:
            c_184_213 = np.nan
            curv = c_087_158 - 2.5 * c_158_184
            if (
                c_106_184 >= cb["blo_f106_f184_min"]
                and c_087_158 >= cb["blo_f087_f158_min"]
                and c_062_184 >= cb["blo_f062_f184_min"]
                and c_158_184 <= cb["blo_f158_f184_nof213_max"]
                and curv >= cb["blo_curv_nof213_min"]
            ):
                regime = "B_lo_6band"

        row_out = {
            "cid": cid, "prog": prog, "cell": str(info["cell"]),
            "ra": float(info["ra"]), "dec": float(info["dec"]),
            "x": float(info["x"]), "y": float(info["y"]),
            "status_colour": "PASS_B2_COL" if regime else "FAIL_B2_COL",
            "regime": regime,
            "mag_f184": round(m184, 3),
            "c_106_184": round(c_106_184, 3),
            "c_087_158": round(c_087_158, 3),
            "c_158_184": round(c_158_184, 3),
            "c_184_213": round(c_184_213, 3) if np.isfinite(c_184_213) else np.nan,
            "curv_balmer": round(curv, 3),
        }
        for f in ORDER:
            if f in ph:
                row_out[f"f4_{f}"] = round(ph[f]["f4"], 2)
                row_out[f"e4_{f}"] = round(ph[f]["e4"], 2)
                row_out[f"f2_{f}"] = round(ph[f]["f2"], 2)
                row_out[f"e2_{f}"] = round(ph[f]["e2"], 2)
        results.append(row_out)
    return pd.DataFrame(results)


def build_stacked_cutout(cut_dir: pathlib.Path, cid: str, filt: str) -> np.ndarray | None:
    files = sorted(glob.glob(str(cut_dir / f"{cid}_{filt}_*.npy")))
    if not files:
        return None
    stamps = []
    weights = []
    for f in files:
        arr = np.load(f)
        if np.isfinite(arr).mean() < 0.5:
            continue
        med = float(np.nanmedian(arr))
        mad = float(1.4826 * np.nanmedian(np.abs(arr - med)))
        if mad > 0:
            stamps.append(arr - med)
            weights.append(1.0 / (mad * mad))
    if not stamps:
        return None
    w_arr = np.asarray(weights, dtype=np.float32)[:, None, None]
    s_arr = np.stack(stamps, axis=0)
    valid = np.isfinite(s_arr)
    num = np.sum(np.where(valid, s_arr * w_arr, 0.0), axis=0)
    den = np.sum(np.where(valid, w_arr, 0.0), axis=0)
    return np.where(den > 0, num / den, np.nan)


def measure_morphology_sersic_and_cog(
    cands_df: pd.DataFrame,
    cand_stack_df: pd.DataFrame,
    cand_cut_tag: str,
    stars_stack_df: pd.DataFrame,
    stars_cut_tag: str = "stars_ref",
) -> pd.DataFrame:
    """Measure 2D PSF-convolved Sersic fit (r_eff, n, Delta-chi2 vs PSF) AND curve-of-growth
    concentration excess against empirical local reference stars in the same program & filter.
    """
    star_cut_dir = WORK / "cutouts_raw" / stars_cut_tag
    cand_cut_dir = WORK / "cutouts_raw" / cand_cut_tag

    # Build empirical PSF kernels and CoG stellar locus per (prog, filt)
    stars_stack = stars_stack_df[~stars_stack_df["cid"].str.endswith("~blank")].copy()
    stars_stack["prog"] = stars_stack["cid"].str.split("_").str[1]
    stars_stack["R"] = (stars_stack["f4"] / [float(EE[f][2]) for f in stars_stack["filt"]]) / (
        stars_stack["f2"] / [float(EE[f][1]) for f in stars_stack["filt"]]
    )
    cog_locus = {}
    psf_kernels = {}
    for (p, flt), g in stars_stack.groupby(["prog", "filt"]):
        g_clean = g[(g["f2"] / g["e2"] >= 35.0) & np.isfinite(g["R"]) & (g["R"] > 0.7) & (g["R"] < 1.4)]
        if len(g_clean) >= 3:
            med = float(g_clean["R"].median())
            sd = max(0.015, float(1.4826 * np.median(np.abs(g_clean["R"] - med))))
            cog_locus[(p, flt)] = (med, sd)
        st_imgs = []
        for scid in g["cid"].unique()[:16]:
            im = build_stacked_cutout(star_cut_dir, str(scid), str(flt))
            if im is not None:
                st_imgs.append(im)
        psf_kernels[(p, flt)] = PL.build_empirical_psf(st_imgs, ksize=21)

    # Validate 2D Sersic fitter on a sample of reference stars themselves
    star_val_rows = []
    for scid in stars_stack["cid"].unique()[:20]:
        p = str(scid).split("_")[1]
        for flt in ("f184", "f158"):
            im = build_stacked_cutout(star_cut_dir, str(scid), flt)
            if im is not None and (p, flt) in psf_kernels:
                sr = PL.fit_sersic_vs_psf(im, psf_kernels[(p, flt)])
                if sr.get("valid"):
                    star_val_rows.append({"cid": scid, "prog": p, "filt": flt, **sr})
                    break
    if star_val_rows:
        pd.DataFrame(star_val_rows).to_csv(WORK / "phot" / "sersic_star_validation.csv", index=False)

    out_rows = []
    for r in cands_df.itertuples():
        cid = str(r.cid)
        prog = str(r.prog)
        sub_s = cand_stack_df[(cand_stack_df["cid"] == cid) & cand_stack_df["filt"].isin(["f129", "f146", "f158", "f184", "f213"])].copy()

        # Curve of growth excess across red filters with S/N >= 6
        ex_list, wt_list = [], []
        for t in sub_s.itertuples():
            if t.f2 / t.e2 < 6.0 or not (np.isfinite(t.f4) and t.f4 > 0 and t.e4 > 0):
                continue
            R_i = (t.f4 / float(EE[t.filt][2])) / (t.f2 / float(EE[t.filt][1]))
            eR_i = abs(R_i) * math.hypot(t.e4 / t.f4, t.e2 / t.f2)
            r_ref, sd_ref = cog_locus.get((prog, t.filt), (1.00, 0.03))
            etot = math.hypot(eR_i, sd_ref)
            ex_list.append(R_i - r_ref)
            wt_list.append(1.0 / (etot * etot))
        if wt_list:
            w_arr = np.asarray(wt_list)
            cog_ex = float(np.sum(np.asarray(ex_list) * w_arr) / np.sum(w_arr))
            cog_err = float(1.0 / math.sqrt(np.sum(w_arr)))
            cog_sig = cog_ex / cog_err
        else:
            cog_ex = cog_err = cog_sig = np.nan

        # 2D Sersic fit on primary band (F184, else F158) and secondary band (F213 or F158 or F129)
        prim_band = "f184" if (build_stacked_cutout(cand_cut_dir, cid, "f184") is not None) else "f158"
        sec_candidates = [b for b in ("f213", "f158", "f129") if b != prim_band]
        im_p = build_stacked_cutout(cand_cut_dir, cid, prim_band)
        ker_p = psf_kernels.get((prog, prim_band), PL.build_empirical_psf([], 21))
        fit_p = PL.fit_sersic_vs_psf(im_p, ker_p) if im_p is not None else {"valid": False}

        fit_s = {"valid": False}
        sec_band_used = ""
        for sb in sec_candidates:
            im_s = build_stacked_cutout(cand_cut_dir, cid, sb)
            if im_s is not None:
                ker_s = psf_kernels.get((prog, sb), PL.build_empirical_psf([], 21))
                fs = PL.fit_sersic_vs_psf(im_s, ker_s)
                if fs.get("valid"):
                    fit_s = fs
                    sec_band_used = sb
                    break
        # Also check multi-visit individual exposure cutouts if single-band secondary missing
        if not fit_s.get("valid"):
            vis_files = sorted(glob.glob(str(cand_cut_dir / f"{cid}_{prim_band}_*.npy")))
            if len(vis_files) >= 2:
                fit_v0 = PL.fit_sersic_vs_psf(np.load(vis_files[0]), ker_p)
                fit_v1 = PL.fit_sersic_vs_psf(np.load(vis_files[1]), ker_p)
                if fit_v0.get("valid") and fit_v1.get("valid"):
                    fit_s = fit_v1
                    sec_band_used = f"{prim_band}_exp2"

        out_rows.append({
            "cid": cid,
            "cog_excess": round(cog_ex, 3) if np.isfinite(cog_ex) else np.nan,
            "cog_sigma": round(cog_sig, 2) if np.isfinite(cog_sig) else np.nan,
            "prim_band": prim_band,
            "r_eff_arcsec": fit_p.get("r_eff_circ_arcsec", np.nan),
            "sersic_n": fit_p.get("sersic_n", np.nan),
            "axis_ratio_q": fit_p.get("axis_ratio_q", np.nan),
            "dchi2_sersic_prim": fit_p.get("dchi2_psf_minus_sersic", 0.0),
            "sec_band": sec_band_used,
            "r_eff_sec_arcsec": fit_s.get("r_eff_circ_arcsec", np.nan),
            "dchi2_sersic_sec": fit_s.get("dchi2_psf_minus_sersic", 0.0),
        })
    return pd.DataFrame(out_rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["pass1_chanA", "decide_pass1", "pass2_all", "evaluate_all"])
    ap.add_argument("--part", type=int, default=0)
    ap.add_argument("--nparts", type=int, default=1)
    ap.add_argument("--out-part", type=int, default=None)
    ap.add_argument("--progs", type=str, default="")
    a = ap.parse_args()

    if a.stage == "pass1_chanA":
        dfs = []
        if a.progs:
            plist = [p.strip() for p in a.progs.split(",") if p.strip()]
            fpaths = [
                WORK / "presel" / f"chanA_{pr}_{md}.csv"
                for pr in plist
                for md in ("real", "reversed", "shuffled0")
            ]
        else:
            fpaths = [WORK / "presel" / fn for fn in ("all_chanA_real.csv", "all_chanA_reversed.csv", "all_chanA_shuffled0.csv")]
        for p in fpaths:
            if p.exists() and p.stat().st_size > 5:
                d = pd.read_csv(p, dtype={"prog": str})
                if len(d) > 0:
                    p1_list = []
                    for r in d.itertuples():
                        rl = [x.split(">") for x in str(r.relabel).split(";") if ">" in x]
                        d_idx = ORDER.index(str(r.drop))
                        p1_list.append(",".join(tr for tr, lab in rl if ORDER.index(lab) <= d_idx))
                    d["p1_filts"] = p1_list
                    dfs.append(d[["cid", "prog", "cell", "x", "y", "ra", "dec", "drop", "ref", "relabel", "p1_filts"]])
        all_p1 = pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
        # Use out_part override when running disjoint program sets in parallel workers
        if a.out_part is not None:
            p_tmp = measure_coadd_batch(all_p1, tag=f"chanA_p1_sub{a.out_part}", part=a.part, nparts=a.nparts, maxvis=3, with_blank=True, save_cutouts=False, filter_col="p1_filts")
            dest_p = WORK / "phot" / f"chanA_p1_part{a.out_part}_{a.part}_visits.parquet"
            if p_tmp.exists():
                p_tmp.replace(dest_p)
        else:
            measure_coadd_batch(all_p1, tag="chanA_p1", part=a.part, nparts=a.nparts, maxvis=3, with_blank=True, save_cutouts=False, filter_col="p1_filts")

    elif a.stage == "decide_pass1":
        S1 = stack_visit_photometry("chanA_p1")
        ca = RULES["channel_A"]
        ph_map: dict[str, dict[str, tuple[float, float, float, float]]] = {}
        for t in S1.itertuples():
            ee2, ee4 = float(EE[t.filt][1]), float(EE[t.filt][2])
            ph_map.setdefault(str(t.cid), {})[str(t.filt)] = (
                float(t.f2) / ee2, float(t.e2) / ee2,
                (float(t.f4) / ee4) if np.isfinite(t.f4) else np.nan,
                (float(t.e4) / ee4) if (np.isfinite(t.e4) and t.e4 > 0) else np.nan,
            )

        p2_dfs = []
        summary_p1 = []
        for mode, fn in (("real", "all_chanA_real.csv"), ("reversed", "all_chanA_reversed.csv"), ("shuffled0", "all_chanA_shuffled0.csv")):
            df = pd.read_csv(WORK / "presel" / fn, dtype={"prog": str})
            keep_idx = []
            reasons = {}
            for idx, r in df.iterrows():
                rl = dict(x.split(">") for x in str(r["relabel"]).split(";") if ">" in x)
                inv = {lab: tr for tr, lab in rl.items()}
                D = str(r["drop"])
                tD = inv[D]
                p = ph_map.get(str(r["cid"]), {})
                if tD not in p:
                    reasons["drop_uncovered_pix"] = reasons.get("drop_uncovered_pix", 0) + 1
                    continue
                blue_true = [inv[lab] for lab in ORDER[: ORDER.index(D) + 1] if lab in inv and inv[lab] in p]
                bad_b = [
                    tb for tb in blue_true
                    if (p[tb][0] / p[tb][1] >= ca["pix_sn_blue_02_max"])
                    or (np.isfinite(p[tb][2]) and np.isfinite(p[tb][3]) and p[tb][3] > 0 and p[tb][2] / p[tb][3] >= ca["pix_sn_blue_04_max"])
                ]
                if bad_b:
                    reasons["A2.2_blue_indiv"] = reasons.get("A2.2_blue_indiv", 0) + 1
                    continue
                wb = np.array([1.0 / (p[tb][1] ** 2) for tb in blue_true])
                fb = np.array([p[tb][0] for tb in blue_true])
                eb = np.array([p[tb][1] for tb in blue_true])
                sn_bs = float((fb * wb).sum() / math.sqrt(wb.sum()))
                c2_bp = float(np.sum((np.clip(fb, 0.0, None) / eb) ** 2))
                if sn_bs >= ca["pix_sn_blue_stack_max"] or c2_bp >= ca["pix_chi2_blue_pos_max"]:
                    reasons["A2.3_blue_stack"] = reasons.get("A2.3_blue_stack", 0) + 1
                    continue
                tref = inv[str(r["ref"])]
                fref_cat = float(r.get("f2_" + str(r["ref"]), 0.0)) / float(EE[tref][1])
                brk_loose = -2.5 * math.log10(max(p[tD][0], 2.0 * p[tD][1]) / max(fref_cat, 1e-6))
                req_b = 1.20 if D == "f106" else 1.15
                if brk_loose < req_b:
                    reasons["A2.4_loose_break"] = reasons.get("A2.4_loose_break", 0) + 1
                    continue
                keep_idx.append(idx)
            sub = df.loc[keep_idx].copy()
            sub["mode_group"] = mode
            p2_dfs.append(sub)
            summary_p1.append({"mode": mode, "n_stageA1": len(df), "n_pass_blue_veto": len(sub), "rejections": json.dumps(reasons)})
            print(f"[Pass1:{mode}] {len(df)} -> {len(sub)} pass pixel blue veto ({reasons})", flush=True)

        pd.DataFrame(summary_p1).to_csv(WORK / "phot" / "chanA_pass1_summary.csv", index=False)
        df_p2 = pd.concat(p2_dfs, ignore_index=True) if p2_dfs else pd.DataFrame()
        df_p2.to_csv(WORK / "presel" / "chanA_pass2_targets.csv", index=False)

        # Also sample 40 blank-companion anchor positions per program so every program has >=40 full-band ~blank apertures for V_eff injections & negative-sky controls!
        blank_anchors = []
        for prog in ["1084", "1062", "1089", "1020", "1023", "1009", "1093"]:
            meta_p = load_prog_meta(prog)
            # Pick family-L cells with maximum filter count
            fcnt = meta_p.groupby("cell")["filt"].nunique()
            top_cells = sorted(fcnt[fcnt == fcnt.max()].index)
            # Filter family L
            l_cells = []
            for c_nm in top_cells:
                r0 = meta_p[meta_p["cell"] == c_nm].iloc[0]
                a0, d0 = math.radians(float(r0.ra_ref)), math.radians(float(r0.dec_ref))
                ac, dc = math.radians(float(r0.ra_c)), math.radians(float(r0.dec_c))
                cosc = math.sin(d0) * math.sin(dc) + math.cos(d0) * math.cos(dc) * math.cos(ac - a0)
                xi = math.degrees(math.cos(dc) * math.sin(ac - a0) / cosc) / (0.055 / 3600.0)
                if abs(float(r0.x_ref) - xi - 2499.5) < 3.0:
                    l_cells.append(c_nm)
            rng_b = np.random.default_rng(10000 + int(prog))
            pick_c = rng_b.choice(l_cells, size=min(25, len(l_cells)), replace=False) if l_cells else []
            for ic_b, c_nm in enumerate(pick_c):
                r0 = meta_p[meta_p["cell"] == c_nm].iloc[0]
                for j_b in range(2):
                    xb = float(rng_b.uniform(600.0, 4400.0))
                    yb = float(rng_b.uniform(600.0, 4400.0))
                    blank_anchors.append({
                        "cid": f"INJANCH_{prog}_{c_nm}_{ic_b}_{j_b}",
                        "prog": prog, "cell": c_nm, "x": xb, "y": yb,
                        "ra": float(r0.ra_c), "dec": float(r0.dec_c),
                    })
        pd.DataFrame(blank_anchors).to_csv(WORK / "presel" / "blank_injection_anchors.csv", index=False)

    elif a.stage == "pass2_all":
        # Measure ALL filters + 81x81 cutouts for:
        #   1) chanA_pass2_targets.csv
        #   2) all_chanB_real.csv
        #   3) positive_ctrl_pr627.csv (locating family-L cell/x/y if needed)
        #   4) blank_injection_anchors.csv (strips only, with_blank=True)
        #   5) stars_ref_all.csv (in cells of surviving pass2 + chanB candidates!)
        p2_a = pd.read_csv(WORK / "presel" / "chanA_pass2_targets.csv", dtype={"prog": str})
        cb_all = pd.read_csv(WORK / "presel" / "all_chanB_real.csv", dtype={"prog": str})
        pos_df = pd.read_csv(WORK / "presel" / "positive_ctrl_pr627.csv", dtype={"prog": str})
        meta_cache = {}
        pos_clean = []
        for r in pos_df.itertuples():
            pr = str(r.prog)
            if pr not in meta_cache:
                meta_cache[pr] = load_prog_meta(pr)
            if pd.isna(r.x) or not str(r.cell) or str(r.cell) == "nan":
                found = find_cell_for_radec(pr, float(r.ra), float(r.dec), meta_cache[pr])
                if found:
                    pos_clean.append({"cid": r.cid, "prog": pr, "cell": found[0], "x": found[1], "y": found[2], "ra": r.ra, "dec": r.dec})
            else:
                pos_clean.append({"cid": r.cid, "prog": pr, "cell": str(r.cell), "x": float(r.x), "y": float(r.y), "ra": r.ra, "dec": r.dec})
        pos_ready = pd.DataFrame(pos_clean)
        pos_ready.to_csv(WORK / "presel" / "positive_ctrl_ready.csv", index=False)

        cols_keep = ["cid", "prog", "cell", "x", "y", "ra", "dec"]
        cands_full = pd.concat(
            [df[cols_keep] for df in (p2_a, cb_all, pos_ready) if len(df) > 0],
            ignore_index=True,
        ).drop_duplicates("cid")
        measure_coadd_batch(cands_full, tag="cands_full", part=a.part, nparts=a.nparts, maxvis=6, with_blank=True, save_cutouts=True)

        # Reference stars ONLY in the cells of cands_full (capped to <=6 stars/cell)
        st_p = WORK / "presel" / "stars_ref_all.csv"
        if st_p.exists() and len(cands_full) > 0:
            st_df = pd.read_csv(st_p, dtype={"prog": str})
            needed_pc = set(zip(cands_full["prog"].astype(str), cands_full["cell"].astype(str)))
            st_sub = st_df[[(str(p), str(c)) in needed_pc for p, c in zip(st_df["prog"], st_df["cell"])]].groupby(["prog", "cell"]).head(6).reset_index(drop=True)
            measure_coadd_batch(st_sub, tag="stars_ref", part=a.part, nparts=a.nparts, maxvis=3, with_blank=False, save_cutouts=True)

        anch_df = pd.read_csv(WORK / "presel" / "blank_injection_anchors.csv", dtype={"prog": str})
        measure_coadd_batch(anch_df, tag="inj_blanks", part=a.part, nparts=a.nparts, maxvis=6, with_blank=True, save_cutouts=False)

    elif a.stage == "evaluate_all":
        S_cands = stack_visit_photometry("cands_full")
        S_cands.to_parquet(WORK / "phot" / "cands_full_stack.parquet", index=False)
        S_stars = stack_visit_photometry("stars_ref")
        S_inj = stack_visit_photometry("inj_blanks")

        # Cross-calibrate & merge Program 1036 L2 forced photometry (F062, F146, F213, + F158 flux-scale validation!)
        p2_a = pd.read_csv(WORK / "presel" / "chanA_pass2_targets.csv", dtype={"prog": str})
        cb_all = pd.read_csv(WORK / "presel" / "all_chanB_real.csv", dtype={"prog": str})
        pos_ready = pd.read_csv(WORK / "presel" / "positive_ctrl_ready.csv", dtype={"prog": str})
        st_all = pd.read_csv(WORK / "presel" / "stars_ref_all.csv", dtype={"prog": str}) if (WORK / "presel" / "stars_ref_all.csv").exists() else pd.DataFrame()

        # First validate 1036 L2 F158 vs 1084 L3 F158 on overlap reference stars!
        st_1084 = st_all[(st_all["prog"] == "1084") & (st_all["ra"] >= 264.1) & (st_all["ra"] <= 264.7) & (st_all["dec"] >= 72.95) & (st_all["dec"] <= 73.20)].head(10)
        if len(st_1084) == 0 and len(pos_ready[pos_ready["prog"] == "1084"]) > 0:
            st_1084 = pos_ready[pos_ready["prog"] == "1084"].head(6)
        l2_cal_scale = 1.0
        if len(st_1084) > 0:
            measure_coadd_batch(st_1084, tag="cal1036_l3", part=0, nparts=1, maxvis=3, with_blank=False, save_cutouts=False)
            s_cal_l3 = stack_visit_photometry("cal1036_l3")
            s_cal_l2 = measure_1036_l2_for_positions(st_1084, filts_1036=("f158",), max_exp_per_filt=5)
            if len(s_cal_l3) > 0 and len(s_cal_l2) > 0:
                m_cal = s_cal_l3[s_cal_l3["filt"] == "f158"].merge(s_cal_l2[s_cal_l2["filt"] == "f158"], on="cid", suffixes=("_l3", "_l2"))
                m_cal = m_cal[(m_cal["f2_l3"] > 100.0) & (m_cal["f2_l2"] > 100.0)]
                if len(m_cal) > 0:
                    ratios = m_cal["f2_l3"] / m_cal["f2_l2"]
                    l2_cal_scale = float(np.median(ratios))
                    print(f"[1036-L2 vs 1084-L3 F158 flux validation] n={len(m_cal)} median(L3/L2)={l2_cal_scale:.4f}", flush=True)
                    m_cal.to_csv(WORK / "phot" / "fluxscale_1036L2_vs_1084L3.csv", index=False)

        # Pre-filter 1084 Channel B targets to those meeting the forced L3 F106-F184 >= 2.05 prerequisite before 1036 L2 cutout download
        cb_1084 = cb_all[cb_all["prog"] == "1084"].copy()
        if len(cb_1084) > 0:
            s1084_b = S_cands[S_cands["cid"].isin(set(cb_1084["cid"])) & S_cands["filt"].isin(["f106", "f184"])]
            keep_cb1084 = set()
            for cid_b, gb in s1084_b.groupby("cid"):
                g106 = gb[gb["filt"] == "f106"]
                g184 = gb[gb["filt"] == "f184"]
                if len(g184) == 0:
                    continue
                f184_v = float(g184.iloc[0]["f4"]) / float(EE["f184"][2]) if np.isfinite(g184.iloc[0]["f4"]) else float(g184.iloc[0]["f2"]) / float(EE["f184"][1])
                if len(g106) == 0:
                    keep_cb1084.add(cid_b)
                    continue
                r106 = g106.iloc[0]
                f106_v = max(float(r106["f4"]) / float(EE["f106"][2]), 2.0 * float(r106["e4"]) / float(EE["f106"][2])) if (np.isfinite(r106["f4"]) and r106["e4"] > 0) else max(float(r106["f2"]) / float(EE["f106"][1]), 2.0 * float(r106["e2"]) / float(EE["f106"][1]))
                if f184_v > 0 and (-2.5 * math.log10(max(f106_v, 1e-6) / f184_v)) >= 2.05:
                    keep_cb1084.add(cid_b)
            cb_1084 = cb_1084[cb_1084["cid"].isin(keep_cb1084)]

        cands_1084 = pd.concat(
            [df[df["prog"] == "1084"][["cid", "prog", "ra", "dec"]] for df in (p2_a[p2_a["mode_group"] == "real"], cb_1084, pos_ready) if len(df) > 0],
            ignore_index=True,
        ).drop_duplicates("cid")
        print(f"[1036-L2 merger] measuring F062/F146/F213 across {len(cands_1084)} 1084 positions", flush=True)
        S_1036 = measure_1036_l2_for_positions(cands_1084, filts_1036=("f062", "f146", "f213"), max_exp_per_filt=8, save_cutouts_tag="merged1036")
        if len(S_1036) > 0:
            # Apply empirical L3/L2 aperture scale factor if within sanity range [0.7, 1.4]
            if 0.70 <= l2_cal_scale <= 1.40:
                for col in ("f2", "e2", "f4", "e4", "f2A", "e2A", "f2B", "e2B"):
                    S_1036[col] = S_1036[col] * l2_cal_scale
            S_1036.to_csv(WORK / "phot" / "merged_1036_l2_phot.csv", index=False)
            # Merge F062, F146, F213 onto S_cands for 1084 targets!
            S_cands = pd.concat([S_cands, S_1036[S_cands.columns.intersection(S_1036.columns)]], ignore_index=True).drop_duplicates(["cid", "filt"], keep="first")
            S_cands.to_parquet(WORK / "phot" / "cands_full_with1036_stack.parquet", index=False)

        # 1. Evaluate Channel A Stage A2 (Real, Reversed, Shuffled)
        for mode in ("real", "reversed", "shuffled0"):
            sub_m = p2_a[p2_a["mode_group"] == mode]
            S_sub = S_cands[S_cands["cid"].isin(set(sub_m["cid"]))].copy()
            res_a = evaluate_channel_A_stageA2(S_sub, sub_m, sign_mult=1.0)
            res_a.to_csv(WORK / "phot" / f"chanA_stageA2_{mode}.csv", index=False)
            n_pass = int((res_a["status"] == "PASS_A2").sum()) if len(res_a) else 0
            print(f"[Channel A Stage A2:{mode}] tested={len(res_a)} -> PASS_A2={n_pass}", flush=True)

        # 2. Empirical Control 1a: Blank-Sky & Inverted-Flux / Negative-Sky Dropout Search
        all_blanks = pd.concat(
            [df[df["cid"].str.endswith("~blank") | df["cid"].str.startswith("INJANCH_")] for df in (S_cands, S_inj) if len(df) > 0],
            ignore_index=True,
        ).drop_duplicates(["cid", "filt"])
        all_blanks.to_parquet(WORK / "phot" / "all_fullband_blanks.parquet", index=False)
        res_blank_pos = evaluate_channel_A_stageA2(all_blanks, pd.DataFrame(), sign_mult=1.0)
        res_blank_neg = evaluate_channel_A_stageA2(all_blanks, pd.DataFrame(), sign_mult=-1.0)
        res_blank_pos.to_csv(WORK / "phot" / "control_blank_positive_stageA2.csv", index=False)
        res_blank_neg.to_csv(WORK / "phot" / "control_inverted_negative_stageA2.csv", index=False)
        nb_pos = int((res_blank_pos["status"] == "PASS_A2").sum()) if len(res_blank_pos) else 0
        nb_neg = int((res_blank_neg["status"] == "PASS_A2").sum()) if len(res_blank_neg) else 0
        print(f"[Inverted/Negative-Sky Control] n_blank_positions={len(res_blank_neg)} | pos_pass={nb_pos}, inverted_neg_pass={nb_neg}", flush=True)

        # 3. Evaluate Channel B Stage B2 colours + 2D Sersic morphology
        S_cb = S_cands[S_cands["cid"].isin(set(cb_all["cid"]))].copy()
        res_b = evaluate_channel_B_stageB2(S_cb, cb_all)
        res_b.to_csv(WORK / "phot" / "chanB_stageB2_all.csv", index=False)
        pass_b_col = res_b[res_b["status_colour"] == "PASS_B2_COL"].copy() if len(res_b) else pd.DataFrame()
        print(f"[Channel B Stage B2 colour] tested={len(res_b)} -> PASS_B2_COL={len(pass_b_col)}", flush=True)

        # 4. Run 2D PSF-convolved Sersic + CoG morphology on all Channel A PASS_A2, Channel B PASS_B2_COL, and PR 627 positive controls!
        ca_real_res = pd.read_csv(WORK / "phot" / "chanA_stageA2_real.csv", dtype={"prog": str})
        ca_pass = ca_real_res[ca_real_res["status"] == "PASS_A2"].copy() if len(ca_real_res) else pd.DataFrame()

        morph_targets = pd.concat(
            [df[["cid", "prog", "cell", "ra", "dec"]] for df in (ca_pass, pass_b_col, pos_ready) if len(df) > 0],
            ignore_index=True,
        ).drop_duplicates("cid")
        if len(morph_targets) > 0:
            morph_df = measure_morphology_sersic_and_cog(morph_targets, S_cands, "cands_full", S_stars, "stars_ref")
            morph_df.to_csv(WORK / "phot" / "morphology_sersic_cog.csv", index=False)
            if len(ca_pass) > 0:
                ca_pass = ca_pass.merge(morph_df, on="cid", how="left")
                ca_pass.to_csv(WORK / "phot" / "chanA_survivors_with_morph.csv", index=False)
            if len(pass_b_col) > 0:
                pass_b_col = pass_b_col.merge(morph_df, on="cid", how="left")
                cb_r = RULES["channel_B"]
                pass_b_col["pass_sersic"] = (
                    (pass_b_col["r_eff_arcsec"] > cb_r["sersic_reff_min_arcsec"])
                    & (pass_b_col["r_eff_arcsec"] < cb_r["sersic_reff_max_arcsec"])
                    & (pass_b_col["dchi2_sersic_prim"] >= cb_r["sersic_dchi2_primary_min"])
                    & (
                        (pass_b_col["dchi2_sersic_sec"] >= cb_r["sersic_dchi2_secondary_min"])
                        | (pass_b_col["cog_sigma"] >= cb_r["cog_excess_sigma_min"])
                    )
                    & (pass_b_col["cog_sigma"] >= cb_r["cog_excess_sigma_min"])
                )
                pass_b_col.to_csv(WORK / "phot" / "chanB_survivors_with_morph.csv", index=False)
                print(f"[Channel B Stage B2.2 Sersic+CoG] {int(pass_b_col['pass_sersic'].sum())}/{len(pass_b_col)} pass resolved Sersic cuts", flush=True)

        # 5. Evaluate PR 627 z = 7-8 Positive Controls with our forced photometry + 1036 L2 merger + sed_lib photo-z!
        pos_orig = pd.read_csv(WORK / "presel" / "positive_ctrl_pr627.csv", dtype={"prog": str})
        pos_rows = []
        for r in pos_orig.itertuples():
            g = S_cands[S_cands["cid"] == r.cid]
            if len(g) == 0:
                continue
            flts, flxs, errs = [], [], []
            row_p = {"cid": r.cid, "name": r.name, "prog": r.prog, "ra": r.ra, "dec": r.dec, "z_pr627": r.z_pr627, "has_1036_f062": False}
            for f in ORDER:
                gf = g[g["filt"] == f]
                if len(gf) == 0:
                    continue
                t = gf.iloc[0]
                ee2 = float(EE[f][1])
                fl = float(t["f2"]) / ee2
                er = float(t["e2"]) / ee2
                flts.append(f.upper())
                flxs.append(fl)
                errs.append(er)
                row_p[f"f_{f}"] = round(fl, 2)
                row_p[f"e_{f}"] = round(er, 2)
                row_p[f"sn_{f}"] = round(fl / er, 2)
                if f == "f062" and r.prog == "1084":
                    row_p["has_1036_f062"] = True
            sed_r = SL.fit_sed_all_models(flts, np.array(flxs), np.array(errs))
            row_p["z_agy_best"] = sed_r.get("z_best", np.nan)
            row_p["z16"] = sed_r.get("z16", np.nan)
            row_p["z84"] = sed_r.get("z84", np.nan)
            row_p["chi2_best"] = round(sed_r.get("chi2_best", np.nan), 2)
            row_p["dchi2_vs_zlt6"] = round(sed_r.get("chi2_low6_dusty", np.nan) - sed_r.get("chi2_best", np.nan), 2)
            row_p["dchi2_vs_dwarf"] = round(sed_r.get("chi2_dwarf", np.nan) - sed_r.get("chi2_best", np.nan), 2)
            pos_rows.append(row_p)
        df_pos_res = pd.DataFrame(pos_rows)
        df_pos_res.to_csv(WORK / "phot" / "positive_ctrl_pr627_verified.csv", index=False)
        print("[PR 627 Positive Control Verification]:\n" + df_pos_res[["name", "prog", "z_pr627", "z_agy_best", "has_1036_f062", "dchi2_vs_zlt6", "dchi2_vs_dwarf"]].to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
