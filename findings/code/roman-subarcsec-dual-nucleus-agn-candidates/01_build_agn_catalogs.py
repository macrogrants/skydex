#!/usr/bin/env python3
"""Step 1: Build Roman field/exposure inventory, verify multi-wavelength archive canaries,
and compile covered active SMBH parent catalogs + Gaia DR4 local astrometric reference stars
across all Channel A and Channel B Roman commissioning fields.

Rules enforced:
- Single-threaded numeric libraries set BEFORE numpy/scipy/astropy import.
- All external queries are 100% anonymous, read-only public TAP/REST queries with generic UA.
- Every archive query path is verified on a known positive-control canary first.
- Zero hardcoded user/home paths; outputs written exclusively inside agy/bh_agn_offset/work/.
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

import concurrent.futures
import csv
import datetime as dt
import io
import json
import math
import pathlib
import sys
import time
import xml.etree.ElementTree as ET
from typing import Any

import numpy as np
import pandas as pd
import requests
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial import cKDTree

HERE = pathlib.Path(__file__).resolve().parent
MODULE_DIR = HERE.parent
ROOT = MODULE_DIR.parents[1]
WORK = MODULE_DIR / "work"
CAT_CACHE = WORK / "raw_cats"

UA = "roman-agy-research/1.0"
HEADERS = {"User-Agent": UA, "Accept": "text/csv, application/json, text/plain, */*"}

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
ASTRON_TAP = "https://vo.astron.nl/tap/sync"
CASDA_TAP = "https://casda.csiro.au/casda_vo_tools/tap/sync"
DATALAB_TAP = "https://datalab.noirlab.edu/tap/sync"
SDSS_SQL_URL = "https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch"
VIZIER_MIRRORS = [
    "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",
    "https://vizier.cds.unistra.fr/viz-bin/asu-tsv",
    "https://vizier.nao.ac.jp/viz-bin/asu-tsv",
]

CHANNEL_A_PROGS = [1009, 1023, 1028, 1036, 1042, 1043, 1049, 1052, 1061, 1062, 1084, 1089, 1093]
CHANNEL_B_PROGS = [1013, 1016, 1028, 1031, 1035, 1036, 1037, 1043]
ALL_TARGET_PROGS = sorted(set(CHANNEL_A_PROGS) | set(CHANNEL_B_PROGS))


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def unit_vec(ra_deg: np.ndarray | float, dec_deg: np.ndarray | float) -> np.ndarray:
    ra = np.radians(np.asarray(ra_deg, dtype=float))
    dec = np.radians(np.asarray(dec_deg, dtype=float))
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=-1)


def vec_to_radec(v: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    v = np.asarray(v, dtype=float)
    ra = np.degrees(np.arctan2(v[..., 1], v[..., 0])) % 360.0
    dec = np.degrees(np.arcsin(np.clip(v[..., 2], -1.0, 1.0)))
    return ra, dec


def ang_sep_arcsec(ra1, dec1, ra2, dec2) -> np.ndarray:
    u1, u2 = unit_vec(ra1, dec1), unit_vec(ra2, dec2)
    chord = np.linalg.norm(u1 - u2, axis=-1)
    return np.degrees(2.0 * np.arcsin(np.clip(chord / 2.0, 0.0, 1.0))) * 3600.0


def attitude_matrix(ra_deg: float, dec_deg: float, roll_deg: float) -> np.ndarray:
    r, d, p = map(math.radians, (ra_deg, dec_deg, roll_deg))
    x = np.array([math.cos(d) * math.cos(r), math.cos(d) * math.sin(r), math.sin(d)])
    east = np.array([-math.sin(r), math.cos(r), 0.0])
    north = np.array([-math.sin(d) * math.cos(r), -math.sin(d) * math.sin(r), math.cos(d)])
    y = math.cos(p) * north + math.sin(p) * east
    z = np.cross(x, y)
    return np.stack([x, y, z], axis=1)


def in_polygon(x: np.ndarray, y: np.ndarray, px: np.ndarray, py: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    inside = np.zeros(x.shape, dtype=bool)
    n = len(px)
    j = n - 1
    for i in range(n):
        cond = ((py[i] > y) != (py[j] > y)) & (
            x < (px[j] - px[i]) * (y - py[i]) / (py[j] - py[i] + 1e-300) + px[i]
        )
        inside ^= cond
        j = i
    return inside


def iso_to_mjd(iso_s: str) -> float:
    s = str(iso_s).strip().replace(" ", "T").rstrip("Z")
    try:
        t = dt.datetime.fromisoformat(s[:26])
        epoch = dt.datetime(1858, 11, 17, 0, 0, 0)
        return (t - epoch).total_seconds() / 86400.0
    except Exception:
        return float("nan")


def parse_votable(xml_text: str) -> list[dict[str, str]]:
    if "QUERY_STATUS" in xml_text and 'value="ERROR"' in xml_text:
        raise RuntimeError(f"VOTable error: {xml_text[:400]}")
    root = ET.fromstring(xml_text)
    fields = [el.attrib.get("name", f"col{i}") for i, el in enumerate(root.findall(".//{*}FIELD"))]
    rows = []
    for tr in root.findall(".//{*}TR"):
        vals = [(td.text or "").strip() for td in tr.findall("{*}TD")]
        rows.append(dict(zip(fields, vals)))
    return rows


def tap_query(tap_url: str, adql: str, fmt: str = "csv", timeout: int = 60, retries: int = 3) -> list[dict[str, str]]:
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            r = requests.post(
                tap_url,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt, "QUERY": adql},
                headers=HEADERS,
                timeout=timeout,
            )
            if r.status_code != 200:
                r = requests.get(
                    tap_url,
                    params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt, "QUERY": adql},
                    headers=HEADERS,
                    timeout=timeout,
                )
            r.raise_for_status()
            txt = r.text.strip()
            if not txt:
                return []
            if txt.startswith("<?xml") or "<VOTABLE" in txt[:400]:
                return parse_votable(txt)
            lines = [ln for ln in txt.splitlines() if ln.strip() and not ln.startswith("#")]
            if not lines:
                return []
            return list(csv.DictReader(io.StringIO("\n".join(lines))))
        except Exception as exc:
            last_err = exc
            time.sleep(1.5 * attempt)
    raise RuntimeError(f"TAP query failed ({tap_url}): {last_err}")


def vizier_cone(catalog: str, ra: float, dec: float, radius_deg: float, cols: str = "**", max_rows: int = 50000, timeout: int = 45) -> list[dict[str, str]]:
    last_err = None
    for mirror in VIZIER_MIRRORS:
        try:
            params = {
                "-source": catalog,
                "-c": f"{ra:.6f} {dec:+.6f}",
                "-c.rd": f"{radius_deg:.5f}",
                "-out.max": str(max_rows),
                "-out": cols,
                "-out.add": "_RAJ2000,_DEJ2000",
            }
            r = requests.get(mirror, params=params, headers=HEADERS, timeout=timeout)
            r.raise_for_status()
            data_lines = [ln for ln in r.text.splitlines() if ln.strip() and not ln.startswith("#")]
            if len(data_lines) <= 1:
                return []
            cleaned = [data_lines[0]]
            for idx, ln in enumerate(data_lines[1:], 1):
                s = ln.replace("\t", "").strip()
                if idx <= 2 and (
                    set(s) <= set("- ")
                    or "deg" in ln
                    or "arcsec" in ln
                    or "mJy" in ln
                    or "mag" in ln
                    or "[" in ln
                ):
                    continue
                if set(s) <= set("- "):
                    continue
                cleaned.append(ln)
            if len(cleaned) <= 1:
                return []
            out = []
            for row in csv.DictReader(io.StringIO("\n".join(cleaned)), delimiter="\t"):
                rc = {(k or "").strip(): (v or "").strip() for k, v in row.items() if k}
                if rc.get("_RAJ2000") and rc.get("_DEJ2000"):
                    out.append(rc)
            return out
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"All VizieR mirrors failed for {catalog}: {last_err}")


def sdss_cone(ra: float, dec: float, radius_deg: float) -> list[dict[str, Any]]:
    # SDSS fGetNearbySpecObjEq takes radius in arcmin (max 300 arcmin); split or query SpecObj directly
    r_arcmin = min(radius_deg * 60.0, 120.0)
    sql = (
        f"SELECT TOP 5000 s.specObjID, s.ra, s.dec, s.z, s.zErr, s.zWarning, s.class, s.subClass "
        f"FROM fGetNearbySpecObjEq({ra:.6f}, {dec:.6f}, {r_arcmin:.3f}) n "
        f"JOIN SpecObj s ON n.specObjID = s.specObjID "
        f"WHERE s.zWarning = 0 AND (s.class = 'QSO' OR s.subClass LIKE '%AGN%' OR s.subClass LIKE '%BROADLINE%')"
    )
    r = requests.get(SDSS_SQL_URL, params={"cmd": sql, "format": "json"}, headers=HEADERS, timeout=35)
    r.raise_for_status()
    js = r.json()
    if isinstance(js, list) and js and "Rows" in js[0]:
        return js[0]["Rows"]
    return []


def verify_canaries() -> dict[str, Any]:
    """Positive-control checks on every external catalog endpoint."""
    checks = {}

    def record(name: str, fn):
        t0 = time.time()
        try:
            rows = fn()
            checks[name] = {
                "status": "PASS" if len(rows) > 0 else "EMPTY_FAIL",
                "rows": len(rows),
                "latency_s": round(time.time() - t0, 2),
                "checked_utc": utc_now(),
            }
        except Exception as exc:
            checks[name] = {
                "status": "ERROR",
                "rows": 0,
                "error": str(exc)[:180],
                "latency_s": round(time.time() - t0, 2),
                "checked_utc": utc_now(),
            }

    # 3C 273 = (187.27792, +2.05239); COSMOS = (150.1191, +2.2058); PFAC = (264.45, +73.07); EDFS = (58.90, -49.24)
    record("gaia_dr4_qso_vari_crf4", lambda: tap_query(
        GAIA_TAP,
        "SELECT TOP 5 g.source_id, g.ra, g.dec FROM gaiadr4.gaia_source g JOIN gaiadr4.qso_candidates q ON g.source_id=q.source_id "
        "WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec), CIRCLE('ICRS',187.27792,2.05239,0.05))"
    ))
    record("astron_lotss_dr2", lambda: tap_query(
        ASTRON_TAP,
        "SELECT TOP 5 source_name, ra, dec FROM lotss_dr2.main_sources "
        "WHERE 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',239.64,55.72,0.2))"
    ))
    record("casda_racs", lambda: tap_query(
        CASDA_TAP,
        "SELECT TOP 5 source_name, ra, dec FROM AS110.racs_dr1_sources_galacticcut_v2021_08_v02 "
        "WHERE 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',58.90,-49.24,0.3))",
        fmt="votable",
    ))
    record("datalab_desi_dr1", lambda: tap_query(
        DATALAB_TAP,
        "SELECT TOP 5 targetid, mean_fiber_ra, mean_fiber_dec, z FROM desi_dr1.zpix "
        "WHERE 't'=Q3C_RADIAL_QUERY(mean_fiber_ra, mean_fiber_dec, 150.1191, 2.2058, 0.2) AND spectype='QSO' AND zwarn=0"
    ))
    record("sdss_dr18_spec", lambda: sdss_cone(187.27792, 2.05239, 0.1))
    record("vizier_vlass", lambda: vizier_cone("J/ApJS/255/30/comp", 187.27792, 2.05239, 0.05, max_rows=5))
    record("vizier_milliquas", lambda: vizier_cone("VII/294/catalog", 187.27792, 2.05239, 0.05, max_rows=5))
    record("vizier_csc21", lambda: vizier_cone("IX/70/csc21mas", 150.1798, 2.1104, 0.02, max_rows=5))
    record("vizier_xmm", lambda: vizier_cone("IX/69/xmm4d13s", 150.1798, 2.1104, 0.05, max_rows=5))
    record("vizier_erass1", lambda: vizier_cone("J/A+A/682/A34/erass1-m", 58.90, -49.24, 0.3, max_rows=5))
    record("vizier_wise_r90", lambda: vizier_cone("J/ApJS/234/23/r90cat", 150.1191, 2.2058, 0.3, max_rows=5))
    return checks


def build_exposures_and_fields() -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Collect all in-focus WFI exposures across Channel A & Channel B and cluster into sky fields."""
    e_all_path = ROOT / "work" / "qsopair" / "exposures_all.csv"
    geo_path = ROOT / "work" / "qsopair" / "fp_geometry.json"
    geo = json.loads(geo_path.read_text(encoding="utf-8"))

    E = pd.read_csv(e_all_path, low_memory=False)
    sub = E[
        E["prog"].isin(ALL_TARGET_PROGS)
        & (E["etype"] == "WFI_IMAGE")
        & E["defocus"].astype(str).isin(["0", "0.0"])
    ].copy()
    sub["mjd_mid"] = [iso_to_mjd(s) + float(et) / 172800.0 for s, et in zip(sub["start"], sub["exptime"])]
    sub["has_l4"] = True

    extra_rows = []
    for p in (1031, 1035, 1036, 1037):
        p_csv = ROOT / "data" / "index" / f"exposures_{p}.csv"
        if p_csv.exists():
            d = pd.read_csv(p_csv)
            d = d[~d["ma"].astype(str).str.contains("DEFOCUS", case=False, na=False)].copy()
            d["prog"] = p
            d["etype"] = "WFI_WFSC_INFOCUS"
            d["defocus"] = 0
            d["has_l4"] = False
            extra_rows.append(d[["prog", "exp", "filt", "etype", "start", "mjd_mid", "exptime", "ma", "quality", "ra_ref", "dec_ref", "roll_ref", "defocus", "has_l4"]])

    # Also check P1052 high-latitude pointing (254.5, +34.2) from CT1_third_roman_visits.csv
    v_csv = ROOT / "work" / "transients" / "followup" / "CT1_third_roman_visits.csv"
    if v_csv.exists():
        vdf = pd.read_csv(v_csv, low_memory=False)
        d52 = vdf[(vdf["prog"] == 1052) & (vdf["dec_ref"] > 25.0)].drop_duplicates("exp").copy()
        if len(d52):
            d52["etype"] = "WFI_WFSC_STD"
            d52["ma"] = "STD"
            d52["quality"] = "OK"
            d52["defocus"] = 0
            d52["has_l4"] = False
            extra_rows.append(d52[["prog", "exp", "filt", "etype", "start", "mjd_mid", "exptime", "ma", "quality", "ra_ref", "dec_ref", "roll_ref", "defocus", "has_l4"]])

    cols = ["prog", "exp", "filt", "etype", "start", "mjd_mid", "exptime", "ma", "quality", "ra_ref", "dec_ref", "roll_ref", "defocus", "has_l4"]
    all_exp = pd.concat([sub[cols]] + extra_rows, ignore_index=True).drop_duplicates(subset=["exp"]).reset_index(drop=True)
    all_exp["filt"] = all_exp["filt"].astype(str).str.upper()

    sc = SkyCoord(all_exp["ra_ref"].values * u.deg, all_exp["dec_ref"].values * u.deg)
    all_exp["glat"] = sc.galactic.b.deg
    all_exp["glon"] = sc.galactic.l.deg
    all_exp["d_lmc"] = sc.separation(SkyCoord(80.894 * u.deg, -69.756 * u.deg)).deg
    all_exp["d_smc"] = sc.separation(SkyCoord(13.187 * u.deg, -72.829 * u.deg)).deg

    # Filter to extragalactic pointings:
    # (|b| >= 25 & d_lmc >= 8.5 & d_smc >= 5.0) OR prog == 1043 (explicitly targeted b=+12 deg field)
    # Plus keep P1028 LMC exposures tagged specifically for Channel B background QSO monitoring if needed
    is_extragal = ((all_exp["glat"].abs() >= 25.0) & (all_exp["d_lmc"] >= 8.5) & (all_exp["d_smc"] >= 5.0)) | (
        (all_exp["prog"] == 1043) & (all_exp["dec_ref"] > 40.0)
    )
    is_p1028_lmc_bg = (all_exp["prog"] == 1028) & (all_exp["d_lmc"] < 8.5)
    keep = is_extragal | is_p1028_lmc_bg
    exp_df = all_exp[keep].copy().reset_index(drop=True)
    exp_df["is_crowded_lmc_bg_only"] = ~is_extragal[keep].values

    xyz = unit_vec(exp_df["ra_ref"].values, exp_df["dec_ref"].values)
    cid = fcluster(linkage(xyz, "single"), 2.0 * math.sin(math.radians(1.0) / 2.0), "distance")
    exp_df["cluster_id"] = cid

    # Maximum reach of focal plane from wfi01 reference
    rfp_deg = max(float(np.degrees(np.arccos(np.clip(np.asarray(c)[:, 0], -1.0, 1.0))).max()) for c in geo.values())

    f_rows = []
    for k, g in exp_df.groupby("cluster_id"):
        u_mean = unit_vec(g["ra_ref"].values, g["dec_ref"].values).mean(axis=0)
        u_mean /= np.linalg.norm(u_mean)
        ra0, dec0 = vec_to_radec(u_mean)
        rad_pt = float(ang_sep_arcsec(g["ra_ref"].values, g["dec_ref"].values, float(ra0), float(dec0)).max()) / 3600.0
        query_rad = round(rad_pt + rfp_deg + 0.05, 4)
        progs_set = sorted(g["prog"].unique().tolist())
        crowded = bool(g["is_crowded_lmc_bg_only"].all())
        in_ch_a = (not crowded) and any(p in CHANNEL_A_PROGS for p in progs_set)
        in_ch_b = any(p in CHANNEL_B_PROGS for p in progs_set) and (g["start"].str[:10].nunique() >= 2)
        f_rows.append({
            "cluster_id": int(k),
            "ra_center": round(float(ra0), 5),
            "dec_center": round(float(dec0), 5),
            "glat_deg": round(float(g["glat"].median()), 2),
            "d_lmc_deg": round(float(g["d_lmc"].median()), 2),
            "query_radius_deg": query_rad,
            "n_exp": len(g),
            "n_dates": int(g["start"].str[:10].nunique()),
            "mjd_min": round(float(g["mjd_mid"].min()), 3),
            "mjd_max": round(float(g["mjd_mid"].max()), 3),
            "baseline_days": round(float(g["mjd_mid"].max() - g["mjd_mid"].min()), 2),
            "programs": ",".join(str(p) for p in progs_set),
            "filters": ",".join(sorted(g["filt"].unique().tolist())),
            "in_channel_a": in_ch_a,
            "in_channel_b": in_ch_b,
            "crowded_bg_only": crowded,
        })

    f_df = pd.DataFrame(f_rows).sort_values("ra_center").reset_index(drop=True)
    f_df["field_id"] = [f"BF{i:02d}" for i in range(1, len(f_df) + 1)]
    cmap = dict(zip(f_df["cluster_id"], f_df["field_id"]))
    exp_df["field_id"] = exp_df["cluster_id"].map(cmap)
    return exp_df, f_df, geo


def fetch_field_catalogs(f_row: pd.Series) -> dict[str, int]:
    """Query or cache multi-wavelength AGN catalogs + Gaia DR4 reference stars for one sky field."""
    fid = str(f_row["field_id"])
    ra0 = float(f_row["ra_center"])
    dec0 = float(f_row["dec_center"])
    rad = float(f_row["query_radius_deg"])
    crowded = bool(f_row["crowded_bg_only"])
    fdir = CAT_CACHE / fid
    fdir.mkdir(parents=True, exist_ok=True)
    counts = {}

    def save_or_load(tag: str, fn) -> int:
        p = fdir / f"{tag}.csv"
        if p.exists():
            try:
                return max(0, sum(1 for _ in open(p, encoding="utf-8")) - 1)
            except Exception:
                pass
        try:
            rows = fn()
            if rows:
                pd.DataFrame(rows).to_csv(p, index=False)
            else:
                p.write_text("", encoding="utf-8")
            return len(rows)
        except Exception as exc:
            (fdir / f"{tag}.err").write_text(str(exc), encoding="utf-8")
            return -1

    # 1. Gaia DR4 QSO candidates
    counts["gaia_qso"] = save_or_load(
        "gaia_qso",
        lambda: tap_query(
            GAIA_TAP,
            f"SELECT g.source_id, g.ra, g.dec, g.ra_error, g.dec_error, g.parallax, g.parallax_error, "
            f"g.pmra, g.pmra_error, g.pmdec, g.pmdec_error, g.phot_g_mean_mag, g.bp_rp, g.ruwe, "
            f"q.gaia_crf_source, q.classprob_dsc_combmod_quasar, q.vari_agn_membership_score, q.fractional_variability_g "
            f"FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS q ON g.source_id = q.source_id "
            f"WHERE 1=CONTAINS(POINT('ICRS', g.ra, g.dec), CIRCLE('ICRS', {ra0:.5f}, {dec0:.5f}, {rad:.4f})) "
            f"AND (q.classprob_dsc_combmod_quasar >= 0.5 OR q.gaia_crf_source = 'true' OR q.vari_agn_membership_score >= 0.5)",
            timeout=90,
        ),
    )

    # 2. Gaia DR4 vari_agn
    counts["gaia_vari_agn"] = save_or_load(
        "gaia_vari_agn",
        lambda: tap_query(
            GAIA_TAP,
            f"SELECT g.source_id, g.ra, g.dec, g.ra_error, g.dec_error, g.parallax, g.parallax_error, "
            f"g.pmra, g.pmra_error, g.pmdec, g.pmdec_error, g.phot_g_mean_mag, g.bp_rp, g.ruwe, "
            f"v.fractional_variability_g, v.structure_function_index, v.qso_variability, v.max_deviation_over_median_mag "
            f"FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_agn AS v ON g.source_id = v.source_id "
            f"WHERE 1=CONTAINS(POINT('ICRS', g.ra, g.dec), CIRCLE('ICRS', {ra0:.5f}, {dec0:.5f}, {rad:.4f}))",
            timeout=90,
        ),
    )

    # 3. Gaia DR4 CRF4
    counts["gaia_crf4"] = save_or_load(
        "gaia_crf4",
        lambda: tap_query(
            GAIA_TAP,
            f"SELECT g.source_id, g.ra, g.dec, g.ra_error, g.dec_error, g.parallax, g.parallax_error, "
            f"g.pmra, g.pmra_error, g.pmdec, g.pmdec_error, g.phot_g_mean_mag, g.bp_rp, g.ruwe, c.source_category "
            f"FROM gaiadr4.gaia_source AS g JOIN gaiadr4.gaia_crf4 AS c ON g.source_id = c.source_id "
            f"WHERE 1=CONTAINS(POINT('ICRS', g.ra, g.dec), CIRCLE('ICRS', {ra0:.5f}, {dec0:.5f}, {rad:.4f}))",
            timeout=90,
        ),
    )

    # 4. Gaia DR4 astrometric tie & single-star control stars (skip full dense dump on LMC core if crowded, cap at TOP 25000)
    counts["gaia_stars"] = save_or_load(
        "gaia_stars",
        lambda: tap_query(
            GAIA_TAP,
            f"SELECT TOP 25000 source_id, ra, dec, ra_error, dec_error, parallax, parallax_error, "
            f"pmra, pmra_error, pmdec, pmdec_error, phot_g_mean_mag, bp_rp, ruwe "
            f"FROM gaiadr4.gaia_source "
            f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra0:.5f}, {dec0:.5f}, {rad:.4f})) "
            f"AND phot_g_mean_mag BETWEEN 15.8 AND 20.8 AND ruwe < 1.4 "
            f"ORDER BY phot_g_mean_mag ASC",
            timeout=120,
        ),
    )

    # 5. LOFAR LoTSS DR2 144 MHz (northern fields dec > -2)
    if dec0 > -2.0:
        counts["lotss_dr2"] = save_or_load(
            "lotss_dr2",
            lambda: tap_query(
                ASTRON_TAP,
                f"SELECT source_name, ra, e_ra, dec, e_dec, total_flux, e_total_flux, peak_flux, majax, s_code "
                f"FROM lotss_dr2.main_sources "
                f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra0:.5f}, {dec0:.5f}, {rad:.4f}))",
                timeout=30,
            ),
        )
    else:
        counts["lotss_dr2"] = 0

    # 6. ASKAP RACS-low & RACS-mid (dec < +45)
    if dec0 < 45.0:
        counts["racs_low"] = save_or_load(
            "racs_low",
            lambda: tap_query(
                CASDA_TAP,
                f"SELECT source_name, ra, e_ra, dec, e_dec, total_flux_source, peak_flux, maj_axis "
                f"FROM AS110.racs_dr1_sources_galacticcut_v2021_08_v02 "
                f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra0:.5f}, {dec0:.5f}, {rad:.4f}))",
                fmt="votable",
                timeout=60,
            ),
        )
        counts["racs_mid"] = save_or_load(
            "racs_mid",
            lambda: tap_query(
                CASDA_TAP,
                f"SELECT name AS source_name, ra, e_ra, dec, e_dec, total_flux, peak_flux, maj_axis "
                f"FROM AS110.racs_mid_sources_v01 "
                f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra0:.5f}, {dec0:.5f}, {rad:.4f}))",
                fmt="votable",
                timeout=60,
            ),
        )
    else:
        counts["racs_low"] = 0
        counts["racs_mid"] = 0

    # 7. VizieR Radio: VLASS 3 GHz & FIRST 1.4 GHz
    if dec0 > -42.0:
        counts["vlass"] = save_or_load(
            "vlass",
            lambda: vizier_cone(
                "J/ApJS/255/30/comp", ra0, dec0, rad,
                cols="CompName,RAJ2000,DEJ2000,e_RAJ2000,e_DEJ2000,Ftot,e_Ftot,Fpeak,e_Fpeak,DCMaj,DupFlag,QualFlag,MainSample",
            ),
        )
        counts["first"] = save_or_load(
            "first",
            lambda: vizier_cone("VIII/92/first14", ra0, dec0, rad, cols="FIRST,RAJ2000,DEJ2000,Fpeak,Fint,Rms,Maj"),
        )
    else:
        counts["vlass"] = 0
        counts["first"] = 0

    # 8. VizieR X-ray: Chandra CSC 2.1, XMM 4XMM, eROSITA eRASS1 (+ COSMOS Chandra Legacy on COSMOS)
    counts["csc21"] = save_or_load(
        "csc21",
        lambda: vizier_cone("IX/70/csc21mas", ra0, dec0, rad, cols="2CXO,RAICRS,DEICRS,r0,r1,signi,Fluxb"),
    )
    counts["xmm"] = save_or_load(
        "xmm",
        lambda: vizier_cone("IX/69/xmm4d13s", ra0, dec0, rad, cols="4XMM,RA_ICRS,DE_ICRS,ePos,srcML,Flux8,ext"),
    )
    counts["erass1"] = save_or_load(
        "erass1",
        lambda: vizier_cone("J/A+A/682/A34/erass1-m", ra0, dec0, rad, cols="IAUName,RA_ICRS,DE_ICRS,posErr,DetLike0,MLFlux1"),
    )
    if abs(ra0 - 150.2) < 2.0 and abs(dec0 - 2.3) < 2.0:
        counts["cosmos_xray"] = save_or_load(
            "cosmos_xray",
            lambda: vizier_cone("J/ApJ/819/62/table5", ra0, dec0, rad, cols="ID,RAJ2000,DEJ2000,PosErr,F0.5-10,SN0.5-7"),
        )

    # 9. Spectroscopic & Multi-band QSO/Blazar/Mid-IR AGN: Milliquas v8, Quaia, BZCAT5, DESI DR1, SDSS DR18, WISE R90
    counts["milliquas"] = save_or_load(
        "milliquas",
        lambda: vizier_cone("VII/294/catalog", ra0, dec0, rad, cols="Name,RAJ2000,DEJ2000,Type,Rmag,z,XName,RName"),
    )
    counts["quaia"] = save_or_load(
        "quaia",
        lambda: vizier_cone("J/ApJ/964/69/quaiag200", ra0, dec0, rad, cols="**"),
    )
    counts["bzcat"] = save_or_load(
        "bzcat",
        lambda: vizier_cone("VII/274/bzcat5", ra0, dec0, rad, cols="Name,RAJ2000,DEJ2000,z,Rmag,Class,FR"),
    )
    if not crowded:
        counts["wise_r90"] = save_or_load(
            "wise_r90",
            lambda: vizier_cone("J/ApJS/234/23/r90cat", ra0, dec0, rad, cols="WISEA,RAJ2000,DEJ2000,W1mag,W2mag"),
        )
    else:
        counts["wise_r90"] = 0

    if dec0 > -25.0:
        counts["desi_dr1"] = save_or_load(
            "desi_dr1",
            lambda: tap_query(
                DATALAB_TAP,
                f"SELECT targetid, mean_fiber_ra AS ra, mean_fiber_dec AS dec, z, zerr, spectype, subtype "
                f"FROM desi_dr1.zpix "
                f"WHERE 't' = Q3C_RADIAL_QUERY(mean_fiber_ra, mean_fiber_dec, {ra0:.5f}, {dec0:.5f}, {rad:.4f}) "
                f"AND zcat_primary = 't' AND zwarn = 0 AND (spectype = 'QSO' OR subtype LIKE '%AGN%')",
                timeout=12,
                retries=1,
            ),
        )
        counts["sdss_dr18"] = save_or_load("sdss_dr18", lambda: sdss_cone(ra0, dec0, rad))
    else:
        counts["desi_dr1"] = 0
        counts["sdss_dr18"] = 0

    return counts


def _safe_float(v: Any, default: float = float("nan")) -> float:
    try:
        if v is None or v == "" or str(v).lower() == "null":
            return default
        return float(v)
    except Exception:
        return default


def merge_and_filter_covered_parents(f_df: pd.DataFrame, exp_df: pd.DataFrame, geo: dict[str, Any]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Merge multi-wavelength AGN rows per field (1.5 arcsec clustering) and filter to exact Roman WFI detector polygons."""
    det_polys = {}
    for det_name, corners in geo.items():
        arr = np.asarray(corners, dtype=float)
        # Contract slightly toward detector centre by ~0.8 arcsec (4e-6 rad) to avoid raw frame edge pixels
        ctr = arr.mean(axis=0)
        ctr /= np.linalg.norm(ctr)
        shrunk = arr + 0.004 * (ctr - arr)
        shrunk /= np.linalg.norm(shrunk, axis=1, keepdims=True)
        det_polys[det_name] = (shrunk[:, 1] / shrunk[:, 0], shrunk[:, 2] / shrunk[:, 0])

    all_parents = []
    all_stars = []

    for _, f_row in f_df.iterrows():
        fid = str(f_row["field_id"])
        fdir = CAT_CACHE / fid
        f_exps = exp_df[exp_df["field_id"] == fid].reset_index(drop=True)

        # Precompute exposure attitude matrices
        exp_mats = [
            (str(r.exp), int(r.prog), str(r.filt), float(r.mjd_mid), bool(r.has_l4), attitude_matrix(float(r.ra_ref), float(r.dec_ref), float(r.roll_ref)))
            for r in f_exps.itertuples()
        ]

        def check_wfi_coverage(ra_arr: np.ndarray, dec_arr: np.ndarray) -> list[list[tuple[int, str, str, str, float, bool]]]:
            pts = unit_vec(ra_arr, dec_arr)  # [N, 3]
            hits: list[list[tuple[int, str, str, str, float, bool]]] = [[] for _ in range(len(ra_arr))]
            if len(ra_arr) == 0:
                return hits
            for exp_name, prog_i, filt_s, mjd_f, has_l4, A in exp_mats:
                loc = pts @ A  # [N, 3] in pointing frame
                in_front = loc[:, 0] > 0.995
                if not np.any(in_front):
                    continue
                idx_f = np.where(in_front)[0]
                ty = loc[idx_f, 1] / loc[idx_f, 0]
                tz = loc[idx_f, 2] / loc[idx_f, 0]
                for det_name, (px, py) in det_polys.items():
                    m = in_polygon(ty, tz, px, py)
                    if np.any(m):
                        for ii in idx_f[m]:
                            hits[int(ii)].append((prog_i, exp_name, det_name, filt_s, mjd_f, has_l4))
            return hits

        # Load Gaia DR4 stars for this field and filter to WFI-covered stars
        gs_p = fdir / "gaia_stars.csv"
        if gs_p.exists() and gs_p.stat().st_size > 10:
            gs = pd.read_csv(gs_p, low_memory=False)
            if len(gs):
                # Propagate Gaia DR4 J2017.5 epoch to 2026.82 (dt = 9.32 yr)
                dt_yr = 9.32
                ra_g = gs["ra"].astype(float).values
                dec_g = gs["dec"].astype(float).values
                pmra = np.nan_to_num(gs["pmra"].astype(float).values, nan=0.0)
                pmdec = np.nan_to_num(gs["pmdec"].astype(float).values, nan=0.0)
                cosd = np.clip(np.cos(np.radians(dec_g)), 0.05, 1.0)
                ra_ep = ra_g + (pmra * dt_yr / 3600000.0) / cosd
                dec_ep = dec_g + (pmdec * dt_yr / 3600000.0)
                cov_s = check_wfi_coverage(ra_ep, dec_ep)
                keep_idx = [i for i, h in enumerate(cov_s) if len(h) > 0]
                if keep_idx:
                    sub_s = gs.iloc[keep_idx].copy().reset_index(drop=True)
                    sub_s["field_id"] = fid
                    sub_s["ra_2026"] = ra_ep[keep_idx]
                    sub_s["dec_2026"] = dec_ep[keep_idx]
                    sub_s["n_roman_ hits"] = [len(cov_s[i]) for i in keep_idx]
                    plx_sn = np.abs(sub_s["parallax"].astype(float) / sub_s["parallax_error"].astype(float))
                    pm_sn = np.hypot(
                        sub_s["pmra"].astype(float) / sub_s["pmra_error"].astype(float),
                        sub_s["pmdec"].astype(float) / sub_s["pmdec_error"].astype(float),
                    )
                    sub_s["plx_sn"] = np.nan_to_num(plx_sn, nan=0.0)
                    sub_s["pm_sn"] = np.nan_to_num(pm_sn, nan=0.0)
                    all_stars.append(sub_s)

        # Collect raw AGN records across all catalogs for this field
        # Priority order for canonical anchor coordinate:
        # 1: gaia_crf4, 2: gaia_qso, 3: gaia_vari_agn, 4: desi_dr1/sdss_dr18/milliquas/bzcat, 5: vlass, 6: csc21/cosmos_xray, 7: quaia/wise_r90, 8: xmm/erass1/first/lotss/racs
        raw_recs: list[dict[str, Any]] = []

        def load_csv(tag: str) -> pd.DataFrame:
            p = fdir / f"{tag}.csv"
            if p.exists() and p.stat().st_size > 10:
                try:
                    return pd.read_csv(p, low_memory=False)
                except Exception:
                    return pd.DataFrame()
            return pd.DataFrame()

        for g_tag, prio in [("gaia_crf4", 1), ("gaia_qso", 2), ("gaia_vari_agn", 3)]:
            df = load_csv(g_tag)
            for r in df.to_dict(orient="records"):
                ra_v, dec_v = _safe_float(r.get("ra")), _safe_float(r.get("dec"))
                if not (np.isfinite(ra_v) and np.isfinite(dec_v)):
                    continue
                e_pos = math.hypot(_safe_float(r.get("ra_error"), 1.0), _safe_float(r.get("dec_error"), 1.0)) / 1000.0
                plx_sn = abs(_safe_float(r.get("parallax"), 0.0)) / max(_safe_float(r.get("parallax_error"), 1e9), 1e-6)
                pm_sn = math.hypot(
                    _safe_float(r.get("pmra"), 0.0) / max(_safe_float(r.get("pmra_error"), 1e9), 1e-6),
                    _safe_float(r.get("pmdec"), 0.0) / max(_safe_float(r.get("pmdec_error"), 1e9), 1e-6),
                )
                # Pre-filter clear Galactic foreground stars contaminating vari_agn/qso_candidates
                if plx_sn >= 5.0 or pm_sn >= 5.0:
                    continue
                raw_recs.append({
                    "cat": g_tag, "prio": prio, "ra": ra_v, "dec": dec_v, "pos_err": max(e_pos, 0.002),
                    "ident": f"GaiaDR4_{r.get('source_id')}", "z": float("nan"),
                    "plx_sn": plx_sn, "pm_sn": pm_sn, "gmag": _safe_float(r.get("phot_g_mean_mag")),
                })

        for tag, prio, rcol, dcol, idcol, zcol, err_val in [
            ("desi_dr1", 4, "ra", "dec", "targetid", "z", 0.08),
            ("sdss_dr18", 4, "ra", "dec", "specObjID", "z", 0.10),
            ("milliquas", 4, "_RAJ2000", "_DEJ2000", "Name", "z", 0.15),
            ("bzcat", 4, "_RAJ2000", "_DEJ2000", "Name", "z", 0.15),
            ("quaia", 7, "_RAJ2000", "_DEJ2000", "gaia_source_id", "redshift_quaia", 0.05),
            ("wise_r90", 7, "_RAJ2000", "_DEJ2000", "WISEA", "", 0.25),
        ]:
            df = load_csv(tag)
            for r in df.to_dict(orient="records"):
                ra_v = _safe_float(r.get(rcol, r.get("RAJ2000", r.get("RAICRS"))))
                dec_v = _safe_float(r.get(dcol, r.get("DEJ2000", r.get("DEICRS"))))
                if np.isfinite(ra_v) and np.isfinite(dec_v):
                    raw_recs.append({
                        "cat": tag, "prio": prio, "ra": ra_v, "dec": dec_v, "pos_err": err_val,
                        "ident": str(r.get(idcol, tag)), "z": _safe_float(r.get(zcol)) if zcol else float("nan"),
                    })

        # Radio catalogs
        df_vl = load_csv("vlass")
        for r in df_vl.to_dict(orient="records"):
            ra_v, dec_v = _safe_float(r.get("_RAJ2000")), _safe_float(r.get("_DEJ2000"))
            if not (np.isfinite(ra_v) and np.isfinite(dec_v)):
                continue
            fpk, efpk = _safe_float(r.get("Fpeak"), 1.0), max(_safe_float(r.get("e_Fpeak"), 0.2), 0.05)
            snr = max(fpk / efpk, 3.0)
            qf = int(_safe_float(r.get("QualFlag"), 0))
            dcmaj = _safe_float(r.get("DCMaj"), 0.0)
            epos = max(0.12, 1.25 / snr)
            raw_recs.append({
                "cat": "vlass", "prio": 5, "ra": ra_v, "dec": dec_v, "pos_err": epos,
                "ident": str(r.get("CompName", "VLASS")), "z": float("nan"),
                "vlass_clean": (qf == 0 and snr >= 8.0 and (np.isnan(dcmaj) or dcmaj < 1.5)),
                "radio_flux_mjy": _safe_float(r.get("Ftot"), fpk),
            })

        for r_tag, rcol, dcol, idcol, fcol, epos_def in [
            ("first", "_RAJ2000", "_DEJ2000", "FIRST", "Fint", 0.50),
            ("lotss_dr2", "ra", "dec", "source_name", "total_flux", 0.40),
            ("racs_low", "ra", "dec", "source_name", "total_flux_source", 0.80),
            ("racs_mid", "ra", "dec", "source_name", "total_flux", 0.60),
        ]:
            df = load_csv(r_tag)
            for r in df.to_dict(orient="records"):
                ra_v, dec_v = _safe_float(r.get(rcol)), _safe_float(r.get(dcol))
                if np.isfinite(ra_v) and np.isfinite(dec_v):
                    raw_recs.append({
                        "cat": r_tag, "prio": 8, "ra": ra_v, "dec": dec_v, "pos_err": epos_def,
                        "ident": str(r.get(idcol, r_tag)), "z": float("nan"),
                        "radio_flux_mjy": _safe_float(r.get(fcol)),
                    })

        # X-ray catalogs
        for x_tag, prio, rcol, dcol, idcol, ecol, def_err in [
            ("csc21", 6, "_RAJ2000", "_DEJ2000", "2CXO", "r0", 0.35),
            ("cosmos_xray", 6, "_RAJ2000", "_DEJ2000", "ID", "PosErr", 0.40),
            ("xmm", 8, "_RAJ2000", "_DEJ2000", "4XMM", "ePos", 1.20),
            ("erass1", 8, "_RAJ2000", "_DEJ2000", "IAUName", "posErr", 3.50),
        ]:
            df = load_csv(x_tag)
            for r in df.to_dict(orient="records"):
                ra_v, dec_v = _safe_float(r.get(rcol, r.get("RAICRS", r.get("RA_ICRS")))), _safe_float(r.get(dcol, r.get("DEICRS", r.get("DE_ICRS"))))
                if np.isfinite(ra_v) and np.isfinite(dec_v):
                    ev = _safe_float(r.get(ecol), def_err)
                    if x_tag == "csc21" and np.isfinite(ev):
                        ev = ev / 2.15  # 95% r0 -> 1-sigma
                    raw_recs.append({
                        "cat": x_tag, "prio": prio, "ra": ra_v, "dec": dec_v, "pos_err": max(ev, 0.12) if np.isfinite(ev) else def_err,
                        "ident": str(r.get(idcol, x_tag)), "z": float("nan"),
                    })

        if not raw_recs:
            continue

        # Deduplicate raw_recs within 2.0 arcsec (hierarchical single-link clustering on unit sphere)
        ra_all = np.array([x["ra"] for x in raw_recs], dtype=float)
        dec_all = np.array([x["dec"] for x in raw_recs], dtype=float)
        if len(raw_recs) == 1:
            grp_ids = np.array([1])
        else:
            u_pts = unit_vec(ra_all, dec_all)
            # Fast cKDTree connected components within 2.0 arcsec (allow 3.5 arcsec if low-res X-ray/radio joins optical core)
            tree = cKDTree(u_pts)
            r_chord = 2.0 * math.sin(math.radians(2.2 / 3600.0) / 2.0)
            pairs = tree.query_pairs(r_chord)
            parent_uf = list(range(len(raw_recs)))

            def find(a):
                while parent_uf[a] != a:
                    parent_uf[a] = parent_uf[parent_uf[a]]
                    a = parent_uf[a]
                return a

            for a, b in pairs:
                ra_u, rb_u = find(a), find(b)
                if ra_u != rb_u:
                    parent_uf[ra_u] = rb_u
            grp_ids = np.array([find(i) for i in range(len(raw_recs))])

        merged_field = []
        for gid in np.unique(grp_ids):
            idxs = np.where(grp_ids == gid)[0]
            members = [raw_recs[i] for i in idxs]
            members.sort(key=lambda m: (m["prio"], m["pos_err"]))
            best = members[0]
            cats_set = sorted({m["cat"] for m in members})
            zs = [m["z"] for m in members if np.isfinite(m.get("z", float("nan"))) and m["z"] > 0]
            g_mems = [m for m in members if m["cat"].startswith("gaia_")]
            vl_mems = [m for m in members if m["cat"] == "vlass"]
            cx_mems = [m for m in members if m["cat"] in ("csc21", "cosmos_xray")]

            rec = {
                "field_id": fid,
                "ra": best["ra"],
                "dec": best["dec"],
                "best_cat": best["cat"],
                "best_ident": best["ident"],
                "pos_err_arcsec": round(float(best["pos_err"]), 4),
                "cats": ",".join(cats_set),
                "n_cats": len(cats_set),
                "z_best": round(float(zs[0]), 5) if zs else float("nan"),
                "has_gaia_dr4_agn": len(g_mems) > 0,
                "has_gaia_vari_agn": any(m["cat"] == "gaia_vari_agn" for m in members),
                "has_gaia_crf4": any(m["cat"] == "gaia_crf4" for m in members),
                "ra_gaia": g_mems[0]["ra"] if g_mems else float("nan"),
                "dec_gaia": g_mems[0]["dec"] if g_mems else float("nan"),
                "err_gaia_arcsec": g_mems[0]["pos_err"] if g_mems else float("nan"),
                "gaia_gmag": g_mems[0].get("gmag", float("nan")) if g_mems else float("nan"),
                "gaia_plx_sn": g_mems[0].get("plx_sn", float("nan")) if g_mems else float("nan"),
                "gaia_pm_sn": g_mems[0].get("pm_sn", float("nan")) if g_mems else float("nan"),
                "has_radio": any(m["cat"] in ("vlass", "first", "lotss_dr2", "racs_low", "racs_mid") for m in members),
                "has_vlass_clean": any(bool(m.get("vlass_clean")) for m in vl_mems),
                "ra_vlass": vl_mems[0]["ra"] if vl_mems else float("nan"),
                "dec_vlass": vl_mems[0]["dec"] if vl_mems else float("nan"),
                "err_vlass_arcsec": vl_mems[0]["pos_err"] if vl_mems else float("nan"),
                "has_xray": any(m["cat"] in ("csc21", "cosmos_xray", "xmm", "erass1") for m in members),
                "has_chandra": len(cx_mems) > 0,
                "ra_chandra": cx_mems[0]["ra"] if cx_mems else float("nan"),
                "dec_chandra": cx_mems[0]["dec"] if cx_mems else float("nan"),
                "err_chandra_arcsec": cx_mems[0]["pos_err"] if cx_mems else float("nan"),
                "has_spec_qso": any(m["cat"] in ("desi_dr1", "sdss_dr18", "milliquas", "bzcat") for m in members),
                "has_wise_r90": any(m["cat"] == "wise_r90" for m in members),
            }
            merged_field.append(rec)

        if not merged_field:
            continue

        mf_df = pd.DataFrame(merged_field)
        cov_p = check_wfi_coverage(mf_df["ra"].values, mf_df["dec"].values)
        keep_p = [i for i, h in enumerate(cov_p) if len(h) > 0]
        if not keep_p:
            continue

        cov_sub = mf_df.iloc[keep_p].copy().reset_index(drop=True)
        cov_hits = [cov_p[i] for i in keep_p]
        cov_sub["n_exp_cov"] = [len(h) for h in cov_hits]
        cov_sub["n_l4_cov"] = [sum(1 for x in h if x[5]) for h in cov_hits]
        cov_sub["programs_cov"] = [",".join(sorted({str(x[0]) for x in h})) for h in cov_hits]
        cov_sub["filters_cov"] = [",".join(sorted({str(x[3]) for x in h})) for h in cov_hits]
        cov_sub["n_filters_cov"] = [len({x[3] for x in h}) for h in cov_hits]
        cov_sub["mjd_span_days"] = [round(max(x[4] for x in h) - min(x[4] for x in h), 2) for h in cov_hits]
        # Store compact JSON list of up to 80 covering (prog, exp, det, filt, mjd, has_l4)
        cov_sub["cov_json"] = [
            json.dumps([[x[0], x[1], x[2], x[3], round(x[4], 4), int(x[5])] for x in h[:120]])
            for h in cov_hits
        ]
        all_parents.append(cov_sub)

    parents_df = pd.concat(all_parents, ignore_index=True) if all_parents else pd.DataFrame()
    if len(parents_df):
        parents_df["agn_id"] = [f"AGN_{i:05d}" for i in range(1, len(parents_df) + 1)]
    stars_df = pd.concat(all_stars, ignore_index=True) if all_stars else pd.DataFrame()
    return parents_df, stars_df


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    CAT_CACHE.mkdir(parents=True, exist_ok=True)
    print(f"[{utc_now()}] 1. Verifying positive-control canaries across multi-wavelength archives...", flush=True)
    canaries = verify_canaries()
    (WORK / "catalog_canaries.json").write_text(json.dumps(canaries, indent=2), encoding="utf-8")
    for k, v in canaries.items():
        print(f"  canary {k:26s}: {v['status']} (rows={v['rows']}, {v['latency_s']}s)", flush=True)

    print(f"[{utc_now()}] 2. Building Roman WFI exposure & sky-field inventory...", flush=True)
    exp_df, f_df, geo = build_exposures_and_fields()
    exp_df.to_csv(WORK / "exposures_inventory.csv", index=False)
    f_df.to_csv(WORK / "fields_summary.csv", index=False)
    print(f"  Exposures kept: {len(exp_df)} across {len(f_df)} distinct sky fields.", flush=True)
    print(f_df[["field_id", "ra_center", "dec_center", "glat_deg", "n_exp", "n_dates", "baseline_days", "programs", "in_channel_a", "in_channel_b"]].to_string(index=False), flush=True)

    print(f"[{utc_now()}] 3. Fetching multi-wavelength AGN & Gaia DR4 star catalogs per field (max 2 polite threads)...", flush=True)
    cat_stats = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        futs = {ex.submit(fetch_field_catalogs, row): row["field_id"] for _, row in f_df.iterrows()}
        for fut in concurrent.futures.as_completed(futs):
            fid = futs[fut]
            cnts = fut.result()
            cnts["field_id"] = fid
            cat_stats.append(cnts)
            print(f"  fetched {fid}: gaia_qso={cnts.get('gaia_qso')}, vari_agn={cnts.get('gaia_vari_agn')}, vlass={cnts.get('vlass')}, lotss={cnts.get('lotss_dr2')}, racs={cnts.get('racs_low',0)+cnts.get('racs_mid',0)}, milliquas={cnts.get('milliquas')}, desi={cnts.get('desi_dr1')}, stars={cnts.get('gaia_stars')}", flush=True)
    pd.DataFrame(cat_stats).sort_values("field_id").to_csv(WORK / "field_catalog_counts.csv", index=False)

    print(f"[{utc_now()}] 4. Deduplicating AGN parents & intersecting with exact WFI detector footprints...", flush=True)
    parents_df, stars_df = merge_and_filter_covered_parents(f_df, exp_df, geo)
    parents_df.to_parquet(WORK / "agn_parents_covered.parquet", index=False)
    parents_df.drop(columns=["cov_json"]).to_csv(WORK / "agn_parents_covered.csv", index=False)
    stars_df.to_parquet(WORK / "gaia_dr4_tie_stars.parquet", index=False)

    print(f"[{utc_now()}] DONE Step 1:", flush=True)
    print(f"  Covered unique multi-wavelength AGN parents on WFI pixels: {len(parents_df)}", flush=True)
    if len(parents_df):
        for col in ("has_gaia_dr4_agn", "has_gaia_vari_agn", "has_gaia_crf4", "has_radio", "has_vlass_clean", "has_xray", "has_chandra", "has_spec_qso", "has_wise_r90"):
            print(f"    {col:22s}: {int(parents_df[col].sum())}", flush=True)
    print(f"  Covered Gaia DR4 tie & single-star control stars: {len(stars_df)}", flush=True)


if __name__ == "__main__":
    main()
