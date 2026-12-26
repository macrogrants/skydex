---
id: gaia-dr4-asteroid-blue-red-magnitudes
name: 'Light lost by drift, and an offset by detector row, in the blue and red magnitudes of asteroids in Gaia DR4'
short_description: How much light Gaia DR4's blue and red asteroid magnitudes lose to drift, plus a 0.1 mag offset by detector row
claim: 'In Gaia DR4''s table of asteroid observations, BP and RP magnitudes are too faint for asteroids that drift fast across the scan. For asteroids brighter than G 17 drifting at +17 to +20 mas/s, the median loss relative to G is 0.87 +- 0.02 mag (preceding telescope) and 0.47 +- 0.02 mag (following) in BP, and 1.64 +- 0.03 and 1.09 +- 0.03 mag in RP. The loss itself was known and ESA flags most of these transits; we measured its size. Separately, BP and RP get fainter by 0.09-0.10 mag from CCD row 1 to row 7, in slow asteroids too; G and the stars we tested do not. We have not shown the cause of the row offset.'
claim_type: catalogue audit (size of a known light loss, and an offset by detector row)
kind: systematic errors in asteroid photometry
uat:
- Asteroids
- Photometry
- Astronomy data analysis
moving: false
discoverer: Haden Wasserbaech (@spartanhaden)
discovered_date: '2026-12-23'
viewer: figure
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  figure: findings/assets/gaia-dr4-asteroid-blue-red-magnitudes/figure.webp
  figure_caption: 'Top: light missing in BP and RP, relative to G, by drift across the scan; asteroids of G 8 to 17, fainter downwards. Positive drift points to position angle position_angle_scan minus 90 degrees. The points at +20 to +25 mas/s are lower limits, because many of the faintest magnitudes are missing; arrows show the median if every missing one is fainter. Bottom left: offset by CCD row for asteroids slower than 3 mas/s and for stars, relative to the mean of the rows. Bottom right: scatter of BP-G inside one asteroid, before and after cleaning.'
identifiers:
- gaiadr4.sso_observation
- bp_mag
- rp_mag
- spectrophotometric_outcome_transit
summary_rows:
- label: BP too faint at +17 to +20 mas/s
  value: 0.87 mag preceding, 0.47 mag following telescope
  dim: G below 17, errors 0.02 mag; at -20 to -17 mas/s 0.31 and 0.14 mag
- label: RP too faint at +17 to +20 mas/s
  value: 1.64 mag preceding, 1.09 mag following telescope
  dim: G below 17, errors 0.03 mag; at -20 to -17 mas/s 0.67 and 0.41 mag
- label: Offset from CCD row 1 to row 7
  value: 0.09-0.10 mag in BP and in RP
  dim: G and stars agree between rows to 0.01 mag
- label: Scatter of BP-G inside one asteroid, G 13 to 15
  value: 0.138 mag published, 0.050 with flag 0, 0.014 cleaned
  dim: 'cleaned: drift below 5 mas/s (38% of transits) and row numbers subtracted'
reproduce:
  command: 'cd findings/code/gaia-dr4-asteroid-blue-red-magnitudes/ && uv run --with numpy,pandas python measure.py random_asteroids.csv'
  files:
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/README.md
    label: What each file is, definitions, missing magnitudes and checks
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/row_offsets.csv
    label: The seven row numbers per band
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/drift_loss.csv
    label: Light lost by drift, telescope and brightness, with the share of missing magnitudes
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/scatter.csv
    label: Scatter before and after cleaning, and share of transits kept
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/row_checks.csv
    label: Row numbers by brightness, colour and telescope
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/numbers.json
    label: Sample sizes, controls and other quoted numbers
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/g_rows.csv
    label: G alone by CCD row
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/g_pairs.csv
    label: G, one telescope against the other
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/second_program.csv
    label: Loss by drift from the second program, and G alone by drift
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/star_rows.csv
    label: The row test on stars
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/star_rows.py
    label: Does the row test on ordinary stars
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/raw_star_rows.csv
    label: Partially calibrated star spectra by CCD row
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/random_asteroids.csv
    label: 13,361 transits of 271 asteroids drawn at random from the G below 17 sample
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/sample.csv
    label: 5,370 transits of 100 bright asteroids with positions, to test the drift
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/measure.py
    label: Measures loss, row numbers, scatter and controls
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/orbit_drift.py
    label: Drift from Gaia's orbits
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/gaia_state.csv
    label: Gaia's position and velocity for the test of orbit_drift.py
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/orbits.csv
    label: Orbits of the 100 asteroids, from Gaia DR4
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/drift.py
    label: Drift from the published positions
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/full_table.sql
    label: Archive queries for the full table
  - path: findings/code/gaia-dr4-asteroid-blue-red-magnitudes/make_figure.py
    label: Draws the figure
  repo: null
  data_inputs: Public Gaia DR4 tables. The command runs on 271 asteroids drawn at random and gives the numbers for G below 17 within its larger errors. The results in the csv files are from the full table.
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Haden Wasserbaech, working with Claude AI agents
  found_by: 'Haden Wasserbaech, working with Claude AI agents. The loss of light by drift was described before by the Gaia team: for G by Gaia Collaboration, Spoto et al. 2018, and in the DR4 documentation; Gaia Collaboration, Galluccio et al. 2023 wrote that an asteroid can leave its window before it reaches the BP and RP detectors, and attributed four anomalously blue DR3 spectra to a loss in RP compared with BP; Cellino et al. 2026, the paper on the DR4 asteroid magnitudes, also say that an asteroid can leave its window during a transit. Mahlke et al. 2026 reported that the DR4 asteroid epoch spectra are not corrected for CCD row, and measured the differences.'
data:
  survey: Gaia DR4
  release: gaiadr4.sso_observation and sso_source; Gaia DR4 epoch photometry and epoch spectra of stars
  usage_rules: 'Public data. Gaia: ESA Gaia mission, processed by the Gaia DPAC (CC BY-NC 3.0 IGO, credit required). Stars for the control: ordinary stars from six files of Gaia DR4 epoch photometry, hot subdwarf candidates of Culpan et al. 2022 (A&A 662, A40) and white dwarf candidates of Gentile Fusillo et al. 2021 (MNRAS 508, 3877).'
known_check:
  date: '2026-12-26'
  sources:
  - ESA's list of known issues in Gaia DR4 (read on 2026-12-26) and the DR4 documentation on Solar System objects, photometry, validation and the data model
  - 'Papers: Gaia Collaboration, Spoto et al. 2018 (arXiv:1804.09379); Gaia Collaboration, Galluccio et al. 2023 (arXiv:2206.12174); Tanga et al. 2023 (arXiv:2206.05561); Cellino et al. 2026 (arXiv:2612.05482); Gaia Collaboration, Tanga et al. 2026 (arXiv:2612.04628); Mahlke et al. 2026 (arXiv:2612.11155); De Angeli et al. 2026 (arXiv:2612.18888); Fabricius et al. 2026 (arXiv:2612.02792)'
  - ADS full text, arXiv, Zenodo records through DataCite, GitHub code, Skydex entries and pull requests (2026-12-26)
  result: 'No size of the loss in the published BP and RP magnitudes found, and no mention of a row offset in them. The loss itself is described in the DR4 documentation (sections 12.1.1 and 12.3.2), and Gaia Collaboration, Tanga et al. 2026 name signal loss above 15 to 20 mas/s. Cellino et al. 2026 say that an asteroid can leave its window during a transit, without giving a size, and report large numbers of BP and RP outliers for (9) Metis and (21) Lutetia. ESA''s flag for motion above 10 mas/s is in the same table, described as concerning the mean reflectance spectra. Mahlke et al. state, citing section 5.3.4 of the documentation, that the asteroid epoch spectra are not corrected for time, telescope and CCD row; they find differences between rows of 3 to 4% at 400 and 970 nm, relative to 550 nm, and fit one factor per row.'
reported_to: not yet
---

## Plain-language summary
Asteroids move while Gaia records them, and fast ones drift out of the small patch of pixels that is kept. We measured how much light this takes from the blue (BP) and red (RP) magnitudes in Gaia DR4: for fast asteroids it can be more than a magnitude in RP, which means more than 60% of the light. We also found a second, smaller error, about 0.1 mag, that depends on which row of detectors recorded the asteroid. The cleanest colours come from slow transits; to compare BP or RP with G, also subtract the row numbers in `row_offsets.csv`.

## Introduction
The light loss itself is known; what we add is its size in BP and RP. The Gaia team wrote in DR2 that light loss in moving sources was not corrected (Gaia Collaboration, Spoto et al. 2018), and describes it in the DR4 documentation (12.1.1, 12.3.2). For DR3 it wrote that an asteroid can leave its window, the patch of pixels that is kept, before it reaches the BP and RP detectors, and attributed four unusually blue spectra to a loss in RP (Gaia Collaboration, Galluccio et al. 2023). Cellino et al. (2026), on the DR4 magnitudes, also say that asteroids can leave the window, and that results are more stable with G alone. The flag `spectrophotometric_outcome_transit` marks transits used for mean spectra (0) or left out for motion above 10 mas/s (2). The BP and RP column descriptions and the photometry page (12.3.5) do not mention the loss.

## Methods
We used 501,114 transits brighter than G 18.2; drift and row results are for G below 17 (120,356 transits, 2,605 asteroids). Drift is the speed of the asteroid across the scan relative to the stars, in milliarcseconds per second (mas/s), positive towards `position_angle_scan` minus 90 degrees; limits such as 'below 5 mas/s' apply in both directions. We compared BP and RP with G, Gaia's broad main band, from the same transit, and each asteroid with its own slow transits. A loss in G itself (below 0.1 mag) stays hidden. Two more programs, each with its own drift calculation, agree.

## Results
**Drift.** Median loss relative to G, mag, preceding / following telescope:

| Drift (mas/s) | BP | RP |
|---|---|---|
| +17 to +20 | 0.87 ± 0.02 / 0.47 ± 0.02 | 1.64 ± 0.03 / 1.09 ± 0.03 |
| -20 to -17 | 0.31 ± 0.01 / 0.14 ± 0.01 | 0.67 ± 0.02 / 0.41 ± 0.02 |
| +8 to +10, flag 0 | 0.11 / 0.05 | 0.11 / 0.06 |

Keeping only flag 0 does not remove the loss (last row, errors below 0.01).

**Detector row.** Below 3 mas/s, asteroids get fainter from CCD row 1 to row 7 by 0.09-0.10 mag, in both bands and both telescopes; G stays level to 0.005 mag. The two bands shift almost together, so in BP-RP the rows stay within 0.01 mag of their mean, and the row numbers hardly help there. Which row is right is unknown. Mahlke et al. (2026) report that the asteroid epoch spectra lack a correction for CCD row; the same gap may explain our offset, but we have not shown it.

**Cleaning.** Median scatter of BP-G inside one asteroid, mag (transits kept):

| | G 13-15 | G 16.5-18 |
|---|---|---|
| Published | 0.138 | 0.211 |
| Flag 0 | 0.050 (52%) | 0.120 (63%) |
| Drift below 5 mas/s | 0.038 (38%) | 0.107 (58%) |
| Same, minus row numbers | 0.014 | 0.101 |

## Ruled out

| Explanation | Why not |
|---|---|
| Chance | Shuffling drift or rows inside each asteroid removes both effects |
| Asteroid colour | Bluer and redder asteroids show the same rows |
| A fault that stars show too | In 3,445 ordinary stars with the colours of asteroids, the rows agree to 0.004 mag; in 5,063 hot subdwarf candidates to 0.01 mag |

## Limits
- ESA drops uncertain magnitudes. A quarter of RP is missing at G 17-18, +17 to +20 mas/s, and a third below G 17, +20 to +25: medians there are lower limits.
- The row offset was an unplanned find; its controls were chosen afterwards.
