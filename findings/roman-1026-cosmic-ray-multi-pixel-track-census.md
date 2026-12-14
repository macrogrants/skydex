---
id: roman-1026-cosmic-ray-multi-pixel-track-census
name: "Roman program 1026 L2: single-exposure multi-pixel cosmic-ray track/cluster morphology census (F146)"
short_description: "1026 single-exposure 2-6 px cosmic-ray track morphology census, F146, 18 detectors, DQ-only tiers"
claim: "SINGLE-EXPOSURE multi-pixel (2-6 px) cosmic-ray-like cluster morphology census in program 1026 (F146, one 101.2 s exposure on 2026-10-23, all 18 detectors), the morphology complement to the single-pixel sharp-seed census of the same exposure (muse_1026cosmic), which rejects pairs/triples by construction. Frozen detector (sigB>=8, peak>=12, elongation/perp-RMS; PAIR/TRACK/COMPACT) with DQ-only static tiers because one exposure allows no repeat-based exclusion: Tier A primary (HOT/WARM/DO_NOT_USE), Tier B sensitivity (HOT/WARM only, upper bound). Tier A pooled: TRACK net rate 0.01990+-0.00083 per 10^6 pixel-s (608 real, 9 inverted); PAIR 0.07144+-0.00156 (2184/33); COMPACT 0.31467+-0.00323 (9478/4). Cells with net at or below zero are upper bounds only. The Tier-A pool is COMPACT-dominated (9478 real vs 4 inverted) and 7.19% of catalogue rows lie within 2 px of a Tier-A clean cluster pixel, so positive TRACK/PAIR nets carry a sky-core contamination caveat that one exposure cannot remove by repetition: they are DQ-clean cluster rates, not attributed cosmic-ray track rates. Planted straight tracks recover as TRACK and planted PSF cores do not. Single-exposure limits are prominent below: no repeat-based static exclusion exists and Tier A biases rates low."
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
  - src: findings/assets/roman-1026-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "Tier-A net multi-pixel cluster rates by class pooled over 18 detectors (left) and per-detector TRACK net rates (right), F146 single exposure. Error bars Poisson. Cells at or below zero are upper bounds."
  - src: findings/assets/roman-1026-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "Tier-A clean cluster size distribution by class (left) and elongation distribution (right, 3-6 px), net counts."
  - src: findings/assets/roman-1026-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "TRACK (left) and PAIR (right) orientation histograms (detector position angle, 30-degree bins), Tier A real vs inverted."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/roman-1026-cosmic-ray-multi-pixel-track-census/fig_rates.png
  figure_caption: "Net (real minus inverted) Tier-A 2-6 px cluster rates by morphology class, pooled over the 18 detectors of the single program-1026 F146 exposure. TRACK is the elongated straight-track class; PAIR is 2 px; COMPACT is the round 3-6 px control population."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1026 single-exposure F146 multi-pixel track morphology census 18 detectors
summary_rows:
- label: "Tier A PAIR pooled F146"
  value: "net 2151 (2184 real, 33 inverted)"
  dim: "0.07144+-0.00156 per 10^6 pixel-s"
- label: "Tier A TRACK pooled F146"
  value: "net 599 (608 real, 9 inverted)"
  dim: "0.01990+-0.00083 per 10^6 pixel-s"
- label: "Tier A COMPACT pooled F146"
  value: "net 9474 (9478 real, 4 inverted)"
  dim: "0.31467+-0.00323 per 10^6 pixel-s"
- label: "Tier B PAIR pooled F146 (upper bound)"
  value: "net -7791 (2217 real, 10008 inverted)"
  dim: "-0.25726+-0.00365 per 10^6 pixel-s"
- label: "Tier B TRACK pooled F146 (upper bound)"
  value: "net -670 (628 real, 1298 inverted)"
  dim: "-0.02212+-0.00145 per 10^6 pixel-s"
- label: "Tier B COMPACT pooled F146 (upper bound)"
  value: "net 6294 (9636 real, 3342 inverted)"
  dim: "0.20783+-0.00376 per 10^6 pixel-s"
- label: "Planted straight tracks (line3/4/6, sig>=20, pilot wfi01 copy)"
  value: "TRACK 479 of 480"
  dim: "pairs PAIR 160 of 160; PSF not-TRACK 76 of 80"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1026 (L2 calibrated detector images; L4 catalogue for the star/catalogue-row controls); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1026 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet controls)
  release: First public commissioning release (bucket listing of 2026-12-09)
batch_count: 18
reproduce:
  command: "See attached code bundle and run_all.sh. The census gates each fetch on 1-minute load below 40 and resumes from per-detector-exposure npz chunks; L2 arrays are fetched by ASDF range reads so no calibrated file is retained. All compute was on kurn."
  files:
  - path: findings/code/roman-1026-cosmic-ray-multi-pixel-track-census/run_all.sh
    label: "attached file run_all.sh"
  - path: findings/code/roman-1026-cosmic-ray-multi-pixel-track-census/gated_run.py
    label: "attached file gated_run.py"
  - path: findings/code/roman-1026-cosmic-ray-multi-pixel-track-census/fetchlib.py
    label: "attached file fetchlib.py"
  - path: findings/code/roman-1026-cosmic-ray-multi-pixel-track-census/trackdetect.py
    label: "attached file trackdetect.py"
  - path: findings/code/roman-1026-cosmic-ray-multi-pixel-track-census/01_inventory.py
    label: "attached file 01_inventory.py"
  - path: findings/code/roman-1026-cosmic-ray-multi-pixel-track-census/02_pilot_planted.py
    label: "attached file 02_pilot_planted.py"
  - path: findings/code/roman-1026-cosmic-ray-multi-pixel-track-census/03_census.py
    label: "attached file 03_census.py"
  - path: findings/code/roman-1026-cosmic-ray-multi-pixel-track-census/04_analyze.py
    label: "attached file 04_analyze.py"
  - path: findings/code/roman-1026-cosmic-ray-multi-pixel-track-census/05_catrows.py
    label: "attached file 05_catrows.py"
  - path: findings/code/roman-1026-cosmic-ray-multi-pixel-track-census/05b_catclusters.py
    label: "attached file 05b_catclusters.py"
  - path: findings/code/roman-1026-cosmic-ray-multi-pixel-track-census/06_figures.py
    label: "attached file 06_figures.py"
  - path: findings/code/roman-1026-cosmic-ray-multi-pixel-track-census/07_make_entry.py
    label: "attached file 07_make_entry.py"
  - path: findings/code/roman-1026-cosmic-ray-multi-pixel-track-census/RULES.md
    label: "attached file RULES.md"
  - path: findings/assets/roman-1026-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "attached file fig_rates.png"
  - path: findings/assets/roman-1026-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "attached file fig_morph.png"
  - path: findings/assets/roman-1026-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "attached file fig_orientation.png"
  - path: findings/assets/roman-1026-cosmic-ray-multi-pixel-track-census/tables_bundle.txt
    label: "attached file tables_bundle.txt"
---

## Single-exposure limits first (read before the rates)

Program 1026 has exactly one exposure in this release (r0102601001001001001_0001, F146, 2026-10-23, effective exposure time 101.20 s in every detector-exposure). There is no second exposure, no repeat pair and no second filter. Consequences, frozen before counting and stated plainly:

- No repeat-based empirical-static exclusion exists: no persistent-seed, no >=3-of-N static-DNU and no sign-specific candidate-persistence exclusion of the kind used in the deep-field (1049/1062/1084) and 1061 multi-pixel censuses can be formed from one exposure.
- The static exclusion here is therefore DQ-only, in the two tiers frozen by the sibling single-pixel census muse_1026cosmic on this same exposure and reported together: Tier A (primary) excludes any cluster with a HOT(2048)|WARM(4096)|DO_NOT_USE(1) pixel in this exposure; Tier B (sensitivity, labelled upper bound wherever shown) excludes only HOT|WARM pixels. Tier A is known to bias rates low, because DO_NOT_USE acquired by genuine jump/cosmic-ray pixels is also removed (Tier-A peak-DNU fractions are 0 by construction, not a recovery measurement); Tier B is known to leave static-bad-pixel dips in the inverted control. The truth for a "static-cleaned" rate lies between two imperfect bounds, not at a point estimate.
- Sky-fixed star/galaxy cores cannot be removed by detector-coordinate repetition here. They are bounded, not removed: by the COMPACT control class, the inverted control (which does not bound real-only star cores), the saturation veto, the planted PSF arm, the pilot star control and the census-wide catalogue-row test below.
- No exposure-time constancy test, no cross-filter rate and no full-release rate can be claimed from one 101.2 s F146 exposure on one date.

## What was measured

This is a detector-pixel morphology census, not a sky-source claim, on program 1026 only. It is the complement of muse_1026cosmic on the identical frame. That census counts sharp SINGLE pixels (sig>=12, neighbour-max ratio<=0.35, sum3<=1.90, sum5<=2.40) and is Tier-A positive pooled (1110 real vs 397 inverted single pixels; Tier B inverted-dominated, as expected without DO_NOT_USE exclusion). Here the observable is different: connected multi-pixel clusters (sigB>=8 against the 128 px block median; headline pool 2-6 px with peak sigB>=12), classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise), under the detector frozen by muse_deepcosmictracks and copied verbatim (trackdetect.py byte-identical). The inverted-image control (sign-flipped sigB, same maps) is subtracted per cell. A saturation (DQ bit 2) veto applies in both tiers. Rates are per 10^6 pixel-seconds with tier-specific searched areas, errors Poisson from both arms. No muse_1026cosmic, muse_deepcosmictracks or muse_1061tracks number is pooled into any headline here; sibling numbers quoted are context only.

Sample (frozen before counting, attached RULES.md and verified by 01_inventory.py against the bucket key index): the whole program - the single F146 exposure, all 18 detectors, 18 detector-exposures (batch_count 18). Headline rates are Tier A pooled per class, with per-detector Tier-A rates and Tier-B pooled/per-detector rates (upper bounds) in the tables.

## Headline Tier-A rates (pooled, F146)

Tier A TRACK: 608 real, 9 inverted, net 599, net rate 0.01990+-0.00083 per 10^6 pixel-s, raw real rate 0.02019 per 10^6 pixel-s, saturation-vetoed real/inverted 106/0
Tier A PAIR: 2184 real, 33 inverted, net 2151, net rate 0.07144+-0.00156 per 10^6 pixel-s, raw real rate 0.07254 per 10^6 pixel-s, saturation-vetoed real/inverted 49/6
Tier A COMPACT: 9478 real, 4 inverted, net 9474, net rate 0.31467+-0.00323 per 10^6 pixel-s, raw real rate 0.31480 per 10^6 pixel-s, saturation-vetoed real/inverted 276/1

## Tier-B sensitivity rates (upper bounds)

Tier B TRACK: 628 real, 1298 inverted, net -670, net rate -0.02212+-0.00145 per 10^6 pixel-s, raw real rate 0.02074 per 10^6 pixel-s, saturation-vetoed real/inverted 106/0 (upper bound; net at or below zero, raw real rate quoted in tables)
Tier B PAIR: 2217 real, 10008 inverted, net -7791, net rate -0.25726+-0.00365 per 10^6 pixel-s, raw real rate 0.07320 per 10^6 pixel-s, saturation-vetoed real/inverted 49/6 (upper bound; net at or below zero, raw real rate quoted in tables)
Tier B COMPACT: 9636 real, 3342 inverted, net 6294, net rate 0.20783+-0.00376 per 10^6 pixel-s, raw real rate 0.31818 per 10^6 pixel-s, saturation-vetoed real/inverted 276/1

Tier B is reported alongside Tier A exactly as in muse_1026cosmic: without DO_NOT_USE exclusion the inverted control is swamped by static-bad-pixel dips, so Tier-B nets are upper bounds on their classes, not detections. Any Tier-A cell with net at or below zero is likewise an upper bound (frozen contamination rule; no post-hoc cut was applied), with its raw real rate in the tables. COMPACT is the morphology control population (expected star/galaxy cores): a TRACK excess that merely tracked a COMPACT excess would not be a track signal. Per-detector heterogeneity (Tier A, diagnostic only, reported not smoothed): PAIR: chi2 53.770446356226884 on 17 dof (diagnostic only, not smoothed)
TRACK: chi2 28.634960777019185 on 17 dof (diagnostic only, not smoothed)
COMPACT: chi2 39.78815140017462 on 17 dof (diagnostic only, not smoothed). Size, elongation and orientation distributions and DQ fractions are in the attached tables bundle and figures.

## Inverted-control check (frozen)

Tier A clean headline pool pooled: 12270 real, 46 inverted, net 12224.
Tier B clean headline pool pooled: 12481 real, 14648 inverted, net -2167 (upper-bound tier; see above).

## Controls: planted recovery, PSF arm, catalogue rows, inverted

Planted on a copy of the pilot frame (F146 wfi01 of the same single exposure; planted copies excluded from rates, the unplanted wfi01 count enters the census once; 40 positions per shape/sigma cell, equal per-pixel sigma 12/20/40, quiet positions also free of HOT|WARM|DO_NOT_USE in an 11 px box so the Tier-A recovery definition is achievable): straight lines of length 3, 4 and 6 (horizontal, vertical and diagonal) at sigma>=20 recover as TRACK 479 of 480, 2 px pairs as PAIR 160 of 160, and the Moffat PSF arm (FWHM 1.7 px, peak sig 20/40) is not-TRACK 76 of 80 (per-shape cells in tables bundle, planted_summary.txt). Recovery requires a sat-clean, Tier-A-clean headline cluster within 1 px of the planted peak. Single-pixel plants lie outside the 2-6 px headline pool by construction. The L-triple class is reported as measured. Census-wide catalogue-row test (all 18 detectors, Tier-A clean real cluster pixels): 160688 L4 rows over 18 detectors: 11558 (7.193%) within 2 px and 11860 (7.381%) within 5 px (Chebyshev) of a Tier-A clean real cluster pixel; shifted (+50,+50 px) control 172 within 2 px, 800 within 5 px. On the unplanted pilot frame, bright L4 rows (psf_flux>2e4 nJy) matched to headline-pool clusters within 2 px are reported in planted_summary.txt and bound star-core leakage into TRACK on that frame; neither control removes census clusters. Cluster-centric version (Amendment A1 diagnostic, per-class fraction of Tier-A clean clusters matched to a row within 2 px, shifted control in parentheses in the tables): PAIR 2000 of 2184 clusters matched (91.6%; shifted control 22); TRACK 539 of 608 clusters matched (88.7%; shifted control 9); COMPACT 9019 of 9478 clusters matched (95.2%; shifted control 137). The TRACK matched fraction against its shifted control means most Tier-A TRACK clusters sit on catalogue sources in this single exposure; the unmatched minority is not promoted to a headline class (no post-hoc cut was applied).

## Limitations and what was not checked

- Single exposure (above): no repeat-based static exclusion of any kind exists; Tier A (biased low) and Tier B (contamination-dominated, upper bound) bracket the static-cleaning problem rather than solving it.
- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving multi-pixel clusters at sig>=8/peak>=12 in this one frozen configuration only (one F146 exposure, 101.2 s, one date). No full-release, cross-filter or exposure-time claim is made.
- Sky-fixed faint star/galaxy cores cannot be removed by repetition; the inverted control does not bound them. The catalogue-row association fraction and COMPACT class bound the problem in aggregate only.
- Two-pixel PAIR elongation is undefined (a pair is trivially linear); pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes; a track population living mostly there would be missed.
- The latent-image test for single-date sky sources does not apply (no sky source claimed). Known-object position checks are likewise not applicable to a detector census; novelty was checked against the Skydex index at staging.
- DQ recovery fractions on Tier-A clusters are conditional on non-DNU pixels (labelled in the tables; peak-DNU is 0 by construction in Tier A).

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector copied verbatim from muse_deepcosmictracks. 01_inventory.py verifies the single-exposure sample against the bucket key index, 02_pilot_planted.py is the planted/star pilot, 03_census.py the gated resumable census, 04_analyze.py the DQ-tier unions and rates, 05_catrows.py the catalogue-row test, 05b_catclusters.py its cluster-centric diagnostic, 06_figures.py the three figures and this file generator is 07_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, planted, catalogue-row and inventory tables with ### headers; per-detector-exposure npz chunks and clean_clusters.csv are rebuilt by the census/analysis and are not attached.
