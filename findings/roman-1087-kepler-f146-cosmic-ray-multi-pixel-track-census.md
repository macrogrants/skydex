---
id: roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census
name: "Roman program 1087 (Kepler tile) L2: multi-pixel cosmic-ray track/cluster morphology census (F146)"
short_description: "2-6 px cosmic-ray track/cluster morphology census in 72 Kepler-tile F146 L2 det-exp"
claim: "Multi-pixel (2-6 px) cosmic-ray-like cluster census in 72 Roman L2 detector-exposures of program 1087 (Kepler tile, F146, 28.46223 s): the morphology complement to PR1411 (roman-1087-kepler-f146-cosmic-ray-sharp-pixel-rate), whose sharp single-pixel detector rejects equal-brightness pairs/triples by construction (planted pairs/triples 0/40). Frozen detector copied from the muse_deepcosmictracks method (sigB>=8 candidate pixels, peak>=12, second-moment elongation/perp-RMS classes PAIR/TRACK/COMPACT), inverted control subtracted, static >=3-of-4 seed/DNU and saturation vetoes applied. 2 headline TRACK cell(s) under the frozen per-class pooling rule, 0 at or below zero net and quoted as upper bounds; per-date, per-detector by morphology, size/elongation/orientation distributions and DQ fractions in the bundle. Planted straight tracks (line3/4/6, sig>=20) recover as TRACK 480/480; planted Moffat PSF cores are not TRACK in 75/80."
claim_type: measurement
status: candidate
kind: cosmic-ray-multi-pixel-track-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutouts:
  - src: findings/assets/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "Net multi-pixel cluster rates by morphology class (TRACK blue, PAIR orange, COMPACT green) for each headline cell under the frozen pooling rule. Error bars Poisson. Cells at or below zero net are upper bounds."
  - src: findings/assets/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/fig_perdetector.png
    label: "Per-detector pooled net rates by morphology class (18 WFI detectors). Error bars Poisson sqrt(N_real+N_inv)."
  - src: findings/assets/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "Clean cluster size (left) and elongation (right, 3-6 px) distributions, net counts."
  - src: findings/assets/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "Orientation histograms for TRACK (left) and PAIR (right), detector position angle in 30-degree bins, real vs inverted."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/fig_rates.png
  figure_caption: "Net (real minus inverted) 2-6 px cluster rates by morphology class in program 1087 F146. TRACK is the elongated straight-track class; PAIR is 2 px; COMPACT is the round 3-6 px control population."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1087 Kepler tile F146 cosmic-ray multi-pixel track census roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census
summary_rows:
- label: "1087 F146 PAIR 2026-10-09"
  value: "net 2010 (2058 real, 48 inverted)"
  dim: "0.11865+-0.00271 per 10^6 pixel-s"
- label: "1087 F146 PAIR 2026-11-03"
  value: "net 1714 (1738 real, 24 inverted)"
  dim: "0.10118+-0.00248 per 10^6 pixel-s"
- label: "1087 F146 TRACK 2026-10-09"
  value: "net 1623 (1690 real, 67 inverted)"
  dim: "0.09581+-0.00247 per 10^6 pixel-s"
- label: "1087 F146 TRACK 2026-11-03"
  value: "net 155 (175 real, 20 inverted)"
  dim: "0.00915+-0.00082 per 10^6 pixel-s"
- label: "1087 F146 COMPACT 2026-10-09"
  value: "net 11133 (11160 real, 27 inverted)"
  dim: "0.65718+-0.00624 per 10^6 pixel-s"
- label: "1087 F146 COMPACT 2026-11-03"
  value: "net 7769 (7775 real, 6 inverted)"
  dim: "0.45860+-0.00521 per 10^6 pixel-s"
- label: "Planted straight tracks (sig>=20)"
  value: "TRACK 480 of 480"
  dim: "PSF arm not-TRACK 75 of 80; see text"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087 (Kepler-field mega-tile, F146; L2 calibrated detector images; L4 catalogue for the pilot star control); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1087 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet pilot star control only)
  release: First public commissioning release (bucket listing of 2026-12-09)
batch_count: 72
reproduce:
  command: "See attached code bundle and run_all.sh. The census gates each fetch on 1-minute load below 40 and resumes from per-detector-exposure npz chunks; L2 arrays are fetched by ASDF range reads so no calibrated file is retained."
  files:
  - path: findings/code/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/run_all.sh
    label: "attached file run_all.sh"
  - path: findings/code/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/gated_run.py
    label: "attached file gated_run.py"
  - path: findings/code/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/fetchlib.py
    label: "attached file fetchlib.py"
  - path: findings/code/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/trackdetect.py
    label: "attached file trackdetect.py"
  - path: findings/code/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/01_inventory.py
    label: "attached file 01_inventory.py"
  - path: findings/code/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/02_pilot_planted.py
    label: "attached file 02_pilot_planted.py"
  - path: findings/code/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/03_census.py
    label: "attached file 03_census.py"
  - path: findings/code/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/04_analyze.py
    label: "attached file 04_analyze.py"
  - path: findings/code/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/05_figures.py
    label: "attached file 05_figures.py"
  - path: findings/code/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/06_make_entry.py
    label: "attached file 06_make_entry.py"
  - path: findings/code/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/RULES.md
    label: "attached file RULES.md"
  - path: findings/assets/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "attached file fig_rates.png"
  - path: findings/assets/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/fig_perdetector.png
    label: "attached file fig_perdetector.png"
  - path: findings/assets/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "attached file fig_morph.png"
  - path: findings/assets/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "attached file fig_orientation.png"
  - path: findings/assets/roman-1087-kepler-f146-cosmic-ray-multi-pixel-track-census/tables_bundle.txt
    label: "attached file tables_bundle.txt"
---

## What was measured

This is a detector-pixel morphology census on Kepler tile program 1087, not a sky-source claim, and it is the complement of PR1411 (`roman-1087-kepler-f146-cosmic-ray-sharp-pixel-rate`, identical 72 detector-exposures). PR1411 counts sharp SINGLE pixels (sig>=12, neighbour-max ratio<=0.35, sum3<=1.90, sum5<=2.40); every kept PR1411 cluster is 1 px and its planted equal-brightness pairs/triples recover 0/40 by construction. The deep-fields single-pixel census PR923 has the same property on other programs. Here the observable is instead connected multi-pixel clusters, using the frozen detector of muse_deepcosmictracks (deep fields 1049/1062/1084, disjoint sample) copied verbatim: sigB>=8 pixels (excB/ERR against the 128 px block median), 8-connected, headline pool 2-6 px with peak sigB>=12, classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise, the star/galaxy-core control population). Orientation (detector position angle) is recorded per cluster. The inverted-image control (sign-flipped sigB from the same maps) is subtracted per cell. Static exclusions (HOT/WARM any-of-4, static-DNU >=3-of-4 shared; sign-specific candidate-seed persistence >=3-of-4) and a saturation (DQ bit 2) veto remove detector-fixed and saturated-core clusters; searched area is per-sign. Rates are per 10^6 pixel-seconds, errors Poisson from both arms. No PR1411/PR923 rate is pooled into any headline here.

Sample (frozen before counting, attached RULES.md; identical frames to PR1411): 72 detector-exposures, program 1087 F146 28.46223 s, all 18 detectors in 4 exposures — 2026-10-09 r0108701001001001001_0001/_0002 (target 283.88, 43.28) and 2026-11-03 r0108702029001001012_0001/_0002 (target 282.74, 46.04, closest other-date tile ~3 deg; no same-tile revisit exists). Pooling rule (frozen, per class): the two dates are pooled only if their net-rate difference is below 3 sigma for that class; otherwise the headline is per-date and the pooled value is shown as reference only.

## Headline rates (per 10^6 pixel-seconds, net = real - inverted)

PAIR per-date 2026-10-09: 2058 real, 48 inverted, net 2010, 0.11865+-0.00271 per 10^6 pixel-s; pooled reference net 3724, 0.10991+-0.00184
PAIR per-date 2026-11-03: 1738 real, 24 inverted, net 1714, 0.10118+-0.00248 per 10^6 pixel-s; pooled reference net 3724, 0.10991+-0.00184
TRACK per-date 2026-10-09: 1690 real, 67 inverted, net 1623, 0.09581+-0.00247 per 10^6 pixel-s; pooled reference net 1778, 0.05248+-0.00130
TRACK per-date 2026-11-03: 175 real, 20 inverted, net 155, 0.00915+-0.00082 per 10^6 pixel-s; pooled reference net 1778, 0.05248+-0.00130
COMPACT per-date 2026-10-09: 11160 real, 27 inverted, net 11133, 0.65718+-0.00624 per 10^6 pixel-s; pooled reference net 18902, 0.55789+-0.00406
COMPACT per-date 2026-11-03: 7775 real, 6 inverted, net 7769, 0.45860+-0.00521 per 10^6 pixel-s; pooled reference net 18902, 0.55789+-0.00406

Any cell with net at or below zero is an upper bound on that class, not a detection (frozen contamination rule; no post-hoc cut was applied). Per-detector rates by morphology (pooled and per-date), size/elongation/orientation distributions, DQ fractions, static-vetoed and saturation-vetoed counts, and SINGLE/EXTENDED/low-peak tallies are in the attached tables bundle and figures. The COMPACT class is expected to be dominated by star/galaxy cores and is reported as the morphology control: a TRACK excess that merely tracked the COMPACT excess would not be a track signal.

## Controls: planted recovery, PSF arm, star pilot, inverted, static

Planted on the pilot frame copy (r0108701001001001001_0001 wfi01; 40 positions per shape/sigma cell, equal per-pixel sigma 12/20/40; the unplanted det-exp remains in the census because planting is in-memory only): straight lines of length 3, 4 and 6 (horizontal, vertical and diagonal) recover as TRACK in 480/480 instances at sig>=20 (per-shape cells in tables bundle, planted_summary.txt), 2 px pairs as PAIR, and the Moffat PSF arm (FWHM 1.7 px, peak sig 20/40) is not classified TRACK in 75/80. The L-triple class is reported as measured (9 TRACK, 71 COMPACT, 0 MISS of 80 at sig>=20). The inverted control is subtracted in every rate above; where it meets or exceeds the real count the cell is an upper bound. Static-vetoed counts (signature of the >=3-of-4 exclusions) are tabulated per headline cell in rates_headline.csv. On the unplanted pilot frame, bright L4 catalogue stars (psf_flux>2e4 nJy) were matched to headline-pool clusters within 2 px (see planted_summary.txt in the bundle): this bounds star-core leakage into TRACK in this field; it does not remove census clusters.

Pilot catalogue-star control (from planted_summary.txt): p1087: bright rows 496, rows with headline match 0, matched cluster classes {}.

## Limitations and what was not checked

- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving multi-pixel slope clusters at sig>=8/peak>=12 in this one configuration (1087 F146, 28.46 s). No other program, filter or exposure time is covered, and per-second rates must not be pooled across configurations.
- Star/galaxy cores that move in detector coordinates between the two non-co-pointed dates escape the detector-coordinate persistence exclusion; they are bounded by the COMPACT class, the inverted control (which does not bound stars), the saturation veto, the planted PSF arm and the pilot star control, not removed cluster-by-cluster in the census.
- Two-pixel PAIR elongation is undefined (a pair is trivially linear); pairs are reported by orientation and class only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes; a track population living mostly there would be missed.
- The latent-image test for single-date sky sources does not apply (no sky source claimed). Known-object position checks are likewise not applicable to a detector census; novelty was checked against the Skydex index at staging.
- L4 catalogue matching was pilot-only (one detector-exposure); a census-wide catalogue-row association fraction was not measured. The two dates are different tiles (~3 deg apart), so per-date differences conflate detector state with sky/crowd differences, as in PR1411.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector (verbatim from muse_deepcosmictracks). 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the planted/star pilot, 03_census.py the gated resumable census, 04_analyze.py the unions and rates, 05_figures.py the four figures and this file's generator is 06_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
