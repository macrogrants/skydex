---
id: roman-bulge-1054-cosmic-ray-multi-pixel-track-census
name: "Roman bulge 1054 L2: multi-pixel cosmic-ray track/cluster morphology census"
short_description: "2-6 px cosmic-ray track morphology census in 279 bulge 1054 L2 detector-exposures"
claim: "Multi-pixel (2-6 px) cosmic-ray-like track/cluster morphology census in 279 Roman program 1054 (bulge) L2 detector-exposures, the bulge complement to the PR923/muse_bulgecosmic single-pixel sharp-seed census (which rejects pairs/triples by construction) and the 1054 instance of the deep-fields multi-pixel track detector. Frozen detector (sigB>=8 candidate pixels, peak>=12, second-moment elongation>=1.8/perp<=0.65 px TRACK class): F146 TRACK apparent net rate 0.00369+-0.00065 per 10^6 pixel-s (227 real, 158 inverted) against a COMPACT control rate of 0.00068+-0.00022. The bulge field is crowded and the inverted control cannot remove positive star-core light, so every TRACK/PAIR rate is quoted as an apparent rate and as an upper bound on the cosmic-ray track rate; planted tracks that form headline clusters classify as TRACK, but in-situ planted detection is low in the crowded field (see planted aggregates)."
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
  - src: findings/assets/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "Apparent net (real minus inverted) 2-6 px cluster rates per filter: TRACK and PAIR (top, upper bounds on cosmic-ray rates in this crowded field) and COMPACT control (bottom). Error bars Poisson. F146 is samples A+B (216 det-exp); other filters are sample C odd detectors (9 each). No pooling across filters."
  - src: findings/assets/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "F146 A+B clean size distribution (left, net counts by npix) and elongation distribution for 3-6 px clusters (right, net counts by second-moment elongation bin)."
  - src: findings/assets/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "F146 A+B clean orientation histograms (detector position angle, 30-degree bins), real vs inverted, for TRACK (left) and PAIR (right)."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/fig_rates.png
  figure_caption: "Apparent net 2-6 px rates by morphology class and filter. In this crowded bulge field TRACK/PAIR apparent rates are upper bounds on any cosmic-ray track rate; COMPACT (round 3-6 px) is the star-core contamination control."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054 bulge multi-pixel track morphology census
summary_rows:
- label: "F146 TRACK apparent net"
  value: "net 69 (227 real, 158 inverted)"
  dim: "0.00369+-0.00065 per 10^6 pixel-s (upper bound on CR track rate)"
- label: "F062 TRACK apparent net"
  value: "net 105 (105 real, 0 inverted)"
  dim: "0.14959+-0.01460 per 10^6 pixel-s (upper bound on CR track rate)"
- label: "F087 TRACK apparent net"
  value: "net 1 (1 real, 0 inverted)"
  dim: "0.00129+-0.00129 per 10^6 pixel-s (upper bound on CR track rate)"
- label: "F106 TRACK apparent net"
  value: "net 3 (6 real, 3 inverted)"
  dim: "0.00560+-0.00393 per 10^6 pixel-s (upper bound on CR track rate)"
- label: "F129 TRACK apparent net"
  value: "net -34 (4 real, 38 inverted)"
  dim: "-0.03271+-0.00688 per 10^6 pixel-s (upper bound on CR track rate)"
- label: "F158 TRACK apparent net"
  value: "net -117 (11 real, 128 inverted)"
  dim: "-0.11431+-0.01249 per 10^6 pixel-s (upper bound on CR track rate)"
- label: "F184 TRACK apparent net"
  value: "net 66 (220 real, 154 inverted)"
  dim: "0.16238+-0.02488 per 10^6 pixel-s (upper bound on CR track rate)"
- label: "F213 TRACK apparent net"
  value: "net -35 (0 real, 35 inverted)"
  dim: "-0.03218+-0.00544 per 10^6 pixel-s (upper bound on CR track rate)"
- label: "F146 COMPACT control (3-6 px round)"
  value: "net 16 (30 real, 14 inverted)"
  dim: "0.00068+-0.00022 per 10^6 pixel-s"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (L2 calibrated detector images; L4 catalogues for the pilot star control only); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet pilot star control only)
  release: First public commissioning release (bucket listing of 2026-12-09)
batch_count: 279
reproduce:
  command: "See attached code bundle and run_all.sh. The census gates each fetch on 1-minute load below 40 (never started at 48 or above) with 1 worker and resumes from per-detector-exposure npz chunks; L2 arrays are fetched by ASDF range reads so no calibrated file is retained."
  files:
  - path: findings/code/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/run_all.sh
    label: "attached file run_all.sh"
  - path: findings/code/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/gated_run.py
    label: "attached file gated_run.py"
  - path: findings/code/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/fetchlib.py
    label: "attached file fetchlib.py"
  - path: findings/code/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/trackdetect.py
    label: "attached file trackdetect.py"
  - path: findings/code/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/01_inventory.py
    label: "attached file 01_inventory.py"
  - path: findings/code/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/02_pilot_planted.py
    label: "attached file 02_pilot_planted.py"
  - path: findings/code/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/03_census.py
    label: "attached file 03_census.py"
  - path: findings/code/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/04_analyze.py
    label: "attached file 04_analyze.py"
  - path: findings/code/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/05_figures.py
    label: "attached file 05_figures.py"
  - path: findings/code/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/06_make_entry.py
    label: "attached file 06_make_entry.py"
  - path: findings/code/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/RULES.md
    label: "attached file RULES.md"
  - path: findings/assets/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "attached file fig_rates.png"
  - path: findings/assets/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "attached file fig_morph.png"
  - path: findings/assets/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "attached file fig_orientation.png"
  - path: findings/assets/roman-bulge-1054-cosmic-ray-multi-pixel-track-census/tables_bundle.txt
    label: "attached file tables_bundle.txt"
---

## What was measured

This is a detector-pixel morphology census, not a sky-source claim. It is the bulge (program 1054) instance of the multi-pixel track detector built for the deep fields, and the morphology complement of two single-pixel censuses: PR923 (`roman-commissioning-cosmic-ray-sharp-pixel-rate`, programs 1049/1084) and the bulge single-pixel census on these same 279 detector-exposures (`roman-bulge-1054-cosmic-ray-sharp-pixel-rate`). Those count sharp SINGLE pixels (sig>=12, neighbour-max ratio<=0.35, sum3<=1.90, sum5<=2.40); every kept cluster there is 1 px and planted equal-brightness pairs/triples recover 0/40 by construction. Here candidate pixels are instead connected multi-pixel clusters: sigB>=8 (excB/ERR against the 128 px block median, same maps), 8-connected, headline pool 2-6 px with peak sigB>=12, classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise). Orientation is recorded per cluster. The inverted-image control (sign-flipped sigB) is subtracted per cell. Static HOT/WARM, static-DNU (>=3 exposures), pooled candidate-persistence (>=3 exposures) and, for the aligned F146 A-B pairs, pair-persistence exclusions, plus a saturation (DQ bit 2) veto, remove detector-fixed and saturated-core clusters; searched area is per-sign. Rates are per 10^6 pixel-seconds with Poisson errors from both arms. No single-pixel rate is pooled into any headline here.

Sample (frozen before counting, attached RULES.md): the 279-detector-exposure bulge sample of the single-pixel bulge census — F146 sample A (2026-09-29, one exposure per subfield sf0-5, all 18 detectors, 108) plus aligned mates B (108), and sample C (one exposure per filter F062/F087/F106/F129/F158/F184/F213 closest to the sf2 target, odd detectors, 63; C has no aligned mate). The trailed first-exposure dates 2026-09-15/16 are excluded. Rates are never pooled across filters or exposure times (F146/F087/F213 are 66.41 s; the other C filters 60.09 s).

## Crowded-field contamination, stated plainly

The bulge field is crowded: per detector-exposure the candidate-pixel count at sigB>=8 is a few percent of all pixels, dominated by star light and fluctuations on the dense faint-source background (the single-pixel bulge census found the same, and quoted its rates as upper bounds). For this morphology census the contamination is positive-only: star cores are real bright 3-6 px clusters, the inverted control cannot subtract them, and detector-coordinate persistence exclusions only catch cores that repeat at the same detector pixel. Accordingly, under a rule frozen before counting, every TRACK and PAIR apparent net rate below is quoted as an upper bound on the cosmic-ray track/pair rate, and COMPACT (round 3-6 px, the expected star-core class) is reported beside TRACK in every table as the contamination control. A TRACK excess that merely tracked the COMPACT excess would be contamination, not a track signal; no cluster-by-cluster star veto was applied, and no post-hoc cut was taken.

## Headline TRACK rates (apparent; upper bounds on cosmic-ray track rate)

F146 TRACK: 227 real, 158 inverted, net 69, 0.00369+-0.00065 per 10^6 pixel-s, raw real 0.00817, sat-vetoed real 588 / inverted 456
F062 TRACK: 105 real, 0 inverted, net 105, 0.14959+-0.01460 per 10^6 pixel-s, raw real 0.14959, sat-vetoed real 28 / inverted 5
F087 TRACK: 1 real, 0 inverted, net 1, 0.00129+-0.00129 per 10^6 pixel-s, raw real 0.00129, sat-vetoed real 13 / inverted 3
F106 TRACK: 6 real, 3 inverted, net 3, 0.00560+-0.00393 per 10^6 pixel-s, raw real 0.00862, sat-vetoed real 21 / inverted 4
F129 TRACK: 4 real, 38 inverted, net -34, -0.03271+-0.00688 per 10^6 pixel-s, raw real 0.00579, sat-vetoed real 19 / inverted 1 (upper bound; net rate at or below zero)
F158 TRACK: 11 real, 128 inverted, net -117, -0.11431+-0.01249 per 10^6 pixel-s, raw real 0.01604, sat-vetoed real 25 / inverted 4 (upper bound; net rate at or below zero)
F184 TRACK: 220 real, 154 inverted, net 66, 0.16238+-0.02488 per 10^6 pixel-s, raw real 0.31842, sat-vetoed real 20 / inverted 3
F213 TRACK: 0 real, 35 inverted, net -35, -0.03218+-0.00544 per 10^6 pixel-s, raw real 0.00000, sat-vetoed real 15 / inverted 4 (upper bound; net rate at or below zero)

## PAIR rates (apparent; upper bounds on cosmic-ray pair rate)

F146 PAIR: 17911 real, 1556 inverted, net 16355, 0.60072+-0.00495 per 10^6 pixel-s, raw real 0.64487, sat-vetoed real 402 / inverted 975
F062 PAIR: 2191 real, 1 inverted, net 2190, 3.12052+-0.06670 per 10^6 pixel-s, raw real 3.12152, sat-vetoed real 22 / inverted 4
F087 PAIR: 81 real, 1 inverted, net 80, 0.10388+-0.01168 per 10^6 pixel-s, raw real 0.10479, sat-vetoed real 8 / inverted 1
F106 PAIR: 70 real, 4 inverted, net 66, 0.09654+-0.01219 per 10^6 pixel-s, raw real 0.10057, sat-vetoed real 20 / inverted 5
F129 PAIR: 125 real, 87 inverted, net 38, 0.09278+-0.01874 per 10^6 pixel-s, raw real 0.18093, sat-vetoed real 21 / inverted 6
F158 PAIR: 209 real, 279 inverted, net -70, 0.02057+-0.02708 per 10^6 pixel-s, raw real 0.30469, sat-vetoed real 15 / inverted 9
F184 PAIR: 3371 real, 260 inverted, net 3111, 4.61558+-0.08561 per 10^6 pixel-s, raw real 4.87901, sat-vetoed real 18 / inverted 5
F213 PAIR: 76 real, 130 inverted, net -54, -0.01958+-0.01553 per 10^6 pixel-s, raw real 0.09993, sat-vetoed real 13 / inverted 11 (upper bound; net rate at or below zero)

## COMPACT control rates (star-core contamination gauge)

F146 COMPACT: 30 real, 14 inverted, net 16, 0.00068+-0.00022 per 10^6 pixel-s, raw real 0.00108, sat-vetoed real 600 / inverted 638
F062 COMPACT: 1269 real, 0 inverted, net 1269, 1.80794+-0.05075 per 10^6 pixel-s, raw real 1.80794, sat-vetoed real 28 / inverted 0
F087 COMPACT: 1 real, 0 inverted, net 1, 0.00129+-0.00129 per 10^6 pixel-s, raw real 0.00129, sat-vetoed real 41 / inverted 1
F106 COMPACT: 9 real, 0 inverted, net 9, 0.01293+-0.00431 per 10^6 pixel-s, raw real 0.01293, sat-vetoed real 13 / inverted 1
F129 COMPACT: 8 real, 51 inverted, net -43, -0.04010+-0.00831 per 10^6 pixel-s, raw real 0.01158, sat-vetoed real 19 / inverted 2 (upper bound; net rate at or below zero)
F158 COMPACT: 16 real, 174 inverted, net -158, -0.15387+-0.01464 per 10^6 pixel-s, raw real 0.02333, sat-vetoed real 15 / inverted 4 (upper bound; net rate at or below zero)
F184 COMPACT: 1768 real, 151 inverted, net 1617, 2.40592+-0.06212 per 10^6 pixel-s, raw real 2.55891, sat-vetoed real 15 / inverted 3
F213 COMPACT: 7 real, 19 inverted, net -12, -0.00826+-0.00531 per 10^6 pixel-s, raw real 0.00920, sat-vetoed real 31 / inverted 2 (upper bound; net rate at or below zero)

Per-subfield (F146), per-detector (F146), per-exposure tables, raw rates, size/elongation/orientation distributions, DQ fractions, SINGLE/EXTENDED/low-peak tallies and saturation-vetoed counts are in the attached tables bundle and figures.

## Controls: planted recovery, PSF arm, star pilot, inverted

Planted on the two pilot frames P1/P2 (wfi09 F146, excluded from rates), 40 quiet positions sought per shape/sigma cell (found number is the denominator if fewer exist in the bulge; see tables bundle): straight lines length 3/4/6 (horizontal/vertical/diagonal), pairs, L-triple and a Moffat PSF arm (FWHM 1.7 px), at per-pixel sig 12/20/40, in two frozen arms — SCI-add (sig x ERR added) and bg-adjusted (pixels set to block median + sig x ERR, detector logic only, labelled). Aggregates at sig>=20:

add line3_h sig>=20: {'MISS': 4} of 4
add line4_diag sig>=20: {'MISS': 4} of 4
add line6_h sig>=20: {'MISS': 4} of 4
add pair_h sig>=20: {'MISS': 6} of 6
add psf sig>=20: {'MISS': 4} of 4
add L3 sig>=20: {'MISS': 4} of 4
bgadj line3_h sig>=20: {'MISS': 121, 'TRACK': 36, 'COMPACT': 3} of 160
bgadj line4_diag sig>=20: {'MISS': 140, 'TRACK': 20} of 160
bgadj line6_h sig>=20: {'MISS': 143, 'TRACK': 17} of 160
bgadj pair_h sig>=20: {'MISS': 111, 'TRACK': 10, 'PAIR': 34, 'COMPACT': 5} of 160
bgadj psf sig>=20: {'MISS': 129, 'COMPACT': 30, 'PAIR': 1} of 160
bgadj L3 sig>=20: {'MISS': 125, 'TRACK': 6, 'COMPACT': 29} of 160

In the bg-adjusted arm at sig>=20, straight-line plants (both pilots, line3/4/6 all orientations) form a headline cluster in 148 of 960 cases and 143 of those 148 detected cases classify as TRACK: the second-moment classifier works on isolated clusters, but in the crowded bulge most plants merge into extended (>6 px, not headline) neighbour structure and are missed. In the SCI-add arm at sig>=20 only 0 of 49 planted cells (1-2 quiet positions per cell) form a headline cluster at all. Planted recovery therefore bounds sensitivity from above in this field; it does not support a completeness-corrected cosmic-ray track rate, and none is quoted.

Per-cell detail is in planted_summary.txt in the bundle. On the unplanted pilot frames, bright L4 catalogue stars (psf_flux>2e4 nJy) matched to headline-pool clusters within 2 px give the matched class mix and TRACK fraction among 3-6 px matches (planted_summary.txt); this bounds star-core leakage into TRACK in the bulge and is why TRACK rates carry the upper-bound framing above. The inverted control is subtracted in every rate; cells with net at or below zero are upper bounds a fortiori.

## Limitations and what was not checked

- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving 2-6 px slope clusters at sig>=8/peak>=12 in program 1054 only. No other program is covered and per-second rates must not be pooled across filters/exposure times.
- Crowding dominates: apparent TRACK/PAIR rates are upper bounds on cosmic-ray rates (frozen rule). C-filter exposures have no aligned mate, so pair-persistence does not apply there; sky-fixed cores at differing detector pixels escape all detector-coordinate exclusions and are bounded only by COMPACT, the inverted control, the saturation veto, the PSF arm and the pilot star control.
- Two-pixel PAIR elongation is undefined; pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes.
- Latent-image test: not applicable (no sky source claimed). Known-object position checks likewise not applicable to a detector census; novelty was checked against the Skydex index at staging.
- L4 catalogue matching was pilot-only (two detector-exposures); a census-wide catalogue-row association fraction was not measured.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector (identical to the deep-fields sibling). 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the two-arm planted/star pilot, 03_census.py the gated resumable census, 04_analyze.py the unions and rates, 05_figures.py the three figures and this file generator is 06_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
