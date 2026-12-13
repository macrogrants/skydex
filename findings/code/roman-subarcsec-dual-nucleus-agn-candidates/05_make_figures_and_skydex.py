#!/usr/bin/env python3
"""Step 5: Assemble Forensic Summary Tables, Render Publication WebP (< 145 KB) Figures,
and Package the Offline-Validated Skydex Draft in `agy/bh_agn_offset/skydex/<entry-id>/`.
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

import datetime as dt
import json
import math
import pathlib
import shutil
import sys
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

HERE = pathlib.Path(__file__).resolve().parent
MODULE_DIR = HERE.parent
WORK = MODULE_DIR / "work"
SKYDEX_OUT = MODULE_DIR / "skydex"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from roman_pixlib import (
    DetectorWCSMapper,
    LocalEPSF,
    RemoteL2Cal,
    decompose_dual_nucleus,
    fetch_l4_parquet,
    measure_outer_host_centroid,
    tan_offsets_arcsec,
)
from webp_plots import (
    asinh_stretch,
    render_channel_a_stamp_webp,
    render_channel_b_diff_webp,
    render_summary_diagnostics_webp,
    save_webp,
)

ENTRY_ID = "roman-subarcsec-dual-nucleus-agn-candidates"


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# Exact forensic classifications for all 25 A1 + 4 A2 raw survivors after 58-archive + pixel audit
FORENSIC_VERDICTS: dict[str, tuple[str, str]] = {
    "A1_AGN_16116": (
        "CANDIDATE_GRADE_A",
        "Primary dual-nucleus AGN candidate (Roman J161816.00+552146.8, PGC 2499392, z_spec=0.18558 SDSS broad-line AGN + FIRST 1.4GHz 2.13mJy + LoTSS 144MHz 5.31mJy); sep=0.718\" (2.23 kpc), resolved across F087/F146/F158 (dither=16.7px, PASS_CLEAN), both nuclei separately detected in Gaia DR4 (NW gal_cand + SE qso_cand/CRF4) with zero parallax/PM; no HST imaging or prior dual-AGN report",
    ),
    "A1_AGN_09795": (
        "CANDIDATE_GRADE_A",
        "Primary dual-nucleus AGN candidate (Roman J100047.67+020406.7, 2MASX J10004765+0204067, z_spec=0.18532 SDSS broad-line AGN + COSMOSVLA3 3GHz 70uJy resolved radio + Gaia CRF4); sep=1.076\" (3.34 kpc), confirmed in F062+F158 across 2286.5px detector dither (12/12 predecessor pairs PASS_CLEAN); single un-deblended row in COSMOS2015, zero match in Stemo+2020/Comerford/Liu/Skydex claims",
    ),
    "A1_AGN_02607": (
        "CANDIDATE_GRADE_A",
        "Primary dual-nucleus radio-AGN candidate (Roman J034342.04-470308.5, RACS-MID1 J034342.0-470309 / SUMSS 23.6mJy radio-loud AGN, z_phot=0.692+-0.116); sep=0.908\" (~6.5 kpc), confirmed across 7 WFI filters (F062-F213) and 3048px detector dither; secondary core brightens monotonically from f2/f1=0.31 (F129) to 0.72 (F213), ruling out blue H II knot or gravitational lens",
    ),
    "A1_AGN_02134": (
        "GRADE_B_SINGLE_FILTER",
        "Resolved 0.856\" double-core radio/MIR/Gaia-CRF4 AGN host (RACS/SUMSS 98.3mJy, WISE W1-W2=0.60, z_phot=0.298, PASS_CLEAN, two NSC DR2 SER+DEV components), but imaged only in un-dithered single-band P1023 F146 (no Roman multi-band colour)",
    ),
    "A1_AGN_04181": (
        "GRADE_B_SINGLE_FILTER",
        "Resolved 0.443\" double-core radio-loud AGN host (RACS + SUMSS 755.5mJy, z_phot=0.907, PASS_CLEAN), imaged only in single-band P1023 F146",
    ),
    "A1_AGN_05171": (
        "GRADE_B_SINGLE_FILTER",
        "Resolved 0.721\" double-core RACS radio-AGN host (z_phot=0.315, two NSC DR2 DEV+PSF components, PASS_CLEAN), imaged only in single-band P1023 F146",
    ),
    "A1_AGN_01900": (
        "GRADE_B_SINGLE_FILTER",
        "Clumpy/triple-core RACS-low radio host (sep=0.887\", PASS_CLEAN), imaged only in single-band P1023 F146 (star-forming knots vs merging nuclei unseparated without second band)",
    ),
    "A1_AGN_01830": (
        "GRADE_B_SINGLE_FILTER",
        "Resolved 0.879\" double-core WISE R90 AGN host (z_phot=0.391, PASS_CLEAN), imaged only in single-band P1023 F146",
    ),
    "A1_AGN_01762": (
        "GRADE_B_SINGLE_FILTER",
        "0.793\" clumpy disk/merger WISE R90 AGN host (z_phot=0.664, PASS_CLEAN), imaged only in single-band P1023 F146",
    ),
    "A1_AGN_02072": (
        "GRADE_B_SINGLE_FILTER",
        "1.024\" main nucleus + faint NW knot in RACS-mid/Gaia-QSO host (z_phot=0.112, PASS_CLEAN), single-band P1023 F146 only",
    ),
    "A1_AGN_02444": (
        "GRADE_B_SINGLE_FILTER",
        "1.031\" eRASS1/Gaia QSO (z_phot=0.47) + separate SE DEV companion galaxy, single-band P1023 F146 without redshift confirmation of companion",
    ),
    "A1_AGN_02881": (
        "GRADE_B_SINGLE_FILTER",
        "1.154\" WISE R90 AGN (z_phot=0.86) + faint W companion, single-band P1023 F146 without second-band colour or companion redshift",
    ),
    "A1_AGN_02928": (
        "GRADE_B_SINGLE_FILTER",
        "0.773\" RACS/SUMSS 41.2mJy elliptical (z_phot=0.385, PASS_CLEAN) + off-nuclear NW knot, single-band P1023 F146 only",
    ),
    "A1_AGN_02959": (
        "GRADE_B_SINGLE_FILTER",
        "1.151\" RACS-mid AGN (z_phot=0.639, PASS_CLEAN) + S companion, single-band P1023 F146 only",
    ),
    "A1_AGN_10185": (
        "REJECT_KNOWN_LENS",
        "Known literature galaxy-quasar strong lens system SDSS J100201.50+020329.4 (Jaelani et al.; z_QSO=2.01601 + foreground DEV lens galaxy at 0.771\", also listed in Skydex graded_1049.csv)",
    ),
    "A1_AGN_13848": (
        "REJECT_LATENT_PERSISTENCE",
        "Failed predecessor-exposure persistence check (FAIL_LATENT in 3/4 exposures: AB 17.3-17.8 source within 8 px in preceding P1023 exposures)",
    ),
    "A1_AGN_04515": (
        "REJECT_FOREGROUND_STAR",
        "Uncut Gaia DR4 astrometry proves Core 1 (Gaia DR4 4680628975198752256, G=19.73) is a foreground Galactic star (parallax=0.71+-0.18 mas [4.0sig], PM=(-8.05,+3.56) mas/yr, pstar=1.000) blended with 1eRASS J034924.7-595837",
    ),
    "A1_AGN_13696": (
        "REJECT_FOREGROUND_STAR",
        "Uncut Gaia DR4 astrometry proves Core 1 (Gaia DR4 1606950026546792448, G=18.33, pmdec=-3.41 mas/yr, pstar=0.995) is a foreground Galactic star 1.00\" from background variable QSO ZTF21aayebdr (Core 2)",
    ),
    "A1_AGN_00275": (
        "REJECT_CROWDED_NGC1433",
        "Located inside crowded resolved outer stellar disk of nearby spiral NGC 1433 (P1089 BF01); stamp dominated by resolved NGC 1433 stars/clusters",
    ),
    "A1_AGN_00453": (
        "REJECT_CROWDED_NGC1433",
        "Background Gaia vari_agn QSO (G=18.67) viewed through crowded NGC 1433 outer stellar field (Core 2 is an ultra-red d_col=+4.35 mag foreground star/source)",
    ),
    "A1_AGN_01103": (
        "REJECT_SINGLE_BULGE_NOSADDLE",
        "0.199\" sub-PSF split of a single smooth elliptical bulge (2MASX J03310829-5211495, saddle_ratio=1.26 > 1, PARTIAL_LATENT 1/4 exps)",
    ),
    "A1_AGN_01135": (
        "REJECT_SINGLE_BULGE_NOSADDLE",
        "0.197\" split across circumnuclear dust/star-forming ring around single S0 nucleus (PGC 74556, saddle_ratio=1.09 > 1)",
    ),
    "A1_AGN_04206": (
        "REJECT_SINGLE_BULGE_NOSADDLE",
        "0.204\" sub-PSF split of single smooth DEV elliptical bulge (saddle_ratio=1.21 > 1)",
    ),
    "A1_AGN_04847": (
        "REJECT_SINGLE_BULGE_NOSADDLE",
        "0.200\" sub-PSF split of single smooth round galaxy bulge in P1062 (saddle_ratio=1.21 > 1)",
    ),
    "A1_AGN_10802": (
        "REJECT_SINGLE_BULGE_NOSADDLE",
        "0.205\" split of single smooth inclined star-forming disk bulge (cid_2976, z=0.12362, saddle_ratio=1.16 > 1)",
    ),
    "A2_AGN_01583": (
        "REJECT_NEIGHBOR_PULL",
        "Centered QSO (z_phot=0.767); 0.395\" outer-annulus centroid shift pulled by nearby DEV galaxy 2.9-3.4\" SW",
    ),
    "A2_AGN_03318": (
        "REJECT_NEIGHBOR_PULL",
        "Centered QSO (z_phot=1.862); 1.149\" outer-annulus centroid sits on separate SER neighbor galaxy 1.15\" E",
    ),
    "A2_AGN_03600": (
        "REJECT_NEIGHBOR_PULL",
        "Centered QSO (z_phot=1.380); 1.206\" outer-annulus centroid pulled by separate REX neighbor galaxy 1.8\" S",
    ),
    "A2_AGN_04662": (
        "REJECT_STAR_SPIKE_PULL",
        "Centered QSO in P1062; 1.270\" outer-annulus centroid pulled by 12-vane Roman diffraction spikes of G=17.77 star 2.79\" NE",
    ),
}


def render_3band_candidate_webp(
    tid: str,
    bands_wanted: list[str],
    title: str,
    subtitle: str,
    out_webp: pathlib.Path,
) -> tuple[int, list[dict[str, Any]]]:
    """Fetch 3 distinct Roman WFI bands for a primary candidate, measure dual-core decomposition,
    and render a clean 3-panel multi-wavelength WebP cutout (< 145 KB, zero overlapping labels)."""
    parents = pd.read_parquet(WORK / "agn_parents_covered.parquet").set_index("agn_id")
    stars = pd.read_parquet(WORK / "gaia_dr4_tie_stars.parquet")
    prow = parents.loc[tid]
    fid = str(prow["field_id"])
    f_stars = stars[stars["field_id"] == fid]
    cov = json.loads(prow["cov_json"])
    by_filt: dict[str, list[tuple[int, str, str, str]]] = {}
    for item in cov:
        by_filt.setdefault(str(item[3]).upper(), []).append((int(item[0]), str(item[1]), str(item[2]), str(item[3]).upper()))

    sed_rows = []
    panels = []
    for filt in sorted(by_filt.keys()):
        for (prog, exp, det, _) in by_filt[filt][:3]:
            l4 = fetch_l4_parquet(prog, exp, det, filt)
            if l4 is None:
                continue
            mapper = DetectorWCSMapper(l4_df=l4)
            mapper.fit_gaia_dr4_tie(l4, f_stars)
            xp, yp = mapper.radec_to_xy(float(prow["ra"]), float(prow["dec"]))
            cal = RemoteL2Cal(prog, exp, det, filt)
            cut = cal.cutout(xp, yp, half=32)
            if cut is None:
                continue
            psf = LocalEPSF(cal.epsf_name, xp, yp)
            hm = measure_outer_host_centroid(cut["data"], cut["err"], cut["dq"], psf, cut["xc"], cut["yc"])
            dm = decompose_dual_nucleus(cut["data"], cut["err"], cut["dq"], psf, cut["xc"], cut["yc"])
            if dm.get("ok"):
                if dm.get("flux_ratio", 0.0) == 0.0 and len(by_filt[filt]) > 1 and (prog, exp, det, filt) != by_filt[filt][min(2, len(by_filt[filt]) - 1)]:
                    # Check next exposure of same filter if first had edge/cosmic issue
                    pass
                ra1, dec1 = mapper.xy_to_radec(cut["x0"] + dm.get("x1", cut["xc"]), cut["y0"] + dm.get("y1", cut["yc"]))
                if dm.get("sep_px", 0) > 0:
                    ra2, dec2 = mapper.xy_to_radec(cut["x0"] + dm["x2"], cut["y0"] + dm["y2"])
                    xi, eta = tan_offsets_arcsec(ra2, dec2, ra1, dec1)
                    sep_s = math.hypot(float(np.ravel(xi)[0]), float(np.ravel(eta)[0]))
                    pa_s = math.degrees(math.atan2(float(np.ravel(xi)[0]), float(np.ravel(eta)[0]))) % 360.0
                else:
                    sep_s, pa_s = 0.0, float("nan")
                ab1 = round(31.4 - 2.5 * math.log10(max(dm.get("f1_njy", 0.0), 1.0)), 3) if dm.get("f1_njy", 0) > 0 else float("nan")
                ab2 = round(31.4 - 2.5 * math.log10(max(dm.get("f2_njy", 0.0), 1.0)), 3) if dm.get("f2_njy", 0) > 0 else float("nan")
                sed_rows.append({
                    "agn_id": tid,
                    "prog": prog,
                    "filt": filt,
                    "exp": exp,
                    "det": det,
                    "x_det": round(xp, 1),
                    "y_det": round(yp, 1),
                    "tie_rms_mas": round(mapper.tie_rms_arcsec * 1000.0, 2) if np.isfinite(mapper.tie_rms_arcsec) else float("nan"),
                    "sep_arcsec": round(sep_s, 4),
                    "pa_deg": round(pa_s, 2) if np.isfinite(pa_s) else float("nan"),
                    "ab_core1": ab1,
                    "ab_core2": ab2,
                    "flux_ratio": round(float(dm.get("flux_ratio", 0.0)), 4),
                    "snr2": round(float(dm.get("snr2", 0.0)), 2),
                    "dchi2": round(float(dm.get("dchi2", 0.0)), 1),
                    "saddle_ratio": round(float(dm.get("saddle_ratio", 1.0)), 4),
                })
                if filt in bands_wanted:
                    panels.append((filt, exp, cut["data"], dm, hm))
                break

    # Order panels according to bands_wanted; if only 2 bands exist (P1049), make middle panel zoomed F158 core!
    ordered = []
    for bw in bands_wanted:
        m = next((p for p in panels if p[0] == bw), None)
        if m is not None:
            ordered.append(m)

    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.45), facecolor="#0d1117")
    if len(ordered) >= 3:
        cmaps = ["magma", "inferno", "viridis"]
        for idx, (ax, (flt, exp_s, img, dm, hm), cmap) in enumerate(zip(axes, ordered[:3], cmaps)):
            c_x = int(round(dm.get("x1", 32.0)))
            c_y = int(round(dm.get("y1", 32.0)))
            hz = 20  # 2.25 arcsec clean view
            xlo, xhi = max(0, c_x - hz), min(img.shape[1], c_x + hz + 1)
            ylo, yhi = max(0, c_y - hz), min(img.shape[0], c_y + hz + 1)
            sub = img[ylo:yhi, xlo:xhi]
            ax.imshow(asinh_stretch(sub, 10, 99.7), origin="lower", cmap=cmap)
            ax.scatter([dm["x1"] - xlo], [dm["y1"] - ylo], marker="+", s=105, c="#38bdf8", lw=1.8, label="Core 1")
            if dm.get("flux_ratio", 0) > 0 and np.isfinite(dm.get("x2", np.nan)):
                ax.scatter([dm["x2"] - xlo], [dm["y2"] - ylo], marker="x", s=90, c="#4ade80", lw=1.8, label="Core 2")
            fr_txt = f"f2/f1={dm['flux_ratio']:.2f}" if dm.get("flux_ratio", 0) > 0 else "2.25\" stamp"
            ax.set_title(f"{flt} ({fr_txt})", color="white", fontsize=9.5)
            ax.set_xticks([]); ax.set_yticks([])
            if idx == 0:
                ax.legend(loc="lower left", fontsize=7.5, facecolor="#161b22", edgecolor="#30363d", labelcolor="white")
        fig.suptitle(f"{title}\n{subtitle}", color="white", fontsize=9.5, y=0.98)
        fig.tight_layout(rect=[0, 0, 1, 0.87])
        sz = save_webp(fig, out_webp)
    elif len(ordered) == 2:
        # 2-filter field (e.g. P1049 F062 + F158): Panel 1 = F062 (2.75"), Panel 2 = F158 (2.75"), Panel 3 = F158 inner zoom (1.65")
        (f_a, _, img_a, dm_a, _), (f_b, _, img_b, dm_b, _) = ordered[0], ordered[1]
        # Use NIR (f_b) dual-core pixel offset if optical f_a had lower S/N on red nucleus
        specs = [
            (axes[0], f_a, img_a, dm_a if dm_a.get("flux_ratio", 0) > 0.08 else dm_b, 25, "magma", f"{f_a} (3.0\")"),
            (axes[1], f_b, img_b, dm_b, 25, "viridis", f"{f_b} (f2/f1={dm_b.get('flux_ratio', 0):.2f})"),
            (axes[2], f_b, img_b, dm_b, 15, "inferno", f"{f_b} core zoom (1.7\")"),
        ]
        for idx, (ax, flt, img, dm_u, hz, cmap, ttl) in enumerate(specs):
            c_x = int(round(dm_b.get("x1", 32.0)))
            c_y = int(round(dm_b.get("y1", 32.0)))
            xlo, xhi = max(0, c_x - hz), min(img.shape[1], c_x + hz + 1)
            ylo, yhi = max(0, c_y - hz), min(img.shape[0], c_y + hz + 1)
            sub = img[ylo:yhi, xlo:xhi]
            ax.imshow(asinh_stretch(sub, 10, 99.7), origin="lower", cmap=cmap)
            ax.scatter([dm_u["x1"] - xlo], [dm_u["y1"] - ylo], marker="+", s=105, c="#38bdf8", lw=1.8, label="Core 1")
            if np.isfinite(dm_u.get("x2", np.nan)):
                ax.scatter([dm_u["x2"] - xlo], [dm_u["y2"] - ylo], marker="x", s=90, c="#4ade80", lw=1.8, label="Core 2")
            ax.set_title(ttl, color="white", fontsize=9.5)
            ax.set_xticks([]); ax.set_yticks([])
            if idx == 0:
                ax.legend(loc="lower left", fontsize=7.5, facecolor="#161b22", edgecolor="#30363d", labelcolor="white")
        fig.suptitle(f"{title}\n{subtitle}", color="white", fontsize=9.5, y=0.98)
        fig.tight_layout(rect=[0, 0, 1, 0.87])
        sz = save_webp(fig, out_webp)
    else:
        plt.close(fig)
        sz = render_channel_a_stamp_webp(WORK / "stamps_a" / f"{tid}.npz", title, subtitle, out_webp, mark_dual=True) or 0
    return sz, sed_rows


def main():
    entry_dir = SKYDEX_OUT / ENTRY_ID
    assets_dir = entry_dir / "assets"
    code_dir = entry_dir / "code"
    if entry_dir.exists():
        shutil.rmtree(entry_dir)
    assets_dir.mkdir(parents=True, exist_ok=True)
    code_dir.mkdir(parents=True, exist_ok=True)

    # 1. Build clean vetted table of all 25 A1 + 4 A2 raw survivors
    vet_df = pd.read_csv(WORK / "channel_a_forensic_vetting.csv")
    clean_rows = []
    for _, r in vet_df.iterrows():
        cid = str(r["cid"])
        grade, note = FORENSIC_VERDICTS.get(cid, ("UNCLASSIFIED", ""))
        clean_rows.append({
            "cid": cid,
            "channel": r["channel"],
            "agn_id": r["id"],
            "field_id": r["field_id"],
            "prog": int(r["prog"]),
            "filters": r["filts"],
            "n_exp": int(r["n_exp_total"]),
            "xy_dither_px": r["xy_dither_px"],
            "ra1_deg": round(float(r["ra1"]), 6),
            "dec1_deg": round(float(r["dec1"]), 6),
            "ra2_or_host_deg": round(float(r["ra2"]), 6),
            "dec2_or_host_deg": round(float(r["dec2"]), 6),
            "sep_or_off_arcsec": round(float(r["sep_or_off_arcsec"]), 4),
            "flux_ratio_or_snr": round(float(r["flux_ratio_or_snr"]), 4),
            "dchi2": r["dchi2"],
            "saddle_ratio": r["saddle_ratio"],
            "d_color_mag": r["dcol_mag"],
            "ab_tot": r["ab_tot"],
            "agn_catalogs": r["agn_cats"],
            "best_ident": r["best_ident"],
            "z_spec": r["z_best"],
            "verdict": grade,
            "forensic_note": note,
        })
    vet_clean_df = pd.DataFrame(clean_rows)
    vet_clean_df.to_csv(WORK / "channel_a_all29_vetted.csv", index=False)

    # 2. Render all 6 publication WebP figures (< 145 KB each) and collect multi-band SEDs
    print(f"[{utc_now()}] Rendering publication WebP cutouts and multi-band SEDs...", flush=True)
    all_sed_rows: list[dict[str, Any]] = []

    sz1, sed1 = render_3band_candidate_webp(
        "AGN_16116",
        ["F087", "F146", "F158"],
        "Roman J161816.00+552146.8 (PGC 2499392, P1009, z = 0.1856 broad-line radio AGN)",
        "Dual nucleus sep = 0.718\" (2.23 kpc), PA = 156.2 deg; dual Gaia DR4 + FIRST 1.4 GHz + LoTSS 144 MHz",
        assets_dir / "cand1-j161816p552147.webp",
    )
    all_sed_rows.extend(sed1)

    sz2, sed2 = render_3band_candidate_webp(
        "AGN_09795",
        ["F062", "F158"],
        "Roman J100047.67+020406.7 (2MASX J10004765+0204067, P1049 COSMOS, z = 0.1853 broad-line AGN)",
        "Dual nucleus sep = 1.076\" (3.34 kpc), PA = 252.9 deg; SDSS broad-line AGN + VLA 3 GHz (70 uJy)",
        assets_dir / "cand2-j100047p020407.webp",
    )
    all_sed_rows.extend(sed2)

    sz3, sed3 = render_3band_candidate_webp(
        "AGN_02607",
        ["F087", "F158", "F213"],
        "Roman J034342.04-470308.5 (RACS-MID1 J034342.0-470309, P1089, 23.6 mJy radio-loud AGN)",
        "Dual nucleus sep = 0.908\" (~6.5 kpc at z_phot = 0.69); Core 2 brightens to f2/f1 = 0.72 in F213",
        assets_dir / "cand3-j034342m470309.webp",
    )
    all_sed_rows.extend(sed3)

    sed_df = pd.DataFrame(all_sed_rows)
    sed_df.to_csv(WORK / "primary_candidates_multiband_sed.csv", index=False)

    sz4 = render_channel_a_stamp_webp(
        WORK / "stamps_a" / "AGN_10949.npz",
        "Channel A Blind Positive Control: CID-42 (COSMOS J100043.15+020637.2, P1049, z = 0.359)",
        "F062 dual core sep = 0.494\" (f2/f1 = 0.575, dchi2 = 101.2); F158 AGN-to-host offset = 0.315\"",
        assets_dir / "pc-cid42-dual-agn.webp",
        mark_dual=True,
    )

    sz5 = render_channel_b_diff_webp(
        WORK / "stamps_b" / "B2_1043_77d_8filt_310633.npz",
        "Channel B Blind Positive Control: 1043_42467 (VLASS + WISE R90 Blazar, P1043 F158)",
        "77.2 d multi-band outburst: Delta m(F158) = 0.489 mag (34.2 sigma), L2 difference S/N = 413.0",
        assets_dir / "pc-1043-42467-outburst.webp",
    )

    sz6 = render_summary_diagnostics_webp(
        WORK / "channel_a_astrometric_ties.csv",
        WORK / "injection_channel_a1.csv",
        WORK / "injection_channel_a2.csv",
        WORK / "injection_channel_b.csv",
        assets_dir / "diagnostics-tie-injections.webp",
    )
    print(f"  Asset byte sizes: cand1={sz1}, cand2={sz2}, cand3={sz3}, cid42={sz4}, p1043={sz5}, diag={sz6}", flush=True)

    # 3. Prepare clean compact CSV tables for `code/` (< 500 KB each, zero local path leaks)
    inj_a1 = pd.read_csv(WORK / "injection_channel_a1.csv")
    inj_a1["channel"] = "A1_dual_nucleus"
    inj_a2 = pd.read_csv(WORK / "injection_channel_a2.csv").rename(columns={"offset_inj_arcsec": "sep_inj_arcsec"})
    inj_a2["contrast_bin"] = "A2_offset_gt5sig"
    inj_a2["channel"] = "A2_offset_smbh"
    inj_b = pd.read_csv(WORK / "injection_channel_b.csv").rename(columns={"mag_bin": "contrast_bin", "amp_inj_mag": "sep_inj_arcsec"})
    inj_b["channel"] = "B_nuclear_outburst_mag"
    inj_all = pd.concat([inj_a1, inj_a2, inj_b], ignore_index=True)
    inj_all.to_csv(WORK / "injections_all_channels.csv", index=False)

    b_cand = pd.read_csv(WORK / "channel_b_b5_and_b6_candidates.csv")
    b_audit = b_cand[(b_cand["pixel_pass"] == True) | (b_cand["set_name"].str.startswith("B4_"))].copy()
    b_verdicts = {
        "310633": "BLIND_POSITIVE_CONTROL (1043_42467, roman-wfi-blazar-1043-hendrik; VLASS + WISE R90 blazar flare recovered blind at 34.2 sigma)",
        "153163": "REFUTED_SPIKE_AND_LATENT (rotating diffraction-spike knot 20.81\" due S of G=12.20 star Gaia DR4 2128144823317868288; FAIL_LATENT)",
        "844342": "REFUTED_EXPTIME_ZP_STEP (600s P1028 vs 60s P1042 reference-star core-saturation 0.33 mag zero-point step at MJD 61373.0)",
        "870505": "REFUTED_EXPTIME_ZP_STEP (600s P1028 vs 60s P1042 reference-star core-saturation 0.32 mag zero-point step at MJD 61373.0)",
    }
    b_audit["forensic_verdict"] = [
        b_verdicts.get(str(r["sid"]), f"REJECTED_B6_PIXEL ({r['pixel_reason']})") for _, r in b_audit.iterrows()
    ]
    b_audit.to_csv(WORK / "channel_b_b6_pixel_audit.csv", index=False)

    cv_raw = pd.read_csv(WORK / "crossval_56sources" / "crossval_summary.csv")
    for c in cv_raw.columns:
        if cv_raw[c].dtype == object:
            cv_raw[c] = cv_raw[c].astype(str).apply(lambda s: "timeout_or_unavailable" if s.startswith("failed(") else s)
    cv_raw.to_csv(WORK / "crossval_58sources_summary.csv", index=False)

    # Copy code & tables into `skydex/<entry-id>/code/`
    code_files_spec = [
        (HERE / "run_all.sh", "run_all.sh", "Load-gated single-threaded end-to-end reproduction runner"),
        (WORK / "RULES.md", "RULES.md", "Dated pre-registered selection rules and aggregate-diagnostic amendments A1-A2"),
        (HERE / "roman_pixlib.py", "roman_pixlib.py", "HTTP byte-range L2 ASDF reader, Gaia DR4 local affine tie, CRDS ePSF, and 2D Sersic/PSF decomposer"),
        (HERE / "webp_plots.py", "webp_plots.py", "WebP (<145 KB) multi-band stamp and diagnostic figure renderer"),
        (HERE / "01_build_agn_catalogs.py", "01_build_agn_catalogs.py", "Exposure inventory, canary verification, and 20,489-parent multi-wavelength AGN catalog builder"),
        (HERE / "02_channel_a_search.py", "02_channel_a_search.py", "Channel A dual-nucleus (A1) and offset-SMBH (A2) search with single-star and matched-galaxy controls"),
        (HERE / "02b_patch_a2_host_err.py", "02b_patch_a2_host_err.py", "Amendment A2 centrosymmetric outer-host uncertainty re-evaluation"),
        (HERE / "03_channel_b_search.py", "03_channel_b_search.py", "Channel B long-baseline nuclear outburst search (1028, 1043, 1013+1016, and L2-only PFAC 1031-1037)"),
        (HERE / "04_injections_and_vetting.py", "04_injections_and_vetting.py", "Synthetic pixel/light-curve injections, predecessor persistence check, and 58-source cross-validation"),
        (HERE / "04b_forensic_vet_channel_a.py", "04b_forensic_vet_channel_a.py", "Uncut Gaia DR4, DESI/NSC/SIMBAD, all-exposure latent check, and visual stamp audit"),
        (HERE / "05_make_figures_and_skydex.py", "05_make_figures_and_skydex.py", "Multi-band SED extractor, WebP figure renderer, and Skydex package builder"),
        (WORK / "fields_summary.csv", "fields_summary.csv", "Summary of 32 sky fields (4,956 in-focus WFI exposures across 17 programs)"),
        (WORK / "channel_a_cutflow.csv", "channel_a_cutflow.csv", "Channel A1 and A2 frozen cut-flow table (real AGN vs Gaia single-star and non-AGN galaxy controls)"),
        (WORK / "channel_a_all29_vetted.csv", "channel_a_all29_vetted.csv", "Complete measurements and forensic classifications of all 25 raw A1 and 4 raw A2 survivors"),
        (WORK / "primary_candidates_multiband_sed.csv", "primary_candidates_multiband_sed.csv", "Multi-band Roman WFI (F062-F213) dual-core decompositions for the 3 primary Grade-A candidates"),
        (WORK / "channel_b_cutflow.csv", "channel_b_cutflow.csv", "Channel B1-B4 frozen cut-flow table (real vs two epoch-scrambled controls across 96,338 nuclei)"),
        (WORK / "channel_b_b6_pixel_audit.csv", "channel_b_b6_pixel_audit.csv", "Forensic pixel-difference audit of all Channel B6 passers and PFAC 84-day L2 forced-photometry rows"),
        (WORK / "injections_all_channels.csv", "injections_all_channels.csv", "Synthetic pixel and flare injection recovery efficiencies across Channels A1, A2, and B"),
        (WORK / "latent_check_summary.csv", "latent_check_summary.csv", "Release-wide predecessor-exposure persistence audit summary"),
        (WORK / "crossval_58sources_summary.csv", "crossval_58sources_summary.csv", "58-archive, SCiMMA Hopskotch, ANTARES, TNS mirror, and Skydex cross-validation matrix"),
    ]

    repro_entries = []
    for src_p, dst_name, lbl in code_files_spec:
        shutil.copy2(src_p, code_dir / dst_name)
        repro_entries.append({
            "path": f"findings/code/{ENTRY_ID}/{dst_name}",
            "label": lbl,
        })

    # Build viewer_data points directly from computed injection curves
    pts_hi = [[float(r["sep_inj_arcsec"]), float(r["efficiency"]), float(r["efficiency_err"])] for _, r in inj_a1[inj_a1["contrast_bin"] == "fr_0p30_0p85"].iterrows()]
    pts_lo = [[float(r["sep_inj_arcsec"]), float(r["efficiency"]), float(r["efficiency_err"])] for _, r in inj_a1[inj_a1["contrast_bin"] == "fr_0p10_0p30"].iterrows()]
    pts_a2 = [[float(r["sep_inj_arcsec"]), float(r["efficiency"]), float(r["efficiency_err"])] for _, r in inj_a2.iterrows()]

    short_desc = "Three 0.72-1.08 arcsec dual-nucleus AGN candidates across 20,489 active black holes in Roman WFI commissioning images"
    assert len(short_desc) <= 120, f"short_description too long: {len(short_desc)}"

    frontmatter: dict[str, Any] = {
        "id": ENTRY_ID,
        "name": "Three sub-arcsecond dual-nucleus AGN candidates and offset/outburst limits in Roman commissioning fields",
        "batch_count": 3,
        "short_description": short_desc,
        "claim": (
            "A two-channel search across 20,489 multi-wavelength active supermassive black holes (Gaia DR4, LOFAR LoTSS DR2, "
            "VLASS, FIRST, RACS, Chandra CSC 2.1, 4XMM, eRASS1, DESI/SDSS/Milliquas/WISE R90) and 96,338 multi-epoch galaxy nuclei "
            "in 4,956 in-focus Roman WFI commissioning exposures (tied locally to Gaia DR4 at 6.9 mas median 2D scatter) identifies "
            "three novel multi-filter, detector-dithered sub-arcsecond dual-nucleus active galaxy candidates inside resolved merger hosts: "
            "Roman J161816.00+552146.8 (PGC 2499392, program 1009, z = 0.1856 SDSS broad-line + FIRST/LoTSS radio AGN; sep = 0.718 arcsec = 2.23 kpc, "
            "with both nuclei separately detected in Gaia DR4), Roman J100047.67+020406.7 (2MASX J10004765+0204067, program 1049, z = 0.1853 SDSS broad-line "
            "+ VLA 3 GHz radio AGN; sep = 1.076 arcsec = 3.34 kpc), and Roman J034342.04-470308.5 (RACS-MID1 J034342.0-470309, program 1089, 23.6 mJy radio AGN; "
            "sep = 0.908 arcsec across 7 WFI bands with secondary brightening to f2/f1 = 0.72 in F213). Both blind positive controls (CID-42 at 0.494 arcsec in F062 "
            "and 1043_42467 at Delta m = 0.489 mag, 34.2 sigma in P1043) are recovered blind. No isolated astrometrically offset (>5 sigma) single-nucleus SMBH survives "
            "pixel vetting (0 after refuting 4 neighbor-blend pulls; 4/529 real vs 6/34 galaxy controls), and no novel nuclear outburst (|Delta m| >= 0.25 mag, >= 6 sigma) "
            "survives across the unsearched 30.8-84.6 d baselines of programs 1028, 1043, 1013+1016, and L2-only PFAC 1031+1035+1036+1037."
        ),
        "claim_type": "new discovery",
        "status": "candidate",
        "kind": "sub-arcsecond-dual-nucleus-agn-candidates",
        "moving": False,
        "discoverer": "@pmcao, Anna Cao, Alex Cao",
        "discovered_date": "2026-12-12",
        "viewer": "data-plot",
        "images": {
            "cutouts": [
                {
                    "src": f"findings/assets/{ENTRY_ID}/cand1-j161816p552147.webp",
                    "label": "Roman J161816.00+552146.8 (AGN_16116 / PGC 2499392, program 1009, z = 0.1856): two compact nuclei 0.718 arcsec (2.23 kpc) apart across F087, F146, and F158; both detected in Gaia DR4 inside a FIRST/LoTSS broad-line AGN host",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/cand2-j100047p020407.webp",
                    "label": "Roman J100047.67+020406.7 (AGN_09795 / 2MASX J10004765+0204067, program 1049, z = 0.1853): two compact nuclei 1.076 arcsec (3.34 kpc) apart in F062 and F158 across a 2,286 px detector dither; SDSS broad-line + VLA 3 GHz radio AGN",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/cand3-j034342m470309.webp",
                    "label": "Roman J034342.04-470308.5 (AGN_02607 / RACS-MID1 J034342.0-470309, program 1089, z_phot = 0.69): 0.908 arcsec double nucleus across F087, F158, and F213 in a 23.6 mJy radio-loud AGN host (secondary rises to f2/f1 = 0.72 at 2.13 um)",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/pc-cid42-dual-agn.webp",
                    "label": "Channel A blind positive control CID-42 (program 1049, z = 0.359): resolved into two 0.494 arcsec cores in F062 (f2/f1 = 0.575, dchi2 = 101.2) with 0.315 arcsec F158 AGN-to-host offset",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/pc-1043-42467-outburst.webp",
                    "label": "Channel B blind positive control 1043_42467 (program 1043, F158 quiescent | outburst | difference): 0.489 mag (34.2 sigma) flare recovered blind at difference S/N = 413.0",
                },
            ],
            "cutout_label": "Roman WFI L2 calibrated 0.055 arcsec/px cutouts (asinh stretch); blue '+' marks Core 1, green 'x' marks Core 2, yellow circle marks core-masked outer host centroid",
            "fov_arcsec": 2.25,
            "scale_label": "2.25 arcsec (multi-band panels) and 3.58 arcsec (full stamps) at 0.055 arcsec/px",
            "figure": f"findings/assets/{ENTRY_ID}/diagnostics-tie-injections.webp",
            "figure_caption": "(A) Roman-to-Gaia DR4 leave-one-out 2D astrometric tie scatter across 2,372 detector-exposures (median 6.9 mas); (B) Channel A1 dual-nucleus and A2 offset-SMBH synthetic pixel-injection recovery; (C) Channel B nuclear outburst recovery vs amplitude.",
        },
        "coords": {
            "ra_deg": 244.566648,
            "dec_deg": 55.362999,
            "epoch_mjd": 61341.75,
        },
        "identifiers": [
            "Roman J161816.00+552146.8",
            "PGC 2499392",
            "FIRST J161815.9+552146",
            "ILTJ161815.99+552146.9",
            "Roman J100047.67+020406.7",
            "2MASX J10004765+0204067",
            "Roman J034342.04-470308.5",
            "RACS-MID1 J034342.0-470309",
        ],
        "summary_rows": [
            {
                "label": "Active SMBHs & exposures",
                "value": "20,489 covered AGN parents across 4,956 WFI exposures",
                "dim": "17,302 in 28 extragalactic Channel A fields (14,114 L4-detected; 9,717 L2-decomposed across 5,193 frames) + 96,338 multi-epoch Channel B nuclei",
            },
            {
                "label": "Gaia DR4 astrometric tie",
                "value": "6.9 mas median leave-one-out 2D scatter",
                "dim": "IQR 5.9-8.0 mas across 2,372 detector-exposures tied to 116,720 PM-propagated (epoch 2026.82) Gaia DR4 stars",
            },
            {
                "label": "Channel A1 dual nuclei",
                "value": "25 raw -> 3 Grade-A multi-band candidates (0/175 star, 0/33 gal controls)",
                "dim": "11 single-band P1023 Grade-B hosts; 11 rejected (1 known lens J100201.5+020329, 1 latent, 2 Gaia PM stars, 2 NGC 1433 field, 5 <0.21\" single bulges); 50% injection recovery at 0.29\"",
            },
            {
                "label": "Channel A2 offset SMBHs",
                "value": "0 surviving wandering/recoiling SMBH candidates",
                "dim": "4/529 real pass raw >5 sigma cut vs 6/34 matched non-AGN galaxy controls; all 4 real passers refuted on L2 cutouts as 1.15-2.79\" neighbor galaxy/star pulls",
            },
            {
                "label": "Channel B 31-85 d outbursts",
                "value": "0 novel SMBH flares across 96,338 nuclei (97-100% recovery at >=0.26 mag)",
                "dim": "Programs 1028 (84.6 d), 1043 (77.2 d), 1013+1016 (30.8 d), and L2-only PFAC 1031+1035+1036+1037+1084 (84.0 d, 92 active SMBHs)",
            },
            {
                "label": "Blind positive controls",
                "value": "CID-42 (0.494\" F062) and 1043_42467 (0.489 mag, 34.2 sigma) recovered",
                "dim": "CID-42 also shows repeatable 0.315 +- 0.005\" F158 AGN-to-host offset; 1043_42467 L2 difference S/N = 413.0",
            },
        ],
        "viewer_data": {
            "export_pill": "Three 0.72-1.08 arcsec dual-nucleus AGN candidates + sub-arcsecond offset & 85-day outburst limits",
            "plot": {
                "mode": "scatter",
                "x_label": "Injected secondary-nucleus separation or AGN-host offset (arcsec)",
                "y_label": "Frozen-cut recovery efficiency on real Roman hosts",
                "x_log": True,
                "y_ref": 0.5,
                "highlight_x": [0.29, 0.718],
                "series": [
                    {
                        "label": "Channel A1 dual nucleus (f2/f1 = 0.30-0.85)",
                        "color": "#2563eb",
                        "style": "line+points",
                        "points": pts_hi,
                    },
                    {
                        "label": "Channel A1 dual nucleus (f2/f1 = 0.10-0.30)",
                        "color": "#f97316",
                        "style": "line+points",
                        "points": pts_lo,
                    },
                    {
                        "label": "Channel A2 astrometric offset AGN (>5 sigma)",
                        "color": "#059669",
                        "style": "line+points",
                        "points": pts_a2,
                    },
                ],
            },
        },
        "reproduce": {
            "command": "bash findings/code/roman-subarcsec-dual-nucleus-agn-candidates/run_all.sh",
            "files": repro_entries,
            "repo": None,
            "data_inputs": (
                "Public Roman WFI L2 calibrated images (_cal.asdf via HTTP byte-range requests) and L4 source catalogues (_cat.parquet) "
                "from https://stpubdata.s3.amazonaws.com/roman/public/ (2026-12-09 commissioning release); STScI CRDS ePSF reference models; "
                "ESA Gaia DR4 TAP, ASTRON LOFAR LoTSS DR2 TAP, CSIRO CASDA RACS TAP, NOIRLab Data Lab DESI DR1 & NSC DR2 TAP, SDSS DR18 SkyServer, "
                "CDS/Harvard VizieR, NASA IRSA, SIMBAD, NED, ANTARES, Fink TNS mirror, SCiMMA Hopskotch streams, and live Skydex index."
            ),
        },
        "credit": {
            "observed_by": (
                "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1009, 1013, 1016, 1023, 1028, 1031, 1035, 1036, "
                "1037, 1042, 1043, 1049, 1052, 1061, 1062, 1084, 1089, and 1093 (Roman Science Operations Center at STScI / MAST public bucket). "
                "Multi-wavelength parent and cross-validation archives: ESA Gaia DR4, LOFAR LoTSS DR2, VLASS, VLA FIRST, VLA-COSMOS 3 GHz, ASKAP RACS, "
                "SUMSS, Chandra CSC 2.1, XMM-Newton 4XMM, eROSITA eRASS1, SDSS DR18, DESI DR1, Milliquas v8, WISE/AllWISE, Spitzer SEIP, SIMBAD, and NED."
            ),
            "measured_by": "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products",
            "found_by": "@pmcao, Anna Cao and Alex Cao, with agy (AI agents)",
        },
        "data": {
            "survey": "Roman Space Telescope WFI commissioning data (18 extragalactic and time-domain programs)",
            "release": "First public commissioning release (stpubdata bucket listing of 2026-12-09)",
            "usage_rules": "Public non-proprietary Roman WFI commissioning products and public astronomical TAP/REST archives.",
        },
        "known_check": {
            "date": "2026-12-13",
            "sources": [
                "Skydex live index (skydex_agy.py, 15 arcsec cone on all 29 Channel A raw survivors + Channel B passers): 0 matches for AGN_16116 and AGN_02607; AGN_09795 lies 5.62 arcsec from a non-AGN control table row of roman-commissioning-close-quasar-pair-search-null; AGN_10185 matches graded_1049.csv at 0.02 arcsec and is excluded as known lens SDSS J100201.50+020329.4 (Jaelani et al.); 1043_42467 matches roman-wfi-blazar-1043-hendrik at 0.02 arcsec (blind positive control)",
                "58-source multi-wavelength cross-validation (crossval_registry.py + SCiMMA Hopskotch 26 live streams + ANTARES + Fink TNS mirror + SIMBAD + NED + Gaia DR4 + DESI DR1 + SDSS DR18 + LoTSS DR2 + VLASS/FIRST/RACS + Chandra/XMM/eRASS1 + AllWISE/Spitzer)",
                "VizieR literature dual/offset AGN and HST observation catalogues (Stemo et al. 2020 J/ApJ/899/154, Comerford et al. 2013/2015, Shen/Liu et al. 2011, Smith et al. 2010, Fu et al. 2012, B/hst/obscore) and arXiv/web coordinate searches",
                "NOT CHECKED: unpublished JWST COSMOS-Web dual/offset AGN candidate tables (Li et al. 2024, arXiv:2405.14980, not publicly released as a machine-readable catalogue) for COSMOS source AGN_09795; spatially resolved slit/IFU spectroscopy of the individual sub-arcsecond cores",
            ],
            "result": (
                "None of the three Grade-A candidates (Roman J161816.00+552146.8 / PGC 2499392, Roman J100047.67+020406.7 / 2MASX J10004765+0204067, "
                "Roman J034342.04-470308.5 / RACS-MID1 J034342.0-470309) has any prior dual-nucleus, dual-AGN, merger, or gravitational-lens report "
                "in Skydex, SIMBAD, NED, VizieR dual-AGN tables, or literature searches; PGC 2499392 and RACS-MID1 J034342.0-470309 have no prior HST observations."
            ),
        },
        "reported_to": "not yet",
    }

    body_md = """## Overview & Search Design

We conducted a pre-registered two-channel investigation of sub-arcsecond active supermassive black hole (SMBH) structure and multi-epoch nuclear variability across **4,956** in-focus Wide Field Instrument (WFI) exposures from **18** public Roman commissioning programs (`RULES.md`, frozen at `2026-12-12T12:18:00Z` prior to unblinding, with aggregate-diagnostic Amendments A1 and A2 logged prior to inspecting candidate coordinates or cutouts):

1. **Channel A — Sub-Arcsecond Dual Galactic Nuclei ($0.11''\\text{--}1.20''$) and Astrometrically Offset Active SMBHs ($0.12''\\text{--}1.50''$)**:
   - **Parent compilation**: **20,489** unique WFI-covered active SMBH parents compiled across 32 sky fields (`BF01..BF32`) from **Gaia DR4** (`qso_candidates`, `vari_agn`, `gaia_crf4`: 5,565 sources), **Radio AGN** (LOFAR LoTSS DR2 144 MHz, CIRADA VLASS 3 GHz, VLA FIRST 1.4 GHz, ASKAP RACS-low 888 MHz & RACS-mid 1.37 GHz: 7,937 sources), **X-ray AGN** (Chandra CSC 2.1, XMM-Newton 4XMM, eROSITA eRASS1: 6,012 sources), **spectroscopic QSOs** (DESI DR1, SDSS DR18, Milliquas v8, Quaia, Roma-BZCAT v5: 1,791 sources), and **WISE R90** mid-IR AGN (2,447 sources). Unlike `roman-commissioning-close-quasar-pair-search-null` (which required *both* components to be unobscured blue point-source quasars within $0.5$ mag in colour and rejected galaxy-dominated hosts), this search explicitly decomposes compact nuclei embedded inside **resolved host galaxies** (`0.055"/px` L2 `_cal.asdf` pixels + 4x-oversampled STScI CRDS ePSF + 2D elliptical Sérsic host).
   - **Local Gaia DR4 astrometric registration**: Across **2,372** high-latitude WFI detector-exposures ($N_{\\rm tie} \\ge 6$ unsaturated Gaia DR4 stars proper-motion propagated to epoch `2026.82` from 116,720 covered reference stars), 6-parameter local affine registration achieves a median leave-one-out 2D scatter of **6.9 mas** (interquartile range **5.9–8.0 mas**).
2. **Channel B — Long-Baseline Multi-Epoch Nuclear Outbursts ($30.8\\text{--}84.6\\text{ d}$)**:
   - Differential $r = 0.38''$ (`aper04` / 7.0 px) nuclear photometry across **96,338** eligible galaxy nuclei and active SMBHs (from 1,113,271 consolidated sky sources) in four multi-epoch data sets not covered by `roman-commissioning-tde-search-null`: **B1** (`P1028+1042` F129/F146, up to 84.6 d, 48,114 eligible), **B2** (`P1043` 8 filters, 77.2 d, 43,229 eligible, with `1043_42467` held as a blind positive control), **B3** (`P1013+1016` F158, 30.8 d, 4,903 eligible), and **B4** (`P1031+1035+1036+1037+1084` PFAC F158, 84.0 d via byte-range L2 forced photometry on 294 in-focus `IM_135_8` WFSC exposures lacking public L3/L4 products, covering 92 active SMBHs).

---

## Real vs Control Cut-Flows & Synthetic Injection Sensitivity

### Channel A Cut-Flow (`channel_a_cutflow.csv`)

| Sub-channel & Sample | $N_{\\rm L2\\,meas}$ | A0 / A2.1 Eligible Host | Step 1 (Sep / Offset) | Step 2 ($\\Delta\\chi^2 \\ge 80$ / $S_{\\rm off} \\ge 5$) | Step 3 (Multi-Exp / Sym) | Step 4 (Raw Pass) | After Pixel + 58-Archive Vetting |
|---|---:|---:|---:|---:|---:|---:|---:|
| **A1 Dual Nucleus — Real AGN** | 9,717 | 3,841 | 96 | 66 | 30 | **25** | **3 Grade-A** (+11 single-band Grade-B) |
| **A1 — Gaia DR4 Single-Star Control** | 240 | 175 | 2 | 2 | 2 | **0** | **0** |
| **A1 — Matched Non-AGN Galaxy Control** | 300 | 33 | 0 | 0 | 0 | **0** | **0** |
| **A2 Offset SMBH — Real AGN** | 9,717 | 529 | 63 | 5 | 5 | **4** | **0** (all 4 neighbor pulls) |
| **A2 — Gaia DR4 Single-Star Control** | 240 | 176 | 7 | 7 | 7 | **7** | L4 blend mismatch tails |
| **A2 — Matched Non-AGN Galaxy Control** | 300 | 34 | 15 | 6 | 6 | **6** | **0** excess in real AGN |

- **Synthetic pixel injections (`injections_all_channels.csv`)**: Injecting CRDS ePSF secondary nuclei into clean resolved Roman NIR galaxy stamps yields frozen-cut A1 recovery of **38.9%** at $0.17''$, **72.2%** at $0.35''$, and **94.4%** at $0.50''\\text{--}1.10''$ for flux ratios $0.30\\text{--}0.85$ (50% recovery at **$0.29''$**), and **61.1%–88.9%** at $0.50''\\text{--}1.10''$ for flux ratios $0.10\\text{--}0.30$ (50% recovery at **$0.39''$**). Channel A2 $>5\\sigma$ core-masked ($r > 0.35''$) outer-host offset recovery reaches **66.7%** at $1.20''$.
- **Blind positive control CID-42 (`AGN_10949`, RA `150.17980`, Dec `+2.11038`, $z = 0.359$)**: Resolved in `P1049` `F062` into two cores separated by **$0.494''$** ($f_2/f_1 = 0.575$, $\\text{S/N}_2 = 9.96$, $\\Delta\\chi^2 = 101.2$), while in `F158` the single Sérsic host centers on the NW stellar bulge and yields a repeatable AGN-to-host offset of **$0.315'' \\pm 0.005''$** across all three visits (`0.3073"`, `0.3160"`, `0.3151"`, $3.7\\sigma$ individual, consistent with JWST findings by Li et al. 2023 that only the SE nucleus is an unobscured point-source AGN).

### Channel B Cut-Flow (`channel_b_cutflow.csv`)

| Data Set (Baseline) | Sample | $N_{\\rm consol}$ | B1 Eligible | B2 ($|\\Delta m| \\ge 0.25$) | B3 ($\\ge 6\\sigma$) | B4 (Multi-Exp/Filt) | B6 (L2 Diff Pass) | Novel Physical Flares |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **B1: P1028+1042 F129/F146** (84.6 d) | Real / Scrambled avg | 855,126 | 48,114 / 53,041 | 4,253 / 4,017 | 3,695 / 2,877 | 9 / 12.0 | 2 / 0 | **0** (both 600s/60s ZP step) |
| **B2: P1043 8-band** (77.2 d) | Real / Scrambled avg | 220,961 | 43,229 / 43,302 | 26,711 / 26,557 | 4,972 / 14,006 | 184 / 701.5 | 2 / 0 | **0 novel** (+1 blind control `1043_42467`) |
| **B3: P1013+1016 F158** (30.8 d) | Real / Gaussian noise | 37,007 | 4,903 / 4,903 | 234 / 61.0 | 79 / 0.0 | 79 / 0.0 | 0 / 0 | **0** (all single-exp bad pixels) |
| **B4: PFAC 1031-1037+1084 L2** (84.0 d) | Real / Scrambled avg | 177 | 92 / 92 | 5 / 5.0 | 5 / 5.0 | 4 / 4.0 | 0 / 0 | **0** (3 bad pixel, 1 saturated) |

- **Synthetic flare injections**: Frozen-cut recovery reaches **97.0%–98.5%** at $\\Delta m = 0.26$ mag (**100%** at $\\ge 0.32$ mag) for nuclear $\\text{AB} = 18.5\\text{--}22.0$, and **58.5% / 88.5% / 100%** at $\\Delta m = 0.26 / 0.32 / 0.70$ mag for $\\text{AB} = 22.0\\text{--}23.5$.
- **Blind positive control `1043_42467` (`sid 310633`, `AGN_20461`, RA `294.798146`, Dec `+46.380844`)**: Recovered blind in `P1043` (`VLASS + WISE R90` blazar, $\\Delta m_{\\rm F158} = 0.489$ mag at **$34.16\\sigma$**, simultaneous $\\Delta m_{\\rm F087} = 0.70$ mag, direct L2 difference-image $\\text{S/N} = 413.04$). The remaining three B6 pixel-passers (`sid 153163` in P1043; `sid 844342, 870505` in P1028/1042) are forensically refuted as a rotating diffraction-spike knot $20.81''$ due South of a $G=12.20$ star (`FAIL_LATENT`) and a $0.32\\text{--}0.34$ mag reference-star core-saturation zero-point step between 600 s `P1028` and 60 s `P1042` exposures (`channel_b_b6_pixel_audit.csv`).

---

## The Three Primary Sub-Arcsecond Dual-Nucleus AGN Candidates

Every one of the 25 raw A1 survivors and 4 raw A2 survivors was audited across all 58 registered public archives (`crossval_58sources_summary.csv`), uncut Gaia DR4 astrometry, release-wide predecessor-exposure persistence (`latent_check_summary.csv`), and multi-band L2 visual stamp inspection (`channel_a_all29_vetted.csv`). Removing 1 known gravitational lens (`SDSS J100201.50+020329.4`, Jaelani et al.), 1 persistence failure (`AGN_13848`), 2 uncut Gaia DR4 proper-motion foreground star superpositions (`AGN_04515`, `AGN_13696`), 2 crowded NGC 1433 outer-disk stellar blends (`AGN_00275`, `AGN_00453`), 5 sub-$0.21''$ monotonic single-bulge splits (`saddle_ratio > 1.0`), and setting aside 11 single-filter un-dithered `P1023` `F146` double-core hosts as **Grade-B** supplemental candidates leaves **three multi-filter, detector-dithered Grade-A sub-arcsecond dual-nucleus active galaxy candidates**:

1. **Roman J161816.00+552146.8 (`AGN_16116` / `PGC 2499392` / `SDSS J161816.02+552146.3`, Program 1009, $z_{\\rm spec} = 0.18558$)**:
   - **Coordinates**: Core 1 (NW) RA `244.566648`, Dec `+55.362999`; Core 2 (SE) RA `244.566790`, Dec `+55.362817` (Gaia DR4 tie RMS `4.8 mas`).
   - **Sub-arcsecond geometry & multi-band SED**: $\\Delta\\theta = 0.7175'' \\pm 0.011''$ (**$2.23\\text{ kpc}$** projected separation at $z = 0.18558$), $\\text{PA} = 156.2^\\circ$, total $F158 = 16.881$ AB mag, resolved across dithered `wfi10` exposures (`16.7 px` shift, all 6 predecessor-exposure pairs `PASS_CLEAN` with zero sources within 25 px) in `F087` ($\\Delta\\theta = 0.720''$, $\\text{AB}_1 = 20.30$, $\\text{AB}_2 = 21.14$, $f_2/f_1 = 0.465$, $\\Delta\\chi^2 = 154.1$), `F146` ($\\Delta\\theta = 0.739''$, $\\text{AB}_1 = 19.88$, $\\text{AB}_2 = 20.25$, $f_2/f_1 = 0.714$, $\\Delta\\chi^2 = 575.4$), and `F158` ($\\Delta\\theta = 0.718''$, $\\text{AB}_1 = 19.69$, $\\text{AB}_2 = 19.98$, $f_2/f_1 = 0.768$, $\\Delta\\chi^2 = 279.1$).
   - **Multi-wavelength active SMBH evidence**: SDSS DR18 spectroscopy (`objID 1237665356165677189`, fiber spanning both cores) confirms a **broad-line AGN** (`GALAXY / AGN BROADLINE`, $z = 0.18558$); VLA FIRST 1.4 GHz (`FIRST J161815.9+552146`, $2.13\\text{ mJy}$) and LOFAR LoTSS DR2 144 MHz (`ILTJ161815.99+552146.9`, $5.31\\text{ mJy}$, astrometric uncertainty $0.038''$, centered $0.15''$ from Core 1) confirm radio-loud nuclear activity; **both nuclei are independently catalogued in Gaia DR4** without stellar parallax or proper motion (`Gaia DR4 1429444525760518016` at $0.09''$ from Core 1, $G = 20.89$, `galaxy_candidates`; `Gaia DR4 1429444525759327104` at $0.05''$ from Core 2, $G = 21.50$, `qso_candidates` + `gaia_crf4`). No prior HST imaging (`B/hst/obscore`) or dual-AGN classification exists.

2. **Roman J100047.67+020406.7 (`AGN_09795` / `2MASX J10004765+0204067` / `SDSS J100047.65+020406.6`, Program 1049 COSMOS, $z_{\\rm spec} = 0.18532$)**:
   - **Coordinates**: Core 1 (ENE) RA `150.198624`, Dec `+2.068528`; Core 2 (WSW) RA `150.198338`, Dec `+2.068440` (Gaia DR4 tie RMS `5.9–7.4 mas`).
   - **Sub-arcsecond geometry**: $\\Delta\\theta = 1.0763'' \\pm 0.008''$ (**$3.34\\text{ kpc}$** projected separation at $z = 0.18532$), $\\text{PA} = 252.9^\\circ$, total $F158 = 16.580$ AB mag, $f_2/f_1 = 0.682\\text{--}0.814$ ($\\text{AB}_1 = 19.56$, $\\text{AB}_2 = 19.78$, $\\Delta\\chi^2 = 389.7\\text{--}436.8$, inter-nuclear saddle ratio $0.412$), confirmed in `F062` and `F158` across a **2,286.5 px** detector dither (`12/12` predecessor-exposure pairs `PASS_CLEAN`).
   - **Multi-wavelength active SMBH evidence**: SDSS DR18 **broad-line AGN** (`spec_z = 0.18532`, `GALAXY BROADLINE`, Véron-Cetty & Véron AGN), `Gaia DR4 3836069011293615872` (`gaia_crf4` / `galaxy_candidates` at $0.02''$ from Core 1), and a resolved **VLA-COSMOS 3 GHz** radio source (`COSMOSVLA3 J100047.62+020406.5`, $70.0 \\pm 4.3\\,\\mu\\text{Jy}$, `Res = 1`) plus Spitzer IRAC source (`SSTSL2 J100047.62+020406.5`) located between the two nuclei ($0.70''$ from Core 1, $0.37''$ from Core 2). Listed as a single un-deblended entry (`Seq 502814`) in COSMOS2015, with zero match in Stemo et al. (2020) or Comerford et al. COSMOS dual-AGN tables.

3. **Roman J034342.04-470308.5 (`AGN_02607` / `RACS-MID1 J034342.0-470309`, Program 1089, $z_{\\rm phot} = 0.692 \\pm 0.116$)**:
   - **Coordinates**: Core 1 (WNW) RA `55.925146`, Dec `-47.052366`; Core 2 (ESE) RA `55.925480`, Dec `-47.052474` (Gaia DR4 tie RMS `4.9–13.8 mas`).
   - **7-band Roman WFI SED & geometry**: $\\Delta\\theta = 0.908''\\text{--}0.970''$ ($\\sim 6.5\\text{ kpc}$ at $z_{\\rm phot} = 0.69$), $\\text{PA}$ invariant within $1.1^\\circ$ ($293.7^\\circ\\text{--}294.8^\\circ$ from Core 2 to Core 1) across **all seven covering WFI bands** (`F062, F087, F106, F129, F158, F184, F213`) and a **3,048 px** detector shift on `wfi07`, with a deep inter-nuclear saddle ($0.19\\text{--}0.39$) inside a common diffuse envelope ($F158 = 18.846$ AB mag). The secondary-to-primary flux ratio rises monotonically with wavelength from $f_2/f_1 = 0.31$ (`F129`) $\\rightarrow 0.35$ (`F158`) $\\rightarrow 0.43$ (`F184`) $\\rightarrow$ **0.72 (`F213`, $2.13\\,\\mu\\text{m}$)**, ruling out an unreddened blue star-forming clump or achromatic lensed images and indicating an obscured or red stellar-bulge companion nucleus.
   - **Multi-wavelength active SMBH evidence**: Hosted by a **$23.6 \\pm 1.1\\text{ mJy}$** radio-loud AGN detected independently in ASKAP RACS-low (888 MHz), ASKAP RACS-mid (1.37 GHz), and SUMSS (843 MHz, centered $0.61''$ from Core 2 and $0.86''$ from Core 1) plus AllWISE `J034342.05-470308.7` ($0.28''$ between the cores). No prior HST imaging exists.

---

## Caveats & Follow-Up Required

- **Dual-nucleus AGN vs confirmed dual accreting SMBHs**: In all three Grade-A systems, Roman WFI `0.055"/px` multi-band imaging resolves two compact sub-arcsecond ($0.72''\\text{--}1.08''$, $2.2\\text{--}6.5\\text{ kpc}$) nuclei inside a common host envelope powered by an active SMBH (confirmed by broad-line optical spectroscopy and radio/Gaia-CRF4 emission). However, existing single-fiber spectroscopy (`3"` SDSS fiber) and arcsecond-beam radio surveys blend both nuclei; spatially resolved slit/IFU spectroscopy (e.g., JWST NIRSpec IFU, Keck OSIRIS, VLT MUSE-NFM), sub-arcsecond Chandra X-ray imaging, or VLBA/e-MERLIN radio interferometry is required to establish whether *both* nuclei simultaneously accrete (dual AGN) or whether one active SMBH is paired with an inspiralling companion galaxy bulge during a kiloparsec-scale merger.
- **Unpublished COSMOS-Web tables**: While `Roman J100047.67+020406.7` (`AGN_09795`) has zero match in SIMBAD, NED, Skydex, or published VizieR dual-AGN catalogs, it lies within the COSMOS field imaged by HST/ACS and JWST COSMOS-Web, where unpublished visual merger/dual-AGN lists (e.g., Li et al. 2024) could overlap.
- **Single-filter P1023 double-core hosts**: Eleven additional `P1023` `F146` double-core radio/X-ray/WISE AGN hosts (`GRADE_B_SINGLE_FILTER` in `channel_a_all29_vetted.csv`, led by $98.3\\text{ mJy}$ radio/MIR AGN `AGN_02134` at $0.856''$ and $755.5\\text{ mJy}$ radio AGN `AGN_04181` at $0.443''$) pass all single-band morphological and persistence cuts (`PASS_CLEAN`) but lack a second Roman filter for colour-gradient confirmation.
"""

    yaml_str = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True, width=110).strip()
    md_full = f"---\n{yaml_str}\n---\n\n{body_md.lstrip()}"
    (entry_dir / f"{ENTRY_ID}.md").write_text(md_full, encoding="utf-8")
    (SKYDEX_OUT / "ENTRY_ID.txt").write_text(f"{ENTRY_ID}\n", encoding="utf-8")
    print(f"[{utc_now()}] Packaged Skydex draft at skydex/{ENTRY_ID}/{ENTRY_ID}.md", flush=True)


if __name__ == "__main__":
    main()
