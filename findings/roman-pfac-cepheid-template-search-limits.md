---
id: roman-pfac-cepheid-template-search-limits
name: 'Roman commissioning images: Cepheid-template (asymmetric sawtooth) search in the PFAC deep field (program 1084), and its limits'
short_description: 'No 1-50 d Cepheid-template signal >=30% ptp in 2050 Tier-1 PFAC stars (2,649 searched); limits stated'
claim: 'A frozen asymmetric-template search was applied to the wave-3 deepvar per-exposure Level-4 light curves of all 2,649 searchable bright point sources in the PFAC deep field (program 1084; 250 exposures, 12 nights, 2026-10-01 to 2026-12-07, 66.7 d span, five filters), reusing the deepvar ensemble-offset corrections and per-filter jitter verbatim. The template family is a stated synthetic Cepheid-like sawtooth (fast linear rise over a fraction r of the cycle, slow linear decline; r = 0.15 and 0.30), periods 1 to 50 d on a 654-frequency grid, fitted by weighted least squares in offset and peak-to-peak fractional amplitude A_ptp. The claim sample is Tier 1, defined before the search by master colours 0.20 <= F087-F158 <= 0.90 mag and 0.00 <= F129-F158 <= 0.20 mag (2050 searched stars; magnitude tiers 17-19, 19-20.5, 20.5-22 reported). No star passes the frozen screen (template power >= 0.30, delta-chi2 >= 60, A_ptp >= 0.30, template SNR >= 8, template delta-chi2 at least 1.10x the sine delta-chi2 at the same period, phase coverage >= 0.60) in Tier 1 or in the full sample. The largest Tier-1 template delta-chi2 is 4983.2 (rid 99675, P=1.52 d, r=0.15, A_ptp=0.294). Within-filter scrambles through the identical screen give 0 passes in 6749 trials. Injected matched-r templates of A_ptp = 0.50 are recovered at the stated per-period rates in the attached tables (100 curves per configuration); recovery at A_ptp = 0.30 and for the mild r = 0.30 family is lower, as the sine-ratio cut is designed to reject near-sinusoids. With zero Tier-1 events, the 95% upper limit on the fraction of Tier-1 stars with an r = 0.15 template signal of A_ptp >= 0.50 is 0.4% (conservative minimum efficiency 0.330), and for A_ptp >= 0.30 is 0.8% (efficiency 0.190); the corresponding r = 0.30 limit at A_ptp >= 0.30 is 3.7%. No candidate is claimed, and no distance or period-luminosity statement is made.'
claim_type: null-result
status: candidate
kind: cepheid-template-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-pfac-cepheid-template-search-limits/screen_plane.png
    label: 'Frozen Cepheid-template screen plane: best peak-to-peak template amplitude versus template delta-chi2 for all 2,649 searched stars (Tier 1 orange, others blue) and 6749 scrambles (green). Red dashed lines are the frozen A_ptp >= 0.30 and delta-chi2 >= 60 cuts (the full screen also requires template power, SNR, sine-ratio and phase-coverage cuts); nothing passes.'
  - src: findings/assets/roman-pfac-cepheid-template-search-limits/folded_diagnostics.png
    label: 'Phase-folded light curves at the best template period of each diagnostic star (points by filter; black curve is the best template shifted vertically by -A_ptp/2 for display against the filter-normalised y). All vetted Tier-1 diagnostics fail the frozen screen on amplitude, sine-ratio, power or replication; none shows a clean fast-rise/slow-decline Cepheid waveform. Viewed individually.'
  - src: findings/assets/roman-pfac-cepheid-template-search-limits/injection_recovery.png
    label: 'Injection recovery through the identical frozen template screen (100 constant-ensemble curves per configuration). Panels by true rise fraction r. Matched r=0.15 templates are the headline family; r=0.30 (mild asymmetry) recovery is suppressed by construction by the template-beats-sine cut, and r=0.22 is a mismatch test.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1084 (PFAC deep field)
summary_rows:
- label: Stars searched
  value: '2,649 deepvar searchable stars; Tier 1 (claim sample) 2050'
  dim: 'AB 17-22 F158 point-like isolated (deepvar sample); Tier-1 colours F087-F158 0.20-0.90 and F129-F158 0.00-0.20 mag, frozen before the search; Tier 2 broad and outside counted'
- label: Template and grid
  value: 'asymmetric piecewise-linear sawtooth, r in (0.15, 0.30), P 1-50 d, 654 frequencies (step 1/(10T))'
  dim: 'synthetic family defined in the attached rules; no external templates; no period-luminosity claim'
- label: Screen passers (frozen cuts)
  value: '0 real (Tier 1 and full sample); 0 of 6749 scrambles'
  dim: 'power >=0.30, dchi2 >=60, A_ptp >=0.30, SNR >=8, template >=1.10x sine at same P, phase coverage >=0.60'
- label: Largest Tier-1 signal
  value: 'dchi2 4983.2, A_ptp 0.294 (rid 99675, P 1.52 d, r 0.15)'
  dim: 'fails the frozen screen (see vet table); folded curve viewed, no clean Cepheid waveform'
- label: Injection recovery
  value: 'see tables: per r/P/A_ptp (100 curves each); headline r=0.15, A_ptp=0.50 eff_min 0.330'
  dim: 'A_ptp=0.20 injections pass in 0% by construction of the 0.30 cut; period-within-3% and r-match reported separately'
- label: 95% limits (Tier 1, searched sample only)
  value: 'r=0.15 A_ptp>=0.50 fraction <0.4%; A_ptp>=0.30 <0.8%; r=0.30 A_ptp>=0.30 <3.7%'
  dim: '0 events, Poisson 3.0/(N x eff_min) per rise fraction; scoped to searched Tier-1 stars only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure Level-4 light curves reused read-only from the wave-3 deepvar aggregation in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'No 1-50 d Cepheid template >=30% ptp in 2050 Tier-1 PFAC stars; 2,649 searched, 0 passers'
  plot:
    mode: line
    x_label: Injected template peak-to-peak amplitude A_ptp (r=0.15)
    y_label: Fraction passing the frozen template screen (100 curves per period)
    y_ref: 0.5
    series:
    - label: "Template P=9 d, r=0.15"
      color: "#257de0"
      points:
      - [0.20, 0.000, 0.0]
      - [0.30, 0.270, 0.0]
      - [0.50, 0.600, 0.0]
    - label: "Template P=45 d, r=0.15"
      color: "#e07b39"
      points:
      - [0.20, 0.000, 0.0]
      - [0.30, 0.190, 0.0]
      - [0.50, 0.640, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tiers, template search, scrambles, injections, vetting, catalogues, figures and this entry from the read-only deepvar light curves named there.'
  data_inputs: 'Read-only wave-3 deepvar per-exposure Level-4 light curves, sample, ensemble offsets and jitter (program 1084 p00 aggregation) in this repository; Skydex index in this repository'
---

## Evidence

Rules were frozen in a dated file before any template statistic was computed on the real curves (attached): the synthetic template family and parameters, the 1-50 d grid, the Tier-1 colour cuts and magnitude tiers, every screen and vetting cut, the sine-best comparison, the scramble/injection plan, and the pixel/latent triggers. One dated implementation amendment (synthetic-curve test only: the sine-ratio cut by construction suppresses mild r=0.30 signals, so limits are reported per rise fraction) changed no screen threshold. The curves, ensemble offsets (5 cells corrected, maximum -5.7%, none excluded) and per-filter jitter (1.26-1.66%) are reused read-only from wave-3 deepvar (symmetric-sine search, 0 passers, PR 754); miradeep (red, >30 d trends, 0 passers), the BLS eclipse search and the microlens search used the same curves for disjoint signal shapes. Tier 1 is 2050 of the 2,649 searchable stars; the search itself was run on all 2,649, so non-Tier-1 pass rates are also recorded. No distance, luminosity, or period-luminosity claim is made anywhere: every quantity is an apparent template fit to normalised fluxes.

## Measured

- **Search.** For each star the pooled filter-normalised series (deepvar normalisation and jitter-inflated errors) was fitted with y = c + A_ptp * s(phase; r) over P = 1-50 d (654 frequencies), r = 0.15/0.30 and 20 phase offsets; the screen requires template power >= 0.30, delta-chi2 >= 60, A_ptp >= 0.30 (peak-to-peak; the analogue of deepvar's sine semi-amplitude >= 0.15), SNR >= 8, template delta-chi2 >= 1.10x the fundamental-sine delta-chi2 at the same period, and phase coverage >= 0.60. Result: **0 of 2,649 pass, and 0 of 2050 Tier-1 stars pass**. The largest Tier-1 template signal is rid 99675 (P = 1.52 d, r = 0.15, A_ptp = 0.294, delta-chi2 = 4983.2, power = 0.215); it fails the frozen screen. Folded curves for every vetted diagnostic were viewed (figure 2): they are dominated by scatter/outliers and do not show a clean fast-rise/slow-decline waveform repeating in phase across filters and date halves (per-filter and odd/even-date fixed-template refits, flag-excluded, uncorrected-flux and wild-cell-drop sensitivities, and aperture bright/faint ratios are tabulated per diagnostic; none is claim-ready).
- **Vetting and dedupe.** The claim-ready pool (Tier-1 screen passers) is empty, so the pixel spot-check trigger does not fire. Vetted diagnostics were checked by rid against the deepvar (11) and miradeep (8) diagnostic lists (columns in the vet table) and against the Skydex index (below); overlaps, where present, are reported in the table and are not candidates here either. Latent statement: no claim in this entry rests on a single visit or date, so the predecessor-exposure (latent-image) test is not triggered; the sample is AB >= 17 by construction, making self-latents numerically negligible (about 1e-4 of a median flux; neighbour latents are the concern the frozen test addresses if a future passer triggers pixel work). Pixel spot-checks were therefore not needed and not run.
- **Controls.** (a) Scrambles through the identical full template search: Tier-1 stars x3 plus all other searchable stars x1 within-filter time scrambles = 6749 trials, **0 passes**. Real and control pass counts are both zero at every frozen cut. (b) Constant ensemble: the real full-sample screen rate is 0 of 2,649. (c) Injections into 100 seeded constant-ensemble curves with their real times/errors/filters: matched templates (r = 0.15, 0.30) at P = 1.7/3.5/9/25/45 d and A_ptp = 0.20/0.30/0.50, plus r = 0.22 mismatch tests; per-configuration screen recovery, period-within-3% and correct-r rates are in the attached tables and figure 3. A_ptp = 0.20 passes in 0% by construction of the 0.30 cut. The r = 0.30 family is recovered less often by construction: the template-beats-sine cut (1.10x) rejects near-sinusoidal shapes, and a synthetic r = 0.30 signal sits at ratio ~1.06.
- **Catalogue checks.** Skydex index via match.py for the 8 vetted diagnostics: within 10 arcsec there are 6 matches in 6 findings, all for other searches' table rows at these positions — rid 62029 at 0.01-0.02 arcsec in the grism emission-line, TDE-search and variable-nuclei tables; rid 819559 named in the eclipse-BLS and RCB-fade entries' text; rid 89205 at 9.09 arcsec in a T-dwarf candidate table — and none for the other five diagnostics. Within 60 arcsec there are 70 matches in 17 findings, all neighbouring-source rows. No diagnostic is a claimed candidate here. SIMBAD: **not checked** (Harvard TAP must-return control cone failed with HTTP 400). VSX: **not checked** (on-disk bycatch tables contain zero PFAC-box rows; VizieR TAP control failed with HTTP 404). Nothing has been submitted to SIMBAD, VSX or any other index.

## Inferred

Within Tier 1, the fraction of stars with an r = 0.15 Cepheid-template signal of A_ptp >= 0.50 (peak-to-peak) is below 0.4% at 95% confidence (0 events in 2050 stars; Poisson 3.0/(N x 0.330 minimum efficiency)); for A_ptp >= 0.30 the limit is 0.8%, and for the mild r = 0.30 family at A_ptp >= 0.30 it is 3.7% with its own efficiency. These limits rule out large-amplitude strongly-asymmetric template variables in the searched Tier-1 stars over this baseline; they do not rule out smaller amplitudes (below the 0.30 peak-to-peak cut), near-sinusoidal Cepheid shapes (the sine-ratio cut rejects them by design — deepvar's sine search is the complementary constraint), templates with rise fractions outside the tested family, periods whose phase coverage on 12 nights is poor, or Cepheids outside the Tier-1 colour/magnitude sample (bluer, redder, fainter than AB 22 or brighter than AB 17, extended or crowded). An asymmetric periodic fit alone would in any case not establish a classical Cepheid against RR Lyrae, eclipsing, or alias alternatives; no such object is claimed here.

## Confidence

High confidence in the negative result for strongly skewed, large-amplitude templates: the screen is measured to recover injected r = 0.15 signals at the tabulated rates, scrambles return zero passers in 6749 trials, and the largest Tier-1 signal fails the screen by the tabulated margins rather than on a near-threshold judgement. Confidence is deliberately not claimed for mild-asymmetry (r = 0.30) completeness, for A_ptp near the 0.30 cut, or for periods with poor phase coverage on 12 nights. Analytic false-alarm probabilities are not used: all conclusions rest on the frozen cuts plus scrambles and injections through the identical code.

## Left out

- The 195 imaging exposures of the full 445-exposure program-1084 index not in the deepvar cached 250-exposure set (mostly F158/F184 interleaved in the same visits): outside the reused light-curve product. Adding them would lengthen coverage within nights, not the 66.7 d span.
- Stars outside Tier 1 (blue/redder colours, non-finite colours) and outside the deepvar frozen sample (fainter than AB 22, brighter than AB 17, extended, crowded, or insufficient coverage): searched or excluded as stated, but not claim-eligible Cepheid candidates.
- Per-filter amplitude freedom: the primary fit pools filter-normalised fluxes with a single A_ptp in all bands (deepvar convention). Real Cepheid amplitudes fall with wavelength; the per-filter fixed-template refits in vetting bound this for diagnostics, but a dedicated wavelength-dependent-amplitude template search was outside the frozen rules.
- Rise fractions other than 0.15/0.30 (tested only via the r = 0.22 mismatch injections) and smooth (Fourier) Cepheid shapes: the piecewise-linear family is a stated synthetic approximation, not an empirical template library.
- SIMBAD and VSX were not checked successfully unless the attached log shows a passing control; a diagnostic later identified as a known variable would be flagged known only after a working cone service is available. Pixel verification was not run because no star passed the frozen screen to trigger it; no claim here rests on pixels or on a single visit.

## Open questions

- How many genuine yellow supergiants does the PFAC line of sight contain at AB 17-22? Tier 1 (2050 stars) is colour-selected only; parallaxes or spectroscopy would be needed to separate Cepheid progenitors from the dominant foreground/background mix.
- Would a wavelength-dependent amplitude (larger in F087 than F184) template, or a smooth Fourier Cepheid family, recover signals that the pooled piecewise-linear screen rejects — and at what scramble cost on 12 nights?
- What produces the largest Tier-1 template signals (e.g. rid 99675)? The vet table gives the per-filter/flag/ensemble/wild-cell breakdowns; deeper cadence (the 195 missing exposures) would test whether they are aliasing/systematic artefacts.
