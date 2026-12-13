#!/usr/bin/env python3
"""Reusable, isolated Roman WFI L2 coverage, range-read, and forced-photometry library
for `agy/hop_rubin_roman/`.

All caches and temporary files are written STRICTLY inside
`./agy/hop_rubin_roman/work/`.
Read-only lookups may consult pre-existing local WCS files in `work/transients*/`.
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
import warnings
from typing import Any

warnings.simplefilter("ignore")

import asdf
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests
import yaml
from astropy.time import Time

PROJECT_ROOT = pathlib.Path(".")
WORK_DIR = PROJECT_ROOT / "agy" / "hop_rubin_roman" / "work"
WCS_CACHE_DIR = WORK_DIR / "wcs"
WCSINFO_CACHE_DIR = WORK_DIR / "wcsinfo"

BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "roman-agy-research/1.0"}

WCS_READONLY_DIRS = [
    WORK_DIR / "wcs",
    PROJECT_ROOT / "work" / "transients" / "wcs",
    PROJECT_ROOT / "work" / "transients2" / "wcs",
    PROJECT_ROOT / "work" / "transients2" / "cls" / "wcs",
]
WCSINFO_READONLY_DIRS = [
    WORK_DIR / "wcsinfo",
    PROJECT_ROOT / "work" / "transients2" / "cls" / "wcsinfo",
]
FP_TEMPLATE_RO = PROJECT_ROOT / "work" / "transients2" / "cls" / "fp_template.json"
KEYS_WCS_TSV = PROJECT_ROOT / "work" / "transients" / "followup" / "third" / "keys_wcs.tsv"
VISIT_INDEX_CSV = PROJECT_ROOT / "work" / "transients" / "followup" / "third" / "roman_visit_index.csv"
CT1_VISITS_CSV = PROJECT_ROOT / "work" / "transients" / "followup" / "CT1_third_roman_visits.csv"

_SESS: requests.Session | None = None
_FP_TPL: dict[int, np.ndarray] | None = None
_KEYS_DF: pd.DataFrame | None = None

ARCSEC_PER_DEG = 3600.0
PIX_SCALE = 0.11  # native WFI pixel scale (arcsec/px)
BADBITS = 1 | 1024 | 2048  # DO_NOT_USE | DEAD | HOT


def _sess() -> requests.Session:
    global _SESS
    if _SESS is None:
        _SESS = requests.Session()
        _SESS.headers.update(UA)
    return _SESS


def ang_sep_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    a1, d1, a2, d2 = map(math.radians, (float(ra1), float(dec1), float(ra2), float(dec2)))
    s = math.sin((d2 - d1) / 2.0) ** 2 + math.cos(d1) * math.cos(d2) * math.sin((a2 - a1) / 2.0) ** 2
    return math.degrees(2.0 * math.asin(min(1.0, math.sqrt(s)))) * 3600.0


assert abs(ang_sep_arcsec(10.0, 0.0, 10.0, 1.0) - 3600.0) < 1e-4


def tan_project(ra: np.ndarray | float, dec: np.ndarray | float, ra0: float, dec0: float) -> tuple[np.ndarray, np.ndarray]:
    ra_r = np.radians(np.asarray(ra, float))
    dec_r = np.radians(np.asarray(dec, float))
    a0 = math.radians(ra0)
    d0 = math.radians(dec0)
    c = np.sin(d0) * np.sin(dec_r) + np.cos(d0) * np.cos(dec_r) * np.cos(ra_r - a0)
    xi = np.degrees(np.cos(dec_r) * np.sin(ra_r - a0) / c) * ARCSEC_PER_DEG
    eta = np.degrees((np.cos(d0) * np.sin(dec_r) - np.sin(d0) * np.cos(dec_r) * np.cos(ra_r - a0)) / c) * ARCSEC_PER_DEG
    return xi, eta


def wcs_path(prog: str, name: str, fetch: bool = True) -> pathlib.Path | None:
    fname = f"{name}_wcs.asdf"
    for base in WCS_READONLY_DIRS:
        p = base / str(prog) / fname
        if p.exists() and p.stat().st_size > 0:
            return p
    if not fetch:
        return None
    dest = WCS_CACHE_DIR / str(prog) / fname
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(f".part.{os.getpid()}")
    url = f"{BUCKET}roman/public/{prog}/L2/{fname}"
    last_err = None
    for _ in range(4):
        try:
            r = _sess().get(url, timeout=120)
            r.raise_for_status()
            tmp.write_bytes(r.content)
            tmp.replace(dest)
            return dest
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"Failed WCS fetch {url}: {last_err}")


def wcs_info(prog: str, name: str) -> dict[str, Any]:
    for base in WCSINFO_READONLY_DIRS:
        p = base / str(prog) / f"{name}.json"
        if p.exists() and p.stat().st_size > 0:
            return json.loads(p.read_text(encoding="utf-8"))
    wp = wcs_path(prog, name, fetch=True)
    with asdf.open(str(wp)) as af:
        m = af["roman"]["meta"]
        w = m["wcsinfo"]
        e = m["exposure"]
        t0 = Time(str(e["start_time"]), scale="utc")
        t1 = Time(str(e["end_time"]), scale="utc")
        d = {
            "ra_ref": float(w["ra_ref"]),
            "dec_ref": float(w["dec_ref"]),
            "roll_ref": float(w["roll_ref"]),
            "s_region": str(w["s_region"]),
            "start": str(e["start_time"]),
            "mjd": float((t0.mjd + t1.mjd) / 2.0),
            "exptime": float(e["effective_exposure_time"]),
            "etype": str(e.get("type", "")),
        }
    out = WCSINFO_CACHE_DIR / str(prog) / f"{name}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(d), encoding="utf-8")
    return d


def sky2pix_and_jac(prog: str, name: str, ra: float, dec: float) -> tuple[float, float, np.ndarray]:
    """Return exact (x, y) and 2x2 local Jacobian J mapping [dx, dy] -> [dE_arcsec, dN_arcsec]."""
    wp = wcs_path(prog, name, fetch=True)
    with asdf.open(str(wp)) as af:
        w = af["roman"]["wcs_l2"]
        x_a, y_a = w.invert(np.array([ra]), np.array([dec]))
        x0, y0 = float(x_a[0]), float(y_a[0])
        # Compute local Jacobian using 1 px finite differences
        ra0, dec0 = w(x0, y0)
        rax, decx = w(x0 + 1.0, y0)
        ray, decy = w(x0, y0 + 1.0)
        cosd = math.cos(math.radians(float(dec0)))
        J = np.array([
            [(float(rax) - float(ra0)) * cosd * 3600.0, (float(ray) - float(ra0)) * cosd * 3600.0],
            [(float(decx) - float(dec0)) * 3600.0, (float(decy) - float(dec0)) * 3600.0],
        ], dtype=float)
    return x0, y0, J


def fp_template() -> dict[int, np.ndarray]:
    global _FP_TPL
    if _FP_TPL is not None:
        return _FP_TPL
    if FP_TEMPLATE_RO.exists():
        raw = json.loads(FP_TEMPLATE_RO.read_text(encoding="utf-8"))
        _FP_TPL = {int(k): np.asarray(v, float) for k, v in raw.items()}
        return _FP_TPL
    raise FileNotFoundError(f"Missing focal-plane template {FP_TEMPLATE_RO}")


def predict_polys(ra_ref: float, dec_ref: float, roll_ref: float) -> dict[int, np.ndarray]:
    th = math.radians(roll_ref)
    ct, st = math.cos(th), math.sin(th)
    out = {}
    for d, uv in fp_template().items():
        out[d] = np.c_[uv[:, 0] * ct + uv[:, 1] * st, -uv[:, 0] * st + uv[:, 1] * ct]
    return out


def point_in_poly(px: float, py: float, poly: np.ndarray, margin: float = -8.0) -> bool:
    c = poly.mean(0)
    for i in range(len(poly)):
        a = poly[i]
        b = poly[(i + 1) % len(poly)]
        n = np.array([-(b[1] - a[1]), b[0] - a[0]])
        n = n / math.hypot(n[0], n[1])
        if np.dot(c - a, n) < 0:
            n = -n
        if ((px - a[0]) * n[0] + (py - a[1]) * n[1]) < margin:
            return False
    return True


def load_wcs_keys() -> pd.DataFrame:
    global _KEYS_DF
    if _KEYS_DF is None:
        rows = []
        rx = re.compile(r"roman/public/(\d+)/L2/(r\d{19})_(\d{4})_wfi(\d\d)_(f\d{3})_wcs\.asdf")
        with open(KEYS_WCS_TSV, "r", encoding="utf-8") as fh:
            for ln in fh:
                m = rx.match(ln)
                if m:
                    rows.append((m.group(1), m.group(2), f"{m.group(2)}_{m.group(3)}", m.group(5), int(m.group(4))))
        k = pd.DataFrame(rows, columns=["prog", "visit", "exp", "filt", "det"])
        _KEYS_DF = k.groupby(["prog", "visit", "exp", "filt"]).det.agg(lambda v: sorted(set(v))).reset_index()
    return _KEYS_DF


def find_roman_coverage(
    cands: pd.DataFrame,
    edge: float = 12.0,
    radius_deg: float = 1.3,
    skip_types: tuple[str, ...] = ("WFI_WFSC",),
    verbose: bool = True,
) -> pd.DataFrame:
    """Exact Roman WFI detector-exposure coverage for DataFrame with columns (id, ra, dec)."""
    V = pd.read_csv(VISIT_INDEX_CSV, dtype={"prog": str})
    V = V[V["error"].fillna("") == ""]
    V = V[V["filt"].astype(str).str.match(r"^f\d{3}$") & ~V["exposure_type"].isin(skip_types)]
    K = load_wcs_keys()
    ra = cands["ra"].astype(float).values
    dec = cands["dec"].astype(float).values
    ids = cands["id"].astype(str).values

    vis = set()
    for r in V.itertuples():
        d = np.hypot((ra - float(r.ra_ref)) * np.cos(np.radians(dec)), dec - float(r.dec_ref))
        if (d < radius_deg).any():
            vis.add(r.visit)
    E = K[K["visit"].isin(vis)]
    if verbose:
        print(f"[cover] targets={len(cands)} nearby_visits={len(vis)} imaging_exposures={len(E)}", flush=True)

    rows = []
    for n, e in enumerate(E.itertuples()):
        if e.det[0] != 1:
            continue
        try:
            w = wcs_info(e.prog, f"{e.exp}_wfi01_{e.filt}")
        except Exception as exc:
            if verbose:
                print(f"  [cover] WCS FAIL {e.exp}: {str(exc)[:80]}", flush=True)
            continue
        if w["etype"] in skip_types:
            continue
        xi, eta = tan_project(ra, dec, w["ra_ref"], w["dec_ref"])
        P = predict_polys(w["ra_ref"], w["dec_ref"], w["roll_ref"])
        for i in range(len(cands)):
            if math.hypot(float(xi[i]), float(eta[i])) > 0.9 * 3600.0:
                continue
            for d in e.det:
                if d not in P or not point_in_poly(float(xi[i]), float(eta[i]), P[d], margin=-8.0):
                    continue
                name = f"{e.exp}_wfi{d:02d}_{e.filt}"
                try:
                    x0, y0, _ = sky2pix_and_jac(e.prog, name, float(ra[i]), float(dec[i]))
                    wi = wcs_info(e.prog, name)
                except Exception as exc:
                    if verbose:
                        print(f"  [cover] DET WCS FAIL {name}: {str(exc)[:80]}", flush=True)
                    continue
                if edge < x0 < 4087.0 - edge and edge < y0 < 4087.0 - edge:
                    rows.append({
                        "id": ids[i],
                        "ra": float(ra[i]),
                        "dec": float(dec[i]),
                        "prog": str(e.prog),
                        "visit": str(e.visit),
                        "exp": str(e.exp),
                        "det": int(d),
                        "filt": str(e.filt),
                        "mjd": float(wi["mjd"]),
                        "start": str(wi["start"]),
                        "epoch": str(wi["start"])[:10],
                        "exptime": float(wi["exptime"]),
                        "roll": float(wi["roll_ref"]),
                        "x": round(x0, 3),
                        "y": round(y0, 3),
                        "name": name,
                        "key": f"roman/public/{e.prog}/L2/{name}_cal.asdf",
                    })
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------
# HTTP range-read of Roman L2 _cal.asdf (zero 207 MB files stored on disk)
# ------------------------------------------------------------------------------
def _rng(key: str, a: int, b: int, tries: int = 5) -> bytes:
    last_err = None
    for _ in range(tries):
        try:
            r = _sess().get(BUCKET + key, headers={"Range": f"bytes={a}-{b}"}, timeout=300)
            r.raise_for_status()
            return r.content
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"Range read failed for {key} [{a}-{b}]: {last_err}")


def _rng_par(key: str, a: int, b: int, nchunk: int = 6) -> bytes:
    """Fetch a byte range as nchunk parallel S3 sub-ranges (pure network I/O; Roman bucket allows up to 10)."""
    n = b - a + 1
    if n < 4_000_000 or nchunk <= 1:
        return _rng(key, a, b)
    from concurrent.futures import ThreadPoolExecutor
    edges = [a + (n * i) // nchunk for i in range(nchunk + 1)]
    def _one(i: int) -> bytes:
        last_err = None
        for _ in range(5):
            try:
                r = requests.get(BUCKET + key, headers=dict(UA, Range=f"bytes={edges[i]}-{edges[i+1]-1}"), timeout=300)
                r.raise_for_status()
                return r.content
            except Exception as exc:
                last_err = exc
        raise RuntimeError(f"Parallel range chunk failed {key}: {last_err}")
    with ThreadPoolExecutor(max_workers=nchunk) as pool:
        parts = list(pool.map(_one, range(nchunk)))
    return b"".join(parts)


def _lz4_asdf(buf: bytes, usize: int) -> bytes:
    import lz4.block
    out = bytearray()
    i = 0
    while i < len(buf):
        n = struct.unpack(">I", buf[i:i + 4])[0]
        i += 4
        out += lz4.block.decompress(buf[i:i + n])
        i += n
    return bytes(out[:usize])


def read_cal_arrays(key: str, names: tuple[str, ...] = ("data", "dq", "err"), head_bytes: int = 300000) -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    """Single-threaded HTTP range read of selected L2 arrays straight from S3."""
    head = _rng(key, 0, head_bytes - 1)
    idx = head.find(b"\n...\n")
    if idx < 0:
        head = _rng(key, 0, 4 * head_bytes - 1)
        idx = head.find(b"\n...\n")
    y = head[:idx].decode("latin1")
    src: dict[str, int] = {}
    dt: dict[str, str] = {}
    shp: dict[str, list[int]] = {}
    for nm in names:
        m = re.search(rf"\n  {nm}: !core/ndarray-1\.\d\.\d\n((?:    .*\n)+)", y)
        if not m:
            raise RuntimeError(f"Array {nm} not found in YAML header of {key}")
        g = m.group(1)
        src[nm] = int(re.search(r"source: (\d+)", g).group(1))
        dt[nm] = re.search(r"datatype: (\w+)", g).group(1)
        shp[nm] = [int(v) for v in re.search(r"shape: \[([\d, ]+)\]", g).group(1).split(",")]
    conv = float(re.search(r"conversion_megajanskys: ([-\d.eE+]+)", y).group(1))
    pix_area = float(re.search(r"pixel_area: ([-\d.eE+]+)", y).group(1))
    meta: dict[str, Any] = {
        "conversion_megajanskys": conv,
        "pixel_area": pix_area,
        "njy_per_pix": conv * pix_area * 1e15,
    }
    for k_, pat in (
        ("start", r"start_time: !time/time-1\.\d\.\d (\S+)"),
        ("end", r"end_time: !time/time-1\.\d\.\d (\S+)"),
        ("exptime", r"effective_exposure_time: ([-\d.eE+]+)"),
        ("detector", r"detector: (WFI\d\d)"),
        ("element", r"optical_element: (\w+)"),
    ):
        m = re.search(pat, y)
        meta[k_] = m.group(1) if m else None

    size = int(_sess().head(BUCKET + key, timeout=60).headers["Content-Length"])
    tail = _rng(key, size - 4096, size - 1)
    j = tail.rfind(b"#ASDF BLOCK INDEX")
    if j < 0:
        raise RuntimeError(f"No ASDF block index in {key}")
    offs = yaml.safe_load(tail[j:].decode("utf-8", errors="ignore").split("\n", 2)[2])
    out: dict[str, np.ndarray] = {}
    for nm in names:
        o = offs[src[nm]]
        h = _rng(key, o, o + 53)
        assert h[:4] == b"\xd3BLK", f"bad block magic for {key}:{nm}"
        hs = struct.unpack(">H", h[4:6])[0]
        flags, comp, alloc, used, dsize = struct.unpack(">I4sQQQ", h[6:38])
        raw = _rng_par(key, o + 6 + hs, o + 6 + hs + used - 1, nchunk=6)
        comp = comp.rstrip(b"\x00")
        if comp == b"lz4":
            raw = _lz4_asdf(raw, dsize)
        elif comp == b"zlib":
            import zlib
            raw = zlib.decompress(raw)
        elif comp != b"":
            raise RuntimeError(f"Unsupported ASDF compression {comp!r}")
        out[nm] = np.frombuffer(raw, dtype=np.dtype(dt[nm]).newbyteorder("<")).reshape(shp[nm])
    return out, meta


def fetch_l4_catalog(prog: str, name: str) -> pd.DataFrame | None:
    """Fetch per-exposure L4 `_cat.parquet` in memory (returns None if 404)."""
    url = f"{BUCKET}roman/public/{prog}/L4/{name}_cat.parquet"
    r = _sess().get(url, timeout=60)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return pq.read_table(io.BytesIO(r.content)).to_pandas()
