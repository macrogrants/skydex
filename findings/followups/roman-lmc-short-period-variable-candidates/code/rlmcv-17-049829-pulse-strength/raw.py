#!/usr/bin/env python3
"""Optional standalone raw L4 Parquet catalog audit for RLMCV 17-049829.

Fetches ONLY explicitly listed visit IDs from the command line, one at a time,
over HTTPS from stpubdata.s3.amazonaws.com/roman/public/1018/L4/, verifies byte
limits and SHA-256 against manifest.csv, reads ra_psf/dec_psf/psf_flux in memory
via pyarrow.parquet, and verifies nearest-star position and flux vs train/test CSVs.
"""

import argparse
import csv
import hashlib
import hmac
import io
import math
import re
import urllib.parse
import urllib.request
from pathlib import Path
import numpy as np

TARGET_ID = "RLMCV 17-049829"
TARGET_RA = 80.059521
TARGET_DEC = -69.903261
MAX_SEP_ARCSEC = 0.1
FLUX_REL_TOL = 1e-5
MAX_BYTES = 80 * 1024 * 1024
CHUNK_BYTES = 1024 * 1024
TIMEOUT_S = 120

ALLOWED_HOST = "stpubdata.s3.amazonaws.com"
ALLOWED_PREFIX = "roman/public/1018/L4/"
PARQUET_COLS = ("ra_psf", "dec_psf", "psf_flux")

VISIT_ID_RE = re.compile(r"^[0-9]{19}$")
DETECTOR_RE = re.compile(r"^wfi[0-9]{2}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
SAFE_REL_KEY_RE = re.compile(
    r"^(?:[A-Za-z0-9_-]+/)*r[0-9]{19}_[0-9]{4,6}_wfi[0-9]{2}_[a-z0-9]+_cat\.parquet$"
)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError(f"HTTP redirect refused (status {code})")


def build_safe_url(key: str, visit_id: str, detector: str) -> str:
    if not VISIT_ID_RE.fullmatch(visit_id):
        raise ValueError(f"Invalid visit_id format: {visit_id!r}")
    det = detector.strip().lower()
    if not DETECTOR_RE.fullmatch(det):
        raise ValueError(f"Invalid detector format: {detector!r}")
    raw_key = key.strip()
    rel_key = raw_key[len(ALLOWED_PREFIX):] if raw_key.startswith(ALLOWED_PREFIX) else raw_key
    if not SAFE_REL_KEY_RE.fullmatch(rel_key):
        raise ValueError(f"Key failed anchored safe pattern: {raw_key!r}")
    fname = rel_key.rsplit("/", 1)[-1]
    if not fname.startswith(f"r{visit_id}_") or f"_{det}_" not in fname:
        raise ValueError(f"Key filename does not match visit_id/detector: {fname!r}")
    url = f"https://{ALLOWED_HOST}/{ALLOWED_PREFIX}{rel_key}"
    parts = urllib.parse.urlsplit(url)
    if (
        parts.scheme != "https"
        or parts.netloc != ALLOWED_HOST
        or parts.path != f"/{ALLOWED_PREFIX}{rel_key}"
        or parts.query
        or parts.fragment
    ):
        raise ValueError("Constructed URL failed strict HTTPS origin check")
    return url


def fetch_https_bounded(url: str, max_bytes: int = MAX_BYTES) -> bytes:
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != ALLOWED_HOST or not parts.path.startswith(f"/{ALLOWED_PREFIX}"):
        raise ValueError("Refused non-allowlisted URL")
    opener = urllib.request.build_opener(_NoRedirect())
    req = urllib.request.Request(url, headers={"User-Agent": "roman-skyrep-raw-audit/1.0"})
    with opener.open(req, timeout=TIMEOUT_S) as resp:
        cl_hdr = resp.headers.get("Content-Length")
        if cl_hdr is not None and int(cl_hdr) > max_bytes:
            raise ValueError(f"Content-Length {int(cl_hdr)} exceeds limit {max_bytes}")
        chunks = []
        total = 0
        while True:
            chunk = resp.read(CHUNK_BYTES)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise ValueError(f"Response exceeded max_bytes limit ({max_bytes})")
            chunks.append(chunk)
    return b"".join(chunks)


def verify_sha256(payload: bytes, expected_hex: str) -> str:
    exp = expected_hex.strip().lower()
    if not SHA256_RE.fullmatch(exp):
        raise ValueError("Manifest sha256 must be 64 lowercase hex characters")
    actual = hashlib.sha256(payload).hexdigest()
    if not hmac.compare_digest(actual, exp):
        raise ValueError(f"SHA-256 mismatch: expected {exp}, got {actual}")
    return actual


def match_nearest_source(
    ra_deg: np.ndarray,
    dec_deg: np.ndarray,
    psf_flux: np.ndarray,
    expected_flux: float,
    target_ra: float = TARGET_RA,
    target_dec: float = TARGET_DEC,
) -> tuple[float, float, float, float]:
    ra = np.asarray(ra_deg, dtype=np.float64)
    dec = np.asarray(dec_deg, dtype=np.float64)
    flux = np.asarray(psf_flux, dtype=np.float64)
    valid = np.isfinite(ra) & np.isfinite(dec) & np.isfinite(flux) & (flux > 0.0)
    if not np.any(valid):
        raise ValueError("No valid positive sources found in Parquet catalog")
    ra, dec, flux = ra[valid], dec[valid], flux[valid]
    dra = np.deg2rad(ra - target_ra)
    ddec = np.deg2rad(dec - target_dec)
    dec1 = math.radians(target_dec)
    dec2 = np.deg2rad(dec)
    a = np.sin(0.5 * ddec) ** 2 + math.cos(dec1) * np.cos(dec2) * np.sin(0.5 * dra) ** 2
    sep_arcsec = 2.0 * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0))) * (180.0 * 3600.0 / math.pi)
    idx = int(np.argmin(sep_arcsec))
    best_sep = float(sep_arcsec[idx])
    best_flux = float(flux[idx])
    abs_diff = abs(best_flux - expected_flux)
    rel_diff = abs_diff / max(abs(expected_flux), 1e-12)
    if best_sep > MAX_SEP_ARCSEC:
        raise AssertionError(f"Nearest star sep {best_sep:.5f} arcsec exceeds {MAX_SEP_ARCSEC}")
    if rel_diff > FLUX_REL_TOL:
        raise AssertionError(f"Flux rel diff {rel_diff:.3e} (abs {abs_diff:.3e}) exceeds {FLUX_REL_TOL}")
    return best_sep, best_flux, abs_diff, rel_diff


def audit_parquet_bytes(payload: bytes, expected_sha256: str, expected_flux: float) -> tuple[float, float, float, float]:
    verify_sha256(payload, expected_sha256)
    import pyarrow.parquet as pq

    pf = pq.ParquetFile(io.BytesIO(payload))
    missing = [c for c in PARQUET_COLS if c not in pf.schema_arrow.names]
    if missing:
        raise ValueError(f"Parquet missing required columns: {missing}")
    tab = pf.read(columns=list(PARQUET_COLS), use_threads=False)
    return match_nearest_source(
        tab["ra_psf"].to_numpy(zero_copy_only=False),
        tab["dec_psf"].to_numpy(zero_copy_only=False),
        tab["psf_flux"].to_numpy(zero_copy_only=False),
        expected_flux=expected_flux,
    )


def load_tables(base: Path) -> tuple[dict[str, dict[str, str]], dict[str, tuple[str, str, float]]]:
    manifest: dict[str, dict[str, str]] = {}
    with (base / "manifest.csv").open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            vid = row["visit_id"].strip()
            if vid in manifest:
                raise ValueError(f"Duplicate visit_id in manifest.csv: {vid}")
            manifest[vid] = row
    expected: dict[str, tuple[str, str, float]] = {}
    for split, fname in (("train", "train.csv"), ("test", "test.csv")):
        with (base / fname).open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                if row["id"] != TARGET_ID:
                    raise ValueError(f"Unexpected target id in {fname}")
                vid = row["visit_id"].strip()
                if vid in expected:
                    raise ValueError(f"Overlapping visit_id across train/test: {vid}")
                expected[vid] = (split, row["epoch"].strip(), float(row["flux"]))
    return manifest, expected


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit explicitly listed visit IDs against public Roman L4 Parquet catalogs."
    )
    parser.add_argument("visit_ids", nargs="+", help="Explicit 19-digit visit IDs to audit one at a time.")
    args = parser.parse_args()

    base = Path(__file__).resolve().parent
    manifest, expected = load_tables(base)
    seen: set[str] = set()
    for vid in args.visit_ids:
        vid = vid.strip()
        if vid in seen:
            continue
        seen.add(vid)
        if not VISIT_ID_RE.fullmatch(vid):
            raise ValueError(f"Invalid visit_id argument: {vid!r}")
        if vid not in manifest:
            raise KeyError(f"visit_id not found in manifest.csv: {vid}")
        if vid not in expected:
            raise KeyError(f"visit_id not found in train.csv/test.csv: {vid}")
        mrow = manifest[vid]
        split, ep_csv, flux_csv = expected[vid]
        if mrow["epoch"].strip() != ep_csv:
            raise ValueError(f"Epoch mismatch for {vid}: manifest={mrow['epoch']}, {split}={ep_csv}")
        url = build_safe_url(mrow["key"], vid, mrow["detector"])
        payload = fetch_https_bounded(url, max_bytes=MAX_BYTES)
        sep, flux_pq, abs_diff, rel_diff = audit_parquet_bytes(payload, mrow["sha256"], flux_csv)
        print(
            f"PASS visit_id={vid} split={split} epoch={ep_csv} det={mrow['detector'].strip()} "
            f"bytes={len(payload)} sep={sep:.5f} arcsec flux_pq={flux_pq:.6f} "
            f"flux_csv={flux_csv:.6f} rel_diff={rel_diff:.2e} abs_diff={abs_diff:.2e}"
        )


if __name__ == "__main__":
    main()
