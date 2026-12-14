"""Standalone Colab streamer for public Roman Program 1018 L2 _cal.asdf cutouts.

Streams validated L2 exposures strictly from https://stpubdata.s3.amazonaws.com/
in RAM without redirects or raw ASDF disk writes, extracts 21x21 pixel cutouts
at exact input sky coordinates via WCS invert, checks exposure midpoint UTC MJD,
and writes one compressed .npz per frame plus outputdir/log.csv.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import http.client
import io
import math
import os
import re
import ssl
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

S3_HOST = "stpubdata.s3.amazonaws.com"
S3_BASE = f"https://{S3_HOST}/"
EPOCH_DETECTOR = {"A": "wfi17", "B": "wfi16"}
KEY_PATTERNS = {
    ep: re.compile(
        rf"\Aroman/public/1018/L2/r[0-9]{{19}}_[0-9]{{4}}_{det}_f146_cal\.asdf\Z",
        re.ASCII,
    )
    for ep, det in EPOCH_DETECTOR.items()
}

MAX_WORKERS = 4
DEFAULT_MAX_GIB = 135.0
GIB = 1024 ** 3
MAX_FILE_BYTES = 240 * 1024 * 1024
MAX_ATTEMPTS = 3
CHUNK_SIZE = 256 * 1024
HTTP_TIMEOUT = 120

HALF_WIDTH = 10
STAMP_SIZE = 2 * HALF_WIDTH + 1
OFF_CHIP_DQ = np.uint32(0xFFFFFFFF)

MJD_ZERO = 61361.67598699074
TIME_TOL_SEC = 5.0
EPS_DEG = 1e-5
EPS_AS = EPS_DEG * 3600.0

LOG_COLUMNS = ["epoch", "i", "key", "t", "mjd", "sha256", "bytes", "status", "error"]
RETRYABLE_HTTP_STATUS = frozenset({408, 429, 500, 502, 503, 504})


class ValidationError(ValueError):
    """Raised when an input key, URL, epoch, or schema violates strict policy."""


class RedirectNotAllowedError(OSError):
    """Raised whenever an HTTP 3xx redirect response is received."""


class FileTooLargeError(OSError):
    """Raised when a single exposure exceeds MAX_FILE_BYTES."""


class BudgetExceededError(OSError):
    """Raised when total streamed bytes (including retries) exceed --max-gib."""


class TimeCheckError(ValueError):
    """Raised when exposure UTC MJD midpoint disagrees with frame.csv t."""

    def __init__(self, message: str, mjd: float = float("nan")) -> None:
        super().__init__(message)
        self.mjd = mjd


class ByteBudget:
    """Thread-safe shared byte cap accounting for all attempts and retries."""

    def __init__(self, max_bytes: int) -> None:
        if max_bytes <= 0:
            raise ValidationError(f"max_bytes must be positive, got {max_bytes}")
        self.max_bytes = int(max_bytes)
        self._used = 0
        self._lock = threading.Lock()

    @property
    def used(self) -> int:
        with self._lock:
            return self._used

    def remaining(self) -> int:
        with self._lock:
            return max(0, self.max_bytes - self._used)

    def consume(self, n: int) -> None:
        if n <= 0:
            return
        with self._lock:
            self._used += int(n)
            if self._used > self.max_bytes:
                raise BudgetExceededError(
                    f"Shared download cap exceeded: {self._used} > {self.max_bytes} bytes"
                )


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Reject all HTTP redirects instead of following them."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RedirectNotAllowedError(f"HTTP redirect {code} blocked (Location={newurl!r})")

    def http_error_301(self, req, fp, code, msg, headers):
        raise RedirectNotAllowedError(f"HTTP redirect {code} blocked")

    http_error_302 = http_error_301
    http_error_303 = http_error_301
    http_error_307 = http_error_301
    http_error_308 = http_error_301


def build_strict_opener() -> urllib.request.OpenerDirector:
    """Build an HTTPS-only urllib opener that refuses redirects and non-HTTPS schemes."""
    opener = urllib.request.OpenerDirector()
    opener.add_handler(urllib.request.UnknownHandler())
    opener.add_handler(urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    opener.add_handler(_NoRedirectHandler())
    opener.add_handler(urllib.request.HTTPDefaultErrorHandler())
    opener.add_handler(urllib.request.HTTPErrorProcessor())
    return opener


def validate_key_and_url(key: str, epoch: str) -> str:
    """Strictly whitelist S3 key (including epoch-detector pairing) and exact host URL."""
    if epoch not in KEY_PATTERNS:
        raise ValidationError(f"Invalid epoch {epoch!r}: expected 'A' or 'B'")
    if not isinstance(key, str) or not KEY_PATTERNS[epoch].match(key):
        det = EPOCH_DETECTOR[epoch]
        raise ValidationError(
            f"Disallowed key {key!r} for epoch {epoch} (expected roman/public/1018/L2/"
            f"r<19 digits>_<4 digits>_{det}_f146_cal.asdf)"
        )
    url = S3_BASE + key
    parsed = urllib.parse.urlsplit(url)
    if (
        parsed.scheme != "https"
        or parsed.netloc != S3_HOST
        or parsed.hostname != S3_HOST
        or parsed.port is not None
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query != ""
        or parsed.fragment != ""
        or parsed.path != "/" + key
    ):
        raise ValidationError(f"URL failed strict host/path verification: {url!r}")
    return url


def _check_url_exact(url: str) -> None:
    parsed = urllib.parse.urlsplit(url)
    if (
        parsed.scheme != "https"
        or parsed.netloc != S3_HOST
        or parsed.hostname != S3_HOST
        or parsed.port is not None
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query != ""
        or parsed.fragment != ""
        or not parsed.path.startswith("/roman/public/1018/L2/")
    ):
        raise ValidationError(f"Refusing non-whitelisted URL: {url!r}")


def _parse_content_length(headers: Any) -> int | None:
    raw = headers.get("Content-Length") if headers is not None else None
    if raw is None or str(raw).strip() == "":
        return None
    s = str(raw).strip()
    if not s.isdigit():
        raise ValidationError(f"Invalid Content-Length header: {raw!r}")
    return int(s)


def download_bytes(
    url: str,
    budget: ByteBudget,
    *,
    opener: Any = None,
    max_file_bytes: int = MAX_FILE_BYTES,
    max_attempts: int = MAX_ATTEMPTS,
    timeout: float = HTTP_TIMEOUT,
    backoff_base: float = 1.0,
) -> bytes:
    """Stream one object into memory with per-file cap, shared cap, and retry accounting."""
    _check_url_exact(url)
    if max_attempts < 1:
        raise ValidationError("max_attempts must be >= 1")
    active_opener = opener if opener is not None else build_strict_opener()
    last_exc: Exception | None = None

    for attempt in range(max_attempts):
        if budget.remaining() <= 0:
            raise BudgetExceededError(
                f"Shared download cap exhausted ({budget.used}/{budget.max_bytes} bytes)"
            )
        try:
            req = urllib.request.Request(url, method="GET")
            with active_opener.open(req, timeout=timeout) as resp:
                status = getattr(resp, "status", None)
                if status is None and hasattr(resp, "getcode"):
                    status = resp.getcode()
                if status is not None and 300 <= int(status) < 400:
                    raise RedirectNotAllowedError(f"HTTP redirect {status} blocked")
                if status is not None and int(status) != 200:
                    raise urllib.error.HTTPError(
                        url, int(status), f"Unexpected HTTP status {status}", resp.headers, None
                    )
                final_url = resp.geturl() if hasattr(resp, "geturl") else url
                if final_url != url:
                    raise RedirectNotAllowedError(
                        f"Response URL mismatch ({final_url!r} != {url!r})"
                    )

                expected_len = _parse_content_length(getattr(resp, "headers", None))
                if expected_len is not None:
                    if expected_len > max_file_bytes:
                        raise FileTooLargeError(
                            f"Content-Length {expected_len} exceeds {max_file_bytes} bytes"
                        )
                    if expected_len > budget.remaining():
                        raise BudgetExceededError(
                            f"Content-Length {expected_len} exceeds remaining cap "
                            f"{budget.remaining()} bytes"
                        )

                buf = bytearray()
                while True:
                    rem_file = max_file_bytes - len(buf)
                    rem_budget = budget.remaining()
                    to_read = min(CHUNK_SIZE, rem_file + 1, rem_budget + 1)
                    chunk = resp.read(to_read)
                    if not chunk:
                        break
                    budget.consume(len(chunk))
                    if len(buf) + len(chunk) > max_file_bytes:
                        raise FileTooLargeError(
                            f"Downloaded size {len(buf) + len(chunk)} exceeds {max_file_bytes} bytes"
                        )
                    buf.extend(chunk)

                if expected_len is not None and len(buf) != expected_len:
                    raise OSError(
                        f"Truncated response: got {len(buf)} bytes, expected {expected_len}"
                    )
                return bytes(buf)

        except (
            ValidationError,
            RedirectNotAllowedError,
            FileTooLargeError,
            BudgetExceededError,
        ):
            raise
        except urllib.error.HTTPError as exc:
            if 300 <= exc.code < 400:
                raise RedirectNotAllowedError(f"HTTP redirect {exc.code} blocked") from exc
            last_exc = exc
            if exc.code not in RETRYABLE_HTTP_STATUS or attempt == max_attempts - 1:
                raise
        except (urllib.error.URLError, http.client.HTTPException, OSError, TimeoutError) as exc:
            last_exc = exc
            if attempt == max_attempts - 1:
                raise

        if backoff_base > 0:
            time.sleep(backoff_base * (2 ** attempt))

    assert last_exc is not None
    raise last_exc


def _to_scalar_float(val: Any) -> float:
    arr = np.asarray(getattr(val, "value", val), dtype=np.float64)
    if arr.size != 1:
        raise ValueError(f"Expected scalar float from WCS invert, got shape {arr.shape}")
    return float(arr.reshape(-1)[0])


def compute_first_star_jacobian(
    wcs: Any, ra0: float, dec0: float, x0: float, y0: float
) -> np.ndarray:
    """Compute 2x2 Jacobian d(x,y)/d(East,North) in px/arcsec at star 0."""
    cosd = math.cos(math.radians(dec0))
    if abs(cosd) < 1e-12 or not (math.isfinite(x0) and math.isfinite(y0)):
        return np.full((2, 2), np.nan, dtype=np.float64)
    x_ra, y_ra = wcs.invert(ra0 + EPS_DEG / cosd, dec0)
    x_dc, y_dc = wcs.invert(ra0, dec0 + EPS_DEG)
    return np.array(
        [
            [
                (_to_scalar_float(x_ra) - x0) / EPS_AS,
                (_to_scalar_float(x_dc) - x0) / EPS_AS,
            ],
            [
                (_to_scalar_float(y_ra) - y0) / EPS_AS,
                (_to_scalar_float(y_dc) - y0) / EPS_AS,
            ],
        ],
        dtype=np.float64,
    )


def slice_stamps(
    data: np.ndarray,
    err: np.ndarray,
    dq: np.ndarray,
    xs: np.ndarray,
    ys: np.ndarray,
    half: int = HALF_WIDTH,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Slice (2*half+1)x(2*half+1) cutouts; off-chip stars get NaN and all-ones DQ."""
    if data.ndim != 2 or err.shape != data.shape or dq.shape != data.shape:
        raise ValueError(
            f"Expected matching 2D arrays, got data={data.shape}, err={err.shape}, dq={dq.shape}"
        )
    h, w = data.shape
    sz = 2 * half + 1
    n = len(xs)
    d_out = np.full((n, sz, sz), np.nan, dtype=np.float32)
    e_out = np.full((n, sz, sz), np.nan, dtype=np.float32)
    q_out = np.full((n, sz, sz), OFF_CHIP_DQ, dtype=np.uint32)

    for k in range(n):
        xf = float(xs[k])
        yf = float(ys[k])
        if not (math.isfinite(xf) and math.isfinite(yf)):
            continue
        u = int(round(xf))
        v = int(round(yf))
        if half <= u < w - half and half <= v < h - half:
            sl = (slice(v - half, v + half + 1), slice(u - half, u + half + 1))
            d_out[k] = data[sl]
            e_out[k] = err[sl]
            q_out[k] = dq[sl]
    return d_out, e_out, q_out


def extract_exposure_from_asdf(
    buf: bytes,
    stars: dict[str, np.ndarray],
    expected_t: float,
) -> dict[str, np.ndarray]:
    """Validate ASDF checksums, check UTC MJD midpoint, and extract cutouts for one exposure."""
    import asdf

    ra = stars["ra"]
    dec = stars["dec"]
    star_ids = stars["id"]
    n_stars = len(star_ids)
    if n_stars == 0:
        raise ValidationError("At least one star is required for epoch")

    with asdf.open(io.BytesIO(buf), lazy_load=True, memmap=False, validate_checksums=True) as a:
        roman = a["roman"]
        meta = roman["meta"]
        wcs = meta["wcs"]
        obs = meta["exposure"]
        mid = obs["start_time"] + (obs["end_time"] - obs["start_time"]) / 2
        mjd = float(mid.utc.mjd)

        if not math.isfinite(mjd):
            raise TimeCheckError(f"Non-finite UTC MJD midpoint: {mjd!r}")
        dt_sec = abs((mjd - MJD_ZERO) - expected_t) * 86400.0
        if dt_sec > TIME_TOL_SEC:
            raise TimeCheckError(
                f"UTC MJD midpoint {mjd:.8f} (t_obs={mjd - MJD_ZERO:.8f}) disagrees with "
                f"frame t={expected_t:.8f} by {dt_sec:.3f} s (> {TIME_TOL_SEC:.1f} s)",
                mjd=mjd,
            )

        x_raw, y_raw = wcs.invert(ra, dec)
        x = np.atleast_1d(np.asarray(getattr(x_raw, "value", x_raw), dtype=np.float64)).reshape(-1)
        y = np.atleast_1d(np.asarray(getattr(y_raw, "value", y_raw), dtype=np.float64)).reshape(-1)
        if x.shape != (n_stars,) or y.shape != (n_stars,):
            raise ValueError(
                f"Unexpected WCS invert shapes: x={x.shape}, y={y.shape}, expected ({n_stars},)"
            )

        jac = compute_first_star_jacobian(wcs, float(ra[0]), float(dec[0]), float(x[0]), float(y[0]))

        data_arr = np.asarray(getattr(roman["data"], "value", roman["data"]), dtype=np.float32)
        err_arr = np.asarray(getattr(roman["err"], "value", roman["err"]), dtype=np.float32)
        dq_arr = np.asarray(getattr(roman["dq"], "value", roman["dq"]), dtype=np.uint32)
        d_out, e_out, q_out = slice_stamps(data_arr, err_arr, dq_arr, x, y, HALF_WIDTH)
        del data_arr, err_arr, dq_arr

    return {
        "id": star_ids.astype(np.int64, copy=True),
        "x": x,
        "y": y,
        "data": d_out,
        "err": e_out,
        "dq": q_out,
        "jac": jac,
        "mjd": np.float64(mjd),
        "ra": ra.astype(np.float64, copy=True),
        "dec": dec.astype(np.float64, copy=True),
    }


def _parse_strict_int(val: Any, col_name: str, row_idx: int) -> int:
    if pd.isna(val) or isinstance(val, bool):
        raise ValidationError(f"Row {row_idx}: invalid integer in {col_name!r}: {val!r}")
    if isinstance(val, (int, np.integer)):
        return int(val)
    if isinstance(val, (float, np.floating)):
        if math.isfinite(float(val)) and float(val).is_integer():
            return int(val)
        raise ValidationError(f"Row {row_idx}: non-integer float in {col_name!r}: {val!r}")
    s = str(val).strip()
    try:
        return int(s)
    except ValueError as exc:
        raise ValidationError(f"Row {row_idx}: invalid integer in {col_name!r}: {val!r}") from exc


def _parse_finite_float(val: Any, col_name: str, row_idx: int) -> float:
    if pd.isna(val) or isinstance(val, bool):
        raise ValidationError(f"Row {row_idx}: invalid float in {col_name!r}: {val!r}")
    try:
        f = float(val)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"Row {row_idx}: invalid float in {col_name!r}: {val!r}") from exc
    if not math.isfinite(f):
        raise ValidationError(f"Row {row_idx}: non-finite float in {col_name!r}: {val!r}")
    return f


def load_frames_csv(path: Path) -> list[dict[str, Any]]:
    """Load and validate frame.csv using pandas."""
    df = pd.read_csv(path, dtype={"epoch": "object", "key": "object"})
    required = {"epoch", "i", "key", "t"}
    missing = required - set(df.columns)
    if missing:
        raise ValidationError(f"frame.csv missing columns: {sorted(missing)}")
    if len(df) == 0:
        raise ValidationError("frame.csv contains no rows")

    rows: list[dict[str, Any]] = []
    seen: set[tuple[str, int]] = set()
    for idx, rec in enumerate(df.itertuples(index=False)):
        ep_raw = getattr(rec, "epoch")
        if pd.isna(ep_raw):
            raise ValidationError(f"frame.csv row {idx}: missing epoch")
        ep = str(ep_raw).strip()
        if ep not in EPOCH_DETECTOR:
            raise ValidationError(f"frame.csv row {idx}: invalid epoch {ep!r}")

        frame_i = _parse_strict_int(getattr(rec, "i"), "i", idx)
        if frame_i < 0:
            raise ValidationError(f"frame.csv row {idx}: i must be >= 0, got {frame_i}")
        if (ep, frame_i) in seen:
            raise ValidationError(f"frame.csv row {idx}: duplicate (epoch, i)=({ep!r}, {frame_i})")
        seen.add((ep, frame_i))

        key_raw = getattr(rec, "key")
        key = "" if pd.isna(key_raw) else str(key_raw)
        t_val = _parse_finite_float(getattr(rec, "t"), "t", idx)
        rows.append({"order": idx, "epoch": ep, "i": frame_i, "key": key, "t": t_val})
    return rows


def load_stars_csv(path: Path) -> dict[str, dict[str, np.ndarray]]:
    """Load stars.csv using pandas, grouped by epoch in preserved row order."""
    df = pd.read_csv(path, dtype={"epoch": "object"})
    required = {"epoch", "id", "ra", "dec"}
    missing = required - set(df.columns)
    if missing:
        raise ValidationError(f"stars.csv missing columns: {sorted(missing)}")

    grouped: dict[str, list[tuple[int, float, float]]] = {"A": [], "B": []}
    for idx, rec in enumerate(df.itertuples(index=False)):
        ep_raw = getattr(rec, "epoch")
        if pd.isna(ep_raw):
            raise ValidationError(f"stars.csv row {idx}: missing epoch")
        ep = str(ep_raw).strip()
        if ep not in EPOCH_DETECTOR:
            raise ValidationError(f"stars.csv row {idx}: invalid epoch {ep!r}")
        star_id = _parse_strict_int(getattr(rec, "id"), "id", idx)
        ra = _parse_finite_float(getattr(rec, "ra"), "ra", idx)
        dec = _parse_finite_float(getattr(rec, "dec"), "dec", idx)
        if not (-90.0 <= dec <= 90.0):
            raise ValidationError(f"stars.csv row {idx}: dec out of [-90, 90]: {dec}")
        grouped[ep].append((star_id, ra, dec))

    out: dict[str, dict[str, np.ndarray]] = {}
    for ep, items in grouped.items():
        if items:
            out[ep] = {
                "id": np.array([x[0] for x in items], dtype=np.int64),
                "ra": np.array([x[1] for x in items], dtype=np.float64),
                "dec": np.array([x[2] for x in items], dtype=np.float64),
            }
    return out


def write_npz_atomic(path: Path, arrays: dict[str, np.ndarray]) -> None:
    """Write a compressed .npz atomically into path.parent."""
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".npz", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as fh:
            np.savez_compressed(fh, **arrays)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def write_log_csv_atomic(path: Path, rows: list[dict[str, Any]]) -> None:
    """Write outputdir/log.csv atomically with exact column order."""
    df = pd.DataFrame(rows, columns=LOG_COLUMNS)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".csv", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            df.to_csv(fh, index=False)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _clean_error(exc: BaseException) -> str:
    msg = f"{type(exc).__name__}: {exc}"
    return " ".join(msg.split())


def run(
    frame_csv: Path,
    stars_csv: Path,
    outputdir: Path,
    *,
    workers: int = MAX_WORKERS,
    max_gib: float = DEFAULT_MAX_GIB,
    opener: Any = None,
    max_file_bytes: int = MAX_FILE_BYTES,
    backoff_base: float = 1.0,
) -> int:
    """Stream all requested exposures concurrently and write cutouts plus log.csv."""
    if not (1 <= workers <= MAX_WORKERS):
        raise ValidationError(f"--workers must be in 1..{MAX_WORKERS}, got {workers}")
    if not (math.isfinite(max_gib) and max_gib > 0):
        raise ValidationError(f"--max-gib must be positive and finite, got {max_gib}")

    frames = load_frames_csv(Path(frame_csv))
    stars_by_epoch = load_stars_csv(Path(stars_csv))
    for ep in sorted({f["epoch"] for f in frames}):
        if ep not in stars_by_epoch:
            raise ValidationError(f"stars.csv has no rows for requested epoch {ep!r}")

    out_path = Path(outputdir)
    out_path.mkdir(parents=True, exist_ok=True)
    budget = ByteBudget(int(max_gib * GIB))
    t0 = time.monotonic()

    def process_one(row: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        ep = row["epoch"]
        frame_i = row["i"]
        key = row["key"]
        t_val = row["t"]
        sha = ""
        nbytes = 0
        mjd_val = float("nan")
        try:
            url = validate_key_and_url(key, ep)
            buf = download_bytes(
                url,
                budget,
                opener=opener,
                max_file_bytes=max_file_bytes,
                max_attempts=MAX_ATTEMPTS,
                timeout=HTTP_TIMEOUT,
                backoff_base=backoff_base,
            )
            nbytes = len(buf)
            sha = hashlib.sha256(buf).hexdigest()
            arrays = extract_exposure_from_asdf(buf, stars_by_epoch[ep], t_val)
            del buf
            mjd_val = float(arrays["mjd"])
            npz_path = out_path / f"{ep}{frame_i:03d}.npz"
            write_npz_atomic(npz_path, arrays)
            del arrays
            return row["order"], {
                "epoch": ep,
                "i": frame_i,
                "key": key,
                "t": t_val,
                "mjd": mjd_val,
                "sha256": sha,
                "bytes": nbytes,
                "status": "ok",
                "error": "",
            }
        except Exception as exc:
            if isinstance(exc, TimeCheckError):
                mjd_val = exc.mjd
            return row["order"], {
                "epoch": ep,
                "i": frame_i,
                "key": key,
                "t": t_val,
                "mjd": mjd_val,
                "sha256": sha,
                "bytes": nbytes,
                "status": "error",
                "error": _clean_error(exc),
            }

    total = len(frames)
    results: list[dict[str, Any] | None] = [None] * total
    done = 0
    ok_count = 0
    err_count = 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(process_one, row) for row in frames]
        for fut in concurrent.futures.as_completed(futures):
            order_idx, rec = fut.result()
            results[order_idx] = rec
            done += 1
            if rec["status"] == "ok":
                ok_count += 1
            else:
                err_count += 1
            if done % 10 == 0 or done == total:
                elapsed = time.monotonic() - t0
                print(
                    f"progress {done}/{total} ok={ok_count} err={err_count} "
                    f"streamed={budget.used / GIB:.3f}GiB elapsed={elapsed:.1f}s",
                    flush=True,
                )

    ordered_rows = [r for r in results if r is not None]
    write_log_csv_atomic(out_path / "log.csv", ordered_rows)
    return 0 if err_count == 0 and ok_count == total else 1


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Stream Roman Program 1018 L2 ASDF frames in memory and save 21x21 cutouts."
    )
    parser.add_argument("frame_csv", type=Path, help="Input frame.csv (epoch,i,key,t)")
    parser.add_argument("stars_csv", type=Path, help="Input stars.csv (epoch,id,ra,dec)")
    parser.add_argument("outputdir", type=Path, help="Output directory for .npz files and log.csv")
    parser.add_argument(
        "--workers",
        type=int,
        default=MAX_WORKERS,
        help=f"Concurrent streaming workers (1..{MAX_WORKERS}, default {MAX_WORKERS})",
    )
    parser.add_argument(
        "--max-gib",
        type=float,
        default=DEFAULT_MAX_GIB,
        help=f"Shared download cap in GiB including retries (default {DEFAULT_MAX_GIB:g})",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        return run(
            args.frame_csv,
            args.stars_csv,
            args.outputdir,
            workers=args.workers,
            max_gib=args.max_gib,
        )
    except Exception as exc:
        print(f"ERROR: {_clean_error(exc)}", file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
