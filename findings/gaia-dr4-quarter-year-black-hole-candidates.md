---
id: gaia-dr4-quarter-year-black-hole-candidates
name: Raw Gaia data back the rejection of 10 quarter-year "black holes"
batch_count: 10
short_description: Ten rejected Gaia DR4 black-hole rows at a 91-day period; none shows a real massive orbit
subtitle: Gaia DR4 black-hole table · 10 of 76 astrometric rows with P < 400 d at 89.4-93.9 d · raw epochs + RVS velocities
claim: 'Ten of the 76 astrometric rows with P < 400 d in the Gaia DR4 black-hole table lie at 89.4-93.9 d, near one quarter year; Gaia''s team (DPAC) had already rejected all ten, and DPAC and S. Russell had noted this period band. Tested one by one on raw DR4 epoch astrometry and RVS velocities, none shows a real massive orbit: three are excluded by their RVS amplitudes at 7-10 sigma (one of them is better fit by a 201-d stellar orbit) and the rest are unconfirmed.'
claim_type: independent test of published rejections
kind: spurious-orbit-audit
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
identifiers:
- Gaia-BHOI-028
- Gaia-BHOI-029
- Gaia-BHOI-031
- Gaia-BHOI-036
- Gaia-BHOI-047
- Gaia-BHOI-049
- Gaia-BHOI-062
- Gaia-BHOI-066
- Gaia-BHOI-100
- Gaia-BHOI-103
- doi:10.5281/zenodo.25104115
images:
  figure: findings/assets/gaia-dr4-quarter-year-black-hole-candidates/figure.webp
  figure_caption: 'Periods of the 119 astrometric rows of the Gaia DR4 black-hole table (black), against all 4,339,110 DR4 astrometric orbits (grey) and the 3,894 orbits implying a dark companion of 3 solar masses or more (orange), scaled to the same number in 30-300 d. Dashed: one quarter year.'
summary_rows:
- label: quarter-year rows
  value: 10 of 76 at 89.4-93.9 d
  dim: all DPAC-rejected (confidence 3); p = 5×10⁻⁵ to 0.19 depending on the null
- label: RVS test
  value: 3 excluded at 7-10σ
  dim: 'K = 18 ± 7 vs 71, 14 ± 4 vs 56, 32 ± 10 vs 104 km/s predicted for a dark companion'
- label: BHOI-103
  value: better fit by a 201-d orbit
  dim: 0.54 M☉ companion; ΔBIC 425
- label: full DR4 table
  value: depleted near 91 d (0.75×)
  dim: heavy implied companions enriched there (2.3× at ≥ 3 M☉) and at 45.5-48 d (27 vs 7.1, p 9×10⁻⁹)
- label: recovered orbits
  value: 48 DR4-rejected or DR3-only
  dim: beat every scan-law alternative; 33 below 1.4 M☉
- label: alias lesson
  value: 10 of 10 RV-confirmed aliases
  dim: RVs prefer the real parent period
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 bh_two_body_orbit and nss_two_body_orbit tables, epoch astrometry and RVS epoch velocities (ESA Gaia archive). Full method and numbers: doi:10.5281/zenodo.25104115.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Rows listed and rejected by Gaia''s team (DPAC; Gaia Collaboration 2026, arXiv:2612.04279), which attributes such solutions to scan-angle signals at precession-year beat periods; the 92-d sequence was noted by Arenou et al. (2026, arXiv:2612.04623) and the ~91-d hazard band in the black-hole table by S. Russell (Zenodo AS-014); the 91.3-d line was mapped in DR3 by Holl et al. (2023). Counts, full-table statistics, raw-epoch and RVS tests of each row, recovered orbits and the alias lesson by Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Gaia DR4 black-hole table and refutation notes (Gaia Collaboration 2026, arXiv:2612.04279)
  - Arenou et al. 2026, arXiv:2612.04623 (92-d sequence of large-mass-function solutions)
  - Holl et al. 2023 (DR3 scan-angle spurious periods, 91.3-d line)
  - S. Russell, Zenodo AS-014 (doi:10.5281/zenodo.25017586; ~91-d hazard band)
  - An et al. 2026, arXiv:2612.09953; Wen & Liao 2026, arXiv:2612.06390 (BG Gem)
  - 'Skydex entries tested (9; verdicts in the body): gaia-dr4-dark-2682965155260322688, gaia-dr4-dark-4504502502541695104, gaia-dr4-hr-6266, 2mass-j10302767-3124042, cd40-5690-hermes-orbit, gaia-dr4-16762089125252736, gaia-dr4-45715567475322496, gaia-dr4-class3-dark-companions, gaia-dr4-ns-candidates-10'
  result: 'DPAC rejected all ten rows and DPAC and S. Russell had noted the band; this entry supports those rejections row by row and quantifies the clustering. No other note of the clustering was found on arXiv, Zenodo or Skydex. A quarter-year period alone does not disqualify an orbit: BG Gem is a genuine binary with a DR4 period of 91.4 d (Wen & Liao 2026).'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104115 (2026-12-11).
---

## Evidence
- Method: each of the ten rows was refit on raw DR4 epoch astrometry against every scan-law parent period, acceleration and jerk parents, a joint two-orbit test and forward simulations; RVS epoch velocities were fit with a free amplitude and compared with the dark-companion prediction.
- In the three rows with usable RVS epochs the free amplitude excludes a dark companion: BHOI-031 K = 18 ± 7 against 71 km/s, BHOI-062 14 ± 4 against 56, BHOI-103 32 ± 10 against 104. BHOI-103 is better fit by a 201-d orbit with a 0.54 M☉ companion (ΔBIC 425).
- Null tests: the significance of the clustering depends on the null (p = 5×10⁻⁵ against log-uniform, 0.0035-0.010 against a smoothed bootstrap, 0.08 against all DR4 astrometric orbits, 0.19 against orbits implying ≥ 2 M☉); the window and bins were chosen after seeing the data, as stated.

## Measured
- 10 of the 76 astrometric rows with P < 400 d lie at 89.4-93.9 d; all have confidence level 3 (as do 61 of the 76), with DPAC reasons: five "bad bootstrap", two "inconsistent with RV", three "too large scan angle signal".
- The full DR4 astrometric table (4,339,110 orbits) is depleted in the 89-94 d window (0.75 of its neighbours), while orbits implying a dark companion of ≥ 3 M☉ are enriched there (2.3×; 1.8× without the ten table rows, p 0.03) and at 45.5-48 d (27 against 7.1 expected, p 9×10⁻⁹, independent of the table).
- 48 DR4-rejected or DR3-only orbits beat every scan-law alternative (33 below 1.4 M☉); TYC 7424-2123-1 (891 d) would host a 2.4-3.3 M☉ companion if dark but leans luminous.

## Inferred
- None of the ten shows independent evidence for a real massive orbit; the features match DPAC's description of scan-angle signals at precession-year beat periods. Our own scan-angle window test does not identify the mechanism, so we adopt DPAC's attribution.
- An RV detection supports an orbit only at the period the RVs prefer: in all 10 RV-confirmed aliases the RVs prefer the real parent period.

## Confidence
Computed for the three RV exclusions (7-10σ); the other seven rows are unconfirmed rather than refuted. AI agreement is not independent confirmation.

## Skydex entries tested
From the same raw-epoch refit (694 massive-orbit rows screened for scan-law aliases, and 71 DR4-rejected or DR3-only sources):
- `gaia-dr4-dark-2682965155260322688`: supported at the orbit level: recovered as one of the 48 DR4-rejected orbits that beat every scan-law alternative (ΔBIC 18,030); RVS consistent.
- `gaia-dr4-dark-4504502502541695104`: supported at the orbit level: recovered (2,132-d orbit; RVS consistent); at a period longer than 0.8 of the DR4 span, orbit versus trend remains a risk.
- `gaia-dr4-hr-6266`: not tested to a verdict: the raw-epoch orbit model is inadequate (error scale 3.3); no conclusion on the claim from this note.
- `2mass-j10302767-3124042`: no scan-law alias found; at 3,613 d, longer than the DR4 span, orbit versus trend remains a risk.
- `cd40-5690-hermes-orbit`: orbit is not a scan-law alias (ΔBIC 16,489 over the best alternative); RVS consistent.
- `gaia-dr4-16762089125252736`: orbit is not a scan-law alias (ΔBIC 172); RVS untested.
- `gaia-dr4-45715567475322496`: orbit is not a scan-law alias (ΔBIC 41); RVS untested.
- `gaia-dr4-class3-dark-companions`: for member 4786110245252437632, no scan-law alias found (1,626-d orbit; orbit versus trend remains a risk).
- `gaia-dr4-ns-candidates-10`: members 6687541573416724608 (ΔBIC 31; RVS consistent) and 2820326936759269760 (ΔBIC 15) are not scan-law aliases.
These are orbit-level checks only; companion masses and darkness are not tested in this note.

## Left out
The 98-100 d group (6 confidence-3 rows near the 96.5-d beat) is noted but not tested.

## Open questions
- Ground radial velocities of the seven unconfirmed rows at quadrature.
- Two high-resolution spectra of TYC 7424-2123-1 half an orbit apart.
- Gaia DR5, with a longer baseline against scan-law aliases.

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104115.

## Corrections
