"""Standalone streamer for frozen Roman Older57 (Programs 1028/1035) L2 cutouts.

Generated from base.py by prepare.py. Streams ONLY the literal frozen frame.csv
L2 exposures (groups A, B, C) strictly from https://stpubdata.s3.amazonaws.com/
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
EPOCH_SPECS: dict[str, dict[str, Any]] = {
    "A": {
        "star": 31080,
        "program": "1028",
        "visit_prefix": "01028",
        "detectors": ("wfi06",),
        "filter": "f146",
    },
    "B": {
        "star": 11637,
        "program": "1028",
        "visit_prefix": "01028",
        "detectors": ("wfi04", "wfi08"),
        "filter": "f146",
    },
    "C": {
        "star": 11637,
        "program": "1035",
        "visit_prefix": "01035",
        "detectors": ("wfi08",),
        "filter": "f158",
    },
}
EPOCH_DETECTOR: dict[str, tuple[str, ...]] = {
    ep: spec["detectors"] for ep, spec in EPOCH_SPECS.items()
}
KEY_PATTERNS: dict[str, re.Pattern[str]] = {
    ep: re.compile(
        rf"\Aroman/public/{spec['program']}/L2/"
        rf"r{spec['visit_prefix']}[0-9]{{14}}_[0-9]{{4}}_"
        rf"(?:{'|'.join(spec['detectors'])})_{spec['filter']}_cal\.asdf\Z",
        re.ASCII,
    )
    for ep, spec in EPOCH_SPECS.items()
}
TIME_MATCH_TOL_DAYS = 1e-10

FROZEN_FRAMES: tuple[tuple[str, int, str, float], ...] = (
    ('A', 0, 'roman/public/1028/L2/r0102801001001003001_0001_wfi06_f146_cal.asdf', -63.492304722225526),
    ('A', 1, 'roman/public/1028/L2/r0102801001001003001_0002_wfi06_f146_cal.asdf', -63.491428119217744),
    ('A', 2, 'roman/public/1028/L2/r0102801002001003001_0001_wfi06_f146_cal.asdf', -60.5033981539309),
    ('A', 3, 'roman/public/1028/L2/r0102801002001003001_0002_wfi06_f146_cal.asdf', -60.50252155092312),
    ('A', 4, 'roman/public/1028/L2/r0102803004001003001_0001_wfi06_f146_cal.asdf', -58.432271278928965),
    ('A', 5, 'roman/public/1028/L2/r0102803004001004001_0001_wfi06_f146_cal.asdf', -58.419281660884735),
    ('A', 6, 'roman/public/1028/L2/r0102803004001005001_0001_wfi06_f146_cal.asdf', -58.41351582175412),
    ('A', 7, 'roman/public/1028/L2/r0102803004001005001_0002_wfi06_f146_cal.asdf', -58.412639218746335),
    ('A', 8, 'roman/public/1028/L2/r0102803004001006001_0001_wfi06_f146_cal.asdf', -58.392889097223815),
    ('A', 9, 'roman/public/1028/L2/r0102803004001007001_0001_wfi06_f146_cal.asdf', -58.37869467014389),
    ('A', 10, 'roman/public/1028/L2/r0102804005001001001_0001_wfi06_f146_cal.asdf', -56.71176372106129),
    ('A', 11, 'roman/public/1028/L2/r0102804005001002001_0001_wfi06_f146_cal.asdf', -56.70448640624818),
    ('A', 12, 'roman/public/1028/L2/r0102804005001005001_0001_wfi06_f146_cal.asdf', -56.68923740161699),
    ('A', 13, 'roman/public/1028/L2/r0102804005001005001_0002_wfi06_f146_cal.asdf', -56.68836079860921),
    ('A', 14, 'roman/public/1028/L2/r0102804005001006001_0001_wfi06_f146_cal.asdf', -56.68325168402225),
    ('A', 15, 'roman/public/1028/L2/r0102805006001001001_0001_wfi06_f146_cal.asdf', -44.49357064814831),
    ('A', 16, 'roman/public/1028/L2/r0102805006001001001_0002_wfi06_f146_cal.asdf', -44.492694045140524),
    ('B', 0, 'roman/public/1028/L2/r0102801001001003001_0001_wfi04_f146_cal.asdf', -63.492304722225526),
    ('B', 1, 'roman/public/1028/L2/r0102801001001003001_0002_wfi04_f146_cal.asdf', -63.491428119217744),
    ('B', 2, 'roman/public/1028/L2/r0102804005001001001_0001_wfi04_f146_cal.asdf', -56.71176372106129),
    ('B', 3, 'roman/public/1028/L2/r0102805006001001001_0001_wfi04_f146_cal.asdf', -44.49357064814831),
    ('B', 4, 'roman/public/1028/L2/r0102805006001001001_0002_wfi04_f146_cal.asdf', -44.492694045140524),
    ('B', 5, 'roman/public/1028/L2/r0102809010001001001_0001_wfi08_f146_cal.asdf', -39.524389947910095),
    ('B', 6, 'roman/public/1028/L2/r0102809010001003001_0001_wfi08_f146_cal.asdf', -39.51588212962815),
    ('B', 7, 'roman/public/1028/L2/r0102809010001003001_0002_wfi08_f146_cal.asdf', -39.515005526613095),
    ('B', 8, 'roman/public/1028/L2/r0102810011001001001_0001_wfi08_f146_cal.asdf', -38.24486552661983),
    ('B', 9, 'roman/public/1028/L2/r0102810011001002001_0001_wfi08_f146_cal.asdf', -38.24369531829143),
    ('B', 10, 'roman/public/1028/L2/r0102810011001003001_0001_wfi08_f146_cal.asdf', -38.24281871527637),
    ('B', 11, 'roman/public/1028/L2/r0102810011001003001_0002_wfi08_f146_cal.asdf', -38.24194211226131),
    ('B', 12, 'roman/public/1028/L2/r0102811012001001001_0001_wfi08_f146_cal.asdf', -37.024598674761364),
    ('B', 13, 'roman/public/1028/L2/r0102811012001002001_0001_wfi08_f146_cal.asdf', -37.018658420143765),
    ('B', 14, 'roman/public/1028/L2/r0102811012001003001_0001_wfi08_f146_cal.asdf', -37.0138384027814),
    ('B', 15, 'roman/public/1028/L2/r0102811012001004001_0001_wfi08_f146_cal.asdf', -37.01089749421226),
    ('B', 16, 'roman/public/1028/L2/r0102811012001005001_0001_wfi08_f146_cal.asdf', -37.006840862261015),
    ('B', 17, 'roman/public/1028/L2/r0102811012001005001_0002_wfi08_f146_cal.asdf', -37.00596425926051),
    ('B', 18, 'roman/public/1028/L2/r0102812013001001001_0001_wfi08_f146_cal.asdf', -35.57643808449211),
    ('B', 19, 'roman/public/1028/L2/r0102812013001002001_0001_wfi08_f146_cal.asdf', -35.57556148726144),
    ('B', 20, 'roman/public/1028/L2/r0102812013001002001_0002_wfi08_f146_cal.asdf', -35.574684878476546),
    ('C', 0, 'roman/public/1035/L2/r0103507005001001001_0001_wfi08_f158_cal.asdf', -39.71988957175927),
    ('C', 1, 'roman/public/1035/L2/r0103507005001001001_0002_wfi08_f158_cal.asdf', -39.717877031245735),
    ('C', 2, 'roman/public/1035/L2/r0103507005001001001_0005_wfi08_f158_cal.asdf', -39.711875549764954),
    ('C', 3, 'roman/public/1035/L2/r0103507005001003001_0001_wfi08_f158_cal.asdf', -39.70699287037132),
    ('C', 4, 'roman/public/1035/L2/r0103507005001003001_0002_wfi08_f158_cal.asdf', -39.70428290509153),
    ('C', 5, 'roman/public/1035/L2/r0103507005001003001_0005_wfi08_f158_cal.asdf', -39.69626052083913),
    ('C', 6, 'roman/public/1035/L2/r0103507006001001001_0001_wfi08_f158_cal.asdf', -39.693553263889044),
    ('C', 7, 'roman/public/1035/L2/r0103507006001001001_0002_wfi08_f158_cal.asdf', -39.69082795717259),
    ('C', 8, 'roman/public/1035/L2/r0103507006001001001_0005_wfi08_f158_cal.asdf', -39.68283178819547),
    ('C', 9, 'roman/public/1035/L2/r0103507006001003001_0001_wfi08_f158_cal.asdf', -39.679942939808825),
    ('C', 10, 'roman/public/1035/L2/r0103507006001003001_0002_wfi08_f158_cal.asdf', -39.677199542820745),
    ('C', 11, 'roman/public/1035/L2/r0103507006001003001_0005_wfi08_f158_cal.asdf', -39.66946083911898),
    ('C', 12, 'roman/public/1035/L2/r0103508012001001001_0001_wfi08_f158_cal.asdf', -35.752203200230724),
    ('C', 13, 'roman/public/1035/L2/r0103508012001001001_0002_wfi08_f158_cal.asdf', -35.75019066550885),
    ('C', 14, 'roman/public/1035/L2/r0103508012001001001_0005_wfi08_f158_cal.asdf', -35.74408076967666),
    ('C', 15, 'roman/public/1035/L2/r0103508012001003001_0001_wfi08_f158_cal.asdf', -35.74127322337881),
    ('C', 16, 'roman/public/1035/L2/r0103508012001003001_0002_wfi08_f158_cal.asdf', -35.73926068865694),
    ('C', 17, 'roman/public/1035/L2/r0103508012001003001_0005_wfi08_f158_cal.asdf', -35.73325920717616),
    ('C', 18, 'roman/public/1035/L2/r0103508013001001001_0001_wfi08_f158_cal.asdf', -35.73124666087824),
    ('C', 19, 'roman/public/1035/L2/r0103508013001001001_0002_wfi08_f158_cal.asdf', -35.72927026041725),
    ('C', 20, 'roman/public/1035/L2/r0103508013001001001_0005_wfi08_f158_cal.asdf', -35.72319651041471),
    ('C', 21, 'roman/public/1035/L2/r0103508013001003001_0001_wfi08_f158_cal.asdf', -35.72024441551184),
    ('C', 22, 'roman/public/1035/L2/r0103508013001003001_0002_wfi08_f158_cal.asdf', -35.71823186921392),
    ('C', 23, 'roman/public/1035/L2/r0103508013001003001_0005_wfi08_f158_cal.asdf', -35.71215811921138),
)
FROZEN_BY_EPOCH_I: dict[tuple[str, int], tuple[str, float]] = {
    (ep, frame_i): (key, t_val) for ep, frame_i, key, t_val in FROZEN_FRAMES
}
FROZEN_BY_KEY: dict[str, tuple[str, int, float]] = {
    key: (ep, frame_i, t_val) for ep, frame_i, key, t_val in FROZEN_FRAMES
}
FROZEN_KEYS_BY_EPOCH: dict[str, frozenset[str]] = {
    ep: frozenset(key for f_ep, _, key, _ in FROZEN_FRAMES if f_ep == ep)
    for ep in EPOCH_SPECS
}
FROZEN_URLS: frozenset[str] = frozenset(
    S3_BASE + key for _, _, key, _ in FROZEN_FRAMES
)

MAX_WORKERS = 4
MAX_GIB = 20.0
DEFAULT_MAX_GIB = MAX_GIB
GIB = 1024 ** 3
MAX_TOTAL_BYTES = int(MAX_GIB * GIB)
MAX_FILE_BYTES = 320 * 1024 * 1024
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
        if isinstance(max_bytes, bool) or max_bytes <= 0:
            raise ValidationError(f"max_bytes must be positive, got {max_bytes}")
        if int(max_bytes) > MAX_TOTAL_BYTES:
            raise ValidationError(
                f"max_bytes {max_bytes} exceeds hard cap {MAX_TOTAL_BYTES} bytes"
            )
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
    """Strictly validate Roman L2 key structure, frozen membership, and exact HTTPS URL."""
    if epoch not in KEY_PATTERNS:
        valid = ', '.join(sorted(KEY_PATTERNS))
        raise ValidationError(f"Invalid epoch {epoch!r}: expected one of {valid}")
    if not isinstance(key, str) or not KEY_PATTERNS[epoch].match(key):
        spec = EPOCH_SPECS[epoch]
        dets = "|".join(spec["detectors"])
        raise ValidationError(
            f"Disallowed key {key!r} for epoch {epoch} (expected "
            f"roman/public/{spec['program']}/L2/r{spec['visit_prefix']}<14 digits>_"
            f"<4 digits>_({dets})_{spec['filter']}_cal.asdf)"
        )
    if key not in FROZEN_KEYS_BY_EPOCH[epoch]:
        raise ValidationError(
            f"Key {key!r} is not in frozen manifest for epoch {epoch!r}"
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
        or url not in FROZEN_URLS
    ):
        raise ValidationError(f"URL failed strict host/path verification: {url!r}")
    return url


def validate_frozen_frame_row(
    epoch: str, frame_i: int, key: str, t_val: float, row_idx: int = 0
) -> str:
    """Verify a frame row matches a literal frozen (epoch, i, key, t) entry."""
    if isinstance(frame_i, bool) or not isinstance(frame_i, int) or frame_i < 0:
        raise ValidationError(f"frame.csv row {row_idx}: invalid i {frame_i!r}")
    if isinstance(t_val, bool) or not isinstance(t_val, (int, float)) or not math.isfinite(t_val):
        raise ValidationError(f"frame.csv row {row_idx}: invalid t {t_val!r}")
    url = validate_key_and_url(key, epoch)
    expected = FROZEN_BY_EPOCH_I.get((epoch, frame_i))
    if expected is None:
        raise ValidationError(
            f"frame.csv row {row_idx}: (epoch, i)=({epoch!r}, {frame_i}) not in frozen manifest"
        )
    exp_key, exp_t = expected
    if key != exp_key:
        raise ValidationError(
            f"frame.csv row {row_idx}: key {key!r} does not match frozen key "
            f"{exp_key!r} for ({epoch!r}, {frame_i})"
        )
    if abs(float(t_val) - exp_t) > TIME_MATCH_TOL_DAYS:
        raise ValidationError(
            f"frame.csv row {row_idx}: t={t_val!r} disagrees with frozen "
            f"t={exp_t!r} by {abs(float(t_val) - exp_t):.3e} d (> {TIME_MATCH_TOL_DAYS:.1e} d)"
        )
    return url


def _check_url_exact(url: str) -> None:
    if not isinstance(url, str):
        raise ValidationError(f"Refusing non-string URL: {url!r}")
    parsed = urllib.parse.urlsplit(url)
    key = parsed.path[1:] if parsed.path.startswith("/") else ""
    frozen = FROZEN_BY_KEY.get(key)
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
        or frozen is None
        or not KEY_PATTERNS[frozen[0]].match(key)
        or url not in FROZEN_URLS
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
    if isinstance(max_file_bytes, bool) or not (1 <= max_file_bytes <= MAX_FILE_BYTES):
        raise ValidationError(
            f"max_file_bytes must be in 1..{MAX_FILE_BYTES}, got {max_file_bytes}"
        )
    if budget.max_bytes > MAX_TOTAL_BYTES:
        raise ValidationError(
            f"Budget max_bytes {budget.max_bytes} exceeds hard cap {MAX_TOTAL_BYTES}"
        )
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
    """Load and strictly validate frame.csv rows against the frozen manifest."""
    df = pd.read_csv(path, dtype={"epoch": "object", "key": "object"})
    required = {"epoch", "i", "key", "t"}
    missing = required - set(df.columns)
    if missing:
        raise ValidationError(f"frame.csv missing columns: {sorted(missing)}")
    if len(df) == 0:
        raise ValidationError("frame.csv contains no rows")

    rows: list[dict[str, Any]] = []
    seen_epoch_i: set[tuple[str, int]] = set()
    seen_keys: set[str] = set()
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
        if (ep, frame_i) in seen_epoch_i:
            raise ValidationError(f"frame.csv row {idx}: duplicate (epoch, i)=({ep!r}, {frame_i})")
        seen_epoch_i.add((ep, frame_i))

        key_raw = getattr(rec, "key")
        key = "" if pd.isna(key_raw) else str(key_raw)
        if key in seen_keys:
            raise ValidationError(f"frame.csv row {idx}: duplicate key {key!r}")
        seen_keys.add(key)

        t_val = _parse_finite_float(getattr(rec, "t"), "t", idx)
        validate_frozen_frame_row(ep, frame_i, key, t_val, row_idx=idx)
        rows.append({"order": idx, "epoch": ep, "i": frame_i, "key": key, "t": t_val})
    return rows


def load_stars_csv(path: Path) -> dict[str, dict[str, np.ndarray]]:
    """Load stars.csv using pandas, grouped by epoch in preserved row order."""
    df = pd.read_csv(path, dtype={"epoch": "object"})
    required = {"epoch", "id", "ra", "dec"}
    missing = required - set(df.columns)
    if missing:
        raise ValidationError(f"stars.csv missing columns: {sorted(missing)}")

    grouped: dict[str, list[tuple[int, float, float]]] = {ep: [] for ep in KEY_PATTERNS}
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
    if isinstance(workers, bool) or not (1 <= workers <= MAX_WORKERS):
        raise ValidationError(f"--workers must be in 1..{MAX_WORKERS}, got {workers}")
    if isinstance(max_gib, bool) or not (math.isfinite(max_gib) and 0 < max_gib <= MAX_GIB):
        raise ValidationError(
            f"--max-gib must be finite in (0, {MAX_GIB:g}], got {max_gib}"
        )
    if isinstance(max_file_bytes, bool) or not (1 <= max_file_bytes <= MAX_FILE_BYTES):
        raise ValidationError(
            f"max_file_bytes must be in 1..{MAX_FILE_BYTES}, got {max_file_bytes}"
        )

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
        description="Stream frozen Roman Older57 (Programs 1028/1035) L2 ASDF cutouts."
    )
    parser.add_argument("frame_csv", type=Path, help="Input frame.csv (frozen manifest or pilot subset)")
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
        help=f"Shared download cap in GiB including retries (<= {MAX_GIB:g}, default {DEFAULT_MAX_GIB:g})",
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
