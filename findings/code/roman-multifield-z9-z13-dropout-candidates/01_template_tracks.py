#!/usr/bin/env python3
"""Compute synthetic Roman WFI 8-band (F062..F213) + WISE/Spitzer/Euclid template tracks
for:
  - Channel A: z = 8.0 .. 14.0 Lyman-break galaxies (IGM-attenuated) vs z < 6 dusty/Balmer
    interlopers vs M/L/T/Y brown dwarfs (SpeX M6-T9 + ATMO 2020 250-2000 K).
  - Channel B: z = 2.3 .. 5.2 massive quiescent / strong-Balmer-break galaxies
    (EAZY_04, 05, 06 with D4000 = 1.83-2.03) vs dusty starbursts (A_V = 2..6) and dwarfs.

Run BEFORE looking at any candidate source so pre-registered thresholds in work/RULES.md
are grounded in exact synthetic photometry.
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

import pathlib
import numpy as np
import pandas as pd
import sed_lib as SL

HERE = pathlib.Path(__file__).resolve().parent
WORK = HERE.parent / "work"
OUT = WORK / "template_tracks"

BANDS = [
    "F062", "F087", "F106", "F129", "F146", "F158", "F184", "F213",
    "Euclid_VIS.vis", "Euclid_NISP.Y", "Euclid_NISP.J", "Euclid_NISP.H",
    "WISE_WISE.W1", "WISE_WISE.W2",
]


def mag_diff(fa: float, fb: float) -> float:
    if not (np.isfinite(fa) and np.isfinite(fb) and fb > 0):
        return float("nan")
    if fa <= 0:
        return 99.0
    return float(min(99.0, -2.5 * np.log10(fa / fb)))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    grids = SL.build_sed_grids(BANDS)
    zg = grids["zgrid"]
    G = grids["G"]
    gnames = list(grids["gal_names"])
    SF = grids["SF"]
    snames = list(grids["star_names"])
    skinds = list(grids["star_kinds"])
    ssubs = list(grids["star_subtypes"])

    b_idx = {b: BANDS.index(b) for b in BANDS}
    pairs = [
        ("F062", "F087"), ("F087", "F106"), ("F106", "F129"), ("F106", "F158"),
        ("F129", "F158"), ("F129", "F184"), ("F158", "F184"), ("F184", "F213"),
        ("F146", "F184"), ("F146", "F213"), ("F087", "F158"), ("F087", "F184"),
        ("F106", "F184"), ("F106", "F213"), ("F062", "F184"),
        ("F184", "WISE_WISE.W1"), ("F213", "WISE_WISE.W1"), ("WISE_WISE.W1", "WISE_WISE.W2"),
    ]

    rows = []
    for iz, z in enumerate(zg):
        if round(float(z) * 100) % 25 != 0:
            continue
        for it, nm in enumerate(gnames):
            r = {"template": nm, "z": float(z)}
            for a, b in pairs:
                ca = a.split(".")[-1] if "." in a else a
                cb = b.split(".")[-1] if "." in b else b
                r[f"{ca}-{cb}"] = round(mag_diff(G[iz, it, b_idx[a]], G[iz, it, b_idx[b]]), 3)
            rows.append(r)
    df_gal = pd.DataFrame(rows)
    df_gal.to_csv(OUT / "galaxy_colour_tracks.csv", index=False)

    srows = []
    for i, nm in enumerate(snames):
        r = {"name": nm, "kind": skinds[i], "subtype": ssubs[i]}
        for a, b in pairs:
            ca = a.split(".")[-1] if "." in a else a
            cb = b.split(".")[-1] if "." in b else b
            r[f"{ca}-{cb}"] = round(mag_diff(SF[i, b_idx[a]], SF[i, b_idx[b]]), 3)
        srows.append(r)
    df_st = pd.DataFrame(srows)
    df_st.to_csv(OUT / "stellar_dwarf_colours.csv", index=False)

    lines = ["=== CHANNEL A: LBG TEMPLATES (EAZY_07, EAZY_08, Erb2010_highEW) z = 8.0 .. 13.5 ==="]
    lbg = df_gal[df_gal["template"].isin(["EAZY_07", "EAZY_08", "Erb2010_highEW"]) & (df_gal["z"] >= 8.0)]
    for zval, g in lbg.groupby("z"):
        c_str = "  ".join(
            f"{c}:[{g[c].min():.2f},{g[c].max():.2f}]"
            for c in ("F106-F129", "F106-F158", "F129-F158", "F129-F184", "F158-F184", "F184-F213")
        )
        lines.append(f"z={zval:5.2f}  {c_str}")

    lines.append("\n=== CHANNEL B: QUIESCENT TEMPLATES (EAZY_04, EAZY_05, EAZY_06) z = 2.25 .. 5.00 ===")
    qui = df_gal[df_gal["template"].isin(["EAZY_04", "EAZY_05", "EAZY_06"]) & (df_gal["z"] >= 2.25) & (df_gal["z"] <= 5.0)]
    for zval, g in qui.groupby("z"):
        c_str = "  ".join(
            f"{c}:[{g[c].min():.2f},{g[c].max():.2f}]"
            for c in ("F062-F184", "F087-F158", "F106-F184", "F106-F213", "F129-F184", "F158-F184", "F184-F213", "F213-W1")
        )
        lines.append(f"z={zval:5.2f}  {c_str}")

    lines.append("\n=== DUSTY INTERLOPERS (AV=2..6) z = 1.5 .. 4.5 ===")
    dst = df_gal[df_gal["template"].str.contains("_AV") & (df_gal["z"] >= 1.5) & (df_gal["z"] <= 4.5)]
    for zval in (1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5):
        g = dst[dst["z"] == zval]
        if len(g):
            c_str = "  ".join(
                f"{c}:[{g[c].min():.2f},{g[c].max():.2f}]"
                for c in ("F106-F184", "F158-F184", "F184-F213", "F213-W1")
            )
            lines.append(f"z={zval:5.2f}  {c_str}")

    lines.append("\n=== BROWN DWARF EXTREMES (SpeX M6-T9 & ATMO2020 250-2000 K) ===")
    for k in ("spex_dwarf", "atmo2020_ty", "reddened_star"):
        g = df_st[df_st["kind"] == k]
        c_str = "  ".join(
            f"{c}:[{g[c].min():.2f},{g[c].max():.2f}]"
            for c in ("F106-F129", "F106-F158", "F129-F158", "F158-F184", "F184-F213")
        )
        lines.append(f"{k:15s} (n={len(g):2d})  {c_str}")

    summary_txt = "\n".join(lines) + "\n"
    (OUT / "template_tracks_summary.txt").write_text(summary_txt, encoding="utf-8")
    print(summary_txt)


if __name__ == "__main__":
    main()
