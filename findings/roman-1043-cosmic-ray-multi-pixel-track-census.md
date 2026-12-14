---
id: roman-1043-cosmic-ray-multi-pixel-track-census
name: "Roman program 1043 L2: multi-pixel cosmic-ray track/cluster morphology census (3 epochs, F062/F158)"
short_description: "1043 2-6 px cosmic-ray track/cluster morphology census, 216 L2 detector-exposures, 3 epochs x F062/F158"
claim: "Multi-pixel (2-6 px) cosmic-ray-like cluster morphology census in program 1043 (Kepler-field main pointing), 216 L2 detector-exposures (3 epochs x F062/F158 x 9 odd detectors x 4 repeats) on the frozen muse_1043cosmic subsample, the morphology complement to its single-pixel sharp-seed census of the same frames, which rejects pairs/triples by construction. Frozen detector (sigB>=8, peak>=12, second-moment elongation/perp-RMS; PAIR/TRACK/COMPACT classes): headline per-(epoch,filter) TRACK/PAIR/COMPACT net rates (real minus inverted) per 10^6 pixel-s in the tables. Overall the clean headline pool is not inverted-dominated (26048 real against 548 inverted), and none of the 18 per-(epoch,filter)/class cells has net at or below zero. Planted straight tracks recover as TRACK and planted PSF cores do not. The E0 F062 cell is anomalous and reported as measured, not as a clean cosmic-ray rate: its TRACK excess is orientation-concentrated (60-120 deg) and survives the within-epoch persistence exclusion that removes the corresponding E0 F158 population (repeat pointings are identical to <0.1 arcsec in both), consistent with early-epoch elongated star cores escaping detector-coordinate persistence; no cause is claimed."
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
  - src: findings/assets/roman-1043-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "Net multi-pixel cluster rates by class (TRACK blue, PAIR orange, COMPACT green) per epoch/filter, frozen detector. Error bars Poisson. Cells at or below zero are upper bounds."
  - src: findings/assets/roman-1043-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "Clean cluster size distribution by epoch/filter (left) and elongation distribution pooled over epochs/filters (right, 3-6 px), net counts."
  - src: findings/assets/roman-1043-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "TRACK (left) and PAIR (right) orientation histograms pooled over epochs/filters (detector position angle, 30-degree bins), real vs inverted."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/roman-1043-cosmic-ray-multi-pixel-track-census/fig_rates.png
  figure_caption: "Net (real minus inverted) 2-6 px cluster rates by morphology class and epoch/filter. TRACK is the elongated straight-track class; PAIR is 2 px; COMPACT is the round 3-6 px control population."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1043 main pointing multi-pixel track census
summary_rows:
- label: "E0 F062 TRACK"
  value: "net 3849 (3905 real, 56 inverted)"
  dim: "0.09897+-0.00162 per 10^6 pixel-s"
- label: "E0 F158 TRACK"
  value: "net 525 (542 real, 17 inverted)"
  dim: "0.01360+-0.00061 per 10^6 pixel-s"
- label: "E1 F062 TRACK"
  value: "net 404 (417 real, 13 inverted)"
  dim: "0.01037+-0.00053 per 10^6 pixel-s"
- label: "E1 F158 TRACK"
  value: "net 372 (391 real, 19 inverted)"
  dim: "0.00961+-0.00052 per 10^6 pixel-s"
- label: "E2 F062 TRACK"
  value: "net 388 (398 real, 10 inverted)"
  dim: "0.00995+-0.00052 per 10^6 pixel-s"
- label: "E2 F158 TRACK"
  value: "net 395 (406 real, 11 inverted)"
  dim: "0.01020+-0.00053 per 10^6 pixel-s"
- label: "E0 F062 PAIR"
  value: "net 3631 (3752 real, 121 inverted)"
  dim: "0.09339+-0.00160 per 10^6 pixel-s"
- label: "E0 F158 PAIR"
  value: "net 1905 (1936 real, 31 inverted)"
  dim: "0.04933+-0.00115 per 10^6 pixel-s"
- label: "E1 F062 PAIR"
  value: "net 2827 (2891 real, 64 inverted)"
  dim: "0.07254+-0.00139 per 10^6 pixel-s"
- label: "E1 F158 PAIR"
  value: "net 2241 (2321 real, 80 inverted)"
  dim: "0.05788+-0.00126 per 10^6 pixel-s"
- label: "E2 F062 PAIR"
  value: "net 2722 (2753 real, 31 inverted)"
  dim: "0.06983+-0.00135 per 10^6 pixel-s"
- label: "E2 F158 PAIR"
  value: "net 2317 (2360 real, 43 inverted)"
  dim: "0.05983+-0.00127 per 10^6 pixel-s"
- label: "Planted straight tracks (line3/4/6, sig>=20, pilot frame)"
  value: "TRACK 480 of 480"
  dim: "pairs PAIR 160 of 160; PSF not-TRACK 76 of 80"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1043 (L2 calibrated detector images; L4 catalogue for the pilot star control); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1043 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet pilot star control only)
  release: First public commissioning release (bucket listing of 2026-12-09)
batch_count: 216
reproduce:
  command: "See attached code bundle and run_all.sh. The census gates each fetch on 1-minute load below 40 and resumes from per-detector-exposure npz chunks; L2 arrays are fetched by ASDF range reads so no calibrated file is retained. All compute was on kurn."
  files:
  - path: findings/code/roman-1043-cosmic-ray-multi-pixel-track-census/run_all.sh
    label: "attached file run_all.sh"
  - path: findings/code/roman-1043-cosmic-ray-multi-pixel-track-census/gated_run.py
    label: "attached file gated_run.py"
  - path: findings/code/roman-1043-cosmic-ray-multi-pixel-track-census/fetchlib.py
    label: "attached file fetchlib.py"
  - path: findings/code/roman-1043-cosmic-ray-multi-pixel-track-census/trackdetect.py
    label: "attached file trackdetect.py"
  - path: findings/code/roman-1043-cosmic-ray-multi-pixel-track-census/01_inventory.py
    label: "attached file 01_inventory.py"
  - path: findings/code/roman-1043-cosmic-ray-multi-pixel-track-census/02_pilot_planted.py
    label: "attached file 02_pilot_planted.py"
  - path: findings/code/roman-1043-cosmic-ray-multi-pixel-track-census/03_census.py
    label: "attached file 03_census.py"
  - path: findings/code/roman-1043-cosmic-ray-multi-pixel-track-census/04_analyze.py
    label: "attached file 04_analyze.py"
  - path: findings/code/roman-1043-cosmic-ray-multi-pixel-track-census/05_figures.py
    label: "attached file 05_figures.py"
  - path: findings/code/roman-1043-cosmic-ray-multi-pixel-track-census/06_make_entry.py
    label: "attached file 06_make_entry.py"
  - path: findings/code/roman-1043-cosmic-ray-multi-pixel-track-census/RULES.md
    label: "attached file RULES.md"
  - path: findings/assets/roman-1043-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "attached file fig_rates.png"
  - path: findings/assets/roman-1043-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "attached file fig_morph.png"
  - path: findings/assets/roman-1043-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "attached file fig_orientation.png"
  - path: findings/assets/roman-1043-cosmic-ray-multi-pixel-track-census/tables_bundle.txt
    label: "attached file tables_bundle.txt"
---

## What was measured

This is a detector-pixel morphology census, not a sky-source claim, on program 1043 only (Kepler-field main pointing, centre RA 294.32 Dec +46.39, epochs E0 2026-09-20, E1 2026-10-23 and E2 2026-11-15, rolls 277/251/228 deg). It is the complement of the sibling single-pixel census muse_1043cosmic on the identical frozen subsample. That census counts sharp SINGLE pixels (sig>=12, neighbour-max ratio<=0.35, sum3<=1.90, sum5<=2.40); every kept cluster there is 1 px, planted equal-brightness pairs/triples recover 0/40 by construction, and its per-(date,filter) net rates are all positive (E0 F062 0.0691, E0 F158 0.0546, E1 F062 0.0437, E1 F158 0.0344, E2 F062 0.0505, E2 F158 0.0372 per 10^6 pixel-s; pooled reference 0.0483; quoted context only, not pooled here). Here the observable is different: connected multi-pixel clusters (sigB>=8 pixels against the 128 px block median, same maps; headline pool 2-6 px with peak sigB>=12), classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise, the star/galaxy-core control population), under the detector frozen by muse_deepcosmictracks for programs 1049/1062/1084 and mirrored for 1061. The inverted-image control (sign-flipped sigB from the same maps) is subtracted per cell, with an explicit inverted-dominance check (below). Per (epoch,filter,detector) HOT/WARM, static-DNU (>=3/4 repeats) and sign-specific candidate-persistence exclusions (>=3/4 within cell, >=8/24 pooled per detector) plus a saturation (DQ bit 2) veto define the clean pool; searched area is per-sign. Rates are per 10^6 pixel-seconds, errors Poisson from both arms. No muse_1043cosmic, muse_deepcosmictracks or muse_1061tracks number is pooled into any headline here.

Sample (frozen before counting, attached RULES.md): the muse_1043cosmic subsample — 3 epochs x 2 filters (F062/F158, both 66.41188 s effective) x repeats _0001.._0004 x odd detectors wfi01,03,05,07,09,11,13,15,17: 24 exposures, 216 detector-exposures, 54 (epoch,filter,detector) cells. Headline rates are per (epoch,filter) and class (18 cells); neither filters nor epochs are pooled in the headline, and pooled lines appear only as labelled reference in the tables.

## Headline TRACK rates

E0 F062 TRACK: 3905 real, 56 inverted, net 3849, net rate 0.09897+-0.00162 per 10^6 pixel-s, raw real rate 0.10039 per 10^6 pixel-s, saturation-vetoed real/inverted 77/3
E0 F158 TRACK: 542 real, 17 inverted, net 525, net rate 0.01360+-0.00061 per 10^6 pixel-s, raw real rate 0.01403 per 10^6 pixel-s, saturation-vetoed real/inverted 70/4
E1 F062 TRACK: 417 real, 13 inverted, net 404, net rate 0.01037+-0.00053 per 10^6 pixel-s, raw real rate 0.01070 per 10^6 pixel-s, saturation-vetoed real/inverted 62/2
E1 F158 TRACK: 391 real, 19 inverted, net 372, net rate 0.00961+-0.00052 per 10^6 pixel-s, raw real rate 0.01009 per 10^6 pixel-s, saturation-vetoed real/inverted 59/3
E2 F062 TRACK: 398 real, 10 inverted, net 388, net rate 0.00995+-0.00052 per 10^6 pixel-s, raw real rate 0.01021 per 10^6 pixel-s, saturation-vetoed real/inverted 47/1
E2 F158 TRACK: 406 real, 11 inverted, net 395, net rate 0.01020+-0.00053 per 10^6 pixel-s, raw real rate 0.01048 per 10^6 pixel-s, saturation-vetoed real/inverted 49/2

## PAIR rates

E0 F062 PAIR: 3752 real, 121 inverted, net 3631, net rate 0.09339+-0.00160 per 10^6 pixel-s, raw real rate 0.09646 per 10^6 pixel-s, saturation-vetoed real/inverted 29/19
E0 F158 PAIR: 1936 real, 31 inverted, net 1905, net rate 0.04933+-0.00115 per 10^6 pixel-s, raw real rate 0.05012 per 10^6 pixel-s, saturation-vetoed real/inverted 28/19
E1 F062 PAIR: 2891 real, 64 inverted, net 2827, net rate 0.07254+-0.00139 per 10^6 pixel-s, raw real rate 0.07417 per 10^6 pixel-s, saturation-vetoed real/inverted 36/13
E1 F158 PAIR: 2321 real, 80 inverted, net 2241, net rate 0.05788+-0.00126 per 10^6 pixel-s, raw real rate 0.05991 per 10^6 pixel-s, saturation-vetoed real/inverted 31/16
E2 F062 PAIR: 2753 real, 31 inverted, net 2722, net rate 0.06983+-0.00135 per 10^6 pixel-s, raw real rate 0.07061 per 10^6 pixel-s, saturation-vetoed real/inverted 39/10
E2 F158 PAIR: 2360 real, 43 inverted, net 2317, net rate 0.05983+-0.00127 per 10^6 pixel-s, raw real rate 0.06092 per 10^6 pixel-s, saturation-vetoed real/inverted 41/15

## COMPACT rates (control population)

E0 F062 COMPACT: 1536 real, 20 inverted, net 1516, net rate 0.03898+-0.00101 per 10^6 pixel-s, raw real rate 0.03949 per 10^6 pixel-s, saturation-vetoed real/inverted 374/1
E0 F158 COMPACT: 260 real, 5 inverted, net 255, net rate 0.00660+-0.00042 per 10^6 pixel-s, raw real rate 0.00673 per 10^6 pixel-s, saturation-vetoed real/inverted 367/0
E1 F062 COMPACT: 659 real, 9 inverted, net 650, net rate 0.01668+-0.00066 per 10^6 pixel-s, raw real rate 0.01691 per 10^6 pixel-s, saturation-vetoed real/inverted 336/0
E1 F158 COMPACT: 479 real, 7 inverted, net 472, net rate 0.01219+-0.00057 per 10^6 pixel-s, raw real rate 0.01236 per 10^6 pixel-s, saturation-vetoed real/inverted 338/0
E2 F062 COMPACT: 510 real, 3 inverted, net 507, net rate 0.01300+-0.00058 per 10^6 pixel-s, raw real rate 0.01308 per 10^6 pixel-s, saturation-vetoed real/inverted 329/0
E2 F158 COMPACT: 532 real, 8 inverted, net 524, net rate 0.01353+-0.00060 per 10^6 pixel-s, raw real rate 0.01373 per 10^6 pixel-s, saturation-vetoed real/inverted 328/0

Any cell with net at or below zero is an upper bound on that class, not a detection (frozen contamination rule; no post-hoc cut was applied), and its raw real rate is in the tables. COMPACT is expected to be dominated by star/galaxy cores in this Kepler field and is the morphology control: a TRACK excess that merely tracked the COMPACT excess would not be a track signal. Per-detector, per-(epoch,filter,detector) and reference pooled rates, size/elongation/orientation distributions and DQ fractions are in the attached tables bundle and figures.

## Inverted-dominance check (frozen)

E0_F062: clean real 9193, clean inverted 197, net 8996
E0_F158: clean real 2738, clean inverted 53, net 2685
E1_F062: clean real 3967, clean inverted 86, net 3881
E1_F158: clean real 3191, clean inverted 106, net 3085
E2_F062: clean real 3661, clean inverted 44, net 3617
E2_F158: clean real 3298, clean inverted 62, net 3236
ALL EPOCHS/FILTERS: clean real 26048, clean inverted 548, net 25500

Overall the clean headline pool is not inverted-dominated (26048 real against 548 inverted), and none of the 18 per-(epoch,filter)/class cells has net at or below zero. This is reported for the multi-pixel observable on its own terms; agreement or disagreement with the single-pixel sibling on the same frames is as measured in each census, and no sharp negative-excess cause is identified in either.

## Controls: planted recovery, PSF arm, star pilot, inverted

Planted on the pilot frame (E0 F062 r0104301001001001001_0001 wfi01, excluded from rates; 40 positions per shape/sigma cell, equal per-pixel sigma 12/20/40): straight lines of length 3, 4 and 6 (horizontal, vertical and diagonal) at sigma>=20 recover as TRACK 480 of 480, 2 px pairs as PAIR 160 of 160, and the Moffat PSF arm (FWHM 1.7 px, peak sig 20/40) is not-TRACK 76 of 80 (per-shape cells in tables bundle, planted_summary.txt). Single-pixel plants lie outside the 2-6 px headline pool by construction. The L-triple class is reported as measured. On the unplanted pilot frame, bright L4 catalogue stars (psf_flux>2e4 nJy) were matched to headline-pool clusters within 2 px; the matched class mix is reported in planted_summary.txt and bounds star-core leakage into TRACK in this field; it does not remove census clusters.

## The E0 F062 anomaly (diagnostic after the frozen census; no cut changed)

One headline cell behaves unlike the other five, on every diagnostic that does not use the frozen cuts to define it. E0 F062 TRACK has 3905 clean real clusters (net rate 0.09897 per 10^6 pixel-s), about ten times the other five TRACK cells (391-542 each, rates 0.0096-0.0136), and it is uniform across all nine detectors (per-detector rates in the bundle). Raw (pre-cleaning) TRACK pools are already about three times larger in epoch 0 in both filters (E0 F062 9864, E0 F158 11832, against 3389-4934 in E1/E2; diag_pa_raw.txt in the bundle), and the epoch-0 raw TRACK orientation is concentrated at detector PA 60-120 deg (fraction 0.573 in E0 F062, 0.409 in E0 F158, against 0.39-0.41 in E1/E2); after cleaning the E0 F062 fraction rises to 0.674 while the other clean cells are roughly uniform. The within-epoch persistence exclusion removes the E0 F158 population almost entirely (wfi03 clean survival 72/1220 raw TRACK, 6%) but not the E0 F062 one (465/998, 47%), because far fewer E0 F062 candidate pixels recur in >=3 of 4 repeats (wfi03: 84912 pixels against 188314 in E0 F158; wfi01: 130312 against 236225; diag_chunks.txt). Repeat pointings cannot explain this: _wcs.asdf reference positions of the four repeats differ by <0.1 arcsec within every visit, dither pattern NONE (diag_wcs2.txt), so the F062 candidate footprints themselves vary from repeat to repeat in epoch 0. The E0 F062 clean TRACK jump-any fraction is also higher (1924/3905 = 49%, against 24-40% in the other TRACK cells; dq_summary.csv). One further epoch-0 peculiarity: the wfi01 E0 F062 _0001 WCS fit has 561 matches against 721-742 for the other epoch-0 repeats. The pattern is consistent with early-epoch elongated star cores whose repeat footprints defeat detector-coordinate persistence in F062, and the E0 F062 TRACK (and, to a lesser extent, PAIR/COMPACT) rates must be read with that caveat; they are reported as measured under the frozen cuts, not interpreted as a cosmic-ray rate change, and no cause is claimed. No cut was changed after seeing this: the anomaly is disclosed, not cut away.

## Limitations and what was not checked

- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving multi-pixel slope clusters at sig>=8/peak>=12 in this one frozen configuration only (216 detector-exposures of the full program, 2 of 8 filters, 9 of 18 detectors). No full-program rate is claimed, and per-second rates must not be pooled across configurations.
- Inverted excess: where the inverted control meets or exceeds the real count the cell is an upper bound, and positive nets inherit the contamination caveat stated in the claim. Any sharp negative-excess population in these products is not identified here.
- Star/galaxy cores that move in detector coordinates between epochs (rolls 277/251/228 deg) escape cross-epoch detector-coordinate persistence; they are bounded by within-epoch persistence, the COMPACT class, the inverted control (which does not bound stars), the saturation veto, the planted PSF arm and the pilot star control, not removed cluster-by-cluster in the census.
- Two-pixel PAIR elongation is undefined (a pair is trivially linear); pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes; a track population living mostly there would be missed.
- The latent-image test for single-date sky sources does not apply (no sky source claimed). Known-object position checks are likewise not applicable to a detector census; novelty was checked against the Skydex index at staging.
- L4 catalogue matching was pilot-only (one detector-exposure); a census-wide catalogue-row association fraction was not measured. The single-pixel sibling measured that test census-wide at single-pixel level; the multi-pixel association is not measured here.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector (copied verbatim from muse_deepcosmictracks, apart from its docstring). 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the planted/star pilot, 03_census.py the gated resumable census, 04_analyze.py the unions and rates, 05_figures.py the three figures and this file's generator is 06_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
