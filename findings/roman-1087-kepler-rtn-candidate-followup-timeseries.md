---
id: roman-1087-kepler-rtn-candidate-followup-timeseries
name: "Roman program 1087 Kepler tile: RTN-like candidate follow-up time-series census in F146"
short_description: "Stamp time-series follow-up of 12499 kephotpix RTN-like candidates in a frozen 1087 subsample"
claim: 'Follow-up stamp time-series census of the kephotpix (PR1410) RTN-like candidate list in Roman program 1087 (Kepler tile, F146, 28.46223 s): a frozen subsample of 720 of its 12499 epoch-flipping candidate pixels (20 per detector x pattern stratum where available) plus 450 frozen static/quiet/inverted control pixels was re-measured at the same detector pixels in 36 frozen exposures compressed from the 988-exposure program (2026-10-09T12:00:16.470 to 2026-11-03T23:14:32.160), using the frozen stamp statistic sig=(SCI-neighbour-median)/ERR with seed at sig>=10 and 3x3 local maximum. Candidates: 27 persistent-high, 241 two-state-flip, 2 never-seed, 90 rare-seed, 278 near-threshold, 80 other-intermediate, and 2 with no valid stamps under the frozen classes; original (2,0)/(0,2) pattern reproduced by stamps in 715 of 720. All kephotpix candidates remain candidates only; no new candidate is claimed.'
claim_type: measurement
status: candidate
kind: rtn-candidate-timeseries-followup
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/roman-1087-kepler-rtn-candidate-followup-timeseries/seedfrac_by_group.webp
    label: "Seed fractions over the frozen exposure subsample for the candidate subsample and the frozen static, quiet and inverted controls (program 1087 F146 detector stamps). Candidates remain candidates; this is a follow-up distribution, not a new candidate search."
  - src: findings/assets/roman-1087-kepler-rtn-candidate-followup-timeseries/classes_by_group.webp
    label: "Frozen state-class counts per group. Two-state-flip requires both clearly high and clearly low stamps; persistent-high requires seed in at least 75 percent of valid stamps."
  - src: findings/assets/roman-1087-kepler-rtn-candidate-followup-timeseries/candidate_states.webp
    label: "Left: candidate median stamp sig against seed fraction by original epoch pattern. Right: stamp sig series for the first two-state-flip candidates by pixel_id (illustrative examples chosen by that stated rule), dotted line at the seed floor sig 10."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel time series; no sky field of view"
  figure: findings/assets/roman-1087-kepler-rtn-candidate-followup-timeseries/seedfrac_by_group.webp
  figure_caption: "Follow-up seed-fraction distributions for the kephotpix RTN-like candidate subsample against frozen controls in program 1087 F146. Per-detector tables are attached."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1087 Kepler tile RTN follow-up
summary_rows:
- label: "Candidate subsample (kephotpix list): frozen state classes"
  value: "27 persistent-high, 241 two-state-flip, 2 never-seed of 720"
  dim: "rare-seed 90, near-threshold 278, other 80; candidates remain candidates"
- label: "Controls over the same stamps"
  value: "static 173 persistent-high of 180; quiet never-seed 177"
  dim: "inverted-static median sig is negative by construction of that control; see tables"
- label: "Original pattern reproduction by stamps"
  value: "715 of 720 candidates"
  dim: "stamp neighbour handling differs from the parent census only at non-finite neighbours"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087 (Kepler-field mega-tile, F146; L2 calibrated detector images roman/data SCI, roman/err, roman/dq); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1087 (L2 _cal.asdf detector images)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "1087 RTN follow-up: 720 candidates in 36 exposures, two-state-flip 241"
  plot:
    mode: scatter
    x_label: WFI detector number
    y_label: Candidates measured (subsample)
    series: [{"label":"1087 RTN follow-up candidates","points":[[1,40],[2,40],[3,40],[4,40],[5,40],[6,40],[7,40],[8,40],[9,40],[10,40],[11,40],[12,40],[13,40],[14,40],[15,40],[16,40],[17,40],[18,40]]}]
reproduce:
  command: "See attached code bundle and run_all.sh. Inventory re-lists the public 1087 L2 bucket and freezes the exposure subsample from sorted exposure IDs plus wcs headers; selection reads only the parent kephotpix products; a discarded timing pilot chooses slice versus full reads by timing only; census fetches each needed detector-exposure, gates on machine load (wait at >=40, never start at >=48), 1 worker, writes resumable per-detector-exposure stamp chunks; planted validation and analysis reuse the same stamp code. Per-stamp chunks are rebuilt by the scripts from the public products and are not attached."
  files:
  - path: findings/code/roman-1087-kepler-rtn-candidate-followup-timeseries/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/roman-1087-kepler-rtn-candidate-followup-timeseries/RULES.md
    label: attached file RULES.md
  - path: findings/code/roman-1087-kepler-rtn-candidate-followup-timeseries/stamplib.py
    label: attached file stamplib.py
  - path: findings/code/roman-1087-kepler-rtn-candidate-followup-timeseries/00_inventory.py
    label: attached file 00_inventory.py
  - path: findings/code/roman-1087-kepler-rtn-candidate-followup-timeseries/01_select.py
    label: attached file 01_select.py
  - path: findings/code/roman-1087-kepler-rtn-candidate-followup-timeseries/02_pilot.py
    label: attached file 02_pilot.py
  - path: findings/code/roman-1087-kepler-rtn-candidate-followup-timeseries/03_census.py
    label: attached file 03_census.py
  - path: findings/code/roman-1087-kepler-rtn-candidate-followup-timeseries/04_planted.py
    label: attached file 04_planted.py
  - path: findings/code/roman-1087-kepler-rtn-candidate-followup-timeseries/05_analyze.py
    label: attached file 05_analyze.py
  - path: findings/code/roman-1087-kepler-rtn-candidate-followup-timeseries/06_figs.py
    label: attached file 06_figs.py
  - path: findings/code/roman-1087-kepler-rtn-candidate-followup-timeseries/07_make_entry.py
    label: attached file 07_make_entry.py
  - path: findings/code/roman-1087-kepler-rtn-candidate-followup-timeseries/tables.txt
    label: attached tables bundle (headline, by-group, by-pattern, by-detector, planted, selected-exposure, inventory and pilot tables)
---

## What was measured

This is a follow-up measurement on the candidate list of the parent census entry PR1410 (`roman-1087-kepler-static-defect-census`, muse_kephotpix), where 12,499 detector pixels seeding 2/2 in one of two epochs and 0/2 in the other were labelled RTN-like candidates only. The parent HANDOFF explicitly left per-pixel RTN follow-up unchecked. This entry does that follow-up on a frozen subsample and claims no new candidate: every pixel measured here was already on the parent list or is a labelled control, and candidate labels from the parent entry are unchanged.

Frozen design (RULES.md, dated before follow-up counting): candidates stratified by detector x original pattern, up to 20 evenly spaced per stratum by (y,x) sort (720 measured); controls drawn only from parent products (empirical-static pixels, pixels quiet on all 4 parent exposures, inverted-static pixels). Exposures: 36 exposures from the 988 in program 1087 compressed by a stride over sorted exposure IDs plus the 4 parent exposures, ordered by wcs start time (2026-10-09T12:00:16.470 to 2026-11-03T23:14:32.160), all F146 at 28.46223 s. At each tracked detector pixel the stamp statistic sig = (SCI - median of finite 8 neighbours)/ERR is recorded unthresholded, with the frozen seed rule (sig>=10 and 3x3 local maximum) and DQ bits read afterwards. Per-pixel products are seed fraction, median and percentile sig, transitions between high and low states, and the frozen mutually exclusive classes (persistent-high, two-state-flip, never-seed, rare-seed, near-threshold, other-intermediate). A two-state-flip label requires seed fraction between 0.15 and 0.85, at least 20 percent low stamps (sig<5), and a p90-p10 sig spread of at least 15: it is a description of this sparse stamp series, not a defect identification.

## Results

Candidate subsample classes: persistent-high 27, two-state-flip 241, never-seed 2, rare-seed 90, near-threshold 278, other-intermediate 80, and 2 with no valid stamps, of 720 (360 from each original pattern; per-pattern medians: A2B0 median seed fraction 0.361 and median sig 4.5, A0B2 median seed fraction 0.639 and median sig 13.2; these medians equal the October (13 of 36) and November (23 of 36) shares of the subsample exposures, as expected for a median candidate that is on through its own epoch cluster and off in the other). The subsample exposures fall in two clusters, 2026-10-09/10 (13 exposures) and 2026-11-03 (23 exposures), so epoch-locked behaviour and genuine repeated flipping are only partly separable at this sampling; the two-state-flip label is reported as measured over these stamps, and the transition counts in the attached tables are the within-subsample flip record. Controls over identical stamps: static controls persistent-high 173 of 180; quiet controls never-seed 177 of 180; inverted-static controls 88 never-seed of 90 with negative median sig (dark pixels, expected). Full per-group, per-pattern, per-detector and per-original-DQ-class tables are attached; per-detector candidate counts are the primary breakdown and pooled numbers are sums over detectors. The parent (2,0)/(0,2) patterns were reproduced by stamp re-measurement in 715 of 720 subsample candidates (mismatches by stamp pattern: {'A0B0': 4, 'A1B0': 1}); the stamp estimator differs from the parent full-frame seedlib only where a neighbour pixel is non-finite.

Interpretation guardrails, frozen in advance: a candidate that is persistent-high over many different pointings behaves as a detector-coordinate source in this subsample, but no individual pixel is promoted to an established defect here, and a candidate that is never-seed in the subsample is not removed from the parent candidate list by this entry. Occasional single-exposure seeds can also be sky sources landing on the tracked pixel; the class distributions, not any single stamp, are the product.

## Planted state-flip validation

On 12 real wfi01 frames from the frozen subsample (substrate excluded from all census counts), 30 quiet grid positions per cell: flip_half: n=30, median frac_seed 0.50, expected-class 30/30 (two-state-flip:30); flip_scatter: n=30, median frac_seed 0.33, expected-class 30/30 (two-state-flip:30); static30: n=30, median frac_seed 1.00, expected-class 30/30 (persistent-high:30); static12: n=30, median frac_seed 1.00, expected-class 30/30 (persistent-high:30); nan: n=30, median frac_seed 0.00, expected-class 30/30 (never-seed:30); neg30: n=30, median frac_seed 0.00, expected-class 30/30 (never-seed:30). In words: a pixel planted at +30 sigma in the first half of the series and absent afterwards, and a pixel planted +30 sigma in every fourth exposure, are recovered by the stamp estimator and classified by the frozen rules as reported per cell above; static, near-threshold, null and negative cells bound the other classes. Planted recovery is reported separately and folded into no census count.

## Limitations and what was not done

- Only the frozen exposure subsample of the 988 program-1087 exposures was measured (stride-compressed, 36 exposures); no full-tile rate and no other program, filter or readout is claimed. Sampling is sparse: state duty cycles between stamps are not measured, and no read-level telegraph timing is attempted.
- The candidate subsample is evenly spaced within detector x pattern strata of the parent list; it represents that list by this frozen rule, not a new detection sample. Strata with fewer than 20 parent candidates contribute all of theirs (see attached selection counts).
- A sky source can seed a tracked pixel in an individual exposure; persistence across many different pointings is the discriminant used here, at subsample level only.
- Latent-image (persistence) test is not applicable: no sky source is claimed. Skydex position matching is likewise not applicable to detector coordinates.
- Not checked: the remaining parent candidates outside the subsample, exposures outside the frozen subsample (including any sub-threshold behaviour below sig 10 beyond the recorded continuous sig at tracked pixels), and any behaviour after the last subsample exposure.

## Attachments

run_all.sh lists every step in order. stamplib.py is the frozen stamp estimator and classifier. 00_inventory.py re-lists the public bucket and freezes the exposure subsample. 01_select.py draws the candidate and control subsamples from parent kephotpix products only. 02_pilot.py is the discarded timing pilot (slice versus full reads, timing only). 03_census.py fetches each needed detector-exposure (1 worker, load-gated, resumable stamp chunks). 04_planted.py is the state-flip injection test. 05_analyze.py builds per-pixel series summaries and aggregates. 06_figs.py makes the figures. 07_make_entry.py regenerates this entry and tables.txt. tables.txt bundles the headline, by-group, by-pattern, by-detector, by-original-DQ, planted, selected-exposure, selection-count, inventory and pilot tables; per-stamp chunks and the full selected-pixel list are rebuilt by the scripts and are not attached as row dumps.
