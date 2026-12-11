---
id: spherex-c-type-asteroid-hydration-band
name: SPHEREx confirms the water signature on C-type asteroids, with 7x the previous sample
short_description: Public SPHEREx data show the 2.7 µm hydration band on 141 C-type asteroids and not on 117 S types
subtitle: 258 C and S asteroids · public SPHEREx DR1 + QR3 · C 16.1% deep vs S 0.2% · p = 1e-17 · 7x AKARI's sample
claim: 'Public NASA SPHEREx spectral images measure the 2.7 µm OH/hydration band on 258 C- and S-type asteroids, 7 times the AKARI sample in these classes: C types have a median depth of 16.1% (95% interval 11.2-18.3%, n = 141) and S types 0.2% (-2.7 to 1.7%, n = 117), p = 1e-17, independently confirming and extending AKARI''s finding (Usui et al. 2019) that C-type asteroids carry the band.'
claim_type: independent confirmation of a published result
kind: asteroid-spectroscopy-population
moving: true
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
batch_count: 258
identifiers:
- SPHEREx DR1 + QR3 asteroid spectra
- 2.7 µm hydration band
- doi:10.5281/zenodo.25104144
images:
  figure: findings/assets/spherex-c-type-asteroid-hydration-band/figure.webp
  figure_caption: '(a) Median SPHEREx reflectance of C types (orange) and S types (blue), each normalised to its own 2.45-2.66 µm level; shading 25th-75th percentiles; grey strip: the 2.70-2.85 µm band window. (b) Cumulative band depths; dashed lines: medians; triangles: AKARI medians (Usui et al. 2019).'
summary_rows:
- label: C types
  value: 16.1% median depth
  dim: '95%: 11.2-18.3%, n = 141'
- label: S types
  value: 0.2% median depth
  dim: '95%: -2.7 to 1.7%, n = 117'
- label: difference
  value: p = 1 × 10⁻¹⁷
  dim: one-sided Mann-Whitney
- label: sample
  value: 258 asteroids, 7x AKARI
  dim: 'AKARI depth table: 22 C and 15 S types under the same grouping'
- label: Ch/Cgh vs other C
  value: 24.2% vs 7.5%
  dim: 0.7 µm band marks aqueous alteration; p = 2 × 10⁻⁸
- label: check vs AKARI
  value: slope 0.96 ± 0.07
  dim: 48 common asteroids, offset -0.8 ± 1.1 points
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'SPHEREx DR1 (doi:10.26131/IRSA678) and QR3 (doi:10.26131/IRSA662) spectral images from NASA/IPAC IRSA; JPL Horizons and SBDB; AKARI depths of Usui et al. (2019). Per-object catalogue and code: Zenodo doi:10.5281/zenodo.25104144.'
credit:
  observed_by: NASA SPHEREx (JPL/Caltech; data via NASA/IPAC IRSA); AKARI (JAXA) for the comparison depths
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: The C/S hydration split was established with AKARI by Usui et al. (2019), from 66 asteroids. This entry is an independent confirmation with SPHEREx data by Varun Mathur. The SPHEREx Solar System Object Catalogue team (Mahlke et al. 2026) has shown first SPHEREx asteroid spectra, without 2.7 µm population numbers.
data:
  survey: SPHEREx all-sky spectral survey
  release: SPHEREx DR1 + QR3 spectral images
  usage_rules: Public NASA data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Usui et al. 2019, PASJ 71, 1 (AKARI 2.7 µm survey; the result confirmed here)
  - Mahlke et al. 2026, EPSC2026-797 (SPHEREx asteroid spectra, no 2.7 µm population numbers)
  - McGraw et al. 2026 (2.7 µm band on near-Earth asteroids)
  - ADS, arXiv and Skydex searches for SPHEREx 2.7 µm asteroid results
  result: AKARI found the C/S split first (Usui et al. 2019); this entry confirms and extends it with independent data. As of 2026 December no published SPHEREx population measurement of the band was found, and no Skydex entry covers it.
reported_to: Zenodo preprint doi:10.5281/zenodo.25104144 (2026-12-11).
---

## Evidence
- The C/S contrast persists without AKARI's asteroids (15.2%, n = 126, vs 0.3%, n = 109; p = 3 × 10⁻¹⁵), with Bus classes only (16.3% vs 0.3%), without the 5 near-Earth and Mars-crossers, after normalising each exposure by the short-wavelength brightness within 1.5 h (18.6% vs 0.9%), in each of four brightness bins (C medians 10-21%) and for one, two and three or more band exposures.
- As a band shape: the C-S difference falls from 15.9 points at 2.75 µm to 12.7, 6.0 and 3.7 at 2.95, 3.1 and 3.4 µm.
- Validation on AKARI: 48 common asteroids give slope 0.96 ± 0.07 and offset -0.8 ± 1.1 points (χ²ν = 1.2); for asteroids in both samples the C medians agree (18.2% and 18.2%).

## Measured
- Flat-continuum depth (2.70-2.85 µm against 2.45-2.66 µm): C types 16.1% (95%: 11.2-18.3%, n = 141); S types 0.2% (-2.7 to 1.7%, n = 117); one-sided Mann-Whitney p = 1 × 10⁻¹⁷.
- Bus Ch and Cgh types 24.2% (17.9-27.0%, n = 50) vs other Bus C types 7.5% (5.9-10.2%, n = 44), p = 2 × 10⁻⁸; X types 3.3% (n = 96).

## Inferred
- C-type asteroids commonly carry the OH/hydration band and the S-type median is consistent with zero; an S-type median band deeper than roughly 4-5% is excluded (a weak band on some S types is not).

## Confidence
High for the population contrast (rank test, many robustness splits). Per-object depths are noisy (median errors 6-7 points): with at most 36 exposures per object only 20 objects are testable individually, so this is a population result. Agreement between AI systems used in the analysis is not independent confirmation.

## Left out
Exposures beyond the cap of 36 per object (60 for AKARI asteroids) of a median 166; 15 of the 64 AKARI asteroids without a flat depth (bright ones lose samples to quality flags); Vesta, Juno, Massalia, Asterope and Papagena were not extracted; 349 Dembowska is excluded from the AKARI fit as a single-exposure outlier.

## Open questions
- Using all public exposures and later SPHEREx releases will turn the contrast into per-object measurements across the main belt.

## Reproduce
Per-object catalogue and analysis code are deposited with the Zenodo paper: https://doi.org/10.5281/zenodo.25104144. All inputs are public.

## Skydex entries tested
None. No Skydex entry covers these objects or this claim (searched the full findings ledger on 2026-12-11).

## Corrections
