---
id: roman-pfac-small-depth-transit-dip-candidates
name: 'Roman commissioning images: four small-depth transit-like dip candidates in the PFAC deep field (program 1084), with depth completeness'
short_description: '4 small-depth (2-3%) dip candidates pass frozen BLS vetting on 963 bright PFAC stars; 1% depths undetectable'
claim: 'A frozen small-depth Box Least Squares (BLS) transit search (periods 0.5-10 d, depths 0.005-0.15) on the bright subset of the PFAC deep-field (program 1084) deepvar catalogue light curves (963 stars, AB F158 <= 19.0) passes 82 real screen candidates versus 21 time-scrambled and 153 inverted controls. Four candidates pass every frozen claim-ready test (per-star scrambles, >=2 transit events on >=2 dates with consistent depths, flat out-of-transit flux, wild-cell removal, odd-even consistency, L2 pixel whole-PSF dimming, and a latent-predecessor numeric check): rid 41931 (P=1.5612 d, depth 3.3%), rid 126903 (P=2.2897 d, depth 3.4%), rid 448283 (P=1.5575 d, depth 2.1%) and rid 527920 (P=0.6329 d, depth 2.5%). They are reported as dip candidates, not planets: their fitted box duties are broad (10-15%), the pixel confirmations rest on 2-versus-2 aperture medians, and the inverted-control ensemble passes the screen more often than the real data, so folded systematics remain a viable explanation for part or all of the population. Injected box transits (duty 0.05) into real constant bright-star curves are recovered at the correct period in at most 4.0% of trials at depth 0.01 (P=0.7 d precise 4.0%; P=2 d precise 2.0%; P=5 d precise 0.7%; P=9 d precise 0.7%), P=0.7 d precise 15.3%; P=2 d precise 0.0%; P=5 d precise 1.3%; P=9 d precise 0.0% at depth 0.03, and P=0.7 d precise 25.3%; P=2 d precise 3.3%; P=5 d precise 2.0%; P=9 d precise 2.7% at depth 0.10: the magnitude-independent ~1.5% per-point jitter floor makes 1% depths undetectable at the frozen SNR>=7 cut at any brightness in this aggregation. The pfaceclipse deep-eclipse artefact passers (rid 61772, 78397, 819559) are in the depth>0.15 overlap diagnostic here and are not claimed.'
claim_type: candidate-population
batch_count: 4
status: candidate
kind: small-depth-transit-dip-candidates
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-pfac-small-depth-transit-dip-candidates/folded_candidates.png
    label: 'Phase-folded catalogue light curves for the 4 claim-ready dip candidates (red crosses in-transit, red shading the fitted box, red line the fitted depth; right panels zoomed). The fitted boxes are broad (durations 0.24, 0.24, 0.24 and 0.08 d; duties 15, 10, 15 and 13 per cent), so these are eclipse/spot-like dips as much as planet-like transits; per-event depths and pixel apertures are in the text and bundled tables.'
  - src: findings/assets/roman-pfac-small-depth-transit-dip-candidates/screen_plane.png
    label: 'Frozen small-depth BLS screen plane (depth versus SNR power) for the 963 bright-subset real curves (blue), within-filter time scrambles (orange) and inverted curves (green); cuts at SNR 7 and depths 0.005/0.15. The inverted ensemble passes the frozen screen (153) more often than the real data (82), showing the screen at ~2% depths is systematics-dominated; only the full claim-ready vetting separates candidates.'
  - src: findings/assets/roman-pfac-small-depth-transit-dip-candidates/injection_recovery.png
    label: 'Box-transit injection recovery (duty cycle 0.05, 150 real constant bright-star curves per configuration): frozen-screen pass fraction (solid) and correct-period (within 3%) fraction (dashed) at depths 0.01 (red), 0.03 (orange) and 0.10 (blue). Pass fractions at depth 0.01 are false passes from the curves own systematics; precise recovery is the headline sensitivity and is near zero at 1%, <=15% at 3% and <=25% at 10% (period 0.7 d only).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: 265.251884
  dec_deg: 73.000029
  epoch_mjd: 61314.33
identifiers:
- Roman WFI program 1084 (PFAC deep field), deepvar rid 41931 (lead candidate); also rid 126903, 448283, 527920
summary_rows:
- label: Bright subset searched (frozen)
  value: '963 of 2,649 searchable deepvar stars'
  dim: 'searchable AND AB F158 <=19.0 AND median catalogue dy <=0.0025 AND median total error <=0.0165; full subset searched (no top-SNR truncation); 250 exposures, 12 nights, 66.7 d'
- label: Frozen screen
  value: '82 real; 21 scrambled; 153 inverted (of 963 each)'
  dim: 'SNR>=7, depth 0.005-0.15, depth SNR>=7, >=6 in-transit points, >=2 dates/cycles, top-date <=70%, odd-even, excl-top-date depth, per-date dipping means; 245 real stars are depth>0.15 overlap diagnostics (pfaceclipse regime)'
- label: Claim-ready dip candidates
  value: '4 of 82 passers (rid 41931, 126903, 448283, 527920)'
  dim: 'all frozen claim-ready tests (scramble50, per-event, flat-OOT, wild-cell, odd-even testable, pixel, latent, dedupe); depths 2.1-3.4%, periods 0.63-2.29 d, duties 10-15%'
- label: Injection precise recovery (duty 0.05)
  value: 'depth 0.01: P=0.7 d precise 4.0%; P=2 d precise 2.0%; P=5 d precise 0.7%; P=9 d precise 0.7%'
  dim: 'depth 0.03: P=0.7 d precise 15.3%; P=2 d precise 0.0%; P=5 d precise 1.3%; P=9 d precise 0.0%; depth 0.10: P=0.7 d precise 25.3%; P=2 d precise 3.3%; P=5 d precise 2.0%; P=9 d precise 2.7%; 150 constant bright stars per configuration, identical screen'
- label: 95% limits on additional transiting fraction (precise efficiency)
  value: 'depth 0.03: P=0.7 d <2.03%; P=2 d no constraint (precise efficiency 0); P=5 d <23.36%; P=9 d no constraint (precise efficiency 0)'
  dim: 'depth 0.01: P=0.7 d <7.79%; P=2 d <15.58%; P=5 d <46.73%; P=9 d <46.73%; depth 0.10: P=0.7 d <1.23%; P=2 d <9.35%; P=5 d <15.58%; P=9 d <11.68%; Poisson <3.0/(963 x precise efficiency); pass-based limits would be optimistic (false passes)'
- label: Depth floor
  value: '1% depths undetectable at SNR>=7 at any brightness in this sample'
  dim: 'per-point scatter is jitter-dominated and flat with magnitude (robust MAD ~0.014 at AB 17-22; per-filter jitter 1.26-1.66%)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure Level-4 light curves reused read-only from the wave-3 deepvar aggregation in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 4 dip candidates (2-3% depths) pass all frozen tests on 963 bright PFAC stars, but 1% transits are below the jitter floor
  plot:
    mode: line
    x_label: Injected transit depth (fractional), duty 0.05
    y_label: Fraction recovered at correct period (150 curves per period)
    y_ref: 0.5
    series:
    - label: "P=0.7 d precise"
      color: "#257de0"
      points:
      - [0.01, 0.040, 0.0]
      - [0.03, 0.153, 0.0]
      - [0.1, 0.253, 0.0]
    - label: "P=2 d precise"
      color: "#e07b39"
      points:
      - [0.01, 0.020, 0.0]
      - [0.03, 0.000, 0.0]
      - [0.1, 0.033, 0.0]
reproduce:
  command: 'bash findings/code/roman-pfac-small-depth-transit-dip-candidates/run_all.sh (from the project root in the private repository; steps: findings/code/roman-pfac-small-depth-transit-dip-candidates/01_bls.py real, scramble, inverted, inject; findings/code/roman-pfac-small-depth-transit-dip-candidates/02_vet.py; findings/code/roman-pfac-small-depth-transit-dip-candidates/04_catalogues.py; findings/code/roman-pfac-small-depth-transit-dip-candidates/03_figures_summary.py; findings/code/roman-pfac-small-depth-transit-dip-candidates/03b_folded_candidates.py; findings/code/roman-pfac-small-depth-transit-dip-candidates/05_make_entry.py; ranged L2 reads via findings/code/roman-pfac-small-depth-transit-dip-candidates/calio.py; frozen rules in findings/code/roman-pfac-small-depth-transit-dip-candidates/RULES.md; bundled tables in findings/code/roman-pfac-small-depth-transit-dip-candidates/tables.txt)'
  data_inputs: 'Read-only deepvar PFAC light curves, sample, coverage, ensemble-offset and jitter tables in this repository (work/muse_deepvar/results); full 445-exposure program-1084 index for latent predecessors; public Roman bucket L2/L4 via ranged reads for passers only; Skydex index in this repository'
---

## Evidence

Rules were frozen in a dated file on 2026-12-13 before any BLS search on the bright subset (attached as findings/code/roman-pfac-small-depth-transit-dip-candidates/RULES.md), then amended once for reporting only (precise versus pass recovery; no cut changed, see the dated amendment there). The bright subset was defined from the deepvar catalogue errors before searching: per-star robust scatter is flat with magnitude (MAD ~0.014 at AB 17-22) while catalogue errors fall steeply, so the scatter is the deepvar per-filter jitter (1.26-1.66%) and 1% depths are arithmetically undetectable at the frozen SNR>=7 cut at any brightness (folded SNR ~ depth x sqrt(N_in)/0.0148). The searched subset (963 stars, AB F158 <=19.0, median catalogue dy <=0.0025) is where photon noise is negligible against that floor; the full subset was searched with no top-SNR truncation. Corrections were copied exactly from deepvar/pfaceclipse (five ensemble-offset cells >=2% divided out, worst 2026-12-06 F087 -5.7%; jitter in quadrature; no image_flags cut). BLS grid: periods 0.5-10 d in three bands, durations 0.02-0.64 d, df=1/(10x66.7 d), astropy BoxLeastSquares objective snr.

## Measured

- **Real versus controls.** Frozen screen: 82 real, 21 within-filter scrambled, 153 inverted, of 963 each. That inverted curves pass more often than real curves is the central caveat of this search: at ~2% depths and SNR 7-10 the screen selects folded systematics (visit-scale offsets, wild cells), and scrambling (which destroys time-correlated structure) understates the false-alarm rate. The claim-ready vetting below is what separates the 4 candidates, and even they should be read against that background.
- **The 4 claim-ready candidates.** Each passes every frozen claim-ready test as written (all 82 passers were vetted identically; per-object verdicts for all 82 are in the bundled tables):
**rid 41931** (RA 265.25188, Dec 73.00003; AB F158 17.74): P=1.5612 d, box duration 0.24 d (duty 15.4%), depth 0.0329, BLS SNR 9.3, 17 in-transit points on 4 dates / 4 cycles; scramble50 p=0.020 (0 of 50 exceed; the minimum achievable value 1/51), 4 events with depth >=40% of the folded depth on >=2 dates, flat-OOT MAD 0.0164 with OOT range 0.0095, depth without its top (date,filter) cell 0.0287, odd-even ok=1, pixel dip pixel in/out dip fraction=0.0443 vs catalogue depth=0.0329, latent: latent_fail_points=0 checked_rows=7 failed_downloads=0; predecessor statement: estimated latent <20% of deviation on checked rows.
**rid 126903** (RA 264.91502, Dec 73.23236; AB F158 18.52): P=2.2897 d, box duration 0.24 d (duty 10.5%), depth 0.0343, BLS SNR 8.4, 16 in-transit points on 4 dates / 3 cycles; scramble50 p=0.020 (0 of 50 exceed; the minimum achievable value 1/51), 3 events with depth >=40% of the folded depth on >=2 dates, flat-OOT MAD 0.0154 with OOT range 0.0148, depth without its top (date,filter) cell 0.0288, odd-even ok=1, pixel dip pixel in/out dip fraction=0.0431 vs catalogue depth=0.0343, latent: latent_fail_points=0 checked_rows=2 failed_downloads=0; predecessor statement: estimated latent <20% of deviation on checked rows.
**rid 448283** (RA 263.41084, Dec 73.01591; AB F158 18.40): P=1.5575 d, box duration 0.24 d (duty 15.4%), depth 0.0213, BLS SNR 8.0, 34 in-transit points on 5 dates / 4 cycles; scramble50 p=0.020 (0 of 50 exceed; the minimum achievable value 1/51), 4 events with depth >=40% of the folded depth on >=2 dates, flat-OOT MAD 0.0122 with OOT range 0.0040, depth without its top (date,filter) cell 0.0187, odd-even ok=1, pixel dip pixel in/out dip fraction=0.0282 vs catalogue depth=0.0213, latent: latent_fail_points=0 checked_rows=7 failed_downloads=0; predecessor statement: estimated latent <20% of deviation on checked rows.
**rid 527920** (RA 263.32815, Dec 72.97345; AB F158 17.80): P=0.6329 d, box duration 0.08 d (duty 12.6%), depth 0.0253, BLS SNR 7.6, 18 in-transit points on 3 dates / 3 cycles; scramble50 p=0.020 (0 of 50 exceed; the minimum achievable value 1/51), 3 events with depth >=40% of the folded depth on >=2 dates, flat-OOT MAD 0.0133 with OOT range 0.0084, depth without its top (date,filter) cell 0.0280, odd-even ok=1, pixel dip pixel in/out dip fraction=0.0209 vs catalogue depth=0.0253, latent: latent_fail_points=0 checked_rows=9 failed_downloads=0; predecessor statement: estimated latent <20% of deviation on checked rows.
Pixel caveats, stated plainly: each pixel test compares the median aperture of 2 in-transit exposures with 2 out-of-transit exposures, often across detectors/filters (mosaic dithers move the star), with aperture systematics of a few per cent; the candidate pixel dips (2.1-4.4%) are only 1-1.5x the in-transit catalogue depths and would not survive a stricter same-position-cluster requirement in every case (e.g. rid 448283: in apertures 132,218/132,606 nJy on detector 10 versus out 138,549/133,963 nJy on detector 17). The latent-predecessor numeric check (1.2e-4 persistence, back-1/back-2, same detector/pixel in the full 445-exposure index) gives 0 fail points for all 4 (checked rows in the table; predecessor statement: estimated latent <20% of the deviation on every checked row; no failed downloads for these four). Broad fitted duties (10-15%) mean these are dip candidates whose box may be fitting the trough of rotational/ellipsoidal variability or a sine; a planet interpretation needs a narrow-duty refit and follow-up photometry, neither of which this frozen search provides.
- **Injections (headline sensitivity).** Box transits (duty 0.05) into 150 real constant bright-star curves at depths 0.01/0.03/0.10 x periods 0.7/2/5/9 d, identical screen: precise (correct-period) recovery at depth 0.01 is P=0.7 d precise 4.0%; P=2 d precise 2.0%; P=5 d precise 0.7%; P=9 d precise 0.7%; at 0.03, P=0.7 d precise 15.3%; P=2 d precise 0.0%; P=5 d precise 1.3%; P=9 d precise 0.0%; at 0.10, P=0.7 d precise 25.3%; P=2 d precise 3.3%; P=5 d precise 2.0%; P=9 d precise 2.7%. Screen-pass fractions are higher (8-31%) but are dominated by false passes from the host curves own systematics (depth-0.01 curves pass at 8-12% with almost no correct periods), so precise recovery is the sensitivity. Harmonic (P/2 or 2P) fractions are tabulated in the bundle (<=11%).
- **Catalogue checks.** Skydex index (10 arcsec, checked 2026-12-13): rid 41931, 126903 and 448283 have no match; rid 527920 coincides at 0.02 arcsec with a PFAC T-dwarf-candidate table row (a position coincidence with another search table, not a variable-star identification). VSX: not checked per-object; the on-disk VSX bycatch tables (368,570 rows) contain zero rows in the PFAC box. SIMBAD: not checked; the Harvard TAP mirror returned HTTP 400 on the Sirius control query, so per-object queries were not trusted. The pfaceclipse passers (rid 61772 depth 0.75 and rid 78397 depth 0.22 are in the bright subset as depth>0.15 overlap diagnostics, rid 819559 is not bright) are artefacts already rejected there on pixel/scramble grounds and are never claimed here. Nothing has been sent to VSX or any other index.

## Inferred

Four of 963 bright stars (4) pass a vetting chain designed to reject folded systematics, which is more than the scrambled ensemble suggests by chance but fewer than the inverted ensemble produces at screen level; the honest reading is that 0-4 of these are genuine periodic dips and the population is consistent with a mixture of shallow eclipsing/rotational variables and folded visit-scale systematics that happen to survive flat-OOT and pixel-median tests. The completeness measurement is the durable result: with a magnitude-independent ~1.5% jitter floor, this catalogue aggregation cannot reach 1% transits at any defensible SNR cut, reaches 3% depths only at short periods (precise recovery 15% at P=0.7 d, ~0% at P>=2 d for duty 0.05), and reaches 10% depths well only at P=0.7 d (25%). The corresponding 95% limits on an additional transiting fraction above the 4 candidates are weak (depth 0.03: P=0.7 d <2.03%; P=2 d no constraint (precise efficiency 0); P=5 d <23.36%; P=9 d no constraint (precise efficiency 0)) and at depth 0.01 the limits are weaker still (depth 0.01: P=0.7 d <7.79%; P=2 d <15.58%; P=5 d <46.73%; P=9 d <46.73%). A deeper search on this field needs the full 445-exposure index, pixel-level photometry avoiding the wild catalogue cells, or a per-cell jitter model.

## Confidence

Moderate confidence that the 4 named objects show real periodic dips in both catalogue fluxes and pixel apertures at the stated periods (they pass independent pixel, per-event and scramble tests as frozen), but low confidence that they are planet transits specifically (broad duties, marginal 2-versus-2 pixel medians, and an inverted-control background larger than the real screen population). High confidence in the completeness statement: it follows arithmetically from the measured magnitude-independent scatter and is confirmed by the near-zero precise recovery of depth-0.01 injections.

## Left out

- The 195 imaging exposures of the full 445-exposure program-1084 index not in the cached 250-exposure deepvar set.
- Stars outside the bright subset (AB_F158>19.0), periods outside 0.5-10 d, durations outside the frozen bands, depths >0.15 (pfaceclipse regime; rid 61772/78397 overlap diagnostics are in the bundle) or <0.005, non-box shapes beyond the box approximation, and single transits (frozen cuts require >=2 events on >=2 dates by design).
- SIMBAD and per-object VSX were not checked successfully (see Measured); a candidate that is a known variable would be flagged only with a working cone service for this field. Pixel vetting used ranged L2 reads of needed exposures only, deleted/not retained after measurement.

## Open questions

- Do the 4 candidates survive a narrow-duty (trapezoid) refit and a same-position-cluster pixel toggle test (the rid819559 test that rejected a pfaceclipse passer)? Their duties (10-15%) and cross-detector pixel comparisons leave this open.
- Would per-(date,filter)-cell jitter modelling or pixel-level forced photometry on the full 445-exposure index push precise recovery at 3% depths above ~15% at P>=2 d?
- What produces the inverted-control excess (153 screen passes)? If the wild-cell/visit-offset systematics are per-cell rather than per-star, a cell-level correction could lower the artefact floor for every catalogue-level dip search on this aggregation.
