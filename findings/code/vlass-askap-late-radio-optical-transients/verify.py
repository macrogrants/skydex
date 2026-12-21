#!/usr/bin/env python3
"""Self-contained standard-library verifier for vlass-askap-late-radio-optical-transients (Final Batch B).

Reads ONLY bundled files in this directory (rows.csv, askap_forced_rows.csv, manifest.json,
and the finding markdown here or at ../../<slug>.md inside a Skydex repo). Recomputes every
row's ASKAP native-SB same-tile change sigma and peak S/N, checks batch_count and
viewer_data.plot points, and checks manifest.json SHA-256 digests. Prints PASS/FAIL.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from collections import defaultdict
from pathlib import Path

SLUG = "vlass-askap-late-radio-optical-transients"
HERE = Path(__file__).resolve().parent
SB_PAT = re.compile(r"^(.*?)\.(SB\d+)\.(.*\.fits(?:\.gz)?)$")
ALT_SB_PAT = re.compile(r"(SB\d+)")


def find_md_path() -> Path:
    local = HERE / f"{SLUG}.md"
    if local.exists():
        return local
    skydex = HERE.parent.parent / f"{SLUG}.md"
    if skydex.exists():
        return skydex
    raise FileNotFoundError(f"Could not locate {SLUG}.md in {HERE} or {HERE.parent.parent}")


def parse_product(row: dict[str, str]):
    sf = str(row.get("source_file", "")).strip()
    try:
        mjd = float(row["mjd"])
        freq = float(row["freq_MHz"])
        pk = float(row["peak_mJy_beam"])
        rms = float(row["rms_mJy_beam"])
        snr = float(row["snr"])
    except (ValueError, TypeError, KeyError):
        return None
    if not (math.isfinite(mjd) and math.isfinite(freq) and math.isfinite(pk) and math.isfinite(rms) and rms > 0):
        return None
    low = sf.lower()
    m = SB_PAT.match(sf)
    sb_id = m.group(2) if m else (ALT_SB_PAT.search(sf).group(1) if ALT_SB_PAT.search(sf) else "")
    tile = m.group(1) if m else ""
    variant = m.group(3) if m else sf
    skip = ""
    if sf.startswith("RACS-"):
        skip = "mosaic_tile"
    elif ".linmos." in low or "fcor" in low or "cres" in low:
        skip = "linmos_or_mosaic"
    elif not sb_id:
        skip = "no_sb_id"
    elif any(bad in low for bad in (".raw.", ".lowres.", ".highres.", ".diffuse.", "vband", "image.v.")):
        skip = "non_standard_variant"
    elif low.startswith(("image.q.", "image.u.", "image.v.")):
        skip = "stokes_quv"
    return {
        "sb_id": sb_id,
        "tile": tile,
        "variant": variant,
        "mjd": mjd,
        "freq_mhz": freq,
        "peak_mjy": pk,
        "rms_mjy": rms,
        "snr": snr,
        "is_native_sb": (skip == ""),
    }


def eval_products(raw_rows: list[dict[str, str]]):
    all_valid, native_sb = [], []
    for r in raw_rows:
        p = parse_product(r)
        if p is not None:
            all_valid.append(p)
            if p["is_native_sb"]:
                native_sb.append(p)
    pool = native_sb if native_sb else all_valid
    if not pool:
        return None, None
    max_snr = max(p["snr"] for p in pool)
    groups = defaultdict(list)
    for p in native_sb:
        groups[(p["tile"], round(p["freq_mhz"] / 5.0) * 5.0, p["variant"])].append(p)
    best_sig = None
    best_abs = -1.0
    for items in groups.values():
        if len(items) < 2:
            continue
        items_s = sorted(items, key=lambda x: x["mjd"])
        for i in range(len(items_s)):
            for j in range(i + 1, len(items_s)):
                a, b = items_s[i], items_s[j]
                if (b["mjd"] - a["mjd"]) <= 1.0:
                    continue
                sig = (b["peak_mjy"] - a["peak_mjy"]) / math.hypot(a["rms_mjy"], b["rms_mjy"])
                if abs(sig) > best_abs:
                    best_abs = abs(sig)
                    best_sig = sig
    return max_snr, best_sig


def main() -> int:
    errors: list[str] = []
    rows_path = HERE / "rows.csv"
    forced_path = HERE / "askap_forced_rows.csv"
    md_path = find_md_path()

    with open(rows_path, newline="") as fh:
        rows = list(csv.DictReader(fh))

    by_id: dict[str, list[dict[str, str]]] = defaultdict(list)
    with open(forced_path, newline="") as fh:
        for fr in csv.DictReader(fh):
            by_id[fr["id"]].append(fr)

    md_text = md_path.read_text(encoding="utf-8")
    m_bc = re.search(r"^batch_count:\s*(\d+)\s*$", md_text, flags=re.M)
    if not m_bc:
        errors.append("Missing batch_count in frontmatter")
    else:
        bc = int(m_bc.group(1))
        if bc != len(rows):
            errors.append(f"batch_count={bc} != len(rows.csv)={len(rows)}")
        else:
            print(f"OK batch_count: {bc}")

    for r in rows:
        tid = r["id"]
        sub = by_id.get(tid, [])
        if not sub:
            errors.append(f"{tid}: no rows in askap_forced_rows.csv")
            continue
        max_snr, best_sig = eval_products(sub)
        exp_snr = float(r["askap_peak_snr"])
        if max_snr is None or abs(max_snr - exp_snr) > 0.02:
            errors.append(f"{tid}: peak_snr mismatch CSV={exp_snr:.2f} vs recomputed={max_snr}")
        exp_sig_s = r["askap_change_sigma"].strip()
        if exp_sig_s == "":
            if best_sig is not None:
                errors.append(f"{tid}: CSV change_sigma empty but recomputed={best_sig:+.2f}")
        else:
            exp_sig = float(exp_sig_s)
            if best_sig is None or abs(best_sig - exp_sig) > 0.02:
                errors.append(f"{tid}: change_sigma mismatch CSV={exp_sig:+.2f} vs recomputed={best_sig}")
        print(f"OK {tid} ({r['optical_transient']}): change_sigma={best_sig if best_sig is not None else 'n/a'} peak_snr={max_snr:.2f} (n={len(sub)})")

    for mjd_exp, flux_exp in [(59275.92, 0.448), (60655.14, 5.345)]:
        tag = f"[{mjd_exp:.2f}, {flux_exp:.3f}]"
        if tag not in md_text:
            errors.append(f"Plot point {tag} missing from markdown")
    if not errors:
        print("OK viewer_data.plot points checked")

    man_path = HERE / "manifest.json"
    if man_path.exists():
        man = json.loads(man_path.read_text(encoding="utf-8"))
        for entry in man.get("files", []):
            p = HERE / entry["path"]
            if not p.exists():
                errors.append(f"manifest missing file: {entry['path']}")
                continue
            raw = p.read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
            if len(raw) != entry["bytes"] or sha != entry["sha256"]:
                errors.append(f"manifest mismatch for {entry['path']}")
        print(f"OK manifest.json ({len(man.get('files', []))} files)")

    if errors:
        print("FAIL")
        for e in errors:
            print("  -", e)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
