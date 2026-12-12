---
id: roman-lmc-rgb-agb-cmd-census-measurement
name: "Roman commissioning LMC field (1018/1006): RGB/AGB colour-magnitude census and saturation limits"
short_description: "LMC 1018 RGB/AGB CMD census (1006 colours): 5388 unsaturated box sources; bright giants saturated"
claim: "A catalogue-level CMD census was measured in the Roman LMC field (program 1018, F146 only) using program-1006 eight-filter colours restricted to the 1018 footprint, with rules frozen on 2026-12-12 before any CMD box was counted. The step-zero audit re-measures the lmcmira saturation lesson for giants: the fraction of common-valid stars unsaturated in both 1018 epochs is 0.000 below mean F146 17.5, 0.005 at 17.5-18.0 and 0.804 at 18.0-18.5, while OGLE OSARG RGB/AGB controls matched in this field have median F158 14.66/14.70 and a both-unsaturated fraction of 0.000. The unsaturated primary tier (Tier P: valid both 1018 dates, F106/F129/F158 S/N at least 10, sharpness 0.35-1.10, both-epoch saturated fraction at most 0.2, F158 18.0-23.0) contains 639434 sources, of which 5388 fall in the frozen giant-branch colour box (F106-F158 0.15-0.70 and F129-F158 0.08-0.45), falling from about 4-5 percent of the tier at F158 18-19.5 to 0.2 percent at 22.5-23.0. The saturated-inclusive diagnostic tier contains 684534 sources and 14221 in the box, with the bright bins (F158 below 18) 97-100 percent saturated. The colour box captures 96-100 percent of colour-finite matched OGLE/EROS OSARG RGB/AGB controls but 0 percent of them enter Tier P, and 0.8 percent of RR Lyrae negatives fall in the box. Shifted-box, blue-mirror, radial and crowding controls are reported; no completeness correction is applied and no individual star is claimed as a new RGB/AGB object. The deliverable is a per-mag/per-colour count census with measured saturation and completeness caveats, not a pure giant sample."
claim_type: null-result
status: candidate
kind: lmc-rgb-agb-cmd-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  figure: findings/assets/roman-lmc-rgb-agb-cmd-census-measurement/cmd_overview.png
  figure_caption: "Left: Tier P unsaturated CMD (F106-F158 vs F158, 250000-source sample, red = frozen box). Right: Tier S parent and in-box counts per 0.5-mag bin (log scale); bright bins are almost entirely saturated."
  cutouts:
  - src: findings/assets/roman-lmc-rgb-agb-cmd-census-measurement/saturation_overview.png
    label: "Left: measured both-epoch unsaturated fraction vs mean 1018 F146 magnitude (common-valid sample). Right: Tier P box fraction vs F158 magnitude."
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
  dim: "1018 is F146-only (865 exposures); colours are program-1006 (visit 01001001 idx 047 pointing, lmcbe choice) joined on date-B sid as in lmcmira; colour completeness at S/N at least 10 is at least 0.997 for F158 at least 17.5 in common-valid"
- label: "Saturation (measured)"
  value: "Both-unsaturated fraction 0.000 at F146 below 17.5, 0.005 at 17.5-18.0, 0.804 at 18.0-18.5, at least 0.97 at 18.5-22.0"
  dim: "Per-star 1018 saturated-exposure fractions (lmcmira products, read-only); 1006 saturation is not directly flagged and is proxied by the 1018 cut plus F158 at least 18"
- label: "Tier P box counts"
  value: "5388 of 639434 in frozen box G; 4-5 percent at F158 18-19.5 falling to 0.2 percent at 22.5-23.0"
  dim: "Box: F106-F158 0.15-0.70 and F129-F158 0.08-0.45; lower-RGB/early-AGB indistinguishable in this CMD regime and reported together"
- label: "Tier S diagnostic counts"
  value: "14221 of 684534 in box G; F158 below 18 bins are 97-100 percent saturated"
  dim: "Bright upper-RGB/AGB catalogue counts with unreliable saturated fluxes; no star claimed from this tier"
- label: "OGLE positive/negative controls (common-matched)"
  value: "Box capture: OSARG RGB 97.2 percent, OSARG AGB 96.2 percent, RR Lyrae negative 0.8 percent; Tier P capture 0 percent for OSARG"
  dim: "1 arcsec offset-corrected matches; denominators per group in Evidence table"
- label: "Controls and annuli"
  value: "Shifted boxes and blue mirror in tables; descriptive annulus box fraction flat 0.71-0.91 percent within 0.42 deg"
  dim: "PR898 catalogue recovery 0.906-0.960 at true F146 20.25-23.75 (read-only caveat, not applied); crowding numbers are 1018 F146 catalogue-level and are not applied as a correction to the 1006 colour sample"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST). Epoch colours and saturation fractions are from earlier LMC/LMC-variable products in this repository, used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Measurement only: unsaturated CMD census counts with measured saturation limits; no new-object claim"
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order: step-zero audit, frozen-rule census, common-matched OGLE supplement (Amendment A1), figures and this entry, all from read-only earlier LMC products."
  data_inputs: "Read-only lmcmira epochs_all (positionally joined 1018 epoch means with per-star saturation fractions), read-only lmcvar colors.parquet (1006 eight-filter magnitudes and S/N by date-B sid), read-only lmcbe chosen pointing and sample audit, read-only OGLE/EROS/Gaia control table, and read-only PR898 crowding recovery tables."
---

## Evidence

Program 1018 has 865 exposures, all F146 (217 on 2026-11-17 and 648 on 2026-11-29/30; 101345 L4 catalogues in F146 and none in any other filter in the release index), centred near (80.35,-69.56). It therefore provides no colour on its own. Colours come from program 1006, which covers the same field in eight filters; the pointing used by the earlier LMC-variable and Be-colour work (visit 01001001, idx 047, centroid 0.0078 deg from the 1018 centre in that audit) supplies the eight-filter magnitudes joined on the date-B catalogue sid. Step zero (00_stepzero.py) was run before any CMD box was counted and is summarised here because it determines the scope: of 1861129 date-B reference rows, 815526 are positional common rows between the two 1018 dates and 745251 also have at least 150 valid date-A and 450 valid date-B epochs; after finite F106/F129/F158 at S/N at least 10 and the sharpness cut, the saturated-inclusive parent (Tier S) is 684534 sources. Colour completeness in the common-valid sample is at least 0.997 for F158 at least 17.5, so missing colours do not drive the results; the valid-epoch requirement is the faint-end selection and is reported in the cut flow without correction.

Saturation was measured, not assumed. Using the per-star fractions of saturated-flagged 1018 exposures from the earlier long-trend work (read-only), the both-epoch unsaturated (each at most 0.2) fraction in common-valid rows is 0.000 for mean F146 below 17.5, 0.005 at 17.5-18.0, 0.804 at 18.0-18.5 and at least 0.97 at 18.5-22.0. By F158 magnitude the same fraction is 0.000 at most 17.5, 0.035 at 17.5-18.0, 0.929 at 18.0-18.5 and at least 0.99 at 18.5-20.0. The catalogued giant population sits in the saturated regime: OGLE OSARG RGB and AGB controls matched at 1 arcsec (offset-corrected) have median F158 14.66 and 14.70 (q05-q95 about 13.8-15.7) and a both-unsaturated fraction of 0.000. This is the saturation lesson of the earlier Mira-like long-trend entry (PR 933 queue), re-measured here for the OSARG groups; the present census is distinct from that entry (which searched cross-epoch trends in a 55-star bright-red unsaturated parent and made no CMD census), from the single-band cluster-density entries (which state that 1018 alone has no colour and use magnitude proxies), and from the blue hot-star colour entry in the same field (which requires blue optical colours, disjoint from the red box here).

Rules were frozen in a dated file on 2026-12-12 before the CMD box was counted, after the step-zero aggregates above and Planck model colours (3500 K: F106-F158 +0.15 to +0.28 for Av 0-1; 4000 K: -0.01 to +0.13; 3000 K: +0.36 to +0.49). Amendment A1 (dated, descriptive only) added finer radial bins because the field extends only 0.422 deg from its centre, and a common-matched OGLE denominator because parent-matched OGLE counts collapse under validity cuts unrelated to colour. No box threshold was changed after counting.

## Measured

- **Frozen tiers and box.** Tier P (primary): common-valid, finite F106/F129/F158 at S/N at least 10, sharpness 0.35-1.10, per-star both-epoch saturated fraction at most 0.2, and F158 18.0-23.0: 639434 sources. Tier S (diagnostic): the same without the saturation cut and without the F158 boundary: 684534 sources. Frozen colour box G: F106-F158 0.15-0.70 and F129-F158 0.08-0.45, set from the OGLE control quantiles (RGB F106-F158 q05-q95 0.267-0.594; AGB 0.321-0.560) widened for fainter/reddened giants and Planck colours, not tuned on field counts. Tier P in box: 5388. Tier S in box: 14221. Per-mag Tier P counts:
- m_F158 18.0-18.5: parentP 22230, boxG 894 (0.040), saturated-either 0.000
- m_F158 18.5-19.0: parentP 24085, boxG 1235 (0.051), saturated-either 0.000
- m_F158 19.0-19.5: parentP 12992, boxG 515 (0.040), saturated-either 0.000
- m_F158 19.5-20.0: parentP 16683, boxG 403 (0.024), saturated-either 0.000
- m_F158 20.0-20.5: parentP 28852, boxG 438 (0.015), saturated-either 0.000
- m_F158 20.5-21.0: parentP 53411, boxG 516 (0.010), saturated-either 0.000
- m_F158 21.0-21.5: parentP 97278, boxG 547 (0.006), saturated-either 0.000
- m_F158 21.5-22.0: parentP 157207, boxG 493 (0.003), saturated-either 0.000
- m_F158 22.0-22.5: parentP 168029, boxG 244 (0.001), saturated-either 0.000
- m_F158 22.5-23.0: parentP 58667, boxG 103 (0.002), saturated-either 0.000
- **Bright saturated tier (diagnostic only).** Tier S bins below F158 18:
- m_F158 15.0-15.5: parentS 7, boxG 6 (0.857), saturated-either 1.000
- m_F158 15.5-16.0: parentS 716, boxG 619 (0.865), saturated-either 1.000
- m_F158 16.0-16.5: parentS 2150, boxG 1678 (0.780), saturated-either 1.000
- m_F158 16.5-17.0: parentS 3030, boxG 2216 (0.731), saturated-either 1.000
- m_F158 17.0-17.5: parentS 5001, boxG 2587 (0.517), saturated-either 1.000
- m_F158 17.5-18.0: parentS 6050, boxG 1434 (0.237), saturated-either 0.967
  At F158 15.5-17.5 most parent sources fall in the colour box, as expected for a giant-dominated bright end, but the saturated fraction is 1.000, so these are catalogue-source counts in the box with unreliable fluxes, not measured clean giants. No star from this tier is claimed.
- **Controls at the same cuts.** Tier P: boxG 5388, shift+0.30 1032, shift-0.30 11463, blue mirror 448885 (of 639434) Tier S: boxG 14221, shift+0.30 1194, shift-0.30 23099, blue mirror 467288 (of __NS__) The minus-shifted box (F106-F158 -0.15 to 0.40) contains more sources than the real box in both tiers and the blue mirror contains most of the field, so the box sits on a smooth locus tail: the counts are a defined colour/magnitude slice of the CMD (the deliverable table), with purity not claimed. The full CMD histogram per mag and colour bin is in the attached tables (cmd_counts_by_mag.csv).
- **OGLE controls.** Common-matched at 1 arcsec after per-group offset correction (offsets at most about 0.2 arcsec); box capture is among matched sources with both F106-F158 and F129-F158 finite:

| group | ext rows | matched common | both colours finite | frac in box G | in Tier P |
|---|---|---|---|---|---|
| OGLE3_OSARG_RGB | 3536 | 692 | 426 | 0.972 | 0 |
| OGLE3_OSARG_AGB | 3313 | 646 | 342 | 0.962 | 0 |
| EROS2_OSARG_RGB | 594 | 102 | 53 | 0.981 | 0 |
| EROS2_OSARG_AGB | 1177 | 162 | 47 | 1.000 | 0 |
| OGLE3_Mira | 142 | 24 | 4 | 0.250 | 0 |
| OGLE3_SRV | 895 | 124 | 15 | 0.667 | 0 |
| Gaia_LPV | 2867 | 446 | 163 | 0.822 | 3 |
| OGLE4_RRLYR_neg | 1894 | 397 | 391 | 0.008 | 372 |

  OSARG RGB/AGB colour capture is high (96-100 percent across OGLE3/EROS2) while Tier P capture is 0 of 692/646 matched: every matched OSARG control is saturated and/or brighter than the Tier P window. Mira colour-finite denominators are tiny (4 of 24 matched OGLE3 Mira have both colours finite), stated rather than hidden. The RR Lyrae negative control falls in the box at 0.8 percent (3/391). ParentS-matched counts (a stricter denominator) are in the attached tables and are likewise near zero for Tier P.
- **Radial comparison.** Frozen annuli about (80.347,-69.555) are reported in the attached tables: 631185 of 639434 Tier P sources lie within 0.4 deg (field maximum radius 0.422 deg), so the frozen outer annuli are empty by geometry. Descriptive finer bins (Amendment A1): r_lt0.15: 1766/193407 = 0.0091; r_0.15_0.25: 1427/201729 = 0.0071; r_0.25_0.35: 1544/169944 = 0.0091; r_gt0.35: 651/74354 = 0.0088 The in-box fraction is flat across the field; approximate grid-hull surface densities are in the tables and are labelled approximate (detector gaps inflate hull area).
- **Crowding caveat (read-only).** PR898 catalogue recovery 0.906-0.960 at true F146 20.25-23.75 (read-only caveat, not applied). At the Tier P magnitudes (F158 18-23, roughly F146 18-23 for these colours) the cited catalogue-level recovery is of order 0.91-0.96, a few-percent caveat scale; it does not correct the colour-selected counts here, whose dominant limitation is saturation at the bright end and box incompleteness for warmer lower-RGB stars (Planck 4000 K colours lie below the box lower bound) at the faint end. No pixel-level completeness for the colour sample was measured.

## Inferred

The defensible measurement is narrow. In the unsaturated window F158 18-23, the frozen red giant-branch box contains 5388 catalogue sources (0.84 percent of Tier P overall), concentrated at the bright end of the window (18-19.5) and thinning faintward, which is the expected behaviour of a red-edge box applied to a warming lower giant branch plus a declining red-source fraction; the attached per-colour-bin histogram, not the single box total, is the census product. Above the window, the same box contains 8540 saturated-tier sources at F158 below 18 (sums of the bins listed under Measured) whose colours are consistent with the OGLE giant quantiles but whose fluxes are saturated in essentially every 1018 exposure, so the upper RGB/AGB census in these catalogues is a saturated diagnostic count, not a clean measurement. A reader must not convert either tier count into a total LMC RGB/AGB population without the stated saturation, colour-completeness and box-incompleteness caveats, and must not split Tier P into pure RGB versus pure AGB: in this CMD regime lower-RGB and early-AGB stars overlap.

## Confidence

High confidence in the audit numbers (direct counts: saturation fractions per mag bin, colour completeness, cut flow) and in the zero Tier P capture of matched OSARG controls (0/692 and 0/646, with 0.000 both-unsaturated fractions). Moderate confidence in the colour-box capture fractions for bright giants (96-100 percent, but colour-finite denominators exclude the reddest/mismatched controls, most starkly for Miras). Low confidence in any purity interpretation of the faint Tier P box counts, by design: shifted and blue controls show the box is a locus slice, and Planck colours show warmer lower-RGB stars fall below it. No uncertainty beyond counting statistics is claimed for the census tables; Poisson errors on the smallest bins are available from the counts themselves.

## Left out

- Upper RGB tip, most AGB stars and all Miras as clean measurements: they are saturated in 1018 (and very likely in the 1006 colour exposures, for which no saturation flag exists in the used product). Wing pixel photometry was not performed and no saturated star is named.
- Sources outside common-valid (no valid epoch mean in both 1018 dates, or failing S/N/sharpness): counted in the cut flow, not in either tier denominator. The field outside the 1018 footprint (1006-only area in the lmcbe sample, 1.84M rows) is not censused here because the brief restricts colours to the 1018 footprint.
- F158 above 23.0 in Tier P and any colour box variation after freezing: the frozen window and box are retained; the full histogram tables let a reader apply other slices descriptively.
- Pixel verification and latent-image tests: not applicable to a catalogue-level census with no individual claims (multi-epoch medians over at least 150 and 450 exposures); nearest-neighbour distances are tabulated per bin instead.
- Skydex/TNS/SIMBAD per-source checks: not run, because no individual sources are claimed. OGLE/EROS/Gaia group matches above are the known-object control.

## Open questions

- Can unsaturated short-exposure or wing-only photometry in programs 1006/1018 recover fluxes for the F158 13-17 giant population well enough to census the upper RGB/AGB, given that both-epoch unsaturated fractions are 0.000 there in the current catalogues?
- What is the field-specific F158 magnitude of the RGB tip in these data (the OGLE bright quantiles suggest q05 about 13.8-14.1, but the tip itself is saturated), and can a tip estimate be made from the Tier S colour counts alone?
- Would a mag-dependent (branch-following) colour box, frozen before counting on a future release, separate lower-RGB from reddened main-sequence contaminants at F158 20-23 better than the single frozen box used here?

## Reproduce

The attached code bundle contains the dated frozen rules with Amendment A1, the step-zero audit, the frozen census with shifted/blue controls and annuli, the common-matched OGLE supplement, figures, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle.
