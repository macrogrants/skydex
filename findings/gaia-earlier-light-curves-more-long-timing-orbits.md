---
id: gaia-earlier-light-curves-more-long-timing-orbits
name: Gaia's earlier light curves find 50% more 4–10-year orbits than ZTF alone
short_description: Adding Gaia's 2014–2020 light curves to ZTF finds 50% more 4–10-year binary orbits by light-travel timing
subtitle: 4,560 periodic stars · Gaia DR4 + ZTF two-clock timing · 122 vs 83 orbits matching Gaia astrometry · 6.6 → 10.2-yr baseline
claim: 'In an orbit-blind light-travel-time search of 4,560 eclipsing, ellipsoidal and pulsating stars, adding Gaia DR4 epoch photometry (2014–2020) to ZTF (2018–2024) as an earlier clock finds 50% more timing orbits of 4–10 yr whose period and phase match an orbit Gaia''s astrometry already has, at the same calibrated timing-noise yield: 122 against 83 phase-coherent matches (ratio 1.47, 95% interval 1.18–1.90) and 29 against 18 confirmed at a 99% phase threshold; as far as I can find, the first survey-scale, orbit-blind search to use Gaia epoch photometry as a clock.'
claim_type: new measurement (survey-scale method test)
kind: binary-star-timing-survey
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
identifiers:
- doi:10.5281/zenodo.25104052
images:
  figure: findings/assets/gaia-earlier-light-curves-more-long-timing-orbits/figure.webp
  figure_caption: 'Adding the earlier Gaia DR4 clock to ZTF finds more of the long timing orbits that follow a Gaia astrometric orbit, and the gain grows with period. Left: phase-coherent matches above a timing-period cut for ZTF alone (search threshold, dashed; matched calibrated noise, solid) and ZTF + Gaia (blue). Right: two-clock over matched-noise one-clock count, with 68% and 95% paired-bootstrap intervals.'
summary_rows:
- label: 4–10-yr orbits matching Gaia astrometry
  value: 122 vs 83 (ratio 1.47)
  dim: phase-coherent, same calibrated timing-noise yield; 95% interval 1.18–1.90
- label: confirmed at 99% phase rank
  value: 29 vs 18 (ratio 1.61)
  dim: 95% interval 1.03–2.73; at the search threshold 29 vs 15
- label: 6–10-yr orbits
  value: 3.45× as many
  dim: 38 vs 11 phase-coherent; 10 vs 3 confirmed
- label: sample
  value: 4,560 periodic stars
  dim: eclipsing, ellipsoidal and pulsating clocks; Gaia DR4 + ZTF DR23
- label: timing baseline
  value: 6.6 → 10.2 yr
  dim: Gaia DR4 2014 Jul–2020 Jan; ZTF 2018 Mar–2024
- label: clock agreement
  value: −2.1 ± 1.9 s
  dim: Gaia minus ZTF, eclipsing binaries, both on TDB
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch photometry and non-single-star orbit tables (ESA Gaia archive and bulk mirror); ZTF DR23 light curves (IRSA). Method, tables and code description: doi:10.5281/zenodo.25104052 (Appendix E).'
credit:
  observed_by: ESA Gaia (DPAC); Zwicky Transient Facility
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Two-clock timing with Gaia DR4 photometry was first used for single stars by El-Badry (2026; Gaia DR4 and ZTF, the white dwarf in the black hole Gaia BH27) and Xiang et al. (2026; Gaia DR4, ATLAS and TESS); joint timing-astrometry fits go back to Ribas et al. (2002) and Zasche & Wolf (2007). The survey-scale orbit-blind search, noise calibration, phase test and counts are by Varun Mathur.'
data:
  survey: Gaia DR4 + ZTF
  release: Gaia DR4 (Dec 2026); ZTF DR23
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - El-Badry 2026, arXiv:2612.05617 (v1; preprint withdrawn)
  - Xiang et al. 2026, arXiv:2612.07689
  - arXiv and ADS full-text search to 2026-12-10, including the Gaia DR3 era
  - Skydex existing findings
  result: 'El-Badry (2026) and Xiang et al. (2026) used Gaia DR4 photometry as a clock for single white dwarfs, and joint timing-astrometry fits of single stars are classical. No survey-scale, orbit-blind light-travel-time search that uses Gaia epoch photometry as a clock was found; the method is not claimed as new, only its survey-scale measurement. Skydex entries tested: none.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104052 (2026-12-11).
---

## Evidence
- Each counted orbit is a timing signal whose period and phase match an orbit Gaia DR4's astrometry already has; the phase test against 1000 random orbits with the same period and eccentricity has a validated false-confirmation rate of 1.1%.
- The gain holds at every timing-period cut from 3.5 yr, survives the published astrometric-orbit errors (ratio 1.44–1.51) and is measured against ZTF alone at the same calibrated timing-noise yield.
- Light-curve-level injections of 4–9-yr orbits into 88 hosts chosen in advance give a gain of the same sign (126 against 60 confirmations at a common threshold); Gaia's windows track slow delays fully (median slope 0.97).

## Measured
- 4–10 yr, matched calibrated noise: 122 against 83 phase-coherent matches (ratio 1.47, 95% 1.18–1.90, paired host bootstrap); 29 against 18 confirmed at a 99% phase threshold (1.61, 1.03–2.73).
- 6–10 yr: 38 against 11 coherent (3.45×), 10 against 3 confirmed. Below 4 yr the earlier clock adds no confirmed orbits (92 with one clock, 86 with two).
- Clock tie: Gaia minus ZTF = −2.1 ± 1.9 s for eclipsing binaries; pulsators need a fitted offset.

## Inferred
- The phase agreement is in the ZTF data; Gaia's earlier windows supply detection and period. Given the Gaia period, ZTF alone follows the phase of 19 of the 29 confirmed orbits, and the second clock also loses 8 one-clock confirmations, so both statistics should be run.
- These are companions already known from Gaia astrometry, recovered by timing; the result measures what the earlier clock adds, not a set of new discoveries.

## Confidence
Computed: bootstrap intervals and injection tests as above. The false-alarm rate is set by a random walk in phase calibrated on each clock, not white noise; it is bracketed in total but unbounded above 10 yr. Injections support the sign of the gain, not its size. AI agreement is not independent confirmation.

## Left out
Orbits longer than the 10-yr two-clock baseline: no orbit longer than 11 yr is recovered in injections, so a 17-yr orbit such as that of the black hole Gaia BH27 (El-Badry 2026; confirmed independently from public data by Mathur 2026, doi:10.5281/zenodo.25084091) is out of reach.

## Open questions
- Gaia DR5 extends the early clock to a 10.5-yr baseline overlapping ZTF for five years.
- ATLAS, ASAS-SN or TESS light curves give a longer single-clock baseline to compare against; an independent hold-out sample.

## Skydex entries tested
None. No Skydex entry covers a survey-scale two-clock timing search; the paper tests no Skydex claim.

## Reproduce
Full method, tables and code description in the Zenodo paper: https://doi.org/10.5281/zenodo.25104052 (Appendix E). The signal tables, control list, thresholds and seeds are kept with the code and are not yet in a public archive.

## Corrections
