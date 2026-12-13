---
id: roman-lmc-cepheid-instability-strip-cmd-census-measurement
name: "Roman commissioning LMC field (1018/1006): Cepheid instability-strip CMD census (no periods)"
short_description: "LMC Cepheid strip CMD census (1006 colours, no periods): 499528 unsaturated strip sources; bright Cepheids saturated"
claim: "A catalogue-level colour-magnitude census of the Cepheid instability-strip region was measured in the Roman LMC field (program 1018, F146 only) using program-1006 eight-filter colours restricted to the 1018 footprint, with rules frozen on 2026-12-13 before any strip box was counted. No period search was done and no Cepheid period is claimed: the 1018 cadence is two clusters (216 exposures over 6.88 h on 2026-11-17 and 648 over 21.21 h on 2026-11-29/30, median separation 12.598 d) plus a 1006 colour epoch about 8-20 d earlier, which cannot determine Cepheid periods (0.3-50 d) against aliasing. The step-zero audit re-measures saturation for this class: the both-epoch unsaturated fraction is 0.000 below mean F146 17.5 and 0.804 at 18.0-18.5 in the common-valid sample, and matched OGLE Cepheid controls are concentrated at bright F158 magnitudes in the saturated regime (quantiles in Evidence), exactly as the lmcrgb and lmcmira audits found for giants. The unsaturated primary tier (Tier P: valid both 1018 dates, F106/F129/F158 S/N at least 10, sharpness 0.35-1.10, both-epoch saturated fraction at most 0.2, F158 18.0-23.0) contains 639434 sources, of which 499528 fall in the frozen strip box (F106-F158 -0.45 to +0.10 and F129-F158 -0.28 to +0.06). The saturated-inclusive diagnostic tier contains 684534 sources and 527954 in the box. Known OGLE Cepheids (positions only; catalogue periods withheld from selection) are recovered in the strip at the colour-finite rates in Evidence, concentrated in the saturated diagnostic tier; RR Lyrae and OSARG negatives quantify strip contamination in the unsaturated tier. Shifted-box, RGB-box, blue-mirror, radial and decomposition controls are reported. No individual star is claimed as a new Cepheid from CMD position alone, and no completeness correction is applied."
claim_type: null-result
status: candidate
kind: lmc-cepheid-strip-cmd-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/roman-lmc-cepheid-instability-strip-cmd-census-measurement/cmd_overview.png
  figure_caption: "Left: Tier P unsaturated CMD (F106-F158 vs F158, 250000-source sample, red = frozen strip box, dashed white = lmcrgb RGB box). Right: OGLE Cepheids matched to the Tier S sky at their catalogue CMD positions (no periods plotted or used in selection); most lie at bright saturated magnitudes."
  cutouts:
  - src: findings/assets/roman-lmc-cepheid-instability-strip-cmd-census-measurement/saturation_overview.png
    label: "Left: measured both-epoch unsaturated fraction vs mean 1018 F146 magnitude. Right: Tier P strip-box fraction vs F158 magnitude with shifted-box and RGB-box controls."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: "Matched sample (step-zero audit)"
  value: "1861129 date-B rows; 815526 common; 745251 common-valid; Tier S parent 684534; Tier P parent 639434"
  dim: "1018 is F146-only (865 exposures); colours are program-1006 (visit 01001001 idx 047 pointing) joined on date-B sid as in lmcrgb/lmcmira; colour completeness at S/N at least 10 is at least 0.997 for F158 at least 17.5 in common-valid (read-only lmcrgb audit)"
- label: "Cadence: no periods"
  value: "Two 1018 clusters (6.88 h and 21.21 h, 12.598 d apart); Cepheid periods 0.3-50 d cannot be determined; no period search in this entry"
  dim: "CMD strip census only; catalogue periods used only post-hoc to decompose known-Cepheid recovery, never in selection"
- label: "Saturation (measured)"
  value: "Both-unsaturated fraction 0.000 at F146 below 17.5, 0.005 at 17.5-18.0, 0.804 at 18.0-18.5, at least 0.97 at 18.5-22.0"
  dim: "Per-star 1018 saturated fractions from lmcmira products via lmcrgb matched_all (read-only); 1006 saturation proxied by the 1018 cut plus F158 at least 18"
- label: "Tier P strip counts"
  value: "499528 of 639434 in frozen strip box"
  dim: "Box: F106-F158 -0.45 to +0.10 and F129-F158 -0.28 to +0.06; strip counts are CMD slices, not Cepheid detections"
- label: "Tier S diagnostic counts"
  value: "527954 of 684534 in strip box; bright bins below F158 18 are essentially fully saturated"
  dim: "Catalogue-source counts with unreliable saturated fluxes; no star claimed from this tier"
- label: "Known-Cepheid recovery (positions only)"
  value: "Colour-finite strip capture: CEP-F 22/22=100.0%; CEP-1O 18/18=100.0%; T2CEP 4/4=100.0%; ACEP 1/1=100.0%; RR-neg 322/391=82.4%; OSARG RGB-neg 1/426=0.2%"
  dim: "1 arcsec offset-corrected matches to the common sample; periods withheld from selection and used only for post-hoc decomposition"
- label: "Controls and decomposition"
  value: "Shifted/RGB/blue controls and known-group decomposition in Evidence and tables"
  dim: "PR898 catalogue recovery 0.906-0.960 at true F146 20.25-23.75 (read-only caveat, not applied); crowding numbers are 1018 F146 catalogue-level and are not applied as a correction to the 1006 colour sample"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST). Epoch colours and saturation fractions are from earlier LMC/LMC-variable products in this repository, used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Measurement only: CMD strip census counts with saturation limits; no new Cepheid and no period claimed"
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order: step-zero audit, dated frozen rules, strip census with controls, figures and this entry, all from read-only earlier LMC products."
  data_inputs: "Read-only lmcrgb matched_all (lmcmira positional 1018 epoch means with saturation fractions joined to lmcvar 1006 colours), read-only OGLE Cepheid catalogue files on disk (positions and, post-hoc only, periods), read-only OGLE/EROS control table, and read-only PR898 crowding tables."
---

## Evidence

Program 1018 has 865 exposures, all F146 (217 on 2026-11-17 and 648 on 2026-11-29/30), centred near (80.35,-69.56), so it provides no colour alone. Colours come from program 1006 (visit 01001001 idx 047 pointing, as in the lmcrgb/lmcbe work), joined on the date-B catalogue sid in the lmcrgb matched product (1861129 date-B rows; 815526 positional common rows; 745251 common-valid). No period can be claimed from this cadence: two clusters of 6.88 h and 21.21 h separated by a median 12.598 d, with the 1006 colour epoch 8-20 d earlier over a few hours, sample at most a fraction of a cycle for periods above about 1 d and alias all longer periods; this entry therefore does no period search and claims no period, for any star.

Saturation was measured by the earlier audits and re-tabulated read-only here: in common-valid rows the both-epoch unsaturated (each saturated fraction at most 0.2) fraction is 0.000 for mean F146 below 17.5, 0.005 at 17.5-18.0, 0.804 at 18.0-18.5 and at least 0.97 at 18.5-22.0; by F158 it is 0.000 at most 17.5, 0.035 at 17.5-18.0 and 0.929 at 18.0-18.5. Classical Cepheids are luminous (period-luminosity scale in the frozen rules: at DM 18.48 an F-mode Cepheid spans roughly F158 19 at P=1 d to 14 at P=50 d, with the matched-sample fits in the step-zero audit), so the bulk of the known Cepheid population lies brightward of the unsaturated window. That is the headline limit of this census, stated before counting rather than tuned around: Tier P measures the faint unsaturated tail of the strip (short-period and lower-luminosity pulsators plus all other stars that fall in the same CMD box), and Tier S is a saturated diagnostic count, not a clean Cepheid sample. This entry is distinct from the lmcmira long-trend entry (PR 933 queue; cross-epoch trends in a 55-star bright-red parent, no CMD census), from the lmcrgb entry PR 940 (red giant-branch box, F106-F158 0.15-0.70, disjoint and redder than this strip box), from the lmcrrlyr RR Lyrae period search (sub-day periods in a horizontal-branch box; RR stars enter this CMD box only as a quantified contaminant), and from the bulge Cepheid feasibility entry in program 1054 (different field, distance and cadence).

Rules were frozen in a dated file on 2026-12-13 after the step-zero aggregates (OGLE Cepheid control quantiles and period-luminosity fits, Planck colours for 4000-10000 K, saturation and colour-completeness tables) and before any strip box was counted. The frozen strip box is F106-F158 -0.45 to +0.10 and F129-F158 -0.28 to +0.06, set from the matched OGLE Cepheid colour quantiles widened for temperature width and reddening and from Planck colours (5000 K: F106-F158 -0.21 to -0.08 for Av 0-1; 6000 K: -0.34 to -0.21), not tuned on field survivor counts. Catalogue periods were withheld from selection: the box uses CMD position only, and OGLE matching below is positional (1 arcsec, offset-corrected), with periods used only afterwards to decompose recovery.

## Measured

- **Frozen tiers and box.** Tier P (primary): common-valid, finite F106/F129/F158 at S/N at least 10, sharpness 0.35-1.10, per-star both-epoch saturated fraction at most 0.2, and F158 18.0-23.0: 639434 sources. Tier S (diagnostic): same without the saturation cut and F158 boundary: 684534 sources. Frozen strip box as above. Tier P in strip: 499528. Tier S in strip: 527954. Per-mag Tier P counts:
- m_F158 18.0-18.5: parentP 22230, strip 15467 (0.696), saturated-either 0.000
- m_F158 18.5-19.0: parentP 24085, strip 16804 (0.698), saturated-either 0.000
- m_F158 19.0-19.5: parentP 12992, strip 8296 (0.639), saturated-either 0.000
- m_F158 19.5-20.0: parentP 16683, strip 9833 (0.589), saturated-either 0.000
- m_F158 20.0-20.5: parentP 28852, strip 16847 (0.584), saturated-either 0.000
- m_F158 20.5-21.0: parentP 53411, strip 33418 (0.626), saturated-either 0.000
- m_F158 21.0-21.5: parentP 97278, strip 68883 (0.708), saturated-either 0.000
- m_F158 21.5-22.0: parentP 157207, strip 125265 (0.797), saturated-either 0.000
- m_F158 22.0-22.5: parentP 168029, strip 148908 (0.886), saturated-either 0.000
- m_F158 22.5-23.0: parentP 58667, strip 55807 (0.951), saturated-either 0.000
- **Bright saturated tier (diagnostic only).** Tier S bins at F158 at most 18:
- m_F158 15.0-15.5: parentS 7, strip 0 (0.000), saturated-either 1.000
- m_F158 15.5-16.0: parentS 716, strip 53 (0.074), saturated-either 1.000
- m_F158 16.0-16.5: parentS 2150, strip 321 (0.149), saturated-either 1.000
- m_F158 16.5-17.0: parentS 3030, strip 411 (0.136), saturated-either 1.000
- m_F158 17.0-17.5: parentS 5001, strip 811 (0.162), saturated-either 1.000
- m_F158 17.5-18.0: parentS 6050, strip 2081 (0.344), saturated-either 0.967
  These bins are essentially fully saturated, so the counts are catalogue-source counts in the box with unreliable fluxes. No star from this tier is claimed as a Cepheid.
- **Controls at the same cuts.** Tier P: strip 499528, shift+0.30 130683, shift-0.30 388780, RGB box 5388, blue mirror 121713 (of 639434) Tier S: strip 527954, shift+0.30 140024, shift-0.30 405812, RGB box 14221, blue mirror 141780 (of 684535) The shifted boxes, the red RGB box and the blue mirror show how much of the field CMD falls in nearby colour slices; the strip count is a defined CMD slice (the deliverable table), with purity not claimed. The full CMD histogram per mag and colour bin is in the attached tables (cmd_counts_by_mag.csv).
- **Known Cepheids (positions only, periods withheld from selection).** Common-matched at 1 arcsec after per-group offset correction; strip capture among sources with both F106-F158 and F129-F158 finite:

| group | ext rows | matched common | both colours finite | frac in strip | in strip+TierP | in strip+TierS |
|---|---|---|---|---|---|---|
| OGLE_CEP_F | 2439 | 24 | 22 | 1.000 | 0 | 10 |
| OGLE_CEP_1O | 1780 | 20 | 18 | 1.000 | 0 | 8 |
| OGLE_CEP_allclass | 4219 | 44 | 40 | 1.000 | 0 | 18 |
| OGLE_T2CEP | 291 | 4 | 4 | 1.000 | 0 | 3 |
| OGLE_ACEP_F | 102 | 1 | 1 | 1.000 | 0 | 1 |
| OGLE_ACEP_1O | 46 | 0 | 0 | 0.000 | 0 | 0 |
| OGLE_ACEP_all | 148 | 1 | 1 | 1.000 | 0 | 1 |
| OGLE4_RRLYR_neg | 1894 | 397 | 391 | 0.824 | 309 | 315 |
| OGLE3_OSARG_RGB_neg | 3536 | 692 | 426 | 0.002 | 0 | 0 |
| OGLE3_OSARG_AGB_neg | 3313 | 646 | 342 | 0.009 | 0 | 1 |

  Colour-finite strip capture: CEP-F 22/22=100.0%; CEP-1O 18/18=100.0%; T2CEP 4/4=100.0%; ACEP (all) 1/1=100.0%. RR Lyrae negative 322/391=82.4% and OSARG RGB negative 1/426=0.2% (AGB 3/342=0.9%) quantify contaminants. ParentS-matched denominators are in the attached tables. Post-hoc decomposition by catalogue period (periods not used in selection):
- OGLE_CEP_F Pbin P<1: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_F Pbin 1-3: matched 6, colour-finite 6, in strip 6 (1.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_F Pbin 3-10: matched 18, colour-finite 16, in strip 16 (1.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_F Pbin 10+: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_F Pbin all: matched 24, colour-finite 22, in strip 22 (1.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_1O Pbin P<1: matched 3, colour-finite 3, in strip 3 (1.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_1O Pbin 1-3: matched 15, colour-finite 13, in strip 13 (1.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_1O Pbin 3-10: matched 2, colour-finite 2, in strip 2 (1.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_1O Pbin 10+: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_1O Pbin all: matched 20, colour-finite 18, in strip 18 (1.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_allclass Pbin P<1: matched 3, colour-finite 3, in strip 3 (1.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_allclass Pbin 1-3: matched 21, colour-finite 19, in strip 19 (1.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_allclass Pbin 3-10: matched 20, colour-finite 18, in strip 18 (1.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_allclass Pbin 10+: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_CEP_allclass Pbin all: matched 44, colour-finite 40, in strip 40 (1.000 of colour-finite), in strip+TierP 0
- OGLE_T2CEP Pbin P<1: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_T2CEP Pbin 1-3: matched 1, colour-finite 1, in strip 1 (1.000 of colour-finite), in strip+TierP 0
- OGLE_T2CEP Pbin 3-10: matched 1, colour-finite 1, in strip 1 (1.000 of colour-finite), in strip+TierP 0
- OGLE_T2CEP Pbin 10+: matched 2, colour-finite 2, in strip 2 (1.000 of colour-finite), in strip+TierP 0
- OGLE_T2CEP Pbin all: matched 4, colour-finite 4, in strip 4 (1.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_F Pbin P<1: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_F Pbin 1-3: matched 1, colour-finite 1, in strip 1 (1.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_F Pbin 3-10: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_F Pbin 10+: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_F Pbin all: matched 1, colour-finite 1, in strip 1 (1.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_1O Pbin P<1: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_1O Pbin 1-3: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_1O Pbin 3-10: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_1O Pbin 10+: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_1O Pbin all: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_all Pbin P<1: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_all Pbin 1-3: matched 1, colour-finite 1, in strip 1 (1.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_all Pbin 3-10: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_all Pbin 10+: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE_ACEP_all Pbin all: matched 1, colour-finite 1, in strip 1 (1.000 of colour-finite), in strip+TierP 0
- OGLE4_RRLYR_neg Pbin P<1: matched 397, colour-finite 391, in strip 322 (0.824 of colour-finite), in strip+TierP 309
- OGLE4_RRLYR_neg Pbin 1-3: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE4_RRLYR_neg Pbin 3-10: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE4_RRLYR_neg Pbin 10+: matched 0, colour-finite 0, in strip 0 (0.000 of colour-finite), in strip+TierP 0
- OGLE4_RRLYR_neg Pbin all: matched 397, colour-finite 391, in strip 322 (0.824 of colour-finite), in strip+TierP 309
- **Field strip decomposition.** Strip sources matched raw at 1 arcsec to known groups (groups overlap; any-group is the union):
- Tier P: strip sources 499528; matched to any known group (1arcsec raw) 380; unmatched 499148; CEP-F 4, CEP-1O 5, CEP-all 9, T2CEP 1, ACEP-F 1, ACEP-1O 0, RR-neg 358, OSARG RGB-neg 8, OSARG AGB-neg 3
- Tier S: strip sources 527954; matched to any known group (1arcsec raw) 403; unmatched 527551; CEP-F 12, CEP-1O 9, CEP-all 21, T2CEP 4, ACEP-F 1, ACEP-1O 0, RR-neg 362, OSARG RGB-neg 11, OSARG AGB-neg 4
  Unmatched strip sources are CMD-box sources only; they are not claimed as new Cepheids, because CMD position alone cannot establish pulsation class or period.
- **Radial comparison.** Descriptive annuli about (80.347,-69.555) (r_lt0.15: 141510/193407 = 0.7317; r_0.15_0.25: 158410/201729 = 0.7853; r_0.25_0.35: 136573/169944 = 0.8036; r_gt0.35: 63035/74354 = 0.8478); the field extends only about 0.42 deg from centre, and approximate grid-hull densities are in the tables (labelled approximate; detector gaps inflate hull area).
- **Crowding caveat (read-only).** PR898 catalogue recovery 0.906-0.960 at true F146 20.25-23.75 (read-only caveat, not applied). At Tier P magnitudes the cited catalogue-level recovery is of order 0.91-0.96, a few-percent caveat scale; it is not applied as a correction. No pixel-level completeness for the colour sample was measured, and no pixel verification was done (catalogue census, no individual claims; latent test not applicable to multi-epoch medians over at least 150 and 450 exposures).

## Inferred

The defensible measurement is narrow. In the unsaturated window F158 18-23, the frozen strip box contains 499528 catalogue sources; per-mag counts (above) show where that slice sits, and the decomposition shows what fraction is already-known Cepheids, RR Lyrae, or red giants versus unmatched CMD sources. Above the window, the same box contains 527954 saturated-tier sources in total, but only 3677 of them lie at F158 below 18 (the saturated bright bins listed under Measured, saturated fraction 0.967-1.000); the remainder is the same faint field locus as Tier P. The bright saturated strip counts are consistent with the known-Cepheid locus but are diagnostic counts, not measured Cepheids. A reader must not convert either tier count into a total LMC Cepheid population or a completeness-corrected strip census without the stated saturation, colour-completeness and contamination caveats, and must not assign periods or Cepheid classifications to unmatched box sources from CMD position alone.

## Confidence

High confidence in the audit numbers (direct counts: saturation per mag bin, colour completeness, cut flow) and in the cadence statement (no periods claimed). Moderate confidence in known-Cepheid colour capture fractions (colour-finite denominators exclude faint/reddened controls). Low confidence in any purity interpretation of the unsaturated strip counts, by design: shifted-box and negative controls show the box is a CMD slice contaminated by RR Lyrae and other field stars at F158 18-20. No uncertainty beyond counting statistics is claimed; Poisson errors follow from the counts.

## Left out

- Periods, amplitudes and Cepheid classifications for individual stars: not measured and not claimed (cadence cannot support them here).
- Bright classical Cepheids as clean measurements: saturated in 1018 at F158 below about 18 (both-unsaturated fraction 0.000-0.035); wing pixel photometry was not performed and no saturated star is named.
- Sources outside common-valid or the 1006-in-1018 footprint, and F158 above 23.0 in Tier P: counted in the cut flow / histogram tables, not in tier denominators.
- Pixel verification, latent-image tests, Skydex/TNS/SIMBAD per-source checks: not run, because no individual sources are claimed. OGLE group matches above are the known-object control.

## Open questions

- Can unsaturated short-exposure or wing-only photometry recover fluxes for the bright Cepheid population (F158 13-18) well enough to census the full strip, given both-unsaturated fractions of 0.000-0.035 there in the current catalogues?
- With a longer, well-sampled Roman baseline, do the unmatched Tier P strip sources show Cepheid-like periods, and what fraction are RR Lyrae or field contaminants?

## Reproduce

The attached code bundle contains the dated frozen rules, the step-zero audit, the frozen strip census with shifted/RGB/blue controls and decomposition, figures, and this entry generator with its template. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle.
