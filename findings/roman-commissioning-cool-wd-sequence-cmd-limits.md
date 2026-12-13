---
id: roman-commissioning-cool-wd-sequence-cmd-limits
name: 'Cool/red white-dwarf sequence candidates from Roman commissioning CMDs in programs 1062 and 1084, and its limits'
short_description: 'Red CMD box is locus-dominated; 3 Gaia-parallax cool-WD candidates in 1084, none in 1062'
claim: 'A frozen cool/red white-dwarf CMD box (1062: F062-F158 in [+0.30,+2.00] with F106-F158 in [-0.60,+0.40]; 1084: F087-F158 in [+0.30,+1.30] with F106-F158 in [-0.60,+0.60] where available), frozen 2026-12-13 before any cool-box count, was applied to the same clean point-source parents and magnitude tiers (A F158 18-23, B 23-25, C 25-26.5) as the blue-box search of PR856 in programs 1062 and 1084, closing its stated cool-WD blind spot. Roman-only colours give a locus position, not a distance or an absolute magnitude: no Roman-only passer is claimed as a white dwarf. No tier passes the amended excess rule (real versus mean colour-shifted controls AND versus independent-colour scrambles, ratio at least 1.5 and at least 3 sigma): 1062 real/scramble ratios are 1.02/1.23/1.03 in tiers A/B/C and 1084 ratios are 1.01/1.05/0.95, while the 1084 box contains 82 per cent of clean tier-A sources because it sits on the stellar-locus peak. Gaia adjudication in tier A matches 854 passers in 1062 (0 supported as cool white dwarfs, 114 refuted as main sequence) and 902 in 1084 (4 supported, 87 refuted). Three of the four 1084 Gaia-supported passers pass every frozen candidate check (pixel point-source and latent tests, nearest neighbour at least 1 arcsec, no SIMBAD row within 5 arcsec, no Skydex entry within 2 arcsec) and are listed as Gaia-supported cool-white-dwarf candidates with their Gaia parallaxes and absolute G magnitudes stated; the fourth fails the neighbour cut (parent duplicate at 0.006 arcsec) and is not claimed. No candidate is claimed in 1062.'
claim_type: limits with Gaia-supported candidates
status: candidate
kind: cool-wd-sequence-cmd-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-cool-wd-sequence-cmd-limits/cmd_1062.png
    label: 'Program 1062 CMD (clean subsample): density in F062-F158 versus F158. Red outline is the frozen cool box in tier A (F158 18 to 23, F062-F158 +0.30 to +2.00); dashed outlines are the -0.7 and +0.7 mag colour-shifted controls. Red stars are the strict Gaia HRD cool-white-dwarf control (M_G>13, BP-RP 0.8 to 2.2); both lie blueward of this red box, inside the PR856 blue-box domain, which is the stated boundary between the two searches.'
  - src: findings/assets/roman-commissioning-cool-wd-sequence-cmd-limits/cmd_1084.png
    label: 'Program 1084 CMD (clean subsample with F087 coverage): density in F087-F158 versus F158. Red outline is the frozen cool box in tier A (F087-F158 +0.30 to +1.30); dashed are the shifted controls. The box contains the stellar-locus peak (82 per cent of clean tier-A sources), which is why the shift-only control misleadingly passes and why the scramble control was added by dated Amendment A1. Red stars are the strict Gaia control; diamonds mark the four Gaia-supported passers.'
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
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Parent and clean samples searched
  value: '1062: 1,338,573 parent rows, 68,297 clean; 1084: 3,285,788 parent rows, 24,527 clean (F087-coverage subset)'
  dim: 'Uniform highz multi-filter masters (read-only, rebuilt identically in 01_calib.py), point-source cuts ext<0.20 and S/N>=10 in both primary filters (1062 also F106 S/N>=8); no image-flag cut (measured flagged fraction 0.0)'
- label: Tier A (F158 18-23) real vs controls
  value: '1062: 3,052 real of 5,888 clean, shifted +0.7/-0.7 = 3,542/2,220, scramble mean 2,985; 1084: 4,833 real of 5,890 clean, shifted 274/2,901, scramble mean 4,802'
  dim: 'Amended frozen pass requires ratio>=1.5 and >=3 sigma against BOTH the mean shifted control and the scramble mean; scramble ratios are 1.02 (1062) and 1.01 (1084)'
- label: Tier B (F158 23-25) and tier C (25-26.5, counts only)
  value: '1062 B: 5,863 real, scramble 4,759 (ratio 1.23); 1084 B: 2,756 real, scramble 2,622 (ratio 1.05); tier C ratios 1.03 and 0.95'
  dim: 'No tier in either field passes; tier-C passers are never vetted or claimed'
- label: Gaia tier-A adjudication
  value: '1062: 854 matches, 0 cool-WD supported, 114 main-sequence refuted; 1084: 902 matches, 4 supported (unique), 87 refuted'
  dim: 'Support = parallax>3 mas, parallax S/N>3, M_G>12, BP-RP 0.8 to 2.5; refutation = M_G<=11 with red colours at parallax S/N>3; PM-propagated to 2026.8, matched <2 arcsec'
- label: Gaia-supported candidates claimed (1084 only)
  value: '3 candidates: RA 262.98163 Dec 73.03856; RA 264.93710 Dec 73.11406; RA 263.87286 Dec 73.08012'
  dim: 'All tier A, pixel point-like, latent PASS, SIMBAD no row within 5 arcsec, Skydex no entry within 2 arcsec, nearest neighbour >=2.4 arcsec. A fourth Gaia-supported passer (265.57056, 72.94666) is NOT claimed: parent duplicate at 0.006 arcsec'
- label: Pixel and latent checks
  value: '14 pixel rows (13 unique positions): growth 1.123-1.179, centroids <=0.19 px; latent fraction <=1.6e-4 (0 in 1062)'
  dim: 'Sample = all 4 Gaia-supported passers plus 5 brightest tier-A demo per field (one 1084 demo row is a parent duplicate), cap 40 not reached; L4 single-exposure median offset -0.19/-0.23 mag is outside the frozen 0.15 mag tolerance and is recorded'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Parent catalogues and Gaia boxes are read-only project products; Gaia DR3 (read-only field boxes) and SIMBAD were queried read-only with must-return controls.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No Roman-only cool-WD candidate; 3 Gaia-parallax-supported cool-WD candidates in 1084 tier A, none in 1062
  plot:
    mode: line
    x_label: F158 magnitude tier (lower edge)
    y_label: Real cool-box count / scramble-control mean count
    y_ref: 1.5
    series:
    - label: "Program 1062 ratio by tier A/B/C"
      color: "#257de0"
      points:
      - [18, 1.02, 0.0]
      - [23, 1.23, 0.0]
      - [25, 1.03, 0.0]
    - label: "Program 1084 ratio by tier A/B/C"
      color: "#e07b39"
      points:
      - [18, 1.01, 0.0]
      - [23, 1.05, 0.0]
      - [25, 0.95, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the clean samples, cool-box counts, shifted/scramble/extended controls, Gaia/SIMBAD/Skydex checks and pixel vetting from the read-only project masters and the public bucket.'
  data_inputs: 'Read-only multi-filter master catalogues for programs 1062 and 1084 in the project repository (built from the public Level-3/Level-4 release); read-only Gaia DR3 field boxes from the gaiaorphans project (their TAP controls passed 2026-12-12); pm/ucd detection tables for pixel positions; Level-2 pixel range reads and predecessor Level-4 catalogues from the public bucket (nothing kept except small tables); Skydex index in this repository'
---

## Evidence

Rules were frozen in a dated file (2026-12-13 01:50 UTC) before any cool-box survivor count, after a novelty check and after aggregate calibration only (blackbody colours, bright-locus percentiles, and Gaia HRD control aggregates; no box survivor list was produced before the freeze). Novelty: the PR856 blue-box search (muse_wdseq) states cool/red white dwarfs are outside its box (0 of 3 pm halo-subdwarf/cool-white-dwarf comparison rows in its box) and ran no cool-box count; the pm cool rows are a proper-motion-selected list classified with external photometry, not a Roman CMD-box search; the carbon-star search uses a much redder box (F087-F158 at least 1.30 and F106-F158 at least 0.70) and the redcompact/ucd searches use different selections. No cool-WD CMD-sequence search in 1062/1084 was found. One dated amendment (A1, 2026-12-13, after the box counts but before any Gaia passer matching or pixel read) adds the scramble mean as a second comparator in the tier-excess claim rule, because the 1084 box sits on the stellar-locus peak and the shift-only test passes there artefactually (details under Measured); no box edge, tier, or other cut was changed, and the original shift-only numbers are reported verbatim. The parents are the same uniform highz masters as PR856 (1062: 1,338,573 rows, 174 cells; 1084: 3,285,788 rows, 482 cells), rebuilt identically by 01_calib.py. Clean cuts mirror PR856 except that 1084 here requires F087 (the primary colour for cool white dwarfs in a program with no F062), so the 1084 clean sample is the F087-coverage subset: 24,527 rows of 5,890/3,730/9,085 in tiers A/B/C, versus 59,454 in the F106-based PR856 clean sample. No image-flags cut was applied (measured flagged fraction 0.0 in both clean samples). Calibration before the freeze: monochromatic blackbody AB colours give, at 5000/4000/3500 K, F062-F158 = +0.20/+0.89/+1.41 and F106-F158 = -0.21/-0.01/+0.14 (F087-F158 = -0.18/+0.18/+0.44), motivating a box for roughly 3200-5000 K widened by about 0.3 mag. The bright stellar locus (no colour cut) has F062-F158 median 1.77 and F106-F158 median about 0.2 in 1062, and F087-F158 median about 0.62 in 1084 — i.e. the cool-white-dwarf colours lie inside the main-sequence locus, not beside it, which is the central difficulty of this search and is stated in every count below. A Gaia calibration warning is recorded in the rules: the loose red sample (parallax>3 mas, BP-RP at least 0.8, M_G>9.5) is dominated by late-M main-sequence stars (median BP-RP about 2.7, M_G about 11.2; matched n=74 in 1062 and 251 in 1084) and was therefore used only as a contamination gauge, never as a white-dwarf control. The strict HRD cool-white-dwarf control (parallax>3 mas, parallax S/N>5, G<21, BP-RP 0.8-2.2, M_G>13.0) matched only 2 sources in 1062 and 10 in 1084.

## Measured

- **Box counts versus controls.** Tier A (F158 18-23): 1062 clean 5,888, real 3,052, shifted +0.7/-0.7 controls 3,542/2,220 (mean-control ratio 1.06, excess 2.22 sigma), scramble mean 2,985.2 (ratio 1.02) — fails. 1084 clean 5,890, real 4,833 (82 per cent of clean), shifted 274/2,901 (mean-control ratio 3.04, a naive pass caused by the box containing the locus peak at F087-F158 about 0.62, with the +1.4 control at only 10), scramble mean 4,801.6 (ratio 1.01, excess 0.32 sigma) — fails under Amendment A1, which is the correct reading: permuting F087-F158 independently reproduces the count, so there is no colour-colour sequence, only the locus. Tier B (23-25): 1062 real 5,863 of 11,511, shifted 1,954/7,281 (ratio 1.27), scramble 4,758.9 (ratio 1.23); 1084 real 2,756 of 3,730 (74 per cent), shifted 247/2,337 (ratio 2.13, again locus-peak), scramble 2,622.1 (ratio 1.05) — both fail the amended rule. Tier C (25-26.5, counts only): 1062 real 28,289 of 49,340, scramble ratio 1.03; 1084 real 4,610 of 9,085, shifted +1.4 control 0, scramble ratio 0.95. Extended-source gauge (ext>=0.5, same colours): tier A/B/C inbox counts 1,577/28,972/69,816 in 1062 and 2,821/21,068/51,114 in 1084, confirming heavy galaxy occupancy of the same colours, worst faintward. Box occupancy of clean sources is 51-82 per cent per tier — a selector that admits most point sources cannot nominate candidates, and the usable magnitude limit derived from these controls is: no tier is usable for Roman-only candidates; Gaia cross-checks are informative only in tier A, where Gaia matches exist.
- **Positive control.** Strict HRD cool-white-dwarf control recovery in the clean+tier sample: 1062 0 of 2 in the cool box (both recovered by the PR856 blue box instead — they sit at F062-F158 -0.35 and +0.21, the blue edge of the cool range, so the two boxes are complementary there, not redundant); 1084 3 of 3 clean-tier controls in the cool box (of 10 matched, the other 7 fail the clean/tier cuts, mostly F158<18), versus 1 of 3 in the PR856 blue box. The loose red gauge (mostly late-M dwarfs) recovers 0 of 7 clean-tier in 1062 and 3 of 4 in 1084 in the cool box, as expected for main-sequence stars in a locus box, and is not a white-dwarf rate.
- **Gaia DR3 subset (read-only field boxes).** Tier-A/B passers matched (PM-propagated, <2 arcsec): 1062 tier A 854 matches with 0 cool-white-dwarf supports and 114 main-sequence refutations; tier B 0 matches (below the Gaia limit). 1084 tier A 902 matches with 4 supports (4 unique Gaia sources) and 87 refutations; tier B 0 matches. Support fractions among Gaia-visible tier-A passers are therefore 0/854 in 1062 and 4/902 (0.44 per cent) in 1084, and the refutation counts exceed supports by a large factor in both fields — direct evidence that the Gaia-visible cool-box population is main-sequence dominated. The 4 supported sources (all 1084 tier A) have G 20.46-20.76, BP-RP 1.88-2.12, M_G 13.29-13.74, parallax 3.40-4.07 mas (parallax S/N 3.1, 5.3, 5.8, 6.6), and Gaia proper motions up to 59 mas/yr. One of them (RA 265.57056, Dec 72.94666, F087-F158 0.595) has a parent duplicate at 0.006 arcsec and fails the frozen neighbour cut, so it is listed as a Gaia-supported passer but is NOT claimed. The other three are claimed below.
- **Claimed Gaia-supported cool-white-dwarf candidates (1084, tier A; SIMBAD-uncatalogued, Skydex-uncatalogued).** (1) RA 262.98163, Dec 73.03856: F158 18.70, F087-F158 0.719, F106-F158 +0.165, G 20.635, BP-RP 1.929, M_G 13.594, parallax 3.907 mas (S/N 5.3), Gaia motion (-2.2, +32.4) mas/yr, nearest parent neighbour 3.28 arcsec, pixel growth 1.167, latent fraction 1.6e-4 PASS. (2) RA 264.93710, Dec 73.11406: F158 18.30, F087-F158 0.686, F106-F158 -0.112, G 20.458, BP-RP 2.036, M_G 13.287, parallax 3.680 mas (S/N 6.6), motion (-15.6, +58.7) mas/yr, neighbour 3.33 arcsec, growth 1.154, latent 0 PASS; its single-exposure L4 magnitude is 0.81 mag brighter than the coadd parent (sample outlier; the pixel aperture itself is point-like, centroid offset 0.09 px). (3) RA 263.87286, Dec 73.08012: F158 18.52, F087-F158 0.824, F106-F158 +0.162, G 20.764, BP-RP 2.119, M_G 13.420, parallax 3.397 mas (S/N 3.1, the weakest support), motion (-13.3, +22.0) mas/yr, neighbour 2.43 arcsec, growth 1.179, latent 0 PASS. For all three, SIMBAD (Harvard TAP; control cone on the Tabby-star field returned the expected star at 1.1 arcsec) has no row within 5 arcsec, and the Skydex index (commit of 2026-12-13) has no entry within 2 arcsec, so they are uncatalogued as white dwarfs in the checks performed — they are known Gaia sources whose HRD position (M_G>13 at BP-RP about 2) is the white-dwarf evidence, not new Roman detections of unknown objects. Distances (about 250-290 pc from the Gaia parallaxes alone) are Gaia-derived for these three only; no distance is stated for any Roman-only passer.
- **Skydex index (2 arcsec cones on tier-A passers).** 1062: 27 distinct passers matched in 8 findings (largest: the EDFS faint proper-motion list, 12). 1084: 760 distinct passers matched in 14 findings — 599 in the grism emission-line galaxy candidate table and 158 in the PFAC T-dwarf candidate tables dominate, i.e. 16 per cent of the tier-A cool-box population in 1084 is already catalogued in this index as galaxies or T-dwarf candidates at the same positions, direct evidence against a white-dwarf-sequence reading of the box counts.
- **pm comparison (read-only, not the selection).** All 3 EDFS pm rows classed halo subdwarf or cool white dwarf fall inside the frozen cool box (separations 0.01-0.02 arcsec to cool-box passers; pm-table F062-F158 1.16-1.66, F106-F158 0.06-0.09), where PR856 missed all 3 — the red box does contain this class, as designed — but they were already listed by the pm search and are flagged as such, never re-claimed here; they have no Gaia support under sec.6 above (1062 supports are zero), so this entry claims nothing from them. Coordinate overlap with PR856 passers (post-hoc check): 533 of 8,915 tier-A/B cool passers in 1062 and 68 of 7,589 in 1084 lie within 2 arcsec of a PR856 passer (boundary/duplicate parents and the different 1084 primary colour), reported for bookkeeping only.
- **Pixels and latents.** 14 pixel rows were read (13 unique positions: all 4 Gaia-supported passers, 5 brightest tier-A demo per field with one duplicated demo row in 1084), under the frozen cap of 40. All read OK: aperture growth (r=6/r=2) 1.123-1.179 with growth ratios to same-exposure stars 0.96-1.02 (one 1062 demo comparison-star median anomalous at 1.93, target growth 1.138 itself point-like), centroids within 0.19 px of catalogue positions, no second peak dominating. Latent-predecessor fractions are 0 in 1062 and at most 1.6e-4 in 1084 — PASS everywhere, so no pixel-checked source is a latent image. Level-4 spot verification: single-exposure L4 magnitudes are systematically brighter than the coadd-weighted parents by median 0.19 mag (1062) and 0.23 mag (1084), outside the frozen 0.15 mag median tolerance — recorded as a partial verification failure affecting absolute tier edges at about 0.2 mag, not the colour conclusions (control shifts are 0.7 mag). Pixels confirm point sources; they do not make them white dwarfs.

## Inferred

The cool box contains real cool white dwarfs — the strict-control recovery in 1084 (3/3 clean-tier), the 3 pm cool rows in 1062, and the 4 Gaia-supported tier-A passers in 1084 prove the colours are occupied — but in these deep fields the same colours contain the bulk of the K/M/subdwarf main sequence (51-82 per cent of all clean point sources per tier), red galaxies, and already-catalogued emission-line galaxies and T-dwarfs. Where Gaia can adjudicate (tier A), it refutes 114 and 87 tier-A passers as main sequence against 0 and 4 supports, so the Gaia-visible purity ceiling for a Roman-only cool selection is at most 0.44 per cent in 1084 tier A and zero measured in 1062, and at tiers B/C Gaia provides no adjudication while the extended gauge and box occupancy grow. The shift-only excess test fails as a discriminator here for a structural reason (Amendment A1): a box centred on the locus peak exceeds both shifted controls automatically, and only the scramble control reveals that there is no colour-colour sequence. The defensible limits are therefore: (i) Roman CMD colours alone cannot produce a new cool-white-dwarf candidate list in 1062/1084 at F158 18-26.5 at any usable purity — the derived magnitude limit for Roman-only selection is none (all tiers fail), not a bright-end cut; (ii) the red box is a recovery/cross-check device for independently parallax-confirmed cool white dwarfs in tier A, recovering 3 of 3 clean-tier strict controls in 1084 and the 3 pm cool rows in 1062, complementary to the PR856 blue box which recovers the bluer strict controls in 1062; (iii) three Gaia-supported candidates in 1084 tier A are listed in Measured, each resting on its Gaia parallax/HRD position plus pixel, SIMBAD, Skydex and neighbour checks, with no Roman-derived distance. A future selection would need parallax or proper motion for every passer (as the pm and Gaia searches do); broad-band Roman colours at these spacings do not separate a 4000 K white dwarf from a K/M dwarf or subdwarf of the same colours.

## Confidence

High confidence in the Roman-only null: it rests on four agreeing indicators (scramble controls, box occupancy, Gaia refutations, Skydex identifications) in both fields and all tiers. Confidence in the positive-control fractions is moderate (strict control n=2 and n=10 matched, 3 clean-tier in 1084). Confidence in the three claimed candidates is moderate and uneven: all three sit more than 2 mag below the main sequence in the Gaia HRD (M_G 13.3-13.7 at BP-RP 1.9-2.1) with parallax S/N 5.3-6.6 for two of them, but the third (263.87286) has parallax S/N only 3.1, none has a spectrum, and none is in SIMBAD as a white dwarf — they are candidates, not confirmations. Pixel/latent confidence applies only to the 13 unique pixel-sample positions.

## Left out

- Cool white dwarfs outside the frozen colour caps (F062-F158>2.0 in 1062 or F087-F158>1.30 in 1084, i.e. Teff below roughly 3000 K on the blackbody track, or strongly reddened/peculiar atmospheres), and those blueward of +0.30 (covered, if at all, by the PR856 blue box).
- 1084 sources without F087 coverage: the clean sample is only 24,527 of 3,285,788 parent rows, so most of 1084 was not searchable in the primary colour (the F106-based PR856 clean sample of 59,454 and its cool-colour information are not reused here except for the overlap bookkeeping).
- Tier B/C passers (5,863+28,289 in 1062 and 2,756+4,610 in 1084, tiers B/C) are unvetted at pixel level and have no Gaia matches; they are counts only, never candidates.
- Programs 1049 and 1061 not searched (scope is the PR856 two-field comparison in 1062/1084, by design).
- SIMBAD was checked only for the pixel/support sample (13 unique positions, control passed); SIMBAD for the full million-row passer lists was not checked. Gaia checks use the read-only gaiaorphans field boxes (their TAP controls passed 2026-12-12); no new Gaia TAP cones were run.
- The moderately bright (F158<18) sources outside the tiers were excluded (saturation risk); most loose-red Gaia gauge sources live there and are reported only as a gauge.

## Open questions

- Do the three claimed 1084 candidates show white-dwarf spectra or parallaxes in Gaia DR4? They are the concrete follow-up list from this search, starting with the two at parallax S/N above 5.
- Can proper motions from the pm/ucd products be applied to the much larger tier-A/B cool-box population (3,052 in 1062, 4,833 in 1084) to extract further parallax-consistent cool white dwarfs below the Gaia limit? That is a different, motion-based search (as in pm) and is not claimed here.
- Would a colour-colour locus-distance cut (distance from the blackbody track in F062-F106 versus F106-F158, where M-dwarf molecular bands move stars off the track) do better than this rectangle? It would need its own frozen controls; the present box was not tuned post hoc beyond the recorded Amendment A1.

## Reproduce

The attached code bundle contains the frozen dated rules (with dated Amendment A1), the inventory/calibration script, the clean-sample and cool-box selection with shifted/scramble/extended controls, the Gaia/Skydex matching, the Level-4 spot verification and Level-2 pixel/latent vetting (range reads; predecessor catalogues read and deleted), the controlled SIMBAD cones, and the summary/table/figure scripts. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle.
