"""Standalone streamer wrapper for Roman additional epochs O, T, and N.

Reuses the verified get.py driver (network, redirect, byte-budget, retry,
ASDF checksum, UTC MJD time-check, off-chip DQ, atomic output, CLI, and logging
safeguards) with a strict whitelist for:
  - O: Roman program 1008, detector wfi12 or wfi18, imaging filters
  - T: Roman program 1035, detector wfi15, filter f158 only
  - N: Roman program 1006, detector wfi12, wfi17, or wfi18, imaging filters
"""
from __future__ import annotations

import argparse
import contextlib
import re
import sys
import threading
import urllib.parse
from pathlib import Path
from typing import Any, Iterator

import get as driver

S3_HOST = driver.S3_HOST
S3_BASE = driver.S3_BASE
LOG_COLUMNS = driver.LOG_COLUMNS

ValidationError = driver.ValidationError
RedirectNotAllowedError = driver.RedirectNotAllowedError
FileTooLargeError = driver.FileTooLargeError
BudgetExceededError = driver.BudgetExceededError
TimeCheckError = driver.TimeCheckError
ByteBudget = driver.ByteBudget

ALL_FILTERS: tuple[str, ...] = (
    "f062",
    "f087",
    "f106",
    "f129",
    "f146",
    "f158",
    "f184",
    "f213",
)

EPOCH_SPECS: dict[str, dict[str, Any]] = {
    "O": {
        "program": "1008",
        "detectors": ("wfi12", "wfi18"),
        "filters": ALL_FILTERS,
    },
    "T": {
        "program": "1035",
        "detectors": ("wfi15",),
        "filters": ("f158",),
    },
    "N": {
        "program": "1006",
        "detectors": ("wfi12", "wfi17", "wfi18"),
        "filters": ALL_FILTERS,
    },
}

EPOCH_DETECTOR: dict[str, tuple[str, ...]] = {
    ep: spec["detectors"] for ep, spec in EPOCH_SPECS.items()
}


def _build_key_pattern(
    program: str, detectors: tuple[str, ...], filters: tuple[str, ...]
) -> re.Pattern[str]:
    det_alt = "|".join(re.escape(d) for d in detectors)
    flt_alt = "|".join(re.escape(f) for f in filters)
    # Leading 0 + 4-digit program + 14 digits = 19 digits total after r.
    return re.compile(
        rf"\Aroman/public/{re.escape(program)}/L2/"
        rf"r0{re.escape(program)}[0-9]{{14}}_[0-9]{{4}}_(?:{det_alt})_(?:{flt_alt})_cal\.asdf\Z",
        re.ASCII,
    )


KEY_PATTERNS: dict[str, re.Pattern[str]] = {
    ep: _build_key_pattern(spec["program"], spec["detectors"], spec["filters"])
    for ep, spec in EPOCH_SPECS.items()
}

_DRIVER_LOCK = threading.RLock()


def _check_url_exact(url: str) -> None:
    if not isinstance(url, str):
        raise ValidationError(f"Refusing non-whitelisted URL: {url!r}")
    parsed = urllib.parse.urlsplit(url)
    key = parsed.path[1:] if parsed.path.startswith("/") else ""
    if (
        parsed.scheme != "https"
        or parsed.netloc != S3_HOST
        or parsed.hostname != S3_HOST
        or parsed.port is not None
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query != ""
        or parsed.fragment != ""
        or not parsed.path.startswith("/")
        or not any(pattern.match(key) for pattern in KEY_PATTERNS.values())
        or url != S3_BASE + key
    ):
        raise ValidationError(f"Refusing non-whitelisted URL: {url!r}")


def validate_key_and_url(key: str, epoch: str) -> str:
    """Strictly whitelist S3 key (epoch-program-detector-filter pairing) and exact host URL."""
    if epoch not in KEY_PATTERNS:
        expected = ", ".join(repr(ep) for ep in EPOCH_SPECS)
        raise ValidationError(f"Invalid epoch {epoch!r}: expected one of {expected}")
    if not isinstance(key, str) or not KEY_PATTERNS[epoch].match(key):
        spec = EPOCH_SPECS[epoch]
        prog = spec["program"]
        dets = "|".join(spec["detectors"])
        flts = "|".join(spec["filters"])
        raise ValidationError(
            f"Disallowed key {key!r} for epoch {epoch} (expected roman/public/{prog}/L2/"
            f"r0{prog}<14 digits>_<4 digits>_({dets})_({flts})_cal.asdf; 19 digits after r)"
        )
    url = S3_BASE + key
    _check_url_exact(url)
    return url


def load_stars_csv(path: Path) -> dict[str, dict[str, Any]]:
    """Load stars.csv using pandas, grouped by epoch O, T, or N in preserved row order."""
    df = driver.pd.read_csv(path, dtype={"epoch": "object"})
    required = {"epoch", "id", "ra", "dec"}
    missing = required - set(df.columns)
    if missing:
        raise ValidationError(f"stars.csv missing columns: {sorted(missing)}")

    grouped: dict[str, list[tuple[int, float, float]]] = {ep: [] for ep in EPOCH_SPECS}
    for idx, rec in enumerate(df.itertuples(index=False)):
        ep_raw = getattr(rec, "epoch")
        if driver.pd.isna(ep_raw):
            raise ValidationError(f"stars.csv row {idx}: missing epoch")
        ep = str(ep_raw).strip()
        if ep not in EPOCH_SPECS:
            raise ValidationError(f"stars.csv row {idx}: invalid epoch {ep!r}")
        star_id = driver._parse_strict_int(getattr(rec, "id"), "id", idx)
        ra = driver._parse_finite_float(getattr(rec, "ra"), "ra", idx)
        dec = driver._parse_finite_float(getattr(rec, "dec"), "dec", idx)
        if not (-90.0 <= dec <= 90.0):
            raise ValidationError(f"stars.csv row {idx}: dec out of [-90, 90]: {dec}")
        grouped[ep].append((star_id, ra, dec))

    out: dict[str, dict[str, Any]] = {}
    for ep, items in grouped.items():
        if items:
            out[ep] = {
                "id": driver.np.array([x[0] for x in items], dtype=driver.np.int64),
                "ra": driver.np.array([x[1] for x in items], dtype=driver.np.float64),
                "dec": driver.np.array([x[2] for x in items], dtype=driver.np.float64),
            }
    return out


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Stream Roman Programs 1008 (O), 1035 (T), and 1006 (N) "
            "L2 ASDF frames in memory and save 21x21 cutouts."
        )
    )
    parser.add_argument("frame_csv", type=Path, help="Input frame.csv (epoch,i,key,t)")
    parser.add_argument("stars_csv", type=Path, help="Input stars.csv (epoch,id,ra,dec)")
    parser.add_argument("outputdir", type=Path, help="Output directory for .npz files and log.csv")
    parser.add_argument(
        "--workers",
        type=int,
        default=driver.MAX_WORKERS,
        help=f"Concurrent streaming workers (1..{driver.MAX_WORKERS}, default {driver.MAX_WORKERS})",
    )
    parser.add_argument(
        "--max-gib",
        type=float,
        default=driver.DEFAULT_MAX_GIB,
        help=f"Shared download cap in GiB including retries (default {driver.DEFAULT_MAX_GIB:g})",
    )
    return parser.parse_args(argv)


@contextlib.contextmanager
def _patched_driver() -> Iterator[Any]:
    with _DRIVER_LOCK:
        originals = {
            "EPOCH_DETECTOR": driver.EPOCH_DETECTOR,
            "KEY_PATTERNS": driver.KEY_PATTERNS,
            "validate_key_and_url": driver.validate_key_and_url,
            "_check_url_exact": driver._check_url_exact,
            "load_stars_csv": driver.load_stars_csv,
            "parse_args": driver.parse_args,
        }
        driver.EPOCH_DETECTOR = EPOCH_DETECTOR
        driver.KEY_PATTERNS = KEY_PATTERNS
        driver.validate_key_and_url = validate_key_and_url
        driver._check_url_exact = _check_url_exact
        driver.load_stars_csv = load_stars_csv
        driver.parse_args = parse_args
        try:
            yield driver
        finally:
            for name, value in originals.items():
                setattr(driver, name, value)


def load_frames_csv(path: Path) -> list[dict[str, Any]]:
    """Load and validate frame.csv for epochs O, T, and N via driver."""
    with _patched_driver():
        return driver.load_frames_csv(path)


def download_bytes(
    url: str,
    budget: ByteBudget,
    *,
    opener: Any = None,
    max_file_bytes: int = driver.MAX_FILE_BYTES,
    max_attempts: int = driver.MAX_ATTEMPTS,
    timeout: float = driver.HTTP_TIMEOUT,
    backoff_base: float = 1.0,
) -> bytes:
    """Stream one whitelisted additional object via driver.download_bytes."""
    with _patched_driver():
        return driver.download_bytes(
            url,
            budget,
            opener=opener,
            max_file_bytes=max_file_bytes,
            max_attempts=max_attempts,
            timeout=timeout,
            backoff_base=backoff_base,
        )


def run(
    frame_csv: Path,
    stars_csv: Path,
    outputdir: Path,
    *,
    workers: int = driver.MAX_WORKERS,
    max_gib: float = driver.DEFAULT_MAX_GIB,
    opener: Any = None,
    max_file_bytes: int = driver.MAX_FILE_BYTES,
    backoff_base: float = 1.0,
) -> int:
    """Run the driver streaming pipeline with additional O/T/N whitelisting."""
    with _patched_driver():
        return driver.run(
            frame_csv,
            stars_csv,
            outputdir,
            workers=workers,
            max_gib=max_gib,
            opener=opener,
            max_file_bytes=max_file_bytes,
            backoff_base=backoff_base,
        )


def main(argv: list[str] | None = None) -> int:
    """Delegate CLI execution to driver.main() under the additional whitelist."""
    with _patched_driver():
        return driver.main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
