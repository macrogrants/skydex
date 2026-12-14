---
id: roman-1061-cosmic-ray-multi-pixel-track-census
name: "Roman program 1061 L2: multi-pixel cosmic-ray track/cluster morphology census (Abell 3128)"
short_description: "1061 2-6 px cosmic-ray track/cluster morphology census, 180 L2 detector-exposures, five filters"
claim: "Multi-pixel (2-6 px) cosmic-ray-like cluster morphology census in program 1061 (Abell 3128), 180 L2 detector-exposures in five filters on the frozen mid-block repeat-pair subsample, the morphology complement to the single-pixel sharp-seed census of the same frames (muse_1061cosmic), which rejects pairs/triples by construction and is inverted-dominated. Frozen detector (sigB>=8, peak>=12, second-moment elongation/perp-RMS; PAIR/TRACK/COMPACT classes): headline per-filter TRACK/PAIR/COMPACT net rates (real minus inverted) per 10^6 pixel-s in the tables. The inverted control dominates the clean headline pool overall (590 inverted against 294 real), and 11 of the 15 per-filter/class cells have net at or below zero. Those cells are upper bounds only (raw real rates in the tables), and every positive net below carries the same contamination caveat: an unidentified sharp negative-excess population in these L2 products, already seen by the single-pixel sibling census, can also feed the multi-pixel pool. No cause is claimed. Planted straight tracks recover as TRACK and planted PSF cores do not."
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
  - src: findings/assets/roman-1061-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "Net multi-pixel cluster rates by class (TRACK blue, PAIR orange, COMPACT green) per filter, frozen detector. Error bars Poisson. Cells at or below zero are upper bounds."
  - src: findings/assets/roman-1061-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "Clean cluster size distribution by filter (left) and elongation distribution pooled over filters (right, 3-6 px), net counts."
  - src: findings/assets/roman-1061-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "TRACK (left) and PAIR (right) orientation histograms pooled over filters (detector position angle, 30-degree bins), real vs inverted."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/roman-1061-cosmic-ray-multi-pixel-track-census/fig_rates.png
  figure_caption: "Net (real minus inverted) 2-6 px cluster rates by morphology class and filter. TRACK is the elongated straight-track class; PAIR is 2 px; COMPACT is the round 3-6 px control population."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1061 Abell 3128 multi-pixel track census
summary_rows:
- label: "F062 TRACK"
  value: "net -19 (2 real, 21 inverted)"
  dim: "-0.00014+-0.00004 per 10^6 pixel-s"
- label: "F106 TRACK"
  value: "net -28 (0 real, 28 inverted)"
  dim: "-0.00024+-0.00005 per 10^6 pixel-s"
- label: "F146 TRACK"
  value: "net 1 (16 real, 15 inverted)"
  dim: "0.00001+-0.00006 per 10^6 pixel-s"
- label: "F158 TRACK"
  value: "net -32 (1 real, 33 inverted)"
  dim: "-0.00028+-0.00005 per 10^6 pixel-s"
- label: "F213 TRACK"
  value: "net -15 (1 real, 16 inverted)"
  dim: "-0.00013+-0.00004 per 10^6 pixel-s"
- label: "F062 PAIR"
  value: "net -75 (30 real, 105 inverted)"
  dim: "-0.00056+-0.00009 per 10^6 pixel-s"
- label: "F106 PAIR"
  value: "net -108 (7 real, 115 inverted)"
  dim: "-0.00094+-0.00010 per 10^6 pixel-s"
- label: "F146 PAIR"
  value: "net 151 (208 real, 57 inverted)"
  dim: "0.00170+-0.00018 per 10^6 pixel-s"
- label: "F158 PAIR"
  value: "net -118 (9 real, 127 inverted)"
  dim: "-0.00103+-0.00010 per 10^6 pixel-s"
- label: "F213 PAIR"
  value: "net -58 (4 real, 62 inverted)"
  dim: "-0.00051+-0.00007 per 10^6 pixel-s"
- label: "Planted straight tracks (line3/4/6, sig>=20, pilot frame)"
  value: "TRACK 480 of 480"
  dim: "pairs PAIR 160 of 160; PSF not-TRACK 76 of 80"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061 (L2 calibrated detector images; L4 catalogue for the pilot star control); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet pilot star control only)
  release: First public commissioning release (bucket listing of 2026-12-09)
batch_count: 180
reproduce:
  command: "See attached code bundle and run_all.sh. The census gates each fetch on 1-minute load below 40 and resumes from per-detector-exposure npz chunks; L2 arrays are fetched by ASDF range reads so no calibrated file is retained. All compute was on kurn."
  files:
  - path: findings/code/roman-1061-cosmic-ray-multi-pixel-track-census/run_all.sh
    label: "attached file run_all.sh"
  - path: findings/code/roman-1061-cosmic-ray-multi-pixel-track-census/gated_run.py
    label: "attached file gated_run.py"
  - path: findings/code/roman-1061-cosmic-ray-multi-pixel-track-census/fetchlib.py
    label: "attached file fetchlib.py"
  - path: findings/code/roman-1061-cosmic-ray-multi-pixel-track-census/trackdetect.py
    label: "attached file trackdetect.py"
  - path: findings/code/roman-1061-cosmic-ray-multi-pixel-track-census/01_inventory.py
    label: "attached file 01_inventory.py"
  - path: findings/code/roman-1061-cosmic-ray-multi-pixel-track-census/02_pilot_planted.py
    label: "attached file 02_pilot_planted.py"
  - path: findings/code/roman-1061-cosmic-ray-multi-pixel-track-census/03_census.py
    label: "attached file 03_census.py"
  - path: findings/code/roman-1061-cosmic-ray-multi-pixel-track-census/04_analyze.py
    label: "attached file 04_analyze.py"
  - path: findings/code/roman-1061-cosmic-ray-multi-pixel-track-census/05_figures.py
    label: "attached file 05_figures.py"
  - path: findings/code/roman-1061-cosmic-ray-multi-pixel-track-census/06_make_entry.py
    label: "attached file 06_make_entry.py"
  - path: findings/code/roman-1061-cosmic-ray-multi-pixel-track-census/RULES.md
    label: "attached file RULES.md"
  - path: findings/assets/roman-1061-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "attached file fig_rates.png"
  - path: findings/assets/roman-1061-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "attached file fig_morph.png"
  - path: findings/assets/roman-1061-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "attached file fig_orientation.png"
  - path: findings/assets/roman-1061-cosmic-ray-multi-pixel-track-census/tables_bundle.txt
    label: "attached file tables_bundle.txt"
---

## What was measured

This is a detector-pixel morphology census, not a sky-source claim, on program 1061 only (Abell 3128, single visit 2026-10-26/27). It is the complement of the sibling single-pixel census muse_1061cosmic on the identical frozen subsample. That census counts sharp SINGLE pixels (sig>=12, neighbour-max ratio<=0.35, sum3<=1.90, sum5<=2.40); every kept cluster there is 1 px, planted equal-brightness pairs/triples recover 0/40 by construction, and its clean inverted counts exceed its real counts in every filter (all five net rates negative; quoted there as upper bounds on the clean real rates, cause not identified). Here the observable is different: connected multi-pixel clusters (sigB>=8 pixels against the 128 px block median, same maps; headline pool 2-6 px with peak sigB>=12), classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise, the star/galaxy-core control population), under the detector frozen by muse_deepcosmictracks for programs 1049/1062/1084. The inverted-image control (sign-flipped sigB from the same maps) is subtracted per cell, with an explicit inverted-dominance check (below). Static HOT/WARM, static-DNU (>=3/10) and sign-specific candidate-persistence exclusions (per-filter pair and pooled >=3/10 windows) plus a saturation (DQ bit 2) veto define the clean pool; searched area is per-sign. Rates are per 10^6 pixel-seconds, errors Poisson from both arms. No muse_1061cosmic or muse_deepcosmictracks number is pooled into any headline here; the 1061cosmic result above is quoted context only.

Sample (frozen before counting, attached RULES.md): the muse_1061cosmic subsample — per filter (F062 224.54 s, F106/F158/F213 192.91 s, F146 151.80 s) the mid-block consecutive repeat pair, all 18 detectors: 10 exposures, 180 detector-exposures. Headline rates are per filter and class (15 cells); filters are not pooled (different exposure times/blocks), and a pooled-all-filters line appears only in the dominance check.

## Headline TRACK rates

F062 TRACK: 2 real, 21 inverted, net -19, net rate -0.00014+-0.00004 per 10^6 pixel-s, raw real rate 0.00002 per 10^6 pixel-s, saturation-vetoed real/inverted 542/51 (upper bound; net at or below zero, raw real rate quoted in tables)
F106 TRACK: 0 real, 28 inverted, net -28, net rate -0.00024+-0.00005 per 10^6 pixel-s, raw real rate 0.00000 per 10^6 pixel-s, saturation-vetoed real/inverted 516/40 (upper bound; net at or below zero, raw real rate quoted in tables)
F146 TRACK: 16 real, 15 inverted, net 1, net rate 0.00001+-0.00006 per 10^6 pixel-s, raw real rate 0.00018 per 10^6 pixel-s, saturation-vetoed real/inverted 393/34
F158 TRACK: 1 real, 33 inverted, net -32, net rate -0.00028+-0.00005 per 10^6 pixel-s, raw real rate 0.00001 per 10^6 pixel-s, saturation-vetoed real/inverted 500/41 (upper bound; net at or below zero, raw real rate quoted in tables)
F213 TRACK: 1 real, 16 inverted, net -15, net rate -0.00013+-0.00004 per 10^6 pixel-s, raw real rate 0.00001 per 10^6 pixel-s, saturation-vetoed real/inverted 505/53 (upper bound; net at or below zero, raw real rate quoted in tables)

## PAIR rates

F062 PAIR: 30 real, 105 inverted, net -75, net rate -0.00056+-0.00009 per 10^6 pixel-s, raw real rate 0.00023 per 10^6 pixel-s, saturation-vetoed real/inverted 433/50 (upper bound; net at or below zero, raw real rate quoted in tables)
F106 PAIR: 7 real, 115 inverted, net -108, net rate -0.00094+-0.00010 per 10^6 pixel-s, raw real rate 0.00006 per 10^6 pixel-s, saturation-vetoed real/inverted 384/47 (upper bound; net at or below zero, raw real rate quoted in tables)
F146 PAIR: 208 real, 57 inverted, net 151, net rate 0.00170+-0.00018 per 10^6 pixel-s, raw real rate 0.00233 per 10^6 pixel-s, saturation-vetoed real/inverted 330/28
F158 PAIR: 9 real, 127 inverted, net -118, net rate -0.00103+-0.00010 per 10^6 pixel-s, raw real rate 0.00008 per 10^6 pixel-s, saturation-vetoed real/inverted 372/44 (upper bound; net at or below zero, raw real rate quoted in tables)
F213 PAIR: 4 real, 62 inverted, net -58, net rate -0.00051+-0.00007 per 10^6 pixel-s, raw real rate 0.00004 per 10^6 pixel-s, saturation-vetoed real/inverted 385/42 (upper bound; net at or below zero, raw real rate quoted in tables)

## COMPACT rates (control population)

F062 COMPACT: 6 real, 2 inverted, net 4, net rate 0.00003+-0.00002 per 10^6 pixel-s, raw real rate 0.00005 per 10^6 pixel-s, saturation-vetoed real/inverted 1673/7
F106 COMPACT: 0 real, 3 inverted, net -3, net rate -0.00003+-0.00002 per 10^6 pixel-s, raw real rate 0.00000 per 10^6 pixel-s, saturation-vetoed real/inverted 1443/6 (upper bound; net at or below zero, raw real rate quoted in tables)
F146 COMPACT: 9 real, 1 inverted, net 8, net rate 0.00009+-0.00004 per 10^6 pixel-s, raw real rate 0.00010 per 10^6 pixel-s, saturation-vetoed real/inverted 1023/3
F158 COMPACT: 1 real, 4 inverted, net -3, net rate -0.00003+-0.00002 per 10^6 pixel-s, raw real rate 0.00001 per 10^6 pixel-s, saturation-vetoed real/inverted 1450/10 (upper bound; net at or below zero, raw real rate quoted in tables)
F213 COMPACT: 0 real, 1 inverted, net -1, net rate -0.00001+-0.00001 per 10^6 pixel-s, raw real rate 0.00000 per 10^6 pixel-s, saturation-vetoed real/inverted 1462/6 (upper bound; net at or below zero, raw real rate quoted in tables)

Any cell with net at or below zero is an upper bound on that class, not a detection (frozen contamination rule; no post-hoc cut was applied), and its raw real rate is in the tables. COMPACT is expected to be dominated by star/galaxy cores in this crowded cluster field and is the morphology control: a TRACK excess that merely tracked the COMPACT excess would not be a track signal. Per-detector and per-(filter,detector) rates, size/elongation/orientation distributions and DQ fractions are in the attached tables bundle and figures.

## Inverted-dominance check (frozen)

F062: clean real 38, clean inverted 128, net -90
F106: clean real 7, clean inverted 146, net -139
F146: clean real 233, clean inverted 73, net 160
F158: clean real 11, clean inverted 164, net -153
F213: clean real 5, clean inverted 79, net -74
ALL FILTERS: clean real 294, clean inverted 590, net -296

The inverted control dominates the clean headline pool overall (590 inverted against 294 real), and 11 of the 15 per-filter/class cells have net at or below zero. Those cells are upper bounds only (raw real rates in the tables), and every positive net below carries the same contamination caveat: an unidentified sharp negative-excess population in these L2 products, already seen by the single-pixel sibling census, can also feed the multi-pixel pool. No cause is claimed. This mirrors, as a check on a distinct observable, the inverted dominance reported by muse_1061cosmic for the single-pixel detector on these same frames; agreement or disagreement between the two detectors is reported here as measured, and no sharp negative-excess cause is identified in either census.

## Controls: planted recovery, PSF arm, star pilot, inverted

Planted on the pilot frame (F213 r0106101001001003001_0001 wfi01, excluded from rates; 40 positions per shape/sigma cell, equal per-pixel sigma 12/20/40): straight lines of length 3, 4 and 6 (horizontal, vertical and diagonal) at sigma>=20 recover as TRACK 480 of 480, 2 px pairs as PAIR 160 of 160, and the Moffat PSF arm (FWHM 1.7 px, peak sig 20/40) is not-TRACK 76 of 80 (per-shape cells in tables bundle, planted_summary.txt). Single-pixel plants lie outside the 2-6 px headline pool by construction. The L-triple class is reported as measured. On the unplanted pilot frame, bright L4 catalogue stars (psf_flux>2e4 nJy) were matched to headline-pool clusters within 2 px; the matched class mix is reported in planted_summary.txt and bounds star-core leakage into TRACK in this crowded field; it does not remove census clusters.

## Limitations and what was not checked

- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving multi-pixel slope clusters at sig>=8/peak>=12 in this one frozen configuration only (10 of 108 imaging exposures, single 0.282 d visit). No full-release rate is claimed, and per-second rates must not be pooled across configurations.
- Inverted excess: where the inverted control meets or exceeds the real count the cell is an upper bound, and positive nets inherit the contamination caveat stated in the claim. The sharp negative-excess population seen at single-pixel level in these products is not identified here.
- Star/galaxy cores that move in detector coordinates between the pair exposures escape the detector-coordinate persistence exclusion; they are bounded by the COMPACT class, the inverted control (which does not bound stars), the saturation veto, the planted PSF arm and the pilot star control, not removed cluster-by-cluster in the census.
- Two-pixel PAIR elongation is undefined (a pair is trivially linear); pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes; a track population living mostly there would be missed.
- The latent-image test for single-date sky sources does not apply (no sky source claimed). Known-object position checks are likewise not applicable to a detector census; novelty was checked against the Skydex index at staging.
- L4 catalogue matching was pilot-only (one detector-exposure); a census-wide catalogue-row association fraction was not measured. This differs from muse_1061cosmic, which ran that test on five exposures at single-pixel level.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector (copied verbatim from muse_deepcosmictracks). 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the planted/star pilot, 03_census.py the gated resumable census, 04_analyze.py the unions and rates, 05_figures.py the three figures and this file's generator is 06_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
