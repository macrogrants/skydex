---
id: iras-planet-nine-source-stayed-put
name: The 1983 IRAS "Planet Nine" source stayed put
short_description: The IRAS half of the IRAS-AKARI Planet Nine candidate did not move in 1983 and is galaxy light, not a planet
subtitle: IRAS FSC F02211-4844 = 2MASX J02230106-4830402, probably blended with 2MASX J02224707-4830591 · at the same position in July and in late August 1983, nothing where a 500 au body would be · predicted S60 0.24-0.32 Jy vs 0.24 observed · any orbit needs i >= 57 deg, beyond all 100,000 Planet Nine reference orbits
claim: The far-infrared source IRAS FSC F02211-4844, the 1983 half of the IRAS-AKARI Planet Nine candidate of Phan et al. (2025, PASA 42, e064), is stationary. Fits to the individual IRAS 60 um scans find it at the catalogue position on 1983 July 9-10 (0.33 +/- 0.04 Jy) and on August 28-September 1 (0.21 +/- 0.07 Jy; 0.57 +/- 0.13 Jy at 100 um), when a body at 500 au would have been 5.3 arcmin away, where the measured flux is -0.04 +/- 0.07 Jy. A fixed source fits better than a moving body at 200-1500 au by delta chi2 = 36-42 at 60 um and 25-50 at 100 um (calibrated by injection at 500 au only, where none of 20 injected moving bodies reaches the observed value; three 60 um crossings carry most of the 60 um result). The source is the star-forming galaxy 2MASX J02230106-4830402 (33 arcsec away; 0.2% chance alignment), probably blended with 2MASX J02224707-4830591; their WISE 22 um fluxes predict 0.16 Jy (first galaxy) and 0.24-0.32 Jy (both) against 0.24 +/- 0.04 Jy observed. Any orbit through the position needs 57.2 <= i <= 122.8 deg, outside all 100,000 Brown & Batygin (2021) reference orbits.
claim_type: refutation (identification of the source behind a published candidate)
kind: planet-nine-candidate-audit
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-12'
viewer: figure
coords:
  ra_deg: 35.740746
  dec_deg: -48.512474
identifiers:
- IRAS F02211-4844
- AKARI-MUSL J0220440-491247
- 2MASX J02230106-4830402
- 2MASX J02224707-4830591
- WISEA J022301.05-483040.5
- IRAS F02211-4852
- arXiv:2504.17288
- doi:10.1017/pasa.2025.10024
- doi:10.5281/zenodo.25126517
images:
  figure: findings/assets/iras-planet-nine-source-stayed-put/figure.webp
  figure_caption: '(a) The IRAS FSC error ellipse of F02211-4844 (blue) with the two 2MASX galaxies A and B on its cross-scan axis, inside one 60 um detector footprint (dotted); diamond and square: flux-weighted centroids for the two measured 22 um ratios; cross: the faint nearest-neighbour WISE source of an earlier catalogue match. (b) Mean 60 um scan profiles through the FSC position on June 26, July 9-10 and August 28-September 1 1983 (traces offset; grey bands 1 sigma); triangles mark where a body at 500 or 1000 au would lie if it was at the FSC position on July 9-10. (c) Inclinations of the 100,000 Brown & Batygin (2021) Planet Nine reference orbits against the range (57.2-122.8 deg) any orbit through the IRAS position needs.'
summary_rows:
- label: stationarity (60 um scans)
  value: 0.33 +/- 0.04 Jy on Jul 9-10, 0.21 +/- 0.07 Jy on Aug 28-Sep 1, at the FSC position
  dim: June 26 alone is 0.11 +/- 0.07 Jy (not a detection); 100 um gives 0.52 +/- 0.20, 0.72 +/- 0.19, 0.57 +/- 0.13 Jy on the three dates
- label: where a 500 au body would be
  value: -0.04 +/- 0.07 Jy, 5.3 arcmin down-scan in Aug-Sep
  dim: a body would give about 0.26 Jy there and nothing at the FSC position
- label: fixed vs moving
  value: delta chi2 = 36-42 for 200-1500 au
  dim: calibrated on the same scans at 500 au only (0 of 20 injected bodies reach the observed value, below 14% at 95% by counting); no source -18 to -0.4, injected fixed +31 to +95, injected 500 au body -85 to -27, observed +40; leaving out any one August-September crossing gives 25-35, all three gives 3
- label: counterpart
  value: 2MASX J02230106-4830402 (W4 6.90) at 33 arcsec; chance 0.2%
  dim: second galaxy 2MASX J02224707-4830591 at 107 arcsec on the cross-scan axis, same redshift (z = 0.066); its contribution is probable, not shown (1.4 sigma in the scans)
- label: flux test
  value: 0.16 Jy (first galaxy), 0.24-0.32 Jy (both) predicted vs 0.24 +/- 0.04 Jy
  dim: 60/22 um ratio from 22 um-selected galaxies within 7 deg (22 sources, 3 limits); out-of-sample check on IRAS F02211-4852, 0.17 predicted vs 0.16 observed
- label: AKARI six-month shift
  value: 14.4-10.6 arcmin at 500-700 au
  dim: the claim assumed 55 arcsec (first noted by A. T. Mat 2026)
- label: Planet Nine orbit
  value: needs 57.2 <= i <= 122.8 deg
  dim: 0 of 100,000 Brown & Batygin (2021) reference orbits (max 46.8 deg); remark first made by M. Brown
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'IRSA SCANPI per-scan profiles at the two FSC positions; IRSA TAP (irasfsc, allwise_p3as_psd, fp_xsc, akari_fis); AKARI FIS WIDE-S map tile l004.36_b-55.00; NED TAP; VizieR II/338; the Brown & Batygin (2021) reference population (Caltech Data 8fjad-x7y61); astropy ephemerides. Code and result files are in the Zenodo deposit doi:10.5281/zenodo.25126517.'
credit:
  observed_by: IRAS (NASA/NIVR/SERC, 1983); AKARI (JAXA, 2006) via Phan et al. (2025); WISE/AllWISE and 2MASS via NASA/IPAC IRSA
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'Candidate proposed by T. L. Phan et al. (2025). New here: the per-scan stationarity test, the identification of the two galaxies with a flux test, and the test of the neighbouring FSC source. Earlier: M. Brown (press, 2025) noted the orbit is highly inclined and not Planet Nine; the Bluesky user astrafoxen (2025-04-26) concluded the source is a galaxy, through the Abrahamyan et al. (2015) catalogue match to a faint WISE source that cannot supply the flux; A. T. Mat (Zenodo, 2026) found no optical counterpart in NSC DR2 and noted the AKARI and IRAS parallax inconsistencies, confirmed here.'
data:
  survey: IRAS survey scans (SCANPI) and Faint Source Catalog; AllWISE; 2MASS XSC; AKARI FIS all-sky maps
  release: IRAS FSC v2 (1992); AllWISE (2013); 2MASS (2003); AKARI FIS maps (2015)
  usage_rules: Public NASA/IPAC and JAXA data
known_check:
  date: '2026-12-12'
  sources:
  - 'arXiv API and OpenAlex citations of Phan et al. 2025 (PASA 42 e064, 13 citing works): no refereed rebuttal'
  - 'A. T. Mat 2026, Zenodo 10.5281/zenodo.24245913: NSC DR2 non-detection along all orbits; notes give the AKARI 10.5-14.8 arcmin and IRAS-window 5.0-6.9 arcmin parallax shifts and unbound orbits beyond about 600-700 au. Credited; numbers agree. No galaxy identification and no scan test.'
  - 'astrafoxen, Bluesky thread 2025-04-26: declination said to be outside the Planet Nine range (it is inside the 2018 declination range of the Brown & Batygin reference population, -52.7 to +56.5 deg; the valid form is ecliptic latitude, -57.3 deg against a population maximum of 42.2 deg); IRAS source "matches a known infrared-bright galaxy" per the Abrahamyan et al. (2015) IRAS-WISE match. That match is WISE J022258.01-483043.7 (W1 15.8, undetected in W3/W4), which cannot emit 0.24 Jy at 60 um. The conclusion was right; the emitting galaxies are identified here.'
  - 'M. Brown via Astronomy (Vigil 2025, 2025-05-13): highly inclined, mildly retrograde orbit, not Planet Nine. Quantified here against the full reference population.'
  - 'K. L. Brown 2026, Zenodo 10.5281/zenodo.21726213: recovery-strategy proposal, no test of the source.'
  - 'Sedgwick & Serjeant 2022 (MNRAS 515, 4828) and Chen et al. 2025 (PASA 42 e061): other IRAS/AKARI searches, not this object.'
  - 'Skydex search for IRAS / AKARI / Planet Nine entries'
  result: 'The per-scan stationarity test and the identification of the galaxies behind IRAS F02211-4844 are not in any source checked. The kinematic objections are prior (Mat 2026; Brown, press) and are confirmed here.'
reported_to: not applicable (refutation); Zenodo preprint doi:10.5281/zenodo.25126517
---

## Evidence
- Stationarity: 12 IRAS 60 um detector crossings (3 on June 26, 6 on July 9-10, 1 on August 28, 2 on September 1 1983). A point source fitted at the FSC position has 0.26 +/- 0.03 Jy overall; 0.33 +/- 0.04 Jy in July and 0.21 +/- 0.07 Jy in August-September. A body at 500 au that was there in July would be 5.3 arcmin down-scan by September 1; the flux there is -0.04 +/- 0.07 Jy. The 14 crossings at 100 um give 0.57 +/- 0.13 Jy at the FSC position in August-September.
- Fixed against moving: replacing the fixed source by a body on the IRAS-AKARI great circle (free flux and passage time) makes the fit worse by delta chi2 = 36-42 at 200-1500 au. The in-scan sign convention is fixed empirically (other FSC sources in the scan tracks: stacked S/N 5.8 with the adopted sign, 1.1 reversed); with the motion reversed the fixed source is still preferred by 33-50. Calibration at 500 au only: on the same scans at 20 displaced positions the statistic is -18 to -0.4 with no source, +31 to +95 with an injected fixed source and -85 to -27 with an injected 500 au body; observed +40; leaving out any one August-September crossing gives 25-35, all three gives 3.
- Counterpart: 2MASX J02230106-4830402 (W4 = 6.90) lies 33 arcsec from the FSC position; 1,076 sources that bright lie within 7 deg, so a chance alignment has probability 0.2%. 2MASX J02224707-4830591 lies 107 arcsec away on the other side, along the cross-scan axis, inside the same detector footprint; NED gives z = 0.0665 (spectroscopic) and 0.066 (photometric) for the two.
- Flux: the 60/22 um ratio of 22 um-selected galaxies in the field (Kaplan-Meier median 11.2) predicts 0.16 (0.11-0.23) Jy for the first galaxy and 0.24-0.32 Jy for both, against 0.24 +/- 0.04 Jy. The same ratio predicts 0.17 (0.12-0.25) Jy for the neighbouring source IRAS F02211-4852, observed at 0.16 Jy.
- Orbit: the heliocentric ecliptic latitude of -57.2 deg forces 57.2 <= i <= 122.8 deg for any orbit through the position.

## Measured
- IRAS FSC F02211-4844: S60 = 0.240 Jy (16%), S100 = 0.516 Jy, ellipse 18 x 7 arcsec, PA 79 deg.
- Scan fits at the FSC position: 0.11 +/- 0.07 (June 26), 0.33 +/- 0.04 (July 9-10), 0.21 +/- 0.07 Jy (August 28-September 1) at 60 um; 0.52 +/- 0.20, 0.72 +/- 0.19, 0.57 +/- 0.13 Jy at 100 um.
- Two-galaxy fit to the scans: 0.22 +/- 0.03 Jy (first galaxy), 0.07 +/- 0.05 Jy (second).
- IRAS F02211-4852 (8.0 arcmin away at PA 179 deg): 0.14 +/- 0.04 Jy in 12 scans, consistent with constant across the three dates (a weak test: 1.6, 1.7 and 3.6 sigma by date).
- AKARI 90 um map at the galaxies: 0.08 Jy against a pair noise of 0.078 Jy (not detected, 1.1 sigma).

## Inferred
- The IRAS source is galaxy light: mostly the first galaxy, probably with a contribution from the second.
- The IRAS-AKARI pair has no surviving second epoch; even as one body it could not be the Brown & Batygin Planet Nine (0 of 100,000 reference orbits reach i >= 57.2 deg; maximum 46.8 deg).

## Confidence
High for the first galaxy as the main source; stationarity rests mainly on three 60 um crossings in August-September (supported by the 100 um scans, which are noisier and include one anomalous crossing discussed in the paper). The second galaxy's contribution is probable only: it is 1.4 sigma in the scans, and the first galaxy alone is predicted about 1 sigma below the observed flux. The three 60 um date groups are consistent with a constant flux only at p = 0.02, because June 26 is low; we have no explanation beyond noise. The 60/22 um ratio is extrapolated 0.3-1.1 mag fainter than its calibrators. Agreement between AI systems used in the analysis is not independent confirmation.

## Left out
- The source is not detected in the AKARI 90 um map (1.1 sigma), 2.7 sigma below a simple scaling of its IRAS fluxes; 1 of 18 comparable FSC galaxies on the same map is as faint. It is expected below the AKARI catalogue limits, so the absence is not evidence of motion, but the map neither confirms nor contradicts the galaxies.
- Resolution-enhanced IRAS maps (HIRES) were not made; the per-scan AKARI-MUSL positions are not public.
- The fixed-against-moving statistic is calibrated by injection at 500 au only; at 200, 1000 and 1500 au the delta chi2 values are uncalibrated. The statistic for a moving body added to the fixed sources is not calibrated on source-free positions (on the unphysical reversed track it gains up to 32), so the scans give no support for an extra mover but set no limit on one.
- A separate NSC DR2 search for distant movers did not cover this field and is not reported in the paper.

## Open questions
- HIRES processing could separate the two galaxies along the cross-scan axis and settle the second galaxy's share.
- The per-scan MUSL data would show what, if anything, was detected on 2006 June 26.

## Reproduce
Code (paper51_scans.py, paper51_blend.py, paper51_akari_map.py, paper51_geometry.py, paper51_make_numbers.py, paper51_figs.py), the saved SCANPI tables, result files and the paper are in the Zenodo deposit: https://doi.org/10.5281/zenodo.25126517. All inputs are public.

## Corrections
