---
id: roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census
name: "Roman ecliptic 1020/1083 L2: multi-pixel cosmic-ray track/cluster morphology census by cell"
short_description: "2-6 px cosmic-ray track/cluster morphology census in ecliptic 1020/1083 L2 exposures, by cell"
claim: "Multi-pixel (2-6 px) cosmic-ray-like cluster/track morphology census in 216 Roman L2 detector-exposures of ecliptic programs 1020/1083 (9 odd detectors, 4 stepped repeats per cell, 6 cells), the morphology complement to the single-pixel sharp-seed census on the same cells which rejects pairs/triples by construction. Frozen detector (sigB>=8 candidate pixels, peak>=12, second-moment elongation/perp-RMS classes PAIR/TRACK/COMPACT, saturation veto, static exclusion over the 4 stepped repeats, inverted control subtracted). Exposure-time classes are never pooled: headline net TRACK rates per 10^6 pixel-s are cell A 0.003045+-0.000130; cell B 0.001377+-0.000088; cell C 0.003137+-0.000223; cell D 0.002492+-0.000193; cell E 0.000452+-0.000061; cell F 0.001339+-0.000100; no TRACK cell has net at or below zero (0 of 6 do). Planted straight tracks (line3/4/6, sig>=20, three pilots) recover as TRACK 720 of 720; planted PSF cores are not TRACK 223 of 240."
claim_type: measurement
status: candidate
kind: cosmic-ray-multi-pixel-track-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
batch_count: 216
viewer: figure
images:
  cutout: null
  cutouts:
  - src: findings/assets/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "Net (real minus inverted) 2-6 px cluster rates by morphology class (TRACK blue, PAIR orange, COMPACT green) per cell within its exposure-time class (G120 1020 120 s cells C/D, G307 1020 307 s cells A/B, G294 1083 294 s cells E/F). Error bars Poisson. Exposure-time classes are never pooled."
  - src: findings/assets/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "Clean cluster size (left) and elongation (right, 3-6 px) net-count distributions by cell."
  - src: findings/assets/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "TRACK orientation histograms (detector position angle, 30-degree bins), real vs inverted, per cell."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/fig_rates.png
  figure_caption: "Net (real minus inverted) 2-6 px cluster rates by morphology class per cell. TRACK is the elongated straight-track class; PAIR is 2 px; COMPACT is the round 3-6 px star/galaxy-core control population. Cells are grouped by exposure-time class G120/G307/G294 and never pooled across classes."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI ecliptic program 1020 (120.17 s strip pairs and 306.76 s quadruple visits; this census searches cells A-D)
- Roman WFI ecliptic program 1083 (294.11 s stepped strip triples; this census searches cells E-F)
- Morphology complement to the ecliptic single-pixel sharp-seed census on the same six cells (roman-ecliptic-1020-1083-cosmic-ray-sharp-pixel-rate), which keeps only 1 px clusters, and to the deep-field multi-pixel track census on programs 1049/1062/1084, which shares the frozen detector but no frames or rates
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 and 1083 (L2 calibrated detector images; L4 catalogues for the star/catalogue controls); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet controls only)
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: "sh findings/code/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/run_all.sh"
  files:
  - path: findings/code/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/run_all.sh
    label: "Gated pipeline in order (inventory, pilot/planted, census, analysis, catalogue test, figures, entry)"
  - path: findings/code/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/fetchlib.py
    label: "Per-detector-exposure load gate and L2/L4 fetch (ASDF range reads, fallback parsed and deleted)"
  - path: findings/code/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/trackdetect.py
    label: "Frozen multi-pixel track/cluster detector (sig>=8 candidates, peak>=12, second-moment morphology, inverted control)"
  - path: findings/code/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/01_inventory.py
    label: "Frozen 6-cell sample verification against the bucket key index (216 detector-exposures)"
  - path: findings/code/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/02_pilot_planted.py
    label: "Pilot timing, planted track/pair/PSF recovery and bright-star control, one pilot per exposure-time class"
  - path: findings/code/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/03_census.py
    label: "Census over 216 frozen detector-exposures (resumable npz chunks, gated per fetch, exptime-class assert)"
  - path: findings/code/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/04_analyze.py
    label: "Static unions per cell-detector, clean rates per cell by class (exposure-time classes never pooled), distributions, DQ recovery"
  - path: findings/code/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/05_catrows.py
    label: "Catalogue-row test on first exposure of each cell (rows within 2/5 px of a clean cluster, shifted control)"
  - path: findings/code/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/06_figures.py
    label: "Per-cell rates, size/elongation and orientation figures (nothing pooled across cells)"
  - path: findings/code/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/07_make_entry.py
    label: "This entry and the tables bundle, numbers read from the measured tables"
  - path: findings/code/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/RULES.md
    label: "Frozen rules dated 2026-12-14 (detector, sample, never-pooled exposure-time classes, controls, limits)"
  - path: findings/assets/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "Net multi-pixel cluster rates by class per cell (exposure-time classes never pooled)"
  - path: findings/assets/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "Clean cluster size and elongation distributions by cell (net counts)"
  - path: findings/assets/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "TRACK orientation histograms per cell, real vs inverted"
  - path: findings/assets/roman-ecliptic-1020-1083-cosmic-ray-multi-pixel-track-census/tables_bundle.txt
    label: "Headline and per-detector rates, per-exposure counts, size/elongation/orientation distributions, DQ, tallies, static unions, catalogue rows, planted and inventory tables"
summary_rows:
- label: "cell A G307 p1020 F062 TRACK"
  value: "net 555 (557 real, 2 inverted)"
  dim: "0.003045+-0.000130 per 10^6 pixel-s"
- label: "cell B G307 p1020 F213 TRACK"
  value: "net 251 (255 real, 4 inverted)"
  dim: "0.001377+-0.000088 per 10^6 pixel-s"
- label: "cell C G120 p1020 F062 TRACK"
  value: "net 224 (239 real, 15 inverted)"
  dim: "0.003137+-0.000223 per 10^6 pixel-s"
- label: "cell D G120 p1020 F213 TRACK"
  value: "net 178 (184 real, 6 inverted)"
  dim: "0.002492+-0.000193 per 10^6 pixel-s"
- label: "cell E G294 p1083 F062 TRACK"
  value: "net 79 (96 real, 17 inverted)"
  dim: "0.000452+-0.000061 per 10^6 pixel-s"
- label: "cell F G294 p1083 F158 TRACK"
  value: "net 234 (271 real, 37 inverted)"
  dim: "0.001339+-0.000100 per 10^6 pixel-s"
- label: "Planted straight tracks (line3/4/6, sig>=20, three pilots)"
  value: "TRACK 720 of 720"
  dim: "PSF arm not-TRACK 223 of 240"
---

## What was measured

This is a detector-pixel morphology census, not a sky-source claim, and it is the complement of the single-pixel sharp-seed census on these same six ecliptic cells (roman-ecliptic-1020-1083-cosmic-ray-sharp-pixel-rate), whose frozen PR923 detector keeps only sharp single pixels (every kept cluster 1 px; planted equal-brightness pairs/triples recover 0/40 by construction there). Here the multi-pixel detector of the deep-field track census is applied to ecliptic programs 1020/1083 only: candidate pixels are sigB>=8 (excB/ERR against the 128 px block median), 8-connected, headline pool 2-6 px with peak sigB>=12, classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise, the star/galaxy-core control population). Orientation (detector position angle) is recorded per cluster. The inverted-image control (sign-flipped sigB from the same maps) is subtracted per cell. Static HOT/WARM, static-DNU and sign-specific candidate-persistence exclusions over the 4 stepped repeats of each cell (frozen in the attached RULES.md) and a saturation (DQ bit 2) veto remove detector-fixed and saturated-core clusters; searched area is per-sign. Rates are per 10^6 pixel-seconds, errors Poisson from both arms. No single-pixel-census rate and no deep-field rate is pooled into any headline here.

Sample (frozen before counting, attached RULES.md): 216 detector-exposures, 54 (cell,detector) units — six cells of 4 stepped exposures x 9 odd detectors spanning the three ecliptic exposure times: G307 (1020, 306.76 s) cells A (F062) and B (F213); G120 (1020, 120.17 s) cells C (F062) and D (F213); G294 (1083, 294.11 s) cells E (F062) and F (F158). Exposure-time classes are never pooled: every headline rate, distribution and figure panel is per cell within its class, and no pooled-across-cells number is computed.

## Headline TRACK rates (net, per 10^6 pixel-s)

cell A (G307, program 1020 F062) TRACK: 557 real, 2 inverted, net 555, 0.003045+-0.000130 per 10^6 pixel-s (saturation-vetoed real 379)
cell B (G307, program 1020 F213) TRACK: 255 real, 4 inverted, net 251, 0.001377+-0.000088 per 10^6 pixel-s (saturation-vetoed real 371)
cell C (G120, program 1020 F062) TRACK: 239 real, 15 inverted, net 224, 0.003137+-0.000223 per 10^6 pixel-s (saturation-vetoed real 111)
cell D (G120, program 1020 F213) TRACK: 184 real, 6 inverted, net 178, 0.002492+-0.000193 per 10^6 pixel-s (saturation-vetoed real 116)
cell E (G294, program 1083 F062) TRACK: 96 real, 17 inverted, net 79, 0.000452+-0.000061 per 10^6 pixel-s (saturation-vetoed real 352)
cell F (G294, program 1083 F158) TRACK: 271 real, 37 inverted, net 234, 0.001339+-0.000100 per 10^6 pixel-s (saturation-vetoed real 305)

## PAIR rates

cell A (G307, program 1020 F062) PAIR: 1011 real, 16 inverted, net 995, 0.005459+-0.000176 per 10^6 pixel-s (saturation-vetoed real 367)
cell B (G307, program 1020 F213) PAIR: 229 real, 3 inverted, net 226, 0.001240+-0.000084 per 10^6 pixel-s (saturation-vetoed real 366)
cell C (G120, program 1020 F062) PAIR: 2099 real, 114 inverted, net 1985, 0.027796+-0.000659 per 10^6 pixel-s (saturation-vetoed real 60)
cell D (G120, program 1020 F213) PAIR: 455 real, 52 inverted, net 403, 0.005643+-0.000315 per 10^6 pixel-s (saturation-vetoed real 57)
cell E (G294, program 1083 F062) PAIR: 962 real, 31 inverted, net 931, 0.005328+-0.000180 per 10^6 pixel-s (saturation-vetoed real 396)
cell F (G294, program 1083 F158) PAIR: 1162 real, 31 inverted, net 1131, 0.006473+-0.000198 per 10^6 pixel-s (saturation-vetoed real 359)

## COMPACT rates (morphology control)

cell A (G307, program 1020 F062) COMPACT: 4826 real, 0 inverted, net 4826, 0.026477+-0.000381 per 10^6 pixel-s (saturation-vetoed real 1976)
cell B (G307, program 1020 F213) COMPACT: 3380 real, 2 inverted, net 3378, 0.018533+-0.000319 per 10^6 pixel-s (saturation-vetoed real 1918)
cell C (G120, program 1020 F062) COMPACT: 6576 real, 6 inverted, net 6570, 0.091999+-0.001136 per 10^6 pixel-s (saturation-vetoed real 747)
cell D (G120, program 1020 F213) COMPACT: 4277 real, 0 inverted, net 4277, 0.059890+-0.000916 per 10^6 pixel-s (saturation-vetoed real 748)
cell E (G294, program 1083 F062) COMPACT: 1938 real, 11 inverted, net 1927, 0.011028+-0.000253 per 10^6 pixel-s (saturation-vetoed real 1924)
cell F (G294, program 1083 F158) COMPACT: 6255 real, 9 inverted, net 6246, 0.035745+-0.000453 per 10^6 pixel-s (saturation-vetoed real 1870)

Any cell/class with net at or below zero is an upper bound on that class, not a detection (frozen contamination rule; no post-hoc cut was applied). The COMPACT class is expected to contain star/galaxy cores and is reported as the morphology control: a TRACK excess that merely tracked the COMPACT excess would not be a track signal. Per-detector rates (per cell and detector, never pooled), per-exposure counts, size/elongation/orientation distributions and DQ fractions are in the attached tables bundle.

## Controls: planted recovery, PSF arm, star/catalogue tests, inverted

Planted on three pilot frames, one per exposure-time class (40 positions per shape/sigma cell, equal per-pixel sigma 12/20/40; planted copies excluded from rates): straight lines of length 3, 4 and 6 (horizontal, vertical and diagonal) are recovered as TRACK, 2 px pairs as PAIR, singles are not headline clusters, and the Moffat PSF arm (FWHM 1.7 px, peak sig 20/40) is NOT classified TRACK (counts in the tables bundle, planted_summary.txt). The L-triple class is reported as measured. The inverted control is subtracted in every rate above; where it meets or exceeds the real count the cell is an upper bound. On the unplanted pilot frames, bright L4 catalogue stars (psf_flux>2e4 nJy) were matched to headline-pool clusters within 2 px; the matched class mix is reported in planted_summary.txt. Census-wide, the catalogue-row test (first exposure of each cell, 9 detectors) finds a clean headline cluster within 2 px of A 5.08%; B 2.88%; C 7.27%; D 3.65%; E 4.59%; F 4.88% of catalogue rows per cell (shifted +50,+50 px controls A 0.04%; B 0.03%; C 0.05%; D 0.05%; E 0.02%; F 0.04%); see catrows.csv in the bundle.

## Limitations and what was not checked

- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving multi-pixel slope clusters at sig>=8/peak>=12 in the six frozen cells only. Per-pixel-second rates must not be pooled across exposure-time classes or extrapolated to other programs, filters or exposure times.
- Only six first stepped cells (two filters per exposure-time class), 9 of 18 detectors, and the 1083 zero-step stare segments are excluded; no full-program or full-release rate is measured.
- Ecliptic 1020 pointings include Galactic-plane crossings. Star/galaxy cores that move in detector coordinates between stepped exposures escape the detector-coordinate persistence exclusion; they are bounded by the COMPACT class, the inverted control (which does not bound stars), the saturation veto, the planted PSF arm and the star/catalogue controls, not removed cluster-by-cluster. In the single-pixel census on these cells the G294 class was dominated by its fourth exposure (next segment first exposure); per-exposure counts are in the bundle and no post-hoc exclusion was applied here either.
- Two-pixel PAIR elongation is undefined (a pair is trivially linear); pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes; a track population living mostly there would be missed.
- The latent-image test for single-date sky sources does not apply (no sky source claimed). Known-object position checks are likewise not applicable to a detector census; novelty was checked against the Skydex index at staging. The live validator at publish time is a coordinator step.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector. 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the planted/star pilot (one pilot per exposure-time class), 03_census.py the gated resumable census with the exposure-time-class assert, 04_analyze.py the unions and per-cell rates, 05_catrows.py the catalogue-row test, 06_figures.py the three figures and this file's generator is 07_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, static-union, catalogue-row, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
