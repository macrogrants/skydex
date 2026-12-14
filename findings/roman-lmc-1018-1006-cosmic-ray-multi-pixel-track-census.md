---
id: roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census
name: "Roman LMC 1018/1006 L2: cosmic-ray multi-pixel track morphology census"
short_description: "2-6 px cosmic-ray track morphology census in crowded LMC 1018/1006 L2 frames"
claim: "Multi-pixel (2-6 px) cosmic-ray-like track morphology census in 216 Roman L2 detector-exposures in the crowded LMC programs 1018 (two F146 epochs) and 1006 (four filters). Frozen deep-fields detector (sigB>=8 candidate pixels, peak>=12, second-moment elongation/perp-RMS; PAIR/TRACK/COMPACT) with inverted control, saturation veto, exact and dilated repeat-persistence exclusions, and a pilot catalogue-star control. Of 6 headline TRACK cells, 6 have net counts positive under both exclusion variants; the other 0 are quoted as contamination-dominated upper bounds, because the inverted control does not bound star cores in this crowded field. Planted straight tracks are recovered as TRACK and planted PSF cores are not."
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
  - src: findings/assets/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "Net multi-pixel cluster rates by class per LMC group (bars exact exclusion, black ticks dilated sensitivity). TRACK blue, PAIR orange, COMPACT green (star-core control)."
  - src: findings/assets/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "Clean cluster size and elongation distributions, net counts per group (exact exclusion)."
  - src: findings/assets/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "TRACK orientation histograms (detector position angle, 30-degree bins), real vs inverted, per group."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/fig_rates.png
  figure_caption: "Net (real minus inverted) 2-6 px cluster rates by morphology class in the crowded LMC. A cell is a positive rate only if positive under both the exact and dilated repeat exclusions; otherwise it is an upper bound."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018 LMC multi-pixel track census
- Roman WFI program 1006 LMC multi-pixel track census
summary_rows:
- label: "A_1018epA_f146 TRACK exact"
  value: "net 475961 (480143 real, 4182 inverted); dilated net 351674"
  dim: "7.06961+-0.01031 per 10^6 pixel-s; positive-both-variants"
- label: "B_1018epB_f146 TRACK exact"
  value: "net 557350 (562454 real, 5104 inverted); dilated net 457030"
  dim: "8.09270+-0.01092 per 10^6 pixel-s; positive-both-variants"
- label: "C_1006_f062 TRACK exact"
  value: "net 164 (192 real, 28 inverted); dilated net 105"
  dim: "0.00951+-0.00083 per 10^6 pixel-s; positive-both-variants"
- label: "C_1006_f106 TRACK exact"
  value: "net 212 (260 real, 48 inverted); dilated net 131"
  dim: "0.01237+-0.00098 per 10^6 pixel-s; positive-both-variants"
- label: "C_1006_f146 TRACK exact"
  value: "net 25916 (27477 real, 1561 inverted); dilated net 19534"
  dim: "1.64178+-0.01066 per 10^6 pixel-s; positive-both-variants"
- label: "C_1006_f213 TRACK exact"
  value: "net 141 (145 real, 4 inverted); dilated net 28"
  dim: "0.00805+-0.00069 per 10^6 pixel-s; positive-both-variants"
- label: "Planted straight tracks (line3/4/6, sig>=20, both pilots)"
  value: "TRACK 341 of 400"
  dim: "PSF arm not-TRACK 80 of 80; see entry text"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006 (L2 calibrated detector images; L4 catalogues for the pilot star control); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006 (L2 _cal.asdf SCI/ERR/DQ; L4 _cat.parquet pilot star control only)
  release: First public commissioning release (bucket listing of 2026-12-09)
batch_count: 216
reproduce:
  command: "See attached code bundle and run_all.sh. The census gates each fetch on 1-minute load below 40 and resumes from per-detector-exposure npz chunks; L2 arrays are fetched by ASDF range reads so no calibrated file is retained."
  files:
  - path: findings/code/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/run_all.sh
    label: "attached file run_all.sh"
  - path: findings/code/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/gated_run.py
    label: "attached file gated_run.py"
  - path: findings/code/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/fetchlib.py
    label: "attached file fetchlib.py"
  - path: findings/code/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/trackdetect.py
    label: "attached file trackdetect.py"
  - path: findings/code/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/01_inventory.py
    label: "attached file 01_inventory.py"
  - path: findings/code/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/02_pilot_planted.py
    label: "attached file 02_pilot_planted.py"
  - path: findings/code/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/03_census.py
    label: "attached file 03_census.py"
  - path: findings/code/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/04_analyze.py
    label: "attached file 04_analyze.py"
  - path: findings/code/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/05_figures.py
    label: "attached file 05_figures.py"
  - path: findings/code/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/06_make_entry.py
    label: "attached file 06_make_entry.py"
  - path: findings/code/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/RULES.md
    label: "attached file RULES.md"
  - path: findings/assets/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/fig_rates.png
    label: "attached file fig_rates.png"
  - path: findings/assets/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/fig_morph.png
    label: "attached file fig_morph.png"
  - path: findings/assets/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/fig_orientation.png
    label: "attached file fig_orientation.png"
  - path: findings/assets/roman-lmc-1018-1006-cosmic-ray-multi-pixel-track-census/tables_bundle.txt
    label: "attached file tables_bundle.txt"
---

## What was measured

This is a detector-pixel morphology census, not a sky-source claim, and it is the LMC member of the multi-pixel track family whose sparse-field version is muse_deepcosmictracks (1049/1062/1084). It is the morphology complement to PR923 (`roman-commissioning-cosmic-ray-sharp-pixel-rate`) and to the LMC single-pixel census on these same 216 frames (muse_lmccosmic), whose sharp-seed detector keeps only 1 px clusters and whose net there was contamination-dominated by faint star cores. Here the candidate pixels are connected multi-pixel clusters: sigB>=8 pixels (excB/ERR against the 128 px block median, same maps as PR923), 8-connected, headline pool 2-6 px with peak sigB>=12, classified by second-moment elongation/perpendicular RMS into PAIR (2 px), TRACK (3-6 px, elongation>=1.8, perp RMS<=0.65 px) and COMPACT (3-6 px otherwise). Orientation (detector position angle) is recorded per cluster. The inverted-image control (sign-flipped sigB from the same maps) is subtracted per cell. No single-pixel rate from any sibling census is pooled into any headline here.

Sample (frozen before counting, attached RULES.md): 216 detector-exposures, the same frames as muse_lmccosmic — stratum A: 1018 epoch 2026-11-17 F146 (four consecutive repeats); stratum B: 1018 epoch 2026-11-29 F146 (four repeats); stratum C: 1006 mosaic step 1 on 2026-11-09 in F062/F106/F146/F213 (the four filters are the repeats, same pointing to <0.3 px); each x18 detectors. Headline groups are per stratum/filter and are never pooled across strata, filters or epochs.

## Star-core contamination controls (crowded field; read before the rates)

The LMC is crowded, and this is stated plainly because it decides what the numbers mean. Star and galaxy cores are positive sources present only in the real arm, so the inverted control bounds symmetric noise/DQ populations and does NOT bound star-core leakage. Five frozen controls bound that leakage instead, and none was tuned after seeing counts: (1) a saturation (DQ bit 2) veto removes saturated-star bleed cores; (2) per-stratum repeat-persistence exclusions in detector coordinates (HOT/WARM union, static-DNU in >=3 of 4 repeats, sign-specific candidate pixels in >=3 of 4), in two variants — EXACT (primary) and DILATED by Chebyshev 2 px, the latter covering the few-pixel pointing drift between repeats that muse_lmccosmic showed defeats exact-pixel rules for faint cores; (3) the COMPACT class is reported beside every TRACK cell as the round star-core control population; (4) the planted Moffat PSF arm must not classify TRACK; (5) a pilot catalogue-star control (bright L4 rows matched to headline clusters within 2 px on two pilot detector-exposures). CONTAMINATION RULE (frozen): a headline cell is a positive net rate only if its net is positive under BOTH variants; otherwise it is an upper bound / contamination-dominated cell, with both variant counts printed below. Per-detector rates, distributions, DQ fractions and tallies are in the attached tables bundle.

## Headline TRACK rates

A_1018epA_f146 TRACK EXACT: 480143 real, 4182 inverted, net 475961, 7.06961+-0.01031 per 10^6 pixel-s; DILATED net 351674 (354202/2528), 7.89219 per 10^6 pixel-s; verdict positive-both-variants
B_1018epB_f146 TRACK EXACT: 562454 real, 5104 inverted, net 557350, 8.09270+-0.01092 per 10^6 pixel-s; DILATED net 457030 (460548/3518), 9.12618 per 10^6 pixel-s; verdict positive-both-variants
C_1006_f062 TRACK EXACT: 192 real, 28 inverted, net 164, 0.00951+-0.00083 per 10^6 pixel-s; DILATED net 105 (130/25), 0.01263 per 10^6 pixel-s; verdict positive-both-variants
C_1006_f106 TRACK EXACT: 260 real, 48 inverted, net 212, 0.01237+-0.00098 per 10^6 pixel-s; DILATED net 131 (173/42), 0.01637 per 10^6 pixel-s; verdict positive-both-variants
C_1006_f146 TRACK EXACT: 27477 real, 1561 inverted, net 25916, 1.64178+-0.01066 per 10^6 pixel-s; DILATED net 19534 (21076/1542), 2.40816 per 10^6 pixel-s; verdict positive-both-variants
C_1006_f213 TRACK EXACT: 145 real, 4 inverted, net 141, 0.00805+-0.00069 per 10^6 pixel-s; DILATED net 28 (32/4), 0.00322 per 10^6 pixel-s; verdict positive-both-variants

## PAIR rates

A_1018epA_f146 PAIR EXACT: 1826012 real, 2329 inverted, net 1823683, 27.06103+-0.02006 per 10^6 pixel-s; DILATED net 1507760 (1509374/1614), 33.75797 per 10^6 pixel-s; verdict positive-both-variants
B_1018epB_f146 PAIR EXACT: 1872144 real, 2828 inverted, net 1869316, 27.11860+-0.01986 per 10^6 pixel-s; DILATED net 1633149 (1635324/2175), 32.54632 per 10^6 pixel-s; verdict positive-both-variants
C_1006_f062 PAIR EXACT: 6442 real, 26 inverted, net 6416, 0.36531+-0.00458 per 10^6 pixel-s; DILATED net 4707 (4729/22), 0.50505 per 10^6 pixel-s; verdict positive-both-variants
C_1006_f106 PAIR EXACT: 3247 real, 43 inverted, net 3204, 0.18263+-0.00326 per 10^6 pixel-s; DILATED net 2391 (2427/36), 0.25796 per 10^6 pixel-s; verdict positive-both-variants
C_1006_f146 PAIR EXACT: 149749 real, 645 inverted, net 149104, 9.38791+-0.02439 per 10^6 pixel-s; DILATED net 118095 (118731/636), 14.02280 per 10^6 pixel-s; verdict positive-both-variants
C_1006_f213 PAIR EXACT: 546 real, 9 inverted, net 537, 0.03062+-0.00134 per 10^6 pixel-s; DILATED net 140 (149/9), 0.01549 per 10^6 pixel-s; verdict positive-both-variants

## COMPACT rates (star-core control population)

A_1018epA_f146 COMPACT EXACT: 3191276 real, 2891 inverted, net 3188385, 47.30908+-0.02651 per 10^6 pixel-s; DILATED net 2515218 (2516936/1718), 56.30610 per 10^6 pixel-s; verdict positive-both-variants
B_1018epB_f146 COMPACT EXACT: 3357077 real, 3586 inverted, net 3353491, 48.64739+-0.02659 per 10^6 pixel-s; DILATED net 2822607 (2825004/2397), 56.24197 per 10^6 pixel-s; verdict positive-both-variants
C_1006_f062 COMPACT EXACT: 344 real, 13 inverted, net 331, 0.01892+-0.00107 per 10^6 pixel-s; DILATED net 232 (245/13), 0.02556 per 10^6 pixel-s; verdict positive-both-variants
C_1006_f106 COMPACT EXACT: 527 real, 21 inverted, net 506, 0.02893+-0.00133 per 10^6 pixel-s; DILATED net 352 (371/19), 0.03874 per 10^6 pixel-s; verdict positive-both-variants
C_1006_f146 COMPACT EXACT: 56319 real, 1031 inverted, net 55288, 3.48655+-0.01504 per 10^6 pixel-s; DILATED net 42230 (43236/1006), 5.06251 per 10^6 pixel-s; verdict positive-both-variants
C_1006_f213 COMPACT EXACT: 232 real, 2 inverted, net 230, 0.01310+-0.00087 per 10^6 pixel-s; DILATED net 70 (71/1), 0.00755 per 10^6 pixel-s; verdict positive-both-variants

## Controls: planted recovery, PSF arm, star pilot, inverted

Planted on the two pilot frames (1018 epoch A wfi01 F146; 1006 F146 wfi01; 40 positions per shape/sigma cell sought in quiet pixels, equal per-pixel sigma 12/20/40; pilot frames excluded from rates; if the quiet pool in this crowded field ran out, per-cell denominators are the planted counts, as frozen): straight lines of length 3, 4 and 6 (horizontal, vertical, diagonal) at sigma>=20 recover as TRACK 341 of 400 planted; 2 px pairs recover as PAIR and the Moffat PSF arm (FWHM 1.7 px, peak sig 20/40) is not-TRACK in 80 of 80 cases (per-shape/per-cell counts in the tables bundle, planted_summary.txt section). The inverted control is subtracted in every rate above. Pilot catalogue-star control (bright rows psf_flux>2e4 nJy, match within 2 px):

p1018A: quiet positions 869/1280; bright rows 21573, rows with headline match 3 (0.000), matched cluster classes {'TRACK': 2, 'COMPACT': 1}, TRACK among matched 3-6px 2/3
p1006: quiet positions 1280/1280; bright rows 18077, rows with headline match 2 (0.000), matched cluster classes {'TRACK': 2}, TRACK among matched 3-6px 2/2

The matched class mix and the TRACK fraction among matched 3-6 px clusters bound star-core -> TRACK leakage on those two frames; they do not remove census clusters.

## Limitations and what was not checked

- Crowding is the headline limitation, stated above: exact-pixel repeat exclusion is known (muse_lmccosmic, same frames) to leave most faint star cores because they drift >1 px between repeats; the dilated variant is therefore co-required for any positive cell, and cells failing it are upper bounds, not cosmic-ray rates. Even both-variant-positive cells can retain star-core contributions the pilot control only bounds on two frames. In the realized counts every TRACK cell is positive under both variants, yet the 1018 epoch A/B and 1006 F146 nets are millions to tens of thousands of clusters with COMPACT nets larger in every group, so those large nets are contamination-dominated upper bounds in practice and must not be read as clean cosmic-ray rates; only the 1006 F062/F106/F213 TRACK cells (hundreds of clusters) are at a scale where a track population could be separated, and even there the COMPACT control exceeds TRACK. The pilot bright-star control binds bright cores only: bright L4 rows (psf_flux>2e4 nJy) match the headline pool in only 3 of 21573 (1018A pilot) and 2 of 18077 (1006 pilot) cases because bright cores form EXTENDED >6 px clusters outside the pool, so it does not bound the faint cores that dominate the pool.
- Not hit charge or incident flux: the pipeline jump step removes most cosmic-ray charge before L2; this census counts surviving multi-pixel slope clusters at sig>=8/peak>=12 in the frozen configurations only (1018 F146 at 66.4 s; 1006 filters at 60.1-66.4 s). Per-second rates must not be pooled across configurations.
- Two-pixel PAIR elongation is undefined (a pair is trivially linear); pairs are reported by orientation only, never merged into TRACK.
- Clusters larger than 6 px (EXTENDED tally) and 2-6 px clusters peaking below sig 12 are tallied in the bundle but are not headline classes.
- Census-wide catalogue-row association was not measured (pilot-only, two detector-exposures); the L4 fraction test of PR923 was not repeated for the multi-pixel pool.
- The latent-image test for single-date sky sources does not apply (no sky source claimed). Known-object position checks are likewise not applicable to a detector census; novelty was checked against the Skydex index at staging.

## Attachments

run_all.sh lists every step in order. trackdetect.py is the frozen multi-pixel detector (copied from muse_deepcosmictracks). 01_inventory.py verifies the frozen sample against the bucket key index, 02_pilot_planted.py is the planted/star pilot, 03_census.py the gated resumable census, 04_analyze.py the unions and rates, 05_figures.py the three figures, and this file's generator is 06_make_entry.py. tables_bundle.txt concatenates the rate, distribution, DQ, tally, planted and inventory tables with ### headers; per-detector-exposure npz chunks are rebuilt by the census and are not attached.
