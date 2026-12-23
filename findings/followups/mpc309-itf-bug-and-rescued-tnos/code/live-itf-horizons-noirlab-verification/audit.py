#!/usr/bin/env python3
"""
Independent Live-Archive Audit for Skydex finding:
  mpc309-itf-bug-and-rescued-tnos

Independently verifies LIVE:
  1. Live MPC itf.txt.gz counts, MPC 309 M00* column-overflow bug, filter offsets,
     solar/target altitude recovery, plus T08 (2018-12) and G96 (9U99*) bugs.
  2. Live JPL Horizons API verification of MPC 309 4-filter bright calibrations,
     trapped known TNOs, T08 (+10h), and G96 (-10h + cadence compression).
  3. Live MPC / JPL SBDB / Horizons checks on 2026 DW91 and 2015 BO641 (novelty,
     current official arc/oppositions, live ITF line presence, orbit consistency),
     plus live NOIRLab Astro Data Archive verification of all 10 DECam W84 frames.
"""

from __future__ import annotations

import csv
import gzip
import json
import math
import subprocess
import time
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import requests
from astropy.coordinates import AltAz, EarthLocation, SkyCoord, get_sun
from astropy.time import Time
import astropy.units as u

OUT_DIR = Path(__file__).resolve().parent
ITF_GZ = OUT_DIR / "itf.txt.gz"
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "IndependentMPC309Audit/1.0"})
TIMEOUT = (15, 60)

OFFSETS_309 = {"r": 33, "g": 67, "u": 76, "i": 89}

# Observatory locations (approximate geodetic for night/altitude sanity checks)
LOC_309 = EarthLocation(lat=-24.6272 * u.deg, lon=-70.4040 * u.deg, height=2635 * u.m)
LOC_T08 = EarthLocation(lat=19.5362 * u.deg, lon=-155.5761 * u.deg, height=3413 * u.m)
LOC_G96 = EarthLocation(lat=32.4428 * u.deg, lon=-110.7889 * u.deg, height=2791 * u.m)


def git_read(rel_path: str) -> str:
    res = subprocess.run(
        ["git", "-C", "../skydex", "show", f"origin/main:{rel_path}"],
        check=True,
        capture_output=True,
        text=True,
    )
    return res.stdout


def parse_mpc80_date_to_jd(date_str: str) -> float:
    """Parse 'YYYY MM DD.dddddd' to JD UTC."""
    y = int(date_str[0:4])
    m = int(date_str[5:7])
    d_float = float(date_str[8:])
    d_int = int(math.floor(d_float))
    frac = d_float - d_int
    t = Time(f"{y:04d}-{m:02d}-{d_int:02d}T00:00:00", format="isot", scale="utc")
    return float(t.jd + frac)


def parse_mpc80_ra_dec(line: str) -> Tuple[Optional[float], Optional[float], Optional[int]]:
    """Return (ra_deg, dec_deg, ra_hh) from an 80-char MPC80 line."""
    try:
        hh = int(line[32:34])
        mm = int(line[35:37])
        ss = float(line[38:44])
        sign = -1.0 if line[44] == "-" else 1.0
        dd = int(line[45:47])
        dm = int(line[48:50])
        ds = float(line[51:56])
        ra_deg = (hh + mm / 60.0 + ss / 3600.0) * 15.0
        dec_deg = sign * (dd + dm / 60.0 + ds / 3600.0)
        return ra_deg, dec_deg, hh
    except Exception:
        return None, None, None


def fix_309_line(line: str) -> Optional[Dict[str, Any]]:
    """Apply exact integer subtraction of HALF_EXP_DAYS spillover for MPC 309 M00*."""
    filt = line[70:71].strip()
    if filt not in OFFSETS_309:
        return None
    off = OFFSETS_309[filt]
    raw_field = line[23:34]
    try:
        s_raw = round(float(raw_field) * 1e8)
    except ValueError:
        return None
    s_fix = s_raw - off
    dd_fix = (s_fix // 100) / 1e6
    hh_fix = s_fix % 100
    raw_hh = int(line[32:34])
    # Reconstruct date & RA
    y = int(line[15:19])
    m = int(line[20:22])
    d_int = int(math.floor(dd_fix))
    frac = dd_fix - d_int
    # Handle day underflow if dd_fix < 1.0 (rare boundary)
    if d_int < 1:
        t0 = Time(f"{y:04d}-{m:02d}-01T00:00:00", format="isot", scale="utc")
        jd_fix = float(t0.jd - 1.0 + dd_fix)
    else:
        t0 = Time(f"{y:04d}-{m:02d}-{d_int:02d}T00:00:00", format="isot", scale="utc")
        jd_fix = float(t0.jd + frac)
    mm = int(line[35:37])
    ss = float(line[38:44])
    ra_fix = (hh_fix + mm / 60.0 + ss / 3600.0) * 15.0
    sign = -1.0 if line[44] == "-" else 1.0
    dec_fix = sign * (int(line[45:47]) + int(line[48:50]) / 60.0 + float(line[51:56]) / 3600.0)
    return {
        "trk": line[5:12].strip(),
        "filt": filt,
        "raw_hh": raw_hh,
        "fixed_hh": hh_fix,
        "dd_fix": dd_fix,
        "jd_fix": jd_fix,
        "ra_fix": ra_fix,
        "dec_fix": dec_fix,
        "raw_line": line,
    }


def scan_live_itf() -> Dict[str, Any]:
    """Full streaming scan of live itf.txt.gz."""
    total_lines = 0
    obs_codes = set()

    # MPC 309 counters
    n_309_all = 0
    n_309_m00 = 0
    m00_tiles = set()
    m00_filters = Counter()
    m00_raw_illegal_hh = 0
    m00_raw_i_wrap = 0
    m00_fixed_legal_hh = 0
    m00_years = Counter()
    m00_sample_for_alt = []
    # Keep specific tiles needed for Horizons & TNO checks
    wanted_309_tiles = {
        "M000332", "M001255", "M002613", "M001003", "M000823",
        "M001929", "M001465", "M001503", "M000793", "M001015",
        "M002414", "M002220", "M000462", "M002277", "M000463",
    }
    captured_309_by_tile: Dict[str, List[str]] = defaultdict(list)
    captured_309_20130306: List[str] = []

    # T08 2018-12-06..10 blank-mag 6-dec lines
    t08_bug_lines: List[str] = []
    t08_wanted_trks = {"A10aElV", "A10aElX", "A10azqG", "A10azqB", "A10azqF", "A10azqA"}
    captured_t08: Dict[str, List[str]] = defaultdict(list)

    # G96 9U99* 2009-10-30
    g96_9u99_all: List[str] = []
    g96_9u99_early: List[str] = []
    g96_wanted_trks = {"9U9916A", "9U9916C", "9U9921D", "9U9943A"}
    captured_g96: Dict[str, List[str]] = defaultdict(list)

    with gzip.open(ITF_GZ, "rt", encoding="ascii", errors="replace") as f:
        for raw in f:
            line = raw.rstrip("\r\n")
            if len(line) < 80:
                continue
            total_lines += 1
            code = line[77:80]
            obs_codes.add(code)

            if code == "309":
                n_309_all += 1
                trk = line[5:12].strip()
                if trk.startswith("M00"):
                    n_309_m00 += 1
                    m00_tiles.add(trk)
                    filt = line[70:71].strip()
                    m00_filters[filt] += 1
                    m00_years[line[15:19]] += 1
                    try:
                        hh_raw = int(line[32:34])
                    except ValueError:
                        hh_raw = -1
                    if hh_raw >= 24 or hh_raw < 0:
                        m00_raw_illegal_hh += 1
                    elif filt == "i" and 0 <= hh_raw <= 12:
                        m00_raw_i_wrap += 1
                    fx = fix_309_line(line)
                    if fx is not None and 0 <= fx["fixed_hh"] <= 23:
                        m00_fixed_legal_hh += 1
                        if n_309_m00 % 50 == 1:
                            m00_sample_for_alt.append(fx)
                    if trk in wanted_309_tiles:
                        captured_309_by_tile[trk].append(line)
                    if line[15:25] == "2013 03 06":
                        captured_309_20130306.append(line)

            elif code == "T08":
                trk = line[5:12].strip()
                if trk in t08_wanted_trks:
                    captured_t08[trk].append(line)
                # Check 2018-12-06..10 blank-mag 6-dec
                if line[15:22] == "2018 12":
                    day_str = line[23:32].strip()
                    mag_str = line[65:70].strip()
                    try:
                        day_val = float(day_str)
                    except ValueError:
                        day_val = -1
                    if 6.0 <= day_val < 11.0 and mag_str == "" and len(day_str.split(".")[-1]) == 6:
                        t08_bug_lines.append(line)

            elif code == "G96":
                trk = line[5:12].strip()
                if trk.startswith("9U99") and line[15:25] == "2009 10 30":
                    g96_9u99_all.append(line)
                    try:
                        day_frac = float(line[23:32]) - 30.0
                    except ValueError:
                        day_frac = 1.0
                    if day_frac < 0.15:  # early UTC hours (~00:xx..03:xx, daytime in Arizona!)
                        g96_9u99_early.append(line)
                    if trk in g96_wanted_trks:
                        captured_g96[trk].append(line)

    # Vectorized altitude/solar-altitude check on sampled 309 fixed positions
    if m00_sample_for_alt:
        times = Time([x["jd_fix"] for x in m00_sample_for_alt], format="jd", scale="utc")
        coords = SkyCoord(ra=[x["ra_fix"] for x in m00_sample_for_alt] * u.deg,
                          dec=[x["dec_fix"] for x in m00_sample_for_alt] * u.deg)
        altaz = coords.transform_to(AltAz(obstime=times, location=LOC_309))
        sun_alt = get_sun(times).transform_to(AltAz(obstime=times, location=LOC_309)).alt.deg
        tgt_alt = altaz.alt.deg
        alt_check_309 = {
            "n_sampled": len(m00_sample_for_alt),
            "frac_tgt_alt_gt_15_deg": round(float(np.mean(tgt_alt > 15.0)), 5),
            "min_tgt_alt_deg": round(float(np.min(tgt_alt)), 2),
            "frac_sun_alt_lt_minus12_deg": round(float(np.mean(sun_alt < -12.0)), 5),
            "max_sun_alt_deg": round(float(np.max(sun_alt)), 2),
        }
    else:
        alt_check_309 = {}

    # Solar altitude check for T08 bug lines (raw vs +10h)
    t08_check = {}
    if t08_bug_lines:
        jds_raw = np.array([parse_mpc80_date_to_jd(l[15:32]) for l in t08_bug_lines])
        t_raw = Time(jds_raw, format="jd", scale="utc")
        t_fix = Time(jds_raw + 10.0 / 24.0, format="jd", scale="utc")
        sun_raw = get_sun(t_raw).transform_to(AltAz(obstime=t_raw, location=LOC_T08)).alt.deg
        sun_fix = get_sun(t_fix).transform_to(AltAz(obstime=t_fix, location=LOC_T08)).alt.deg
        t08_trks = set(l[5:12].strip() for l in t08_bug_lines)
        t08_check = {
            "n_obs": len(t08_bug_lines),
            "n_tracklets": len(t08_trks),
            "raw_n_night_sun_lt_0": int(np.sum(sun_raw < 0.0)),
            "raw_sun_alt_range_deg": [round(float(np.min(sun_raw)), 2), round(float(np.max(sun_raw)), 2)],
            "plus10h_n_night_sun_lt_0": int(np.sum(sun_fix < 0.0)),
            "plus10h_sun_alt_range_deg": [round(float(np.min(sun_fix)), 2), round(float(np.max(sun_fix)), 2)],
        }

    # G96 9U99* early lines check
    g96_check = {
        "n_all_9U99_20091030": len(g96_9u99_all),
        "n_early_9U99_20091030": len(g96_9u99_early),
        "n_early_tracklets": len(set(l[5:12].strip() for l in g96_9u99_early)),
    }
    if g96_9u99_early:
        jds_g = np.array([parse_mpc80_date_to_jd(l[15:32]) for l in g96_9u99_early])
        t_g = Time(jds_g, format="jd", scale="utc")
        sun_g = get_sun(t_g).transform_to(AltAz(obstime=t_g, location=LOC_G96)).alt.deg
        g96_check["raw_sun_alt_range_deg"] = [round(float(np.min(sun_g)), 2), round(float(np.max(sun_g)), 2)]

    return {
        "itf_summary": {
            "total_lines": total_lines,
            "n_obs_codes": len(obs_codes),
            "mpc309_all_lines": n_309_all,
            "mpc309_m00_lines": n_309_m00,
            "mpc309_m00_unique_tiles": len(m00_tiles),
            "mpc309_m00_filters": dict(m00_filters),
            "mpc309_m00_years": dict(sorted(m00_years.items())),
            "mpc309_m00_raw_illegal_hh": m00_raw_illegal_hh,
            "mpc309_m00_raw_i_silent_wrap": m00_raw_i_wrap,
            "mpc309_m00_fixed_legal_hh": m00_fixed_legal_hh,
            "mpc309_is_still_unpatched_live": (m00_raw_illegal_hh > 90000),
            "mpc309_alt_check_sampled": alt_check_309,
        },
        "t08_summary": t08_check,
        "g96_summary": g96_check,
        "captured_309_by_tile": captured_309_by_tile,
        "captured_309_20130306": captured_309_20130306,
        "captured_t08": captured_t08,
        "captured_g96": captured_g96,
    }


def horizons_radec_batch(desig: str, obs_code: str, jds: List[float]) -> List[Tuple[float, float]]:
    """Query JPL Horizons API for astrometric J2000 RA/Dec (deg) at list of UTC JDs."""
    # Horizons TLIST expects UTC JD strings
    tlist = ",".join(f"'{jd:.8f}'" for jd in jds)
    params = {
        "format": "json",
        "COMMAND": f"'{desig}'",
        "OBJ_DATA": "'NO'",
        "MAKE_EPHEM": "'YES'",
        "EPHEM_TYPE": "'OBSERVER'",
        "CENTER": f"'{obs_code}@399'",
        "TLIST": tlist,
        "TLIST_TYPE": "'JD'",
        "QUANTITIES": "'1'",
        "ANG_FORMAT": "'DEG'",
        "EXTRA_PREC": "'YES'",
    }
    r = SESSION.get("https://ssd.jpl.nasa.gov/api/horizons.api", params=params, timeout=TIMEOUT)
    r.raise_for_status()
    js = r.json()
    txt = js.get("result", "")
    if "$$SOE" not in txt or "$$EOE" not in txt:
        raise RuntimeError(f"Horizons no SOE/EOE for {desig}: {txt[:400]}")
    block = txt.split("$$SOE", 1)[1].split("$$EOE", 1)[0].strip()
    out = []
    for line in block.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        # Format: YYYY-Mon-DD HH:MM:SS.fff [flags] RA DEC
        ra = float(parts[-2])
        dec = float(parts[-1])
        out.append((ra, dec))
    return out


def ang_sep_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> Tuple[float, float, float]:
    """Return (dra_cosd_as, ddec_as, total_sep_as)."""
    dra = ((ra1 - ra2 + 180.0) % 360.0 - 180.0) * math.cos(math.radians(dec2)) * 3600.0
    ddec = (dec1 - dec2) * 3600.0
    return dra, ddec, math.hypot(dra, ddec)


def verify_horizons_spotchecks(scan: Dict[str, Any]) -> Dict[str, Any]:
    """Spot-check MPC 309 (4 filters + trapped TNOs), T08 (+10h), and G96 (-10h + cadence) on live Horizons."""
    out: Dict[str, Any] = {"mpc309_bright_4filter": [], "mpc309_trapped_tnos": [], "t08_spotchecks": [], "g96_spotchecks": []}

    # 1. MPC 309 bright 4-filter calibrations (all 5 from table1!)
    bright_tests = [
        ("M000332", "u", "695;", "(695) Bella", 0.109),
        ("M001255", "g", "1729;", "(1729) Beryl", 0.121),
        ("M002613", "g", "2904;", "(2904) Millman", 0.159),
        ("M001003", "r", "917;", "(917) Lyka", 0.238),
        ("M000823", "i", "510;", "(510) Mabella", 0.148),
    ]
    for tile, filt, cmd, name, claimed_as in bright_tests:
        lines = [l for l in scan["captured_309_by_tile"].get(tile, []) if l[70:71].strip() == filt]
        fixed_all = [fix_309_line(l) for l in lines]
        fixed_all = [x for x in fixed_all if x is not None]
        # Query Horizons at the unique JDs in this tile (usually 1-5 timestamps per tile)
        unique_jds = sorted(set(round(x["jd_fix"], 8) for x in fixed_all))[:20]
        if not unique_jds:
            out["mpc309_bright_4filter"].append({"tile": tile, "object": name, "error": "tile not found in live ITF"})
            continue
        try:
            ephs = horizons_radec_batch(cmd, "309", unique_jds)
            jd_to_eph = dict(zip(unique_jds, ephs))
            best = None
            for x in fixed_all:
                jd_k = round(x["jd_fix"], 8)
                if jd_k not in jd_to_eph:
                    continue
                hra, hdec = jd_to_eph[jd_k]
                dra, ddec, sep = ang_sep_arcsec(x["ra_fix"], x["dec_fix"], hra, hdec)
                if best is None or sep < best["sep_arcsec"]:
                    best = {
                        "tile": tile, "filter": filt, "object": name,
                        "raw_hh": x["raw_hh"], "fixed_hh": x["fixed_hh"],
                        "jd_fix": x["jd_fix"],
                        "dra_cosd_as": round(dra, 3), "ddec_as": round(ddec, 3),
                        "sep_arcsec": round(sep, 3),
                        "claimed_arcsec": claimed_as,
                        "raw_line": x["raw_line"],
                    }
            out["mpc309_bright_4filter"].append(best or {"tile": tile, "object": name, "error": "no match"})
        except Exception as e:
            out["mpc309_bright_4filter"].append({"tile": tile, "object": name, "error": str(e)})

    # 2. MPC 309 trapped known multi-opp TNOs (spot-check 4 incl. both tracklets of SDO 652920)
    tno_tests = [
        ("M001929", "533209;", "(533209) 2014 DR143", 5, 0.040),
        ("M001503", "523689;", "(523689) 2014 DL143", 5, 0.041),
        ("M002220", "652920;", "(652920) 2014 GR53", 5, 0.041),
        ("M002277", "652920;", "(652920) 2014 GR53", 4, 0.189),
    ]
    for tile, cmd, name, exp_n, claimed_rms in tno_tests:
        lines = [l for l in scan["captured_309_by_tile"].get(tile, []) if l[70:71].strip() == "r"]
        fixed_all = [x for x in (fix_309_line(l) for l in lines) if x is not None]
        unique_jds = sorted(set(round(x["jd_fix"], 8) for x in fixed_all))
        try:
            ephs = horizons_radec_batch(cmd, "309", unique_jds)
            jd_to_eph = dict(zip(unique_jds, ephs))
            matched = []
            for x in fixed_all:
                hra, hdec = jd_to_eph[round(x["jd_fix"], 8)]
                dra, ddec, sep = ang_sep_arcsec(x["ra_fix"], x["dec_fix"], hra, hdec)
                if sep < 5.0:
                    matched.append((dra, ddec, sep, x["jd_fix"]))
            if matched:
                dras = np.array([m[0] for m in matched])
                ddecs = np.array([m[1] for m in matched])
                rms_1d = float(np.sqrt(np.mean(np.concatenate([dras ** 2, ddecs ** 2]))))
                out["mpc309_trapped_tnos"].append({
                    "tile": tile, "object": name,
                    "n_matched": len(matched), "claimed_n": exp_n,
                    "rms_1d_arcsec": round(rms_1d, 4),
                    "max_sep_arcsec": round(float(max(m[2] for m in matched)), 4),
                    "claimed_rms_arcsec": claimed_rms,
                })
            else:
                out["mpc309_trapped_tnos"].append({"tile": tile, "object": name, "n_matched": 0})
        except Exception as e:
            out["mpc309_trapped_tnos"].append({"tile": tile, "object": name, "error": str(e)})

    # 3. T08 (+10.000 hr HST->UTC) spot-checks (4 numbered asteroids from table2)
    t08_tests = [
        ("A10aElV", "1963;", "(1963) Bezovec", 0.201, 348.0),
        ("A10aElX", "70453;", "(70453) 1999 TS19", 0.251, 483.9),
        ("A10azqG", "524033;", "(524033) 2000 AN145", 0.588, 184.7),
        ("A10azqB", "659282;", "(659282) 2018 XT14", 0.525, 433.2),
    ]
    for trk, cmd, name, cl_fix, cl_raw in t08_tests:
        lines = scan["captured_t08"].get(trk, [])
        if not lines:
            out["t08_spotchecks"].append({"trk": trk, "object": name, "error": "not found in live ITF"})
            continue
        obs = []
        for l in lines:
            ra, dec, _ = parse_mpc80_ra_dec(l)
            jd = parse_mpc80_date_to_jd(l[15:32])
            if ra is not None:
                obs.append((jd, ra, dec))
        jds_raw = [o[0] for o in obs]
        jds_fix = [o[0] + 10.0 / 24.0 for o in obs]
        try:
            eph_raw = horizons_radec_batch(cmd, "T08", jds_raw)
            eph_fix = horizons_radec_batch(cmd, "T08", jds_fix)
            seps_raw = [ang_sep_arcsec(o[1], o[2], e[0], e[1])[2] for o, e in zip(obs, eph_raw)]
            seps_fix = [ang_sep_arcsec(o[1], o[2], e[0], e[1])[2] for o, e in zip(obs, eph_fix)]
            rms_fix_2d = float(np.sqrt(np.mean(np.array(seps_fix) ** 2)))
            rms_fix_1d = rms_fix_2d / math.sqrt(2.0)
            out["t08_spotchecks"].append({
                "trk": trk, "object": name, "n_obs": len(obs),
                "raw_mean_sep_arcsec": round(float(np.mean(seps_raw)), 2),
                "claimed_raw_arcsec": cl_raw,
                "plus10h_rms_2d_arcsec": round(rms_fix_2d, 3),
                "plus10h_rms_1d_arcsec": round(rms_fix_1d, 3),
                "claimed_plus10h_arcsec": cl_fix,
            })
        except Exception as e:
            out["t08_spotchecks"].append({"trk": trk, "object": name, "error": str(e)})

    # 4. G96 9U99* compound bug (-10h + cadence compression) spot-checks (all 4 from table2!)
    g96_tests = [
        ("9U9916A", "93232;", "(93232) 2000 SE147", 0.472, 163.4, 51.6, 108.8),
        ("9U9916C", "425295;", "(425295) 2009 WN251", 0.153, 139.8, 44.4, 107.6),
        ("9U9921D", "46389;", "(46389) 2001 YJ45", 0.147, 160.7, 50.9, 102.4),
        ("9U9943A", "56697;", "(56697) 2000 LO27", 0.630, 129.1, 41.9, 133.7),
    ]
    for trk, cmd, name, cl_10, cl_raw, cl_7, cl_comp in g96_tests:
        lines = scan["captured_g96"].get(trk, [])
        if len(lines) < 2:
            out["g96_spotchecks"].append({"trk": trk, "object": name, "error": f"only {len(lines)} lines in live ITF"})
            continue
        obs = sorted([(parse_mpc80_date_to_jd(l[15:32]), *parse_mpc80_ra_dec(l)[:2]) for l in lines])
        jd0, ra0, dec0 = obs[0]
        jd1, ra1, dec1 = obs[1]
        raw_dt_sec = (jd1 - jd0) * 86400.0
        try:
            # Test first observation at raw, +7h, +10h, and estimate true dt via motion rate at +10h
            t_test = [jd0, jd0 + 7.0 / 24.0, jd0 + 10.0 / 24.0, jd0 + 10.0 / 24.0 + 600.0 / 86400.0]
            ephs = horizons_radec_batch(cmd, "G96", t_test)
            sep_raw = ang_sep_arcsec(ra0, dec0, ephs[0][0], ephs[0][1])[2]
            sep_7h = ang_sep_arcsec(ra0, dec0, ephs[1][0], ephs[1][1])[2]
            sep_10h = ang_sep_arcsec(ra0, dec0, ephs[2][0], ephs[2][1])[2]
            # Motion vector over 600 s at +10h -> infer true dt between obs0 and obs1
            dra_600, ddec_600, sep_600 = ang_sep_arcsec(ephs[3][0], ephs[3][1], ephs[2][0], ephs[2][1])
            dra_obs, ddec_obs, sep_obs = ang_sep_arcsec(ra1, dec1, ra0, dec0)
            # Project observed displacement onto motion vector
            true_dt_sec = 600.0 * ((dra_obs * dra_600 + ddec_obs * ddec_600) / (dra_600 ** 2 + ddec_600 ** 2))
            comp_factor = true_dt_sec / raw_dt_sec if raw_dt_sec > 0 else float("nan")
            # Cross-track residual at inferred true_dt
            eph_obs1_true = horizons_radec_batch(cmd, "G96", [jd0 + 10.0 / 24.0 + true_dt_sec / 86400.0])[0]
            sep_obs1_true = ang_sep_arcsec(ra1, dec1, eph_obs1_true[0], eph_obs1_true[1])[2]
            out["g96_spotchecks"].append({
                "trk": trk, "object": name, "n_obs": len(obs),
                "obs0_sep_raw_arcsec": round(sep_raw, 2), "claimed_raw": cl_raw,
                "obs0_sep_plus7h_arcsec": round(sep_7h, 2), "claimed_7h": cl_7,
                "obs0_sep_plus10h_arcsec": round(sep_10h, 3), "claimed_10h": cl_10,
                "raw_dt_sec": round(raw_dt_sec, 2),
                "inferred_true_dt_sec": round(true_dt_sec, 1),
                "cadence_compression_factor": round(comp_factor, 1),
                "claimed_compression_factor": cl_comp,
                "obs1_sep_at_inferred_dt_arcsec": round(sep_obs1_true, 3),
            })
        except Exception as e:
            out["g96_spotchecks"].append({"trk": trk, "object": name, "error": str(e)})

    return out


def verify_rescued_tnos_and_noirlab(scan: Dict[str, Any]) -> Dict[str, Any]:
    """Verify 2026 DW91 and 2015 BO641 against live ITF, JPL SBDB, MPC, and NOIRLab Astro Data Archive."""
    out: Dict[str, Any] = {}

    # 1. Verify exact 309 lines in live ITF match astrometry_2tnos_mpc80.txt
    astrom_txt = git_read("findings/code/mpc309-itf-bug-and-rescued-tnos/astrometry_2tnos_mpc80.txt")
    astrom_lines = [l.rstrip("\r\n") for l in astrom_txt.splitlines() if l.strip()]
    claimed_309_dw91 = [l for l in astrom_lines if l[5:12] == "K26D91W" and l[77:80] == "309"]
    claimed_309_bo641 = [l for l in astrom_lines if l[5:12] == "_FB008g" and l[77:80] == "309"]

    # Match DW91 in M000463
    m000463_fixed = [fix_309_line(l) for l in scan["captured_309_by_tile"].get("M000463", [])]
    m000463_fixed = [x for x in m000463_fixed if x is not None]
    dw91_itf_matches = []
    for cl in claimed_309_dw91:
        ra_c, dec_c, _ = parse_mpc80_ra_dec(cl)
        jd_c = parse_mpc80_date_to_jd(cl[15:32])
        hits = [x for x in m000463_fixed if abs(x["jd_fix"] - jd_c) < 1e-5 and ang_sep_arcsec(x["ra_fix"], x["dec_fix"], ra_c, dec_c)[2] < 0.05]
        dw91_itf_matches.append({"claimed": cl, "found_in_live_itf": len(hits) > 0, "raw_itf_line": hits[0]["raw_line"] if hits else None})

    # Match BO641 in 2013-03-06
    d20130306_fixed = [fix_309_line(l) for l in scan["captured_309_20130306"]]
    d20130306_fixed = [x for x in d20130306_fixed if x is not None]
    bo641_itf_matches = []
    for cl in claimed_309_bo641:
        ra_c, dec_c, _ = parse_mpc80_ra_dec(cl)
        jd_c = parse_mpc80_date_to_jd(cl[15:32])
        hits = [x for x in d20130306_fixed if abs(x["jd_fix"] - jd_c) < 1e-5 and ang_sep_arcsec(x["ra_fix"], x["dec_fix"], ra_c, dec_c)[2] < 0.05]
        bo641_itf_matches.append({"claimed": cl, "found_in_live_itf": len(hits) > 0, "raw_itf_line": hits[0]["raw_line"] if hits else None})

    out["itf_line_verification"] = {
        "2026_DW91_matched": sum(1 for m in dw91_itf_matches if m["found_in_live_itf"]),
        "2026_DW91_total": len(dw91_itf_matches),
        "2026_DW91_details": dw91_itf_matches,
        "2015_BO641_matched": sum(1 for m in bo641_itf_matches if m["found_in_live_itf"]),
        "2015_BO641_total": len(bo641_itf_matches),
        "2015_BO641_details": bo641_itf_matches,
    }

    # 2. Query live JPL SBDB and MPC API for 2026 DW91 and 2015 BO641
    out["jpl_sbdb"] = {}
    out["mpc_get_obs"] = {}
    out["horizons_orbit_consistency"] = {}
    for desig, packed in [("2026 DW91", "K26D91W"), ("2015 BO641", "_FB008g")]:
        # JPL SBDB
        try:
            r = SESSION.get("https://ssd-api.jpl.nasa.gov/sbdb.api", params={"sstr": desig, "full-prec": "true"}, timeout=TIMEOUT)
            js = r.json()
            if "orbit" in js:
                orb = js["orbit"]
                els = {e["name"]: e["value"] for e in orb.get("elements", [])}
                out["jpl_sbdb"][desig] = {
                    "fullname": js.get("object", {}).get("fullname"),
                    "first_obs": orb.get("first_obs"),
                    "last_obs": orb.get("last_obs"),
                    "data_arc_days": orb.get("data_arc"),
                    "n_obs_used": orb.get("n_obs_used"),
                    "rms": orb.get("rms"),
                    "condition_code": orb.get("condition_code"),
                    "epoch": orb.get("epoch"),
                    "a": els.get("a"), "e": els.get("e"), "i": els.get("i"),
                    "om": els.get("om"), "w": els.get("w"), "ma": els.get("ma"),
                }
            else:
                out["jpl_sbdb"][desig] = js
        except Exception as e:
            out["jpl_sbdb"][desig] = {"error": str(e)}

        # MPC get-obs API
        try:
            r = SESSION.get(
                "https://data.minorplanetcenter.net/api/get-obs",
                json={"desigs": [desig], "output_format": ["OBS80"]},
                timeout=TIMEOUT,
            )
            if r.status_code == 200:
                js = r.json()
                obs80_str = js[0].get("OBS80", "") if isinstance(js, list) and js else ""
                olines = [l for l in obs80_str.splitlines() if len(l) >= 80]
                stns = Counter(l[77:80] for l in olines)
                years = sorted(set(l[15:19] for l in olines))
                out["mpc_get_obs"][desig] = {
                    "n_obs_mpc": len(olines),
                    "stations": dict(stns),
                    "years": years,
                    "first_date": olines[0][15:32].strip() if olines else None,
                    "last_date": olines[-1][15:32].strip() if olines else None,
                }
            else:
                out["mpc_get_obs"][desig] = {"status_code": r.status_code, "text": r.text[:300]}
        except Exception as e:
            out["mpc_get_obs"][desig] = {"error": str(e)}

        # Check live JPL Horizons ephemeris against claimed 309 + W84 astrometry!
        cl_lines = [l for l in astrom_lines if l[5:12] == packed]
        try:
            resids = []
            for stn in ("309", "W84"):
                sub = [l for l in cl_lines if l[77:80] == stn]
                if not sub:
                    continue
                jds = [parse_mpc80_date_to_jd(l[15:32]) for l in sub]
                ephs = horizons_radec_batch(f"DES={desig};", stn, jds)
                for l, (hra, hdec) in zip(sub, ephs):
                    ra, dec, _ = parse_mpc80_ra_dec(l)
                    dra, ddec, sep = ang_sep_arcsec(ra, dec, hra, hdec)
                    resids.append({
                        "date": l[15:32].strip(), "stn": stn,
                        "dra_cosd_as": round(dra, 3), "ddec_as": round(ddec, 3), "sep_as": round(sep, 3),
                    })
            out["horizons_orbit_consistency"][desig] = resids
        except Exception as e:
            out["horizons_orbit_consistency"][desig] = {"error": str(e)}

    # 3. Verify ALL 10 claimed DECam W84 precovery frames against live NOIRLab Astro Data Archive API
    ades_txt = git_read("findings/code/mpc309-itf-bug-and-rescued-tnos/astrometry_w84_ades2022.psv")
    ades_rows = []
    for line in ades_txt.splitlines():
        if line.startswith("#") or line.startswith("!") or line.startswith("provID|") or not line.strip():
            continue
        parts = line.split("|")
        ades_rows.append({
            "provID": parts[0],
            "obsTime": parts[3],
            "ra": float(parts[4]),
            "dec": float(parts[5]),
            "band": parts[9],
            "remarks": parts[11],
        })

    noirlab_checks = []
    for row in ades_rows:
        t_obs = Time(row["obsTime"], format="isot", scale="utc")
        # Exposure start time should be within ~10 minutes before obsTime (midpoint)
        t_lo = (t_obs - 10 * u.min).isot[:19]
        t_hi = (t_obs + 5 * u.min).isot[:19]
        payload = {
            "outfields": [
                "archive_filename", "dateobs_center", "dateobs_min", "exposure",
                "ifilter", "proposal", "proc_type", "prod_type", "ra_center", "dec_center", "instrument",
            ],
            "search": [
                ["instrument", "decam"],
                ["proc_type", "instcal"],
                ["prod_type", "image"],
                ["dateobs_center", t_lo, t_hi],
            ],
        }
        try:
            r = SESSION.post(
                "https://astroarchive.noirlab.edu/api/adv_search/find/?limit=20",
                json=payload,
                timeout=TIMEOUT,
            )
            r.raise_for_status()
            js = r.json()
            rows_found = js[1:] if len(js) > 1 else []
            # Find closest in time & pointing within DECam FoV (~1.2 deg radius)
            best_frame = None
            best_dt = 1e9
            for fr in rows_found:
                try:
                    t_c = Time(fr["dateobs_center"], scale="utc")
                    dt_s = abs((t_c - t_obs).sec)
                    # Check angular distance from DECam center
                    ra_c = float(fr["ra_center"])
                    dec_c = float(fr["dec_center"])
                    sep_deg = SkyCoord(row["ra"] * u.deg, row["dec"] * u.deg).separation(
                        SkyCoord(ra_c * u.deg, dec_c * u.deg)
                    ).deg
                    if sep_deg < 1.3 and dt_s < best_dt:
                        best_dt = dt_s
                        best_frame = {
                            "archive_filename": fr.get("archive_filename"),
                            "dateobs_center": fr.get("dateobs_center"),
                            "dt_sec": round(dt_s, 2),
                            "exposure_s": fr.get("exposure"),
                            "ifilter": fr.get("ifilter"),
                            "proposal": fr.get("proposal"),
                            "fov_offset_deg": round(sep_deg, 4),
                        }
                except Exception:
                    continue
            noirlab_checks.append({
                "provID": row["provID"],
                "obsTime": row["obsTime"],
                "claimed_band": row["band"],
                "claimed_remarks": row["remarks"],
                "matched_noirlab_frame": best_frame,
                "n_candidates_in_window": len(rows_found),
            })
        except Exception as e:
            noirlab_checks.append({
                "provID": row["provID"],
                "obsTime": row["obsTime"],
                "error": str(e),
            })
    out["noirlab_decam_verification"] = noirlab_checks

    return out


def main() -> None:
    t0 = time.time()
    print("[1/3] Scanning live itf.txt.gz (all lines, MPC 309, T08, G96)...")
    scan = scan_live_itf()
    print(f"  Total ITF lines: {scan['itf_summary']['total_lines']:,} | 309 M00*: {scan['itf_summary']['mpc309_m00_lines']:,} | illegal HH: {scan['itf_summary']['mpc309_m00_raw_illegal_hh']:,}")

    print("[2/3] Querying live JPL Horizons API for MPC 309, T08, and G96 spot-checks...")
    horizons = verify_horizons_spotchecks(scan)

    print("[3/3] Verifying 2026 DW91 & 2015 BO641 (live ITF, JPL SBDB, MPC, Horizons, NOIRLab DECam)...")
    tnos = verify_rescued_tnos_and_noirlab(scan)

    results = {
        "audit_utc": datetime.now(timezone.utc).isoformat(),
        "itf_summary": scan["itf_summary"],
        "t08_summary": scan["t08_summary"],
        "g96_summary": scan["g96_summary"],
        "horizons_spotchecks": horizons,
        "tnos_and_noirlab": tnos,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    out_json = OUT_DIR / "results.json"
    out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Done in {results['elapsed_sec']}s -> {out_json}")


if __name__ == "__main__":
    main()
