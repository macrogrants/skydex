import os, shutil
EID="roman-detector-colour-zeropoint-consistency-measurement"
D="skydex/muse_zpconsist/"+EID
os.makedirs(D,exist_ok=True)
for f in ["cell_offsets.png","secondary_offsets.png"]:
    shutil.copy("work/muse_zpconsist/figs/"+f, D+"/"+f)
shutil.copy("work/muse_zpconsist/tables.txt", D+"/tables.txt")
md = """---
id: roman-detector-colour-zeropoint-consistency-measurement
name: 'Roman commissioning images: per-detector colour zeropoint consistency in the deep fields, and its limits'
short_description: 'No detector zeropoint offset above 0.02 mag by same-star test; F062 locus medians vary by population'
claim: 'A frozen per-detector colour-consistency measurement was made in the Roman deep fields using only catalogue point sources already aggregated on disk (program 1049 COSMOS and 1062 EDFS from the pm Level-4 detection tables, program 1084 PFAC from the ucd p1084_p00 detection table). For every filter pair against F158 and every detector, the epoch-demeaned median colour of same-epoch, same-detector star pairs was compared with the field median colour in that epoch (180 measurable detector cells; minimum 50 star-epochs and 30 unique stars). At the frozen 0.02 mag flag threshold, 35 cells exceed the threshold, almost all of them F062-F158 cells, whose stellar-locus colour spread is wide (median absolute deviation about 0.74 mag) and whose split-half repeatability is poor (median split-half difference 0.11 mag in 1049 and 0.15 mag in 1062). The independent same-star test -- the median magnitude offset of stars observed on two or more detectors in the same filter and epoch -- finds no measurable per-detector single-filter offset above 0.02 mag in any field (0 of 160 measurable cells; largest 0.0199 mag), and it contradicts the large F062 colour-cell offsets cell by cell (for example 1049 detector 9: colour offset +0.23 mag, same-star offsets +0.009 mag in F062 and +0.007 mag in F158). The flagged colour cells are therefore inconsistent as field-locus medians, not as zeropoints: detector footprints cover different sky and magnitude mixes, and in F062-F158 that population difference moves the median colour at the 0.1 mag level. No per-detector zeropoint inconsistency above 0.02 mag is established in any filter tested. Kepler program 1087 is F146 only and has no linked master-star catalogue on disk, so it has no colour cell and its same-star zeropoint test is reported unmeasurable with counts. No candidate is claimed.'
claim_type: null-result
status: candidate
kind: zp-consistency-measurement
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-detector-colour-zeropoint-consistency-measurement/cell_offsets.png
    label: 'Per-detector colour-cell offsets (epoch-demeaned median colour minus field median, mag) for every filter pair against F158, with analytic median errors. Red dashed lines are the frozen 0.02 mag flag. Top: F062-F158 pairs. Bottom: all other pairs. All 180 cells are measurable at the frozen minimum counts.'
  - src: findings/assets/roman-detector-colour-zeropoint-consistency-measurement/secondary_offsets.png
    label: 'Secondary same-star test: median magnitude of a star on a given detector minus its median across detectors, same filter and epoch (mag). Measurable cells only (160 of 234); none exceeds the frozen 0.02 mag threshold (red dashed).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
- Roman WFI program 1087
summary_rows:
- label: Colour cells measured (frozen estimator)
  value: '180 measurable detector cells (1049: 18; 1062: 90; 1084: 72); 35 flagged at |offset| > 0.02 mag'
  dim: '31 of 35 flagged cells are F062-F158; only 6 of 35 pass the frozen split-half reproducibility rule'
- label: Same-star single-filter zeropoint test
  value: '160 measurable cells, 0 above 0.02 mag; largest |offset| 0.0199 mag (1084 F087 det 18); median |offset| 0.002-0.008 mag by field/filter'
  dim: '1062 F062 has no measurable cell at the frozen minimum (per-detector n=5-43, offsets at most 0.029 mag, all small-n)'
- label: F062-F158 locus repeatability
  value: 'Median split-half |difference| 0.11 mag (1049) and 0.15 mag (1062); magnitude-split median |difference| 0.07 and 0.21 mag'
  dim: 'Other pairs: split-half medians 0.001-0.018 mag; the F062-F158 field median colour is not a 0.02-mag-level reference'
- label: Kepler 1087
  value: 'No colour cell (F146 only); same-star test unmeasurable from on-disk products (11,205,030 detection rows, 11,205,030 unique per-detection ids, no master star id)'
  dim: 'No population-median substitute was used; a population median magnitude per detector is not a zeropoint'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062, 1084 and 1087; data processed and served by the Roman Science Operations Center at STScI (MAST). Detection tables: pm Level-4 aggregates for 1049/1062 and ucd p1084_p00 for 1084, used read-only.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084, 1087
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Single-filter detector zeropoints consistent within 0.02 mag where the same-star test is measurable; F062-F158 locus medians are not zeropoints'
  plot:
    mode: line
    x_label: Detector
    y_label: Same-star offset (mag), 1084 F087 measurable cells
    y_ref: 0.02
    series:
    - label: '1084 F087 same-star offsets'
      color: '#257de0'
      points:
      - [1, 0.0076, 0.0]
      - [2, -0.0094, 0.0]
      - [3, 0.0000, 0.0]
      - [4, -0.0001, 0.0]
      - [5, -0.0001, 0.0]
      - [6, 0.0041, 0.0]
      - [7, 0.0000, 0.0]
      - [8, -0.0001, 0.0]
      - [9, 0.0077, 0.0]
      - [10, -0.0010, 0.0]
      - [11, -0.0059, 0.0]
      - [12, 0.0053, 0.0]
      - [13, -0.0074, 0.0]
      - [14, -0.0019, 0.0]
      - [15, 0.0052, 0.0]
      - [16, -0.0073, 0.0]
      - [17, 0.0015, 0.0]
      - [18, 0.0199, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the aggregates, offsets, figures and this entry from the read-only pm/ucd Level-4 detection tables on disk. No bucket downloads were needed.'
  data_inputs: 'Read-only detection tables work/pm/cosmos and work/pm/edfs1062 (roman_det.parquet) and work/ucd/p1084_p00 (det.parquet); Kepler audit of work/pm/kepler1087/obj.parquet; Skydex index in this repository'
---

## Evidence

This is a measurement entry. No source is claimed. Novelty was checked first: no prior zp-consistency entry exists in the project progress files, the skydex draft folders, or the Skydex index (greps for zpconsist, zeropoint consistency and per-detector colour offset returned nothing). The neighbouring entries are not duplicates: the white-dwarf within-visit search (PR 842) measured per-exposure ensemble offsets inside visits, the ultracool-dwarf variability search (PR 743) found per-visit Kepler flux-scale ratios and an EDFS F062 epoch offset, and the faint galaxy counts measured number densities. None of them measured per-detector colour offsets, which is the quantity frozen here. Rules were frozen in a dated file before any colour or offset was computed, after a schema and count audit only; two dated amendments correct the interpretation of the float edge-distance column (cut changed from edge==False, which matched almost no rows, to edge at least 20 pixels, in a run that had produced empty aggregates and therefore no results) and record the Kepler linkage audit. Inputs are the already-aggregated Level-4 detection tables on disk: 1049 COSMOS roman_det (2,292,643 rows, filters F062 and F158, epochs 0-2), 1062 EDFS roman_det (11,267,500 rows, six filters, epochs 0-1), and 1084 PFAC ucd p1084_p00 det (31,020,714 rows, filters F087 to F184, epochs 0-10). The highz Level-3 sky-cell catalogues have no detector column and were not used for detector cells. No bucket downloads were needed for any deep field. Detection cuts (frozen): S/N at least 20, point-like (is_extended false), psf_flags zero, at least 20 pixels from the detector edge, and magnitude 17 to 22 in that filter; image_flags were not cut on (the OTHER_BAD_PIXEL lesson) and 53 per cent (1049), 87 per cent (1062) and 78 per cent (1084) of kept detections carry some image flag. Kept detections: 65,087 in 1049 (6,755 stars), 144,353 in 1062 (5,979 stars) and 707,472 in 1084 (24,359 stars). Magnitudes are median Level-4 psf magnitudes per star, epoch, filter and detector; 1084 fluxes were converted with AB = 31.4 - 2.5 log10(flux in nJy).

## Measured

Primary estimator (frozen): for each pair X-F158, stars with a median magnitude in X and in F158 on the same detector in the same epoch give one colour per star-epoch. The field median colour in that epoch (all detectors) is subtracted, which removes field-wide per-epoch flux-scale offsets of the kind found in PR 743, and the cell offset is the median adjusted colour per detector. All 180 cells (18 detectors times 1 pair in 1049, 5 pairs in 1062 and 4 pairs in 1084) meet the frozen minimum of 50 star-epochs and 30 unique stars. Star-epoch totals per pair range from 4,994 (1062 F062-F158) to 41,343 (1084 F184-F158). At the frozen flag |offset| greater than 0.02 mag, 35 cells flag: 31 of them F062-F158 (1049: 13 of 18 detectors, median |offset| 0.054 mag, maximum 0.23 mag; 1062: all 18 detectors, median |offset| 0.095 mag, maximum 0.38 mag), 3 in 1062 F087-F158 (maximum 0.056 mag), 1 in 1062 F106-F158 (detector 17, +0.0225 mag) and none in any F129 or F184 pair or anywhere in 1084 (maximum 1084 |offset| 0.018 mag). The plain flagged list with errors, counts, split-half and magnitude-split values and the same-star comparison for every flagged cell is in the attached tables. Controls: split-half by star parity gives median absolute half-differences of 0.11 mag (1049 F062-F158) and 0.15 mag (1062 F062-F158), against 0.001 to 0.018 mag for the other pairs; magnitude-split (bright versus faint halves) medians are 0.07 and 0.21 mag for the two F062 pairs. Only 6 of the 35 flagged cells pass the frozen split-half reproducibility rule, and 5 of those 6 are F062-F158 cells whose bright and faint halves disagree in sign or by more than 0.1 mag. The F062-F158 locus is simply wide: its median absolute deviation is about 0.74 mag in both fields (against 0.09 mag or less, typically 0.02 to 0.05 mag, for the infrared pairs), so a per-detector median colour over a few hundred stars on a few hundred square arcminutes of distinct sky is a population statistic, not a zeropoint.

Secondary estimator (frozen, and decisive): for each filter, stars seen on two or more detectors in the same epoch contribute magnitude(detector) minus their median magnitude across detectors. Of 234 filter-detector cells, 160 are measurable at the frozen minimum and none exceeds 0.02 mag: the largest measurable same-star offset is +0.0199 mag (1084 F087 detector 18, analytic error 0.0008 mag), the next largest 0.015 mag, and median |offset| values are 0.002 to 0.008 mag. Cell by cell the same-star test contradicts a zeropoint reading of the flagged colour cells: 1049 detector 9 F062-F158 flags at +0.23 mag (split halves agree, all three epochs +0.20 to +0.26 mag) while its same-star offsets are +0.009 mag in F062 and +0.007 mag in F158; every measurable flagged-cell detector in 1049 shows same-star offsets of at most 0.011 mag in both filters. In 1062 the F062 same-star cells are not measurable at the frozen minimum (per-detector star-epochs 5 to 43, offsets at most 0.029 mag at n=8 and at most 0.015 mag at n=13 or more), so for 1062 F062 the same-star bound is weaker and is stated as such; the F087 and F106 flagged cells likewise show same-star offsets of at most 0.012 mag where measurable. The single flagged cell that is consistent across every control is 1062 F106-F158 detector 17 at +0.0225 mag (analytic error 0.0039 mag, epochs +0.024 and +0.017 mag, bright +0.023 and faint +0.024 mag, split halves +0.020 and +0.027 mag); its same-star offsets imply a smaller colour term (+0.004 mag in F106 minus -0.010 mag in F158), so even this cell is reported as a marginal 0.02-mag-level inconsistency, not an established zeropoint error. Kepler 1087: F146 is the only filter, so no colour pair exists; and the on-disk Kepler detection table (work/pm/kepler1087/obj.parquet) has 11,205,030 rows with 11,205,030 unique per-detection ids and no master star id, so the same-star test cannot be run from linked products (positional re-linking was not attempted; amendment A1). Kepler is reported unmeasurable, not consistent.

## Inferred

What is established, and what is not. Established: in 1049 and 1084 (all filters) and in 1062 for F087 to F184, per-detector single-filter zeropoints are consistent with the field median at the 0.02 mag level by the same-star test, with typical absolute offsets of a few millimagnitudes. Not established by the colour estimator alone: any F062 zeropoint claim, because F062-F158 locus medians move by 0.05 to 0.38 mag between detector footprints while the same stars show no corresponding F062 or F158 offset. The mechanism is the sky itself: each detector in the mosaic covers a fixed sky region in the repeated tile pattern, and the median stellar colour of that region (population mix, magnitude-limit truncation inside the 17-22 window, and the colour-magnitude trend) differs at the tenth-of-a-magnitude level in the wide F062-F158 locus. Implications for prior muse colour selections, from their frozen rules read back for this entry: the white-dwarf-sequence CMD boxes (widths 2.3 mag in 1062 F062-F158 and 1.6 mag in 1084 F106-F158, with plus/minus 0.7 mag shifted-box controls), the globular-cluster box (F062-F158 from 0.7 to 2.8 mag) and the red-compact thresholds (F158-F184 at least 0.80 mag, F062-F158 at least 2.0 mag in 1049) are all wide compared with the same-star zeropoint bound of 0.02 mag, so their selections are safe against per-detector zeropoint error. What is not safe is any future narrow cut, at the 0.02 to 0.05 mag level, that references a field-median F062-F158 locus colour: the locus median itself is not repeatable at that level between detector footprints or magnitude halves. Narrow infrared pairs (F106, F129, F184 against F158) are repeatable at the few-millimagnitude to 0.01 mag level by both estimators.

## Confidence

High confidence in the same-star bound where it is measurable (160 cells, three fields, direct star-by-star comparison, no population assumption), and in the negative statement for 1084 in particular (no colour cell above 0.018 mag and no same-star cell above 0.0199 mag across five filters). Moderate confidence in the population explanation for the F062 colour cells: it is the only reading consistent with the same-star offsets, the split-half and magnitude-split failures, and the 0.74 mag locus width, but a per-position (within-detector) colour term correlated with footprint sky position cannot be excluded by these catalogue-level tests and was not tested. The 1062 F062 same-star test is explicitly weaker (no measurable cell), so a 1062 F062 per-detector zeropoint offset above 0.02 mag is not excluded by the same-star test there; it is only not supported, because the colour-cell offsets that would require it fail split-half and magnitude-split controls and are contradicted where the same-star counts are largest.

## Left out

- Kepler 1087: no colour measurement (single filter) and no same-star measurement (no linked star catalogue on disk; counted in Evidence). Nothing here bounds Kepler per-detector zeropoints.
- 1062 F062 same-star cells below the frozen minimum: listed with counts in the tables, never flagged, and quoted in the text only with their n.
- Within-detector spatial terms (position-dependent colour across a detector), per-exposure zeropoint drift inside an epoch, and non-linearity beyond the frozen bright/faint magnitude split: not tested. The magnitude split is the only nonlinearity check, as frozen.
- Blends: nearest-neighbour distance was not cut on (no frozen unit assumption for the aggregated column); crowded-region contamination of the locus medians remains possible and is part of why the colour estimator is not read as a zeropoint.
- Latent (persistence) test: NOT CHECKED, because no source is claimed and no measurement rests on a single date; all statistics are medians over hundreds of stars. Pixel checks: none; nothing rests on a detected source.
- Skydex, SIMBAD and VSX checks: not applicable to a measurement with no candidates and no coordinates; the Skydex index was grepped for novelty only, as stated in Evidence.

## Open questions

- Can a linked Kepler master-star detection table be built (positional linking of the 988 exposures) so the same-star test can bound Kepler F146 detector zeropoints at 0.02 mag? The PR 743 per-visit flux-scale ratios make this the open field.
- Does the F062-F158 locus median vary smoothly across the mosaic sky (a population/extinction gradient), or in detector-shaped steps? A sky-binned locus map at fixed magnitude would separate the two and is the natural follow-up; it was not in the frozen rules.
- Is the marginal 1062 F106-F158 detector-17 cell (+0.0225 mag) a small real colour term or the largest of 180 expected fluctuations? Its same-star implied term is about half as large; more epochs or the sky-binned map would settle it.

## Reproduce

The attached code bundle contains the frozen dated rules (with the two dated amendments), the count audit, the measurement script (primary colour cells, split-half and magnitude-split controls, per-epoch cells, secondary same-star estimator), the figure and summary script, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle (cells, secondary cells, per-epoch cells and the plain flagged list).
"""
open(D+"/"+EID+".md","w").write(md)
print("wrote",D+"/"+EID+".md",len(md))
