---
id: roman-ecliptic-crosstalk-coefficients-1020-1083
name: 'Roman WFI crosstalk coefficients in the ecliptic fields (programs 1020 and 1083), per exposure time'
short_description: 'Crosstalk coefficients per pair at 120/294/307 s in ecliptic 1020/1083, with shifted controls and planted recovery'
claim: 'Same-exposure electrical crosstalk coefficients measured, per exposure-time stratum and never pooled across strata, in Roman WFI commissioning programs 1020 (120.17 s and 306.76 s) and 1083 (294.11 s). Forced Level-2 aperture photometry at the readout-simultaneous victim positions of 2493 bright isolated catalogue sources (1752 pass the measured-source QA of Amendment A1) in 9 selected exposures (3 per stratum; filters f062, f106, f158), with shifted-pixel controls at every victim, an intra-detector channel family (same-direction and mirrored readout channels in the same row) and an inter-detector family (same, flipx, flipy and flipboth readout positions on the other 17 detectors). Frozen per-pair detection gate (n at least 25 clean sources, median coefficient over 3 bootstrap sigmas, shifted-control median below half the victim median, raw victim sign agreement): 2 detected pair(s) in the all-source analysis and 2 in the saturated-source subset. Detected pairs (all sources): S120 wfi02->wfi05_same median -2.613e-05 +/- 7.473e-06 (n=27); S307 wfi01->wfi11_flipx median -2.708e-04 +/- 7.943e-05 (n=27). Per stratum and family: S120 INTRA pairs tested 5, detected 0 (pooled within stratum sensitivity: n=23442, median -1.020e-06 +/- 3.154e-07, shifted-control median -1.924e-07); S120 INTER pairs tested 407, detected 1 (pooled within stratum sensitivity: n=26164, median 2.310e-08 +/- 2.366e-07, shifted-control median 5.621e-08); S307 INTRA pairs tested 0, detected 0 (pooled within stratum sensitivity: n=14527, median -7.983e-07 +/- 8.476e-07, shifted-control median -1.267e-06); S307 INTER pairs tested 65, detected 1 (pooled within stratum sensitivity: n=16902, median 4.940e-07 +/- 8.285e-07, shifted-control median -1.908e-06); S294 INTRA pairs tested 29, detected 0 (pooled within stratum sensitivity: n=24164, median -1.571e-07 +/- 8.911e-08, shifted-control median -1.190e-07); S294 INTER pairs tested 493, detected 0 (pooled within stratum sensitivity: n=27239, median -3.165e-08 +/- 8.879e-08, shifted-control median -5.030e-08). The planted-recovery test gives planted copies recovered with median recovered/injected ratio 0.994 (16-84%: 0.954-1.021, n=12, gate pass True). No new source is claimed; this is a detector-characterisation measurement, and pairs failing the gate are reported as coefficients with bootstrap errors (limits at the tabulated level), not as detections. Per-pair coefficients for every tested pair are in the bundled pair tables; pooling is within a stratum only and is labelled as a sensitivity summary.'
claim_type: measurement
status: candidate
kind: ecliptic-crosstalk-coefficient-measurement
batch_count: 2493
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-ecliptic-crosstalk-coefficients-1020-1083/crosstalk_stamps.png
    label: 'Pixel stamps for the strongest pair per stratum and family: source stamp, victim stamp at the readout-simultaneous position, and shifted control (+37,-29 px). Cyan cross = measured centre. Diagnostics at victim positions, not claimed sources.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-ecliptic-crosstalk-coefficients-1020-1083/crosstalk_pairs.png
  figure_caption: 'Per-pair median crosstalk coefficients with the frozen detection gate applied (open markers = detected pairs). Top row INTRA: median coefficient versus readout-channel separation, same-direction and mirrored channels. Bottom row INTER: versus readout-position transform on the other detectors. Columns are the three exposure-time strata (S120 120 s, S307 307 s, S294 294 s), never pooled.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI crosstalk coefficient measurement in programs 1020 and 1083
summary_rows:
- label: 'Searched'
  value: '9 selected exposures (3 per stratum S120/S307/S294; filters f062/f106/f158); 242018 victim measurements, 132438 clean; 2493 bright isolated sources, 1752 QA-clean'
  dim: 'Earliest exposure per stratum and filter in segments of at most 4 exposures; 1083 stare segments excluded by the frozen rule'
- label: 'Detected pairs (all sources)'
  value: '2 pairs pass all four frozen gate conditions; saturated subset 2 pairs'
  dim: 'Gate: n at least 25 clean, median over 3 bootstrap sigmas, shifted-control median below half the victim median, raw victim sign agreement'
- label: 'Planted recovery'
  value: 'planted copies recovered with median recovered/injected ratio 0.994 (16-84%: 0.954-1.021, n=12, gate pass True)'
  dim: 'Known-coefficient stamps planted at computed victim positions and recovered with the identical aperture code'
- label: 'S120 INTRA pairs'
  value: 'tested 5 pairs, detected 0'
  dim: 'Pair tables bundled per stratum and family; pooling within a stratum only'
- label: 'S120 INTER pairs'
  value: 'tested 407 pairs, detected 1'
  dim: 'Pair tables bundled per stratum and family; pooling within a stratum only'
- label: 'S307 INTRA pairs'
  value: 'tested 0 pairs, detected 0'
  dim: 'Pair tables bundled per stratum and family; pooling within a stratum only'
- label: 'S307 INTER pairs'
  value: 'tested 65 pairs, detected 1'
  dim: 'Pair tables bundled per stratum and family; pooling within a stratum only'
- label: 'S294 INTRA pairs'
  value: 'tested 29 pairs, detected 0'
  dim: 'Pair tables bundled per stratum and family; pooling within a stratum only'
- label: 'S294 INTER pairs'
  value: 'tested 493 pairs, detected 0'
  dim: 'Pair tables bundled per stratum and family; pooling within a stratum only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 (ecliptic field visits and strip) and 1083 (Orion strip and stare); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Ecliptic crosstalk coefficients per pair at 120/294/307 s with shifted controls; no source claimed'
reproduce:
  command: 'sh findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/run_all.sh'
  files:
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/RULES.md
    label: 'Frozen dated rules (2026-12-14) written before any victim flux was measured'
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/loadgate.py
    label: 'Portable 1-minute-load reading for the gate'
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/xtalklib.py
    label: 'Integer-centre forced aperture photometry shared by the measurement and planted scripts'
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/01_inventory.py
    label: 'On-disk exposure audit and frozen exposure selection for programs 1020/1083'
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/02_select.py
    label: 'Bright isolated source selection from Level-4 catalogues of the selected exposures'
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/03_measure.py
    label: 'Forced Level-2 photometry at INTRA and INTER victim positions with shifted controls'
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/03b_planted.py
    label: 'Standalone planted-coefficient recovery test'
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/04_fit.py
    label: 'Per-pair coefficients with bootstrap errors, frozen detection gate, family summaries, compact pair tables'
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/05_fig.py
    label: 'Coefficient figure, planted figure and stamp figure'
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/calio.py
    label: 'HTTP range reader for Level-2 cal images'
  - path: findings/code/roman-ecliptic-crosstalk-coefficients-1020-1083/catread.py
    label: 'HTTP range reader for Level-4 catalogue columns'
  - path: findings/assets/roman-ecliptic-crosstalk-coefficients-1020-1083/crosstalk_pairs.png
    label: 'Main figure: per-pair median coefficients per stratum and family with detected pairs highlighted'
  - path: findings/assets/roman-ecliptic-crosstalk-coefficients-1020-1083/crosstalk_stamps.png
    label: 'Stamp figure: source, victim and shifted-control stamps for the strongest pair per stratum and family'
  - path: findings/assets/roman-ecliptic-crosstalk-coefficients-1020-1083/planted.png
    label: 'Planted recovery: recovered versus injected coefficients'
  - path: findings/assets/roman-ecliptic-crosstalk-coefficients-1020-1083/tables.txt
    label: 'Fit tables: family summaries, detected pairs, transform and channel-separation summaries, controls, planted result, counts'
  - path: findings/assets/roman-ecliptic-crosstalk-coefficients-1020-1083/inventory_summary.txt
    label: 'Selected exposures under the frozen rule'
  - path: findings/assets/roman-ecliptic-crosstalk-coefficients-1020-1083/pairs_S120_INTRA.txt
    label: 'Per-pair coefficients (S120 INTRA, all sources, n at least 10): pair, kind, channel separation, n, median, bootstrap SE, control median, raw median, detected flag'
  - path: findings/assets/roman-ecliptic-crosstalk-coefficients-1020-1083/pairs_S120_INTER.txt
    label: 'Per-pair coefficients (S120 INTER, all sources, n at least 10): pair, kind, channel separation, n, median, bootstrap SE, control median, raw median, detected flag'
  - path: findings/assets/roman-ecliptic-crosstalk-coefficients-1020-1083/pairs_S307_INTRA.txt
    label: 'Per-pair coefficients (S307 INTRA, all sources, n at least 10): pair, kind, channel separation, n, median, bootstrap SE, control median, raw median, detected flag'
  - path: findings/assets/roman-ecliptic-crosstalk-coefficients-1020-1083/pairs_S307_INTER.txt
    label: 'Per-pair coefficients (S307 INTER, all sources, n at least 10): pair, kind, channel separation, n, median, bootstrap SE, control median, raw median, detected flag'
  - path: findings/assets/roman-ecliptic-crosstalk-coefficients-1020-1083/pairs_S294_INTRA.txt
    label: 'Per-pair coefficients (S294 INTRA, all sources, n at least 10): pair, kind, channel separation, n, median, bootstrap SE, control median, raw median, detected flag'
  - path: findings/assets/roman-ecliptic-crosstalk-coefficients-1020-1083/pairs_S294_INTER.txt
    label: 'Per-pair coefficients (S294 INTER, all sources, n at least 10): pair, kind, channel separation, n, median, bootstrap SE, control median, raw median, detected flag'
---

## Evidence

The only prior crosstalk work in this project is a candidate-specific veto test in program 1062 (two difference candidates checked against readout-simultaneous positions), which measured no coefficient and covered neither ecliptic program; this entry is the coefficient measurement for programs 1020 and 1083. Crosstalk here is same-exposure electrical coupling between readout channels: the detector is read through 32 channels of 128 raw columns (raw column = science column + 4, neighbouring channels in opposite directions), so a bright source pixel must also appear, scaled by the pair coefficient, at the columns read at the same instant through the other channels of the same detector (INTRA, same row, same-direction and mirrored columns) and possibly at the readout position on other detectors read at the same time (INTER, tested at the same, flipx, flipy and flipboth positions, since the mounting orientations differ). Persistence (latent charge in a later exposure at the same pixel) is a different effect, measured for these fields in the ecliptic persistence entry; nothing here re-measures it. The attached main figure shows every tested pair median per stratum and family; the stamp figure shows source, victim and shifted-control stamps for the strongest pair in each stratum and family.

## Measured

- **Exposures and sources (frozen rules).** Selected exposures: S120 r0102005048001001001_0001 f062 (120.17 s, 2026-11-29T18:42:13.920); S120 r0102005058001001001_0001 f106 (120.17 s, 2026-11-29T19:59:39.395); S120 r0102005008001001001_0001 f158 (120.17 s, 2026-11-29T13:39:01.981); S307 r0102001002001001001_0001 f062 (306.76 s, 2026-09-15T08:20:41.637); S307 r0102001002001003001_0001 f106 (306.76 s, 2026-09-15T09:05:55.190); S307 r0102001002001005001_0001 f158 (306.76 s, 2026-09-15T09:50:00.055); S294 r0108303005001002001_0001 f062 (294.11 s, 2026-10-08T09:55:08.079); S294 r0108303005001003001_0001 f106 (294.11 s, 2026-10-08T12:10:12.154); S294 r0108303005001004001_0001 f158 (294.11 s, 2026-10-08T14:33:52.018). Bright isolated sources (AB(kron) below 19, 60 px from edges, no brighter-than-1-percent neighbour within 12 px, at most 20 brightest per detector): 2493 sources across the three strata. Victim measurements: 242018 aperture measurements at readout-simultaneous positions, 132438 clean (victim and used shifted apertures DQ-clean, finite fluxes). Victims with a catalogue source within 18 px, or with no eligible shifted control, were excluded before measurement.
- **Per-pair coefficients.** Median victim-minus-shifted coefficient over source flux, with 400-resample bootstrap errors, per (stratum, family, pair), for INTRA (channel pair and kind) and INTER (detector pair and transform); saturated-source subset tabulated in tables.txt. Detected pairs under the frozen four-condition gate (all sources): S120 wfi02->wfi05_same median -2.613e-05 +/- 7.473e-06 (n=27); S307 wfi01->wfi11_flipx median -2.708e-04 +/- 7.943e-05 (n=27). Saturated subset detected: S120 wfi02->wfi05_same median -2.613e-05 +/- 6.393e-06 (n=25); S120 wfi16->wfi17_flipx median -1.099e-05 +/- 3.651e-06 (n=28).
- **S120 INTRA.** pairs tested 5, detected 0 (pooled within stratum sensitivity: n=23442, median -1.020e-06 +/- 3.154e-07, shifted-control median -1.924e-07).
- **S120 INTER.** pairs tested 407, detected 1 (pooled within stratum sensitivity: n=26164, median 2.310e-08 +/- 2.366e-07, shifted-control median 5.621e-08).
- **S307 INTRA.** pairs tested 0, detected 0 (pooled within stratum sensitivity: n=14527, median -7.983e-07 +/- 8.476e-07, shifted-control median -1.267e-06).
- **S307 INTER.** pairs tested 65, detected 1 (pooled within stratum sensitivity: n=16902, median 4.940e-07 +/- 8.285e-07, shifted-control median -1.908e-06).
- **S294 INTRA.** pairs tested 29, detected 0 (pooled within stratum sensitivity: n=24164, median -1.571e-07 +/- 8.911e-08, shifted-control median -1.190e-07).
- **S294 INTER.** pairs tested 493, detected 0 (pooled within stratum sensitivity: n=27239, median -3.165e-08 +/- 8.879e-08, shifted-control median -5.030e-08).
- **Controls and planted recovery.** Shifted controls enter every coefficient directly (victim minus mean of the two shifted apertures); the gate additionally requires the raw shifted-control median below half the victim median. Planted copies recovered with median recovered/injected ratio 0.994 (16-84%: 0.954-1.021, n=12, gate pass true). Transform and channel-separation summaries per stratum are in tables.txt; in particular the INTER transform summaries show whether any one readout transform carries the signal, and the INTRA separation summaries show whether coupling falls with channel distance, each within its own stratum.

## Inferred

A pair passing the frozen gate is a measured electrical coupling at the stated coefficient in the stated stratum: a source of measured aperture flux F on the source detector or channel produces a victim aperture signal of about median-coefficient times F at the readout-simultaneous position, in the same exposure. Pairs failing the gate carry no detection; their tabulated medians and bootstrap errors are the measurement (limits at that level for that pair). Because strata are never pooled, a coefficient measured at 120 s is not asserted at 294 or 307 s, and the saturated subset is reported separately from the all-bright-source analysis, since saturated pixels need not couple linearly with unsaturated ones. No candidate source in any other entry is re-adjudicated here; the pair tables let a reader check whether a faint feature at a readout-simultaneous position of a bright source in programs 1020/1083 is explained at the measured level for the relevant stratum, pair and brightness class. Trials factor: the gate is per-pair at about 3 sigma and 999 pairs reach n at least 25 in the all-source analysis, so of order 2.7 gate passes are expected from the bootstrap distribution alone; the 2 passing pairs are therefore consistent with chance at the family level and should be read as the frozen gate output, not as established couplings, unless confirmed in independent exposures. The INTRA family is the least constrained per pair: only 34 of its pairs reach n at least 25 after QA (5 in S120, 0 in S307, 29 in S294 in the per-stratum counts in tables.txt), so INTRA per-pair sensitivity is limited to the tabulated n>=10 coefficients and the pooled-within-stratum medians.

## Confidence

Confidence in each detected pair is set by the frozen gate (clean n at least 25, median over 3 bootstrap sigmas, shifted-control and raw-sign conditions) and by the planted test (planted copies recovered with median recovered/injected ratio 0.994 (16-84%: 0.954-1.021, n=12, gate pass True)), which verifies that a known coefficient planted at a computed victim position is recovered by the identical code. The main residual systematics are real sky light at victim or shifted positions (controlled by the 18 px catalogue-empty rule in the victim detector) and any readout routing not captured by the four INTER transforms or the INTRA same-row geometry (stated under Left out). Per-pair bootstrap errors are tabulated for every pair so the reader can apply a stricter gate without rerunning the measurement.

## Left out

- Readout routing beyond the tested geometries: INTRA assumes same-row simultaneous readout across the 32 channels; INTER tests the four cardinal readout-position transforms on other detectors. Any other routing (row offsets, channel-pair-specific timing) is not measured and would appear, if present, as undetected pairs here.
- The 1083 stare segments (24/48 exposures at one pointing) are excluded by the frozen segment-size rule; crosstalk is within-exposure so the strip exposures in the same stratum carry the measurement, but no stare-specific coefficient is claimed.
- Coefficients are aperture-scale factors (victim aper02 over source aper02); a single-pixel impulse response differing from the aperture copy is not separated, and coefficients for saturated sources are reported only in the saturated subset.
- The working row-level measurement table is not bundled; the scripts rebuild it from the public bucket, and the bundled per-pair tables carry every tested pair median with its error.

## Open questions

- Whether detected pairs (if any) are stable across the two programs at the same exposure time is untested by construction: the strata are program-specific and never pooled, so cross-program consistency can only be read off the separate tables.
- A pixel-level impulse-response measurement (victim pixel versus source pixel, channel by channel) could separate aperture-copy coupling from single-pixel coupling where a pair is detected.
- The same measurement in the deep fields (1049/1062/1084) would test exposure-time and field dependence beyond the ecliptic strata; it is not done here.

## Reproduce

The attached code bundle contains the dated frozen rules, the exposure audit and selection, the source selection, the Level-2 range-read victim photometry with shifted controls, the planted-coefficient recovery test, the per-pair fits with bootstrap errors and the frozen gate, the figure scripts, and run_all.sh listing the commands in order. Level-2 images and the row-level measurement table are not bundled (the scripts rebuild them from the public bucket); the fit tables are in tables.txt and the per-pair coefficients in the bundled pairs tables.
