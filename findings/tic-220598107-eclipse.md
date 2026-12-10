---
id: tic-220598107-eclipse
name: TIC 220598107
batch_count: null
short_description: "Faint red dwarf caught in a single deep eclipse, hidden in a brighter star's TESS light"
subtitle: "~31% deep, 6.5 h eclipse on a G=17.4 M dwarf 18.8″ from TIC 220598108 · period > 31.8 d (likely > 92 d)"
claim: "A single ~31%-deep, 6.5-hour eclipse in TESS Sector 30 (BTJD 2138.199) is localized by difference imaging to the faint M dwarf Gaia DR3 4835648428107203200 (TIC 220598107), not to the bright K dwarf TIC 220598108 whose light curve it contaminates, making it a candidate long-period (P > 31.8 d) M-dwarf eclipsing binary."
claim_type: new discovery
status: candidate
kind: eclipsing-binary-candidate
moving: false

discoverer: "minimumnz (@minimumnz)"
discovered_date: "2026-12-10"

viewer: data-plot

images:
  cutout: null
  cutout_label: "Live public cutout centred on the eclipsing M dwarf; the bright K dwarf TIC 220598108 is 18.8″ to the ENE"
  fov_arcsec: 60
  survey: legacy
  blink_surveys: ["dss2", "legacy", "unwise"]
  scale_label: '18.8″ = separation of the two stars'
  figure: null
  figure_caption: null

coords:
  ra_deg: 58.8138646
  dec_deg: -44.2237881
  epoch_mjd: 57388.0

identifiers: ["TIC 220598107", "Gaia DR3 4835648428107203200", "Gaia DR4 4835648428107203200", "blended into TIC 220598108"]

summary_rows:
  - label: eclipse
    value: "~31% deep (≈25–45%) · T14 = 6.5 ± 0.3 h"
    dim: "mid-eclipse BTJD 2138.1989 ± 0.0033 (2020-10-15 UT) · TESS Sector 30, 10-min FFI"
  - label: which star
    value: "Gaia DR3 4835648428107203200 (G = 17.36)"
    dim: "difference-image fit Δχ² = +1.1 vs free best; bright TIC 220598108 rejected at Δχ² = +307"
  - label: host
    value: "M dwarf · BP−RP 2.18 · ~550 pc"
    dim: "Gaia DR3 ϖ = 1.815 ± 0.059 mas, RUWE 0.99 · TIC Teff 3632 K, R 0.52 R☉, Tmag 16.30"
  - label: period
    value: "> 31.8 d (most allowed range > 92 d)"
    dim: "excluded by SPOC S4/S30/S31 + QLP S97 coverage; duration also points to tens–hundreds of days"
  - label: known before?
    value: "no prior record found"
    dim: "VSX, ASAS-SN, SIMBAD, Gaia DR3+DR4 variability, TESS EBs, TOI/CTOI · Gaia epoch photometry unavailable on check date"

viewer_data:
  plot:
    mode: timeseries
    title: "The eclipse is in the faint neighbour's pixel, not the bright star's (TESS Sector 30)"
    x_label: "Hours from mid-eclipse (BTJD 2138.199)"
    y_label: "Brightness change (%)"
    x_min: -16
    x_max: 16
    y_ref: 0
    legend_pos: bottom-left
    highlight_x: [-3.26, 3.26]
    highlight_label: "ECLIPSE (6.5 h)"
    series:
    - label: "Faint neighbour's pixel (TESSCut, 30-min bins)"
      color: '#dc2626'
      style: points
      points:
      - [-16.0, -0.41, 0.311]
      - [-15.5, -0.666, 0.311]
      - [-15.0, -0.634, 0.311]
      - [-14.5, -0.53, 0.311]
      - [-14.0, -0.126, 0.311]
      - [-13.5, -0.164, 0.311]
      - [-13.0, 0.508, 0.311]
      - [-12.5, -0.525, 0.311]
      - [-12.0, 0.011, 0.311]
      - [-11.5, -0.564, 0.311]
      - [-11.0, -0.478, 0.311]
      - [-10.5, -0.201, 0.311]
      - [-10.0, -0.136, 0.311]
      - [-9.5, -0.144, 0.311]
      - [-9.0, -0.713, 0.311]
      - [-8.5, 0.18, 0.311]
      - [-8.0, 0.22, 0.311]
      - [-7.5, -0.001, 0.311]
      - [-7.0, 0.281, 0.311]
      - [-6.5, 0.019, 0.311]
      - [-6.0, -0.186, 0.311]
      - [-5.5, -0.506, 0.311]
      - [-5.0, -0.052, 0.311]
      - [-4.5, -0.009, 0.311]
      - [-4.0, -0.003, 0.311]
      - [-3.5, 0.258, 0.311]
      - [-3.0, -0.465, 0.311]
      - [-2.5, -0.459, 0.311]
      - [-2.0, -0.948, 0.311]
      - [-1.5, -1.834, 0.311]
      - [-1.0, -2.519, 0.311]
      - [-0.5, -2.548, 0.311]
      - [0.0, -2.28, 0.311]
      - [0.5, -2.652, 0.311]
      - [1.0, -2.393, 0.311]
      - [1.5, -1.576, 0.311]
      - [2.0, -1.388, 0.311]
      - [2.5, -1.046, 0.311]
      - [3.0, -0.419, 0.311]
      - [3.5, -0.744, 0.311]
      - [4.0, -0.238, 0.311]
      - [4.5, -0.187, 0.311]
      - [5.0, -0.268, 0.311]
      - [5.5, -0.02, 0.311]
      - [6.0, -0.321, 0.311]
      - [6.5, 0.598, 0.311]
      - [7.0, 0.059, 0.311]
      - [7.5, 0.172, 0.311]
      - [8.0, 0.237, 0.311]
      - [8.5, 0.301, 0.311]
      - [9.0, 0.084, 0.311]
      - [9.5, 0.334, 0.311]
      - [10.0, 0.578, 0.311]
      - [10.5, 0.623, 0.311]
      - [11.0, -0.441, 0.311]
      - [11.5, 0.252, 0.311]
      - [12.0, 0.0, 0.311]
      - [12.5, 0.126, 0.311]
      - [13.0, -0.043, 0.311]
      - [13.5, -0.752, 0.311]
      - [14.0, -0.031, 0.311]
      - [14.5, 0.163, 0.311]
      - [15.0, 0.142, 0.311]
      - [15.5, 0.314, 0.311]
      - [16.0, 0.418, 0.311]
    - label: "Bright star TIC 220598108, SPOC aperture (30-min bins)"
      color: '#1d4ed8'
      style: points
      points:
      - [-16.0, 0.02, 0.173]
      - [-15.5, -0.179, 0.173]
      - [-15.0, -0.173, 0.173]
      - [-14.5, -0.11, 0.173]
      - [-14.0, -0.099, 0.173]
      - [-13.5, 0.157, 0.173]
      - [-13.0, 0.197, 0.173]
      - [-12.5, -0.237, 0.173]
      - [-12.0, 0.111, 0.173]
      - [-11.5, -0.282, 0.173]
      - [-11.0, -0.087, 0.173]
      - [-10.5, -0.081, 0.173]
      - [-10.0, 0.269, 0.173]
      - [-9.5, -0.252, 0.173]
      - [-9.0, -0.09, 0.173]
      - [-8.5, 0.19, 0.173]
      - [-8.0, -0.109, 0.173]
      - [-7.5, -0.135, 0.173]
      - [-7.0, 0.029, 0.173]
      - [-6.5, 0.119, 0.173]
      - [-6.0, 0.332, 0.173]
      - [-5.5, -0.173, 0.173]
      - [-5.0, 0.197, 0.173]
      - [-4.5, 0.033, 0.173]
      - [-4.0, 0.244, 0.173]
      - [-3.5, 0.261, 0.173]
      - [-3.0, -0.203, 0.173]
      - [-2.5, -0.305, 0.173]
      - [-2.0, -0.836, 0.173]
      - [-1.5, -0.827, 0.173]
      - [-1.0, -1.172, 0.173]
      - [-0.5, -1.473, 0.173]
      - [0.0, -1.313, 0.173]
      - [0.5, -1.328, 0.173]
      - [1.0, -1.26, 0.173]
      - [1.5, -0.825, 0.173]
      - [2.0, -0.581, 0.173]
      - [2.5, -0.305, 0.173]
      - [3.0, -0.161, 0.173]
      - [3.5, -0.077, 0.173]
      - [4.0, -0.04, 0.173]
      - [4.5, 0.051, 0.173]
      - [5.0, -0.036, 0.173]
      - [5.5, -0.047, 0.173]
      - [6.0, -0.139, 0.173]
      - [6.5, 0.129, 0.173]
      - [7.0, 0.093, 0.173]
      - [7.5, 0.1, 0.173]
      - [8.0, 0.02, 0.173]
      - [8.5, 0.084, 0.173]
      - [9.0, -0.008, 0.173]
      - [9.5, 0.045, 0.173]
      - [10.0, 0.163, 0.173]
      - [10.5, 0.08, 0.173]
      - [11.0, 0.122, 0.173]
      - [11.5, 0.2, 0.173]
      - [12.0, 0.094, 0.173]
      - [12.5, -0.262, 0.173]
      - [13.0, -0.263, 0.173]
      - [13.5, -0.13, 0.173]
      - [14.0, -0.069, 0.173]
      - [14.5, 0.137, 0.173]
      - [15.0, -0.092, 0.173]
      - [15.5, 0.121, 0.173]
      - [16.0, 0.22, 0.173]
    - label: "Pixel on far side of the bright star (control)"
      color: '#9ca3af'
      style: points
      points:
      - [-16.0, 0.326, 0.367]
      - [-15.5, -0.112, 0.367]
      - [-15.0, 0.0, 0.367]
      - [-14.5, 0.25, 0.367]
      - [-14.0, 0.334, 0.367]
      - [-13.5, 0.222, 0.367]
      - [-13.0, -0.096, 0.367]
      - [-12.5, -0.129, 0.367]
      - [-12.0, 0.686, 0.367]
      - [-11.5, -0.423, 0.367]
      - [-11.0, 0.184, 0.367]
      - [-10.5, 0.158, 0.367]
      - [-10.0, -0.23, 0.367]
      - [-9.5, -0.474, 0.367]
      - [-9.0, 0.735, 0.367]
      - [-8.5, 0.611, 0.367]
      - [-8.0, -0.381, 0.367]
      - [-7.5, -0.626, 0.367]
      - [-7.0, -0.049, 0.367]
      - [-6.5, -0.557, 0.367]
      - [-6.0, 0.707, 0.367]
      - [-5.5, -0.515, 0.367]
      - [-5.0, 0.314, 0.367]
      - [-4.5, -0.09, 0.367]
      - [-4.0, -0.259, 0.367]
      - [-3.5, -0.642, 0.367]
      - [-3.0, -0.356, 0.367]
      - [-2.5, 0.062, 0.367]
      - [-2.0, -0.085, 0.367]
      - [-1.5, 0.341, 0.367]
      - [-1.0, -0.462, 0.367]
      - [-0.5, -0.504, 0.367]
      - [0.0, -0.265, 0.367]
      - [0.5, 0.046, 0.367]
      - [1.0, 0.117, 0.367]
      - [1.5, 0.122, 0.367]
      - [2.0, -0.227, 0.367]
      - [2.5, -0.319, 0.367]
      - [3.0, -0.11, 0.367]
      - [3.5, 0.898, 0.367]
      - [4.0, -0.517, 0.367]
      - [4.5, -0.188, 0.367]
      - [5.0, 0.04, 0.367]
      - [5.5, -0.173, 0.367]
      - [6.0, -0.134, 0.367]
      - [6.5, -0.167, 0.367]
      - [7.0, -0.016, 0.367]
      - [7.5, 0.196, 0.367]
      - [8.0, 0.085, 0.367]
      - [8.5, 0.102, 0.367]
      - [9.0, -0.063, 0.367]
      - [9.5, 0.143, 0.367]
      - [10.0, 0.534, 0.367]
      - [10.5, -0.284, 0.367]
      - [11.0, -0.185, 0.367]
      - [11.5, 0.292, 0.367]
      - [12.0, -0.587, 0.367]
      - [12.5, 0.102, 0.367]
      - [13.0, 0.113, 0.367]
      - [13.5, -0.014, 0.367]
      - [14.0, -0.726, 0.367]
      - [14.5, 0.535, 0.367]
      - [15.0, -0.65, 0.367]
      - [15.5, 0.008, 0.367]
      - [16.0, -0.28, 0.367]
reproduce:
  command: "python3 findings/code/tic-220598107-eclipse/analyze.py"
  files:
    - path: findings/code/tic-220598107-eclipse/analyze.py
      label: "Event check, difference-image source fit, pixel light curves, trapezoid fit, period exclusion"
    - path: findings/code/tic-220598107-eclipse/results.json
      label: "Every number quoted on this page"
    - path: findings/code/tic-220598107-eclipse/plot_points.json
      label: "Unbinned plot points (hours, % change)"
  repo: null
  data_inputs: "MAST: TESS-SPOC FFI LCs for TIC 220598108 (S4, S30, S31), QLP S97 LC, TESSCut 15×15 S30; Gaia DR3 via ESA TAP"

credit:
  observed_by: "NASA TESS (FFI); TESS-SPOC and QLP light-curve pipelines"
  measured_by: "minimumnz with Claude (AI-assisted analysis)"
  found_by: "minimumnz with Claude (AI-assisted analysis)"

data:
  survey: "TESS full-frame images; Gaia DR3/DR4"
  release: "TESS-SPOC HLSP v1 (S4, S30, S31); QLP HLSP v01 (S97); TESSCut; Gaia DR3, DR4"
  usage_rules: "Public NASA/ESA archives; no restrictions on republishing derived values"

known_check:
  date: "2026-12-10"
  sources:
    - "VSX (VizieR B/vsx/vsx, 20″): none [sanity: 481 within 2.5°]"
    - "ASAS-SN variables (II/366/catv2021, 20″): none [sanity: 63 within 2.5°]"
    - "Gaia DR3 vari_classifier + vari_eclipsing_binary (I/358, 20″): none [sanity: 1275 / 56 within 2.5°]"
    - "Gaia DR4 vari_eclipsing_binary, vari_classifier_result, vari_planetary_transit, vari_short_timescale, vari_rotation_modulation: none; phot_variable_flag = NON_VARIABLE [sanity: known EB Gaia DR3 4835331910493895680 returned at P = 1.5913 d]"
    - "Gaia DR4 nss_two_body_orbit: none for the M dwarf (the bright K dwarf TIC 220598108 does have an orbital solution, unrelated)"
    - "TESS EB catalogue, 2-min targets (J/ApJS/258/16): none [sanity: 2 within 2.5°]"
    - "ExoFOP TOI list (8,184 lines) and CTOI list; ExoFOP target page for TIC 220598108: no TOI/CTOI"
    - "ATLAS variables (J/AJ/156/241): field outside coverage (Dec > −30° only), not a test"
    - "SIMBAD (simbad.cfa.harvard.edu TAP, 30″): none [sanity: Sirius and Vega returned; CDS main site and simbad.harvard.edu were failing on the check date]"
    - "NED (30″): only untyped WISE detections of these stars (WISEA J035515.33-441325.6 = the M dwarf), no classified object"
    - "Literature (Skydex checker, OpenAlex/arXiv exact phrase, re-run 2026-12-11): 0 works for TIC 220598107, TIC 220598108 or Gaia 4835648428107203200 [sanity: KIC 8462852 returned 423]. This is a name search; a paper could still discuss the star without naming it"
    - "Gaia DR4 vari_summary: TIMED OUT; Gaia DR4 epoch photometry: UNAVAILABLE (server DB error on 2026-12-10, and still HTTP 500 when retried on 2026-12-11 while Gaia TAP answered normally)"
  result: "No prior record of variability or eclipses for Gaia DR3 4835648428107203200 / TIC 220598107 in the sources that worked; Gaia DR4 epoch photometry and vari_summary could not be checked. A name search of the literature (OpenAlex/arXiv) found nothing."

reported_to: "not yet"
---

## Evidence
- **The event is real and astrophysical.** A 1.29 ± 0.07% dip in the SPOC PDCSAP light curve of TIC 220598108 at BTJD 2138.199. It is also in SAP flux and in the independent QLP reduction (1.33% in QLP's raw flux; 0.61% in its spline-detrended flux, whose spline absorbs part of a 6.5-h dip). There are no quality flags within ±1 d, and the spacecraft pointing (POS_CORR) is unchanged (0.6σ and 0.3σ).
- **Only this star dims** (from the field search; not reproduced by the attached script). Among 325 stars with SPOC light curves on the same camera and CCD in Sector 30, it is the only one with a dip at that time (z = 21.7). The next strongest are 37′ or more away and are ordinary variables.
- **The light comes from the faint neighbour.** The flux-weighted centroid moves 13.8σ during the dip. The out−in TESSCut difference image is fit with the bright star's own PRF shifted to each Gaia DR3 star within 60″. At the neighbour's position χ² = 45.7 for ~47 dof, Δχ² = +1.1 from the free best fit. At the bright star χ² = 351 (Δχ² = +307).
- **Pixel light curves agree.** The pixel holding the neighbour dips 1.9%, the pixel on the far side of the bright star dips 0.1%, and the sky-corner pixels stay flat (−0.03%).
- **The search and checks were tested** (field-search pipeline, not attached). The search (BLS on 490 TESS-SPOC light curves in a 4°×2° field at RA 58–62°, Dec −46 to −44°, plus an inverted-flux control) recovered all four known EBs in the field at their catalogued periods. Every known-object lookup was run against a known object as a sanity check, as listed in `known_check`.

## Measured
- Mid-eclipse: BTJD 2138.1989 ± 0.0033 (BJD 2459138.1989).
- Total duration T14 = 0.271 ± 0.013 d. Flat-bottom duration T23 = 0.059 ± 0.018 d, so the shape is close to a V (possibly grazing).
- Depth in the TIC 220598108 SPOC aperture: 1.29 ± 0.07%. Difference-image amplitude: 1.19% of the bright star's flux.
- The neighbour: Gaia DR3 4835648428107203200 at RA 58.8138646, Dec −44.2237881 (ICRS, epoch 2016.0). G = 17.36, BP−RP = 2.18, ϖ = 1.815 ± 0.059 mas, RUWE 0.99. TIC 220598107, Tmag 16.30.

## Inferred
- **Depth on the M dwarf ≈ 31% (roughly 25–45%).** This is the 1.19% amplitude divided by the TESS-band flux ratio 10^(−0.4·(16.30−12.77)) = 0.0387, using TIC magnitudes. The range covers the uncertainty in band conversion and the PRF model.
- **The companion is a star.** For a primary with R ≈ 0.52 R☉ (TIC), a ≥25% eclipse needs a companion of R ≳ 0.26 R☉ (non-grazing), which is an M dwarf, not a planet or brown dwarf. The near-V shape allows a grazing geometry, which would need a larger companion.
- **Period > 31.8 d**, from no repeat in any covered TESS data (SPOC S4, S30, S31; QLP S97), and most allowed periods are above 92 d: weighting uniformly in log P, 26% of the 31.8–92 d range is still allowed, against 79% of 92–1000 d. A central eclipse of two M dwarfs (M ≈ 0.8 M☉ total, R₁+R₂ ≈ 0.8 R☉, circular orbit) lasting 6.5 h implies P ≈ 72 d, and longer if grazing. Eccentric orbits relax this.
- **Distance ~550 pc** (1/ϖ). The absolute magnitude M_G ≈ 8.6 matches an early-M main-sequence primary.

## Confidence
- **High (computed)** that the dip is real and comes from Gaia DR3 4835648428107203200. The Δχ² values and the per-pixel checks above are computed.
- **Judgment call** that this is an eclipsing binary rather than another kind of single dimming event. The 6.5 h, V-shaped, 31% dip on a main-sequence M dwarf has no other ordinary explanation we know of. There is only one event.

## Left out
- A ~1% "dip" at the start of a Sector 97 segment (BTJD ~3979.0). It is common-mode: the sky-corner pixels drop ~6% with it, so it is scattered light, not a second eclipse.
- A dip-then-spike at BTJD 2156.4 in QLP Sector 31 (data-gap edge; the SPOC data drops those cadences).
- The field-wide BLS "candidates" with P ≈ 12–15.5 d (TESS orbital systematics).

## Open questions
- **The period.** Gaia DR4 epoch photometry could not be retrieved on the check date and may contain in-eclipse points. Ground-based time series that resolve the 18.8″ pair (ATLAS South, DECam/DES epochs, LCO) could also find more eclipses.
- **Whether there is a secondary eclipse**, and the companion's mass and size: radial velocities for the M dwarf would settle this.

## Reproduce
`python3 findings/code/tic-220598107-eclipse/analyze.py` (needs numpy, scipy, astropy, astroquery, requests). It downloads all inputs from MAST and the ESA Gaia TAP and writes `results.json` and `plot_points.json`. Last run 2026-12-11 from a fresh copy with astropy 8.0.3, astroquery 0.4.12, and lightkurve 2.6.0 for the field search.

## Corrections
