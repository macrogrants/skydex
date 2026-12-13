#!/usr/bin/env python3
"""Shared Roman WFI pixel, local Gaia-DR4 astrometric registration, CRDS ePSF,
and 2D AGN-core + host-galaxy decomposition library for `bh_agn_offset`.

Zero 207 MB L2 file downloads: extracts 65x65 px stamps directly via HTTP byte-range
requests on lz4 sub-blocks of L2 `_cal.asdf` and L3 `_coadd.asdf`.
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
import struct
import threading
import time
from typing import Any

import lz4.block
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests
from scipy import ndimage, optimize, signal

HERE = pathlib.Path(__file__).resolve().parent
MODULE_DIR = HERE.parent
ROOT = MODULE_DIR.parents[1]
WORK = MODULE_DIR / "work"
PSF_CACHE_DIR = WORK / "crds_psf"
READONLY_PSF_DIR = ROOT / "work" / "qsopair" / "crds"
L4_MEM_LIMIT = 48

BUCKET = "https://stpubdata.s3.amazonaws.com/"
CRDS_URL = "https://roman-crds.stsci.edu/unchecked_get/references/roman/"
UA = {"User-Agent": "roman-agy-research/1.0"}
CHUNK_BYTES = 4 * 1024 * 1024

_tls = threading.local()


def get_session() -> requests.Session:
    s = getattr(_tls, "s", None)
    if s is None:
        s = requests.Session()
        s.headers.update(UA)
        _tls.s = s
    return s


def http_range(key: str, start: int | None = None, end: int | None = None, suffix: int | None = None, retries: int = 5, timeout: int = 90) -> bytes:
    hdr = {"Range": f"bytes=-{suffix}"} if suffix is not None else {"Range": f"bytes={start}-{end}"}
    last_err = None
    for a in range(retries):
        try:
            r = get_session().get(BUCKET + key.lstrip("/"), headers=hdr, timeout=timeout)
            if r.status_code == 404:
                raise FileNotFoundError(key)
            if r.status_code not in (200, 206):
                raise IOError(f"HTTP {r.status_code} for {key}")
            return r.content
        except FileNotFoundError:
            raise
        except Exception as exc:
            last_err = exc
            time.sleep(1.0 * (a + 1))
    raise RuntimeError(f"Range fetch failed for {key}: {last_err}")


def http_get_bytes(url_or_key: str, retries: int = 4, timeout: int = 120) -> bytes:
    url = url_or_key if url_or_key.startswith("http") else (BUCKET + url_or_key.lstrip("/"))
    last_err = None
    for a in range(retries):
        try:
            r = get_session().get(url, timeout=timeout)
            if r.status_code == 404:
                raise FileNotFoundError(url)
            r.raise_for_status()
            return r.content
        except FileNotFoundError:
            raise
        except Exception as exc:
            last_err = exc
            time.sleep(1.2 * (a + 1))
    raise RuntimeError(f"GET failed for {url}: {last_err}")


def tan_offsets_arcsec(ra, dec, ra0: float, dec0: float) -> tuple[np.ndarray, np.ndarray]:
    """Gnomonic tangent-plane offsets (xi = +East, eta = +North) in arcsec from (ra0, dec0)."""
    ra_r = np.radians(np.asarray(ra, dtype=float))
    dec_r = np.radians(np.asarray(dec, dtype=float))
    ra0_r, dec0_r = math.radians(float(ra0)), math.radians(float(dec0))
    c = np.sin(dec0_r) * np.sin(dec_r) + np.cos(dec0_r) * np.cos(dec_r) * np.cos(ra_r - ra0_r)
    xi = np.degrees(np.cos(dec_r) * np.sin(ra_r - ra0_r) / c) * 3600.0
    eta = np.degrees((np.cos(dec0_r) * np.sin(dec_r) - np.sin(dec0_r) * np.cos(dec_r) * np.cos(ra_r - ra0_r)) / c) * 3600.0
    return xi, eta


def tan_to_radec(xi_arcsec, eta_arcsec, ra0: float, dec0: float) -> tuple[float, float]:
    """Inverse gnomonic tangent-plane offset (arcsec) -> ICRS (ra_deg, dec_deg)."""
    x = math.radians(float(xi_arcsec) / 3600.0)
    y = math.radians(float(eta_arcsec) / 3600.0)
    ra0_r, dec0_r = math.radians(float(ra0)), math.radians(float(dec0))
    rho = math.hypot(x, y)
    if rho < 1e-14:
        return float(ra0) % 360.0, float(dec0)
    c = math.atan(rho)
    sc, cc = math.sin(c), math.cos(c)
    dec_r = math.asin(cc * math.sin(dec0_r) + (y * sc * math.cos(dec0_r)) / rho)
    ra_r = ra0_r + math.atan2(x * sc, rho * math.cos(dec0_r) * cc - y * math.sin(dec0_r) * sc)
    return math.degrees(ra_r) % 360.0, math.degrees(dec_r)


def _poly_design(u: np.ndarray, v: np.ndarray, order: int) -> np.ndarray:
    return np.stack([u ** i * v ** j for i in range(order + 1) for j in range(order + 1 - i)], axis=1)


class DetectorWCSMapper:
    """Bi-directional detector (x, y) <-> ICRS (ra, dec) polynomial + local Gaia DR4 astrometric tie."""

    def __init__(self, l4_df: pd.DataFrame | None = None, gwcs_obj: Any = None):
        self.ok = False
        self.gwcs = gwcs_obj
        self.tie_n = 0
        self.tie_rms_arcsec = float("nan")
        self.tie_aff_xi = np.array([0.0, 1.0, 0.0])  # d_xi_corr = a0 + (a1-1)*xi + a2*eta
        self.tie_aff_eta = np.array([0.0, 0.0, 1.0])
        self.has_affine_tie = False

        if l4_df is not None and len(l4_df) >= 10:
            xc = "x_psf" if "x_psf" in l4_df.columns else "x_centroid"
            yc = "y_psf" if "y_psf" in l4_df.columns else "y_centroid"
            rc = "ra_psf" if "ra_psf" in l4_df.columns else "ra_centroid"
            dc = "dec_psf" if "dec_psf" in l4_df.columns else "dec_centroid"
            fc = "psf_flux" if "psf_flux" in l4_df.columns else "aper04_flux"
            ec = "psf_flux_err" if "psf_flux_err" in l4_df.columns else "aper04_flux_err"
            snr = l4_df[fc].astype(float) / np.maximum(l4_df[ec].astype(float), 1e-6)
            m = np.isfinite(l4_df[xc]) & np.isfinite(l4_df[yc]) & np.isfinite(l4_df[rc]) & np.isfinite(l4_df[dc]) & (snr > 15.0)
            c = l4_df[m]
            if len(c) >= 10:
                self.ra0 = float(c[rc].median())
                self.dec0 = float(c[dc].median())
                self.order = 4 if len(c) >= 120 else (3 if len(c) >= 40 else 1)
                xi, eta = tan_offsets_arcsec(c[rc].values, c[dc].values, self.ra0, self.dec0)
                A_sky = _poly_design(xi / 250.0, eta / 250.0, self.order)
                self.cx = np.linalg.lstsq(A_sky, c[xc].values.astype(float), rcond=None)[0]
                self.cy = np.linalg.lstsq(A_sky, c[yc].values.astype(float), rcond=None)[0]

                ux = (c[xc].values.astype(float) - 2044.0) / 2044.0
                uy = (c[yc].values.astype(float) - 2044.0) / 2044.0
                A_pix = _poly_design(ux, uy, self.order)
                self.c_xi = np.linalg.lstsq(A_pix, xi, rcond=None)[0]
                self.c_eta = np.linalg.lstsq(A_pix, eta, rcond=None)[0]
                self.ok = True
        elif gwcs_obj is not None:
            ra_c, dec_c = gwcs_obj.pixel_to_world_values(2044.0, 2044.0)
            self.ra0 = float(ra_c)
            self.dec0 = float(dec_c)
            self.ok = True

    def radec_to_xy_raw(self, ra, dec) -> tuple[np.ndarray, np.ndarray]:
        if self.gwcs is not None and not hasattr(self, "cx"):
            x, y = self.gwcs.world_to_pixel_values(ra, dec)
            return np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
        xi, eta = tan_offsets_arcsec(np.atleast_1d(ra), np.atleast_1d(dec), self.ra0, self.dec0)
        A = _poly_design(xi / 250.0, eta / 250.0, self.order)
        return A @ self.cx, A @ self.cy

    def xy_to_tan_raw(self, x, y) -> tuple[np.ndarray, np.ndarray]:
        x_a = np.atleast_1d(np.asarray(x, float))
        y_a = np.atleast_1d(np.asarray(y, float))
        if self.gwcs is not None and not hasattr(self, "c_xi"):
            ra, dec = self.gwcs.pixel_to_world_values(x_a, y_a)
            return tan_offsets_arcsec(ra, dec, self.ra0, self.dec0)
        A = _poly_design((x_a - 2044.0) / 2044.0, (y_a - 2044.0) / 2044.0, self.order)
        return A @ self.c_xi, A @ self.c_eta

    def fit_gaia_dr4_tie(self, l4_df: pd.DataFrame, gaia_stars_df: pd.DataFrame, match_rad_arcsec: float = 0.40) -> dict[str, Any]:
        """Fit local Roman -> Gaia DR4 (epoch 2026.82) astrometric correction and compute LOO 2D RMS."""
        if not self.ok or gaia_stars_df is None or len(gaia_stars_df) == 0 or l4_df is None or len(l4_df) == 0:
            return {"n_tie": 0, "tie_rms_arcsec": float("nan"), "mode": "none"}

        xc = "x_psf" if "x_psf" in l4_df.columns else "x_centroid"
        yc = "y_psf" if "y_psf" in l4_df.columns else "y_centroid"
        fc = "psf_flux" if "psf_flux" in l4_df.columns else "aper04_flux"
        ec = "psf_flux_err" if "psf_flux_err" in l4_df.columns else "aper04_flux_err"
        snr = l4_df[fc].astype(float) / np.maximum(l4_df[ec].astype(float), 1e-6)
        good = np.isfinite(l4_df[xc]) & np.isfinite(l4_df[yc]) & (snr >= 25.0) & (snr <= 4000.0)
        if "is_extended" in l4_df.columns:
            good &= ~l4_df["is_extended"].astype(bool)
        cat = l4_df[good]
        if len(cat) < 4:
            return {"n_tie": 0, "tie_rms_arcsec": float("nan"), "mode": "too_few_l4_stars"}

        xi_r, eta_r = self.xy_to_tan_raw(cat[xc].values, cat[yc].values)
        xi_g, eta_g = tan_offsets_arcsec(gaia_stars_df["ra_2026"].values, gaia_stars_df["dec_2026"].values, self.ra0, self.dec0)
        # Restrict Gaia stars near detector (~500 arcsec)
        near = (np.abs(xi_g) < 450.0) & (np.abs(eta_g) < 450.0)
        if near.sum() < 4:
            return {"n_tie": 0, "tie_rms_arcsec": float("nan"), "mode": "too_few_gaia_stars"}
        xi_g, eta_g = xi_g[near], eta_g[near]

        # Nearest-neighbor cross-match in tangent plane
        dx = xi_g[:, None] - xi_r[None, :]
        dy = eta_g[:, None] - eta_r[None, :]
        d2 = dx * dx + dy * dy
        j_best = np.argmin(d2, axis=1)
        d_min = np.sqrt(d2[np.arange(len(xi_g)), j_best])
        m = d_min <= match_rad_arcsec
        if m.sum() < 4:
            return {"n_tie": int(m.sum()), "tie_rms_arcsec": float("nan"), "mode": "too_few_matches"}

        xr_m, yr_m = xi_r[j_best[m]], eta_r[j_best[m]]
        xg_m, yg_m = xi_g[m], eta_g[m]

        # Iterative 3-sigma clip
        for _ in range(2):
            dxi = xg_m - xr_m
            deta = yg_m - yr_m
            dr = np.hypot(dxi - np.median(dxi), deta - np.median(deta))
            mad = max(1.4826 * float(np.median(dr)), 0.004)
            keep = dr <= 3.0 * mad
            if keep.sum() < 4:
                break
            xr_m, yr_m, xg_m, yg_m = xr_m[keep], yr_m[keep], xg_m[keep], yg_m[keep]

        n_m = len(xr_m)
        self.tie_n = n_m
        if n_m >= 10:
            X = np.c_[np.ones(n_m), xr_m / 200.0, yr_m / 200.0]
            c_xi = np.linalg.lstsq(X, xg_m, rcond=None)[0]
            c_eta = np.linalg.lstsq(X, yg_m, rcond=None)[0]
            # Leave-one-out residuals via hat matrix H_ii
            XtX_inv = np.linalg.pinv(X.T @ X)
            h_diag = np.clip(np.sum((X @ XtX_inv) * X, axis=1), 0.0, 0.9)
            res_xi = (xg_m - X @ c_xi) / (1.0 - h_diag)
            res_eta = (yg_m - X @ c_eta) / (1.0 - h_diag)
            self.tie_aff_xi = c_xi
            self.tie_aff_eta = c_eta
            self.has_affine_tie = True
            mode = "affine_6param"
        else:
            med_dxi = float(np.median(xg_m - xr_m))
            med_deta = float(np.median(yg_m - yr_m))
            self.tie_aff_xi = np.array([med_dxi, 200.0, 0.0])
            self.tie_aff_eta = np.array([med_deta, 0.0, 200.0])
            self.has_affine_tie = True
            res_xi = (xg_m - xr_m) - med_dxi
            res_eta = (yg_m - yr_m) - med_deta
            mode = "median_shift"

        loo_dr = np.hypot(res_xi, res_eta)
        self.tie_rms_arcsec = float(1.4826 * np.median(loo_dr))
        return {
            "n_tie": n_m,
            "tie_rms_arcsec": round(self.tie_rms_arcsec, 5),
            "raw_med_offset_arcsec": round(float(np.hypot(np.median(xg_m - xr_m), np.median(yg_m - yr_m))), 5),
            "mode": mode,
        }

    def xy_to_radec(self, x: float, y: float) -> tuple[float, float]:
        xi_r, eta_r = self.xy_to_tan_raw(x, y)
        xi_v, eta_v = float(xi_r[0]), float(eta_r[0])
        if self.has_affine_tie:
            v = np.array([1.0, xi_v / 200.0, eta_v / 200.0])
            xi_v = float(v @ self.tie_aff_xi)
            eta_v = float(v @ self.tie_aff_eta)
        return tan_to_radec(xi_v, eta_v, self.ra0, self.dec0)

    def radec_to_xy(self, ra: float, dec: float) -> tuple[float, float]:
        xi_g, eta_g = tan_offsets_arcsec(ra, dec, self.ra0, self.dec0)
        xi_v, eta_v = float(np.asarray(xi_g).ravel()[0]), float(np.asarray(eta_g).ravel()[0])
        if self.has_affine_tie:
            # Invert 2x2 affine: [xi_g; eta_g] = [a0; b0] + M * [xi_r/200; eta_r/200]
            M = np.array([[self.tie_aff_xi[1], self.tie_aff_xi[2]], [self.tie_aff_eta[1], self.tie_aff_eta[2]]]) / 200.0
            rhs = np.array([xi_v - self.tie_aff_xi[0], eta_v - self.tie_aff_eta[0]])
            xi_r, eta_r = np.linalg.solve(M, rhs)
            ra_raw, dec_raw = tan_to_radec(float(xi_r), float(eta_r), self.ra0, self.dec0)
            x, y = self.radec_to_xy_raw(ra_raw, dec_raw)
            return float(x[0]), float(y[0])
        x, y = self.radec_to_xy_raw(ra, dec)
        return float(x[0]), float(y[0])

    def local_jacobian(self, x: float, y: float) -> np.ndarray:
        """2x2 matrix J = [[dE/dx, dE/dy], [dN/dx, dN/dy]] in arcsec/pixel at (x, y)."""
        ra0, dec0 = self.xy_to_radec(x, y)
        rax, decx = self.xy_to_radec(x + 1.0, y)
        ray, decy = self.xy_to_radec(x, y + 1.0)
        ex, nx = tan_offsets_arcsec(rax, decx, ra0, dec0)
        ey, ny = tan_offsets_arcsec(ray, decy, ra0, dec0)
        return np.array([[float(np.ravel(ex)[0]), float(np.ravel(ey)[0])], [float(np.ravel(nx)[0]), float(np.ravel(ny)[0])]])


class RemoteL2Cal:
    """Lazy HTTP byte-range reader for Roman L2 `_cal.asdf` (zero full-file downloads)."""

    def __init__(self, prog: int, exp: str, det: str, filt: str):
        self.key = f"roman/public/{int(prog):04d}/L2/{exp}_{det.lower()}_{filt.lower()}_cal.asdf"
        head = http_range(self.key, 0, 220000)
        i = head.find(b"\xd3BLK")
        tail = http_range(self.key, suffix=4096)
        j = tail.find(b"#ASDF BLOCK INDEX")
        self.offs = [int(v) for v in re.findall(rb"\n- (\d+)", tail[j:])]
        if i < 0:
            head = http_range(self.key, 0, self.offs[0] + 3)
            i = self.offs[0]
        y = head[:i].decode("utf-8", "replace")
        self.yaml = y
        self.src = {}
        self.dt = {}
        self.shape = {}
        for nm in ("data", "dq", "err"):
            m = re.search(rf"\n  {nm}: !core/ndarray-1\.\d\.\d\n((?:    .*\n)+)", y)
            if m:
                g = m.group(1)
                self.src[nm] = int(re.search(r"source: (\d+)", g).group(1))
                self.dt[nm] = re.search(r"datatype: (\w+)", g).group(1)
                self.shape[nm] = [int(v) for v in re.search(r"shape: \[([\d, ]+)\]", g).group(1).split(",")]
        self.conv = float(re.search(r"conversion_megajanskys: ([-\d.eE+]+)", y).group(1))
        self.parea = float(re.search(r"pixel_area: ([-\d.eE+]+)", y).group(1))
        self.njy_per_dn = self.conv * self.parea * 1e15
        m_epsf = re.search(r"epsf: (\S+)", y)
        self.epsf_name = m_epsf.group(1).strip("'\"") if m_epsf else None
        self._hdr: dict[str, Any] = {}
        self._chain: dict[str, Any] = {}

    def _block(self, nm: str):
        if nm not in self._hdr:
            off = self.offs[self.src[nm]]
            b = http_range(self.key, off, off + 53)
            assert b[:4] == b"\xd3BLK", f"bad block magic in {self.key}"
            hs = struct.unpack(">H", b[4:6])[0]
            flags, comp, alloc, used, datasz = struct.unpack(">I4sQQQ", b[6:38])
            self._hdr[nm] = (off + 6 + hs, comp.rstrip(b"\x00"), used, datasz)
        return self._hdr[nm]

    def rows(self, nm: str, y0: int, y1: int) -> np.ndarray:
        start, comp, used, datasz = self._block(nm)
        dt = np.dtype(self.dt[nm]).newbyteorder("<")
        isz = dt.itemsize
        ny, nx = self.shape[nm]
        y0 = max(0, int(y0))
        y1 = min(ny - 1, int(y1))
        b0, b1 = y0 * nx * isz, (y1 + 1) * nx * isz
        if comp != b"lz4":
            raw = http_range(self.key, start + b0, start + b1 - 1)
            return np.frombuffer(raw, dt).reshape(y1 - y0 + 1, nx)
        k0, k1 = b0 // CHUNK_BYTES, (b1 - 1) // CHUNK_BYTES
        ch = self._chain.setdefault(nm, {0: start})
        lens = self._chain.setdefault(nm + "_len", {})
        cache = self._chain.setdefault(nm + "_cache", {})
        k = max(ch)
        while k <= k1:
            if k not in lens:
                lens[k] = struct.unpack(">I", http_range(self.key, ch[k], ch[k] + 3))[0]
            ch[k + 1] = ch[k] + 4 + lens[k]
            k += 1
        for kk in range(k0, k1 + 1):
            if kk not in cache:
                body = http_range(self.key, ch[kk] + 4, ch[kk] + 4 + lens[kk] - 1)
                cache[kk] = lz4.block.decompress(body)
        raw = b"".join(cache[kk] for kk in range(k0, k1 + 1))
        return np.frombuffer(raw, dt, count=(b1 - b0) // isz, offset=b0 - k0 * CHUNK_BYTES).reshape(y1 - y0 + 1, nx)

    def cutout(self, x: float, y: float, half: int = 32, fetch_err: bool = False) -> dict[str, Any] | None:
        ny, nx = self.shape["data"]
        xi, yi = int(round(x)), int(round(y))
        if xi < half + 4 or xi >= nx - half - 4 or yi < half + 4 or yi >= ny - half - 4:
            return None
        d_rows = self.rows("data", yi - half, yi + half)
        q_rows = self.rows("dq", yi - half, yi + half)
        data = d_rows[:, xi - half : xi + half + 1].astype(np.float64) * self.njy_per_dn
        dq = q_rows[:, xi - half : xi + half + 1].astype(np.uint32)
        if fetch_err and "err" in self.src:
            e_rows = self.rows("err", yi - half, yi + half)
            err = e_rows[:, xi - half : xi + half + 1].astype(np.float64) * self.njy_per_dn
        else:
            good = np.isfinite(data) & ((dq & 3) == 0)
            med = float(np.median(data[good])) if good.sum() >= 20 else 0.0
            mad = max(1.4826 * float(np.median(np.abs(data[good] - med))), 1.0) if good.sum() >= 20 else 5.0
            err = np.sqrt(mad ** 2 + np.maximum(data - med, 0.0) * max(0.6 * self.njy_per_dn, 0.2))
        return {
            "data": data,
            "err": err,
            "dq": dq,
            "x0": xi - half,
            "y0": yi - half,
            "xc": x - (xi - half),
            "yc": y - (yi - half),
        }


_l4_cache: dict[str, pd.DataFrame | None] = {}
_psf_mem: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}


def fetch_l4_parquet(prog: int, exp: str, det: str, filt: str) -> pd.DataFrame | None:
    key = f"roman/public/{int(prog):04d}/L4/{exp}_{det.lower()}_{filt.lower()}_cat.parquet"
    if key in _l4_cache:
        return _l4_cache[key]
    if len(_l4_cache) >= L4_MEM_LIMIT:
        _l4_cache.pop(next(iter(_l4_cache)))
    try:
        raw = http_get_bytes(key, timeout=60)
        cols = [
            "x_psf", "y_psf", "ra_psf", "dec_psf", "psf_flux", "psf_flux_err",
            "aper02_flux", "aper02_flux_err", "aper04_flux", "aper04_flux_err",
            "aper08_flux", "aper08_flux_err", "kron_flux", "kron_flux_err",
            "is_extended", "sharpness", "psf_flags", "image_flags",
        ]
        tbl = pq.read_table(io.BytesIO(raw))
        avail = [c for c in cols if c in tbl.column_names]
        df = tbl.select(avail).to_pandas()
        _l4_cache[key] = df
        return df
    except FileNotFoundError:
        _l4_cache[key] = None
        return None


def fetch_l2_gwcs(prog: int, exp: str, det: str, filt: str):
    import asdf
    key = f"roman/public/{int(prog):04d}/L2/{exp}_{det.lower()}_{filt.lower()}_wcs.asdf"
    raw = http_get_bytes(key, timeout=60)
    af = asdf.open(io.BytesIO(raw))
    return af["roman"]["meta"]["wcs"]


class LocalEPSF:
    """4x-oversampled Roman CRDS ePSF interpolated to detector position (xdet, ydet)."""

    OS = 4

    def __init__(self, epsf_name: str | None, xdet: float, ydet: float, fwhm_px_fallback: float = 2.1):
        self.ok = False
        if epsf_name:
            clean = epsf_name.replace("crds://", "").strip()
            if clean not in _psf_mem:
                ro_p = READONLY_PSF_DIR / clean.replace(".asdf", ".npz")
                npz_p = ro_p if ro_p.exists() else (PSF_CACHE_DIR / clean.replace(".asdf", ".npz"))
                if not npz_p.exists():
                    PSF_CACHE_DIR.mkdir(parents=True, exist_ok=True)
                    import asdf
                    raw = http_get_bytes(CRDS_URL + clean, timeout=180)
                    with asdf.open(io.BytesIO(raw)) as af:
                        R = af["roman"]
                        grid = np.asarray(R["psf"])[0, 0].astype(np.float32)
                        px = np.asarray(R["meta"]["pixel_x"], dtype=float)
                        py = np.asarray(R["meta"]["pixel_y"], dtype=float)
                    tmp = npz_p.with_suffix(f".tmp.{os.getpid()}.npz")
                    np.savez(tmp, grid=grid, px=px, py=py)
                    tmp.replace(npz_p)
                z = np.load(npz_p)
                _psf_mem[clean] = (z["grid"], z["px"], z["py"])
            grid, px, py = _psf_mem[clean]
            ux, uy = np.unique(px), np.unique(py)
            wx = np.interp(np.clip(xdet, ux[0], ux[-1]), ux, np.arange(len(ux)))
            wy = np.interp(np.clip(ydet, uy[0], uy[-1]), uy, np.arange(len(uy)))
            ix = int(min(math.floor(wx), len(ux) - 2))
            iy = int(min(math.floor(wy), len(uy) - 2))
            fx, fy = wx - ix, wy - iy
            P = np.zeros_like(grid[0], dtype=float)
            for jy, jx, w in (
                (iy, ix, (1 - fx) * (1 - fy)),
                (iy, ix + 1, fx * (1 - fy)),
                (iy + 1, ix, (1 - fx) * fy),
                (iy + 1, ix + 1, fx * fy),
            ):
                k = int(np.where((px == ux[jx]) & (py == uy[jy]))[0][0])
                P += w * grid[k]
            self.c = P.shape[0] // 2
            self.P = P / (P.sum() / (self.OS ** 2))
            self.coef = ndimage.spline_filter(self.P, order=3)
            # Downsampled native-pixel centered kernel for fast 2D host convolution (15x15)
            yy, xx = np.mgrid[-7:8, -7:8].astype(float)
            k_nat = self.eval_grid(0.0, 0.0, yy, xx)
            self.kernel_native = np.maximum(k_nat, 0.0) / max(k_nat.sum(), 1e-12)
            self.ok = True
        else:
            # Analytic Moffat fallback on 4x oversampled grid
            n = 161
            self.c = n // 2
            yy, xx = (np.mgrid[0:n, 0:n].astype(float) - self.c) / self.OS
            alpha = fwhm_px_fallback / (2.0 * math.sqrt(2.0 ** (1.0 / 2.5) - 1.0))
            P = (1.0 + (xx * xx + yy * yy) / (alpha * alpha)) ** (-2.5)
            self.P = P / (P.sum() / (self.OS ** 2))
            self.coef = ndimage.spline_filter(self.P, order=3)
            yy_n, xx_n = np.mgrid[-7:8, -7:8].astype(float)
            k_nat = self.eval_grid(0.0, 0.0, yy_n, xx_n)
            self.kernel_native = np.maximum(k_nat, 0.0) / max(k_nat.sum(), 1e-12)
            self.ok = True

    def eval_grid(self, xc: float, yc: float, yy: np.ndarray, xx: np.ndarray) -> np.ndarray:
        cy = self.OS * (yy - yc) + self.c
        cx = self.OS * (xx - xc) + self.c
        return ndimage.map_coordinates(self.coef, [cy, cx], order=3, prefilter=False, mode="constant", cval=0.0)


def measure_outer_host_centroid(
    data: np.ndarray,
    err: np.ndarray,
    dq: np.ndarray,
    psf: LocalEPSF,
    xc_agn: float,
    yc_agn: float,
) -> dict[str, Any]:
    """Measure resolved host envelope & core-masked outer stellar isophotal centroid (Channel A0.3 & A2).

    Masks r < 6.4 px (0.35 arcsec) around (xc_agn, yc_agn), sigma-clips outer annular outliers (neighbor stars/galaxies),
    and measures centroids in:
      - inner-outer annulus: 6.4 <= r <= 15.5 px (0.35" - 0.85")
      - outer annulus:       10.0 <= r <= 24.5 px (0.55" - 1.35")
      - full outer host:     6.4 <= r <= 24.0 px (0.35" - 1.32")
    """
    ny, nx = data.shape
    yy, xx = np.mgrid[0:ny, 0:nx].astype(float)
    rr = np.hypot(xx - xc_agn, yy - yc_agn)
    good = np.isfinite(data) & np.isfinite(err) & (err > 0) & ((dq & 3) == 0)

    # Check saturation in core (r <= 4 px)
    sat_core = bool(np.any(((dq & 2) != 0) & (rr <= 4.0)))

    # Local sky from outer corners (r >= 25 px), 2.5-sigma clipped
    sky_m = good & (rr >= 25.0)
    if sky_m.sum() < 40:
        return {"ok": False, "reason": "insufficient_sky"}
    sky_vals = data[sky_m]
    sky_med = float(np.median(sky_vals))
    sky_mad = max(1.4826 * float(np.median(np.abs(sky_vals - sky_med))), 1e-3)
    sky_keep = np.abs(sky_vals - sky_med) <= 2.8 * sky_mad
    sky = float(np.median(sky_vals[sky_keep])) if sky_keep.sum() >= 20 else sky_med
    img = data - sky

    # Total r <= 14.5 px (0.80 arcsec) aperture flux & S/N
    ap_m = good & (rr <= 14.5)
    flux_tot = float(np.sum(img[ap_m]))
    err_tot = float(math.sqrt(np.sum(err[ap_m] ** 2) + len(img[ap_m]) * (0.25 * sky_mad) ** 2))
    snr_tot = flux_tot / max(err_tot, 1e-6)
    ab_tot = 31.4 - 2.5 * math.log10(max(flux_tot, 1e-3))

    # Compare outer annulus (5.5 < r < 20.0 px = 0.30" - 1.10") to pure ePSF wing expectation
    core_m = good & (rr <= 3.5)
    psf_unit = psf.eval_grid(xc_agn, yc_agn, yy, xx)
    f_core_psf = float(np.sum(img[core_m] * psf_unit[core_m]) / max(np.sum(psf_unit[core_m] ** 2), 1e-12))
    f_core_psf = max(f_core_psf, 0.0)

    ann_m = good & (rr >= 5.5) & (rr <= 20.0)
    if ann_m.sum() < 60:
        return {"ok": False, "reason": "masked_annulus"}

    # Azimuthal ring sigma-clipping (removes off-axis neighbor point sources while keeping smooth elliptical host!)
    ann_clean = ann_m.copy()
    for r_lo in np.arange(5.5, 24.5, 2.5):
        ring = good & (rr >= r_lo) & (rr < r_lo + 2.5)
        if ring.sum() >= 12:
            rv = img[ring]
            rmed = float(np.median(rv))
            rmad = max(1.4826 * float(np.median(np.abs(rv - rmed))), sky_mad)
            # Clip positive compact neighbor spikes > rmed + 3.2 * rmad (only when asymmetric, i.e., top 15%)
            bad_spk = ring & (img > rmed + 3.5 * rmad)
            if bad_spk.sum() <= max(4, int(0.15 * ring.sum())):
                ann_clean &= ~bad_spk

    ann_use = ann_clean & (rr >= 5.5) & (rr <= 20.0)
    flux_ann = float(np.sum(img[ann_use]))
    psf_wing_ann = float(f_core_psf * np.sum(psf_unit[ann_use]))
    excess_ann = flux_ann - psf_wing_ann
    err_ann = float(math.sqrt(np.sum(err[ann_use] ** 2) + ann_use.sum() * (0.3 * sky_mad) ** 2))
    host_excess_snr = excess_ann / max(err_ann, 1e-6)
    f_outer_frac = excess_ann / max(flux_tot, 1.0)

    def ring_centroid(r_in: float, r_out: float) -> tuple[float, float, float, int]:
        # Subtract central PSF wing before computing outer host stellar centroid!
        host_only = img - f_core_psf * psf_unit
        m_r = ann_clean & (rr >= r_in) & (rr <= r_out)
        if m_r.sum() < 40:
            return float("nan"), float("nan"), float("nan"), 0
        # Iterative positive-flux windowed centroid (3 iterations so symmetric window matches host!)
        cx_h, cy_h = xc_agn, yc_agn
        for _ in range(4):
            rh = np.hypot(xx - cx_h, yy - cy_h)
            mw = good & ann_clean & (rr >= 6.4) & (rh <= r_out) & (rh >= min(r_in, 6.4))
            if mw.sum() < 35:
                break
            vals = host_only[mw]
            errs_v = np.maximum(err[mw], sky_mad)
            # Soft-threshold weights above 1.0 sigma so noisy negative background pixels don't destabilize
            w = np.maximum(vals, 0.0) * (vals > 1.0 * sky_mad)
            wsum = float(np.sum(w))
            if wsum <= 0:
                return float("nan"), float("nan"), float("nan"), 0
            cx_new = float(np.sum(w * xx[mw]) / wsum)
            cy_new = float(np.sum(w * yy[mw]) / wsum)
            if math.hypot(cx_new - cx_h, cy_new - cy_h) < 0.01:
                cx_h, cy_h = cx_new, cy_new
                break
            cx_h, cy_h = cx_new, cy_new

        rh = np.hypot(xx - cx_h, yy - cy_h)
        mw = good & ann_clean & (rr >= 6.4) & (rh <= r_out) & (rh >= min(r_in, 6.4))
        w = np.maximum(host_only[mw], 0.0) * (host_only[mw] > 1.0 * sky_mad)
        wsum = float(np.sum(w))
        if wsum <= 0 or (w > 0).sum() < 18:
            return float("nan"), float("nan"), float("nan"), int((w > 0).sum())
        sig_v = np.maximum(err[mw], sky_mad)
        var_x = float(np.sum(((xx[mw] - cx_h) * sig_v * (w > 0)) ** 2)) / (wsum ** 2)
        var_y = float(np.sum(((yy[mw] - cy_h) * sig_v * (w > 0)) ** 2)) / (wsum ** 2)
        # Inversion-symmetric opposite-sector halves (quadrants 1+3 vs 2+4, and rotated by 45 deg):
        # identically zero on any symmetric elliptical galaxy, non-zero on lopsided tidal features / blends!
        ang = np.arctan2(yy[mw] - cy_h, xx[mw] - cx_h)
        asym_shifts = []
        for phi in (0.0, math.pi / 4.0):
            half_pos = np.cos(2.0 * (ang - phi)) >= 0.0
            wp = w * half_pos
            wm = w * (~half_pos)
            if np.sum(wp) > 0.20 * wsum and np.sum(wm) > 0.20 * wsum:
                cx_p = float(np.sum(wp * xx[mw]) / np.sum(wp))
                cy_p = float(np.sum(wp * yy[mw]) / np.sum(wp))
                cx_m = float(np.sum(wm * xx[mw]) / np.sum(wm))
                cy_m = float(np.sum(wm * yy[mw]) / np.sum(wm))
                asym_shifts.append(0.5 * math.hypot(cx_p - cx_m, cy_p - cy_m))
        q_rms = max(asym_shifts) if asym_shifts else 0.0
        err_px = math.sqrt(var_x + var_y + q_rms ** 2)
        return cx_h, cy_h, err_px, int((w > 0).sum())

    cx_in, cy_in, e_in, n_in = ring_centroid(6.4, 15.5)
    cx_out, cy_out, e_out, n_out = ring_centroid(10.0, 24.5)
    cx_full, cy_full, e_full, n_full = ring_centroid(6.4, 23.5)

    ann_drift_px = math.hypot(cx_in - cx_out, cy_in - cy_out) if (np.isfinite(cx_in) and np.isfinite(cx_out)) else float("nan")
    tot_host_err_px = math.sqrt(e_full ** 2 + (0.5 * ann_drift_px) ** 2) if (np.isfinite(e_full) and np.isfinite(ann_drift_px)) else e_full

    return {
        "ok": True,
        "sat_core": sat_core,
        "sky_njy": round(sky, 3),
        "sky_mad_njy": round(sky_mad, 3),
        "flux_tot_njy": round(flux_tot, 2),
        "snr_tot": round(snr_tot, 2),
        "ab_tot": round(ab_tot, 3),
        "host_excess_snr": round(host_excess_snr, 2),
        "f_outer_frac": round(f_outer_frac, 4),
        "is_resolved_host": (not sat_core) and (snr_tot >= 20.0) and (ab_tot <= 23.5) and (host_excess_snr >= 8.0) and (f_outer_frac >= 0.20),
        "cx_host": cx_full,
        "cy_host": cy_full,
        "err_host_px": tot_host_err_px,
        "ann_drift_px": ann_drift_px,
        "n_host_pix": n_full,
    }


def _sersic_convolved(
    yy: np.ndarray,
    xx: np.ndarray,
    xc: float,
    yc: float,
    re_px: float,
    q: float,
    pa_rad: float,
    n_sersic: float,
    kernel: np.ndarray,
) -> np.ndarray:
    """2D ePSF-convolved elliptical Sersic profile normalized to unit sum."""
    dx = xx - xc
    dy = yy - yc
    c, s = math.cos(pa_rad), math.sin(pa_rad)
    u = dx * c + dy * s
    v = -dx * s + dy * c
    r_ell = np.sqrt(u * u + (v / max(q, 0.2)) ** 2 + 0.09)
    bn = 1.9992 * n_sersic - 0.3271
    prof = np.exp(-bn * ((r_ell / max(re_px, 0.8)) ** (1.0 / n_sersic) - 1.0))
    conv = signal.fftconvolve(prof, kernel, mode="same")
    conv = np.maximum(conv, 0.0)
    s_tot = float(conv.sum())
    return conv / max(s_tot, 1e-12)


def _wls_nonneg(models: list[np.ndarray], d_vec: np.ndarray, w_vec: np.ndarray) -> tuple[np.ndarray, float]:
    """Weighted linear fit d ~ sum_{k=0..m-2} a_k M_k + b*1 with non-negative source amplitudes a_k >= 0."""
    A = np.stack([m * w_vec for m in models], axis=1)
    y = d_vec * w_vec
    try:
        a = np.linalg.lstsq(A, y, rcond=None)[0]
    except Exception:
        return np.zeros(len(models)), float(np.sum(y * y))
    # Enforce non-negative amplitudes on physical light components (all except final constant sky column)
    if np.any(a[:-1] < 0):
        # Active-set clip on negative light components
        pos_cols = [i for i in range(len(models) - 1) if a[i] > 0] + [len(models) - 1]
        a_sub = np.linalg.lstsq(A[:, pos_cols], y, rcond=None)[0]
        a = np.zeros(len(models))
        for idx_c, val in zip(pos_cols, a_sub):
            a[idx_c] = max(val, 0.0) if idx_c < len(models) - 1 else val
    res = y - A @ a
    return a, float(res @ res)


def decompose_dual_nucleus(
    data: np.ndarray,
    err: np.ndarray,
    dq: np.ndarray,
    psf: LocalEPSF,
    xc0: float,
    yc0: float,
    fit_rad_px: float = 24.0,
) -> dict[str, Any]:
    """Fit M1 (Single Core + 2D Sersic Host) vs M2 (Dual Core [0.11" - 1.20"] + 2D Sersic Host) on a 65x65 stamp."""
    ny, nx = data.shape
    yy, xx = np.mgrid[0:ny, 0:nx].astype(float)
    rr0 = np.hypot(xx - xc0, yy - yc0)
    # Include empirical 2% PSF-model systematic floor in pixel weights so bright cores don't trigger fake PSF-mismatch splits!
    sky_m = np.isfinite(data) & ((dq & 3) == 0) & (rr0 >= 25.0)
    sky0 = float(np.median(data[sky_m])) if sky_m.sum() >= 20 else 0.0
    sky_mad = max(1.4826 * float(np.median(np.abs(data[sky_m] - sky0))), 1.0) if sky_m.sum() >= 20 else 5.0

    sig_eff = np.sqrt(np.maximum(err, sky_mad) ** 2 + (0.035 * np.maximum(data - sky0, 0.0)) ** 2)
    mask = np.isfinite(data) & np.isfinite(sig_eff) & (sig_eff > 0) & ((dq & 3) == 0) & (rr0 <= fit_rad_px)
    if mask.sum() < 120:
        return {"ok": False}

    d_v = data[mask]
    w_v = 1.0 / sig_eff[mask]
    one_v = np.ones_like(d_v)

    # Step 1: Refine primary core position (x1, y1) inside r <= 6 px
    inner_m = mask & (rr0 <= 6.0)
    if inner_m.sum() >= 20:
        sub_img = (data - sky0) * inner_m
        pk_y, pk_x = np.unravel_index(int(np.argmax(sub_img)), data.shape)
        x1_init, y1_init = float(pk_x), float(pk_y)
    else:
        x1_init, y1_init = xc0, yc0

    # Fit M1: Single core (x1, y1) + 2D Sersic host (xh, yh, re, q, pa, n_sersic)
    # Coarse grid search over host parameters first, then Powell/Nelder-Mead continuous refinement
    p1_grid = psf.eval_grid(x1_init, y1_init, yy, xx)[mask]
    best_m1 = (1e30, None)
    for n_s in (1.0, 2.5):
        for re_g in (3.0, 6.5, 12.0):
            for q_g in (0.95, 0.55):
                for pa_g in (0.0, 0.78, 1.57, 2.35):
                    if q_g > 0.9 and pa_g > 0:
                        continue
                    h_mod = _sersic_convolved(yy, xx, x1_init, y1_init, re_g, q_g, pa_g, n_s, psf.kernel_native)[mask]
                    amps, c2 = _wls_nonneg([p1_grid, h_mod, one_v], d_v, w_v)
                    if c2 < best_m1[0]:
                        best_m1 = (c2, (x1_init, y1_init, x1_init, y1_init, re_g, q_g, pa_g, n_s))

    x1_0, y1_0, xh_0, yh_0, re_0, q_0, pa_0, ns_0 = best_m1[1]

    def loss_m1(theta):
        x1, y1, dxh, dyh, lre, q, pa = theta
        if abs(x1 - xc0) > 7.0 or abs(y1 - yc0) > 7.0 or abs(dxh) > 8.0 or abs(dyh) > 8.0:
            return 1e30
        re_v = float(np.clip(math.exp(lre), 1.0, 28.0))
        q_v = float(np.clip(q, 0.22, 1.0))
        p_m = psf.eval_grid(x1, y1, yy, xx)[mask]
        h_m = _sersic_convolved(yy, xx, x1 + dxh, y1 + dyh, re_v, q_v, pa, ns_0, psf.kernel_native)[mask]
        _, c2 = _wls_nonneg([p_m, h_m, one_v], d_v, w_v)
        return c2

    res1 = optimize.minimize(
        loss_m1,
        np.array([x1_0, y1_0, 0.0, 0.0, math.log(re_0), q_0, pa_0]),
        method="Nelder-Mead",
        options={"maxiter": 55, "xatol": 0.05, "fatol": 1.0},
    )
    x1_f, y1_f, dxh_f, dyh_f, lre_f, q_f, pa_f = res1.x
    re_f = float(np.clip(math.exp(lre_f), 1.0, 28.0))
    q_f = float(np.clip(q_f, 0.22, 1.0))
    p1_m = psf.eval_grid(x1_f, y1_f, yy, xx)
    h1_m = _sersic_convolved(yy, xx, x1_f + dxh_f, y1_f + dyh_f, re_f, q_f, pa_f, ns_0, psf.kernel_native)
    amps1, chi2_1 = _wls_nonneg([p1_m[mask], h1_m[mask], one_v], d_v, w_v)
    mod1_full = amps1[0] * p1_m + amps1[1] * h1_m + amps1[2]

    # Step 2: Search M1 residual map in 2.0 <= r <= 22.0 px (0.11" - 1.21") for secondary compact core!
    resid1 = (data - mod1_full) / np.maximum(sig_eff, 1e-3)
    resid1[~mask] = 0.0
    # Matched-filter smooth residual with native PSF core
    mf_map = signal.fftconvolve(resid1, psf.kernel_native, mode="same")
    r_from_1 = np.hypot(xx - x1_f, yy - y1_f)
    cand_zone = mask & (r_from_1 >= 1.9) & (r_from_1 <= 22.0)
    if not np.any(cand_zone):
        return {"ok": False}

    # Pick top 3 distinct local maxima in matched-filtered residual + fixed ring seeds
    seeds = []
    mf_work = np.where(cand_zone, mf_map, -1e9)
    for _ in range(3):
        iy_s, ix_s = np.unravel_index(int(np.argmax(mf_work)), mf_work.shape)
        if mf_work[iy_s, ix_s] <= 0.5:
            break
        seeds.append((float(ix_s), float(iy_s)))
        mf_work[np.hypot(xx - ix_s, yy - iy_s) <= 2.5] = -1e9
    for r_s in (2.5, 4.5, 8.0, 14.0):
        for th in np.linspace(0, 2 * math.pi, 8, endpoint=False):
            sx, sy = x1_f + r_s * math.cos(th), y1_f + r_s * math.sin(th)
            if 2 <= sx < nx - 2 and 2 <= sy < ny - 2:
                seeds.append((sx, sy))

    trial_scores = []
    for sx, sy in seeds:
        p2_t = psf.eval_grid(sx, sy, yy, xx)[mask]
        a_t, c2_t = _wls_nonneg([p1_m[mask], p2_t, h1_m[mask], one_v], d_v, w_v)
        if a_t[1] > 0:
            trial_scores.append((c2_t, sx, sy))

    if not trial_scores:
        return {
            "ok": True, "chi2_1": round(chi2_1, 2), "chi2_2": round(chi2_1, 2), "dchi2": 0.0,
            "frac_imp": 0.0, "sep_px": 0.0, "flux_ratio": 0.0, "snr2": 0.0, "ndof": int(mask.sum()),
        }

    trial_scores.sort(key=lambda t: t[0])
    c2_seed0, sx_best, sy_best = trial_scores[0]
    if (chi2_1 - c2_seed0) < 30.0:
        # Fast exit when linear residual search already rules out any dchi2 >= 80 dual core
        best_m2 = (float(c2_seed0), np.array([x1_f, y1_f, sx_best, sy_best, 0.0]))
    else:
        best_m2 = None
        for _, sx0, sy0 in trial_scores[:1]:
            def loss_m2(theta2):
                x1, y1, x2, y2, sig2 = theta2
                sep = math.hypot(x2 - x1, y2 - y1)
                if sep < 1.9 or sep > 22.2 or sig2 < 0.0 or sig2 > 3.2:
                    return 1e30
                if abs(x1 - xc0) > 8.0 or abs(y1 - yc0) > 8.0:
                    return 1e30
                m_a = psf.eval_grid(x1, y1, yy, xx)
                m_b = psf.eval_grid(x2, y2, yy, xx)
                if sig2 > 0.25:
                    m_b = ndimage.gaussian_filter(m_b, sigma=sig2)
                    m_b /= max(m_b.sum(), 1e-12)
                _, c2 = _wls_nonneg([m_a[mask], m_b[mask], h1_m[mask], one_v], d_v, w_v)
                return c2

            r2 = optimize.minimize(
                loss_m2,
                np.array([x1_f, y1_f, sx0, sy0, 0.2]),
                method="Nelder-Mead",
                options={"maxiter": 75, "xatol": 0.04, "fatol": 0.8},
            )
            if best_m2 is None or r2.fun < best_m2[0]:
                best_m2 = (float(r2.fun), r2.x)

    chi2_2, (x1_2, y1_2, x2_2, y2_2, sig2_2) = best_m2
    sig2_2 = float(np.clip(sig2_2, 0.0, 3.2))
    m_a = psf.eval_grid(x1_2, y1_2, yy, xx)
    m_b = psf.eval_grid(x2_2, y2_2, yy, xx)
    if sig2_2 > 0.25:
        m_b = ndimage.gaussian_filter(m_b, sigma=sig2_2)
        m_b /= max(m_b.sum(), 1e-12)
    amps2, chi2_2 = _wls_nonneg([m_a[mask], m_b[mask], h1_m[mask], one_v], d_v, w_v)

    f1, f2, f_host, b_sky = float(amps2[0]), float(amps2[1]), float(amps2[2]), float(amps2[3])
    # Ensure core 1 is the brighter core (or swapped cleanly)
    if f2 > f1:
        x1_2, y1_2, x2_2, y2_2 = x2_2, y2_2, x1_2, y1_2
        f1, f2 = f2, f1
        m_a, m_b = m_b, m_a

    # Uncertainty on f2 from diagonal of (A^T A)^{-1}
    A_mat = np.stack([m_a[mask] * w_v, m_b[mask] * w_v, h1_m[mask] * w_v, one_v * w_v], axis=1)
    cov_a = np.linalg.pinv(A_mat.T @ A_mat)
    err_f2 = math.sqrt(max(float(cov_a[1, 1]), 1e-6))
    snr2 = f2 / err_f2

    sep_px = math.hypot(x2_2 - x1_2, y2_2 - y1_2)
    dchi2 = max(0.0, chi2_1 - chi2_2)
    frac_imp = dchi2 / max(chi2_1, 1.0)
    r50_2_arcsec = round(1.177 * sig2_2 * 0.055, 4)

    # 1D inter-nuclear line profile saddle / inflection test (21 points from core 1 to core 2)
    ts = np.linspace(0.0, 1.0, 21)
    lx = x1_2 + ts * (x2_2 - x1_2)
    ly = y1_2 + ts * (y2_2 - y1_2)
    prof_1d = ndimage.map_coordinates(data - b_sky, [ly, lx], order=1, mode="nearest")
    p_end_min = min(float(prof_1d[0]), float(prof_1d[-1]))
    p_mid_min = float(np.min(prof_1d[4:17]))
    has_saddle = p_mid_min < 0.92 * p_end_min

    return {
        "ok": True,
        "ndof": int(mask.sum()),
        "chi2_1": round(chi2_1, 2),
        "chi2_2": round(chi2_2, 2),
        "dchi2": round(dchi2, 2),
        "frac_imp": round(frac_imp, 4),
        "x1": float(x1_2),
        "y1": float(y1_2),
        "x2": float(x2_2),
        "y2": float(y2_2),
        "f1_njy": round(f1, 2),
        "f2_njy": round(f2, 2),
        "f_host_njy": round(f_host, 2),
        "flux_ratio": round(f2 / max(f1, 1e-3), 4),
        "snr2": round(snr2, 2),
        "sep_px": round(sep_px, 3),
        "r50_2_arcsec": r50_2_arcsec,
        "has_1d_saddle": bool(has_saddle),
        "saddle_ratio": round(p_mid_min / max(p_end_min, 1e-3), 4),
    }
