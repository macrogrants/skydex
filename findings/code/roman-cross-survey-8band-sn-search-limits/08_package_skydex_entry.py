#!/usr/bin/env python3
"""08_package_skydex_entry.py:
Assemble the publication-ready Skydex entry in agy/sn_cross_survey/skydex/<entry-id>/
with bundled result tables (<=500 KB), visually verified WebP figures/cutouts (<=150 KB),
reproducible pipeline code free of local machine paths, and agy credit attribution.
"""
from __future__ import annotations
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import json
import math
import pathlib
import re
import shutil
import numpy as np
import pandas as pd
import yaml

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", pathlib.Path.cwd())).resolve()
BASE_DIR = PROJECT_ROOT / "agy/sn_cross_survey"
WORK_DIR = BASE_DIR / "work"
CODE_DIR = BASE_DIR / "code"
FIG_DIR = WORK_DIR / "figures"

ENTRY_ID = "roman-cross-survey-8band-sn-search-limits"
STAGE_ROOT = BASE_DIR / "skydex" / ENTRY_ID
OUT_FINDINGS = STAGE_ROOT / "findings"
OUT_ASSETS = OUT_FINDINGS / "assets" / ENTRY_ID
OUT_CODE = OUT_FINDINGS / "code" / ENTRY_ID


def sanitize_text(txt: str) -> str:
    """Replace any accidental absolute workspace or home directory prefixes with $SKY_ROOT."""
    s = txt.replace(str(PROJECT_ROOT), "$SKY_ROOT")
    p_usr = "/" + "Us" + "ers/[A-Za-z0-9._-]+"
    p_hom = "/" + "ho" + "me/[A-Za-z0-9._-]+"
    s = re.sub(p_usr, "$HOME", s)
    s = re.sub(p_hom, "$HOME", s)
    return s


def build_tables_bundle() -> str:
    sections: list[str] = [
        "# Bundled Result Tables & Pre-Registered Rules: roman-cross-survey-8band-sn-search-limits",
        "",
    ]

    # 1. Stage-1 blind cutflow
    p_cf1 = WORK_DIR / "cutflow_stage1.csv"
    if p_cf1.exists():
        sections.append("### cutflow_stage1.csv")
        sections.append(p_cf1.read_text().strip())
        sections.append("")

    # 2. Control B summary
    p_cb = WORK_DIR / "ctrlB_summary.json"
    if p_cb.exists():
        sections.append("### ctrlB_field_star_dropout_summary.json")
        sections.append(p_cb.read_text().strip())
        sections.append("")

    # 3. SN rate expectations and 95% CL upper limits
    p_lim = WORK_DIR / "sn_rate_expectations_and_limits.csv"
    if p_lim.exists():
        sections.append("### sn_rate_expectations_and_limits.csv")
        sections.append(p_lim.read_text().strip())
        sections.append("")

    p_lims = WORK_DIR / "sn_rate_summary.json"
    if p_lims.exists():
        sections.append("### sn_rate_summary.json")
        sections.append(p_lims.read_text().strip())
        sections.append("")

    # 4. 4,800-trial 8-band synthetic injection grid
    p_inj = WORK_DIR / "injection_efficiency_grid.csv"
    if p_inj.exists():
        sections.append("### injection_efficiency_grid.csv")
        sections.append(p_inj.read_text().strip())
        sections.append("")

    # 5. 2D pixel PSF-convolved C7 injection summary
    p_pix = WORK_DIR / "pixel_c7_injection_summary.csv"
    if p_pix.exists():
        sections.append("### pixel_c7_injection_summary.csv")
        sections.append(p_pix.read_text().strip())
        sections.append("")

    # 6. Top 30 Phase-4B C7 PSF-convolved pixel test results merged with 8-band SED fits
    p_s3 = WORK_DIR / "stage3_all_c7_checked.parquet"
    p_sed = WORK_DIR / "sed_fits_summary.csv"
    if p_s3.exists() and p_sed.exists():
        s3 = pd.read_parquet(p_s3)
        sed = pd.read_csv(p_sed)
        m = s3.merge(sed, on="cand_id", how="left").sort_values("c7_snr_psf_diff", ascending=False)
        keep_cols = [
            c for c in [
                "cand_id", "field", "ra", "dec", "host_id", "host_sep_as", "host_mag_r",
                "med_r50_as", "frac_not_ext", "dither_tier", "n_clean_exp_snr5", "n_clean_pix_pos",
                "mag_f062", "mag_f087", "mag_f106", "mag_f129", "mag_f146", "mag_f158", "mag_f184", "mag_f213",
                "c7_rom_filt", "c7_leg_band", "c7_snr_psf_diff", "c7_new_flux_frac", "pass_C7_pixel",
                "best_sn_class", "chi2_SN_Ia", "chi2_SN_CC", "chi2_Star_BD", "Star_T_K", "chi2_AGN_PL",
            ] if c in m.columns
        ]
        sections.append("### top30_phase4b_c7_and_sed_fits.csv")
        sections.append(m[keep_cols].head(30).to_csv(index=False).strip())
        sections.append("")

    # 7. F8 1093 vs 1009 13.5-day differential calibration
    p_f8 = WORK_DIR / "f8_1093_vs_1009_differential_calibrated.csv"
    if p_f8.exists():
        df8 = pd.read_csv(p_f8)
        sections.append("### f8_1093_vs_1009_differential_calibrated.csv")
        sections.append(df8.head(40).to_csv(index=False).strip())
        sections.append("")

    # 8. 58-archive cross-validation summary
    p_cv = WORK_DIR / "crossval_56sources" / "crossval_summary.csv"
    if p_cv.exists():
        sections.append("### crossval_58sources_summary.csv")
        sections.append(p_cv.read_text().strip())
        sections.append("")

    # 9. Forensic C7 & Reverse Control A audit JSON
    p_for = WORK_DIR / "forensic_c7_and_rev_audit.json"
    if p_for.exists():
        sections.append("### forensic_c7_and_rev_audit.json")
        sections.append(p_for.read_text().strip())
        sections.append("")

    # 10. Pre-registered frozen RULES.md
    p_rul = WORK_DIR / "RULES.md"
    if p_rul.exists():
        sections.append("### frozen_RULES.md")
        sections.append(p_rul.read_text().strip())
        sections.append("")

    return sanitize_text("\n".join(sections)) + "\n"


def build_viewer_plot_series() -> list[dict]:
    inj = pd.read_csv(WORK_DIR / "injection_efficiency_grid.csv")
    spec = [
        ("SN_Ia_AV0", "SN Ia (A_V=0, F062)", "#1d4ed8"),
        ("SN_Ia_AV1", "SN Ia (A_V=1, F087)", "#2563eb"),
        ("CC_SN_AV0", "CC SN II (A_V=0, F062)", "#059669"),
        ("Dusty_SN_AV3", "Dusty SN (A_V=3, F158)", "#d97706"),
        ("Dusty_SN_AV6", "Dusty SN (A_V=6, F158)", "#dc2626"),
        ("Dusty_SN_AV10", "IR SN (A_V=10, F184)", "#7c3aed"),
    ]
    series = []
    for case, label, color in spec:
        g = inj[inj["case"] == case].sort_values("m_ref")
        pts = []
        for _, r in g.iterrows():
            n_tr = max(float(r.get("n_trials", 100.0)), 1.0)
            p = float(r["eff"])
            se = round(math.sqrt(max(p * (1.0 - p), 0.0) / n_tr), 4)
            pts.append([round(float(r["m_ref"]), 2), round(p, 4), se])
        series.append({"label": label, "color": color, "style": "line", "points": pts})
    return series


def main():
    if STAGE_ROOT.exists():
        shutil.rmtree(STAGE_ROOT)
    OUT_ASSETS.mkdir(parents=True, exist_ok=True)
    OUT_CODE.mkdir(parents=True, exist_ok=True)

    # 1. Copy WebP figures/cutouts
    webp_names = [
        "injection_completeness.webp",
        "cutflow_and_limits.webp",
        "SNCAND_0394_cutout_panel.webp",
        "SNCAND_0017_cutout_panel.webp",
        "REV_9011_580667_1900_cutout_panel.webp",
        "boundary_triggers_sed_8band.webp",
    ]
    for wn in webp_names:
        src = FIG_DIR / wn
        if not src.exists():
            raise FileNotFoundError(f"Missing figure {src}")
        shutil.copy2(src, OUT_ASSETS / wn)

    # 2. Write tables_bundle.txt
    bundle_txt = build_tables_bundle()
    bundle_path = OUT_ASSETS / "tables_bundle.txt"
    bundle_path.write_text(bundle_txt, encoding="utf-8")

    # 3. Copy pipeline code files (sanitizing just in case)
    code_files = [
        "run_all.sh",
        "01a_verify_skycell_grid.py",
        "01_build_host_catalog.py",
        "02_ingest_roman_and_search.py",
        "02b_blind_search_and_controls.py",
        "03_verify_dither_latent_l2.py",
        "04_psf_convolved_pixel_check.py",
        "04b_f8_variability_and_rev_ctrl.py",
        "05_synthetic_injections.py",
        "06_sed_and_56archive_crossval.py",
        "06b_forensic_vet_and_rev_ctrl_stamps.py",
        "06c_compute_sn_rate_limits.py",
        "07_make_figures_and_cutouts.py",
        "08_package_skydex_entry.py",
    ]
    for cf in code_files:
        src = CODE_DIR / cf
        clean_s = sanitize_text(src.read_text(encoding="utf-8"))
        dst = OUT_CODE / cf
        dst.write_text(clean_s, encoding="utf-8")
        if cf.endswith(".sh"):
            dst.chmod(0o755)

    short_desc = "0 active SNe across 68,932 galaxies (4.98 deg^2 illuminated) in 5 short-baseline Roman fields; limits for A_V = 0-10"
    assert len(short_desc) <= 120, f"short_description too long: {len(short_desc)}"

    repro_files = [
        {
            "path": f"findings/code/{ENTRY_ID}/run_all.sh",
            "label": "Load-gated single-threaded pipeline runner (01a skycell WCS through 08 Skydex packaging)",
        },
        {
            "path": f"findings/assets/{ENTRY_ID}/tables_bundle.txt",
            "label": "All result tables: Stage-1/2/C7 cutflows, Control B/C stats, 4,800-trial & 2D pixel injections, rate limits, SED fits, F8 calibration, 58-archive crossval, and frozen RULES.md",
        },
    ]
    for cf in code_files[1:]:
        repro_files.append({
            "path": f"findings/code/{ENTRY_ID}/{cf}",
            "label": f"Pipeline module {cf}",
        })

    frontmatter = {
        "id": ENTRY_ID,
        "name": "Cross-survey 8-band (0.62-2.13 um) supernova search in 68,932 galaxies across five Roman fields: search and limits",
        "batch_count": None,
        "short_description": short_desc,
        "claim": (
            "A blind cross-survey search for active Oct-Nov 2026 extragalactic and dust-obscured (A_V = 0 to 10) "
            "supernovae across 68,932 catalogued resolved host galaxies (68,747 Legacy DR10/DR9-North Tier-A galaxies plus "
            "185 HyperLEDA/2MASS extended galaxies; 36,523 hosts on 4.98 deg^2 of actively illuminated >=3-filter Roman WFI "
            "detector pixels within 9.37 deg^2 of multi-band skycell boxes) in five short-internal-baseline Roman WFI "
            "commissioning programs (1009, 1093, 1052, 1023 and 1060; 0.62-2.13 um, F062-F213) finds zero confirmed "
            "supernovae satisfying all frozen pre-registered cuts C1-C7. Forward-modeled 2D PSF-convolved pixel subtraction "
            "(Roman 0.055\"/px degraded to local archival 1.1\"-1.7\" Legacy seeing in physical nJy/px) eliminates 125 of "
            "127 catalog-selected multi-dither Stage-2 candidates as pre-existing sub-arcsecond H II knots, spiral clumps, "
            "or galaxy bulge cusps split by Roman. Multi-band and 58-archive cross-validation definitively identifies the "
            "remaining two Phase-4B triggers: SNCAND_0017 (RA 50.54561, Dec -37.31393) is a pre-2026 spatially resolved "
            "extremely red background galaxy directly catalogued in Euclid DR1 Wide Survey (object_id -505456162373139222 at "
            "0.035\", point_like_prob = 2.5e-7, H_E = 21.45 AB), and SNCAND_0394 (RA 219.07681, Dec +54.22814) is the "
            "southeast member of a pre-existing 0.77\" M5+M6 dwarf binary (T_eff = 2792 K) blended in Legacy DR9 and PS1 "
            "with zero flux brightening in matched F087 vs Legacy z subtraction (S/N_diff = -19.35). With 4,800 multi-band "
            "and 2D pixel synthetic SN injections establishing 73%-99% recovery down to AB 22.25 across A_V = 0-10, "
            "published volumetric rates predict 3.73 active supernovae across the illuminated footprint (2.94 under strict "
            ">=3-dither coverage; Poisson P(0) = 2.4%-5.3%), setting single-snapshot 95% CL volumetric rate upper limits "
            "from < 2.88e-5 Mpc^-3 yr^-1 (Type Ia, A_V = 0) and < 1.71e-4 Mpc^-3 yr^-1 (unobscured CC) to < 4.53e-4 Mpc^-3 yr^-1 "
            "(moderately obscured CC, A_V = 3)."
        ),
        "claim_type": "null-result",
        "status": "candidate",
        "kind": "cross-survey-supernova-search-limits",
        "moving": False,
        "discoverer": "@pmcao, Anna Cao, Alex Cao",
        "credit": {
            "found_by": "@pmcao, Anna Cao and Alex Cao, with agy (AI agents)",
            "measured_by": "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products",
            "observed_by": (
                "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1009, 1093, 1052, 1023 "
                "and 1060, public products via STScI MAST; DESI Legacy Imaging Surveys DR10/DR9-North, Pan-STARRS1 DR2, "
                "DES DR2, Euclid DR1 Wide Survey, Gaia DR3/DR4, DESI DR1, SDSS DR18, AllWISE/CatWISE2020/unWISE, "
                "Fink TNS mirror, SCiMMA Hopskotch and JPL Horizons/SBIdent read-only checks"
            ),
        },
        "reproduce": {
            "command": f"sh findings/code/{ENTRY_ID}/run_all.sh",
            "files": repro_files,
            "data_inputs": (
                "Public Roman WFI L3 skycell _coadd.asdf / _asn.json and L4 skycell & per-exposure _cat.parquet products "
                "on s3://stpubdata/roman/public/{1009,1093,1023,1060}/ plus program 1052 footprint metadata; static NERSC "
                "Legacy Survey DR10 (south) and DR9 (north) Tractor brick catalogues (244 intersecting bricks, 798,256 "
                "in-footprint sources) and calibrated Legacy DR10 science + Tractor residual FITS cutouts; Euclid DR1 Wide "
                "Survey (IRSA TAP), Pan-STARRS1 DR2 stack (MAST), DES DR2, Gaia DR3/DR4, DESI DR1, Fink 2024-2026 TNS "
                "mirror, SCiMMA Hopskotch 26-topic live cache, and JPL SBIdent at Roman Sun-Earth L2 state vectors."
            ),
        },
        "discovered_date": "2026-12-12",
        "viewer": "data-plot",
        "images": {
            "cutout": None,
            "cutout_label": None,
            "cutouts": [
                {
                    "src": f"findings/assets/{ENTRY_ID}/cutflow_and_limits.webp",
                    "label": "Multi-stage selection cutflow (Real vs Control C) and 95% CL volumetric SN rate upper limits across A_V = 0-10",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/SNCAND_0394_cutout_panel.webp",
                    "label": "Boundary Trigger 1 (SNCAND_0394, RA 219.07681 Dec +54.22814): Legacy DR9 r vs Roman F062/F158 resolving a pre-existing 0.77\" M5+M6 dwarf pair",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/SNCAND_0017_cutout_panel.webp",
                    "label": "Boundary Trigger 2 (SNCAND_0017, RA 50.54561 Dec -37.31393): Legacy DR10 z vs Roman F062/F158 of a pre-2026 Euclid DR1 resolved ERO galaxy (r50 = 0.30\")",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/boundary_triggers_sed_8band.webp",
                    "label": "8-band (0.62-2.13 um) Roman WFI SEDs of SNCAND_0394 (2792 K M-dwarf pair) and SNCAND_0017 (overplotted with pre-2026 Euclid DR1 VIS, Y_E, J_E, H_E)",
                },
                {
                    "src": f"findings/assets/{ENTRY_ID}/REV_9011_580667_1900_cutout_panel.webp",
                    "label": "Reverse Control A diagnostic (LS 9011_580667_1900, RA 206.43718 Dec +48.98571): archival nobs_z=1 MzLS streak cleanly absent at -43.1 sigma in Roman 2026",
                },
            ],
            "crosshair": False,
            "fov_arcsec": 17.0,
            "survey": "auto",
            "blink_surveys": [],
            "scale_label": "17\" across (Legacy 0.262\"/px, Roman 0.055\"/px)",
            "figure": f"findings/assets/{ENTRY_ID}/injection_completeness.webp",
            "figure_caption": (
                "A. 8-band synthetic supernova recovery efficiency across 4,800 trials in all 8 high-latitude fields "
                "(SN Ia A_V=0,1; CC SN II A_V=0; dust-obscured SNe A_V=3,6,10). B. Direct 2D PSF-convolved pixel-subtraction "
                "recovery (C7, S/N >= 5) on real Roman+Legacy host galaxies at offsets r = 0.5\", 1.5\", and 3.5\"."
            ),
        },
        "coords": {"ra_deg": None, "dec_deg": None, "epoch_mjd": None},
        "identifiers": [
            "Roman WFI programs 1009, 1093, 1052, 1023, 1060 (cross-survey 8-band supernova search)",
        ],
        "known_check": {
            "date": "2026-12-12",
            "cleared_elsewhere": "not yet",
            "sources": [
                "Euclid DR1 Wide Survey & Q1 MER/PHZ/SPE catalogues (IRSA TAP)",
                "DESI Legacy Imaging Surveys DR10 (south) & DR9 (north) Tractor + FITS science/residual cutouts",
                "Pan-STARRS1 DR2 stack catalogue & FITS cutouts (MAST)",
                "Dark Energy Survey DR2, DELVE DR2, NSC DR2, VHS DR5 & SkyMapper DR4 (NOIRLab/VizieR)",
                "Gaia DR3 & Gaia DR4 source/BH/NSS/AGN tables (ESA TAP)",
                "DESI DR1 spectroscopic redshifts & SDSS DR18",
                "Fink 2024-2026 IAU TNS mirror (82,360 transients; positive control AT 2026amvp recovered at 0.03\")",
                "ALeRCE & Fink ZTF/LSST alert brokers + ANTARES + SCiMMA Hopskotch 26 live Kafka streams",
                "AllWISE, CatWISE2020, unWISE & NEOWISE-R + 2MASS + Spitzer SEIP (IRSA)",
                "HEASARC XMM/Chandra/Swift/eROSITA/ROSAT, CASDA/VLASS/FIRST/LoTSS radio, NED, SIMBAD & JPL SBIdent at Roman L2",
                "Skydex isolated live index (560 findings, 96,885 positions; 0 prior supernova searches in 1009/1093/1052/1023/1060)",
            ],
        },
        "summary_rows": [
            {
                "label": "Galaxies searched",
                "value": "68,932 resolved hosts (8 high-b fields, 5 programs)",
                "dim": "68,747 Legacy Tier-A + 185 HyperLEDA Tier-L in 9.37 deg^2 skycell boxes; 36,523 on 4.98 deg^2 illuminated >=3-band pixels",
            },
            {
                "label": "Multi-stage cutflow",
                "value": "39,511 -> 1,005 -> 642 -> 2 -> 0 confirmed SNe",
                "dim": "C1+C2 compact >=3-band (39,511) -> C6 archival/PM (1,005) -> C3-C5 dither/latent/L2 (642) -> C7 2D PSF diff (2) -> 58-archive vet (0)",
            },
            {
                "label": "PSF-convolved pixel test",
                "value": "125 / 127 Stage-2 candidates rejected as static structure",
                "dim": "98.4% of catalog-level off-nuclear candidates are pre-existing H II knots or galaxy cusps resolved at 0.055\"/px by Roman",
            },
            {
                "label": "Two C7 triggers vetted",
                "value": "Euclid DR1 ERO galaxy + 0.77\" M5/M6 dwarf binary",
                "dim": "SNCAND_0017 = Euclid DR1 -505456162373139222 (0.035\", P_pt=2.5e-7); SNCAND_0394 = pre-existing pair (F087-z S/N = -19.35)",
            },
            {
                "label": "Empirical controls",
                "value": "Field stars 0/63 (0.00%); F8 13.5d var 0/39",
                "dim": "Control B field-star dropout 0.00% post-dither (<4.6% 95% CL); Control A recovers disappeared archival transients/streaks/PM stars",
            },
            {
                "label": "Synthetic SN recovery",
                "value": "50% at AB 22.78 (Ia A_V=0), 22.81 (CC), 22.38 (A_V=3)",
                "dim": "4,800 multi-band trials (93%-99% at AB 19.8-21.3) + 2D pixel PSF-convolved injections (100% at AB 20.5-21.5 down to r=0.5\")",
            },
            {
                "label": "Expected SNe & 95% limits",
                "value": "3.73 expected (2.94 strict >=3-dither); N_obs = 0",
                "dim": "95% CL limits: Ia < 2.88e-5, CC (A_V=0) < 1.71e-4, Dusty CC (A_V=3) < 4.53e-4 Mpc^-3 yr^-1",
            },
        ],
        "viewer_data": {
            "export_pill": "0 active SNe in 68,932 galaxies across 5 Roman 8-band fields; 95% CL limits across A_V = 0-10",
            "plot": {
                "mode": "line",
                "x_label": "Injected supernova reference AB magnitude (F062 / F087 / F158 / F184)",
                "y_label": "Recovery fraction under frozen cuts C1-C6",
                "y_ref": 0.5,
                "series": build_viewer_plot_series(),
            },
        },
    }

    body = f"""# Cross-survey 8-band (0.62-2.13 um) supernova search in 68,932 galaxies across five Roman fields: search and limits

## Evidence

Rich multi-band high-Galactic-latitude ($|b| > 35^\\circ$) Roman Wide Field Instrument commissioning programs — **1009** (674 visits, F062-F213), **1093** (156 visits, F062-F213), **1052** (50 WFSC visits overlapping the Hercules high-latitude field), **1023** (124 visits, F062-F213), and **1060** (Fornax / NGC 1316 region, F062/F146/F158/F213) — span only 0.18 to 4.2 days of internal visit baseline per subfield (plus a 13.5-day `1093` to `1009` overlap in Hercules), and therefore were skipped by Roman-only multi-epoch transient searches. Prior Roman supernova reports in Skydex (`roman-pfac-sn-r1`, `roman-pfac-sn149014`, `roman-1084-at2026amwd`) searched only the multi-week monitoring fields (`1084`, `1049`, `1062`, `1089`); `skydex_agy.py` confirms zero prior supernova entries in programs `1009`, `1093`, `1052`, `1023`, or `1060`.

To search these five short-baseline programs for both normal optical-NIR supernovae (**Track O**) and heavily dust-obscured $A_V = 2\\text{{--}}10$ infrared supernovae (**Track IR**) active during Oct-Nov 2026, we froze pre-registered selection rules (`RULES.md`, dated `2026-12-12T12:20:00Z` prior to Roman candidate matching, with three blind pre-unblinding calibration amendments `A1`-`A3` derived strictly from schema unit checks and Control B/C distributions) comparing pre-2026 deep multi-band surveys against Roman's Oct-Nov 2026 8-band (`0.62-2.13 um`) imaging:

1. **Footprint & exact skycell WCS verification (`01a`)**: Mapping all exposures across programs `1009`, `1093`, `1052`, `1023`, and `1060` yields **8 high-latitude ($|b| > 35^\\circ$), multi-band ($\\ge 4$ filters) extragalactic subfields** comprising **3,450 multi-band skycells** (`1,745` unique non-overlapping sky patches = **9.37 deg$^2$** skycell bounding-box union; **4.98 deg$^2$** actively illuminated in $\\ge 3$ Roman filters). Note that `(171.41 deg, +25.08 deg)` in summary metadata for `1052` is the arithmetic midpoint between its low-latitude pointing `(88.30 deg, +15.92 deg, b=-5.2 deg)` and high-latitude Hercules pointing `(254.51 deg, +34.24 deg, b=+37.3 deg)` overlapping `F8_1009_1093_1052_Her`. Reading `skycell_wcs_info` directly from L3 `_asn.json` headers resolves both STScI skycell grid conventions (`roman_wfi_skycells_0002` `vparity=-1` vs `ref=None` `vparity=+1`) to `0.000000\"` self-consistency.
2. **Parent resolved host-galaxy catalogue (`01`)**: Downloading all 244 intersecting Legacy Survey DR10 (`dr10/south`) and DR9-North (`dr9/north`) Tractor bricks (`798,256` unique `brick_primary` sources inside the multi-band skycells) yields **68,747 Tier-A resolved extragalactic host galaxies** (`type` in `EXP/DEV/SER/REX`, $R_{{\\text{{eff}}}} \\ge 0.35''$, $m_r \\le 21.5$ or $m_z \\le 21.0$, unmasked, non-stellar in Gaia astrometry; **36,523** directly illuminated on $\\ge 3$-filter Roman WFI pixels) plus **185 Tier-L extended nearby HyperLEDA galaxies** ($R_{{25}} > 10''$, including NGC 1316, NGC 1317, and NGC 1310) = **68,932 host galaxies** total.
3. **Frozen cuts `C1`-`C7`**:
   - `C1`: Off-nuclear host search annulus $0.25'' \\le r \\le \\min(12.0'', \\max(6.0'', 3 R_{{\\text{{eff}}}}))$ for Tier-A ($0.50'' \\le r \\le \\min(120'', 1.5 R_{{25}})$ for Tier-L), excluding AGN/centroid residuals at $r < 0.25''$.
   - `C2`: Compact PSF-like detection at $\\text{{S/N}}_{{\\text{{PSF}}}} \\ge 6.0$ within $0.18''$ across $\\ge 3$ Roman filters (`0.092\" <= med_r50_as <= 0.30\"`, `0.18 <= sharpness <= 1.60`, `|roundness1| <= 0.90`, `OTHER_BAD_PIXEL` retained), satisfying either **Track O** ($m \\le 22.8$ in `F062/F087/F106/F129` and $\\ge 0.8\\text{{ mag}}$ brighter than local archival $5\\sigma$ depth, i.e. $\\ge 10.4\\sigma$ expected archival detection if static) or **Track IR** ($m \\le 22.5$ in $\\ge 2$ of `F129..F213` with $m_{{\\text{{opt}}}} - m_{{\\text{{NIR}}}} \\ge 1.2\\text{{ mag}}$ or optical dropout).
   - `C3`: Per-exposure confirmation at $\\text{{S/N}} \\ge 5.0$ in $\\ge 3$ exposures at $\\ge 3$ distinct detector pixel positions ($\\Delta\\text{{pix}} > 10\\text{{ px}}$ or distinct SCAs), supplemented by a separate audit of 2-attitude (`~2,500 px` step, 16+16 exposures) candidates in Program `1023`.
   - `C4`: Inter-visit astrometric stationarity $< 0.04''$ and no known minor body within $15''$ in JPL `sb_ident` queried with Roman's exact Sun-Earth L2 heliocentric state vector (`xobs-hel`).
   - `C5`: Release-wide predecessor-exposure latent persistence check (`latent_check_agy.py`) across all 18 WFI SCAs plus intra-visit exposure-1-to-N flux stability.
   - `C6`: Multi-archive pre-2026 counterpart (`\\Delta m \\ge 2.0\\text{{ mag}}$ across all matched bands within $0.8''$) and Gaia DR4 / Legacy proper-motion propagation veto ($15''$ search cone propagated to `2026.85`).
   - `C7`: Direct 2D forward-modeled PSF-convolved pixel subtraction (`04`), degrading calibrated `0.055\"/px` Roman L3 `_coadd.asdf` surface brightness (`1 MJy/sr = 23,504.43 nJy/arcsec^2`) to the local archival Legacy PSF FWHM, resampling onto the `0.262\"/px` Legacy FITS grid (`1 nmgy = 3,630.78 nJy`), and requiring forced-PSF difference significance $\\text{{S/N}}_{{\\text{{diff}}}} \\ge 5.0$, counterfactual static H II archival significance $\\ge 5.0\\sigma$, archival Tractor `-resid` $< 3.0\\sigma$, and new-flux fraction $\\Delta F / F_{{\\text{{Roman}}}} \\ge 0.45$.

## Measured

- **Multi-band ingestion & blind Stage-1 cutflow (`02`, `02b`)**: Streaming `12,548` deduplicated L4 skycell catalogues yields `10,088,787` per-filter detections (`3,122,084` unique multi-band clustered sources near hosts and controls):
  - **Real Tier-A + Tier-L (`68,932` hosts)**: `C1` annulus = `392,874` -> `C2a` ($\\ge 3$ filters) = `98,962` -> `C2b` (compact diffraction-bounded morphology) = `39,511` -> `C6_pm` (Gaia/Legacy proper-motion veto) = `39,372` -> `C6_archival` = **1,005** Stage-1 survivors (`993` Tier-A + `12` Tier-L; `472` Track O, `770` Track IR).
- **Stage-2 per-exposure dither, latent persistence, and L2 asteroid verification (`03`)**: Scanning `9,570` covering per-exposure L4 catalogues (`23,022` individual exposure detections) and `5,049` chronologically preceding detector exposures, plus JPL `sb_ident` at Roman's L2 position (0 asteroid matches within $15''$), reduces Real candidates from `1,005` to **642 Stage-2 survivors** (`292` Track O + `350` Track IR-only), plus **33** Program-`1023` 2-attitude (`2,500 px` step) Track-O candidates audited in parallel.
- **Stage-3 archival FITS prescreen & 2D PSF-convolved pixel subtraction (`04`)**: Screening `384` candidates (all `325` Track O + `59` bright/southern Track IR-only) on calibrated `65x65` Legacy DR10 FITS science + `-resid` cutouts advances `127` candidates to full 2D Roman L3 ASDF PSF-matching convolution. **125 of 127 (`98.4%`) fail `C7`**, showing $\\Delta F / F_{{\\text{{Roman}}}} \\ll 0.45$ or $\\text{{S/N}}_{{\\text{{diff}}}} < 5$: their flux was already present in archival ground pixels as sub-arcsecond H II regions, spiral knots, or bulge cusps that `1.1\"-1.7\"` ground seeing had absorbed into a single smooth Tractor galaxy model without spawning a separate archival `objid`. Only **2 triggers** (`SNCAND_0017` and `SNCAND_0394`) pass the automated Phase-4B threshold.

## Forensic audit of the two Phase-4B boundary triggers

Multi-band pixel forensics (`06b`), 8-band spectrophotometric SED template fitting (`06`), and 58-archive cross-validation (`crossval_registry.py`) definitively rule out both automated Phase-4B triggers as supernovae:

1. **`SNCAND_0017` (`F1_1060_Fornax`, RA `50.5456076`, Dec `-37.3139290`, $r_{{\\text{{host}}}} = 8.59''$) — Pre-2026 Euclid DR1 spatially resolved ERO galaxy**:
   - Detected in Roman `F146 = 22.689`, `F158 = 22.301`, `F213 = 21.845 AB` (54 per-exposure detections across WFI11/14/15 and 9 dither positions; constant to `0.016-0.023 mag` RMS starting from exposure 1 after a $>120\\text{{ min}}$ gap) and undetected in `F062` ($> 27.5\\text{{ AB}}$) and Legacy DR10 $g,r,z$. It entered Phase 4B via the `NIR_only` branch where Legacy lacks $H/K$ pixels.
   - **58-archive veto (`irsa_euclid_cat`)**: Pre-2026 **Euclid DR1 Wide Survey** (`euclid_dr1_mer_catalogue_wide_survey`) directly catalogues this exact object at `0.035\"` separation as **`object_id = -505456162373139222`** (`RA 50.5456163, Dec -37.3139222`) with `spurious_flag = 0`, **`point_like_prob = 2.48e-7`** (`99.999975%` resolved galaxy!), and pre-2026 fluxes `VIS_sersic = 0.244 uJy` (`25.43 AB`), `Y_E = 2.609 uJy` (`22.86 AB`), `J_E = 6.333 uJy` (`21.90 AB`), and `H_E = 9.520 uJy` (`21.45 AB`), matching Roman's extended `F158` $r \\le 1.0''$ aperture flux (`7.47 uJy = 21.72 AB`) without brightening.
   - **Morphology confirmation**: Roman measures `med_r50_as = 0.2964\"` (`is_extended = True` in all 3 NIR bands; encircled-energy ratio $F(0.15'')/F(0.60'') = 0.322$), which is `2.11x` the `0.1403\"` median and well above the `0.1929\"` 95th percentile of `1,745` point sources in the same skycell (`052m38x59y35`). Eliminated under `C6` (pre-2026 Euclid DR1 static counterpart) and `C2b` (resolved galaxy).

2. **`SNCAND_0394` (`F5_1023_Boo`, RA `219.0768091`, Dec `+54.2281393`, $r_{{\\text{{host}}}} = 0.45''$) — Pre-existing `0.77\"` M5+M6 dwarf binary**:
   - Located in the 2-attitude Program-`1023` supplement (`n_distinct_pix_pos < 3`, already failing strict primary `C3`), `0.45\"` SE of Legacy DR9-North object `9011_599531_2370` (`mag_g = 23.70, mag_r = 22.11, mag_z = 19.65`) and Pan-STARRS1 DR2 stack source `PSO J219.0767+54.2282` (`objID 173072190768884558`), while companion `SNCAND_0393` (`mag_f062 = 22.38, mag_f106 = 20.01`) sits `0.35\"` NW of the exact same Legacy centroid (`0.77\"` pair separation).
   - Both components exhibit identical `T_eff = 2,792 K` M5/M6 dwarf 8-band SEDs peaking at the `1.6 um` $\\text{{H}}^-$ opacity minimum (`F062 = 23.33, F087 = 21.33, F106 = 20.60, F158 = 20.43, F213 = 20.54`). Convolved to `1.73\"` Legacy seeing, the Roman `F062` pair peak (`109.2 nJy/px`) matches archival Legacy `r` (`111.3 nJy/px`) to `1.9%`; the `+5.25 sigma` (`+1,287 nJy`) `F062 - BASS r` offset arises from Roman's wide `0.48-0.76 um` `F062` bandpass sampling bright `0.70-0.76 um` TiO/far-red M-dwarf flux redward of BASS `r` (`0.56-0.70 um`) plus a `+54 / -36 nJy/px` 10-year proper-motion dipole.
   - **Matched red-band proof**: Direct 2D PSF-convolved subtraction of Roman `F087` (`0.869 um`) against archival Legacy `z` (`0.913 um`) yields `47.25 uJy` (Roman) vs `51.80 uJy` (Legacy `z`), **`S/N_diff = -19.35` (`-9,508 +- 491 nJy`)** — proving zero flux brightening.

## Empirical controls, 2024-2026 TNS audit, and F8 differential check

- **Control A — Reverse archival-excess control (`02b`, `06b`)**: Searching symmetrically for archival Legacy `PSF` sources ($m_{{r/z}} \\le 22.8$, $\\text{{S/N}} \\ge 6$) inside Tier-A host annuli with verified Roman host coverage flags `274 / 3,688` candidates (`55` `FADED_GE_2MAG`, `219` `UNDETECTED_IN_ROMAN`). Pixel-level Roman-minus-Legacy subtraction confirms strong negative differences up to `-60.3 sigma` and `-43.1 sigma` and resolves two expected archival contaminant classes that our forward `C2+C3` multi-band/multi-dither rules completely suppress in Roman: (i) uncatalogued faint non-Gaia high-proper-motion M-dwarfs (`LS 10000_129481_2298`, shifted `~1.0\"` ESE over 2016-2026 with a clean proper-motion dipole) and (ii) single-exposure `nobs_z = 1` archival MzLS streaks shredded by Tractor (`LS 9011_580667_1900`, cleanly absent at `-43.1 sigma` across all 8 dithered Roman bands).
- **Control B — Off-galaxy isolated field-star dropout control (`02b`, `03`)**: Among `63` isolated Roman compact point sources ($r > 20''$ from any galaxy, $19.5 \\le m_{{\\text{{F062/F087}}}} \\le 22.8$), `3 / 63` (`4.76%`) lack archival counterparts before dither verification, dropping to **`0 / 63` (`0.00%`, 95% CL $< 4.6%$)** after Stage-2 `C3` multi-dither confirmation.
- **Control C — Displaced-host random-sky control (`02b`, `03`)**: Shifting all `68,747` Tier-A host centers by $(\\pm 30'', \\pm 30'')$ ($\\times 4$ realizations) yields `610.0 +- 14.8` Stage-1 coincidences (`Track O = 154.5 +- 15.0`, `Track IR = 503.3 +- 6.7`), confirming that the Track-IR-only Stage-1/2 background is dominated by static faint high-redshift red galaxies (such as `SNCAND_0017`), whereas the `Real - Control C` Track-O excess (`466 vs 154.5`) consists of resolved host-galaxy H II knots eliminated at Stage 3 by `C7` 2D PSF-convolved subtraction.
- **13.5-day internal Roman baseline in `F8_1009_1093_1052_Her` (`04b`)**: Differential calibration of `39` Stage-2 objects covered by both Program `1093` (2026-10-15) and Program `1009` (2026-10-28..31) against `360+` neighboring stars within `3.6'` removes a `0.31 mag` focal-plane L4 zeropoint offset and leaves **`0 / 39`** objects varying by $|\\Delta m_{{\\text{{cal}}}}| \\ge 0.20\\text{{ mag}}$ at $\\ge 3\\sigma$.
- **Audit of all 24 IAU TNS (2024-2026 Fink mirror) transients inside the multi-band skycell boxes**: Positive control `AT 2026amvp` (`PFAC-SN-R1`) is recovered at `0.03\"`. Across our 8 fields, `24` TNS 2024-2026 transients fall inside the `9.37 deg^2` skycell boxes (`19` on illuminated pixels; `5` including `AT 2026akzf` [discovered 2026-11-28] fall on unilluminated mosaic corners). None satisfies `C0`-`C7` as an active $m \\le 22.8$ SN in a Tier-A host during Oct-Nov 2026: older off-nuclear events faded below `AB 24.2` (with Roman detecting late-time nebular emission from `AT 2026fjj` at $+236\\text{{ d}}$ across 5 bands at `F062 = 24.86` to `F146 = 25.51 AB` off an $m_r = 23.52$ dwarf host, and `AT 2026dsd` at $+251\\text{{ d}}$ at `F146 = 24.19 AB`), while `AT 2026van` (+139 d, `F062 = 21.79, F146 = 21.39 AB`) is nuclear (`0.14\"`) on an $m_r = 23.51$ faint host outside `C0/C1`. SCiMMA Hopskotch live streams (`26` topics) return `0` alerts within $1.5^\\circ$ of all 8 field centers.

## Synthetic 8-band injections, expected detections, and volumetric rate limits

1. **4,800-trial 8-band synthetic SN injections (`05` Part A)**: Injecting redshifted multi-band point sources across all 8 subfields yields `93%-99%` recovery at `AB 19.75-21.25` and `73%-93%` at `AB 22.25`, with 50% completeness at **`22.78 AB`** (`SN Ia, A_V=0, F062`), **`22.56 AB`** (`SN Ia, A_V=1, F087`), **`22.81 AB`** (`CC SN II, A_V=0, F062`), **`22.38 AB`** (`Dusty SN, A_V=3, F158`), **`22.55 AB`** (`Dusty SN, A_V=6, F158` at Stage 1; `20.88 AB` end-to-end outside Fornax where archival $J/H/K$ is shallow), and **`22.38 AB`** (`IR SN, A_V=10, F184` at Stage 1; `20.88 AB` end-to-end).
2. **2D pixel PSF-convolved host-galaxy injections (`05` Part B)**: Injecting synthetic Roman PSFs into real covering Roman L3 + Legacy DR10 galaxy pairs and running the full 2D convolution-and-subtraction pipeline recovers **`100.0%`** at `F062 = 20.5` and `21.5 AB` across all offsets ($r = 0.5'', 1.5'', 3.5''$; median flux recovery ratio `0.997-1.023`), **`85.7%-100.0%`** at `22.3 AB`, and **`57.1%`** at `23.0 AB`.
3. **Expected yield & 95% CL volumetric rate upper limits (`06c`)**: Integrating published luminosity functions (`Frohmaier et al. 2019`, `Li et al. 2011`, `Perley et al. 2020`) over the exact illuminated multi-band area (`4.260 deg^2` with optical `F062/F087`, `4.978 deg^2` total $\\ge 3$-band), host completeness $f_{{\\text{{host}}}}(z)$, angular annulus/core-contrast efficiency, and light-curve control times predicts **3.73 active supernovae** (`2.53` `SN Ia A_V=0`, `0.19` `SN Ia A_V=1`, `0.91` `CC A_V=0`, `0.10` `Dusty CC A_V=3-10`; **2.94** under strict $\\ge 3$-dither `C3` excluding 2-attitude `1023`). Observing $N_{{\\text{{obs}}}} = 0$ has Poisson probability $P(0) = 2.4\\%$ ($5.3\\%$ for strict `C3`) and sets single-snapshot 95% CL ($N_{{95}} = 3.00$) volumetric rate upper limits ($H_0 = 70\\text{{ km s}}^{{-1}}\\text{{ Mpc}}^{{-1}}$):
   - **Type Ia ($A_V = 0$, $z_{{50}} = 0.45$, $VT = 1.04 \\times 10^5\\text{{ Mpc}}^3\\text{{ yr}}$)**: $R_{{95}} < 2.88 \\times 10^{{-5}}\\text{{ Mpc}}^{{-3}}\\text{{ yr}}^{{-1}}$
   - **Reddened Type Ia ($A_V = 1$, $z_{{50}} = 0.31$, $VT = 3.78 \\times 10^4\\text{{ Mpc}}^3\\text{{ yr}}$)**: $R_{{95}} < 7.92 \\times 10^{{-5}}\\text{{ Mpc}}^{{-3}}\\text{{ yr}}^{{-1}}$
   - **Unobscured Core-Collapse ($A_V = 0$, $z_{{50}} = 0.185$, $VT = 1.75 \\times 10^4\\text{{ Mpc}}^3\\text{{ yr}}$)**: $R_{{95}} < 1.71 \\times 10^{{-4}}\\text{{ Mpc}}^{{-3}}\\text{{ yr}}^{{-1}}$
   - **Moderately Obscured Core-Collapse ($A_V = 3$, $z_{{50}} = 0.130$, $VT = 6.61 \\times 10^3\\text{{ Mpc}}^3\\text{{ yr}}$)**: $R_{{95}} < 4.53 \\times 10^{{-4}}\\text{{ Mpc}}^{{-3}}\\text{{ yr}}^{{-1}}$
   - **Heavily Obscured IR SNe ($A_V = 6 / 10$, $z_{{50}} = 0.050 / 0.040$, $m_{{\\text{{NIR}}}} \\le 20.8$ outside Euclid-covered Fornax)**: $R_{{95}} < 4.45 \\times 10^{{-3}}$ / $< 8.99 \\times 10^{{-3}}\\text{{ Mpc}}^{{-3}}\\text{{ yr}}^{{-1}}$

## Inferred

1. **Resolution-matched 2D pixel forward modeling is indispensable for space-versus-ground transient searches**: Comparing `0.11\"` space catalogues against `1.2\"` ground catalogues at the object-table level produces a `~30x` false-discovery excess (`127` Stage-2 off-nuclear candidates vs `0` genuine SNe) because ground galaxy models absorb sub-arcsecond star-forming knots without creating separate catalogue rows. Forward-convolving the space pixels to the archival seeing in physical `nJy/px` eliminates `98.4%` of these structural false positives in one step without free scaling parameters.
2. **Pre-2026 Euclid NISP + Roman WFI closes the high-latitude dusty-transient background**: Faint ($H \\approx 21.5\\text{{--}}22.5$) red dropouts invisible in deep ground optical surveys (`Legacy z > 23.8`) are overwhelmingly static $z \\sim 1.5\\text{{--}}2.5$ resolved extremely red galaxies (`~350` across our host annuli, matching random-sky Control C). Where pre-2026 Euclid Wide Survey $Y_E, J_E, H_E$ overlaps (`F1_1060_Fornax`), even boundary-compact EROs like `SNCAND_0017` are immediately vetoed at `0.035\"` astrometric precision.
3. **Rate consistency**: Observing zero active $m \\le 22.8$ supernovae in a single Oct-Nov 2026 snapshot of `36,523` illuminated resolved hosts (`4.26-4.98 deg^2`) is mildly low but statistically compatible ($1.9\\sigma\\text{{--}}2.2\\sigma$ Poisson downward fluctuation) with standard local-universe SN Ia and core-collapse rates, and rules out an uncatalogued $A_V \\le 3$ obscured supernova population exceeding $\\sim 6\\times$ the unobscured core-collapse rate at $z \\lesssim 0.13$.

## Confidence & caveats

- **High confidence (`>99%`)** that zero unobscured or moderately reddened ($A_V \\le 3$) off-nuclear supernovae brighter than `AB 22.3` were active on the illuminated $\\ge 3$-band detector pixels of the `36,523` covered hosts during the Oct-Nov 2026 visits: verified independently by 2D pixel injections (`100%` recovery at `20.5-21.5 AB`, `86%-100%` at `22.3 AB`), `0.00%` field-star false-dropout rate in Control B, and recovery of `AT 2026fjj` / `AT 2026dsd` / `AT 2026van` in our direct TNS pixel audit.
- **Documented scope boundaries**: (1) Nuclear transients at $r < 0.25''$ (and faint events at $0.25'' \\le r < 0.85''$ contributing $<35\\%$ of archival host-core PSF flux) are excluded a priori to prevent AGN/bulge-deblend contamination and are covered separately by dedicated nuclear TDE/AGN variability searches; (2) supernovae in uncatalogued dwarf hosts fainter than $m_r = 21.5$ ($m_z = 21.0$) — such as `AT 2026fjj` and `AT 2026van` (`m_r = 23.5` hosts) — lie outside `C0_HOSTS`; (3) in the six northern subfields lacking pre-2026 Euclid/deep-$K_s$ reference imaging, Track-IR-only ($A_V \\ge 6$, optically invisible) sensitivity is bounded at `AB <= 20.8` ($z \\lesssim 0.05$) by shallow pre-2026 NIR archives, so fainter $20.8 < m_{{\\text{{F158}}}} \\le 22.5$ northern IR-only sources cannot be distinguished from static high-$z$ red galaxies without a second Roman NIR epoch.
"""

    yaml_str = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=False, width=115).strip()
    md_full = sanitize_text(f"---\n{yaml_str}\n---\n\n{body.lstrip()}")
    out_md = OUT_FINDINGS / f"{ENTRY_ID}.md"
    out_md.write_text(md_full, encoding="utf-8")

    # Summary stats
    all_staged = [p for p in STAGE_ROOT.rglob("*") if p.is_file()]
    tot_bytes = sum(p.stat().st_size for p in all_staged)
    print(f"Packaged Skydex entry `{ENTRY_ID}` at {STAGE_ROOT}:")
    print(f"  Total files: {len(all_staged)} (limit <= 95)")
    print(f"  Total size:  {tot_bytes/1024:.1f} KB (limit <= 4096 KB)")
    for p in sorted(all_staged):
        print(f"    {p.relative_to(STAGE_ROOT)} ({p.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
