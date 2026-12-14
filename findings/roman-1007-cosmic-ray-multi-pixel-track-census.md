---
id: roman-1007-cosmic-ray-multi-pixel-track-census
name: "Roman program 1007 L2: multi-pixel cosmic-ray track/cluster morphology census by cell"
short_description: "2-6 px cosmic-ray track morphology census in 144 program 1007 L2 detector-exposures"
claim: "Multi-pixel (2-6 px) cosmic-ray-like cluster/track morphology census in 144 Roman program 1007 L2 detector-exposures (frozen subsample: sorted pointings 0 and 16, filters F062 and F146, odd detectors, 4 repeats each; 4 cells), the morphology complement to the single-pixel sharp-seed census on this subsample which rejects pairs/triples by construction. Frozen detector (sigB>=8 candidate pixels, peak>=12, second-moment elongation classes PAIR/TRACK/COMPACT, saturation veto, static exclusion over the 4 repeats, inverted control subtracted). Headline net TRACK apparent rates per 10^6 pixel-s (upper bounds on any cosmic-ray track rate) are cell A 0.009805+-0.000507; cell B 0.006571+-0.000456; cell C 0.010909+-0.000531; cell D 0.006575+-0.000444; 0 of 4 TRACK cells have net at or below zero. Planted straight tracks (sig>=20, SCI-add arm, two pilots) recover as TRACK 958 of 960; planted PSF cores are not TRACK 150 of 160."
claim_type: measurement
status: candidate
kind: cosmic-ray-multi-pixel-track-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
batch_count: 144
viewer: figure
images:
  cutout: null
  cutouts:
  - src: findings/assets/roman-1007-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "Apparent net (real minus inverted) 2-6 px cluster rates by morphology class (TRACK blue, PAIR orange, COMPACT green) per cell (A p00 F062 66 s, B p00 F146 60 s, C p16 F062 66 s, D p16 F146 60 s). Error bars Poisson. In this crowded Galactic-strip field TRACK/PAIR apparent rates are upper bounds on cosmic-ray rates under the frozen rule; COMPACT is the star-core control. Cells/filters never pooled."
  - src: findings/assets/roman-1007-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "Clean cluster size (left) and elongation (right, 3-6 px) net-count distributions by cell."
  - src: findings/assets/roman-1007-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "TRACK orientation histograms (detector position angle, 30-degree bins), real vs inverted, per cell."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/roman-1007-cosmic-ray-multi-pixel-track-census/fig_rates.png
  figure_caption: "Apparent net (real minus inverted) 2-6 px cluster rates by morphology class per cell. TRACK is the elongated straight-track class; PAIR is 2 px; COMPACT is the round 3-6 px star/galaxy-core control population. TRACK/PAIR apparent rates are upper bounds on cosmic-ray rates in this crowded field."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1007 frozen subsample cells A-D (sorted pointings 0 and 16, F062 66.41188 s and F146 60.08694 s, odd detectors, repeats 1-4; morphology complement to the 1007 single-pixel sharp-pixel census on the same subsample)
- Multi-pixel track/cluster morphology census sharing the frozen deep-fields detector (programs 1049/1062/1084) and the bulge/ecliptic track siblings, with no frames or rates pooled from them
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007 (L2 calibrated detector images; L4 catalogues for the pilot star control only); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet pilot star control only)
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: "sh findings/code/roman-1007-cosmic-ray-multi-pixel-track-census/run_all.sh"
  files:
  - path: findings/code/roman-1007-cosmic-ray-multi-pixel-track-census/run_all.sh
    label: "Gated pipeline in order (inventory, pilot/planted, census, analysis, figures, entry)"
  - path: findings/code/roman-1007-cosmic-ray-multi-pixel-track-census/gated_run.py
    label: "Load-gated launcher (wait while 1-minute load >= 40, never start at >= 48, one worker)"
  - path: findings/code/roman-1007-cosmic-ray-multi-pixel-track-census/fetchlib.py
    label: "Per-detector-exposure load gate and L2/L4 fetch (ASDF range reads, fallback parsed and deleted)"
  - path: findings/code/roman-1007-cosmic-ray-multi-pixel-track-census/trackdetect.py
    label: "Frozen multi-pixel track/cluster detector (sig>=8 candidates, peak>=12, second-moment morphology, inverted control)"
  - path: findings/code/roman-1007-cosmic-ray-multi-pixel-track-census/01_inventory.py
    label: "Frozen 4-cell sample verification against the bucket key index (144 detector-exposures)"
  - path: findings/code/roman-1007-cosmic-ray-multi-pixel-track-census/02_pilot_planted.py
    label: "Pilot timing, two-arm planted track/pair/PSF recovery and bright-star control, one pilot per filter"
  - path: findings/code/roman-1007-cosmic-ray-multi-pixel-track-census/03_census.py
    label: "Census over 144 frozen detector-exposures (resumable npz chunks, gated per fetch, exposure-time assert)"
  - path: findings/code/roman-1007-cosmic-ray-multi-pixel-track-census/04_analyze.py
    label: "Static unions per cell-detector, clean rates per cell by class (cells and filters never pooled), distributions, DQ recovery"
  - path: findings/code/roman-1007-cosmic-ray-multi-pixel-track-census/05_figures.py
    label: "Per-cell rates, size/elongation and orientation figures (nothing pooled across cells)"
  - path: findings/code/roman-1007-cosmic-ray-multi-pixel-track-census/06_make_entry.py
    label: "This entry and the tables bundle, numbers read from the measured tables"
  - path: findings/code/roman-1007-cosmic-ray-multi-pixel-track-census/RULES.md
    label: "Frozen rules dated 2026-12-14 (detector, frozen subsample, never-pooled cells, controls, limits)"
  - path: findings/assets/roman-1007-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "Apparent net multi-pixel cluster rates by class per cell (TRACK/PAIR upper bounds on cosmic-ray rates in this crowded field; COMPACT control)"
  - path: findings/assets/roman-1007-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "Clean cluster size and elongation net-count distributions by cell"
  - path: findings/assets/roman-1007-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "TRACK orientation histograms (detector position angle, 30-degree bins), real vs inverted, per cell"
  - path: findings/assets/roman-1007-cosmic-ray-multi-pixel-track-census/tables_bundle.txt
    label: "Headline and per-detector rates, per-exposure counts, per-detector-exposure areas, size/elongation/orientation distributions, DQ, tallies, static unions, planted and inventory tables"
summary_rows:
- label: "cell A pointing 0 F062 TRACK apparent net upper bound"
  value: "net 385 (391 real, 6 inverted)"
  dim: "0.009805+-0.000507 per 10^6 pixel-s"
- label: "cell B pointing 0 F146 TRACK apparent net upper bound"
  value: "net 230 (243 real, 13 inverted)"
  dim: "0.006571+-0.000456 per 10^6 pixel-s"
- label: "cell C pointing 16 F062 TRACK apparent net upper bound"
  value: "net 428 (431 real, 3 inverted)"
  dim: "0.010909+-0.000531 per 10^6 pixel-s"
- label: "cell D pointing 16 F146 TRACK apparent net upper bound"
  value: "net 230 (236 real, 6 inverted)"
  dim: "0.006575+-0.000444 per 10^6 pixel-s"
- label: "Cell A COMPACT control (3-6 px round)"
  value: "net 598 (602 real, 4 inverted)"
  dim: "0.015230+-0.000627 per 10^6 pixel-s"
- label: "Planted straight tracks (sig>=20, SCI-add arm, two pilots)"
  value: "TRACK 958 of 960"
  dim: "PSF arm not-TRACK 150 of 160"
---

## What was measured

This is a detector-pixel morphology census, not a sky-source claim, and it is the morphology complement of the single-pixel sharp-seed census on this same frozen program-1007 subsample (roman-1007-cosmic-ray-sharp-pixel-rate), whose PR923 detector keeps only sharp single pixels (every kept cluster 1 px; planted equal-brightness pairs/triples recover 0/40 by construction there). Here the multi-pixel detector of the deep-field track census is applied to program 1007 only: candidate pixels are sigB>=8 (excB/ERR against the 128 px block median), 8-connected, headline pool 2-6 px with peak sigB>=12, classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise, the star/galaxy-core control population). Orientation (detector position angle) is recorded per cluster. The inverted-image control (sign-flipped sigB from the same maps) is subtracted per cell. Static HOT/WARM, static-DNU (>=3 of 4 repeats) and sign-specific candidate-persistence (>=3 of 4 repeats) exclusions per (cell,detector), plus a saturation (DQ bit 2) veto, remove detector-fixed and saturated-core clusters; searched area is per-sign. Rates are per 10^6 pixel-seconds, errors Poisson from both arms. No single-pixel-census rate and no other-field rate is pooled into any headline here.

Sample (frozen before counting, attached RULES.md): the muse_1007cosmic frozen subsample verbatim — sorted pointings 0 (RA 294.061, Dec 46.415) and 16 (RA 294.777, Dec 46.404) of 17, filters F062 (66.41188 s) and F146 (60.08694 s), odd detectors wfi01,03,05,07,09,11,13,15,17, repeats _0001.._0004: cells A (p00 F062), B (p00 F146), C (p16 F062), D (p16 F146), 144 detector-exposures, 36 (pointing,filter,detector) units. Cells/filters/exposure times are never pooled: every headline rate, distribution and figure panel is per cell.

## Crowded-field contamination, stated plainly

Program 1007 is a Galactic strip field. In the single-pixel census on this subsample, catalogue rows had a kept sharp cluster within 2 px at 0.49-1.25% against 0.003-0.009% for shifted controls (measured there, quoted here), so star-core association is real but small for sharp singles; for 2-6 px morphology, star cores are exactly the COMPACT/TRACK-sized objects. Contamination is positive-only: the inverted control cannot subtract star light, and detector-coordinate persistence over 4 subpixel repeats only catches cores repeating at the same detector pixel. Accordingly, under a rule frozen before counting, every TRACK and PAIR apparent net rate below is quoted as an upper bound on the cosmic-ray track/pair rate, and COMPACT (round 3-6 px, the expected star-core class) is reported beside TRACK in every headline table as the contamination control. No cluster-by-cluster star veto was applied and no post-hoc cut was taken.

## Headline TRACK rates (apparent; upper bounds on cosmic-ray track rate)

cell A (pointing 0, program 1007 F062) TRACK: 391 real, 6 inverted, net 385, 0.009805+-0.000507 per 10^6 pixel-s (saturation-vetoed real 56 / inverted 3)
cell B (pointing 0, program 1007 F146) TRACK: 243 real, 13 inverted, net 230, 0.006571+-0.000456 per 10^6 pixel-s (saturation-vetoed real 53 / inverted 1)
cell C (pointing 16, program 1007 F062) TRACK: 431 real, 3 inverted, net 428, 0.010909+-0.000531 per 10^6 pixel-s (saturation-vetoed real 47 / inverted 3)
cell D (pointing 16, program 1007 F146) TRACK: 236 real, 6 inverted, net 230, 0.006575+-0.000444 per 10^6 pixel-s (saturation-vetoed real 55 / inverted 0)

## PAIR rates (apparent; upper bounds on cosmic-ray pair rate)

cell A (pointing 0, program 1007 F062) PAIR: 2822 real, 23 inverted, net 2799, 0.071284+-0.001358 per 10^6 pixel-s (saturation-vetoed real 34 / inverted 13)
cell B (pointing 0, program 1007 F146) PAIR: 1901 real, 23 inverted, net 1878, 0.053614+-0.001252 per 10^6 pixel-s (saturation-vetoed real 37 / inverted 4)
cell C (pointing 16, program 1007 F062) PAIR: 3114 real, 25 inverted, net 3089, 0.078733+-0.001428 per 10^6 pixel-s (saturation-vetoed real 38 / inverted 12)
cell D (pointing 16, program 1007 F146) PAIR: 2092 real, 23 inverted, net 2069, 0.059130+-0.001314 per 10^6 pixel-s (saturation-vetoed real 29 / inverted 4)

## COMPACT control rates (star-core contamination gauge)

cell A (pointing 0, program 1007 F062) COMPACT: 602 real, 4 inverted, net 598, 0.015230+-0.000627 per 10^6 pixel-s (saturation-vetoed real 331 / inverted 0)
cell B (pointing 0, program 1007 F146) COMPACT: 421 real, 1 inverted, net 420, 0.011988+-0.000586 per 10^6 pixel-s (saturation-vetoed real 311 / inverted 0)
cell C (pointing 16, program 1007 F062) COMPACT: 631 real, 3 inverted, net 628, 0.016006+-0.000642 per 10^6 pixel-s (saturation-vetoed real 318 / inverted 0)
cell D (pointing 16, program 1007 F146) COMPACT: 479 real, 1 inverted, net 478, 0.013658+-0.000626 per 10^6 pixel-s (saturation-vetoed real 292 / inverted 0)

Any cell/class with net at or below zero is an upper bound a fortiori, not a detection. Per-detector rates (per cell and detector, never pooled), per-exposure clean counts, per-detector-exposure searched areas, raw rates, size/elongation/orientation distributions, DQ fractions, SINGLE/EXTENDED/low-peak tallies and saturation-vetoed counts are in the attached tables bundle and figures.

## Controls: planted recovery, PSF arm, star pilot, inverted

Planted on two pilot frames, one per filter (P1 cell A wfi01 F062, P2 cell D wfi01 F146; census members whose unplanted counts enter once via the census, planted copies excluded from rates), in two frozen arms — SCI-add (sig x ERR added at quiet positions; found count is the denominator) and bg-adjusted (pixels set to block median + sig x ERR at plain positions, detector logic only, labelled). Shapes: single, pairs, straight lines length 3/4/6 (horizontal/vertical/diagonal), L-triple, and a Moffat PSF arm (FWHM 1.7 px), at per-pixel sig 12/20/40 (PSF 20/40). Aggregates at sig>=20, pooled over the two pilots:

add straight lines sig>=20: {'TRACK': 958, 'MISS': 2} of 960
add pairs sig>=20: {'PAIR': 320} of 320
add PSF sig>=20: {'MISS': 65, 'COMPACT': 63, 'PAIR': 22, 'TRACK': 10} of 160
add L3 sig>=20: {'COMPACT': 133, 'TRACK': 27} of 160
add single sig>=20: {'MISS': 160} of 160
bgadj straight lines sig>=20: {'TRACK': 944, 'MISS': 16} of 960
bgadj pairs sig>=20: {'PAIR': 315, 'MISS': 4, 'COMPACT': 1} of 320
bgadj PSF sig>=20: {'PAIR': 8, 'MISS': 121, 'COMPACT': 30, 'TRACK': 1} of 160
bgadj L3 sig>=20: {'COMPACT': 143, 'TRACK': 12, 'MISS': 5} of 160
bgadj single sig>=20: {'MISS': 157, 'COMPACT': 2, 'TRACK': 1} of 160

Per-cell detail is in planted_summary.txt in the bundle. Expected: lines recover as TRACK, pairs as PAIR, PSF cores are NOT TRACK; the L-triple class is reported as measured. On the unplanted pilot frames, bright L4 catalogue stars (psf_flux>2e4 nJy) matched to headline-pool clusters within 2 px give the matched class mix and TRACK fraction among 3-6 px matches (planted_summary.txt); this bounds star-core leakage into TRACK and is why TRACK rates carry the upper-bound framing above. The inverted control is subtracted in every rate. A census-wide catalogue-row association fraction was not measured (pilot control only; stated as not checked).

## Limitations and what was not checked

- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving 2-6 px slope clusters at sig>=8/peak>=12 in program 1007 frozen subsample cells only. Rates must not be pooled across filters/exposure times or extrapolated to other pointings, filters or detectors.
- Subsample only: 2 of 17 pointings, 2 of 8 filters (F062/F146), 9 of 18 detectors. No full-program or full-release 1007 rate is measured, and the two exposure times (66.41 s, 60.09 s) are never pooled.
- Crowding: apparent TRACK/PAIR rates are upper bounds on cosmic-ray rates (frozen rule). Sky-fixed cores seen at different detector pixels between subpixel repeats or pointings escape the detector-coordinate exclusions and are bounded only by COMPACT, the inverted control, the saturation veto, the PSF arm and the pilot star control.
- Two-pixel PAIR elongation is undefined; pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes.
- Latent-image test: not applicable (no sky source claimed; events are detector clusters, static exclusion applied at pixel level). Known-object position checks likewise not applicable to a detector census; novelty was checked against the Skydex index at staging. The live validator at publish time is a coordinator step.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector (identical to the deep-fields sibling). 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the two-arm planted/star pilot (one pilot per filter), 03_census.py the gated resumable census with the exposure-time assert, 04_analyze.py the unions and per-cell rates, 05_figures.py the three figures and this file's generator is 06_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, static-union, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
