---
id: roman-lmc-1018-1006-per-pixel-flat-gain-measurement
name: "Roman commissioning: per-pixel flat-field gain maps from stacked sky in LMC programs 1018 and 1006"
short_description: "Per-pixel flat-field gain maps from stacked masked L2 sky in LMC 1018+1006, split-half covariance vs roll-shuffle floors"
claim: "Per-pixel flat-field gain is measured in the Roman commissioning Large Magellanic Cloud programs 1018 and 1006 from stacked, source-masked, plane-normalised L2 sky pixels at native 4088x4088 detector resolution, in a sample and with gates frozen on 2026-12-14 before any gain statistic: 1006 contributes 4 exposures in each of 8 filters (indices 0,2,3,5 of the muse_lmcskyflat sample, scan pointings 66-330 arcsec apart) and 1018 contributes F146 in two epochs 12 days and 12.8 deg of roll apart (indices 0,2,4 of 6 per epoch), all 18 detectors (684 detector-exposures stacked OK of 684 planned). This is a PER-PIXEL product, distinct from the large-scale (arcminute, 128-px-block) sky-flat residual patterns of PR1428, muse_lmcskyflat and siblings: no block median or arcminute bin enters the gain maps; the per-frame plane from the muse_lmcskyflat grids is used only to normalise each frame before the pixel-to-pixel stack. RESULT: 25 of 162 measurable (program,filter,detector) groups pass all frozen reproducible-pixel-gain gates (split-half covariance >10x both the roll-shuffle and independence floors; at least 12 of 16 pixel-prefix tiles with positive covariance; r_split above the 5/sqrt(N) null scale), and 25 of 25 gate passers pass the pre-stated median-stack pixel verification (corr >= 0.5; same frames, estimator agreement). HOWEVER the frozen planted test FAILS (corr 0.827 < 0.9, ratio in range), and per the frozen rule a planted failure voids any reproducible-pixel-gain claim: the 25 gate-passing groups are therefore tabled as UNCLAIMED gate passers with their amplitudes and floors, and 0 groups are claimed as verified reproducible pixel-gain patterns. A dated diagnostic rerun holding the real-data clip fixed for both versions (Amendment P1) recovers the plant at corr 0.989, ratio 1.067, diagnosing clip-divergence noise as the v1 failure mode; it does not retroactively pass the frozen test. Median high-pass (8x8-block-mean-removed, Amendment H1) pixel-to-pixel RMS A_pix is 0.1971 against a roll-shuffle floor of 0.1969; median reproducible amplitude A_repro is 0.01339 against a median floor amplitude of 0.00631; median r_split is 0.00204 against a median permutation p95 of 0.00408. Gate pass counts over measurable groups are covariance 25, band-breadth 118, correlation 92, all-gates-before-pixelcheck 25. For 1018 the frozen split is epoch A versus epoch B (within-epoch sky is fixed on the detector, so only the cross-epoch split separates detector-pixel gain from sky-fixed structure). A planted per-pixel gain pattern (RMS 0.01) injected into one group is recovered with corr 0.827 and amplitude ratio 1.249 [FAIL]. Everything not passing is reported as a measured amplitude with its per-group shuffle/independence sensitivity floor (a quantified limit on reproducible pixel-to-pixel gain), with amplitudes and floors in tables.txt. No astrophysical source is claimed, no cause (QE, amplifier, crosstalk) is attributed, and no recalibration is claimed."
claim_type: measurement
status: candidate
kind: per-pixel-flat-gain-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/fig_summary.png
    label: "A full-stack pixel RMS vs roll-shuffle floor, B reproducible amplitude vs floor, C split-half r vs amplitude"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/fig_summary.png
  figure_caption: "(A) High-pass per-pixel RMS (gain-1, 8x8 block mean removed per Amendment H1) vs the per-frame roll-shuffle stack RMS per measurable group in LMC programs 1018 (red) and 1006 (blue); dashed line is equality. (B) Reproducible pixel-gain amplitude A_repro = sqrt(split-half covariance of the high-pass maps) vs its floor amplitude sqrt(max(roll-shuffle covariance, independence sigma)); dashed line is the frozen gate-1 threshold (variance ratio 10). (C) Pixel split-half correlation r_split (high-pass) vs A_repro; the horizontal line is A_repro = 0."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1006 F062 per-pixel flat-field gain
- Roman WFI 1006 F087 per-pixel flat-field gain
- Roman WFI 1006 F106 per-pixel flat-field gain
- Roman WFI 1006 F129 per-pixel flat-field gain
- Roman WFI 1006 F146 per-pixel flat-field gain
- Roman WFI 1006 F158 per-pixel flat-field gain
- Roman WFI 1006 F184 per-pixel flat-field gain
- Roman WFI 1006 F213 per-pixel flat-field gain
- Roman WFI 1018 F146 per-pixel flat-field gain
summary_rows:
- label: Sample measured
  value: "162 measurable (program,filter,detector) groups of 162"
  dim: "38 exposures (1006 4 per filter x8 filters; 1018 F146 3 per epoch x2 epochs), 18 detectors; 684 detector-exposures stacked OK of 684 planned"
- label: Groups passing ALL frozen gates
  value: "25 of 162 measurable groups"
  dim: "covariance >10x roll-shuffle and independence floors, >=12/16 tiles cov>0, r_split > 5/sqrt(N); 1018 split is cross-epoch by construction"
- label: Pixel verification (median stack)
  value: "25 of 25 finalists PASS"
  dim: "per-pixel median stack vs mean stack corr >= 0.5 over primary-valid pixels, threshold frozen before results; same frames in both estimators (estimator-agreement check, corr_hp in pixelcheck.csv)"
- label: Verified headline groups
  value: "0 of 162 measurable groups"
  dim: "frozen planted test FAILS (below), which voids any reproducible-pixel-gain claim; the 25 gate passers are tabled unclaimed with amplitudes and floors"
- label: Median high-pass pixel RMS
  value: "0.1971 (fractional, gain-1 RMS after 8x8 block-mean removal)"
  dim: "roll-shuffle floor median 0.1969; per-pixel noise dominates the full stack by construction (pilot fractional scatter ~0.2 per frame); raw all-scale RMS in groups.csv (A_pix_raw)"
- label: Median reproducible amplitude
  value: "0.01339 (sqrt of split-half covariance)"
  dim: "median floor amplitude 0.00631; this pair is the per-group sensitivity statement for reproducible pixel-to-pixel gain"
- label: Split-half reproducibility
  value: "median r_split 0.00204 vs median permutation p95 0.00408"
  dim: "chronological halves (1018: epoch A vs B); per-tile/row/col prefix-band r and covariance in bands rebuilt by 01_stack.py, medians in tables.txt"
- label: Gate counts
  value: "covariance 25, bands 118, correlation 92, all 25 of 162"
  dim: "frozen gates 1-3 as in RULES.md; near-passes are listed in analyze_summary.txt in tables.txt"
- label: Median valid-pixel fractions
  value: "split-valid 0.482, primary-valid 0.292"
  dim: "1006 primary cnt>=3 of 4 frames; 1018 cnt>=4 of 6 with both epochs; bbox+2px catalogue mask (Amendment C1 primary of muse_lmcskyflat)"
- label: Planted recovery (frozen)
  value: "corr 0.827, ratio 1.249 [FAIL]"
  dim: "RMS 0.01 per-pixel Gaussian gain pattern injected into all selected frames of (1006,F146,wfi07), clips recomputed per version; null plant is identically zero (operative null is the roll-shuffle)"
- label: Planted diagnostic (common clip)
  value: "corr 0.989, ratio 1.067 [PASS]"
  dim: "Amendment P1 diagnostic rerun with the real-data clip held fixed for both versions; diagnoses clip-divergence noise, does not retroactively pass the frozen test"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006 (Large Magellanic Cloud); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-(program,filter) median floor amplitude for reproducible per-pixel gain (fractional x1e3) with MAD, programs 1006 and 1018"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median floor amplitude (fractional x1e3)"
    series:
    - label: "program 1006 median floor amplitude per filter"
      color: "#2471a3"
      points:
      - [0.62, 6.919, 0.7546]
      - [0.87, 7.66, 1.041]
      - [1.06, 7.61, 0.4481]
      - [1.29, 6.556, 0.3916]
      - [1.46, 5.9, 0.6581]
      - [1.58, 6.027, 0.3846]
      - [1.84, 5.738, 0.2754]
      - [2.13, 2.003, 0.08603]
    - label: "program 1018 median floor amplitude per filter"
      color: "#c0392b"
      points:
      - [1.46, 4.993, 0.5774]
reproduce:
  command: "sh code/muse_lmcflatpix/run_all.sh"
  files:
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/RULES.md
      label: Frozen rules dated 2026-12-14 before any gain statistic, with novelty gate, covariance gates, shuffle and planted definitions
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/run_all.sh
      label: Commands in order (gated)
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/run_gated.sh
      label: Load-gated single-worker launcher (starts only below load 40, never at 48 or above, nice19 ionice3, thread vars 1)
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_lmcskyflat)
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/catread.py
      label: Remote parquet column-range reader for L4 catalogues (copied read-only from muse_lmcskyflat)
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/pilot_mechanics.py
      label: Pre-freeze mechanics pilot (timing/coverage/levels on 2 frames; no gain statistic)
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/00_manifest.py
      label: Frozen sub-selection from the muse_lmcskyflat sample tables (1006 indices 0,2,3,5 per filter; 1018 indices 0,2,4 per epoch)
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/01_stack.py
      label: Per-pixel stacks (bbox mask, 5-sigma clip, plane normalisation, early/late means, two roll-shuffle stacks, frozen group and band statistics)
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/02_analyze.py
      label: Frozen-gate recount, sensitivity floors, near-passes and band summaries from the stack tables
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/03_planted.py
      label: Planted per-pixel gain recovery (frozen test, FAIL as run on corr) plus null plant statement
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/03b_planted_commonclip.py
      label: Amendment P1 diagnostic rerun with common clip (diagnoses the v1 failure; does not change the frozen verdict)
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/04_pixelcheck.py
      label: Median-stack pixel verification for gate passers (corr >= 0.5, frozen)
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/05_figs.py
      label: Figures (gain-map crops, amplitude vs floors, band reproducibility, planted recovery)
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/06_make_entry.py
      label: This entry generator (all numbers read from pipeline outputs)
    - path: findings/code/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/tables.txt
      label: Concatenated tables (manifest, analyze summary with near-passes, planted and pixelcheck reports, per-frame status counts, full per-group table, band medians)
    - path: findings/assets/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/fig_summary.png
      label: Full-stack RMS vs shuffle floor, reproducible amplitude vs floor, split-half r vs amplitude
    - path: findings/assets/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/fig_gain_crops.png
      label: Central gain-map crops (full, early, late) at native pixel resolution for three frozen exemplar groups
    - path: findings/assets/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/fig_bands.png
      label: Pixel-prefix tile-band reproducibility distributions
    - path: findings/assets/roman-lmc-1018-1006-per-pixel-flat-gain-measurement/fig_planted.png
      label: Planted pattern, recovered difference and residual in the central crop
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf range reads and L4 _cat.parquet bbox columns per detector-exposure (in memory only, nothing retained); muse_lmcskyflat sample.csv and frames_new.csv block-plane coefficients read-only"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex findings listing"
  result: "Not applicable (instrument gain measurement, no objects or positions claimed); novelty checked against the findings index and on-disk neighbour entries 2026-12-14, see Evidence"
reported_to: "not yet"
---

## Evidence
Frozen sample, estimator, stacking/masking rules, shuffle nulls, planted
test and decision gates are in RULES.md, dated 2026-12-14 before any
per-pixel gain statistic was computed (a two-frame mechanics pilot
measured only timing, coverage and levels). This entry is scoped
against the large-scale sky-flat series: PR1428 (muse_skyflat, deep
fields) and muse_lmcskyflat (these same LMC programs), which measure
arcminute-scale post-plane residual PATTERNS from 128-px block medians,
and their siblings in other programs. None of those measures the
pixel-to-pixel response at native resolution. The per-frame block
plane from muse_lmcskyflat is reused here only as a normalisation;
its pattern amplitudes are not re-measured or pooled. The closest
other neighbours are muse_starflat (PR1076; point-source sensitivity
from catalogue fluxes in 511-px bins, deep fields only, pixel level
explicitly not used), the muse_*gain per-amplifier segment-step
censuses (segment means, including muse_lmcgain in this field), and
muse_lmcreadnoise (per-pixel noise, bands never amplifiers). The
Skydex index checks recorded in RULES.md found no per-pixel
flat-field gain product; if the coordinator judges this duplicative
of any entry, the stop rule in RULES.md applies.

Per detector-exposure, catalogue bbox pixels (expanded 2 px, the
Amendment C1 crowded-field primary mask), DQ!=0 pixels and
5-sigma-clipped pixels are excluded; the remaining sky pixels are
divided by the frame's block-plane model evaluated per pixel, giving a
fractional deviation whose early-half, late-half and full means are
the gain stack. Amendment H1 (dated 2026-12-14, after the first
group's log line and before any other group statistic) removes the
aligned 8x8-px block mean from every mean map before the gated
covariances are formed, so the gates judge the pixel-to-pixel
component only and not the 128-px block-scale residual already
measured by the skyflat series; raw all-scale covariances are
recorded per group as descriptive fields. Two roll-shuffled stacks (independent per-frame
pixel rolls) give the operative noise floors, and a 20-permutation
subsample null is recorded per group. Reproducibility is judged on
split-half covariance over millions of pixels with both floors
(gate 1), breadth across the 16 pixel-prefix tiles (gate 2), and the
correlation null scale (gate 3); for 1018 the split is epoch A vs
epoch B by construction. A planted RMS-0.01 per-pixel gain pattern in
(1006,F146,wfi07) must be recovered (corr >= 0.9, ratio in [0.5,2]) or
no claim stands; gate passers must additionally pass a median-stack
verification (corr >= 0.5). As run, the frozen planted test fails
on corr (0.827) with the ratio in range, so no group is claimed as a
verified reproducible pixel-gain pattern; a dated common-clip
diagnostic (Amendment P1, corr 0.989) diagnoses clip-divergence
noise in the differential test and is reported alongside, without
changing the frozen verdict. The median-stack check uses the same
frames as the mean stack, so it verifies estimator agreement
(median vs mean), not independent data. The headline result, gate counts,
near-passes, per-group amplitudes and floors, and band medians are in
tables.txt; the full 5184-row band table is rebuilt by 01_stack.py.

Not checked: a direct preceding-exposure latent/persistence pairing
(not run; aggregate measurement, bounded by the mask, clip and the
1018 cross-epoch split); satellite trails are not explicitly masked;
no bright-source dilation variant is run at pixel level (wing leakage
from AB>=17 sources beyond bbox+2 px is a stated limit, bounded only
by the clip and the pointing changes between frames); cross-detector
pixel correlations are not computed (groups are stacked
independently and full maps are not retained, except three exemplar
crops); L3 coadd pixels are not measured. Figures were viewed by the
agent after generation on kurn (sizes in HANDOFF.md).
