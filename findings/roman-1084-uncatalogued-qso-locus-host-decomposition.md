---
id: roman-1084-uncatalogued-qso-locus-host-decomposition
name: 'Roman 1084 uncatalogued quasar-locus passers: host-galaxy decomposition measurement (PR931 follow-up)'
short_description: 'Host decomposition of the 15 PR931 uncatalogued 1084 passers vs star/galaxy/QSO controls'
claim: 'Two-component (empirical PSF + convolved exponential host) decomposition of Roman L3 stamps for the 15 uncatalogued 1084 passers of PR931 (muse_qsolocus), with the 1 known-QSO pixel passer (1062, gaiaqso z=1.208 label only), 2 known-galaxy and 1 star pixel passer (1049), and 5+5 magnitude-matched master star/galaxy controls as frozen controls: TARGET n=15 usable=15 median fh_F158=0.000 HOST-DETECTED 2, POINT-ONLY 12, EXTENDED-AMBIGUOUS 1, UNRELIABLE 0; STAR_M n=5 usable=5 median fh_F158=0.000 HOST-DETECTED 1, POINT-ONLY 3, EXTENDED-AMBIGUOUS 1, UNRELIABLE 0; GAL_M n=5 usable=5 median fh_F158=0.998 HOST-DETECTED 5, POINT-ONLY 0, EXTENDED-AMBIGUOUS 0, UNRELIABLE 0; QSO_POS n=1 usable=1 median fh_F158=0.428 HOST-DETECTED 1, POINT-ONLY 0, EXTENDED-AMBIGUOUS 0, UNRELIABLE 0; STAR_POS n=1 usable=1 median fh_F158=0.399 HOST-DETECTED 0, POINT-ONLY 0, EXTENDED-AMBIGUOUS 1, UNRELIABLE 0; GAL_POS n=2 usable=2 median fh_F158=0.638 HOST-DETECTED 2, POINT-ONLY 0, EXTENDED-AMBIGUOUS 0, UNRELIABLE 0. Planted point+host recovery on real F158 stamps (fh_true 0-0.50, h 0.12-0.60 arcsec): h=0.12 arcsec: fh_true>=0.25 at >=50% analogue detection; h=0.27 arcsec: fh_true>=0.25 at >=50% analogue detection; h=0.60 arcsec: fh_true>=0.25 at >=50% analogue detection. No redshift is claimed for any target; a POINT-ONLY verdict is an upper limit on host fraction (fh95 in the table), not proof of no host.'
claim_type: measurement
status: candidate
kind: host-decomposition-measurement
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1084-uncatalogued-qso-locus-host-decomposition/fig_fh_by_group.webp
    label: 'F158 host fraction by frozen group with the 0.15 HOST-DETECTED threshold'
  - src: findings/assets/roman-1084-uncatalogued-qso-locus-host-decomposition/fig_growth.webp
    label: 'F158 aperture growth curves (medians) for targets and controls vs empirical PSF stars'
  - src: findings/assets/roman-1084-uncatalogued-qso-locus-host-decomposition/fig_planted.webp
    label: 'Planted point+host recovery: measured fh vs planted fh_true by host scale length'
  - src: findings/assets/roman-1084-uncatalogued-qso-locus-host-decomposition/fig_montage.webp
    label: 'F158 L3 stamps for the 15 targets and the 4 known pixel-passer controls (3.4 arcsec crops)'
  crosshair: false
  fov_arcsec: 6.0
  survey: auto
  blink_surveys: []
  scale_label: 'cutouts in attached panels'
  figure: findings/assets/roman-1084-uncatalogued-qso-locus-host-decomposition/fig_fh_by_group.webp
  figure_caption: 'F158 host fraction by group'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1084
- Roman WFI program 1062
- Roman WFI program 1049
- Follow-up to roman-quasar-locus-point-source-search-limits (PR931)
summary_rows:
- label: Targets measured
  value: '15 uncatalogued PR931 passers (1084) + 1 known QSO, 2 known galaxy, 1 star pixel passers'
  dim: 'groups frozen in dated rules before fitting; see classification table'
- label: F158 verdicts for targets
  value: '2 HOST-DETECTED, 12 POINT-ONLY, 1 EXTENDED-AMBIGUOUS, 0 UNRELIABLE of 15'
  dim: 'median fh_F158 = 0.000; thresholds in rules Section 4'
- label: Planted recovery
  value: 'h=0.12 arcsec: fh_true>=0.25 at >=50% analogue detection; h=0.27 arcsec: fh_true>=0.25 at >=50% analogue detection; h=0.60 arcsec: fh_true>=0.25 at >=50% analogue detection'
  dim: 'fh_true 0/0.10/0.25/0.50 x h 0.12/0.27/0.60 arcsec on real F158 stamps'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1084, 1062 and 1049; data processed and served by the Roman Science Operations Center at STScI (MAST). Sample dispositions from PR931 (muse_qsolocus) read-only.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1084, 1062 and 1049
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: 'See attached scripts and run_all.sh in the attached code bundle; they rebuild every table from the PR931 dispositioned sample (read-only) and public L3/L4 products.'
  data_inputs: 'PR931 dispositioned_pixel_sample.csv (read-only); highz 1084 master (read-only, secondary controls); muse_redcompact cat_links (read-only); L3 coadds range-read, not retained'
---

## What was measured

This is a measurement follow-up to PR931 (roman-quasar-locus-point-source-search-limits), which selected quasar-colour-locus point-like sources and pixel-checked the brightest 120 tier A/B passers (19 pixel passers: 1 known QSO, 2 known galaxies, 1 star, 15 uncatalogued, all 1084 at m158 20.01-20.05). PR931 did not fit point-source/host decompositions. Here, for every target and control, L3 stamps in multiple filters (1084: F106 F129 F158 F184, plus F087 when catalogued; 1062 QSO: F062 F106 F158 F184; 1049 controls: F062 F158) were fit with a frozen two-component model: an empirical PSF (brightest isolated star in the same visit/filter) plus an exponential host of scale length h convolved with that PSF, h on a frozen grid 0.08-0.90 arcsec, fit radius 1.2 arcsec, catalogue neighbours masked. fh is the host fraction of the fitted flux; the classification thresholds (HOST-DETECTED / POINT-ONLY / EXTENDED-AMBIGUOUS) and the planted grid were frozen in the dated rules file before any host fit. No redshift is claimed for any target; the known-QSO control is labelled only by its PR931 gaiaqso catalogue entry.

Groups (frozen): TARGET (15 uncatalogued PR931 passers), QSO_POS (1 known-QSO pixel passer), GAL_POS (2 known-galaxy pixel passers), STAR_POS (1 star pixel passer), and secondary magnitude-matched 1084 master controls STAR_M (5, ext_f158=0) and GAL_M (5, ext_f158>=0.5), selected by the frozen algorithm in the rules (m158 19.8-20.4, isolation, target exclusion) before fitting.

## Population comparison (F158)

TARGET n=15 usable=15 median fh_F158=0.000 HOST-DETECTED 2, POINT-ONLY 12, EXTENDED-AMBIGUOUS 1, UNRELIABLE 0. STAR_M n=5 usable=5 median fh_F158=0.000 HOST-DETECTED 1, POINT-ONLY 3, EXTENDED-AMBIGUOUS 1, UNRELIABLE 0. GAL_M n=5 usable=5 median fh_F158=0.998 HOST-DETECTED 5, POINT-ONLY 0, EXTENDED-AMBIGUOUS 0, UNRELIABLE 0. QSO_POS n=1 usable=1 median fh_F158=0.428 HOST-DETECTED 1, POINT-ONLY 0, EXTENDED-AMBIGUOUS 0, UNRELIABLE 0. STAR_POS n=1 usable=1 median fh_F158=0.399 HOST-DETECTED 0, POINT-ONLY 0, EXTENDED-AMBIGUOUS 1, UNRELIABLE 0. GAL_POS n=2 usable=2 median fh_F158=0.638 HOST-DETECTED 2, POINT-ONLY 0, EXTENDED-AMBIGUOUS 0, UNRELIABLE 0.

The question "are the 15 point-only or host-extended?" is answered by those counts against the star and galaxy control counts: if the galaxy controls are not HOST-DETECTED by this fit, a POINT-ONLY verdict for targets is weak evidence and is stated as such. Growth curves (attached figure) give the model-independent version of the same comparison. One of the five STAR_M controls is also HOST-DETECTED (fh=0.42 at the smallest grid scale length h=0.08 arcsec), so the HOST-DETECTED class has a non-negligible stellar false-positive rate at this signal-to-noise; the two HOST-DETECTED targets should be read with that rate in mind, and one of them (1084_261p72x35y61_79) rests on a single-star PSF stack in F158.

## Planted recovery and limits

Synthetic point+host sources were injected into real F158 stamps (fh_true 0, 0.10, 0.25, 0.50; h_true 0.12, 0.27, 0.60 arcsec; total flux = median target fit flux) at two offsets per stamp and recovered with the identical fit. Detection limit (smallest fh_true with at least 50% analogue HOST-DETECTED, F158-only analogue): h=0.12 arcsec: fh_true>=0.25 at >=50% analogue detection; h=0.27 arcsec: fh_true>=0.25 at >=50% analogue detection; h=0.60 arcsec: fh_true>=0.25 at >=50% analogue detection. Per-cell medians are in the attached planted summary table. Host magnitude limits for POINT-ONLY objects are m_host > m158_cat - 2.5log10(fh95) (listed as ">" values below); for HOST-DETECTED and EXTENDED-AMBIGUOUS objects the table lists the catalogue-anchored host magnitude m158_cat - 2.5log10(fh) (the scale-calibrated fit magnitudes are in the attached classification table; a few visits have unreliable aperture-scale factors and those values should not be used).

## Per-object results (15 PR931 uncatalogued targets)

| id | RA (deg) | Dec (deg) | m158_cat | fh_F158 +/- sigma | fh95 | dchi2_scaled | h_best (arcsec) | m_host or limit | class | other-filter fh |
|---|---|---|---|---|---|---|---|---|---|---|
| 1084_261p72x39y65_9 | 263.855805 | +73.004694 | 20.01 | 0.000 +/- 0.023 | 0.038 | 0 | 0.08 | >23.57 | POINT-ONLY | f129:0.00;f184:0.00;f106:0.00;f087:0.01 |
| 1084_261p72x35y61_11 | 264.783585 | +72.682958 | 20.01 | 0.082 +/- 0.046 | 0.158 | 3 | 0.08 | >22.01 | POINT-ONLY | f184:0.06;f129:0.32;f106:0.91 |
| 1084_261p72x40y62_50 | 263.421675 | +72.822549 | 20.02 | 0.246 +/- 0.052 | 0.332 | 18 | 0.08 | 21.54 | EXTENDED-AMBIGUOUS | f106:0.14;f129:0.10;f184:0.45 |
| 1084_270p72x64y69_57 | 266.427266 | +73.330657 | 20.03 | 0.000 +/- 0.046 | 0.075 | 0 | 0.08 | >22.83 | POINT-ONLY | f106:0.00;f129:0.00;f184:0.24 |
| 1084_270p72x64y65_62 | 266.500486 | +73.028809 | 20.03 | 0.000 +/- 0.071 | 0.117 | 0 | 0.08 | >22.36 | POINT-ONLY | f106:0.00;f129:0.09;f184:0.00 |
| 1084_261p72x37y69_64 | 264.204873 | +73.329660 | 20.03 | 0.000 +/- 0.038 | 0.063 | 0 | 0.08 | >23.03 | POINT-ONLY | f129:0.00;f087:0.16;f106:0.00;f184:0.10 |
| 1084_270p72x66y65_67 | 265.978551 | +73.006801 | 20.03 | 0.386 +/- 0.043 | 0.457 | 58 | 0.08 | 21.06 | HOST-DETECTED | f106:0.57;f129:0.67;f184:0.49 |
| 1084_261p72x35y61_79 | 264.711396 | +72.713148 | 20.04 | 1.000 +/- 0.033 | 1.054 | 47 | 0.90 | 20.04 | HOST-DETECTED | f129:0.20;f184:0.74;f106:0.16 |
| 1084_270p72x65y70_90 | 266.187945 | +73.375494 | 20.04 | 0.088 +/- 0.047 | 0.166 | 3 | 0.08 | >21.99 | POINT-ONLY | f106:0.66;f129:0.20;f184:0.47 |
| 1084_261p72x38y69_91 | 264.126507 | +73.291809 | 20.04 | 0.000 +/- 0.047 | 0.077 | 0 | 0.08 | >22.82 | POINT-ONLY | f106:0.00;f087:0.00;f129:0.00;f184:0.00 |
| 1084_261p72x46y63_94 | 261.914231 | +72.903132 | 20.04 | 0.134 +/- 0.039 | 0.197 | 11 | 0.08 | >21.81 | POINT-ONLY | f106:0.00;f129:0.20;f184:0.32 |
| 1084_261p72x46y63_104 | 262.073237 | +72.917835 | 20.05 | 0.000 +/- 0.042 | 0.069 | 0 | 0.08 | >22.94 | POINT-ONLY | f106:0.16;f129:0.24;f184:0.38 |
| 1084_261p72x35y61_114 | 264.659998 | +72.681057 | 20.05 | 0.000 +/- 0.037 | 0.061 | 0 | 0.08 | >23.09 | POINT-ONLY | f184:0.43;f129:0.11;f106:0.71 |
| 1084_261p72x34y70_115 | 265.155649 | +73.388231 | 20.05 | 0.011 +/- 0.104 | 0.183 | 0 | 0.08 | >21.90 | POINT-ONLY | f106:0.66;f129:0.21;f184:0.42 |
| 1084_261p72x33y69_119 | 265.358228 | +73.314598 | 20.05 | 0.000 +/- 0.049 | 0.081 | 0 | 0.08 | >22.79 | POINT-ONLY | f087:0.00;f184:0.00;f129:0.00;f106:0.22 |

## Checks and limits

- Latent (persistence) test inherited from PR931: 9 of the 15 are multi-date; the 6 single-date (2026-11-06) targets passed the PR931 predecessor-exposure test with estimated latent flux 0. Not re-run here.
- Skydex index and SIMBAD/NED checks were run by PR931 on this sample and are not repeated; this entry adds only the host measurement.
- Not checked: forced photometry in other visits, subpixel PSF centring (empirical PSF stamps use catalogue-integer centres, the same for targets and controls), elliptical or multi-component hosts, deblending beyond neighbour masking, a planted grid for 1062/1049, spectroscopy. No completeness claim beyond the planted table.
- Catalogue point-like flags (ext_*) from PR931 are not used in the fit; they are reported in the attached sample table for comparison.

## Reproduce

run_all.sh in the attached code bundle runs, gated on 1-minute load below 27 and single-threaded: sample builder, L3 measurement, planted recovery, figures, and this entry generator. The dated rules file (with one dated amendment: control target-exclusion and stamp cache radius, recorded before the sample was built) is bundled with the code.
