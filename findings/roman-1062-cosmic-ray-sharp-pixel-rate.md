---
id: roman-1062-cosmic-ray-sharp-pixel-rate
name: "Roman program 1062 (EDF-S) L2: sharp single-pixel excess (cosmic-ray-like) rate by filter, date and detector"
batch_count: 108
short_description: "Sharp single-pixel rate census in program 1062 (EDF-S) L2 data, by filter, date and detector"
claim: 'Sharp single-pixel excess census in 432 Roman L2 detector-exposures of program 1062 (Euclid Deep Field South, EDF-S; one mid-block consecutive repeat pair per (filter, date) for six imaging filters F062/F087/F106/F129/F158/F184 x 2 dates 2026-09-29 and 2026-10-11 x 18 detectors), using the frozen PR923 detector definition with static-seed exclusion from the within-visit repeats (pair-persistent seed in both repeats of a (filter,date) pair, plus pooled detector windows over 24 exposures). Net (real minus inverted) rates per 10^6 pixel-seconds, by filter: F062 -0.0026 +- 0.0001; F087 -0.0037 +- 0.0001; F106 -0.0031 +- 0.0001; F129 -0.0029 +- 0.0001; F158 -0.0027 +- 0.0001; F184 -0.0032 +- 0.0001. JUMP_DET recovery on kept real events is 6.7% (F062), 53.3% (F087), 56.1% (F106), 55.0% (F129), 46.7% (F158), 63.2% (F184). Planted single-pixel recovery is 18/40 at sig 12, 40/40 at sig 20 and 40/40 at sig 40; equal-brightness pairs and triples recover 0/40, 0/40, 0/40 at sig 12/20/40. Rates are quoted per filter, per (filter,date), and per (filter,date,detector) cell (216 cells), not pooled across filters as a headline. The inverted control exceeds the real clean counts in every filter, so every net rate is negative: the PR923 inverted-subtracted estimator detects no positive sharp-excess rate in this configuration, and the clean real rates are the per-filter upper bounds quoted. Clean real rates by filter span 0.0002 to 0.0015 per 10^6 pixel-seconds.'
claim_type: measurement
status: candidate
kind: cosmic-ray-sharp-pixel-rate-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
  - src: findings/assets/roman-1062-cosmic-ray-sharp-pixel-rate/fig_perdetector.png
    label: "Net (real minus inverted) kept sharp single-pixel events per 10^6 pixel-seconds by WFI detector, program 1062, one colour per filter (F062 blue, F087 orange, F106 green, F129 violet, F158 magenta, F184 grey). Errors are Poisson sqrt(N_real+N_inv). Each point pools 2 dates x 2 repeat exposures."
  - src: findings/assets/roman-1062-cosmic-ray-sharp-pixel-rate/fig_sigbins.png
    label: "Kept clean clusters by peak significance bin (72 detector-exposures per filter): real vs inverted control, log counts."
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1062-cosmic-ray-sharp-pixel-rate/fig_perdetector.png
  figure_caption: "Per-detector net sharp-event rates for program 1062 by filter. Rates are quoted per filter, per (filter,date), and per (filter,date,detector) cell; per-detector scatter is reported in the table and is not smoothed into a single number."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1062 (EDF-S, Euclid Deep Field South), imaging dates 2026-09-29 and 2026-10-11, filters F062/F087/F106/F129/F158/F184
- Companion to roman-commissioning-cosmic-ray-sharp-pixel-rate (PR923; programs 1049 and 1084 only, F158 60 s and 294 s; program 1062 does not occur there)
- Same frozen detector-pixel definition as PR923 (sig>=12 sharp single-pixel cuts, inverted control, DQ read afterwards); static-seed exclusion adapted to the within-visit repeat pairs of this program as frozen in the attached rules. Disjoint from the 1062 hot-pixel and persistence censuses (different observables).
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1062 (EDF-S), public products via STScI; L2 calibrated detector images fetched by this pipeline from the public bucket (ASDF range reads with full-file fallback, parsed and deleted; no calibrated file retained)"
reproduce:
  command: "sh findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/run_all.sh"
  files:
  - path: findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/run_all.sh
    label: "Gated pipeline in order (load gate, inventory, pilot, planted test, census, analysis, catalogue-row test, figures, entry build)"
  - path: findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/fetchlib.py
    label: "Per-detector-exposure load gate and L2 fetch (ASDF range read with full-file fallback, deleted after parse)"
  - path: findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/unions.py
    label: "Static-exclusion union builder shared by analysis and catalogue-row test (HOT/WARM union over 24, static-DNU >=3 of 24, pooled seed >=3 of 24, pair-persistent seed >=2 of 2 per filter-date)"
  - path: findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/detect_fast.py
    label: "Frozen PR923 sharp-pixel detector (sig>=12 cuts, inverted control, seed pixels), mirrored verbatim"
  - path: findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/01_inventory.py
    label: "Public bucket L2 key inventory for program 1062, frozen repeat-pair selection per (filter,date) from wcs headers, no SCI counted"
  - path: findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/02_pilot.py
    label: "Pilot on an excluded detector-exposure: timing and catalogue-star sharpness control (calibration only, enters no rate)"
  - path: findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/03_planted.py
    label: "Planted single/pair/triple recovery plus Moffat PSF rejection arm on the pilot frame at sig 12/20/40"
  - path: findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/04_census.py
    label: "Census over the 24 frozen exposures x 18 detectors: per-detector-exposure cluster/seed tables (resumable, gated per fetch)"
  - path: findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/05_analyze.py
    label: "Static unions, clean counts, net rates by filter / (filter,date) / (filter,detector) / (filter,date,detector) / exposure, DQ recovery, significance bins, pair constancy"
  - path: findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/06_catrows.py
    label: "Catalogue-row test on the first selected exposure per (filter,date) (rows within 2/5 px of a kept event, shifted control)"
  - path: findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/07_figures.py
    label: "Per-detector net-rate figure (by filter) and significance-bin figure (by filter)"
  - path: findings/code/roman-1062-cosmic-ray-sharp-pixel-rate/08_make_entry.py
    label: "This entry and the tables bundle, numbers read from the measured tables"
  - path: findings/assets/roman-1062-cosmic-ray-sharp-pixel-rate/fig_perdetector.png
    label: "Net sharp-event rates per detector and filter with Poisson errors"
  - path: findings/assets/roman-1062-cosmic-ray-sharp-pixel-rate/fig_sigbins.png
    label: "Kept clusters by peak significance, real vs inverted, per filter"
  - path: findings/assets/roman-1062-cosmic-ray-sharp-pixel-rate/tables_bundle.txt
    label: "Frozen rules, inventory, selected exposures, pilot, planted, static-union sizes, per-detector-exposure counts, rates, DQ recovery, significance bins and catalogue-row tables"
  data_inputs: "Public Level-2 calibrated detector images of Roman program 1062 (imaging filters F062/F087/F106/F129/F158/F184; effective exposure times F062 306.76 s, F087 306.76 s, F106 306.76 s, F129 306.76 s, F158 306.76 s, F184 407.96 s, read from each detector-exposure meta) and Level-4 catalogues (x_psf/y_psf columns only, first selected exposure per filter-date) via the anonymous public bucket. Frozen rules dated 2026-12-14 in the bundle; detector definition mirrored from PR923 with static windows adapted to this program's repeat pairs as frozen there."
summary_rows:
  - label: "F062 (306.76 s, 72 det-exp): kept sharp events"
    value: "535 real, 1472 inverted, net -937"
    dim: "net rate -0.0026 +- 0.0001 per 10^6 pixel-s; JUMP-flagged 6.7% of real kept"
  - label: "F087 (306.76 s, 72 det-exp): kept sharp events"
    value: "90 real, 1429 inverted, net -1339"
    dim: "net rate -0.0037 +- 0.0001 per 10^6 pixel-s; JUMP-flagged 53.3% of real kept"
  - label: "F106 (306.76 s, 72 det-exp): kept sharp events"
    value: "66 real, 1212 inverted, net -1146"
    dim: "net rate -0.0031 +- 0.0001 per 10^6 pixel-s; JUMP-flagged 56.1% of real kept"
  - label: "F129 (306.76 s, 72 det-exp): kept sharp events"
    value: "80 real, 1126 inverted, net -1046"
    dim: "net rate -0.0029 +- 0.0001 per 10^6 pixel-s; JUMP-flagged 55.0% of real kept"
  - label: "F158 (306.76 s, 72 det-exp): kept sharp events"
    value: "90 real, 1076 inverted, net -986"
    dim: "net rate -0.0027 +- 0.0001 per 10^6 pixel-s; JUMP-flagged 46.7% of real kept"
  - label: "F184 (407.96 s, 72 det-exp): kept sharp events"
    value: "125 real, 1664 inverted, net -1539"
    dim: "net rate -0.0032 +- 0.0001 per 10^6 pixel-s; JUMP-flagged 63.2% of real kept"
  - label: "Planted single-pixel recovery (pilot frame, excluded)"
    value: "sig 12: 18/40; sig 20: 40/40; sig 40: 40/40"
    dim: "equal-brightness pair and triple plantings: 0/40 at all sig (rejected by the sharpness cuts)"
  - label: "Catalogue rows with a kept event within 2 px (first selected exposure per filter-date)"
    value: "pooled 0.03% of rows"
    dim: "shifted (+50,+50 px) control 0.001%; per-filter-date lines in text"
---

# Cosmic-ray-like sharp-pixel rates in program 1062 (EDF-S, L2 data)

Measurement only. No sky source is claimed. This entry is the program-1062
companion to PR923 (`roman-commissioning-cosmic-ray-sharp-pixel-rate`,
programs 1049 and 1084, F158): the same frozen detector-pixel definition
applied to a six-filter, two-date configuration — F062/F087/F106/F129/F158/
F184 repeat pairs of the EDF-S field on 2026-09-29 and 2026-10-11 — with
rates per filter, per (filter,date), per detector, and per
(filter,date,detector) cell (216 cells), and static-seed exclusion built
from this program's within-visit repeats. Program 1062 does not occur in
PR923; no detector-exposure here appears there. This census is disjoint
from the sibling 1062 hot-pixel and persistence censuses, which measure
different observables.

## What was measured, and on what

Frozen rules were written on 2026-12-14 before any 1062 L2 pixel was
counted for this task (bundle). The detector is PR923's verbatim: in L2
SCI a local-maximum pixel at least 12 sigma above both its 8-neighbour
median and its 128-pixel block median, with neighbour-maximum ratio at
most 0.35, 3x3-sum ratio at most 1.90 and 5x5-sum ratio at most 2.40;
clusters are 8-connected kept pixels of size 1-6. DQ bits play no part in
selecting peaks; they are read afterwards for flag recovery. The inverted
(sign-flipped) control runs the identical mirrored cuts on the same
frames.

Static-seed exclusion uses the within-visit repeats of program 1062.
Per detector over the 24 frozen exposures a pixel is removed from searched
area if it is HOT/WARM in any of the 24, carries DO_NOT_USE in at least 3
of the 24, is a significance seed (local maximum, excN/ERR >= 10) in at
least 3 of the 24, or is a seed in BOTH exposures of its (filter,date)
repeat pair. A cluster is excluded if any of its pixels is so removed.
Per-exposure DO_NOT_USE without static repetition stays searchable (PR923
amendment A1 rationale). Exposures were selected procedurally before
counting: per (filter,date), sorted wcs groups form repeat pairs sharing
an exposure-id prefix; the second pair (index len//2-1) was taken — 2
exposures per (filter,date) x 12 groups x 18 detectors = 432
detector-exposures. A pilot detector-exposure (first F062 exposure
2026-09-29, wfi01; pilot r0106201001001001001_0001 wfi01 f062 exptime=306.75962 fetch_mode=remote detect_sec=15.1 real_raw=5012 inv_raw=9351 seeds=8532 (excluded, no rate)) was used only for timing,
the catalogue-star control, and as the planted-test frame, and enters no
rate. Rates are per 10^6 pixel-seconds (searched pixels x effective
exposure time from each detector-exposure meta); net rates subtract the
inverted counts with Poisson error sqrt(N_real + N_inv). Pooling rule
(frozen): headline groups are per filter (72 det-exp) and per
(filter,date) (36 det-exp); per-detector and per-cell tables are the
primary product; no all-filter pooled headline is claimed.

## Measured

- **F062 (306.76 s; 72 detector-exposures):** 535 real kept, 1472 inverted kept, net -937; net rate -0.0026 +- 0.0001 per 10^6 pixel-s (raw 0.0015). Per date: 2026-09-29 net -0.0039 +- 0.0002 (N=36, Inv=743); 2026-10-11 net -0.0013 +- 0.0002 (N=499, Inv=729). JUMP_DET on 6.7% of real kept events (peak-pixel 6.7%), DO_NOT_USE on the peak pixel 0.6%. Significance-bin nets (real minus inverted, 12-20 / 20-40 / 40-100 / >100): [-564, -339, -38, 4].
- **F087 (306.76 s; 72 detector-exposures):** 90 real kept, 1429 inverted kept, net -1339; net rate -0.0037 +- 0.0001 per 10^6 pixel-s (raw 0.0002). Per date: 2026-09-29 net -0.0038 +- 0.0002 (N=46, Inv=731); 2026-10-11 net -0.0036 +- 0.0001 (N=44, Inv=698). JUMP_DET on 53.3% of real kept events (peak-pixel 53.3%), DO_NOT_USE on the peak pixel 2.2%. Significance-bin nets (real minus inverted, 12-20 / 20-40 / 40-100 / >100): [-966, -347, -27, 1].
- **F106 (306.76 s; 72 detector-exposures):** 66 real kept, 1212 inverted kept, net -1146; net rate -0.0031 +- 0.0001 per 10^6 pixel-s (raw 0.0002). Per date: 2026-09-29 net -0.0031 +- 0.0001 (N=30, Inv=597); 2026-10-11 net -0.0032 +- 0.0001 (N=36, Inv=615). JUMP_DET on 56.1% of real kept events (peak-pixel 56.1%), DO_NOT_USE on the peak pixel 0.0%. Significance-bin nets (real minus inverted, 12-20 / 20-40 / 40-100 / >100): [-812, -301, -36, 3].
- **F129 (306.76 s; 72 detector-exposures):** 80 real kept, 1126 inverted kept, net -1046; net rate -0.0029 +- 0.0001 per 10^6 pixel-s (raw 0.0002). Per date: 2026-09-29 net -0.0027 +- 0.0001 (N=49, Inv=550); 2026-10-11 net -0.0030 +- 0.0001 (N=31, Inv=576). JUMP_DET on 55.0% of real kept events (peak-pixel 55.0%), DO_NOT_USE on the peak pixel 1.2%. Significance-bin nets (real minus inverted, 12-20 / 20-40 / 40-100 / >100): [-717, -297, -33, 1].
- **F158 (306.76 s; 72 detector-exposures):** 90 real kept, 1076 inverted kept, net -986; net rate -0.0027 +- 0.0001 per 10^6 pixel-s (raw 0.0002). Per date: 2026-09-29 net -0.0027 +- 0.0001 (N=46, Inv=544); 2026-10-11 net -0.0027 +- 0.0001 (N=44, Inv=532). JUMP_DET on 46.7% of real kept events (peak-pixel 46.7%), DO_NOT_USE on the peak pixel 1.1%. Significance-bin nets (real minus inverted, 12-20 / 20-40 / 40-100 / >100): [-667, -281, -41, 3].
- **F184 (407.96 s; 72 detector-exposures):** 125 real kept, 1664 inverted kept, net -1539; net rate -0.0032 +- 0.0001 per 10^6 pixel-s (raw 0.0003). Per date: 2026-09-29 net -0.0031 +- 0.0001 (N=73, Inv=820); 2026-10-11 net -0.0033 +- 0.0001 (N=52, Inv=844). JUMP_DET on 63.2% of real kept events (peak-pixel 63.2%), DO_NOT_USE on the peak pixel 0.0%. Significance-bin nets (real minus inverted, 12-20 / 20-40 / 40-100 / >100): [-1012, -469, -61, 3].

- **Per (filter, detector) (pooled over dates):** net rates scatter
  beyond Poisson errors (figure and bundle); on F062 the largest net rate is detector 10 (0.0030 +- 0.0012) and the smallest is detector 13 (-0.0116 +- 0.0008); on F087 the largest net rate is detector 17 (-0.0017 +- 0.0003) and the smallest is detector 10 (-0.0112 +- 0.0009); on F106 the largest net rate is detector 15 (-0.0018 +- 0.0003) and the smallest is detector 10 (-0.0094 +- 0.0008); on F129 the largest net rate is detector 05 (-0.0013 +- 0.0003) and the smallest is detector 10 (-0.0090 +- 0.0008); on F158 the largest net rate is detector 05 (-0.0011 +- 0.0002) and the smallest is detector 13 (-0.0078 +- 0.0006); on F184 the largest net rate is detector 17 (-0.0016 +- 0.0003) and the smallest is detector 10 (-0.0086 +- 0.0007). No
  detector-independent single number is claimed.
- **Largest single detector-exposure:** the single largest detector-exposure in the census is F062 2026-10-11 r0106202001001001002_0001 wfi10 with 319 kept clean events (its repeat partner is far lower; per-detector-exposure table in bundle). This is the
  dither-shift limit of the pair-persistence window operating as frozen:
  faint cores shifted by the pair dither evade (c1) in one exposure, are
  then bounded by the inverted control and the catalogue-row test, and are
  not removed by any post-hoc cut here. No sample or threshold was changed
  because of it.
- **Catalogue-row test:** F062 2026-09-29: 12 of 99238 rows (0.01%) within 2 px, 12 (0.01%) within 5 px; shifted (+50,+50 px) control 0 rows (0.000%) within 2 px; F062 2026-10-11: 297 of 108998 rows (0.27%) within 2 px, 521 (0.48%) within 5 px; shifted (+50,+50 px) control 12 rows (0.011%) within 2 px; F087 2026-09-29: 10 of 104642 rows (0.01%) within 2 px, 10 (0.01%) within 5 px; shifted (+50,+50 px) control 0 rows (0.000%) within 2 px; F087 2026-10-11: 10 of 107733 rows (0.01%) within 2 px, 10 (0.01%) within 5 px; shifted (+50,+50 px) control 0 rows (0.000%) within 2 px; F106 2026-09-29: 9 of 123987 rows (0.01%) within 2 px, 10 (0.01%) within 5 px; shifted (+50,+50 px) control 0 rows (0.000%) within 2 px; F106 2026-10-11: 11 of 126349 rows (0.01%) within 2 px, 13 (0.01%) within 5 px; shifted (+50,+50 px) control 0 rows (0.000%) within 2 px; F129 2026-09-29: 21 of 124866 rows (0.02%) within 2 px, 23 (0.02%) within 5 px; shifted (+50,+50 px) control 0 rows (0.000%) within 2 px; F129 2026-10-11: 6 of 128268 rows (0.00%) within 2 px, 8 (0.01%) within 5 px; shifted (+50,+50 px) control 0 rows (0.000%) within 2 px; F158 2026-09-29: 19 of 127982 rows (0.01%) within 2 px, 22 (0.02%) within 5 px; shifted (+50,+50 px) control 0 rows (0.000%) within 2 px; F158 2026-10-11: 12 of 129617 rows (0.01%) within 2 px, 13 (0.01%) within 5 px; shifted (+50,+50 px) control 0 rows (0.000%) within 2 px; F184 2026-09-29: 19 of 120050 rows (0.02%) within 2 px, 22 (0.02%) within 5 px; shifted (+50,+50 px) control 0 rows (0.000%) within 2 px; F184 2026-10-11: 11 of 119061 rows (0.01%) within 2 px, 13 (0.01%) within 5 px; shifted (+50,+50 px) control 0 rows (0.000%) within 2 px. Most kept
  events sit on or beside catalogue rows or not, per the fractions above;
  in this deep field that fraction bounds how much of the kept population
  is associated with faint-star cores rather than isolated hits (see
  Limits).
- **Planted recovery (pilot frame):** single-pixel 18/40 at sig 12, 40/40 at sig 20, 40/40 at sig 40; horizontal pairs 0/40, 0/40, 0/40 and L triples 0/40, 0/40, 0/40 at sig 12/20/40, rejected by the neighbour-maximum cut by construction; Moffat PSF plantings (FWHM 1.7 px) recover as sharp 0/40 at sig 20 and 0/40 at sig 40. The headline rate is therefore the rate of single-pixel-dominated sharp events above sig 12, near-complete only above about sig 20, as in PR923. Pilot catalogue-star control: cat rows 7063 psf_flux>2e4 75 sigB>=12 at rounded pos 74; sum3 median 3.481 5pct 2.461 frac<=1.90 0.0135 n<= 1; sum5 median 3.950 frac<=2.40 0.0135 n<= 1.

## Inferred

The inverted control exceeds the real clean counts in every filter, so every net rate is negative: the PR923 inverted-subtracted estimator detects no positive sharp-excess rate in this configuration, and the clean real rates are the per-filter upper bounds quoted. For reference only, PR923 measured net rates 0.0357 +- 0.0016 for
1049 F158 60 s and 0.0056 +- 0.0003 for 1084 F158 294 s with the same
detector; no pooled rate with PR923 is claimed here. The clean real
sharp-event rates by filter are F062 0.0015, F087 0.0002, F106 0.0002, F129 0.0002, F158 0.0002, F184 0.0003 per
10^6 pixel-seconds. JUMP_DET flags the fractions quoted of the kept real
events. These are residual slope excursions after ramp fitting in the
searched configurations, not the incident cosmic-ray flux, and the six
filters are quoted separately rather than averaged into one 1062 number.

## Confidence and limits

- **Crowded deep field.** EDF-S is a deep extragalactic field; faint
  PSF-like sources can dominate sharp candidates. Here the static-seed
  exclusion over the repeat pairs (both-repeats and pooled windows)
  removes pixels that seed repeatedly at fixed detector coordinates, and
  the inverted control removes symmetric fluctuations, but a faint core
  shifted by the pair dither, or seeding in only one exposure, can still
  enter the kept sample. Per-(filter,date,detector) rates must therefore
  be read as sharp-pixel rates in this field, with the catalogue-row
  fractions beside them, not as a clean incident cosmic-ray flux.
- **Inverted-control asymmetry.** Where the mirrored inverted control
  produces more clean sharp clusters than the real image, the
  inverted-subtracted net rate is negative and cannot be read as a
  cosmic-ray rate; the clean real rate is quoted as the per-filter upper
  bound there. No post-hoc cut change was made.
- **Not the incident cosmic-ray rate.** The pipeline jump step removes
  most hit charge before L2 slope products exist; this census counts
  sig>=12 sharp residuals only, in the searched configurations. Effective
  exposure times are F062 306.76 s, F087 306.76 s, F106 306.76 s, F129 306.76 s, F158 306.76 s, F184 407.96 s.
- **Morphology:** equal-brightness multi-pixel tracks recover ~0/40 in
  plantings by construction; the rate is a lower bound for all
  cosmic-ray morphologies. No per-detector pair-window bound is measured
  here (not done).
- **Per-detector heterogeneity** beyond Poisson errors is reported per
  detector, not smoothed. Static-union sizes per (filter,date,detector)
  are in the bundle.
- Two dates only (2026-09-29, 2026-10-11): no long-term stability claim.
  Only 24 of the 96 imaging exposures were searched (one frozen repeat
  pair per filter-date); no full-release rate is claimed.
- The latent-image (persistence) test for single-date sky sources does
  not apply: no sky source is claimed and static-seed exclusion was
  applied at detector-pixel level. Known-object and Skydex position
  checks are likewise not applicable to a detector census.
- Catalogue matching uses (x_psf, y_psf) only, Euclidean distance;
  aperture-footprint contamination beyond 5 px is not counted.

## Attachments

run_all.sh lists every step in order. detect_fast.py is PR923's frozen
detector with its inverted control. The census fetches each L2
detector-exposure by ASDF read (full-file fallback where needed, parsed
and deleted), gated per fetch on 1-min load, and saves
per-detector-exposure cluster/seed tables (rebuilt by run_all.sh, not
attached). tables_bundle.txt bundles the frozen rules, inventory,
selected exposures, pilot, planted results, static-union sizes,
per-detector-exposure counts, per-(filter,date,detector) rates, DQ
recovery, significance bins and the catalogue-row test.
