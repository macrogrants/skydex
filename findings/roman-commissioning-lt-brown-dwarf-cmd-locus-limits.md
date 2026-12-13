---
id: roman-commissioning-lt-brown-dwarf-cmd-locus-limits
name: "L/T brown-dwarf CMD locus census in Roman commissioning programs 1062 and 1084, and its limits"
short_description: "Frozen very-red L/T locus box shows no excess over scrambles in any tier; zero Gaia-supported candidates"
claim: "A frozen very-red point-source locus box (F087-F158 at least +1.50, F106-F158 in [-0.80,+1.30], F129-F158 in [-1.30,+0.90], F158-F184 in [-1.80,+0.80]), fixed 2026-12-13 before any box survivor was counted, was applied to uniform highz masters in programs 1062 and 1084 (tiers A F158 18-23, B 23-25, C 25-26.5). This is a Roman-only CMD locus census: it does not use the proper-motion-selected pm/ucd lists (the basis of the PR743 and PR943 variability searches), and Roman-only colours give a locus position, not a distance, absolute magnitude, spectral type or Teff; no Roman-only passer is claimed as a brown dwarf. No tier in either field passes the frozen excess rule (real at least 1.5 times and at least 3 sigma above both the mean C1-shifted control and the independent-C1 scramble mean): real/scramble ratios are 0.91/0.67/0.88 in 1062 tiers A/B/C and 0.95/0.85/0.85 in 1084, with the C1+1.4 shifted control at zero in every tier. Gaia adjudication matches 0 of 142 tier A/B passers in 1062 and 6 of 175 in 1084 (0 supported as ultracool, 1 refuted as main sequence), because the passers are faint and very red in F087. Catalogue-level injections of the two published T-dwarf anchor colour vectors pass the box at 100 per cent at F158 20/22/24, but the Gaia ultracool positive control is not measurable in the clean tiers (all 7 matched controls have F158 brighter than 18; finite-colour recovery 1 of 3 pooled). The box does recover the known T7 control in 1062 and several already-catalogued PFAC T-dwarf candidates in 1084 (Skydex cones). Zero candidates are claimed; the derived usable magnitude limit for Roman-only selection is none (all tiers fail)."
claim_type: limits
status: candidate
kind: lt-brown-dwarf-cmd-locus-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-lt-brown-dwarf-cmd-locus-limits/cmd_1062.png
    label: "Program 1062 CMD (clean subsample): density in F087-F158 versus F158. Red line is the frozen C1 threshold +1.50; dashed lines are the +0.7 and -0.7 mag C1-shifted controls. Red stars are the Gaia ultracool control (MG at least 14); the single 1062 control sits brighter than tier A (F158 17.27) and inside the colour box."
  - src: findings/assets/roman-commissioning-lt-brown-dwarf-cmd-locus-limits/cmd_1084.png
    label: "Program 1084 CMD (clean subsample, all five bands measured): density and colour-colour panels. The frozen box is redward of the M-dwarf locus peak; the six matched Gaia ultracool controls are all brighter than F158 18 and none is in the clean tiers, so clean-tier recovery is 0 of 0 and is stated as not measurable rather than as zero."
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
- label: "Parent and clean samples searched"
  value: "1062: 1,338,573 parent rows, 67,487 clean; 1084: 3,285,788 parent rows, 21,309 clean (five-band coverage subset)"
  dim: "Uniform highz multi-filter masters (read-only, rebuilt identically in 01_calib.py); clean means S/N at least 10 in F158, at least 8 in F106/F129, at least 5 in F087/F184, ext below 0.20 in F158/F106; no image-flag cut (measured flagged fraction 0.0)"
- label: "Tier A (F158 18-23) real vs controls"
  value: "1062: 68 real of 5,805 clean, scramble mean 74.4, C1 thresholds 2.20/0.80/2.90 give 11/749/0; 1084: 55 real of 5,778 clean, scramble 57.9, thresholds give 7/931/0"
  dim: "Real/scramble ratios 0.91 and 0.95; the frozen claim rule requires ratio at least 1.5 and at least 3 sigma against both control families, so tier A fails in both fields"
- label: "Tier B (23-25) and tier C (25-26.5, counts only)"
  value: "1062 B: 74 real, scramble 111.0 (ratio 0.67); 1084 B: 120 real, scramble 140.6 (ratio 0.85); tier C ratios 0.88 and 0.85"
  dim: "No tier passes; tier C passers are never vetted or claimed. Extended-source gauge inbox counts exceed the point-source counts in every tier (for example 1084 tier B: 4,546 extended vs 120 point-like), confirming heavy galaxy occupancy of the same colours"
- label: "Gaia ultracool positive control"
  value: "Matched 1 in 1062 and 6 in 1084, all with F158 brighter than 18; clean-tier recovery 0 of 0 in both fields; finite-colour box recovery 1 of 1 (1062) and 0 of 2 (1084)"
  dim: "Control means parallax above 3 mas, parallax S/N above 5, G below 21, BP-RP at least 2.2, MG at least 14, PM-propagated and matched within 2 arcsec. The 1084 finite-colour controls have F087-F158 1.22 and 1.29, below the frozen 1.50 threshold: the in-field Gaia sample is early-L/late-M edge colours, not T colours"
- label: "Gaia disposition of tier A/B passers"
  value: "1062: 142 passers, 0 Gaia matches, 0 supported, 0 refuted; 1084: 175 passers, 6 matches (all tier A), 0 supported, 1 refuted as main sequence"
  dim: "Support requires parallax S/N above 3, parallax above 2 mas, MG at least 14 and BP-RP at least 2.0 (fresh Gaia TAP canary passed 2026-12-13; boxes are the read-only gaiaorphans field boxes). Zero Gaia-supported candidates are therefore claimed"
- label: "Pixel and latent checks"
  value: "10 demo rows (9 unique positions, brightest tier A per field): growth 1.135-1.182, centroids within 0.20 px, latent fraction at most 1.6e-4 PASS"
  dim: "No Gaia-supported passers existed to pixel-check, so the sample is the frozen demo subset only, never claimed from pixels alone; L4 single-exposure median offset is -0.12 mag in 1062 (inside the 0.15 tolerance) and -0.18 mag in 1084 (outside, recorded)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Parent catalogues and Gaia boxes are read-only project products; Gaia DR3 was queried read-only with a must-return canary and SIMBAD with a must-return control cone."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "No Roman-only or Gaia-supported L/T candidate; locus box shows no excess over scrambles in 1062/1084"
  plot:
    mode: line
    x_label: F158 magnitude tier (lower edge)
    y_label: Real box count / scramble-control mean count
    y_ref: 1.5
    series:
    - label: "Program 1062 ratio by tier A/B/C"
      color: "#257de0"
      points:
      - [18, 0.91, 0.0]
      - [23, 0.67, 0.0]
      - [25, 0.88, 0.0]
    - label: "Program 1084 ratio by tier A/B/C"
      color: "#e07b39"
      points:
      - [18, 0.95, 0.0]
      - [23, 0.85, 0.0]
      - [25, 0.85, 0.0]
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the clean samples, box counts, shifted/scramble/extended controls, Gaia/SIMBAD/Skydex checks and pixel vetting from the read-only project masters and the public bucket."
  data_inputs: "Read-only multi-filter master catalogues for programs 1062 and 1084 in the project repository (built from the public Level-3/Level-4 release); read-only Gaia DR3 field boxes from the gaiaorphans project (their TAP controls passed 2026-12-12, fresh canary repeated here); pm/ucd detection tables for pixel positions; Level-2 pixel range reads and predecessor Level-4 catalogues from the public bucket (nothing kept except small tables); Skydex index in this repository"
---

## Evidence

Rules were frozen in a dated file (2026-12-13 03:23 UTC, Amendment A1 03:25 UTC on pixel-cap arithmetic only) before any bdseq box survivor was counted. Novelty, checked first: PR743 (muse_ucdvar) is multi-epoch variability of pm/ucd-list candidates and PR943 (muse_browndwarfvar) is within-visit variability of pm UCD rows; neither is a CMD-locus census and neither counts locus occupancy or controls on these parents. The pm lists are proper-motion-selected and the ucd list is a template-plus-motion list. The two published T-dwarf candidate entries (145 sources over 16 fields; 26 in PFAC) are T-only template-fit selections with galaxy/quasar rejection and prism spectra for three PFAC sources, not an L/T locus census with shifted, scramble and stellar-locus controls and a derived magnitude limit; their overlap with this box is measured below via Skydex cones. The white-dwarf locus searches PR856 and muse_wdcool cap their red boxes at F062-F158 2.00 / F087-F158 1.30, redward of which this box sits; the carbon-star search requires F106-F158 at least 0.70 and therefore excludes the T-dwarf blue J-H turnover that this census includes. Box justification, stated before counting: the published T7 control WISEA J035231.80-491059.4 has F087-F158 +2.36, F106-F158 -0.02, F129-F158 -0.51, F158-F184 -0.94, and the confirmed PFAC T6 has +2.20, +0.01, -0.98, -0.66; mid/late L dwarfs stay very red in F087-F158 (roughly +1.6 to +2.4) with redder J-H, while late-M stars are bluer in F087-F158 (roughly +0.8 to +1.4) and the bright 1084 stellar locus has median F087-F158 about 0.62. The C1 threshold +1.50, the C2/C3 windows spanning the L-to-T J-H turnover, and the F158-F184 cap 0.80 (excluding the redcompact rise) follow from those anchors. Parents are the uniform highz masters used by PR856/wdcool (1062: 1,338,573 rows, 174 cells; 1084: 3,285,788 rows, 482 cells), rebuilt identically by 01_calib.py. The clean sample requires all five bands (F087, F106, F129, F158, F184) measured, so the 1084 clean sample (21,309 rows) is the five-band coverage subset, and faint T dwarfs whose F087 flux falls below S/N 5 are outside the census by design.

## Measured

- **Box counts versus controls.** Tier A: 1062 clean 5,805, real 68, scramble mean 74.4 (ratio 0.91, -0.54 sigma), C1-threshold controls at 2.20/0.80/2.90 giving 11/749/0. 1084 clean 5,778, real 55, scramble 57.9 (ratio 0.95), thresholds 7/931/0. Tier B: 1062 real 74 vs scramble 111.0 (ratio 0.67); 1084 real 120 vs 140.6 (ratio 0.85). Tier C (counts only): ratios 0.88 and 0.85. The threshold-2.90 control is zero in every tier and the threshold-0.80 control (which contains the M-dwarf locus peak) exceeds the real count by an order of magnitude in tier A, which is the stellar-locus contamination measured directly: the box sits in the extreme red tail of the M sequence, and permuting F087-F158 independently (scramble) reproduces or exceeds the real count everywhere, so there is no colour-colour L/T sequence excess in these parents at any tier. Box occupancy is at most 4.0 per cent of clean sources (1084 tier B), so the failure is not locus-peak swamping as in the cool-white-dwarf box; it is the absence of a correlated excess. Extended-source gauge (ext at least 0.5, same colours): tier A/B/C inbox counts 4,485/8,568/2,710 in 1062 and 2,206/4,546/2,856 in 1084, dwarfing the point-like counts and confirming that red galaxies occupy the same colours faintward.
- **Positive control.** Gaia ultracool control (parallax above 3 mas, parallax S/N above 5, G below 21, BP-RP at least 2.2, MG at least 14, PM-propagated, matched within 2 arcsec): 1 matched in 1062 and 6 in 1084, and every matched control has parent F158 brighter than 18 (16.7 to 17.9), i.e. outside the tiers, so clean-tier recovery is 0 of 0 in both fields and is reported as not measurable, not as a zero rate. Among finite-colour matched controls (ignoring tier and clean cuts, diagnostic 02b), recovery through the colour box is 1 of 1 in 1062 (the control at F158 17.27 has F087-F158 +1.59, F106-F158 +0.55, F129-F158 +0.23) and 0 of 2 in 1084 (F087-F158 +1.22 and +1.29, below the frozen threshold; the other four 1084 controls have no finite F087 colour). The intermediate late-M gauge (MG 12-14, BP-RP at least 2.2) recovers 0 of 3 clean-tier in 1062 and 0 of 3 finite-colour in 1084, and the loose red main-sequence gauge recovers 1 of 29 and 1 of 17 finite-colour: the Gaia-visible red population in these fields is overwhelmingly brighter than the census tiers and bluer in F087-F158 than the box. A fresh Gaia TAP canary (source_id query) returned the expected source on 2026-12-13.
- **Skydex recovery (measured cross-check, not the frozen control).** Tier-A Skydex cones (2 arcsec, index commit of 2026-12-13): in 1062 the single distinct matched passer is the known T7 control RUC J035232.0-491058.7 (also the PR743 passer and a roman-wfi-t-dwarf-candidates row), so the box does recover a real T dwarf at F158 19.92. In 1084, 9 distinct tier-A passers match: 4 distinct passers in the roman-pfac-t-dwarf-candidates entry (including its primary coordinates) and 5 in the grism emission-line galaxy candidate table. The box therefore contains real T dwarfs (the T7, the PFAC candidates) inside a population whose total counts show no excess over scrambles: the census sensitivity is to individual already-catalogued objects, not to a new population.
- **Gaia disposition of passers.** Tier A/B passers: 142 in 1062 with 0 Gaia matches within 2 arcsec (PM-propagated), and 175 in 1084 with 6 matches, all tier A, of which 0 meet the frozen ultracool support rule (parallax S/N above 3, parallax above 2 mas, MG at least 14, BP-RP at least 2.0) and 1 is refuted as main sequence (MG at most 12 with red colours at parallax S/N above 3). Zero Gaia-supported candidates exist, so no candidate is claimed in either field. This is the expected faintward behaviour (a T dwarf at F158 23-25 has no Gaia counterpart), stated plainly: Gaia can neither support nor refute the great majority of passers.
- **Injections (catalogue level only).** The published T7 and T6 anchor colour vectors and a stated late-L vector pass C1-C4 in 100 per cent of 200 noise realisations at F158 20, 22 and 24 in both fields, using per-filter sigmas from the median parent S/N at that magnitude; an early-L boundary vector (C1 +1.55) passes 98.0 per cent (1062) and 99.5 per cent (1084) at F158 24. The box is therefore sensitive to anchor-like L/T colours at the catalogue level; what fails is the population excess, not the colour sensitivity. No pixel-level completeness is claimed.
- **Pixels and latents.** The frozen pixel sample contains no Gaia-supported passers (none exist), so it is the demo subset only: 5 brightest tier-A passers per field, 10 rows / 9 unique positions (one 1084 parent duplicate). All read OK: aperture growth (r6/r2) 1.135-1.182 with ratios to same-exposure stars 0.97-1.03 except one 1084 row whose comparison-star median is anomalous (1.89) while the target growth itself is 1.150, point-like; centroids within 0.20 px; latent-predecessor fractions 0 in 1062 and at most 1.6e-4 in 1084, PASS everywhere. Level-4 spot verification: single-exposure L4 magnitudes are brighter than the coadd parents by median 0.12 mag in 1062 (inside the frozen 0.15 tolerance) and 0.18 mag in 1084 (outside, recorded as a partial failure affecting absolute tier edges at about 0.2 mag, not the colour conclusions, since controls are shifted by 0.7 mag). SIMBAD (Harvard TAP; Tabby-field control cone returned the expected star at 1.07 arcsec) has no row within 5 arcsec for the 9 unique demo positions. Pixels confirm point sources; they do not make them brown dwarfs.
- **Overlaps (post-hoc bookkeeping).** Within 2 arcsec of tier A/B bdseq passers: carbon-star candidates 0 of 23 in 1062 and 26 of 134 in 1084 (the L-side overlap expected from the shared red colours); PR856 wdseq passers 7 in 1062 and 0 in 1084; wdcool passers 5 and 8; ucd candidates_b1 EDFS-1062 rows 10 of 35 (including the T7 control). Overlap entries are already catalogued by those searches and are never re-claimed here.

## Inferred

The frozen L/T locus box contains real T dwarfs (the known T7 in 1062, PFAC T-dwarf candidates in 1084, and 10 of 35 ucd-list EDFS rows in tier A/B), and catalogue-level injections show the box would pass anchor-like L/T colours at F158 up to 24. But in the uniform 1062/1084 parents the box population (68/74/13 and 55/120/41 per tier) is fully explained by permuted colours: no tier exceeds its scramble mean, the reddest shifted control (threshold 2.90) is empty, and the locus-side control (threshold 0.80) shows the M-dwarf tail that feeds the box. The defensible limits are: (i) Roman CMD colours alone, at this box, produce no new L/T candidate list in 1062/1084 at F158 18-26.5, and the derived usable magnitude limit for Roman-only selection is none (all tiers fail the excess rule) rather than a bright-end cut, since even tier A, where the T7 recovery sits, has ratio 0.91-0.95 against scramble; (ii) the box is a recovery device for independently identified T dwarfs (template lists, prism spectra, proper motions), recovering the T7 control and PFAC candidates already in Skydex; (iii) Gaia cannot adjudicate this population (0 matches in 1062, 0 supports in 1084), so confirmation of any future passer needs template fitting with galaxy rejection, prism spectra, or a proper-motion baseline, as in the ucd/pm searches. No distance is stated for any passer: a photometric-parallax distance from an assumed absolute magnitude would be degenerate with spectral type across the L/T transition and with every red galaxy and late-M dwarf in the same box.

## Confidence

High confidence in the null census: it rests on the scramble controls in both fields and all tiers, the empty reddest control, the extended-gauge occupancy, and the absence of Gaia support, all agreeing. Confidence in the positive-control statement is explicitly limited: the Gaia ultracool sample in these fields is 7 matched sources, all brighter than the tiers and mostly without finite F087 colours, so recovery is 0 of 0 in the tiers and 1 of 3 pooled on finite colours; the injection recovery (100 per cent for anchor vectors) is catalogue-level only and does not measure pixel completeness. Confidence in the pixel/latent PASS applies only to the 9 unique demo positions.

## Left out

- Early-L dwarfs bluer than F087-F158 +1.50, late-T/Y dwarfs whose F087 flux is below S/N 5, and sources without all five bands measured (the 1084 clean sample is 21,309 of 3,285,788 parent rows; most of 1084 was not searchable in the primary colour at the frozen S/N cuts).
- Tier C passers (13 in 1062, 41 in 1084) and all non-demo tier A/B passers are unvetted at pixel level and have (with six exceptions in 1084 tier A) no Gaia matches; they are counts only, never candidates. The 317 tier A/B passers are not listed as candidates anywhere in this entry.
- Programs 1049 and 1061 not searched (scope is the 1062/1084 audit pair).
- SIMBAD was checked only for the 9 unique demo positions (control passed); SIMBAD for the full passer lists was not checked. No new Gaia cones were needed beyond the fresh canary; disposition uses the read-only gaiaorphans boxes.
- Template fitting against galaxy/QSO models and prism spectroscopy (the method of the existing T-dwarf entries) are outside this census and are not checked here; the Galactic-population expectation value is not computed.

## Open questions

- Would a template-fit selection (as in the roman-wfi-t-dwarf-candidates entry) applied to the same uniform parents recover tier B/C objects that this fixed box misses, and would its counts then exceed the scramble null measured here?
- Can the pm/ucd proper motions be applied to the 317 tier A/B passers to extract motion-confirmed members below the Gaia limit? That is a different, motion-based search and is not claimed here.
