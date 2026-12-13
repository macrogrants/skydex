#!/usr/bin/env python3
"""03_verify_dither_latent_l2.py: Batch-inverted per-exposure L4 dither/pixel confirmation (C3),
multi-epoch astrometric stationarity + Roman-at-L2 JPL sb_ident asteroid veto (C4),
and release-wide predecessor-exposure latent-image persistence check (C5) across:
  - All Real Stage-1 survivors (Tier-A + Tier-L)
  - All Off-Galaxy Field-Star Control-B dropouts
  - Stratified 120-object Displaced-Host Control-C sample.
"""
from __future__ import annotations
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import concurrent.futures
import io
import json
import math
import pathlib
import re
import sys
import threading
import time
import asdf
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import requests
from astropy.coordinates import SkyCoord, get_body_barycentric_posvel
from astropy.time import Time
import astropy.units as u

pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", pathlib.Path.cwd())).resolve()
sys.path.insert(0, str(PROJECT_ROOT / "agy/common"))
from agy_lib import wait_for_load_gate, ang_sep_arcsec
import latent_check_agy

WORK_DIR = PROJECT_ROOT / "agy/sn_cross_survey/work"
L2_CACHE = WORK_DIR / "l2_cache"
L2_CACHE.mkdir(parents=True, exist_ok=True)
BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "roman-agy-research/1.0"}
AU_KM = 149597870.7
_tls = threading.local()


def get_sess() -> requests.Session:
    if not hasattr(_tls, "sess"):
        s = requests.Session()
        s.headers.update(UA)
        _tls.sess = s
    return _tls.sess


def tan_xy_one(ra: float, dec: float, ra0: float, dec0: float) -> tuple[float, float]:
    a, d, a0, d0 = map(math.radians, (ra, dec, ra0, dec0))
    c = math.sin(d0) * math.sin(d) + math.cos(d0) * math.cos(d) * math.cos(a - a0)
    return math.degrees(math.cos(d) * math.sin(a - a0) / c), math.degrees((math.cos(d0) * math.sin(d) - math.sin(d0) * math.cos(d) * math.cos(a - a0)) / c)


def parse_sregion_poly(s: str) -> list[tuple[float, float]]:
    if not s or "POLYGON" not in s.upper():
        return []
    nums = [float(x) for x in re.findall(r"[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?", s)]
    if len(nums) >= 6:
        return list(zip(nums[0::2], nums[1::2]))
    return []


def point_in_poly(ra: float, dec: float, poly: list[tuple[float, float]]) -> bool:
    if not poly:
        return True
    ras = [p[0] for p in poly]
    decs = [p[1] for p in poly]
    if dec < min(decs) - 0.02 or dec > max(decs) + 0.02:
        return False
    if max(ras) - min(ras) < 180.0 and (ra < min(ras) - 0.05 or ra > max(ras) + 0.05):
        return False
    pts = [tan_xy_one(a, d, ra, dec) for a, d in poly]
    inside = False
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        if (y1 > 0) != (y2 > 0):
            xint = x1 + (0.0 - y1) * (x2 - x1) / (y2 - y1)
            if xint > 0:
                inside = not inside
    return inside


_RE_SREG = re.compile(r"s_region:\s*['\"]?(POLYGON\s+ICRS[^'\"\n]+)")
_RE_START = re.compile(r"start_time:[^\n]*?(\d{4}-\d{2}-\d{2}T[0-9:\.]+)")
_RE_END = re.compile(r"end_time:[^\n]*?(\d{4}-\d{2}-\d{2}T[0-9:\.]+)")
_RE_EXPT = re.compile(r"effective_exposure_time:\s*([0-9\.eE+-]+)")
_RE_EPH = re.compile(
    r"ephemeris:.*?spatial_x:\s*([0-9\.eE+-]+).*?spatial_y:\s*([0-9\.eE+-]+).*?spatial_z:\s*([0-9\.eE+-]+)"
    r".*?time:\s*([0-9\.eE+-]+).*?velocity_x:\s*([0-9\.eE+-]+).*?velocity_y:\s*([0-9\.eE+-]+).*?velocity_z:\s*([0-9\.eE+-]+)",
    re.S,
)


def _iso_to_mjd_fast(s: str) -> float:
    y, mo, d = int(s[0:4]), int(s[5:7]), int(s[8:10])
    hh, mm, ss = int(s[11:13]), int(s[14:16]), float(s[17:])
    a = (14 - mo) // 12
    yy = y + 4800 - a
    m2 = mo + 12 * a - 3
    jdn = d + (153 * m2 + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045
    return (jdn - 2400001) + (hh + mm / 60.0 + ss / 3600.0) / 24.0


def fetch_wcs_meta(item: tuple[str, str]) -> tuple[tuple[str, str], dict | None]:
    prog, edf = item
    c_path = L2_CACHE / f"{edf}_wcs.json"
    if c_path.exists():
        try:
            return item, json.loads(c_path.read_text())
        except Exception:
            pass
    url = f"{BUCKET}roman/public/{int(prog):04d}/L2/{edf}_wcs.asdf"
    for attempt in range(3):
        try:
            r = get_sess().get(url, timeout=45)
            if r.status_code == 404:
                return item, None
            if r.status_code == 200:
                txt = r.content[:28000].decode("utf-8", errors="ignore")
                m_sr = _RE_SREG.search(txt)
                m_st = _RE_START.search(txt)
                m_et = _RE_END.search(txt)
                m_ex = _RE_EXPT.search(txt)
                m_ep = _RE_EPH.search(txt)
                if m_sr and m_st and m_et and m_ex and m_ep:
                    mjd0 = _iso_to_mjd_fast(m_st.group(1))
                    mjd1 = _iso_to_mjd_fast(m_et.group(1))
                    info = {
                        "start_utc": m_st.group(1),
                        "mjd_mid": 0.5 * (mjd0 + mjd1),
                        "exptime": float(m_ex.group(1)),
                        "s_region": m_sr.group(1).strip(),
                        "eph_mjd": float(m_ep.group(4)),
                        "r_bary_km": [float(m_ep.group(1)), float(m_ep.group(2)), float(m_ep.group(3))],
                        "v_bary_kms": [float(m_ep.group(5)), float(m_ep.group(6)), float(m_ep.group(7))],
                    }
                    c_path.write_text(json.dumps(info))
                    return item, info
        except Exception:
            time.sleep(0.5 * (attempt + 1))
    return item, None


def roman_helio_state_au(wcs_info: dict) -> tuple[Time, np.ndarray, np.ndarray]:
    t_mid = Time(wcs_info["mjd_mid"], format="mjd", scale="utc")
    t_eph = Time(wcs_info["eph_mjd"], format="mjd", scale="utc")
    dt_s = (t_mid - t_eph).to_value("s")
    rb = np.array(wcs_info["r_bary_km"], float) + np.array(wcs_info["v_bary_kms"], float) * dt_s
    vb = np.array(wcs_info["v_bary_kms"], float)
    p_sun, v_sun = get_body_barycentric_posvel("sun", t_mid)
    rs = p_sun.xyz.to_value("km")
    vs = v_sun.xyz.to_value("km/s")
    return t_mid, (rb - rs) / AU_KM, (vb - vs) * 86400.0 / AU_KM


def _hms(ra: float) -> str:
    h = (ra % 360.0) / 15.0 + 1e-9
    return "%02d-%02d-%05.2f" % (int(h), int(h * 60) % 60, (h * 3600) % 60)


def _dms(d: float) -> str:
    s = "M" if d < 0 else ""
    d = abs(d) + 1e-9
    return s + "%02d-%02d-%04.1f" % (int(d), int(d * 60) % 60, (d * 3600) % 60)


def query_jpl_sbident_field_l2(tag: str, ra_c: float, dec_c: float, wcs_info: dict, hw_ra: float, hw_dec: float) -> list[dict]:
    """Query JPL sb_ident from Roman's actual Sun-Earth L2 heliocentric vector (xobs-hel) across a field box."""
    c_path = L2_CACHE / f"sbident_field_{tag}.json"
    t_mid, R_au, V_aud = roman_helio_state_au(wcs_info)
    if c_path.exists():
        js = json.loads(c_path.read_text())
    else:
        params = {
            "obs-time": t_mid.strftime("%Y-%m-%d_%H:%M:%S"),
            "fov-ra-center": _hms(ra_c),
            "fov-dec-center": _dms(dec_c),
            "fov-ra-hwidth": round(hw_ra, 3),
            "fov-dec-hwidth": round(hw_dec, 3),
            "two-pass": "true",
            "suppress-first-pass": "true",
            "mag-required": "false",
            "xobs-hel": ",".join("%.12E" % v for v in list(R_au) + list(V_aud)),
        }
        js = None
        for attempt in range(3):
            try:
                r = requests.get("https://ssd-api.jpl.nasa.gov/sb_ident.api", params=params, headers=UA, timeout=(25, 240))
                if r.status_code == 200:
                    js = r.json()
                    break
            except Exception:
                time.sleep(3 * (attempt + 1))
        if js is None:
            return []
        c_path.write_text(json.dumps(js, indent=2))

    bodies = []
    for o in js.get("data_second_pass") or []:
        sc = SkyCoord(o[1], o[2].replace("'", " ").replace('"', ""), unit=(u.hourangle, u.deg))
        bodies.append({"name": o[0], "ra": float(sc.ra.deg), "dec": float(sc.dec.deg), "V": str(o[6])})
    return bodies


def count_distinct_pixel_positions(dets: list[dict], min_pix_step: float = 10.0) -> int:
    accepted: list[tuple[int, float, float]] = []
    for d in sorted(dets, key=lambda r: -r["snr"]):
        det_i = int(d["det"])
        x, y = float(d["x"]), float(d["y"])
        if all((det_i != a[0]) or (math.hypot(x - a[1], y - a[2]) > min_pix_step) for a in accepted):
            accepted.append((det_i, x, y))
    return len(accepted)


def prefetch_predecessor_parquets(df_dets_c3: pd.DataFrame) -> dict[tuple[str, str, int, str], pd.DataFrame | None]:
    """Identify all unique predecessor (prog_str, exp, det, filt_l) files needed by latent_check_agy.check_detections
    and pre-fetch them in parallel with 8 threads (keeping only the 6 small coordinate/flux columns!)."""
    timeline = latent_check_agy.build_exposure_timeline()
    exp_to_idx = dict(zip(timeline["exp"].astype(str), timeline["chron_idx"]))
    needed: set[tuple[str, str, int, str]] = set()
    for r in df_dets_c3.itertuples():
        exp_s = str(r.exp)
        det_i = int(r.det)
        if exp_s not in exp_to_idx:
            continue
        k = exp_to_idx[exp_s]
        mjd_now = float(timeline.loc[k, "mjd_mid"])
        for back in (1, 2, 3):
            if k - back < 0:
                continue
            prev = timeline.iloc[k - back]
            dt_min = (mjd_now - float(prev["mjd_mid"])) * 1440.0
            if dt_min > 120.0:
                continue
            p_prog = prev["prog"]
            p_str = f"{int(p_prog):04d}" if str(p_prog).isdigit() else str(p_prog)
            needed.add((p_str, str(prev["exp"]), det_i, str(prev["filt"]).lower()))

    needed_list = sorted(needed)
    print(f"Pre-fetching {len(needed_list)} unique predecessor L4 catalogs across 8 S3 threads for latent_check_agy...", flush=True)

    def _dl_one(item: tuple[str, str, int, str]) -> tuple[tuple[str, str, int, str], pd.DataFrame | None]:
        p_str, exp_s, det_i, fl_l = item
        url = f"{BUCKET}roman/public/{p_str}/L4/{exp_s}_wfi{det_i:02d}_{fl_l}_cat.parquet"
        for attempt in range(3):
            try:
                r = get_sess().get(url, timeout=45)
                if r.status_code == 404:
                    return item, None
                if r.status_code == 200:
                    tbl = pq.read_table(io.BytesIO(r.content), use_threads=False)
                    want = [c for c in ("x_psf", "y_psf", "x_centroid", "y_centroid", "kron_flux", "psf_flux") if c in tbl.column_names]
                    return item, tbl.select(want).to_pandas()
            except Exception:
                time.sleep(0.5 * (attempt + 1))
        return item, None

    cache_out: dict[tuple[str, str, int, str], pd.DataFrame | None] = {}
    t_p = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for i, (k, df_p) in enumerate(ex.map(_dl_one, needed_list), 1):
            cache_out[k] = df_p
            if i % 400 == 0 or i == len(needed_list):
                print(f"  pre-fetched {i}/{len(needed_list)} predecessor parquets ({time.time()-t_p:.1f}s)...", flush=True)
    return cache_out


def main():
    wait_for_load_gate(25.5, label="03_verify_dither_latent_l2")
    t0 = time.time()

    surv = pd.read_parquet(WORK_DIR / "stage1_survivors_pre_dither.parquet").copy()
    surv["sample_role"] = "REAL"
    surv["cand_id"] = [f"SNCAND_{i+1:04d}" for i in range(len(surv))]

    cb = pd.read_parquet(WORK_DIR / "ctrlB_field_dropouts.parquet").copy()
    cb["sample_role"] = "CTRL_B"
    cb["cand_id"] = [f"CTRLB_{i+1:03d}" for i in range(len(cb))]

    cc_full = pd.read_parquet(WORK_DIR / "ctrlC_displaced_survivors.parquet").copy()
    cc = cc_full.sample(n=min(120, len(cc_full)), random_state=20261212).reset_index(drop=True)
    cc["sample_role"] = "CTRL_C"
    cc["cand_id"] = [f"CTRLC_{i+1:03d}" for i in range(len(cc))]

    pool = pd.concat([surv, cb, cc], ignore_index=True)
    print(f"Batch Stage-2 verification pool: REAL={len(surv)}, CTRL_B={len(cb)}, CTRL_C={len(cc)} (total={len(pool)})", flush=True)

    dets_csv = WORK_DIR / "stage2_per_exposure_detections.csv"
    if dets_csv.exists() and dets_csv.stat().st_size > 10000:
        print(f"Loading cached {dets_csv.name}...", flush=True)
        df_dets = pd.read_csv(dets_csv)
        all_exp_dets = df_dets.to_dict(orient="records")
        print(f"Loaded {len(all_exp_dets)} per-exposure detections from disk!", flush=True)
    else:
        sc_records = json.loads((WORK_DIR / "skycells_multiband.json").read_text())
        sc_map = {r["skycell"]: r for r in sc_records}
        cand_ras = pool["ra"].to_numpy(float)
        cand_decs = pool["dec"].to_numpy(float)
        cand_scs = pool["skycell"].astype(str).to_numpy()

        asn_to_cands: dict[tuple[str, str], list[int]] = {}
        sc_to_cands: dict[str, list[int]] = {}
        for ci, sc_n in enumerate(cand_scs):
            sc_to_cands.setdefault(sc_n, []).append(ci)
        for sc_n, c_idxs in sc_to_cands.items():
            rec = sc_map.get(sc_n)
            if not rec:
                continue
            for fl, entries in rec["l4_by_filter"].items():
                by_pr: dict[str, list] = {}
                for e in entries:
                    by_pr.setdefault(e[0], []).append(e)
                for pr, elist in by_pr.items():
                    pr_i, vis_i, l4k = sorted(elist)[-1]
                    ak = l4k.replace("/L4/", "/L3/").replace("_cat.parquet", "_asn.json")
                    asn_to_cands.setdefault((pr_i, ak), []).extend(c_idxs)

        def _fetch_asn(item: tuple[str, str]) -> tuple[tuple[str, str], list[str]]:
            pr, ak = item
            for attempt in range(3):
                try:
                    r = get_sess().get(BUCKET + ak, timeout=30)
                    if r.status_code == 200:
                        js = r.json()
                        mems = [m.get("expname", "").replace("_cal.asdf", "") for p in js.get("products", []) for m in p.get("members", []) if m.get("expname")]
                        return item, mems
                except Exception:
                    time.sleep(0.5 * (attempt + 1))
            return item, []

        edf_to_candset: dict[tuple[str, str], set[int]] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            for item, mems in ex.map(_fetch_asn, sorted(asn_to_cands.keys())):
                for en in mems:
                    edf_to_candset.setdefault((item[0], en), set()).update(asn_to_cands[item])

        wcs_map: dict[tuple[str, str], dict] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            for item, w in ex.map(fetch_wcs_meta, sorted(edf_to_candset.keys())):
                if w is not None:
                    wcs_map[item] = w

        active_edfs = []
        for (pr, edf), w in wcs_map.items():
            poly = parse_sregion_poly(w["s_region"])
            ins = [ci for ci in edf_to_candset[(pr, edf)] if point_in_poly(float(cand_ras[ci]), float(cand_decs[ci]), poly)]
            if ins:
                active_edfs.append((pr, edf, ins, w))

        def _scan_l4_exp(task):
            pr, edf, c_idxs, w = task
            m_parts = re.match(r"^(r\d+_\d+)_wfi(\d+)_([a-z0-9]+)$", edf)
            if not m_parts:
                return []
            exp_id, det_s, fl_s = m_parts.groups()
            url_l4 = f"{BUCKET}roman/public/{int(pr):04d}/L4/{edf}_cat.parquet"
            try:
                resp = get_sess().get(url_l4, timeout=45)
                if resp.status_code != 200:
                    return []
                tbl = pq.read_table(io.BytesIO(resp.content), use_threads=False)
                cols = [c for c in ("ra", "dec", "ra_psf", "dec_psf", "x_psf", "y_psf", "x_centroid", "y_centroid",
                                    "psf_flux", "psf_flux_err", "sharpness", "psf_flags", "image_flags") if c in tbl.column_names]
                df_e = tbl.select(cols).to_pandas()
            except Exception:
                return []
            if len(df_e) == 0:
                return []
            ra_e = np.where(np.isfinite(df_e["ra_psf"]), df_e["ra_psf"], df_e["ra"])
            dec_e = np.where(np.isfinite(df_e["dec_psf"]), df_e["dec_psf"], df_e["dec"])
            flx_e = df_e["psf_flux"].to_numpy(float)
            err_e = df_e["psf_flux_err"].to_numpy(float)
            hits_out = []
            for ci in c_idxs:
                ra0, dec0 = float(cand_ras[ci]), float(cand_decs[ci])
                cos0 = max(0.1, math.cos(math.radians(dec0)))
                d_rough = np.hypot((ra_e - ra0) * cos0, dec_e - dec0) * 3600.0
                cand_m = np.where((d_rough <= 0.30) & (flx_e > 0) & (err_e > 0))[0]
                if len(cand_m) == 0:
                    continue
                best_j = min(cand_m, key=lambda j: d_rough[j])
                snr_v = float(flx_e[best_j] / err_e[best_j])
                if snr_v < 4.5:
                    continue
                b = df_e.iloc[best_j]
                x_v = float(b["x_psf"]) if np.isfinite(b["x_psf"]) else float(b["x_centroid"])
                y_v = float(b["y_psf"]) if np.isfinite(b["y_psf"]) else float(b["y_centroid"])
                hits_out.append({
                    "cand_idx": ci, "id": str(pool.at[ci, "cand_id"]), "sample_role": str(pool.at[ci, "sample_role"]),
                    "prog": pr, "exp": exp_id, "det": int(det_s), "filt": fl_s, "mjd_mid": w["mjd_mid"], "exptime": w["exptime"],
                    "x": round(x_v, 2), "y": round(y_v, 2), "ra_det": round(float(ra_e[best_j]), 7), "dec_det": round(float(dec_e[best_j]), 7),
                    "flux_nJy": round(float(flx_e[best_j]), 2), "err_nJy": round(float(err_e[best_j]), 2),
                    "snr": round(snr_v, 2), "ab_mag": round(31.4 - 2.5 * math.log10(float(flx_e[best_j])), 3),
                })
            return hits_out

        all_exp_dets = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
            for hlist in ex.map(_scan_l4_exp, active_edfs):
                if hlist:
                    all_exp_dets.extend(hlist)
        df_dets = pd.DataFrame(all_exp_dets)
        df_dets.to_csv(dets_csv, index=False)

    dets_by_cid: dict[str, list[dict]] = {}
    for d in all_exp_dets:
        if float(d["snr"]) >= 5.0:
            dets_by_cid.setdefault(str(d["id"]), []).append(d)

    c3_pass_ids = set()
    for cid, dlist in dets_by_cid.items():
        if len({str(d["exp"]) for d in dlist}) >= 3 and count_distinct_pixel_positions(dlist, 10.0) >= 3:
            c3_pass_ids.add(cid)
    print(f"Candidates passing C3 (>=3 exps & >=3 distinct pixel positions >10px): {len(c3_pass_ids)} / {len(pool)}", flush=True)

    # Pre-fetch predecessor parquets in parallel, then run unmodified latent_check_agy.check_detections!
    df_dets_c3 = df_dets[(df_dets["id"].astype(str).isin(c3_pass_ids)) & (df_dets["snr"].astype(float) >= 5.0)].copy().reset_index(drop=True)
    if len(df_dets_c3):
        pred_cache = prefetch_predecessor_parquets(df_dets_c3)

        def _fast_ram_fetch(prog, exp, det, filt):
            p_str = f"{int(prog):04d}" if str(prog).isdigit() else str(prog)
            return pred_cache.get((p_str, str(exp), int(det), str(filt).lower()))

        latent_check_agy.fetch_l4_cat = _fast_ram_fetch
        print("Evaluating latent_check_agy.check_detections from pre-fetched cache...", flush=True)
        pairs_df, lat_sum_df = latent_check_agy.check_detections(df_dets_c3)
        pairs_df.to_csv(WORK_DIR / "stage2_latent_pairs.csv", index=False)
        lat_sum_df.to_csv(WORK_DIR / "stage2_latent_summary.csv", index=False)
        fail_exp_pairs = set(
            zip(pairs_df.loc[pairs_df["pair_verdict"] == "FAIL_LATENT", "id"].astype(str),
                pairs_df.loc[pairs_df["pair_verdict"] == "FAIL_LATENT", "exp"].astype(str))
        )
        lat_verdict_map = dict(zip(lat_sum_df["id"].astype(str), lat_sum_df["overall_verdict"].astype(str)))
    else:
        fail_exp_pairs = set()
        lat_verdict_map = {}

    # Run field-wide Roman-at-L2 JPL sb_ident asteroid checks across all 8 fields (using cached _wcs.json spacecraft states!)
    field_wcs_rep: dict[str, dict] = {}
    for w_file in sorted(L2_CACHE.glob("*_wcs.json"))[:800]:
        w_d = json.loads(w_file.read_text())
        poly = parse_sregion_poly(w_d.get("s_region", ""))
        if not poly:
            continue
        ra_p, dec_p = poly[0]
        for fld, g_f in pool.groupby("field"):
            if fld in field_wcs_rep:
                continue
            if abs(dec_p - float(g_f["dec"].median())) < 2.0 and abs(ra_p - float(g_f["ra"].median())) < 4.0:
                field_wcs_rep[str(fld)] = w_d

    field_asteroids: dict[str, list[dict]] = {}
    print("Querying JPL sb_ident from Roman's Sun-Earth L2 spacecraft state across all 8 fields...", flush=True)
    for fld, g_f in pool.groupby("field"):
        fld_s = str(fld)
        w_rep = field_wcs_rep.get(fld_s)
        if not w_rep:
            field_asteroids[fld_s] = []
            continue
        ra_c = 0.5 * (float(g_f["ra"].min()) + float(g_f["ra"].max()))
        dec_c = 0.5 * (float(g_f["dec"].min()) + float(g_f["dec"].max()))
        hw_ra = max(0.35, 0.55 * (float(g_f["ra"].max()) - float(g_f["ra"].min())) + 0.15)
        hw_dec = max(0.35, 0.55 * (float(g_f["dec"].max()) - float(g_f["dec"].min())) + 0.15)
        bodies = query_jpl_sbident_field_l2(fld_s, ra_c, dec_c, w_rep, hw_ra, hw_dec)
        field_asteroids[fld_s] = bodies
        print(f"  L2 sb_ident {fld_s:22s}: {len(bodies):3d} Solar System bodies in {2*hw_ra:.2f}x{2*hw_dec:.2f} deg FOV", flush=True)

    out_rows = []
    for ci, r in pool.iterrows():
        cid = str(r["cand_id"])
        dlist = dets_by_cid.get(cid, [])
        n_exp_5 = len({str(d["exp"]) for d in dlist})
        n_filt_5 = len({str(d["filt"]) for d in dlist})
        n_pix_5 = count_distinct_pixel_positions(dlist, 10.0)

        clean_d = [d for d in dlist if (cid, str(d["exp"])) not in fail_exp_pairs]
        nc_exp = len({str(d["exp"]) for d in clean_d})
        nc_filt = len({str(d["filt"]) for d in clean_d})
        nc_pix = count_distinct_pixel_positions(clean_d, 10.0)

        if len(clean_d) >= 2:
            mjds = np.array([float(d["mjd_mid"]) for d in clean_d])
            dt_span = float(mjds.max() - mjds.min())
            ras = np.array([float(d["ra_det"]) for d in clean_d])
            decs = np.array([float(d["dec_det"]) for d in clean_d])
            ra_med, dec_med = float(np.median(ras)), float(np.median(decs))
            seps = [ang_sep_arcsec(ra_med, dec_med, float(a), float(b)) for a, b in zip(ras, decs)]
            rms_exp = float(np.sqrt(np.mean(np.square(seps))))
            if dt_span > 0.01:
                m_e = mjds <= np.median(mjds)
                m_l = ~m_e
                epoch_shift = ang_sep_arcsec(float(np.median(ras[m_e])), float(np.median(decs[m_e])),
                                             float(np.median(ras[m_l])), float(np.median(decs[m_l]))) if (np.any(m_e) and np.any(m_l)) else 0.0
            else:
                epoch_shift = 0.0
        else:
            dt_span = 0.0
            rms_exp = 9.99
            epoch_shift = 9.99

        p_c3 = (n_exp_5 >= 3) and (n_pix_5 >= 3) and (n_filt_5 >= 3 or int(r["n_filters_snr6"]) >= 3)
        lv = lat_verdict_map.get(cid, "NOT_RUN_FAILED_C3" if not p_c3 else "NO_DETECTIONS")
        p_c5 = p_c3 and (lv != "FAIL_LATENT_ALL_EXPOSURES") and (nc_exp >= 3) and (nc_pix >= 3)
        p_stat = p_c5 and (float(r["astrom_rms_as"]) < 0.045) and (epoch_shift < 0.055)

        bodies = field_asteroids.get(str(r["field"]), [])
        min_ast_sep = 9999.0
        nearest_ast = ""
        for b in bodies:
            sp = ang_sep_arcsec(float(r["ra"]), float(r["dec"]), b["ra"], b["dec"])
            if sp < min_ast_sep:
                min_ast_sep = sp
                nearest_ast = f"{b['name']} (V={b['V']}, sep={sp:.1f}\")"
        sb_clear = min_ast_sep > 20.0

        row_d = r.to_dict()
        row_d["n_exp_snr5"] = n_exp_5
        row_d["n_exp_filts_snr5"] = n_filt_5
        row_d["n_distinct_pix_pos"] = n_pix_5
        row_d["n_clean_exp_snr5"] = nc_exp
        row_d["n_clean_filts_snr5"] = nc_filt
        row_d["n_clean_pix_pos"] = nc_pix
        row_d["exp_dt_span_d"] = round(dt_span, 4)
        row_d["exp_astrom_rms_as"] = round(rms_exp, 4)
        row_d["epoch_shift_as"] = round(epoch_shift, 4)
        row_d["latent_verdict"] = lv
        row_d["sbident_l2_min_sep_as"] = round(min_ast_sep, 2)
        row_d["sbident_nearest"] = nearest_ast
        row_d["pass_C3_dither"] = bool(p_c3)
        row_d["pass_C5_latent"] = bool(p_c5)
        row_d["pass_C4_stationary_L2"] = bool(p_stat and sb_clear)
        row_d["pass_stage2"] = bool(p_c3 and p_c5 and p_stat and sb_clear)
        out_rows.append(row_d)

    df_all = pd.DataFrame(out_rows)
    df_all.to_parquet(WORK_DIR / "stage2_all_checked.parquet", index=False)

    print("\n================ STAGE 2 AUDIT (REAL vs CTRL_B vs CTRL_C) ================")
    for role, g in df_all.groupby("sample_role"):
        print(
            f"  {role:8s}: tested={len(g):4d} | C3_dither={int(g['pass_C3_dither'].sum()):4d} "
            f"| C5_latent_clean={int(g['pass_C5_latent'].sum()):4d} (failed_latent={int(g['pass_C3_dither'].sum() - g['pass_C5_latent'].sum()):3d}) "
            f"| C4_stat+L2={int(g['pass_C4_stationary_L2'].sum()):4d} -> PASS_STAGE2={int(g['pass_stage2'].sum()):4d}",
            flush=True,
        )

    df_real_s2 = df_all[(df_all["sample_role"] == "REAL") & (df_all["pass_stage2"])].reset_index(drop=True)
    df_real_s2.to_parquet(WORK_DIR / "stage2_survivors_post_dither_latent.parquet", index=False)
    print(f"\nSaved {len(df_real_s2)} REAL Stage-2 survivors -> work/stage2_survivors_post_dither_latent.parquet (elapsed {time.time()-t0:.1f}s)!", flush=True)


if __name__ == "__main__":
    main()
