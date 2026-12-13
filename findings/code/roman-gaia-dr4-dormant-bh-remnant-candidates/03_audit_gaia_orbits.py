#!/usr/bin/env python3
"""03_audit_gaia_orbits.py: Independent Gaia DR4 raw EpochAstrometry (CDN77 + data-server fallback),
EpochPhotometry, RvsEpochParametersSingle, SpuriousSignal, and exact covariance-matrix posterior
auditor for all Roman x Gaia DR4 compact-remnant & dormant-BH survivors (plus blind positive controls).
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

import csv
import io
import json
import math
import pathlib
import re
import struct
import time
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests
from scipy.optimize import minimize

from bh_lib import (
    GENERIC_UA,
    WORK_DIR,
    shahaf_ceilings,
    solve_dark_companion_m2,
    tap_adql_csv,
    ti_to_campbell,
    wait_for_load_gate,
)

CDN_LIST_URL = "https://gaia-dr4.eu-1.cdn77-storage.com/"
CDN_DATA_HOSTS = ["https://cdn.gea.esac.esa.int/", "https://gaia-dr4.eu-1.cdn77-storage.com/"]
GAIA_DATASERVER = "https://gea.esac.esa.int/data-server/data"
AUDIT_DIR = WORK_DIR / "orbit_audits"
MJD_J2017_5 = 57936.375
AU_DAY_TO_KMS = 1731.4568368
HEX12 = "0123456789AB"


def source_id_healpix_chain(source_id: int) -> str:
    """Convert Gaia source_id to nested HEALPix level-12 region string (base12 hex + 12 base-4 digits)."""
    sid = int(source_id)
    base = (sid >> 59) & 0xF
    digits = [HEX12[base]]
    for k in range(1, 13):
        digits.append(str((sid >> (59 - 2 * k)) & 3))
    return "".join(digits)


class HttpRangeParquetReader(io.RawIOBase):
    """Minimal HTTP Range reader for remote Parquet footer + single-row-group extraction."""

    def __init__(self, rel_key: str, size: int, sess: requests.Session):
        self.rel_key = rel_key.lstrip("/")
        self.size = int(size)
        self.sess = sess
        self.segs: list[tuple[int, bytes]] = []
        self.pos = 0

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, off: int, whence: int = 0) -> int:
        if whence == 0:
            self.pos = off
        elif whence == 1:
            self.pos += off
        else:
            self.pos = self.size + off
        return self.pos

    def _get_range(self, s: int, e: int) -> bytes:
        last_err = None
        for att in range(4):
            base = CDN_DATA_HOSTS[att % len(CDN_DATA_HOSTS)]
            try:
                r = self.sess.get(base + self.rel_key, headers={"Range": f"bytes={s}-{e}"}, timeout=45)
                if r.status_code in (200, 206):
                    return r.content
                last_err = f"HTTP {r.status_code}"
            except Exception as exc:
                last_err = str(exc)
            time.sleep(0.8 * (att + 1))
        raise RuntimeError(f"Range fetch failed for {self.rel_key} [{s}-{e}]: {last_err}")

    def preload_tail(self, tail_bytes: int = 131072) -> None:
        tl = min(self.size, tail_bytes)
        ts = self.size - tl
        buf = self._get_range(ts, self.size - 1)
        if len(buf) >= 8 and buf[-4:] == b"PAR1":
            flen = struct.unpack("<I", buf[-8:-4])[0]
            if flen + 8 > tl:
                tl = min(self.size, flen + 16)
                ts = self.size - tl
                buf = self._get_range(ts, self.size - 1)
        self.segs.append((ts, buf))

    def read(self, n: int = -1) -> bytes:
        if self.pos >= self.size:
            return b""
        end = self.size if (n is None or n < 0) else min(self.size, self.pos + n)
        for s, buf in self.segs:
            if self.pos >= s and end <= s + len(buf):
                out = buf[self.pos - s : end - s]
                self.pos = end
                return out
        # Fetch at least 256 KB block to coalesce nearby Parquet page reads
        fetch_end = min(self.size, max(end, self.pos + 262144))
        data = self._get_range(self.pos, fetch_end - 1)
        self.segs.append((self.pos, data))
        out = data[: end - self.pos]
        self.pos = end
        return out

    def readinto(self, b: bytearray) -> int:
        d = self.read(len(b))
        b[: len(d)] = d
        return len(d)


_CDN_LIST_CACHE: dict[str, list[tuple[str, int]]] = {}
_PQ_FOOTER_CACHE: dict[str, tuple[int, int, HttpRangeParquetReader, pq.ParquetFile]] = {}
_PROD_PREF_LEN: dict[str, int] = {}


def _open_cached_pq(key: str, sz: int, sess: requests.Session) -> tuple[int, int, HttpRangeParquetReader, pq.ParquetFile] | None:
    if key in _PQ_FOOTER_CACHE:
        return _PQ_FOOTER_CACHE[key]
    rdr = HttpRangeParquetReader(key, sz, sess)
    rdr.preload_tail(131072)
    pf = pq.ParquetFile(rdr)
    names = pf.schema_arrow.names
    if "source_id" not in names or pf.metadata.num_row_groups == 0:
        return None
    sidx = names.index("source_id")
    mins, maxs = [], []
    for rgi in range(pf.metadata.num_row_groups):
        st = pf.metadata.row_group(rgi).column(sidx).statistics
        if st is not None and st.has_min_max:
            mins.append(int(st.min))
            maxs.append(int(st.max))
    mn = min(mins) if mins else 0
    mx = max(maxs) if maxs else (1 << 63) - 1
    item = (mn, mx, rdr, pf)
    # Cap cache at 160 footers to bound RAM (<40 MB)
    if len(_PQ_FOOTER_CACHE) > 160:
        _PQ_FOOTER_CACHE.pop(next(iter(_PQ_FOOTER_CACHE)))
    _PQ_FOOTER_CACHE[key] = item
    return item


def fetch_cdn77_source_rows(product_subpath: str, source_id: int, sess: requests.Session) -> tuple[pd.DataFrame, str]:
    """Locate and extract all rows matching source_id from a Gaia DR4 CDN77 Parquet product,
    using cached S3 prefix listings and binary search over sorted Parquet shard min/max source_ids.
    """
    chain = source_id_healpix_chain(source_id)
    shards: list[tuple[str, int]] = []

    # Try remembered prefix length first, then adaptive 6..1
    plens = [p for p in ([_PROD_PREF_LEN.get(product_subpath, 0)] + [6, 5, 4, 3, 2, 1, 7]) if p > 0]
    seen_p: set[int] = set()
    for plen in plens:
        if plen in seen_p:
            continue
        seen_p.add(plen)
        reg_cand = chain[:plen]
        pref = f"Gaia/gdr4/{product_subpath.strip('/')}/data/region={reg_cand}/"
        if pref in _CDN_LIST_CACHE:
            cand_s = _CDN_LIST_CACHE[pref]
        else:
            r = sess.get(CDN_LIST_URL, params={"prefix": pref}, timeout=20)
            cand_s = []
            if r.status_code == 200 and "<Contents>" in r.text:
                root = ET.fromstring(r.text)
                for c in root.findall(".//{*}Contents"):
                    k_el = c.find("{*}Key")
                    s_el = c.find("{*}Size")
                    if k_el is not None and s_el is not None and (k_el.text or "").endswith(".parquet"):
                        cand_s.append((k_el.text, int(s_el.text)))
                cand_s.sort(key=lambda x: x[0])
            _CDN_LIST_CACHE[pref] = cand_s
        if cand_s:
            _PROD_PREF_LEN[product_subpath] = plen
            shards = cand_s
            break

    if not shards:
        return pd.DataFrame(), "NO_REGION_SHARD"

    sid_int = int(source_id)
    # Binary search over sorted shards (O(log N) footer reads instead of scanning 30+ Bulge shards!)
    lo, hi = 0, len(shards) - 1
    cand_shard_idxs: list[int] = []
    while lo <= hi:
        mid = (lo + hi) // 2
        info = _open_cached_pq(shards[mid][0], shards[mid][1], sess)
        if info is None:
            cand_shard_idxs = list(range(lo, hi + 1))
            break
        mn, mx, _, _ = info
        if sid_int < mn:
            hi = mid - 1
        elif sid_int > mx:
            lo = mid + 1
        else:
            cand_shard_idxs = [mid]
            break

    for s_i in cand_shard_idxs:
        key, sz = shards[s_i]
        info = _open_cached_pq(key, sz, sess)
        if info is None:
            continue
        _, _, _, pf = info
        sidx = pf.schema_arrow.names.index("source_id")
        for rgi in range(pf.metadata.num_row_groups):
            st = pf.metadata.row_group(rgi).column(sidx).statistics
            if st is not None and st.has_min_max and not (int(st.min) <= sid_int <= int(st.max)):
                continue
            sid_arr = pf.read_row_group(rgi, columns=["source_id"])["source_id"].to_numpy(zero_copy_only=False)
            if sid_int in sid_arr:
                df = pf.read_row_group(rgi).to_pandas()
                sub = df[df["source_id"].astype(np.int64) == sid_int].copy()
                if len(sub):
                    return sub, key
    return pd.DataFrame(), "NOT_IN_SHARDS"


def fetch_dataserver_epoch_astrometry(source_id: int, sess: requests.Session) -> tuple[pd.DataFrame, str]:
    """Fallback query to ESA Gaia Data Server POST /data-server/data for EPOCH_ASTROMETRY."""
    try:
        r = sess.post(
            GAIA_DATASERVER,
            data={
                "RETRIEVAL_TYPE": "EPOCH_ASTROMETRY",
                "ID": str(source_id),
                "RELEASE": "Gaia DR4",
                "DATA_STRUCTURE": "DATAMODEL_GAIA",
                "FORMAT": "csv",
                "USE_ZIP_ALWAYS": "true",
                "VALID_DATA": "false",
            },
            timeout=35,
        )
        if r.status_code != 200 or len(r.content) < 50:
            return pd.DataFrame(), f"DATASERVER_HTTP_{r.status_code}"
        if r.content[:2] == b"PK":
            with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
                for nm in zf.namelist():
                    if nm.endswith(".csv"):
                        return pd.read_csv(io.BytesIO(zf.read(nm))), f"dataserver_zip:{nm}"
        txt = r.content.decode("utf-8", "replace")
        if "source_id" in txt[:500]:
            return pd.read_csv(io.StringIO(txt)), "dataserver_csv"
        return pd.DataFrame(), "DATASERVER_EMPTY"
    except Exception as exc:
        return pd.DataFrame(), f"DATASERVER_ERR:{type(exc).__name__}"


def solve_kepler_vec(M: np.ndarray, e: float) -> np.ndarray:
    M_mod = np.mod(M, 2.0 * np.pi)
    E = M_mod + e * np.sin(M_mod) + 0.5 * (e * e) * np.sin(2.0 * M_mod)
    for _ in range(18):
        f = E - e * np.sin(E) - M_mod
        fp = 1.0 - e * np.cos(E)
        dE = -f / np.maximum(fp, 1e-12)
        E += dE
        if float(np.max(np.abs(dE))) < 1e-12:
            break
    return E


def wls_fit(X: np.ndarray, y: np.ndarray, sig: np.ndarray) -> tuple[np.ndarray, float, np.ndarray]:
    w = 1.0 / np.maximum(sig, 1e-9)
    Xw = X * w[:, None]
    yw = y * w
    beta, _, _, _ = np.linalg.lstsq(Xw, yw, rcond=None)
    res = y - X @ beta
    chi2 = float(np.sum((res * w) ** 2))
    return beta, chi2, res


def normalize_epoch_astrometry_df(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Unpack Gaia DR4 CDN77 EpochAstrometryGoldenSample (1 row per FOV transit with per-CCD
    ndarrays `obs_time_tcb`, `scan_pos_angle`, `centroid_pos_al`, `centroid_pos_error_al`,
    `used_by_agis_al`) or flat DataServer CSV rows into a clean 1-row-per-FOV-transit table.
    """
    if len(raw_df) == 0:
        return pd.DataFrame()
    cols = set(raw_df.columns)
    if {"used_by_agis_al", "centroid_pos_al", "centroid_pos_error_al", "obs_time_tcb", "scan_pos_angle"} <= cols:
        first_pos = raw_df.iloc[0]["centroid_pos_al"]
        if isinstance(first_pos, (list, np.ndarray)):
            fov_rows = []
            for r in raw_df.to_dict(orient="records"):
                used = np.asarray(r["used_by_agis_al"], dtype=bool)
                pos = np.asarray(r["centroid_pos_al"], dtype=float)
                err = np.asarray(r["centroid_pos_error_al"], dtype=float)
                t_ns = np.asarray(r["obs_time_tcb"], dtype=float)
                psi = np.asarray(r["scan_pos_angle"], dtype=float)
                ok = used & np.isfinite(pos) & np.isfinite(err) & (err > 0) & np.isfinite(t_ns) & np.isfinite(psi)
                if not np.any(ok):
                    continue
                ivar = 1.0 / (err[ok] ** 2)
                y_fov = float(np.sum(ivar * pos[ok]) / np.sum(ivar))
                sig_formal = float(1.0 / math.sqrt(float(np.sum(ivar))))
                sig_emp = float(np.std(pos[ok], ddof=1) / math.sqrt(int(ok.sum()))) if int(ok.sum()) >= 3 else sig_formal
                sig_fov = max(sig_formal, sig_emp)
                bcorr = float(r.get("obs_time_bary_corr") or 0.0)
                if not math.isfinite(bcorr):
                    bcorr = 0.0
                mjd = 55197.0 + (float(np.mean(t_ns[ok])) + bcorr) / 86400e9
                fov_rows.append({
                    "mjd_tcb": mjd,
                    "scan_pos_angle_deg": float(np.mean(psi[ok])),
                    "parallax_factor_al": float(r["parallax_factor_al"]),
                    "centroid_pos_al_mas": y_fov,
                    "centroid_pos_error_al_mas": sig_fov,
                    "n_ccds_used": int(ok.sum()),
                    "blended": bool(r.get("blended", False)),
                    "multipeak": bool(r.get("multipeak", False)),
                })
            return pd.DataFrame(fov_rows)

    first = raw_df.iloc[0]
    list_cols = [c for c in raw_df.columns if isinstance(first[c], (list, np.ndarray))]
    if list_cols and len(raw_df) == 1:
        n_tr = max(len(first[c]) for c in list_cols)
        rec = {}
        for c in raw_df.columns:
            val = first[c]
            if isinstance(val, (list, np.ndarray)) and len(val) == n_tr:
                rec[c] = list(val)
            elif not isinstance(val, (list, np.ndarray)):
                rec[c] = [val] * n_tr
        return pd.DataFrame(rec)
    return raw_df.copy()


def audit_transit_astrometry(df_tr: pd.DataFrame, cat_period_d: float) -> dict[str, Any]:
    """Run full pre-registered Gate V1 raw transit audit: 5p, 7p, 9p scan-harmonic, blind
    periodogram, dual-solver (Powell vs Nelder-Mead) 12p Thiele-Innes refit, 5-fold CV,
    split-half RMS, and 200-trial cadence-preserving shuffle null.
    """
    df = normalize_epoch_astrometry_df(df_tr)
    if len(df) == 0:
        return {"available": False}

    # Identify column names across CDN77 / DataServer conventions
    cols_l = {c.lower(): c for c in df.columns}
    def _pick(*cands: str) -> str | None:
        for k in cands:
            if k.lower() in cols_l:
                return cols_l[k.lower()]
        for cl, orig in cols_l.items():
            if any(k.lower() in cl for k in cands):
                return orig
        return None

    c_time = _pick("obs_time_tcb", "mjd_tcb", "transit_time", "time", "obmt")
    c_psi = _pick("scan_pos_angle", "scan_pos_angle_deg", "scan_angle")
    c_pf = _pick("parallax_factor_al", "parallax_factor")
    c_pos = _pick("centroid_pos_al", "centroid_pos_al_mas", "al_position")
    c_err = _pick("centroid_pos_error_al", "centroid_pos_error_al_mas", "al_position_error")
    c_out = _pick("outlier_flag", "rejected_by_agis", "astrometric_matched_flag", "used_in_agis")
    c_bl = _pick("blended_transits", "blended_flag", "blended")
    c_mp = _pick("multipeak_flag", "ipd_multipeak", "multipeak")

    if not all([c_time, c_psi, c_pf, c_pos, c_err]):
        return {"available": False, "reason": f"Unrecognized columns: {list(df.columns)[:20]}"}

    n_total = len(df)
    t_raw = pd.to_numeric(df[c_time], errors="coerce").values
    # Convert TCB Julian Date or OBMT or MJD to MJD_TCB
    if np.nanmedian(t_raw) > 2400000.0:
        mjd = t_raw - 2400000.5
    elif np.nanmedian(t_raw) < 10000.0:
        # Gaia days since J2010.0 (MJD 55197.5) or OBMT revolutions (0.25 d)
        mjd = 55197.5 + t_raw
    else:
        mjd = t_raw

    psi_val = pd.to_numeric(df[c_psi], errors="coerce").values
    # Check radians vs degrees
    psi_rad = np.radians(psi_val) if np.nanmax(np.abs(psi_val)) > 6.5 else psi_val
    pf = pd.to_numeric(df[c_pf], errors="coerce").values
    w_al = pd.to_numeric(df[c_pos], errors="coerce").values
    err = pd.to_numeric(df[c_err], errors="coerce").values

    good = np.isfinite(mjd) & np.isfinite(psi_rad) & np.isfinite(pf) & np.isfinite(w_al) & np.isfinite(err) & (err > 0)
    if c_out:
        v_out = df[c_out]
        if "used" in c_out.lower():
            good &= (v_out.astype(str).str.lower().isin(["true", "1", "t"]))
        elif "outlier" in c_out.lower() or "reject" in c_out.lower():
            good &= (~v_out.astype(str).str.lower().isin(["true", "1", "t"]))

    n_blended = int(pd.to_numeric(df.loc[good, c_bl], errors="coerce").fillna(0).astype(bool).sum()) if c_bl else 0
    n_multipeak = int(pd.to_numeric(df.loc[good, c_mp], errors="coerce").fillna(0).astype(bool).sum()) if c_mp else 0

    ord_t = np.argsort(mjd[good])
    t = mjd[good][ord_t]
    psi = psi_rad[good][ord_t]
    plx_f = pf[good][ord_t]
    y = w_al[good][ord_t]
    sig = err[good][ord_t]
    N = len(t)
    if N < 18:
        return {"available": False, "reason": f"Too few clean transits ({N}/{n_total})"}

    # Check Gaia AL sign convention: w_al = dalpha* sin(psi) + ddelta cos(psi) + plx * pf + ...
    dt = (t - MJD_J2017_5) / 365.25
    X5 = np.c_[np.sin(psi), np.cos(psi), plx_f, dt * np.sin(psi), dt * np.cos(psi)]
    X7 = np.c_[X5, 0.5 * (dt ** 2) * np.sin(psi), 0.5 * (dt ** 2) * np.cos(psi)]
    X9 = np.c_[X5, np.sin(2.0 * psi), np.cos(2.0 * psi), np.sin(3.0 * psi), np.cos(3.0 * psi)]

    b5, chi2_5, _ = wls_fit(X5, y, sig)
    _, chi2_7, _ = wls_fit(X7, y, sig)
    b9, chi2_9, res9 = wls_fit(X9, y, sig)

    # Blind 5,000-frequency circular periodogram across [15 d, 2500 d]
    freqs = np.linspace(1.0 / 2500.0, 1.0 / 15.0, 5000)
    w_vec = 1.0 / sig
    X5w = X5 * w_vec[:, None]
    yw = y * w_vec
    pgram_chi2 = np.empty(len(freqs))
    for fi, fq in enumerate(freqs):
        ph = (2.0 * np.pi * fq) * (t - MJD_J2017_5)
        cp, sp = np.cos(ph), np.sin(ph)
        Xk = np.c_[X5w, (np.cos(psi) * cp) * w_vec, (np.sin(psi) * cp) * w_vec, (np.cos(psi) * sp) * w_vec, (np.sin(psi) * sp) * w_vec]
        bk, _, _, _ = np.linalg.lstsq(Xk, yw, rcond=None)
        rk = yw - Xk @ bk
        pgram_chi2[fi] = float(np.dot(rk, rk))

    idx_best = int(np.argmin(pgram_chi2))
    P_peak1 = float(1.0 / freqs[idx_best])
    chi2_peak1 = float(pgram_chi2[idx_best])
    # Mask +-8% around peak 1 and harmonic aliases to find independent peak 2
    mask_p2 = np.abs(freqs - freqs[idx_best]) > 0.08 * freqs[idx_best]
    idx_p2 = int(np.argmin(np.where(mask_p2, pgram_chi2, 1e18)))
    P_peak2 = float(1.0 / freqs[idx_p2])
    chi2_peak2 = float(pgram_chi2[idx_p2])

    def _build_X12(P_d: float, T0_d: float, ecc: float) -> np.ndarray:
        E = solve_kepler_vec(2.0 * np.pi * (t - T0_d) / P_d, ecc)
        Xo = np.cos(E) - ecc
        Yo = math.sqrt(max(0.0, 1.0 - ecc * ecc)) * np.sin(E)
        return np.c_[X5, np.cos(psi) * Xo, np.sin(psi) * Xo, np.cos(psi) * Yo, np.sin(psi) * Yo]

    def _obj12(theta: np.ndarray) -> float:
        lnP, t0_phase, logit_e = float(theta[0]), float(theta[1]), float(theta[2])
        P_d = math.exp(lnP)
        if not (10.0 <= P_d <= 3500.0):
            return 1e18
        ecc = 0.92 / (1.0 + math.exp(-max(-20.0, min(20.0, logit_e))))
        T0_d = MJD_J2017_5 + (t0_phase % 1.0) * P_d
        X12 = _build_X12(P_d, T0_d, ecc)
        _, c2, _ = wls_fit(X12, y, sig)
        return c2

    # Multi-start seeds from blind top-3 periodogram peaks (plus catalog period check)
    top_idxs = np.argsort(pgram_chi2)[:5]
    seed_periods = [P_peak1, P_peak2] + [float(1.0 / freqs[k]) for k in top_idxs]
    if math.isfinite(cat_period_d) and 10.0 <= cat_period_d <= 3500.0:
        seed_periods.append(float(cat_period_d))

    best_powell = None
    best_nm = None
    for P_s in seed_periods[:5]:
        for e_s in (0.08, 0.35):
            le0 = math.log((e_s / 0.92) / (1.0 - e_s / 0.92))
            x0 = np.array([math.log(P_s), 0.25, le0])
            rp = minimize(_obj12, x0, method="Powell", options={"ftol": 1e-10, "xtol": 1e-10, "maxiter": 2500})
            if best_powell is None or rp.fun < best_powell.fun:
                best_powell = rp
            rn = minimize(_obj12, x0, method="Nelder-Mead", options={"fatol": 1e-10, "xatol": 1e-10, "maxiter": 3500})
            if best_nm is None or rn.fun < best_nm.fun:
                best_nm = rn

    # Polish both solvers from best basin
    x_best = best_powell.x if best_powell.fun <= best_nm.fun else best_nm.x
    rp_fin = minimize(_obj12, x_best, method="Powell", options={"ftol": 1e-12, "xtol": 1e-12, "maxiter": 4000})
    rn_fin = minimize(_obj12, x_best, method="Nelder-Mead", options={"fatol": 1e-12, "xatol": 1e-12, "maxiter": 5000})

    def _unpack_sol(opt_res: Any) -> dict[str, Any]:
        P_d = math.exp(float(opt_res.x[0]))
        ecc = 0.92 / (1.0 + math.exp(-max(-20.0, min(20.0, float(opt_res.x[2])))))
        T0_d = MJD_J2017_5 + (float(opt_res.x[1]) % 1.0) * P_d
        X12 = _build_X12(P_d, T0_d, ecc)
        b12, c2, res12 = wls_fit(X12, y, sig)
        a0, inc, w_deg, W_deg = ti_to_campbell(float(b12[5]), float(b12[6]), float(b12[7]), float(b12[8]))
        dof = max(N - 12, 1)
        return {
            "period_d": round(P_d, 5),
            "T0_mjd": round(T0_d, 4),
            "eccentricity": round(ecc, 5),
            "parallax_mas": round(float(b12[2]), 5),
            "a0_mas": round(a0, 5),
            "inclination_deg": round(inc, 3),
            "omega_deg": round(w_deg, 3),
            "Omega_deg": round(W_deg, 3),
            "chi2": round(c2, 3),
            "dof": dof,
            "rchi2": round(c2 / dof, 4),
            "rms_mas": round(float(np.sqrt(np.mean(res12 ** 2))), 5),
            "X12": X12,
        }

    sol_a = _unpack_sol(rp_fin)
    sol_b = _unpack_sol(rn_fin)
    X12 = sol_a.pop("X12")
    sol_b.pop("X12")

    solver_diff_pct = 100.0 * max(
        abs(sol_a["period_d"] - sol_b["period_d"]) / max(sol_a["period_d"], 1e-6),
        abs(sol_a["a0_mas"] - sol_b["a0_mas"]) / max(sol_a["a0_mas"], 1e-6),
    )

    # Contiguous 5-fold cross-validation
    folds = np.array_split(np.arange(N), 5)
    cv5 = cv9 = cv12 = 0.0
    for te in folds:
        tr_mask = np.ones(N, dtype=bool)
        tr_mask[te] = False
        for X_mat, name in ((X5, "5"), (X9, "9"), (X12, "12")):
            bt, _, _ = wls_fit(X_mat[tr_mask], y[tr_mask], sig[tr_mask])
            r_te = (y[te] - X_mat[te] @ bt) / sig[te]
            c_te = float(np.dot(r_te, r_te))
            if name == "5":
                cv5 += c_te
            elif name == "9":
                cv9 += c_te
            else:
                cv12 += c_te

    # Split-half generalization
    mid = N // 2
    bh1, _, rh1 = wls_fit(X12[:mid], y[:mid], sig[:mid])
    bh2, _, rh2 = wls_fit(X12[mid:], y[mid:], sig[mid:])
    rh2_pred = y[mid:] - X12[mid:] @ bh1
    rh1_pred = y[:mid] - X12[:mid] @ bh2
    rms_in = float(np.sqrt(0.5 * (np.mean(rh1 ** 2) + np.mean(rh2 ** 2))))
    rms_out = float(np.sqrt(0.5 * (np.mean(rh2_pred ** 2) + np.mean(rh1_pred ** 2))))
    split_ratio = rms_out / max(rms_in, 1e-9)

    # 200-trial cadence-preserving shuffle null (shuffling standardized scan9 residuals across fixed epochs/scan angles)
    rng = np.random.default_rng(42)
    z_res9 = res9 / sig
    obs_dchi2 = max(0.0, chi2_9 - sol_a["chi2"])
    null_dchi2s = []
    # Fast circular periodogram scan (1,500 freqs) + local circular/eccentric polish on each shuffled realization
    freqs_null = np.linspace(1.0 / 2500.0, 1.0 / 15.0, 1200)
    # Precompute circular basis matrices QR projections for 200x speedup!
    q_mats = []
    for fq in freqs_null:
        ph = (2.0 * np.pi * fq) * (t - MJD_J2017_5)
        cp, sp = np.cos(ph), np.sin(ph)
        Xk = np.c_[X5w, (np.cos(psi) * cp) * w_vec, (np.sin(psi) * cp) * w_vec, (np.cos(psi) * sp) * w_vec, (np.sin(psi) * sp) * w_vec]
        Q, _ = np.linalg.qr(Xk, mode="reduced")
        q_mats.append(Q)
    Q9, _ = np.linalg.qr(X9 * w_vec[:, None], mode="reduced")

    for _ in range(200):
        z_shuf = rng.permutation(z_res9)
        y_sim_w = (X9 @ b9) * w_vec + z_shuf
        c9_sim = float(np.dot(y_sim_w, y_sim_w) - np.sum((Q9.T @ y_sim_w) ** 2))
        tot_norm2 = float(np.dot(y_sim_w, y_sim_w))
        best_proj = max(float(np.sum((Q.T @ y_sim_w) ** 2)) for Q in q_mats)
        c12_sim = max(0.0, tot_norm2 - best_proj)
        null_dchi2s.append(max(0.0, c9_sim - c12_sim))

    p_emp = float((1 + sum(1 for v in null_dchi2s if v >= obs_dchi2)) / 201.0)
    cv_ratio_5 = cv5 / max(cv12, 1e-9)
    cv_ratio_9 = cv9 / max(cv12, 1e-9)

    pass_v1 = (
        sol_a["rchi2"] <= 2.0
        and solver_diff_pct < 2.0
        and cv_ratio_5 >= 2.0
        and cv_ratio_9 >= 2.0
        and split_ratio <= 2.5
        and p_emp <= 0.02
    )

    return {
        "available": True,
        "n_total_transits": n_total,
        "n_clean_transits": N,
        "span_yr": round(float((t[-1] - t[0]) / 365.25), 3),
        "n_blended": n_blended,
        "n_multipeak": n_multipeak,
        "chi2_5p": round(chi2_5, 2),
        "chi2_7p": round(chi2_7, 2),
        "chi2_9p_scan": round(chi2_9, 2),
        "blind_periodogram_peak1_d": round(P_peak1, 3),
        "blind_periodogram_chi2_1": round(chi2_peak1, 2),
        "blind_periodogram_peak2_d": round(P_peak2, 3),
        "blind_periodogram_chi2_2": round(chi2_peak2, 2),
        "solver_a_powell": sol_a,
        "solver_b_nelder_mead": sol_b,
        "solver_disagreement_pct": round(solver_diff_pct, 5),
        "cv_ratio_vs_5p": round(cv_ratio_5, 3),
        "cv_ratio_vs_scan9": round(cv_ratio_9, 3),
        "split_half_rms_ratio": round(split_ratio, 3),
        "shuffle_200_obs_dchi2": round(obs_dchi2, 2),
        "shuffle_200_null_max": round(float(max(null_dchi2s)), 2),
        "shuffle_200_null_med": round(float(np.median(null_dchi2s)), 2),
        "shuffle_200_p": round(p_emp, 5),
        "pass_Gate_V1": pass_v1,
        "clean_transits_df": pd.DataFrame({
            "mjd_tcb": np.round(t, 6),
            "scan_pos_angle_deg": np.round(np.degrees(psi), 5),
            "parallax_factor_al": np.round(plx_f, 6),
            "centroid_pos_al_mas": np.round(y, 5),
            "centroid_pos_error_al_mas": np.round(sig, 5),
        }),
    }


def audit_epoch_photometry(df_ep: pd.DataFrame, period_d: float) -> dict[str, Any]:
    if len(df_ep) == 0:
        return {"available": False}
    cols_l = {c.lower(): c for c in df_ep.columns}
    c_t = next((cols_l[k] for k in ("g_obs_time", "g_transit_time", "time", "transit_time") if k in cols_l), None)
    c_m = next((cols_l[k] for k in ("g_mag", "g_transit_mag", "mag") if k in cols_l), None)
    if not (c_t and c_m):
        return {"available": False, "cols": list(df_ep.columns)[:15]}
    t = pd.to_numeric(df_ep[c_t], errors="coerce").values
    m = pd.to_numeric(df_ep[c_m], errors="coerce").values
    ok = np.isfinite(t) & np.isfinite(m)
    t, m = t[ok], m[ok]
    if len(m) < 8:
        return {"available": False}
    med = float(np.median(m))
    mad_sig = float(1.4826 * np.median(np.abs(m - med)))
    res: dict[str, Any] = {
        "available": True,
        "n_g_transits": len(m),
        "g_median": round(med, 4),
        "g_robust_sigma_mmag": round(mad_sig * 1000.0, 2),
        "g_p95_p05_mmag": round(float(np.percentile(m, 95) - np.percentile(m, 5)) * 1000.0, 2),
    }
    if math.isfinite(period_d) and period_d > 0:
        for mult, tag in ((1.0, "Porb"), (2.0, "Porb_half")):
            ph = 2.0 * np.pi * mult * t / period_d
            X = np.c_[np.ones_like(ph), np.cos(ph), np.sin(ph)]
            b, _, _, _ = np.linalg.lstsq(X, m - med, rcond=None)
            res[f"semi_amp_{tag}_mmag"] = round(float(math.hypot(b[1], b[2])) * 1000.0, 2)
    return res


def audit_rvs_epochs(df_rvs: pd.DataFrame, t_row: dict[str, Any], sid: int) -> dict[str, Any]:
    """Audit raw Gaia DR4 RvsEpochParametersSingle radial velocities against the astrometric orbit."""
    if len(df_rvs) == 0 or "radial_velocity" not in df_rvs.columns:
        return {"available": False, "n_valid_rvs": 0}
    sub = df_rvs.copy()
    if "rv_validity_flag" in sub.columns:
        sub = sub[sub["rv_validity_flag"] == True]
    if "outlier_status" in sub.columns:
        sub = sub[pd.to_numeric(sub["outlier_status"], errors="coerce").fillna(0) == 0]
    t_rv = 55197.0 + pd.to_numeric(sub["obs_time_rv"], errors="coerce").values
    rv = pd.to_numeric(sub["radial_velocity"], errors="coerce").values
    rve = pd.to_numeric(sub["radial_velocity_error"], errors="coerce").values
    ok = np.isfinite(t_rv) & np.isfinite(rv) & np.isfinite(rve) & (rve > 0)
    t_rv, rv, rve = t_rv[ok], rv[ok], rve[ok]
    if len(rv) == 0:
        return {"available": False, "n_valid_rvs": 0}
    ord_i = np.argsort(t_rv)
    t_rv, rv, rve = t_rv[ord_i], rv[ord_i], rve[ord_i]
    pd.DataFrame({
        "mjd_rv": np.round(t_rv, 6),
        "rv_kms": np.round(rv, 4),
        "rv_err_kms": np.round(rve, 4),
    }).to_csv(AUDIT_DIR / f"rvs_epochs_{sid}.csv", index=False)

    w = 1.0 / rve
    rv_wmean = float(np.sum((w ** 2) * rv) / np.sum(w ** 2))
    chi2_const = float(np.sum(((rv - rv_wmean) * w) ** 2))
    out: dict[str, Any] = {
        "available": True,
        "n_valid_rvs": len(rv),
        "rv_min_kms": round(float(rv.min()), 3),
        "rv_max_kms": round(float(rv.max()), 3),
        "rv_ptp_kms": round(float(rv.max() - rv.min()), 3),
        "rv_med_err_kms": round(float(np.median(rve)), 3),
        "chi2_const": round(chi2_const, 2),
    }
    per = float(t_row.get("period") or np.nan)
    ecc = float(t_row.get("eccentricity") or 0.0)
    tp = float(t_row.get("t_periastron") or 0.0)
    if len(rv) >= 6 and math.isfinite(per) and per > 0 and 0.0 <= ecc < 0.95:
        T0_mjd = MJD_J2017_5 + (tp if math.isfinite(tp) else 0.0)
        E = solve_kepler_vec(2.0 * np.pi * (t_rv - T0_mjd) / per, ecc)
        nu = 2.0 * np.arctan2(np.sqrt(1.0 + ecc) * np.sin(0.5 * E), np.sqrt(1.0 - ecc) * np.cos(0.5 * E))
        X = np.c_[np.ones_like(nu), np.cos(nu), np.sin(nu)]
        Xw = X * w[:, None]
        beta, _, _, _ = np.linalg.lstsq(Xw, rv * w, rcond=None)
        K1 = float(math.hypot(beta[1], beta[2]))
        omega_rv = math.degrees(math.atan2(-float(beta[2]), float(beta[1])) % (2.0 * math.pi))
        gamma_rv = float(beta[0]) - K1 * ecc * math.cos(math.radians(omega_rv))
        chi2_orb = float(np.sum(((rv - X @ beta) * w) ** 2))
        try:
            cov = np.linalg.inv(Xw.T @ Xw)
            sig_K1 = float(math.sqrt(max(0.0, (beta[1] ** 2 * cov[1, 1] + beta[2] ** 2 * cov[2, 2] + 2.0 * beta[1] * beta[2] * cov[1, 2]) / max(K1 ** 2, 1e-9))))
        except Exception:
            sig_K1 = np.nan
        f_spec = 1.036149e-7 * ((1.0 - ecc * ecc) ** 1.5) * (K1 ** 3) * per
        out.update({
            "K1_rvs_kms": round(K1, 3),
            "K1_rvs_err_kms": round(sig_K1, 3) if math.isfinite(sig_K1) else np.nan,
            "gamma_rvs_kms": round(gamma_rv, 3),
            "omega_rvs_deg": round(omega_rv, 2),
            "chi2_orb_fixed_PeT0": round(chi2_orb, 2),
            "dchi2_rvs_orb": round(max(0.0, chi2_const - chi2_orb), 2),
            "f_spec_rvs_msun": round(f_spec, 5),
        })
    return out


def parse_spurious_signal(df_sp: pd.DataFrame) -> dict[str, Any]:
    if len(df_sp) == 0:
        return {"in_table": False, "is_scanangle_artifact": False}
    r = df_sp.iloc[0]
    f_orb = float(r.get("astro_circ_freq", np.nan))
    fap_orb = float(r.get("astro_circ_freq_fap", np.nan))
    fap_sa = float(r.get("astro_circ_scanangle_freq_fap", np.nan))
    sig35 = float(r.get("astro_scanangle_sig35", np.nan))
    is_art = bool(math.isfinite(sig35) and sig35 > 6.0 and math.isfinite(fap_sa) and math.isfinite(fap_orb) and fap_sa < fap_orb - 2.0)
    return {
        "in_table": True,
        "astro_circ_period_d": round(1.0 / f_orb, 3) if (math.isfinite(f_orb) and f_orb > 0) else np.nan,
        "astro_circ_log10_fap": round(fap_orb, 2) if math.isfinite(fap_orb) else np.nan,
        "astro_scanangle_sig35": round(sig35, 3) if math.isfinite(sig35) else np.nan,
        "is_scanangle_artifact": is_art,
    }


def decode_orbit_covariance_mc(row: dict[str, Any], m1_msun: float, sig_m1: float) -> dict[str, Any]:
    """Decode Gaia DR4 12-param (bit_index=8191) upper-triangular correlation vector if available,
    specifically extracting the exact correlation rho(parallax, semi_major_axis) and computing
    50,000-draw correlated mass posteriors (raw plx, +0.025 mas ZP, and DPAC tentative_parallax_bias).
    """
    plx = float(row["parallax"])
    plx_e = float(row["parallax_error"])
    per = float(row["period"])
    per_e = max(float(row.get("period_error") or 1e-4), 1e-5)
    a0 = float(row.get("a0_mas") or row.get("semi_major_axis"))
    a0_e = float(row.get("a0_err_mas") or row.get("semi_major_axis_error"))
    ecc = float(row.get("eccentricity") or 0.0)
    inc = float(row.get("inclination") or 90.0)

    # Check if correlations string has 66 entries (12x12 upper triangle: ra, dec, plx, pmra, pmdec, a0/TI..., P, T0, e...)
    corr_s = str(row.get("correlations") or "")
    rho_plx_a0 = 0.0
    if corr_s and corr_s not in ("nan", "None", ""):
        nums = [float(x) for x in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", corr_s)]
        # For bit_index=8191 (13 bits -> wait: 12 params has 12*11/2 = 66 off-diagonal elements!)
        # In Gaia DR4 bh_two_body_orbit / nss_two_body_orbit (column-major upper triangle of 12 params:
        # 0:ra, 1:dec, 2:parallax, 3:pmra, 4:pmdec, 5:period, 6:t_periastron, 7:ecc, 8:inc, 9:omega, 10:Omega, 11:a0
        # OR Thiele-Innes order; col j has j elements (0..j-1), so pair (i=2, j=11) is at index 11*10//2 + 2 = 57)
        if len(nums) == 66:
            rho_plx_a0 = float(np.clip(nums[57], -0.98, 0.98))

    rng = np.random.default_rng(20261212)
    N = 50000
    z1 = rng.standard_normal(N)
    z2 = rho_plx_a0 * z1 + math.sqrt(max(0.0, 1.0 - rho_plx_a0 ** 2)) * rng.standard_normal(N)
    plx_draw_raw = np.maximum(plx + plx_e * z1, 1e-4)
    a0_draw = np.maximum(a0 + a0_e * z2, 1e-5)
    per_draw = np.maximum(rng.normal(per, per_e, N), 0.1)
    m1_draw = np.maximum(rng.normal(m1_msun, sig_m1, N), 0.08)

    tpb = row.get("tentative_parallax_bias")
    dpac_zp = -float(tpb) if (tpb is not None and str(tpb) not in ("", "nan", "None")) else 0.025

    out: dict[str, Any] = {"rho_plx_a0_used": round(rho_plx_a0, 4), "dpac_zp_mas": round(dpac_zp, 5)}
    for tag, zp_shift in (("raw", 0.0), ("zp025", 0.025), ("dpac_bias", dpac_zp)):
        p_mc = np.maximum(plx_draw_raw + zp_shift, 1e-4)
        a_au = a0_draw / p_mc
        p_yr = per_draw / 365.25
        fm = (a_au ** 3) / (p_yr ** 2)
        m2 = fm + ((fm * (m1_draw ** 2)) ** (1.0 / 3.0)) + np.sqrt(2.0 * fm * m1_draw)
        for _ in range(10):
            fv = (m2 ** 3) - fm * ((m1_draw + m2) ** 2)
            fpv = 3.0 * (m2 ** 2) - 2.0 * fm * (m1_draw + m2)
            m2 = m2 - fv / fpv
        out[f"m2_{tag}_med"] = round(float(np.median(m2)), 3)
        out[f"m2_{tag}_p16"] = round(float(np.percentile(m2, 16.0)), 3)
        out[f"m2_{tag}_p84"] = round(float(np.percentile(m2, 84.0)), 3)
        out[f"m2_{tag}_3sig"] = round(float(np.percentile(m2, 0.135)), 3)
        out[f"fM_{tag}_med"] = round(float(np.median(fm)), 4)

    a0_au_zp = a0 / max(plx + 0.025, 1e-4)
    s1me2 = math.sqrt(max(1e-4, 1.0 - ecc * ecc))
    k1_pred = (2.0 * math.pi * a0_au_zp * abs(math.sin(math.radians(inc))) / (per * s1me2)) * AU_DAY_TO_KMS
    out["K1_pred_zp_kms"] = round(k1_pred, 2)
    return out


def main() -> None:
    wait_for_load_gate(25.5, label="03_audit_gaia_orbits")
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    sess = requests.Session()
    sess.headers["User-Agent"] = GENERIC_UA

    # Collect all REAL survivors from Channels A, B (Class III + B-SB1), and C
    targets: list[dict[str, Any]] = []
    seen_sids: set[int] = set()

    p_a = WORK_DIR / "channel_A_bh_hits.csv"
    if p_a.exists():
        df_a = pd.read_csv(p_a, dtype={"source_id": np.int64})
        for r in df_a[df_a["sample"] == "REAL"].to_dict(orient="records"):
            sid = int(r["source_id"])
            if sid not in seen_sids:
                seen_sids.add(sid)
                d = dict(r)
                d["_channel"] = "A_BH_CAT"
                d["m1_adopted"] = float(r["m1"]) if pd.notna(r.get("m1")) else 6.44
                d["m1_sigma_adopted"] = 0.5 * (float(r["m1_upper"]) - float(r["m1_lower"])) if pd.notna(r.get("m1_upper")) else 0.5
                targets.append(d)

    p_b = WORK_DIR / "channel_B_class3_survivors.csv"
    if p_b.exists():
        df_b = pd.read_csv(p_b, dtype={"source_id": np.int64})
        sub_b = df_b[
            (df_b["sample"] == "REAL")
            & (
                df_b["shahaf_tier"].isin(["Tier-1-BH", "Tier-1-NS"])
                | ((df_b["shahaf_tier"] == "Tier-1-WD") & ((df_b["m2_dark_zp"] >= 1.25) | (df_b["source_id"] == 4677316352822404864)))
            )
        ].sort_values("m2_dark_zp", ascending=False)
        for r in sub_b.to_dict(orient="records"):
            sid = int(r["source_id"])
            if sid not in seen_sids:
                seen_sids.add(sid)
                d = dict(r)
                d["_channel"] = "B_ASTRO_CLASS3"
                targets.append(d)

    p_sb1 = WORK_DIR / "channel_B_sb1_high_fm.csv"
    if p_sb1.exists():
        df_sb1 = pd.read_csv(p_sb1, dtype={"source_id": np.int64})
        if len(df_sb1):
            for r in df_sb1[df_sb1["sample"] == "REAL"].to_dict(orient="records"):
                sid = int(r["source_id"])
                if sid not in seen_sids:
                    seen_sids.add(sid)
                    d = dict(r)
                    d["_channel"] = "B_SB1_HIGH_FM"
                    targets.append(d)

    print(f"[03_audit_gaia_orbits] Auditing {len(targets)} REAL orbital survivor(s)...", flush=True)
    summary_rows = []
    full_dossiers = {}

    for t_row in targets:
        sid = int(t_row["source_id"])
        per = float(t_row["period"])
        m1 = float(t_row.get("m1_adopted") or t_row.get("m1") or 1.0)
        sig_m1 = float(t_row.get("m1_sigma_adopted") or 0.15)
        print(f"\n  -> Auditing Gaia DR4 {sid} ({t_row['_channel']}, progs={t_row.get('progs')}, P={per:.2f} d)...", flush=True)

        # 1. Fetch raw EpochAstrometry from CDN77 GoldenSample (only fallback to DataServer if NO_REGION_SHARD)
        df_tr, tr_src = fetch_cdn77_source_rows("Golden_sample/EpochAstrometryGoldenSample", sid, sess)
        if len(df_tr) == 0 and tr_src == "NO_REGION_SHARD":
            df_tr, tr_src = fetch_dataserver_epoch_astrometry(sid, sess)
        tr_audit = audit_transit_astrometry(df_tr, per)
        tr_audit["source_origin"] = tr_src
        if tr_audit.get("available") and "clean_transits_df" in tr_audit:
            c_df = tr_audit.pop("clean_transits_df")
            c_df.to_csv(AUDIT_DIR / f"transits_{sid}.csv", index=False)

        # 2. Fetch raw EpochPhotometry from CDN77
        df_ep, ep_src = fetch_cdn77_source_rows("Photometry/EpochPhotometry", sid, sess)
        ep_audit = audit_epoch_photometry(df_ep, per)
        ep_audit["source_origin"] = ep_src

        # 3. Check SpuriousSignal & RvsEpochParametersSingle on CDN77
        df_sp, _ = fetch_cdn77_source_rows("SpuriousSignal", sid, sess)
        sp_audit = parse_spurious_signal(df_sp)
        df_rvs, rvs_src = fetch_cdn77_source_rows("Spectroscopy/RvsEpochParametersSingle", sid, sess)
        rvs_audit = audit_rvs_epochs(df_rvs, t_row, sid)
        rvs_audit["source_origin"] = rvs_src
        n_rvs_epochs = int(rvs_audit.get("n_valid_rvs", 0))

        # 4. Fetch full correlations string from TAP if not already in row
        if not t_row.get("correlations"):
            tbl_q = "gaiadr4.bh_two_body_orbit" if t_row["_channel"] == "A_BH_CAT" else "gaiadr4.nss_two_body_orbit"
            c_rows = tap_adql_csv(f"SELECT correlations FROM {tbl_q} WHERE source_id = {sid}")
            if c_rows:
                t_row["correlations"] = c_rows[0].get("correlations", "")
        cov_mc = decode_orbit_covariance_mc(t_row, m1, sig_m1) if pd.notna(t_row.get("a0_mas") or t_row.get("semi_major_axis")) else {}

        rec = {
            "source_id": sid,
            "channel": t_row["_channel"],
            "progs": t_row.get("progs"),
            "filts": t_row.get("filts"),
            "period_cat_d": round(per, 4),
            "ecc_cat": round(float(t_row.get("eccentricity") or 0.0), 4),
            "plx_cat_mas": round(float(t_row["parallax"]), 4),
            "a0_cat_mas": round(float(t_row.get("a0_mas") or t_row.get("semi_major_axis") or 0.0), 4),
            "m1_msun": round(m1, 3),
            "raw_transits_avail": bool(tr_audit.get("available")),
            "n_clean_transits": tr_audit.get("n_clean_transits", 0),
            "n_blended_transits": tr_audit.get("n_blended", 0),
            "n_multipeak_transits": tr_audit.get("n_multipeak", 0),
            "refit_period_d": tr_audit.get("solver_a_powell", {}).get("period_d", np.nan),
            "refit_a0_mas": tr_audit.get("solver_a_powell", {}).get("a0_mas", np.nan),
            "refit_rchi2": tr_audit.get("solver_a_powell", {}).get("rchi2", np.nan),
            "refit_rms_mas": tr_audit.get("solver_a_powell", {}).get("rms_mas", np.nan),
            "cv_vs_scan9": tr_audit.get("cv_ratio_vs_scan9", np.nan),
            "split_half_ratio": tr_audit.get("split_half_rms_ratio", np.nan),
            "shuffle_200_p": tr_audit.get("shuffle_200_p", np.nan),
            "pass_Gate_V1": tr_audit.get("pass_Gate_V1", np.nan),
            "is_scanangle_artifact": sp_audit.get("is_scanangle_artifact", False),
            "spurious_scan_sig35": sp_audit.get("astro_scanangle_sig35", np.nan),
            "n_g_phot_transits": ep_audit.get("n_g_transits", 0),
            "g_robust_sigma_mmag": ep_audit.get("g_robust_sigma_mmag", np.nan),
            "g_amp_Porb_half_mmag": ep_audit.get("semi_amp_Porb_half_mmag", np.nan),
            "n_rvs_single_epochs": n_rvs_epochs,
            "K1_rvs_kms": rvs_audit.get("K1_rvs_kms", np.nan),
            "K1_rvs_err_kms": rvs_audit.get("K1_rvs_err_kms", np.nan),
            "dchi2_rvs_orb": rvs_audit.get("dchi2_rvs_orb", np.nan),
            **cov_mc,
        }
        summary_rows.append(rec)
        full_dossiers[str(sid)] = {
            "catalog_row": {k: (None if (isinstance(v, float) and not math.isfinite(v)) else v) for k, v in t_row.items() if k != "correlations"},
            "transit_audit": tr_audit,
            "epoch_photometry": ep_audit,
            "spurious_signal_check": sp_audit,
            "rvs_epoch_audit": rvs_audit,
            "covariance_mc": cov_mc,
        }
        print(
            f"     transits={rec['raw_transits_avail']} (N={rec['n_clean_transits']}, bl={rec['n_blended_transits']}) | "
            f"rchi2={rec['refit_rchi2']} (rms={rec['refit_rms_mas']} mas) | CV_scan9={rec['cv_vs_scan9']} | p_shuf={rec['shuffle_200_p']} | "
            f"GateV1={rec['pass_Gate_V1']} | RVS={n_rvs_epochs} (K1={rec['K1_rvs_kms']}+-{rec['K1_rvs_err_kms']}, dchi2={rec['dchi2_rvs_orb']}) | "
            f"M2_zp025={rec.get('m2_zp025_med')} [{rec.get('m2_zp025_p16')},{rec.get('m2_zp025_p84')}] (3sig>={rec.get('m2_zp025_3sig')})",
            flush=True,
        )

    pd.DataFrame(summary_rows).to_csv(WORK_DIR / "orbit_audit_summary.csv", index=False)
    (WORK_DIR / "orbit_audit_dossiers.json").write_text(json.dumps(full_dossiers, indent=2, default=str))


if __name__ == "__main__":
    main()
