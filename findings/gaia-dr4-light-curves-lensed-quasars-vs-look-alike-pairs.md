---
id: gaia-dr4-light-curves-lensed-quasars-vs-look-alike-pairs
name: "First Test: Gaia's Light Curves Can Tell Gravitationally Lensed Quasars From Look-Alikes"
short_description: Images of a lensed quasar tend to flicker in step; Gaia DR4 light curves now weigh lens versus look-alike
subtitle: Gaia DR4 GravLens per-image light curves · 4,046 close quasar pairs · calibrated on known lenses and non-lens controls
claim: 'In what is, to our knowledge, the first measurement against non-lens controls, Gaia DR4 per-image (GravLens) light curves tell lensed quasars from look-alike pairs: for pairs at 1.5 arcsec or more with at least 20 common visits, correlated variability favours a lens over chance correlation by 5.3-9.8, anticorrelation favours a non-lens by 17 (95%: 4.1-183), and 14 published lens or dual candidates are anticorrelated and disfavoured as lenses.'
claim_type: new measurement (method calibration against controls)
kind: lensed-quasar-classification-test
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
identifiers:
- Gaia DR4 GravLens
- doi:10.5281/zenodo.25104103
images:
  figure: findings/assets/gaia-dr4-light-curves-lensed-quasars-vs-look-alike-pairs/figure.webp
  figure_caption: '(a) Gaia DR4 light curves of two images of the known lens HE 0435-1223 vary together (r = +0.96); (b) the published quasar pair J2355-4553 varies in opposite senses (r = -0.78); (c) visit correlation of known lenses, published quasar pairs and the pairs of this work.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: correlated light curves
  value: favour a lens over chance by 5.3-9.8
  dim: ≥ 1.5 arcsec, ≥ 20 common visits; range over background models
- label: co-varying after vetoes
  value: 'favours a lens by 15 (95%: 5.1-81)'
  dim: even if every surviving unlisted pair is background
- label: anticorrelated light curves
  value: 'favour a non-lens by 17 (95%: 4.1-183)'
  dim: 8.9-23 over all visits and four non-lens samples
- label: published candidates disfavoured
  value: '14'
  dim: anticorrelated, ≥ 20 visits, surviving the vetoes (11 from lens lists)
- label: published candidates co-varying
  value: 8 at ≥ 1.5 arcsec
  dim: sign test p = 0.004-0.018 (0.06-0.13 beyond 1.8 arcsec)
- label: sample
  value: 4,046 pairs at 0.3-3 arcsec
  dim: from 1,036,639 quasar-companion pairs within 3 arcsec
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 GravLens per-image photometry and gaia_source (ESA Gaia archive); DESI DR1; SDSS; Legacy Surveys; eROSITA, Chandra/XMM and radio catalogues via HEASARC; NED. Pair tables, light-curve statistics, candidate lists and code are deposited with the Zenodo paper: doi:10.5281/zenodo.25104103.'
credit:
  observed_by: ESA Gaia (DPAC); DESI; SDSS; Legacy Surveys; eROSITA; Chandra; XMM-Newton
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'GravLens per-image light curves and the DR4 lens candidates: Gaia Collaboration (Galluccio et al. 2026), who searched the same light curves for lag-optimised correlated variability using known lenses only. Known-lens and quasar-pair controls: GraL (Ducourant et al. 2026), Lemon et al. (2023) and other published catalogues. The disfavoured candidates come from published lists (He et al. 2023; Gaia FPR GraL 2024; Pfeifle et al. 2025; Chen et al. 2026; Wu et al. 2024). Calibration against non-lens controls, sign-of-correlation test, vetoes and candidate verdicts by Varun Mathur.'
data:
  survey: Gaia DR4 GravLens + spectroscopic and multiwavelength catalogues
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Galluccio et al. 2026, arXiv:2612.05683 (Gaia DR4 GravLens catalogue; correlated-variability and time-delay search on known lenses)
  - Ducourant et al. 2026, arXiv:2603.12810 (GraL X); Lemon et al. 2023
  - Gaia Collaboration, Raiteri et al. 2026, arXiv:2612.02659 (time delays for 45 image pairs of known lenses from the same DR4 light curves)
  - arXiv searches to 2026 Dec 11 for calibrations of the DR4 per-image light curves against non-lens controls
  - 'Skydex entries tested: none (no Skydex lens or quasar-pair entry lies within 5 arcsec of the 4,046 pairs tested, incl. euclid-dr1-lens-candidates, euclid-dr1-j0618-4841-merging-quasar, elg-10-j165842, elg-12-j082037, roman-wfi-lens-candidates-hendrik)'
  result: 'Galluccio et al. (2026) searched the same light curves for lag-optimised correlated variability using known lenses only. No other calibration of the DR4 per-image light curves against non-lens controls was found; this is, to our knowledge, the first such measurement and the first use of the sign of the correlation.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104103
---

## Evidence
- Method: zero-lag correlation of visit-group light curves of the two components, for 4,046 pairs at 0.3-3 arcsec with two stationary components and enough transits (from 1,036,639 quasar-companion pairs within 3 arcsec), calibrated on known lenses (GraL) and on four non-lens control samples: published and spectroscopic quasar pairs, quasar+star pairs and a sign-flipped chance class.
- Vetoes: scan-angle artefacts, extended sources and galaxy spectra; the co-varying factor of 15 holds even if every surviving unlisted pair is background.
- False positives: below 1 arcsec, light leaking between windows removes the discrimination, and leakage adds correlation out to about 1.8 arcsec; results are therefore quoted at 1.5 arcsec or more, and separately beyond 1.8 arcsec (8.3 and 5.9).
- 60% of known lens pairs with both images variable are correlated; lens images are almost never anticorrelated.

## Measured
- At ≥ 1.5 arcsec and ≥ 20 common visits: correlated variability favours a lens over chance correlation by 5.3-9.8 (95%: 3.4-21); anticorrelation (r < -0.2, both components partially variable) favours a non-lens by 17 (4.1-183), and by 8.9-23 over all visits and four partly overlapping non-lens samples. At 1-3 arcsec correlation favours a lens over a quasar pair by more than 6.7 (95%). At sparser sampling the pre-veto factors fall to 4.6-7.0 and 4.3.
- After the vetoes, 68 known lenses and 37 published candidates keep correlated light curves; 8 candidates at ≥ 1.5 arcsec co-vary in their first differences with no co-varying sign-flipped pair (sign test p = 0.004-0.018; 0.06-0.13 for the 4 not selected from these light curves or the 4 beyond 1.8 arcsec).

## Inferred
- 14 published lens or dual candidates (11 from lens lists, 7 confirmed at transit level) are anticorrelated and disfavoured as lenses: J022356.43-424825, J094235.00+231030, J113809.04+680737, J220401.74-410658, J012305.59-200026, J210705.70-045506, J235833.17-521644, J081842.37+355002, J092051.80+464756, J103921.97+512609, J204921.78-653725, J080000.89+621309, J173201.74+040605, J105141.91-114239.
- 12 correlated pairs absent from the lists searched survive the vetoes; all could be background, and they form a spectroscopic target list.

## Confidence
Computed likelihood ratios with 95% intervals; a correlation verdict shifts the odds, it does not classify a pair on its own. Neither class separates a dual quasar from a projected pair: spectra of both components remain decisive. AI agreement is not independent confirmation.

## Left out
Pairs closer than 0.3 arcsec, pairs without two stationary components or enough transits, and pairs removed by the vetoes. Below 1 arcsec the test does not discriminate, because light leaks between the two windows.

## Open questions
- Spectra of both images of the 8 co-varying and the 14 anticorrelated candidates, and redshifts for the 12 unlisted correlated pairs.
- Gaia DR5, with about twice the baseline and number of visits, will allow time delays of weeks to months to be fitted for every co-varying pair.

## Skydex entries tested
None. No Skydex lens or quasar-pair entry coincides with any of the 4,046 pairs tested (position match within 5 arcsec, including the 31 Euclid DR1 lens candidates; Dec 11 2026).

## Reproduce
Pair tables, light-curve statistics, candidate lists, code and the one-command rebuild are deposited with the Zenodo paper: https://doi.org/10.5281/zenodo.25104103.

## Corrections
