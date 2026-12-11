---
id: euclid-dr1-j0501-5102-optical-ring
name: "WISEA J050119.35-510204.4 (Euclid DR1 Ring Galaxy + NE Knot)"
batch_count: null
short_description: "Uncataloged 3.90-arcsecond optical ring galaxy with 4.04-arcsecond NE knot in Euclid DR1"
claim: "Previously uncataloged compact optical ring galaxy candidate (WISEA J050119.35-510204.4, ring diameter 3.90 arcseconds, radius 1.95 arcseconds) with a compact companion knot 4.04 arcseconds northeast, resolved by ESA Euclid DR1 0.2-arcsecond VIS imaging; formation mechanism and knot association require spatially resolved spectroscopy."
claim_type: new discovery
kind: optical-ring-galaxy-candidate
moving: false

discoverer: "Bo / Project Aletheia (@0100001001101111)"
discovered_date: "2026-12-11"

viewer: data-plot

images:
  cutout: "findings/assets/euclid-dr1-j0501-5102-optical-ring/cutout.webp"
  cutout_label: "ESA Euclid DR1 H/Y/VIS color composite · 10.5\" (N up, E left)"
  fov_arcsec: 10.5
  survey: legacy
  blink_surveys: ["legacy", "dss2", "unwise"]
  scale_label: '3.90" ring + 4.04" NE knot'
  figure: null
  figure_caption: null

coords:
  ra_deg: 75.330525860
  dec_deg: -51.034597506
  epoch_mjd: null

identifiers:
  - "WISEA J050119.35-510204.4"
  - "DESI J050119.33-510204.6"
  - "Euclid DR1 -753305258510345975"

summary_rows:
  - label: ring diameter
    value: '3.90"'
    dim: 'radius 1.95" (opp-sector med 3.90")'
  - label: NE knot
    value: '4.04" NE'
    dim: "75.330961°, -51.033509°"
  - label: Euclid AB mags
    value: "VIS 19.34 · H 18.16"
    dim: "Y 18.70 · J 18.43 (Sérsic)"
  - label: photo-z
    value: "0.38"
    dim: "70% interval 0.35–0.40"
  - label: spectra
    value: "Euclid 1D host only"
    dim: "SPE z=1.74 rel=0.00096; 0 rim/knot"

viewer_data:
  plot:
    mode: scatter
    title: "Radial brightness profile: Euclid VIS (0.2\") vs Legacy DR10 g"
    x_label: "Radius from Euclid center (arcsec)"
    y_label: "Normalized median flux (core = 1.0)"
    highlight_x: 1.95
    series:
      - label: "Euclid DR1 VIS (0.1\" bins)"
        color: "#d97706"
        style: line
        points:
          - [0.05, 1.0]
          - [0.15, 0.5685]
          - [0.25, 0.31574]
          - [0.35, 0.17753]
          - [0.45, 0.12771]
          - [0.55, 0.08722]
          - [0.65, 0.05909]
          - [0.75, 0.04173]
          - [0.85, 0.03103]
          - [0.95, 0.02468]
          - [1.05, 0.02135]
          - [1.15, 0.02056]
          - [1.25, 0.02248]
          - [1.35, 0.02234]
          - [1.45, 0.02514]
          - [1.55, 0.02564]
          - [1.65, 0.02759]
          - [1.75, 0.02879]
          - [1.85, 0.02876]
          - [1.95, 0.02912]
          - [2.05, 0.02904]
          - [2.15, 0.02606]
          - [2.25, 0.02307]
          - [2.35, 0.02154]
          - [2.45, 0.01897]
          - [2.55, 0.01781]
          - [2.65, 0.01671]
          - [2.75, 0.0141]
          - [2.85, 0.01291]
          - [2.95, 0.01082]
          - [3.05, 0.00951]
          - [3.15, 0.00819]
          - [3.25, 0.00691]
          - [3.35, 0.00617]
          - [3.45, 0.00574]
          - [3.55, 0.005]
          - [3.65, 0.00428]
          - [3.75, 0.00395]
          - [3.85, 0.00337]
          - [3.95, 0.00371]
          - [4.05, 0.00323]
          - [4.15, 0.00295]
          - [4.25, 0.00265]
          - [4.35, 0.00224]
          - [4.45, 0.00213]
          - [4.55, 0.0023]
          - [4.65, 0.00229]
          - [4.75, 0.00212]
      - label: "Legacy DR10 g (ground)"
        color: "#64748b"
        style: points
        points:
          - [0.131, 1.0]
          - [0.393, 0.7867]
          - [0.655, 0.64434]
          - [0.917, 0.52188]
          - [1.179, 0.4138]
          - [1.441, 0.36659]
          - [1.703, 0.38438]
          - [1.965, 0.35752]
          - [2.227, 0.35573]
          - [2.489, 0.30628]
          - [2.751, 0.24263]
          - [3.013, 0.17171]
          - [3.275, 0.13677]
          - [3.537, 0.1144]
          - [3.799, 0.08072]
          - [4.061, 0.04911]
          - [4.323, 0.06182]
          - [4.585, 0.04747]

reproduce:
  command: "python3 findings/code/euclid-dr1-j0501-5102-optical-ring/reproduce_metrics.py"
  files:
    - path: findings/code/euclid-dr1-j0501-5102-optical-ring/reproduce_metrics.py
      label: Synthetic known-answer test and exact metric verification script
    - path: findings/code/euclid-dr1-j0501-5102-optical-ring/euclid_bullseye_rings_catalog.csv
      label: Verified measurements table for BULL-1 and BULL-2
    - path: findings/code/euclid-dr1-j0501-5102-optical-ring/data/profiles_and_spectra_summary.json
      label: Extracted VIS/Legacy radial profiles, opposing-sector chords, FITS SHA-256s, and Euclid 1D SIR spectrum bins
  repo: null
  data_inputs: "ESA Euclid DR1 Foundation (IRSA/ESA MER object_id -753305258510345975; VIS/Y/J/H cutouts and SIR spectrum EUC_SIR_W-COMBSPEC_102018688_20250906T025140.699858Z.fits ext 618_COMBINED1D_SIGNAL) and DESI Legacy Survey DR10."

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
    - "VizieR unrestricted 8-arcsec cone (589 tables) & targeted 60-arcsec checks (host + NE knot)"
    - "arXiv & Skydex (all 3,798 live finding files)"
  result: "Host galaxy previously cataloged in AllWISE (WISEA J050119.35-510204.4) and DESI Legacy (DESI J050119.33-510204.6), with zero prior ring, lens, or peculiar morphological classification across all checked catalogs, SIMBAD, NED, arXiv, and Skydex for both host and 4.04-arcsec NE knot. Note: live ADS exact-name control queries returned HTTP 504 and NED reference-list returned HTTP 503 on 2026-12-11."

reported_to: "not yet"
---

## Evidence

- **Resolved optical ring + compact NE knot:** Median radial brightness profiling in `0.1″` annuli on the native ESA Euclid DR1 `VIS` FITS WCS frame recovers a distinct ring ridge at radius `1.95″` (`3.90″` full diameter; opposing-sector median diameter `3.90″` across six opposing sector pairs, with `24/24` azimuthal sectors showing ring brightness above the inner gap). Ground-based Legacy Survey DR10 shows only a weak marginal shoulder in `g` (`1.70″`) and no local peak in `r` or `z`.
- **Compact northeast companion knot:** A distinct compact source sits at `RA = 75.330961°`, `Dec = -51.033509°` (`4.041″` northeast of the Euclid host center; independent local centroids across `VIS/Y/J/H` place it at `4.00″–4.04″`, `PA ≈ 14.1°`).
- **Known-answer detector validation:** A synthetic ring planted at `r = 2.14″` passes the same radial ridge finder (`2.15″` recovered; factor-of-two radius/diameter confusion rejected).
- **Euclid Q1 & DR1 catalog status:** IRSA Euclid Q1 exposure-footprint query returns `0` rows (positive Q1 control returned `5/5`). Euclid DR1 wide-survey morphology `ring_yes` field is blank.

## Measured

- **Euclid DR1 ICRS center:** `RA = 75.330525860°`, `Dec = -51.034597506°` (`Euclid DR1 object_id = -753305258510345975`).
- **NE companion knot position:** `RA = 75.330961°`, `Dec = -51.033509°` (`4.04″` NE of Euclid center).
- **Ring geometry (Euclid VIS):** Ridge radius `1.95″`, full diameter `3.90″`, opposing-sector median diameter `3.90″`.
- **Whole-source Sérsic AB magnitudes (Euclid MER):** `VIS = 19.34`, `Y = 18.70`, `J = 18.43`, `H = 18.16`.
- **Photometric redshift (Euclid PHZ):** `0.38` (`70%` interval `0.35–0.40`).
- **Archived spectroscopy (exact status):** A public Euclid DR1 1D slitless near-infrared host spectrum (`1.1900–1.9002 µm`, `531` wavelength samples, `173` clean nonzero bins with clear mask and positive variance) exists at IRSA/ESA (`EUC_SIR_W-COMBSPEC_102018688_20250906T025140.699858Z.fits`, extension `618_COMBINED1D_SIGNAL`, SHA-256 `23151cac7fa6ff3ccf795f1e541009346c99e768343de714116618036b40f6d0`). Euclid's automated `SPE` galaxy-candidate table returns five low-reliability fits led by `z = 1.74` with `spe_z_rel = 0.000961`, which is unusable for assigning a distance to the host, rim, or knot. No separate Euclid source or spectrum exists within `1″` of the `4.04″` NE knot. Zero spectra exist in ESO Phase 3/raw, MAST (HST/JWST/Roman), CADC Gemini, DESI DR1, 6dFGS, OzDES DR2, or NED (`n_spectra = 0`).

## Inferred

- **Physical scale (indicative only, assuming photometric `z ≈ 0.38`):** If the host lies near `z ≈ 0.38` (unconfirmed spectroscopically), `3.90″` corresponds to roughly `~20 kpc` across, and the `4.04″` NE knot would lie `~21 kpc` projected from the core if physically associated.
- **Physical nature:** Unresolved. Imaging alone does not establish whether the NE knot is a physical companion (or post-collision intruder galaxy) or an unrelated foreground/background line-of-sight projection, nor whether the ring is collisional, secular/Hoag-type, barred-disk, or lensed.

## Confidence

- **Presence of a real compact `3.90″` optical ring + `4.04″` NE knot in Euclid DR1 VIS:** High (verified directly on native WCS FITS pixels across `VIS/Y/J/H`).
- **Uncataloged status across checked ring/lens catalogs and Skydex:** High within checked sources on `2026-12-11` (explicitly noting ADS HTTP 504 and NED ref-list HTTP 503 timeouts).
- **Formation mechanism and physical association of NE knot:** Unresolved (requires spatially resolved spectroscopy).

## Left out

- Raw Euclid DR1 FITS cutouts and 1D SIR FITS spectrum are excluded from this repository per Skydex binary-size limits; their exact public ESA/IRSA identifiers and SHA-256 hashes are preserved in `data/profiles_and_spectra_summary.json`.
- Masked SIR wavelength bins (`358` of `531` bins) are excluded from the clean nonzero bin count (`173` clean bins) and preserved in the derived JSON table.

## Open questions

- **Decisive follow-up observation:** Spatially resolved optical integral-field spectroscopy (e.g., **ESO VLT/MUSE**) covering the central host core, opposing sides of the `3.90″` ring rim, and the `4.04″` NE compact knot. A mismatched knot redshift would rule it out as a physical companion; measuring ring expansion versus regular disk rotation will distinguish a collisional ring from a secular ringed disk or gravitational lens.

## Reproduce

- Run `python3 findings/code/euclid-dr1-j0501-5102-optical-ring/reproduce_metrics.py` from the repository root to execute the synthetic known-answer ring test and verify all radial profile peaks, diameters, NE knot separation (`4.041″`), and clean Euclid 1D NIR spectrum bin counts.

## Corrections

- `2026-12-11`: Initial candidate submission staged after independent pixel-level WCS recount (confirming `1.95″` radius / `3.90″` full diameter, `4.041″` NE knot separation) and verification of the public Euclid DR1 1D NIR host spectrum.
