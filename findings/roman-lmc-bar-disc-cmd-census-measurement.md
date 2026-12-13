---
id: roman-lmc-bar-disc-cmd-census-measurement
name: "Roman commissioning LMC field (1018/1006): bar-vs-disc density and CMD slice census within one field, with footprint limits"
short_description: "LMC bar-vs-disc slice census (1018/1006): HB fraction equal bar vs rotated; other differences footprint-confounded"
claim: "A catalogue-level bar-versus-disc census was measured in the Roman LMC field (program 1018 F146 plus program 1006 colours) with geometry and boxes frozen on 2026-12-12 before any regional CMD count, reusing read-only the whole-field RGB box G of the earlier RGB/AGB census and the HB box H and red-edge partition of the earlier HB census. Only the unsaturated Tier P is claimed (both-epoch saturated fraction at most 0.2 and F158 18-23; 1018 saturates brightward of about F158 17.5-18). The operational central-bar ellipse (centre (80.8958,-69.7561), PA 121.26 deg, q 0.54, semimajor 0.35 deg; literature full semimajor 2.46 deg exceeds this field) contains 151932 Tier P sources at a hull-approximate density of 1913501 per deg2, against 72789 and 1316257 per deg2 in the same ellipse rotated by 90 deg (density ratio 1.45, formal Poisson z on the log ratio 83; hull areas are approximate and the footprint truncates both ellipses). The HB fraction in its magnitude window does not differ: 0.8372 in the bar ellipse versus 0.8338 in the rotated ellipse (difference +0.0034, z=0.76), and 0.8338 versus 0.8332 within the only informative matched annulus (r 0.15-0.30 deg, z=0.12). The G and red-clump-like slice fractions are formally lower in the bar ellipse (G 0.0147 versus 0.0211, z=-10.3; RC-core slice 0.4169 versus 0.5352, z=-14.7), but these slices are impure near-IR locus slices with strong radial and per-detector trends, the SE half of the bar ellipse contains 1 Tier P source, three azimuth sectors about the centre are empty in the footprint, and a +45 deg rotated ellipse has a higher hull density than the bar ellipse. The density and non-HB slice differences are therefore reported as within-footprint measurements with footprint/radial limits, not as a detected bar population excess or deficit. No individual star is claimed as new."
claim_type: null-result
status: candidate
kind: lmc-bar-disc-cmd-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  figure: findings/assets/roman-lmc-bar-disc-cmd-census-measurement/map_cmd_overview.png
  figure_caption: "Left: Tier P unsaturated CMD (F106-F158 vs F158, 250000-source sample; red = RGB box G from the earlier RGB/AGB census, cyan = HB box H from the earlier HB census, orange dashed = RC-core slice frozen here). Right: Tier P sky density about the adopted LMC centre (80.8958,-69.7561); red = operational bar ellipse (PA 121.26 deg, a=0.35 deg, q=0.54), cyan = same ellipse rotated +90 deg. Both ellipses run into empty sky east/south-east of the centre: the footprint is truncated there."
  cutouts:
  - src: findings/assets/roman-lmc-bar-disc-cmd-census-measurement/regional_fractions.png
    label: "Left: bar versus rotated-ellipse fractions for G, H, H-rededge and the RC-core slice (Tier P denominators per box). Right: G and RC-core fractions versus circular annulus about the LMC centre, showing the strong radial trends that dominate the slice fractions."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: "Geometry (frozen, literature provenance)"
  value: "Centre (80.8958,-69.7561); bar PA 121.26 deg, q 0.54 (literature); operational a=0.35 deg (full literature a=2.46 deg exceeds field)"
  dim: "PA/q/semimajor 2.13 kpc from Jimenez-Arranz et al. 2024 Gaia DR3 red-clump aggregate; centre consistent with the in-repo (80.9,-69.75) aggregate. Step-zero second moments (PA 7-18 deg) are footprint-dominated and were not adopted. The literature bar offset (0.76 kpc) is not modelled (stated limit)."
- label: "Bar vs rotated ellipse, Tier P H fraction"
  value: "H in-window 0.8372 (bar) vs 0.8338 (rot90), diff +0.0034, z=0.76"
  dim: "No HB-fraction bar excess in this field; matched-annulus (r 0.15-0.30) diff z=0.12. Denominators and all regions are in the attached regional table."
- label: "Density (hull-approximate, footprint-truncated)"
  value: "Bar 1913501/deg2 vs rot90 1316257/deg2 (ratio 1.45); rot45 2329866/deg2"
  dim: "Projected grid-hull areas (detector gaps inflate area; labelled approximate). SE half of the bar ellipse has 1 Tier P source; sectors 045-180 deg about the centre are empty. Density asymmetry is footprint/gradient dominated."
- label: "G and RC-like slice fractions (impure, radial trends)"
  value: "G 0.0147 vs 0.0211 (z=-10.3); RC-core 0.4169 vs 0.5352 (z=-14.7)"
  dim: "Formal z values are counting statistics only. G fraction falls from 0.0252 (r<0.15) to 0.0052 (r 0.30-0.45) about the centre and RC-core from 0.618 to about 0.34-0.41; per-detector G fractions span 0.003-0.023. Not interpreted as a bar deficit."
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST). Epoch colours and saturation fractions are from earlier LMC/LMC-variable and whole-field CMD census products in this repository, used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Measurement only: within-one-field bar-vs-disc slice fractions/densities with footprint limits; no new-object claim"
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order: step-zero density audit, dated frozen rules, frozen regional census, radial-matched descriptive diagnostic (Amendment A1), figures and this entry, all from read-only earlier LMC products."
  data_inputs: "Read-only earlier RGB/AGB census matched_all (lmcmira positional 1018 epoch means with per-star saturation fractions positional-joined to lmcvar 1006 eight-filter colours on date-B sid), read-only lmcbe chosen pointing via that product, read-only saturation tables from the earlier RGB/AGB and HB censuses, and read-only PR898 crowding recovery tables (caveat scale only)."
---

## Evidence

Program 1018 has 865 exposures, all F146, and gives no colour alone; colours come from program 1006 (visit 01001001 idx 047). The matched flow is reused read-only from the earlier RGB/AGB census (1861129 date-B rows, 815526 common, 745251 common-valid, Tier P parent 639434 and Tier S parent 684535; step-zero reproduced here). Rules were frozen in a dated file on 2026-12-12 before any regional CMD box was counted, after a step-zero that used only parent positions/densities and the prior saturation tables. Saturation is the governing limit: the both-epoch unsaturated fraction is 0.000 below mean F146 17.5 and 0.005 at 17.5-18.0 in the earlier census, and by F158 magnitude 0.035 at 17.5-18.0, 0.929 at 18.0-18.5 and 0.993-0.996 at 18.5-20.5. Only unsaturated Tier P (per-star both-epoch saturated fraction at most 0.2, F158 18-23) is used for any claim here; Tier S is reported diagnostically with its saturated fractions (in the RGB box G the Tier S saturated-either fraction is 0.616, which is why no bright/Tier S count is claimed).

Geometry provenance is stated in the frozen rules. The centre (80.8958,-69.7561) is the standard aggregate centre, consistent with the (80.9,-69.75) centre already used in this repository. The bar position angle (121.26 deg east of north), axis ratio (0.54) and semimajor axis (2.13 kpc) are the Jimenez-Arranz et al. 2024 Gaia DR3 red-clump aggregate. At DM 18.48 that semimajor axis is 2.46 deg and contains the whole field, so the frozen operational ellipse uses a=0.35 deg at the literature PA/q and is labelled operational, not the full bar. Step-zero second moments of the field positions (PA 7-18 deg) are footprint-dominated and were not adopted. The literature bar offset from the disc centre (0.76 kpc) is not modelled. Three limits of this one field dominate the interpretation and are visible in the map figure: the footprint lies almost entirely north-west of the adopted centre along the bar axis (the SE half of the bar ellipse contains 1 Tier P source), azimuth sectors 045-180 deg about the centre at r 0.15-0.60 deg are empty, and the rotated ellipse is empty beyond r 0.30 deg. Boxes are read-only reuse: G is the earlier RGB/AGB census red box (F106-F158 0.15-0.70, F129-F158 0.08-0.45), H is the earlier HB census box (F158 18.5-20.5, F106-F158 -0.65..+0.15, F129-F158 -0.38..+0.10) with its frozen red-edge partition, and the RC-core slice (F158 18.0-19.0, F106-F158 0.05-0.35, F129-F158 0.00-0.25) is an operational slice frozen before counting. None of these near-IR slices is pure (the earlier censuses quantified the locus overlap); they are measured as defined slices, not converted into pure RGB, HB or red-clump populations. This entry is distinct from the two whole-field censuses (no regions), from single-band cluster-density entries (no colour, and the bar gradient appears there only as a control caveat), and from barred-galaxy morphology work in other fields.

## Measured

- **Primary regions (Tier P).**
- **Bar ellipse (PA121.26, a=0.35, q=0.54, C_lit):** parentP 151932, hull area 0.079 deg2 (approx), density 1913501/deg2, G 2240 (0.0147), H 19294/23046 (0.8372), H-rededge 8872 (0.3850), RC-core 5267/12635 (0.4169)
- **Rotated +90 ellipse (PA211.26):** parentP 72789, hull area 0.055 deg2 (approx), density 1316257/deg2, G 1533 (0.0211), H 8414/10091 (0.8338), H-rededge 4365 (0.4326), RC-core 2911/5439 (0.5352)
- **Rotated +45 ellipse (PA166.26):** parentP 157033, hull area 0.067 deg2 (approx), density 2329866/deg2, G 2274 (0.0145), H 18925/22576 (0.8383), H-rededge 8473 (0.3753), RC-core 5188/12592 (0.4120)
- **Whole field:** parentP 639434, hull area 0.313 deg2 (approx), density 2040964/deg2, G 5388 (0.0084), H 70931/82613 (0.8586), H-rededge 31933 (0.3865), RC-core 17670/46315 (0.3815)
  The bar-versus-rotated density ratio is 1.45 on hull-approximate areas, but the +45 deg rotated ellipse density (2329866/deg2) exceeds the bar density, and circular-annulus densities about the centre rise outward (below), so the density asymmetry follows the field interior/gradient rather than the bar PA uniquely. Hull areas are in projected coordinates here (the earlier censuses' RA/Dec hull areas overstate sky area by 1/cos(dec) and were labelled approximate); gaps still inflate them.
- **Population-slice fractions, bar versus rotated.** G: 0.0147 versus 0.0211 (diff -0.0063, z=-10.3); H in-window: 0.8372 versus 0.8338 (diff +0.0034, z=0.76); H-rededge: 0.3850 versus 0.4326 (z=-8.1); RC-core in-window: 0.4169 versus 0.5352 (diff -0.1184, z=-14.7). The z values are binomial counting errors only, before the footprint, radial, magnitude-mix and per-detector systematics below.
- **Radial-matched descriptive diagnostic (Amendment A1, after the primary census).** Within r 0.15-0.30 deg about the centre — the only annulus where both ellipses are populated beyond the identical central circle — H is 0.8338 (bar) versus 0.8332 (rotated), z=0.12, while G is 0.0155 versus 0.0203 (z=-7.0) and RC-core 0.4099 versus 0.5189 (z=-12.2). The bar and rotated segments in that annulus are different azimuths (north-west versus south-west) on different detector tiles, so this does not isolate a bar effect either.
- **Disc annuli about the centre (Tier P).**
- circann_lit_r0_015: parentP 11637, density 676570/deg2, G fraction 0.0252, H in-window 0.8370, RC-core 0.6176
- circann_lit_r015_030: parentP 161015, density 1970808/deg2, G fraction 0.0133, H in-window 0.8426, RC-core 0.3966
- circann_lit_r030_045: parentP 245313, density 2123922/deg2, G fraction 0.0052, H in-window 0.8587, RC-core 0.3425
- circann_lit_r045_060: parentP 198955, density 2225447/deg2, G fraction 0.0077, H in-window 0.8720, RC-core 0.4087
- circann_lit_r_gt060: parentP 22514, density 2369895/deg2, G fraction 0.0064, H in-window 0.9060, RC-core 0.3575
  Formal chi-square tests against a constant fraction reject constancy for G, RC-core and (weakly, in absolute terms) H across annuli and sectors; the tables give the values and they are labelled deviation diagnostics because magnitude mix, crowding and footprint coverage differ per bin. Per-detector G fractions span 0.003-0.023, and the two centre detectors contribute most of both ellipses (one lies in both ellipses entirely), which is the tile-level expression of the same confounding.
- **Controls (whole field, Tier P).** G 5388 (shift +0.30: 1032, shift -0.30: 11463); H 70931 (shift +0.30: 57482, shift -0.30: 25509, magnitude-shift +2: 461581, red mirror: 2053); RC-core 17670. Tier S diagnostic totals are in the tables with saturated fractions and are not claimed. No completeness correction is applied; the PR898 catalogue recovery (0.906-0.960 at true F146 20.25-23.75, read-only) is a caveat scale for the 1018 sample, not a correction to these 1006-colour slices.

## Inferred

The defensible result is narrow and mostly a limit. Within this single field, the HB-box fraction does not differ between the operational bar ellipse and its 90-degree rotated control, overall or in the one matched annulus, so there is no measured HB-slice bar excess here. The parent-source density is higher inside the bar ellipse than inside the rotated ellipse on hull-approximate areas, but a +45 degree ellipse is denser still, densities rise away from the adopted centre toward the field interior, the SE bar half is essentially unsampled, and three sectors are empty: the asymmetry is a footprint/gradient effect at the level this field can measure, not a bar density measurement. The G and red-clump-like slice fractions are formally lower in the bar ellipse, but they are impure slices whose fractions move by factors of several with radius and by detector tile, so a bar population deficit is not established; at most, this field rules out a large HB-slice bar excess (the in-window H difference is +0.0034 +- 0.0044 counting error, before systematics that are larger). A decisive bar-versus-disc test needs a field (or mosaic) that samples both bar arms and the rotated control at matched radius and detector coverage, which 1018/1006 does not.

## Confidence

High confidence in the counting (cut flow reproduced, boxes exactly as frozen, denominators tabulated per region) and in the saturation tier rule (measured fractions above; Tier S G counts are majority-saturated and are not claimed). High confidence that the H bar-versus-rotated difference is small compared with the G/RC formal differences. Low confidence in any bar interpretation of the density ratio or the G/RC differences, by design of the geometry: truncated ellipses, empty sectors, radial trends and per-detector variation are all measured and tabulated, and they are larger than the formal errors. No uncertainty beyond counting statistics is claimed for the regional tables; Poisson/binomial errors can be derived from the counts.

## Left out

- The full literature bar (semimajor 2.46 deg, offset 0.76 kpc from the disc centre): outside this field and not modelled; the operational a=0.35 deg ellipse is a central-region slice at the literature PA/q, labelled as such.
- Pure RGB, HB or red-clump populations: not achievable with these near-IR boxes alone (locus overlap quantified in the earlier whole-field censuses); G/H/RC-core are defined slices.
- Bright populations at F158 below 18: saturated in 1018 (both-unsaturated 0.035 at 17.5-18.0 by F158); Tier S tables are diagnostic only.
- A matched-coverage bar/disc comparison: impossible in this footprint (SE bar half: 1 source; rot90 empty at r>0.30 deg; sectors 045-180 deg empty); stated as the main limit, not hidden.
- Pixel verification and latent-image tests: not applicable to a catalogue-level census with no individual claims (multi-epoch medians over at least 150 and 450 exposures). No per-source Skydex/TNS/SIMBAD checks: no sources are claimed.

## Open questions

- What do G/H/RC slice fractions and parent density look like in a mosaic that covers both bar arms and the rotated control at matched radius (the test this field cannot make)?
- How much of the radial G/RC fraction trend about the centre is magnitude-mix/crowding (completeness by magnitude and detector) rather than stellar population, if matched per magnitude bin per region?
- Does the small H fraction variation across annuli/sectors persist after matching magnitude mix, or is it the same footprint effect seen in G/RC?

## Reproduce

The attached code bundle contains the dated frozen rules (with Amendment A1), the step-zero density audit, the frozen regional census, the radial-matched descriptive diagnostic, figures, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle.
