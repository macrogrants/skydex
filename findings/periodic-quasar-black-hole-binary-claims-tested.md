---
id: periodic-quasar-black-hole-binary-claims-tested
name: 222 Claims of Supermassive Black-Hole Pairs Repeat No Better Than Ordinary Quasars
short_description: 222 published black-hole-pair claims in 203 quasars persist no better than ordinary quasars
subtitle: 222 periodic-quasar claims · 203 quasars · 194 matched controls · median 10.3 yr of data not used to make the claims
claim: 'In a median 10.3 yr of Gaia DR4, ZTF, Pan-STARRS1 and PTF data not used to make the claims, 222 published periodic-quasar claims of sub-parsec supermassive black-hole binaries (on 203 quasars) persist no better than 194 control claims on matched ordinary quasars tested at the same periods: 16.2% against 17.0% reach a nominal persistence p-value below 0.05 (difference -0.8 +- 3.7 points), to our knowledge the largest out-of-sample test of such claims to date.'
claim_type: independent test of published candidates
kind: supermassive-black-hole-binary-candidate-audit
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
identifiers:
- UM 269
- PG 1302-102
- doi:10.5281/zenodo.25104000
images:
  figure: findings/assets/periodic-quasar-black-hole-binary-claims-tested/figure.webp
  figure_caption: 'Persistence p-values in data not used to make the claims: 222 candidate claims at their claimed periods (blue) against 194 matched ordinary-quasar controls at the same periods (orange; shading ±1σ) and candidates at placebo periods (dotted). Inset: linear axes; KS p = 0.41.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: claims tested
  value: 222 claims on 203 quasars
  dim: CRTS, PTF, Pan-STARRS1, DES/SDSS, CRTS+ZTF, Gaia DR3 and single-object claims
- label: persist at p < 0.05
  value: 16.2% of claims vs 17.0% of controls
  dim: difference -0.8 ± 3.7 points; KS p = 0.41; 194 controls on 178 quasars
- label: rule fixed in advance
  value: passes 4 of 222 claims, 6 of 194 controls
  dim: ''
- label: injection limit
  value: ≤ 12% carry a persistent sinusoid at their rms (95%)
  dim: ≤ 21% at half that size
- label: strongest candidate
  value: UM 269, 490.5 d
  dim: predicted maximum MJD 61590 ± 30 (2027 July); decided by data to about 2030
- label: independent data
  value: median 10.3 yr, 2.6 cycles
  dim: Gaia DR4 epoch photometry, ZTF, Pan-STARRS1, PTF outside each discovery window
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch photometry (ESA Gaia archive); ZTF light curves (IRSA); Pan-STARRS1 DR2 detections (MAST); PTF (IRSA); NEOWISE. Per-claim results (claims_table.csv), full method and numbers: doi:10.5281/zenodo.25104000.'
credit:
  observed_by: ESA Gaia (DPAC); ZTF; Pan-STARRS1; PTF; NEOWISE
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Claims by Graham et al. (2015, CRTS, incl. PG 1302-102), Charisi et al. (2016, PTF, incl. UM 269), Liu et al. (2019, Pan-STARRS1 MDS), Chen et al. (2020, DES/SDSS), Foustoul et al. (2025, CRTS+ZTF), Huijse et al. (2026, Gaia DR3), Chen et al. (2023, ZTF) and individual 2025-2026 claims. Earlier out-of-sample tests by others: El-Badry et al. (2025, 116 Gaia DR3 candidates), Foustoul et al. (2025, 58 CRTS candidates), Liu et al. (2016, 2018, 2019); Robnik et al. (2024) recalibrated the PTF sample. Uniform out-of-sample test of all 222 claims against matched controls by Varun Mathur.'
data:
  survey: Gaia DR4 + ZTF + Pan-STARRS1 + PTF
  release: Gaia DR4 (Dec 2026); ZTF to 2025
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - El-Badry, Hogg & Rix 2025, arXiv:2509.10601 (phase-coherent test of 116 Gaia DR3 candidates)
  - Foustoul et al. 2025, A&A 699, A55 (58 CRTS-only claims re-tested with ZTF)
  - Liu et al. 2016, 2018, 2019 (Pan-STARRS1 candidates and PG 1302-102 with extended data)
  - Chen et al. 2023 (ZTF candidates with extended light curves)
  - Robnik et al. 2024 (recalibration of the PTF sample on discovery data)
  - arXiv and ADS searches
  - 'Recent single-object studies of PG 1302-102 found by OpenAlex on Dec 11 (not cited in the paper): Li et al. 2026, ApJ (optical periodogram peak shifts from about 5 to about 7 yr with data through 2024, compatible with stochastic variability); Basu et al. 2026, arXiv:2608.29682 (ATCA radio light curve shows no significant optical period); Rigamonti et al. 2025, A&A (ESPRESSO: single, perturbed broad-line region). This entry finds PG 1302-102 inconclusive (p0 = 0.03 over 2.1 cycles)'
  - 'Skydex entries tested: none (no Skydex entry covers these objects; name and position search)'
  result: 'Earlier out-of-sample tests covered subsets (116 Gaia DR3 candidates; 58 CRTS candidates; the authors'' own extensions of the Pan-STARRS1 and ZTF lists). By number of claims and of quasars, this is to our knowledge the largest out-of-sample test of such claims to date, and the first to compare all of them with matched ordinary quasars at the same periods. No Skydex entry covers these objects.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104000
---

## Evidence
- Out-of-sample data only: Gaia DR4 epoch photometry (2014-2020), ZTF (2018-2025), Pan-STARRS1 and PTF outside each discovery window; median span 10.3 yr (2.6 cycles).
- Controls: 194 claims on 178 ordinary quasars, matched to the candidates and tested at the same periods with the same pipeline; also span-matched controls (14.3% vs 15.3%, 189 pairs) and 1,332 placebo-period trials.
- A significance rule fixed before the final run passes 4 of 222 candidate claims and 6 of 194 controls.

## Measured
- 16.2% of the 222 claims reach a nominal persistence p-value below 0.05, against 17.0% of the 194 control claims (difference -0.8 +- 3.7 points; Kolmogorov-Smirnov p = 0.41).
- Injections into the real light curves: at most 12% of candidates carry a persistent sinusoid with a semi-amplitude near their rms variability (95%, span-matched control null), at most 21% one of half that size. For 91% of the claims this amplitude is assumed, not published.
- Gaia DR4 epoch astrometry is a median of at least 2600 times too coarse to detect these binaries' photocentre motion.

## Inferred
- As a population, the published periodic-quasar candidates behave like ordinary quasars in data not used to find them; the claimed periods are consistent with red noise.

## Confidence
Computed. The fitted red-noise nulls give about 3 times too many p-values below 0.05, so single-object p-values are nominal and the available calibration (1,332 placebo trials, 194 controls) cannot confirm any single candidate; the population comparison with matched controls does not depend on those nulls. AI agreement is not independent confirmation.

## Left out
The CRTS DR2 server returned no data throughout, so no phase-coherent test with the CRTS discovery light curves was possible; ATLAS (credentials) and ASAS-SN (rate limits) were not used. 30 core claims were not testable (less than one cycle of independent coverage, no period, or no usable light curve).

## Open questions
- UM 269 (490.5 d, Charisi et al. 2016) recurs with internally consistent phase in 2015-2025 data but is not resolved from the best ordinary quasar; its fit predicts maxima from MJD 61590 +- 30 (2027 July), and ZTF or Rubin data to about 2030 can decide it.
- The CRTS discovery light curves would allow a phase-coherent prediction test for the two largest samples.

## Skydex entries tested
None. No Skydex entry covers any of the 203 quasars or claims tested here (searched by name, identifier and position within 10 arcsec of all 450 tested positions, Dec 11 2026).

## Reproduce
Per-claim results (claims_table.csv), full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104000.

## Corrections
