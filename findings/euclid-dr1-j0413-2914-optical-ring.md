---
id: euclid-dr1-j0413-2914-optical-ring
name: "WISEA J041354.16-291451.2 (Euclid DR1 Compact Ring Galaxy)"
batch_count: null
short_description: "Uncataloged 4.30-arcsecond optical ring galaxy resolved by ESA Euclid DR1 VIS"
claim: "Previously uncataloged compact optical ring galaxy candidate (WISEA J041354.16-291451.2, ring diameter 4.30 arcseconds, radius 2.15 arcseconds) resolved by ESA Euclid DR1 0.2-arcsecond VIS imaging where ground-based Legacy Survey DR10 shows a featureless core; formation mechanism requires spatially resolved spectroscopy."
claim_type: new discovery
kind: optical-ring-galaxy-candidate
moving: false

discoverer: "Bo / Project Aletheia (@0100001001101111)"
discovered_date: "2026-12-11"

viewer: data-plot

images:
  cutout: "findings/assets/euclid-dr1-j0413-2914-optical-ring/cutout.webp"
  cutout_label: "ESA Euclid DR1 H/Y/VIS color composite · 10.5\" (N up, E left)"
  fov_arcsec: 10.5
  survey: legacy
  blink_surveys: ["legacy", "dss2", "unwise"]
  scale_label: '4.30" full ring diameter'
  figure: null
  figure_caption: null

coords:
  ra_deg: 63.475675330
  dec_deg: -29.247549628
  epoch_mjd: null

identifiers:
  - "WISEA J041354.16-291451.2"
  - "GLADE+ 6339419"
  - "Euclid DR1 -634756753292475496"

summary_rows:
  - label: ring diameter
    value: '4.30"'
    dim: 'radius 2.15" (opp-sector med 4.45")'
  - label: Euclid AB mags
    value: "VIS 19.22 · H 17.87"
    dim: "Y 18.45 · J 18.17 (Sérsic)"
  - label: photo-z
    value: "0.32"
    dim: "70% interval 0.30–0.38"
  - label: spectra
    value: "Euclid 1D host only"
    dim: "no SPE solution; 0 rim/VLT/DESI"

viewer_data:
  plot:
    mode: scatter
    title: "Radial brightness profile: Euclid VIS (0.2\") vs Legacy DR10 g"
    x_label: "Radius from Euclid center (arcsec)"
    y_label: "Normalized median flux (core = 1.0)"
    highlight_x: 2.15
    series:
      - label: "Euclid DR1 VIS (0.1\" bins)"
        color: "#0284c7"
        style: line
        points:
          - [0.05, 1.0]
          - [0.15, 0.62702]
          - [0.25, 0.33484]
          - [0.35, 0.17634]
          - [0.45, 0.11797]
          - [0.55, 0.08619]
          - [0.65, 0.06765]
          - [0.75, 0.04663]
          - [0.85, 0.03239]
          - [0.95, 0.02402]
          - [1.05, 0.01812]
          - [1.15, 0.01446]
          - [1.25, 0.01177]
          - [1.35, 0.01114]
          - [1.45, 0.01049]
          - [1.55, 0.01038]
          - [1.65, 0.01073]
          - [1.75, 0.01099]
          - [1.85, 0.01134]
          - [1.95, 0.01287]
          - [2.05, 0.01342]
          - [2.15, 0.01479]
          - [2.25, 0.014]
          - [2.35, 0.01419]
          - [2.45, 0.01324]
          - [2.55, 0.01187]
          - [2.65, 0.01006]
          - [2.75, 0.00872]
          - [2.85, 0.00726]
          - [2.95, 0.00594]
          - [3.05, 0.00476]
          - [3.15, 0.00424]
          - [3.25, 0.00348]
          - [3.35, 0.00292]
          - [3.45, 0.00247]
          - [3.55, 0.00224]
          - [3.65, 0.00176]
          - [3.75, 0.0015]
          - [3.85, 0.0015]
          - [3.95, 0.00122]
          - [4.05, 0.00107]
          - [4.15, 0.001]
          - [4.25, 0.00096]
          - [4.35, 0.00059]
          - [4.45, 0.00084]
          - [4.55, 0.00051]
          - [4.65, 0.00047]
          - [4.75, 0.00047]
      - label: "Legacy DR10 g (ground)"
        color: "#64748b"
        style: points
        points:
          - [0.131, 1.0]
          - [0.393, 0.88086]
          - [0.655, 0.66034]
          - [0.917, 0.45534]
          - [1.179, 0.30907]
          - [1.441, 0.24136]
          - [1.703, 0.20373]
          - [1.965, 0.1894]
          - [2.227, 0.17199]
          - [2.489, 0.14638]
          - [2.751, 0.13595]
          - [3.013, 0.10682]
          - [3.275, 0.06193]
          - [3.537, 0.04183]
          - [3.799, 0.0294]
          - [4.061, 0.02414]
          - [4.323, 0.01235]
          - [4.585, 0.01405]

reproduce:
  command: "python3 findings/code/euclid-dr1-j0413-2914-optical-ring/reproduce_metrics.py"
  files:
    - path: findings/code/euclid-dr1-j0413-2914-optical-ring/reproduce_metrics.py
      label: Synthetic known-answer test and exact metric verification script
    - path: findings/code/euclid-dr1-j0413-2914-optical-ring/euclid_bullseye_rings_catalog.csv
      label: Verified measurements table for BULL-1 and BULL-2
    - path: findings/code/euclid-dr1-j0413-2914-optical-ring/data/profiles_and_spectra_summary.json
      label: Extracted VIS/Legacy radial profiles, opposing-sector chords, FITS SHA-256s, and Euclid 1D SIR spectrum bins
  repo: null
  data_inputs: "ESA Euclid DR1 Foundation (IRSA/ESA MER object_id -634756753292475496; VIS/Y/J/H cutouts and SIR spectrum EUC_SIR_W-COMBSPEC_102042934_20250906T095228.623960Z.fits ext 912_COMBINED1D_SIGNAL) and DESI Legacy Survey DR10."

credit:
  observed_by: "ESA Euclid Consortium & DESI Legacy Imaging Surveys"
  measured_by: "Project Aletheia (independent verification recount)"
  found_by: "Bo / Project Aletheia (@0100001001101111)"

data:
  survey: "ESA Euclid DR1 Foundation + DESI Legacy Survey DR10"
  release: "Euclid DR1 Foundation & Legacy Survey DR10"
  usage_rules: "Public ESA/NASA-IPAC IRSA and NOIRLab archival data; Euclid and Legacy Survey acknowledgements retained."

known_check:
  date: "2026-12-11"
  sources:
    - "Buta Catalog of Southern Ringed Galaxies (CSRG, J/ApJS/96/39)"
    - "COUGS-DESI (J/A+A/710/A145)"
    - "Rojas et al. 2022 (J/A+A/668/A73 Tables 1-3)"
    - "Lenscat (live)"
    - "ECLIPSE reviewed objects table"
    - "SIMBAD (CfA) & NED classifications"
    - "VizieR unrestricted 8-arcsec cone (529 tables) & targeted 60-arcsec checks"
    - "arXiv & Skydex (all 3,798 live finding files)"
  result: "Host galaxy previously cataloged in AllWISE (WISEA J041354.16-291451.2) and GLADE+ (6339419), with zero prior ring, lens, or peculiar morphological classification across all checked catalogs, SIMBAD, NED, arXiv, and Skydex. Note: live ADS exact-name control queries returned HTTP 504 and NED reference-list returned HTTP 503 on 2026-12-11."

reported_to: "not yet"
---

## Evidence

- **Resolved optical ring absent in ground imaging:** Median radial brightness profiling in `0.1″` annuli on the native ESA Euclid DR1 `VIS` FITS WCS frame recovers a distinct ring ridge at radius `2.15″` (`4.30″` full diameter; opposing-sector median diameter `4.45″` across six opposing sector pairs). The same profile on ground-based DESI Legacy Survey DR10 `g`, `r`, and `z` planes shows no local radial peak in `1.35″–2.85″`.
- **Known-answer detector validation:** A synthetic ring planted at `r = 2.14″` passes the same radial ridge finder (`2.15″` recovered; factor-of-two radius/diameter confusion explicitly rejected).
- **Multi-band persistence:** The ring structure appears in Euclid `VIS` and at lower contrast in Euclid `NIR Y`, `J`, and `H` (`Y` and `J` peaks at `2.15″`, `H` peak at `1.95″`), ruling out a single-exposure cosmic ray or single-band detector artifact.
- **Euclid Q1 & DR1 catalog status:** IRSA Euclid Q1 exposure-footprint query returns `0` rows (positive Q1 control returned `5/5`). Euclid DR1 wide-survey morphology `ring_yes` field is blank.

## Measured

- **Euclid DR1 ICRS center:** `RA = 63.475675330°`, `Dec = -29.247549628°` (`Euclid DR1 object_id = -634756753292475496`).
- **Ring geometry (Euclid VIS):** Ridge radius `2.15″`, full diameter `4.30″`, six opposing-sector pair median diameter `4.45″`.
- **Whole-source Sérsic AB magnitudes (Euclid MER):** `VIS = 19.22`, `Y = 18.45`, `J = 18.17`, `H = 17.87`.
- **Photometric redshift (Euclid PHZ):** `0.32` (`70%` interval `0.30–0.38`).
- **Archived spectroscopy (exact status):** A public Euclid DR1 1D slitless near-infrared host spectrum (`1.1900–1.9002 µm`, `531` wavelength samples, `242` clean nonzero bins with clear mask and positive variance) exists at IRSA/ESA (`EUC_SIR_W-COMBSPEC_102042934_20250906T095228.623960Z.fits`, extension `912_COMBINED1D_SIGNAL`, SHA-256 `84c1343eaa3d8b667a34f553bb05584548d7da68b2114c4b7384e89ea2d65c3e`), with **no redshift solution** in Euclid's `SPE` galaxy-candidate table (`[]`). Zero spectra exist in ESO Phase 3/raw, MAST (HST/JWST/Roman), CADC Gemini, DESI DR1, 6dFGS, OzDES DR2, or NED (`n_spectra = 0`), and zero spatially resolved spectra exist for the ring rim.

## Inferred

- **Physical scale (indicative only, assuming photometric `z ≈ 0.32`):** If the host lies near `z ≈ 0.32` (unconfirmed spectroscopically), `4.30″` corresponds to roughly `~20 kpc` across. Because no reliable spectroscopic redshift exists yet for either core or rim, physical size remains provisional.
- **Physical nature:** Unresolved. Imaging alone does not separate a collisional ring galaxy, a Hoag-type secular/accretion ring, a barred outer resonance ring, or a strong gravitational lens.

## Confidence

- **Presence of a real compact `4.30″` optical ring in Euclid DR1 VIS:** High (verified directly on native WCS FITS pixels and confirmed across Euclid `VIS/Y/J/H`).
- **Uncataloged status across checked ring/lens catalogs and Skydex:** High within the checked sources on `2026-12-11` (explicitly noting ADS HTTP 504 and NED ref-list HTTP 503 timeouts).
- **Formation mechanism:** Unresolved (requires spatially resolved spectroscopy).

## Left out

- Raw Euclid DR1 FITS cutouts and 1D SIR FITS spectrum are excluded from this repository per Skydex binary-size limits; their exact public ESA/IRSA identifiers and SHA-256 hashes are preserved in `data/profiles_and_spectra_summary.json`.
- Masked SIR wavelength bins (`MASK != 0` or `VAR <= 0`, `289` of `531` bins) are excluded from the clean nonzero bin count (`242` clean bins) and flagged in the derived JSON table.

## Open questions

- **Decisive follow-up observation:** Spatially resolved optical integral-field spectroscopy (e.g., **ESO VLT/MUSE**) covering the central core and opposing sides of the `4.30″` ring rim. Measuring core vs. rim redshifts and velocity fields will directly test ordinary barred-disk rotation against radial ring expansion (collisional ring) or a higher-redshift lensed background source.

## Reproduce

- Run `python3 findings/code/euclid-dr1-j0413-2914-optical-ring/reproduce_metrics.py` from the repository root to execute the synthetic known-answer ring test and verify all radial profile peaks, diameters, and clean Euclid 1D NIR spectrum bin counts.

## Corrections

- `2026-12-11`: Initial candidate submission staged after independent pixel-level WCS recount (confirming `2.15″` radius / `4.30″` full diameter) and verification of the public Euclid DR1 1D NIR host spectrum.
