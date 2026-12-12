#!/usr/bin/env python3
"""Rebuild the quoted numbers of the Roman LMC variable-star entries from the public Roman L4 catalogues alone.

Usage:
  python3 roman_lmc_reproduce.py catalog.csv                      all stars of the table, full rebuild
  python3 roman_lmc_reproduce.py catalog.csv --only NAME[,NAME]   only these stars (column `name` or `jname`)
  python3 roman_lmc_reproduce.py catalog.csv --max-exposures 120  quick check on a subset of the program 1018 exposures
  --cache DIR keeps each detector's matched magnitudes, so a second run skips the download; --out FILE writes the
  rebuilt light curves. Needs numpy, scipy, astropy and pyarrow, for example:
  uv run --no-project --with numpy --with scipy --with astropy --with pyarrow python roman_lmc_reproduce.py catalog.csv

Input table: columns name, jname, ra, dec (ICRS degrees) and period_h (may be empty). Quoted values are read from
f146, n_points, amp, holdout_p, n_1006, amp_1006, period_1006_h, period_1006_diff_pct, period_1006_p and
period_1006_field_agree when present. If `lightcurve_<jname>.csv` lies next to the table, the rebuilt points are
compared with it.

Data: anonymous reads of s3://stpubdata/roman/public/1018/L4/ and .../1006/L4/ (per-exposure F146 source catalogues,
`*_wfiNN_f146_cat.parquet`). The files store their columns uncompressed, so only the columns used are fetched.
  program 1018: 860 to 865 exposures per detector, 3.7 MB each for the seven columns used: 3.2 GB and 6 to 11 minutes
                per detector, measured at about 8 MB/s with 16 threads (38 to 44 GB if the files are downloaded
                whole). The whole detector is needed: every exposure's zero point comes from its quiet stars.
  program 1006: the footers of all 1,674 catalogues (0.1 GB, about 2.5 minutes), then about 100 catalogues per star
                (0.35 GB and 1 to 2 minutes per star, tests included).
  The three-star entry (detectors 2 and 4) took 28 minutes and 7.1 GB. Memory about 2 GB; a cached detector is a
  240 to 320 MB file. With --max-exposures 60 the magnitudes shift by up to 0.0005 and block 1 is too thin for step 4.

What it does, following the search that found the stars:
  1. Program 1018 light curve. The star's detector is found from one exposure. Every exposure of that detector is
     matched within 0.15 arcsec to a reference exposure (the middle one of the second observing block; for detector 1,
     which an earlier search covered, the middle one of all on the LMC field), after removing the exposure's median
     position offset measured on bright stars. Detections need psf_flags = 0, warning_flags = 0 and (image_flags & 3) = 0;
     magnitude = 31.40 - 2.5 log10(psf_flux). Stars detected in at least 60% of the exposures of each block are
     kept. Each exposure's zero point is the median offset of the quiet stars (17.5 < F146 < 20.5, nearest
     neighbour beyond 0.65 arcsec, scatter below 0.03 mag) from their own medians. Times are exposure start times
     (MJD, UTC). Catalogue files added to the bucket on 2026-12-11, after the search ran, are left out (LATE_FILES).
  2. Period: best peak of a two-harmonic Lomb-Scargle periodogram, 6,000 frequencies within 40% of the listed period.
  3. Amplitude: 98th minus 2nd percentile of the magnitudes.
  4. Holdout p value: the search selected stars on the second block only. On the first block (MJD < 61365) the
     von Neumann ratio of the light curve is compared with 1,000 reorderings of chunks of up to 10 consecutive
     exposures; p = (k + 1) / 1001, with k the number of reorderings at least as smooth.
  5. Program 1006 (other dates): all detections within 60 arcsec, matched within 0.15 arcsec, zero points in two passes
     from stars with 16.5 < F146 < 19.5; times are mid-exposure. Period test: two-harmonic Lomb-Scargle, 1,000
     frequencies within 40% of the listed period, against 1,000 time shuffles, and a 95% interval from 300 bootstrap
     resamples; the same test on 20 field stars of similar brightness. Skipped when the period is longer than half
     the star's program 1006 time span or inside 0.66-0.82 h.
Random draws (reorderings, shuffles, bootstraps, the choice of field stars) use fixed seeds of this script, not the
seeds of the original runs: p values of 0.001 mean "none of 1,000", the field stars are a different draw of 20.
"""
import argparse, csv, os, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pyarrow.fs as pafs
import pyarrow.parquet as pq
from astropy.time import Time
from astropy.timeseries import LombScargle
from scipy.spatial import cKDTree

BUCKET = "stpubdata"
SPLIT = 61365.0  # MJD between the two observing blocks of program 1018
COLS = ["ra_psf", "dec_psf", "psf_flux", "aper02_flux", "psf_flags", "warning_flags", "image_flags"]
REF_COLS = COLS + ["x_psf", "y_psf", "nn_distance", "is_extended"]
COLS_1006 = ["ra_psf", "dec_psf", "psf_flux", "nn_distance", "psf_flags", "warning_flags", "image_flags"]
# Detector 1 was searched by an earlier run with slightly different settings; both are reproduced as they ran.
# One 25 s exposure of program 1018 (r0101801004001001001) points at another field: the earlier run left it out of
# its exposure list (field_only), the later run kept it in the list, where it matches no star.
CHAINS = {"r6_1018": dict(b2_ge=True, ref="mid_block2", cos_dec=None, ens_keep=0.60, frame_min=50, field_only=False),
          "r4_1018": dict(b2_ge=False, ref="middle", cos_dec=-69.5, ens_keep=0.70, frame_min=None, field_only=True)}
# Program 1018 catalogues dated 2026-12-11 in the bucket (all others: 2026-12-09). The search ran without them.
LATE_FILES = {"r0101802001001001194_0001": "01 02 03 08 10 12 14 15", "r0101802001001001195_0001": "03 05 08 10 11 12 17",
              "r0101802001001003096_0001": "01 03 07 12 13 14 17 18", "r0101802001001003097_0001": "02 15 17",
              "r0101802001001003100_0001": "01 05 08", "r0101802001001003106_0001": "01 09 10 12 13 15",
              "r0101802001001003126_0001": "06 17", "r0101802001001003127_0001": "05 08 16", "r0101802001001003129_0001": "05"}
BYTES = {"n": 0}  # bytes of catalogue data requested, for the summary line
T0 = time.time()


def log(text):
    print(f"[{time.time() - T0:5.0f} s] {text}", flush=True)


def list_catalogues(program):
    """Keys of the per-exposure F146 catalogues of one program: {detector: [(exposure id, key), ...]}."""
    ns, out = "{http://s3.amazonaws.com/doc/2006-03-01/}", {}
    for digit in "0123456789":
        token = None
        while True:
            query = {"list-type": "2", "prefix": f"roman/public/{program}/L4/r0{program}{digit}"}
            if token:
                query["continuation-token"] = token
            url = f"https://{BUCKET}.s3.amazonaws.com/?" + urllib.parse.urlencode(query)
            root = ET.fromstring(retry(lambda: urllib.request.urlopen(url, timeout=120).read()))
            for item in root.iter(ns + "Contents"):
                key = item.find(ns + "Key").text
                part = key.rsplit("/", 1)[1].split("_")
                if key.endswith("_f146_cat.parquet") and len(part) == 5 and part[2].startswith("wfi"):
                    exposure = part[0] + "_" + part[1]
                    if part[2][3:] not in LATE_FILES.get(exposure, "").split():
                        out.setdefault(part[2], []).append((exposure, key))
            token = root.findtext(ns + "NextContinuationToken")
            if not token:
                break
    return out


def retry(call):
    """Network reads fail now and then; try four times before giving up."""
    for attempt in range(4):
        try:
            return call()
        except OSError:
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))


def footer(fs, key):
    return retry(lambda: pq.ParquetFile(fs.open_input_file(f"{BUCKET}/{key}")).metadata)


def read_columns(fs, key, meta, columns):
    """The named columns of one catalogue as numpy arrays (range requests; the rest of the file is not fetched)."""
    table = retry(lambda: pq.ParquetFile(fs.open_input_file(f"{BUCKET}/{key}"), metadata=meta).read(columns=columns))
    group = meta.row_group(0)
    BYTES["n"] += sum(group.column(i).total_compressed_size for i in range(group.num_columns)
                      if group.column(i).path_in_schema in columns)
    return {c: table[c].to_numpy(zero_copy_only=False) for c in columns}


def start_mjd(meta):
    return float(Time(meta.metadata[b"roman.meta.exposure.start_time"].decode(), format="isot", scale="utc").mjd)


def sky_box(meta):
    """(ra_min, ra_max, dec_min, dec_max) of the catalogue from the column statistics in its footer."""
    group, box = meta.row_group(0), {}
    for i in range(group.num_columns):
        col = group.column(i)
        if col.path_in_schema in ("ra_psf", "dec_psf"):
            if col.statistics is None or not col.statistics.has_min_max:
                raise SystemExit("catalogue footer has no position range; cannot tell which files hold a star")
            box[col.path_in_schema] = (col.statistics.min, col.statistics.max)
    return box["ra_psf"] + box["dec_psf"]


def clean(d):
    return ((d["psf_flags"] == 0) & (d["warning_flags"] == 0) & ((d["image_flags"] & 3) == 0))


def build_cube(fs, keys, metas, mjds, ref_idx, chain, pool):
    """Matched raw magnitudes (stars x exposures) of one detector, as the search built them."""
    P = CHAINS[chain]
    n_exp = len(keys)
    b1 = mjds < SPLIT
    b2 = (mjds >= SPLIT) if P["b2_ge"] else (mjds > SPLIT)
    ref = read_columns(fs, keys[ref_idx], metas[ref_idx], REF_COLS)
    good = (np.isfinite(ref["ra_psf"]) & np.isfinite(ref["dec_psf"]) & np.isfinite(ref["psf_flux"]) & (ref["psf_flux"] > 2000.0)
            & np.isfinite(ref["aper02_flux"]) & (ref["aper02_flux"] > 0) & clean(ref) & (ref["is_extended"] == False)  # noqa: E712
            & (ref["x_psf"] > 35) & (ref["x_psf"] < 4053) & (ref["y_psf"] > 35) & (ref["y_psf"] < 4053) & (ref["nn_distance"] >= 0.33))
    ref_ra, ref_dec = ref["ra_psf"][good].astype(np.float64), ref["dec_psf"][good].astype(np.float64)
    ref_nn = ref["nn_distance"][good].astype(np.float32)
    ref_mag0 = (31.40 - 2.5 * np.log10(ref["psf_flux"][good])).astype(np.float32)
    ra0, dec0 = float(np.median(ref_ra)), float(np.median(ref_dec))
    cos_dec = float(np.cos(np.deg2rad(dec0 if P["cos_dec"] is None else P["cos_dec"])))
    ref_xy = np.column_stack([(ref_ra - ra0) * 3600.0 * cos_dec, (ref_dec - dec0) * 3600.0])
    tree = cKDTree(ref_xy)
    bright = (ref_mag0 > 16.5) & (ref_mag0 < 20.0) & (ref_nn > 0.65)
    bright_xy = ref_xy[bright]
    bright_tree = cKDTree(bright_xy)
    psf_mag = np.full((len(ref_ra), n_exp), np.nan, dtype=np.float32)
    ap_mag = np.full((len(ref_ra), n_exp), np.nan, dtype=np.float32)
    for start in range(0, n_exp, 64):
        batch = range(start, min(start + 64, n_exp))
        for i, d in zip(batch, pool.map(lambda i: read_columns(fs, keys[i], metas[i], COLS), batch)):
            ok = (np.isfinite(d["ra_psf"]) & np.isfinite(d["dec_psf"]) & np.isfinite(d["psf_flux"]) & (d["psf_flux"] > 0)
                  & np.isfinite(d["aper02_flux"]) & (d["aper02_flux"] > 0) & clean(d))
            if ok.sum() < 500:
                continue
            xy = np.column_stack([(d["ra_psf"][ok] - ra0) * 3600.0 * cos_dec, (d["dec_psf"][ok] - dec0) * 3600.0])
            b_ok = d["psf_flux"][ok] > 40000
            if b_ok.sum() > 50:  # remove this exposure's median position offset, measured on bright stars
                dist_b, idx_b = bright_tree.query(xy[b_ok], distance_upper_bound=0.5)
                m_b = dist_b < 0.5
                if m_b.sum() > 20:
                    xy[:, 0] -= np.median(xy[b_ok][m_b, 0] - bright_xy[idx_b[m_b], 0])
                    xy[:, 1] -= np.median(xy[b_ok][m_b, 1] - bright_xy[idx_b[m_b], 1])
            dist, idx = tree.query(xy, distance_upper_bound=0.15)
            m = dist < 0.15
            if m.sum() == 0:
                continue
            order = np.argsort(dist[m])  # closest detection wins when two match one reference star
            m_ref, s_idx = idx[m][order], np.where(ok)[0][m][order]
            _, first = np.unique(m_ref, return_index=True)
            m_ref, s_idx = m_ref[first], s_idx[first]
            psf_mag[m_ref, i] = 31.40 - 2.5 * np.log10(d["psf_flux"][s_idx])
            ap_mag[m_ref, i] = 31.40 - 2.5 * np.log10(d["aper02_flux"][s_idx])
        log(f"  {batch[-1] + 1} of {n_exp} exposures matched")
    n_b1 = np.sum(np.isfinite(psf_mag[:, b1]), axis=1)
    n_b2 = np.sum(np.isfinite(psf_mag[:, b2]), axis=1)
    keep = np.where((n_b1 >= int(0.60 * b1.sum())) & (n_b2 >= int(0.60 * b2.sum())))[0]
    return {"psf_mag": psf_mag[keep], "ap_mag": ap_mag[keep], "mjds": mjds, "ref_ra": ref_ra[keep], "ref_dec": ref_dec[keep],
            "ref_nn": ref_nn[keep]}


def calibrate(cube, chain):
    """Per-exposure zero points from the quiet stars; returns the calibrated PSF magnitudes (float32, as in the search)."""
    P = CHAINS[chain]
    psf, ap, mjds = cube["psf_mag"].copy(), cube["ap_mag"].copy(), cube["mjds"]
    b1 = mjds < SPLIT
    b2 = (mjds >= SPLIT) if P["b2_ge"] else (mjds > SPLIT)
    keep = ((np.sum(np.isfinite(psf[:, b1]), axis=1) >= int(P["ens_keep"] * b1.sum()))
            & (np.sum(np.isfinite(psf[:, b2]), axis=1) >= int(P["ens_keep"] * b2.sum())))
    with np.errstate(all="ignore"):
        med, med_ap = np.nanmedian(psf, axis=1), np.nanmedian(ap, axis=1)
        mad = 1.4826 * np.nanmedian(np.abs(psf - med[:, None]), axis=1)
        ens = keep & (med > 17.5) & (med < 20.5) & (cube["ref_nn"] > 0.65) & (mad < 0.03)
        if P["frame_min"] is None:  # detector 1: an exposure without quiet stars keeps its raw magnitudes
            zp = np.nanmedian(psf[ens] - med[ens, None], axis=0)
            psf -= np.where(np.isfinite(zp), zp, 0.0)[None, :].astype(np.float32)
            return psf, int(ens.sum())
    for i in range(psf.shape[1]):  # detectors 2-18: an exposure with fewer than 50 quiet stars is dropped
        dm_p, dm_a = psf[ens, i] - med[ens], ap[ens, i] - med_ap[ens]
        ok_p, ok_a = np.isfinite(dm_p), np.isfinite(dm_a)
        if ok_p.sum() < P["frame_min"] or ok_a.sum() < P["frame_min"]:
            psf[:, i] = np.nan
        else:
            psf[:, i] -= float(np.median(dm_p[ok_p]))
    return psf, int(ens.sum())


def rounded(values, digits):
    """Decimal rounding of each value, as the stored light curves were written (times to 1e-6 d, magnitudes to 1e-4)."""
    return np.array([round(float(v), digits) for v in values])


def amplitude(m):
    return float(np.percentile(m, 98) - np.percentile(m, 2))


def best_period(t, m, p_hr, n_freq):
    """Best two-harmonic Lomb-Scargle period (hours) and its power within 40% of p_hr."""
    f0 = 24.0 / p_hr
    freq = np.linspace(f0 / 1.4, f0 * 1.4, n_freq)
    power = LombScargle(t, m, nterms=2).power(freq)
    i = int(np.argmax(power))
    return 24.0 / freq[i], float(power[i])


def eta(y):
    with np.errstate(all="ignore"):
        return np.nanmean(np.diff(y, axis=-1) ** 2, axis=-1) / (2.0 * np.nanvar(y, axis=-1) + 1e-12)


def holdout_p(row, mjds, rng):
    """Block-1 time-order test: von Neumann ratio against 1,000 reorderings of chunks of <= 10 exposures of one visit."""
    b1 = np.where(mjds < SPLIT)[0]
    y = row[b1].astype(np.float64)
    if np.isfinite(y).sum() < 30:
        return None
    t1 = mjds[b1]
    visit = np.concatenate([[0], np.cumsum(np.diff(t1) > 10 / 1440)])
    chunk = np.zeros(len(b1), dtype=int)
    for i in range(1, len(b1)):
        same = visit[i] == visit[i - 1] and (i - np.argmax(visit == visit[i])) % 10 != 0
        chunk[i] = chunk[i - 1] + (0 if same else 1)
    ids = np.unique(chunk)
    perms = np.array([np.concatenate([np.where(chunk == c)[0] for c in rng.permutation(ids)]) for _ in range(1000)])
    return (int(np.sum(eta(y[perms]) <= eta(y))) + 1) / 1001


def region_1006(fs, files, ra0, de0, pool):
    """Calibrated program 1006 light curves of every star within 60 arcsec of (ra0, de0)."""
    cosd, dd = np.cos(np.radians(de0)), 60.0 / 3600
    near = [f for f in files if f["box"][0] <= ra0 + dd / cosd and f["box"][1] >= ra0 - dd / cosd
            and f["box"][2] <= de0 + dd and f["box"][3] >= de0 - dd]
    parts = []
    for e, (f, d) in enumerate(zip(near, pool.map(lambda f: read_columns(fs, f["key"], f["meta"], COLS_1006), near))):
        ok = (clean(d) & (d["psf_flux"] > 0) & np.isfinite(d["ra_psf"]) & (d["dec_psf"] >= de0 - dd) & (d["dec_psf"] < de0 + dd)
              & (np.abs(d["ra_psf"] - ra0) < dd / cosd))
        parts.append((d["ra_psf"][ok], d["dec_psf"][ok], 31.40 - 2.5 * np.log10(d["psf_flux"][ok]), d["nn_distance"][ok],
                      np.full(ok.sum(), f["mjd_mid"]), np.full(ok.sum(), e)))
    if not parts or sum(len(p[0]) for p in parts) == 0:
        return None
    ra, dec, mag_all, nn_all, mjd_all, exp_all = (np.concatenate(c) for c in zip(*parts))
    o = np.argsort(dec, kind="stable")
    ra, dec, mag_all, nn_all, mjd_all, exp_all = ra[o], dec[o], mag_all[o], nn_all[o], mjd_all[o], exp_all[o]
    x, y = (ra - ra0) * 3600 * cosd, (dec - de0) * 3600
    exps, ei = np.unique(exp_all, return_inverse=True)
    close = np.hypot(x, y) < 0.15
    if not close.any():
        return None
    count = np.bincount(ei, minlength=len(exps))
    cand = np.unique(ei[close])
    r = ei == int(cand[np.argmax(count[cand])])  # reference: the exposure with the star and the most detections
    rx, ry = x[r], y[r]
    dist, idx = cKDTree(np.column_stack([rx, ry])).query(np.column_stack([x, y]), distance_upper_bound=0.15)
    good = dist < 0.15
    mag = np.full((len(rx), len(exps)), np.nan)
    o = np.argsort(dist[good])
    for s_, e_, v_ in zip(idx[good][o][::-1], ei[good][o][::-1], mag_all[good][o][::-1]):  # closest written last
        mag[s_, e_] = v_
    mjd = np.array([np.median(mjd_all[ei == j]) for j in range(len(exps))])
    target = int(np.argmin(np.hypot(rx, ry)))
    cols = np.isfinite(mag[target])
    n_cov = np.sum(np.isfinite(mag[:, cols]), axis=1)
    with np.errstate(all="ignore"):
        med = np.nanmedian(mag, axis=1)
    quiet = (n_cov >= int(0.75 * cols.sum())) & (med > 16.5) & (med < 19.5) & (nn_all[r] > 0.50)
    quiet[target] = False

    def zero_points(rows):
        off = mag[rows] - np.nanmedian(mag[rows], axis=1)[:, None]
        n_stars = np.sum(np.isfinite(off), axis=0)
        return np.array([np.nanmedian(off[:, e]) if n_stars[e] >= 5 else np.nan for e in range(off.shape[1])])
    cal1 = mag - zero_points(quiet)[None, :]
    with np.errstate(all="ignore"):
        mad1 = 1.4826 * np.nanmedian(np.abs(cal1 - np.nanmedian(cal1, axis=1)[:, None]), axis=1)
    cal = mag - zero_points(quiet & (mad1 < 0.03))[None, :]
    with np.errstate(all="ignore"):
        med = np.nanmedian(cal, axis=1)
    return {"rx": rx, "ry": ry, "cal": cal, "mjd": mjd, "med": med, "target": target, "sep": float(np.hypot(rx, ry)[target])}


def period_test_1006(t, m, p_hr, rng):
    """The pre-set program 1006 rule; returns a dict with status and, when testable, period, p value and agreement."""
    if len(t) < 30:
        return {"status": "too few points"}
    span_h = float(t.max() - t.min()) * 24
    if p_hr > span_h / 2:
        return {"status": "period longer than half the time span"}
    if 0.66 <= p_hr <= 0.82:
        return {"status": "alias band 0.66-0.82 h"}
    f0 = 24.0 / p_hr
    freq = np.linspace(f0 / 1.4, f0 * 1.4, 1000)

    def best(tt, mm):
        power = LombScargle(tt, mm, nterms=2).power(freq)
        i = int(np.argmax(power))
        return 24.0 / freq[i], float(power[i])
    period, power = best(t, m)
    k = n = 0
    while n < 1000 and k < 10:  # stop early once 10 shuffles beat the real peak
        k += best(t, rng.permutation(m))[1] >= power
        n += 1
    rec = {"status": "ok", "period": period, "power": power, "p": (k + 1) / (n + 1), "agrees": False}
    if rec["p"] <= 0.001:
        boot = [best(t[i], m[i])[0] for i in (rng.integers(0, len(t), len(t)) for _ in range(300))]
        rec["interval"] = [float(v) for v in np.percentile(boot, [2.5, 97.5])]
        rec["agrees"] = bool(rec["interval"][0] <= p_hr <= rec["interval"][1])
    return rec


def second_program(fs, files, star, stars, rng, pool):
    """Program 1006 light curve of one star, its amplitude, the period test and the same test on 20 field stars."""
    R = region_1006(fs, files, star["ra"], star["dec"], pool)
    if R is None or R["sep"] > 0.15:
        return {"status": "no program 1006 detection within 0.15 arcsec"}
    j = R["target"]
    ok = np.isfinite(R["cal"][j])
    t, m = rounded(R["mjd"][ok], 6), rounded(R["cal"][j][ok] - np.nanmedian(R["cal"][j][ok]), 4)
    out = {"status": "matched", "n": int(ok.sum()), "t": t, "m": m, "amp": amplitude(m) if ok.sum() >= 30 else None}
    if star["period_h"] is None:
        return out
    out["test"] = period_test_1006(t, m, star["period_h"], rng)
    if out["test"]["status"] != "ok":
        return out
    cosd = np.cos(np.radians(star["dec"]))  # field stars: similar brightness, not within 2 arcsec of a star of the table
    avoid = cKDTree(np.array([[(s["ra"] - star["ra"]) * 3600 * cosd, (s["dec"] - star["dec"]) * 3600] for s in stars]))
    n_good = np.sum(np.isfinite(R["cal"]), axis=1)
    field = [q for q in range(len(R["rx"])) if q != j and n_good[q] >= 30 and abs(R["med"][q] - R["med"][j]) < 0.3
             and not avoid.query_ball_point([R["rx"][q], R["ry"][q]], 2.0)]
    agree = tested = 0
    for q in (rng.choice(field, size=min(20, len(field)), replace=False) if field else []):
        okq = np.isfinite(R["cal"][q])
        res = period_test_1006(R["mjd"][okq], R["cal"][q][okq] - np.nanmedian(R["cal"][q][okq]), star["period_h"], rng)
        tested += res["status"] == "ok"
        agree += bool(res.get("agrees"))
    out["field"] = f"{agree} of {tested}"
    return out


def compare_points(path, program, t, m):
    """Rebuilt points against the attached light-curve file: times within 1 s, then the magnitude differences."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.reader(f) if r and r[0] == str(program)]
    if not rows:
        return f"no program {program} rows in the attached file"
    rows.sort(key=lambda r: float(r[1]))
    ft, fm = np.array([float(r[1]) for r in rows]), np.array([float(r[2]) for r in rows])
    i = np.clip(np.searchsorted(ft, t), 1, len(ft) - 1)
    i = np.where(np.abs(ft[i - 1] - t) < np.abs(ft[i] - t), i - 1, i)
    hit = np.abs(ft[i] - t) < 1 / 86400
    d = np.abs(m[hit] - fm[i[hit]])
    worst = f", magnitudes differ by at most {d.max():.4f} (median {np.median(d):.4f})" if hit.any() else ""
    return f"{hit.sum()} of {len(t)} rebuilt times are in the attached file ({len(ft)} points){worst}"


def fmt(v, digits):
    return "-" if v in (None, "") else (f"{float(v):.{digits}f}" if digits is not None else str(v))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("table")
    ap.add_argument("--only", help="comma-separated star names to run")
    ap.add_argument("--max-exposures", type=int, help="use about this many program 1018 exposures per detector (quick check)")
    ap.add_argument("--cache", help="directory for the matched magnitudes of each detector")
    ap.add_argument("--out", help="CSV file for the rebuilt light curves")
    args = ap.parse_args()
    with open(args.table, newline="", encoding="utf-8") as f:
        stars = [dict(r, ra=float(r["ra"]), dec=float(r["dec"]), period_h=float(r["period_h"]) if r["period_h"] else None,
                      seed=i) for i, r in enumerate(csv.DictReader(f))]
    run = [s for s in stars if not args.only or s["name"] in args.only.split(",") or s["jname"] in args.only.split(",")]
    if not run:
        raise SystemExit("no star of the table matches --only")
    fs = pafs.S3FileSystem(anonymous=True, region="us-east-1")
    pool = ThreadPoolExecutor(16)
    out_rows = []

    log("listing program 1018 catalogues")
    by_det = list_catalogues("1018")
    common = sorted(set.intersection(*(set(e for e, _ in v) for v in by_det.values())))
    probe = common[len(common) // 2]  # one exposure that every detector has, to find each star's detector
    for det in sorted(by_det):
        key = dict(by_det[det])[probe]
        meta = footer(fs, key)
        box = sky_box(meta)
        inside = [s for s in run if box[0] <= s["ra"] <= box[1] and box[2] <= s["dec"] <= box[3]]
        if inside:
            d = read_columns(fs, key, meta, ["ra_psf", "dec_psf"])
            for s in inside:
                sep = np.nanmin(np.hypot((d["ra_psf"] - s["ra"]) * np.cos(np.radians(s["dec"])), d["dec_psf"] - s["dec"])) * 3600
                if sep < s.get("det_sep", 1.0):
                    s["det"], s["det_sep"] = det, sep
    for det in sorted({s["det"] for s in run if "det" in s}):
        chain = "r4_1018" if det == "wfi01" else "r6_1018"
        cache = args.cache and os.path.join(args.cache, f"{chain}_{det}" + (f"_n{args.max_exposures}" if args.max_exposures else "") + ".npz")
        if cache and os.path.exists(cache):
            cube = dict(np.load(cache))
            log(f"{det}: matched magnitudes read from the cache")
        else:
            keys = [k for _, k in sorted(by_det[det])]
            log(f"{det}: reading the footers of {len(keys)} catalogues")
            metas = list(pool.map(lambda k: footer(fs, k), keys))
            mjds = np.array([start_mjd(m) for m in metas])
            order = np.argsort(mjds, kind="stable")
            if CHAINS[chain]["field_only"]:
                ra = np.array([float(m.metadata[b"roman.meta.wcsinfo.ra_ref"]) for m in metas])
                order = [i for i in order if abs(ra[i] - np.median(ra)) < 1.0]
            keys, metas, mjds = [keys[i] for i in order], [metas[i] for i in order], mjds[order]
            b2 = np.where(mjds >= SPLIT)[0]
            ref_idx = int(b2[len(b2) // 2]) if CHAINS[chain]["ref"] == "mid_block2" else len(keys) // 2
            if args.max_exposures and args.max_exposures < len(keys):  # evenly spread subset that keeps the reference exposure
                pick = sorted(set(np.linspace(0, len(keys) - 1, args.max_exposures).round().astype(int)) | {ref_idx})
                keys, metas, mjds, ref_idx = [keys[i] for i in pick], [metas[i] for i in pick], mjds[pick], pick.index(ref_idx)
            log(f"{det}: matching {len(keys)} exposures (chain {chain})")
            cube = build_cube(fs, keys, metas, mjds, ref_idx, chain, pool)
            if cache:
                os.makedirs(args.cache, exist_ok=True)
                np.savez(cache, **cube)
        cal, n_quiet = calibrate(cube, chain)
        log(f"{det}: {cal.shape[0]} stars kept, {cal.shape[1]} exposures, {n_quiet} quiet stars set the zero points")
        for s in (s for s in run if s.get("det") == det):
            sep = np.hypot((cube["ref_ra"] - s["ra"]) * np.cos(np.radians(s["dec"])), cube["ref_dec"] - s["dec"]) * 3600
            row = int(np.argmin(sep))
            if sep[row] > 0.15:
                continue
            ok = np.isfinite(cal[row])  # rounded like the stored light curves the quoted numbers were computed from
            t, m = rounded(cube["mjds"][ok], 6), rounded(cal[row][ok], 4)
            s["lc"] = {"sep": float(sep[row]), "t": t, "m": m, "p_hold": holdout_p(cal[row], cube["mjds"], np.random.default_rng(1018 + s["seed"]))}
            out_rows += [(s["jname"], 1018, f"{a:.6f}", "exposure start", f"{b:.4f}", "AB") for a, b in zip(t, m)]

    log("listing program 1006 catalogues and reading their footers")
    keys6 = sorted(k for v in list_catalogues("1006").values() for _, k in v)
    files6 = []
    for key, meta in zip(keys6, pool.map(lambda k: footer(fs, k), keys6)):
        mid = start_mjd(meta) + float(meta.metadata[b"roman.meta.exposure.exposure_time"].decode()) / 2 / 86400
        files6.append({"key": key, "meta": meta, "box": sky_box(meta), "mjd_mid": mid})
    here = os.path.dirname(os.path.abspath(args.table))
    for s in run:
        print(f"\n== {s['name']} ({s['jname']}), RA {s['ra']:.6f}, Dec {s['dec']:.6f}")
        attached = os.path.join(here, f"lightcurve_{s['jname']}.csv")
        lines = []
        if "lc" not in s:
            print("  program 1018: star not found within 0.15 arcsec in the rebuilt detector" + (f" {s['det']}" if "det" in s else "s"))
        else:
            lc = s["lc"]
            print(f"  program 1018: detector {s['det']}, matched at {lc['sep']:.3f} arcsec, {len(lc['t'])} points over "
                  f"{lc['t'].max() - lc['t'].min():.2f} d")
            lines += [("points, program 1018", len(lc["t"]), s.get("n_points"), None), ("median F146 (AB mag)", np.median(lc["m"]), s.get("f146"), 3),
                      ("amplitude, 2nd-98th percentile (mag)", amplitude(lc["m"]), s.get("amp"), 3)]
            if s["period_h"] is not None:
                period, power = best_period(lc["t"], lc["m"], s["period_h"], 6000)
                step = period ** 2 / 24 * (24 / s["period_h"]) * (1.4 - 1 / 1.4) / 5999  # spacing of the trial periods at the peak
                lines += [("period, program 1018 (h)", period, s["period_h"], 4), ("  spacing of trial periods (h)", step, None, 5),
                          ("  its periodogram power", power, None, 3)]
            lines.append(("block-1 holdout p", lc["p_hold"], s.get("holdout_p"), 3))
            if os.path.exists(attached):
                print("  attached light curve, program 1018:", compare_points(attached, 1018, lc["t"], lc["m"]))
        r6 = second_program(fs, files6, s, stars, np.random.default_rng(1006 + s["seed"]), pool)
        if r6["status"] != "matched":
            print("  program 1006:", r6["status"])
        else:
            out_rows += [(s["jname"], 1006, f"{a:.6f}", "mid-exposure", f"{b:.4f}", "relative to the star's median") for a, b in zip(r6["t"], r6["m"])]
            if os.path.exists(attached):
                print("  attached light curve, program 1006:", compare_points(attached, 1006, r6["t"], r6["m"]))
            lines += [("points, program 1006", r6["n"], s.get("n_1006"), None), ("amplitude, program 1006 (mag)", r6["amp"], s.get("amp_1006"), 3)]
            test = r6.get("test")
            if test and test["status"] == "ok":
                lines += [("period, program 1006 (h)", test["period"], s.get("period_1006_h"), 4),
                          ("  difference from program 1018 (%)", 100 * (test["period"] / s["period_h"] - 1), s.get("period_1006_diff_pct"), 1),
                          ("  its shuffle p", test["p"], s.get("period_1006_p"), 3),
                          ("  95% bootstrap interval (h)", "-" if "interval" not in test else f"{test['interval'][0]:.4f} to {test['interval'][1]:.4f}", None, None),
                          ("  listed period inside it", "yes" if test["agrees"] else "no", None, None),
                          ("  field stars agreeing", r6.get("field"), s.get("period_1006_field_agree"), None)]
            elif test:
                print("  program 1006 period test not run:", test["status"])
        print(f"  {'quantity':38} {'rebuilt':>20} {'quoted':>10}")
        for label, value, quoted, digits in lines:
            print(f"  {label:38} {fmt(value, digits):>20} {fmt(quoted, None):>10}")
    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([("star", "program", "mjd_utc", "time_refers_to", "f146_mag", "mag_kind")] + out_rows)
    print(f"\ndone in {time.time() - T0:.0f} s; about {BYTES['n'] / 1e9:.2f} GB of catalogue columns read (footers not counted)")


if __name__ == "__main__":
    sys.exit(main())
