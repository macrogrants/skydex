---
id: tyc-3549-277-1-mass-mismatch
name: "TYC 3549-277-1"
short_description: "A pulsing star in Draco whose unseen partner seems to weigh two different amounts"
claim: "For the gamma Doradus pulsator TYC 3549-277-1 (Gaia DR4 2133676466313603968, G = 10.2), the Gaia DR4 velocity orbit (P = 917 d, K1 = 5.43 +/- 0.38 km/s) implies a ~0.45 Msun companion, while the DR4 photocentre orbit (P = 920 d, a0 = 1.215 +/- 0.012 mas) implies ~0.25 Msun if the companion is dark, and the star's G-Ks colour leaves no room for a luminous 0.45 Msun star; TESS pulse timing over 11 sectors gives an orbit 0.61 +/- 0.35 times the velocity-sized one. We flag the mass mismatch as a candidate, unexplained, and note a co-moving red-dwarf pair 15.7 arcsec away."
claim_type: new discovery
kind: binary-companion-mass-discrepancy-candidate
uat:
  - "Astrometric binary stars"
  - "Spectroscopic binary stars"
  - "Gamma Doradus variable stars"
  - "Multiple stars"
moving: false
discoverer: "Derek Gathright (@derek), with Claude (Anthropic)"
discovered_date: "2026-12-20"
viewer: data-plot
images:
  cutout: "findings/assets/tyc-3549-277-1-mass-mismatch/cutout.webp"
  cutout_label: "DSS2 colour (N up, E left)"
  fov_arcsec: 180
  survey: dss2
  blink_surveys: ["dss2", "ps1"]
  scale_label: "3' (~50,000 AU at 281 pc)"
  figure: null
  figure_caption: null
coords:
  ra_deg: 285.3360576
  dec_deg: 50.5971362
  epoch_mjd: null
identifiers:
  - "Gaia DR4 2133676466313603968"
  - "Gaia DR3 2133676466313603968"
  - "TYC 3549-277-1"
  - "TIC 279919473"
  - "KIC 12051816"
summary_rows:
  - label: period (DR4 orbital / RV)
    value: "919.7 d / 916.9 d"
    dim: "e 0.32 / 0.31"
  - label: companion mass from RV (K1 5.43 km/s)
    value: "~0.45 Msun"
    dim: "Gaia nss_masses 0.41-0.49"
  - label: companion mass from photocentre (dark)
    value: "~0.25 Msun"
    dim: "a0 1.215 +/- 0.012 mas"
  - label: pulse-timing orbit scale
    value: "0.61 +/- 0.35"
    dim: "1 = RV-sized orbit"
  - label: distance
    value: "281 pc"
    dim: "DR4 parallax 3.562 +/- 0.007 mas"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (periastron = 0; DR4 RV orbit, t_periastron counted from J2017.5)"
    y_label: "Pulse arrival delay (s)"
    y_ref: 0
    series:
      - label: "TESS pulse delays, one point per sector (modes 2.457 c/d + harmonic)"
        points: [[0.8319,5.1,158.4],[0.8607,183.3,129.4],[0.1885,250.3,168.8],[0.6353,-276.1,95.2],[0.9905,8.1,120.1],[0.015,-228.1,122.2],[0.0461,118.0,90.3],[0.6092,-116.0,71.4],[0.6407,-246.5,76.4],[0.7888,230.5,92.8],[0.8492,-3.6,60.5]]
      - label: "Expected from the Gaia RV orbit (~0.45 Msun partner)"
        points: [[0.0,150.3],[0.01,148.4],[0.02,144.8],[0.03,139.5],[0.04,132.6],[0.05,124.3],[0.06,114.7],[0.07,103.9],[0.08,92.2],[0.09,79.7],[0.1,66.5],[0.11,52.7],[0.12,38.6],[0.13,24.3],[0.14,9.8],[0.15,-4.8],[0.16,-19.3],[0.17,-33.8],[0.18,-48.1],[0.19,-62.1],[0.2,-75.9],[0.21,-89.4],[0.22,-102.6],[0.23,-115.4],[0.24,-127.8],[0.25,-139.8],[0.26,-151.4],[0.27,-162.6],[0.28,-173.3],[0.29,-183.5],[0.3,-193.2],[0.31,-202.5],[0.32,-211.3],[0.33,-219.5],[0.34,-227.3],[0.35,-234.6],[0.36,-241.4],[0.37,-247.7],[0.38,-253.5],[0.39,-258.8],[0.4,-263.6],[0.41,-267.8],[0.42,-271.6],[0.43,-274.9],[0.44,-277.6],[0.45,-279.9],[0.46,-281.6],[0.47,-282.8],[0.48,-283.6],[0.49,-283.8],[0.5,-283.5],[0.51,-282.8],[0.52,-281.5],[0.53,-279.7],[0.54,-277.4],[0.55,-274.7],[0.56,-271.4],[0.57,-267.6],[0.58,-263.4],[0.59,-258.7],[0.6,-253.4],[0.61,-247.7],[0.62,-241.5],[0.63,-234.8],[0.64,-227.7],[0.65,-220.0],[0.66,-211.9],[0.67,-203.4],[0.68,-194.4],[0.69,-184.9],[0.7,-175.0],[0.71,-164.6],[0.72,-153.8],[0.73,-142.6],[0.74,-131.0],[0.75,-119.1],[0.76,-106.7],[0.77,-94.0],[0.78,-81.0],[0.79,-67.8],[0.8,-54.2],[0.81,-40.5],[0.82,-26.5],[0.83,-12.5],[0.84,1.6],[0.85,15.7],[0.86,29.7],[0.87,43.5],[0.88,57.1],[0.89,70.3],[0.9,82.9],[0.91,95.0],[0.92,106.2],[0.93,116.5],[0.94,125.7],[0.95,133.7],[0.96,140.3],[0.97,145.3],[0.98,148.7],[0.99,150.4],[1.0,150.3]]
      - label: "Expected for an orbit 0.6 times as large (~0.25 Msun partner)"
        points: [[0.0,90.2],[0.01,89.1],[0.02,86.9],[0.03,83.7],[0.04,79.6],[0.05,74.6],[0.06,68.8],[0.07,62.4],[0.08,55.3],[0.09,47.8],[0.1,39.9],[0.11,31.6],[0.12,23.2],[0.13,14.6],[0.14,5.9],[0.15,-2.9],[0.16,-11.6],[0.17,-20.3],[0.18,-28.8],[0.19,-37.3],[0.2,-45.6],[0.21,-53.7],[0.22,-61.6],[0.23,-69.3],[0.24,-76.7],[0.25,-83.9],[0.26,-90.9],[0.27,-97.5],[0.28,-104.0],[0.29,-110.1],[0.3,-115.9],[0.31,-121.5],[0.32,-126.8],[0.33,-131.7],[0.34,-136.4],[0.35,-140.8],[0.36,-144.9],[0.37,-148.6],[0.38,-152.1],[0.39,-155.3],[0.4,-158.1],[0.41,-160.7],[0.42,-163.0],[0.43,-164.9],[0.44,-166.6],[0.45,-167.9],[0.46,-169.0],[0.47,-169.7],[0.48,-170.1],[0.49,-170.3],[0.5,-170.1],[0.51,-169.7],[0.52,-168.9],[0.53,-167.8],[0.54,-166.5],[0.55,-164.8],[0.56,-162.8],[0.57,-160.6],[0.58,-158.0],[0.59,-155.2],[0.6,-152.1],[0.61,-148.6],[0.62,-144.9],[0.63,-140.9],[0.64,-136.6],[0.65,-132.0],[0.66,-127.2],[0.67,-122.0],[0.68,-116.6],[0.69,-110.9],[0.7,-105.0],[0.71,-98.8],[0.72,-92.3],[0.73,-85.6],[0.74,-78.6],[0.75,-71.4],[0.76,-64.0],[0.77,-56.4],[0.78,-48.6],[0.79,-40.7],[0.8,-32.5],[0.81,-24.3],[0.82,-15.9],[0.83,-7.5],[0.84,1.0],[0.85,9.4],[0.86,17.8],[0.87,26.1],[0.88,34.3],[0.89,42.2],[0.9,49.8],[0.91,57.0],[0.92,63.7],[0.93,69.9],[0.94,75.4],[0.95,80.2],[0.96,84.2],[0.97,87.2],[0.98,89.2],[0.99,90.2],[1.0,90.2]]
reproduce:
  command: "python3 findings/code/tyc-3549-277-1-mass-mismatch/hunt_code.py"
  files:
    - path: findings/code/tyc-3549-277-1-mass-mismatch/hunt_code.py
      label: "Hunt cells in order: random patch, oddness score, Gaia DR3/DR4 queries, TESS light curves and box search with flipped control"
    - path: findings/code/tyc-3549-277-1-mass-mismatch/dig_deeper_code.py
      label: "Pulse timing fit against the DR4 orbit, and the colour test with Mamajek dwarf colours"
    - path: findings/code/tyc-3549-277-1-mass-mismatch/dig_deeper_round2_code.py
      label: "Gaia DR4 per-transit RVS spectra check and the co-moving red-dwarf pair"
    - path: findings/code/tyc-3549-277-1-mass-mismatch/delays_clean.csv
      label: "Per-sector pulse phases and arrival delays for the two modes used"
    - path: findings/code/tyc-3549-277-1-mass-mismatch/colour_test.csv
      label: "Predicted G-Ks for a normal-star or hot-subdwarf partner against the observed colour"
    - path: findings/code/tyc-3549-277-1-mass-mismatch/rvs_epoch_shifts.csv
      label: "Relative velocity of each Gaia DR4 RVS transit spectrum"
    - path: findings/code/tyc-3549-277-1-mass-mismatch/wide_companions.csv
      label: "Gaia DR4 astrometry of the star and the co-moving red-dwarf pair"
    - path: findings/code/tyc-3549-277-1-mass-mismatch/oddness_scores_all679.csv
      label: "Oddness scores for all 679 Gaia stars (G < 15) in the searched patch"
  repo: null
  data_inputs: "ESA Gaia TAP (gaiadr3.gaia_source, nss tables; gaiadr4.nss_two_body_orbit, nss_masses, rvs_two_body_orbit, all_source_rvs, dr3_neighbourhood) and ESA Gaia data server EPOCH_SPECTRUM_RVS; MAST TESS-SPOC FFI light curves, sectors 14, 15, 26, 41, 53, 54, 55, 74, 75, 80, 82; 2MASS Ks; Mamajek dwarf colour table"

credit:
  observed_by: "ESA Gaia / DPAC; NASA TESS; 2MASS"
  measured_by: "Gaia DPAC (orbits and masses); Derek Gathright with Claude (pulse timing, colour test, archival checks)"
  found_by: "Derek Gathright (@derek), with Claude (Anthropic)"
data:
  survey: "Gaia DR4 + TESS"
  release: "Gaia DR4 (Dec 2026); TESS-SPOC FFI light curves"
  usage_rules: "Public non-embargoed archival data"
known_check:
  date: "2026-12-20"
  sources:
    - "Skydex repo grep (Gaia id, TIC, TYC, KIC)"
    - "arXiv, OpenAlex and Zenodo by Gaia id, TYC, TIC and KIC names"
    - "ExoFOP-TESS TOI and CTOI lists, NASA Exoplanet Archive"
    - "VSX (CfA VizieR mirror), WDS, Gaia DR3 vari_classifier_result"
    - "Web search"
  result: "The star is a known variable (VSX: DSCT|GDOR|SXPHE; Gaia DR3 classifier: DSCT|GDOR) and Gaia DR3 already flagged an acceleration solution (Acceleration9, RUWE 2.95); no paper, Skydex entry or catalogue discusses its DR4 orbit or companion mass. Not in WDS, no TOI or CTOI. NED lists the star's own WISE source (WISEA J190120.65+503549.8) as extragalactic, which is a catalogue mix-up, not a separate object. CDS SIMBAD returned 'page unavailable' and the CfA SIMBAD mirror gave no answer, so SIMBAD could not be checked. LAMOST and APOGEE could not be checked (VizieR table ids unclear). GALEX never observed this spot."

reported_to: "Star Hunter (starhunter.fun results/40), 2026-12-20"
---

## Plain-language summary
Gaia sees this pulsing star in Draco circle an unseen partner every 920 days, but its two ways of weighing that partner disagree: the star's speed says about half a Sun, its side-to-side wobble says about a quarter. A normal half-Sun star would also change the star's colour, and it doesn't.

## Introduction
Gaia DR4 gives both a photocentre orbit and a velocity orbit for many binaries, and the two should give one companion mass. TYC 3549-277-1 scored highest of 679 stars (24.2 against 19.0 for the next) in a random 1-degree patch searched for unusual Gaia properties.

## Methods
We compared the DR4 Orbital solution (a0, i 130.2 deg) with the DR4 RV orbit (K1) for a 1.34 Msun primary, tested a luminous partner with dereddened G-Ks against Mamajek dwarf colours, and timed the star's gamma Doradus pulsations (2.457 c/d mode and its harmonic) sector by sector across 11 TESS sectors. We checked the 29 DR4 RVS transit spectra for consistency and ran a box search on the pulsation-removed light curve against its flipped copy.

## Results
The RV orbit gives m2 ~ 0.45 Msun (Gaia nss_masses 0.41-0.49); the photocentre gives 0.25 Msun if the partner is dark, or 1.07 Msun if it is a bright normal star, which the colour rules out (G-Ks 0.759 observed, 0.760 for a single F1V, 0.80-0.84 with a luminous partner). Pulse timing gives an orbit 0.61 +/- 0.35 times the RV-sized one (about 0.10-0.43 Msun), leaning to the smaller orbit. The RVS spectra agree to 1.16 km/s apart from one outlier that Gaia appears to have excluded, and the box search finds nothing (36.1 d, 1.01 times the flipped peak).

| Measurement | Partner mass |
| --- | --- |
| RV swing (Gaia DR4) | 0.41-0.49 Msun |
| Photocentre, dark partner | ~0.25 Msun |
| Pulse timing | 0.10-0.43 Msun |

## Discussion
Broad lines (vbroad 86 km/s) may inflate Gaia's RV amplitude, an unresolved third star could dilute the photocentre, and the timing agrees with the small orbit only if DR4's t_periastron is counted from J2017.5 (with J2016.0 the fit is -1.13 +/- 0.63). Two red dwarfs (Gaia DR4 2133676466310968832 and 2133676462015612800, 103 AU apart) share the star's parallax and motion within 1.1-1.2 km/s at 15.7 arcsec (~4,400 AU), so this is likely a four-star system. High-resolution spectra at the RV extremes would settle the true K1 and the companion mass.
