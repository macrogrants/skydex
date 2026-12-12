"""Build Skydex limits entry + tables bundle for muse_ucdvar."""
import os
import pandas as pd

ROOT = "."; OUT = f"{ROOT}/work/muse_ucdvar/results"
SKY = f"{ROOT}/skydex/muse_ucdvar/roman-ucd-candidate-variability-search-limits"
os.makedirs(SKY, exist_ok=True)

# ---- tables.txt bundle ----
parts = []
def bundle(name, df):
    parts.append(f"### {name}\n" + df.to_csv(index=False))
tg = pd.read_csv(f"{OUT}/targets.csv"); bundle("targets.csv", tg)
pts = pd.read_csv(f"{OUT}/per_target_summary.csv"); bundle("per_target_summary.csv", pts)
fs = pd.read_csv(f"{OUT}/filter_stats.csv"); bundle("filter_stats_screen_passers_only.csv", fs[fs.screen])
ens = pd.read_csv(f"{OUT}/ucd_ensemble_stats.csv")
eg = ens.groupby(["field", "tier", "filt"]).agg(n=("screen", "size"), p=("screen", "sum"), rate=("screen", "mean")).reset_index()
bundle("ucd_ensemble_by_field_filt.csv", eg)
inj = pd.read_csv(f"{OUT}/injection_summary.csv"); bundle("injection_summary.csv", inj)
vet = pd.read_csv(f"{OUT}/vet_pixel.csv"); bundle("vet_pixel.csv", vet)
lat = pd.read_csv(f"{OUT}/vet_latent.csv"); bundle("vet_latent.csv", lat)
rat = pd.read_csv(f"{OUT}/kepler_epoch_ratios.csv"); bundle("kepler_epoch_ratios.csv", rat)
scr = pd.read_csv(f"{OUT}/epoch_scrambles.csv"); bundle("epoch_scrambles.csv", scr)
open(f"{SKY}/tables.txt", "w").write("\n".join(parts))
print("tables.txt bytes:", os.path.getsize(f"{SKY}/tables.txt"))

entry = """---
id: roman-ucd-candidate-variability-search-limits
name: 'Roman commissioning images: multi-epoch variability search of ultracool-dwarf candidates from the pm/ucd lists, and its limits'
short_description: 'No claim-ready variable among 348 pm/ucd dwarf candidates in repeat Roman epochs; per-tier limits and systematics stated'
claim: 'A frozen multi-epoch variability search was applied to the ultracool-dwarf candidate lists of the earlier ucd search (146 unpublished objects including one known T7 control; treated here only as a target list, not re-claimed) and of the pm searches in program 1087 Kepler (177 ultracool-dwarf candidates), program 1049 COSMOS (9 UCD/T rows) and program 1062 EDFS (15 supplementary pm rows), using only Roman Level-4 catalogue fluxes at the catalogue positions in repeat exposures. No object passes the frozen claim-ready rules in any tier. Tier A1 (EDFS 1062, two dates 12 days apart, six filters, 35 rows) has no passer except the known T7 control in F062, whose F062 detections are mismatched faint sources 0.8 arcsec away; its other five filters are constant within about 2 to 5 per cent. Tier A2 (s1020_p04, two dates, 10 rows) has no passer among 9 tested. Tier A3 (NEP, 9 unique objects) and the s1020_p09 to p12 single-visit fields are untestable at the frozen n>=3 points per filter (at most 2 per filter). Tier A5 (COSMOS 1049, three dates over 45 days, F062+F158, 9 rows) has no passer. The Kepler F146 tier and the supplementary EDFS-pm tier are dominated by per-visit flux systematics: in Kepler, 10 of 38 testable ultracool candidates and 14 of 45 disc-dwarf controls pass the same screen, epoch-flux ratios have median 1.27 with 65 per cent outside plus or minus 15 per cent, and neighbouring field sources show the same factor 2 to 6 visit-to-visit ratios, so no Kepler variability claim is possible from these catalogue fluxes. In EDFS-pm F062 all 14 testable rows are 11 to 24 per cent brighter in epoch 1 (median plus 16 per cent), matching a 22.6 per cent ensemble pass rate in that filter. Two single-visit (Tier B) screen passers are not claim-ready: one is a catalogue artefact (pixel flux normal where the catalogue dips) and one is a within-visit dip whose field ensemble fails the same screen at 12 to 15 per cent in the same filters. Injected 20 per cent box steps are recovered by the frozen screen in 48 per cent of control-curve trials and 10 per cent sinusoids in 1 to 16 per cent depending on period, so the search is sensitive only to large (roughly 20 per cent and up) changes, and only in the tiers without the systematics above.'
claim_type: null-result
status: candidate
kind: ucd-variability-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-ucd-candidate-variability-search-limits/b1_passers_lc.png
    label: 'Left: the one two-filter single-visit screen passer (RUC J151649.6-033615.7, s1020_p00) — F129 and F158 L4 fluxes against minutes; the third exposure of each filter sequence (_0003) is depressed, in pixels as in the catalogue, but 12 to 15 per cent of same-field ensemble stars fail the same screen in these filters. Right: RUC J222636.4-082550.3 F158 — the catalogue dip in exposure _0002 is not in the pixels (aperture flux normal), so this passer is a catalogue artefact.'
  - src: findings/assets/roman-ucd-candidate-variability-search-limits/kepler_epoch_ratios.png
    label: 'Kepler program 1087 F146 epoch1/epoch0 weighted-mean flux ratios for the 37 objects (ultracool candidates and disc-dwarf controls) with at least 3 points in 2 epochs. The two visit clusters (2026-10-09/10 and 2026-11-03) do not share a flux scale at the 15 per cent level: median ratio 1.27, 65 per cent outside the grey 15 per cent band, 27 per cent above a factor 2.'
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
- Roman WFI program 1020
- Roman WFI programs 1012 and 1015
- Roman WFI program 1049
- Roman WFI program 1087
summary_rows:
- label: Targets searched (frozen rows)
  value: 348 rows (256 pm/ucd rows in multi-date tiers incl. controls counted separately)
  dim: 'A1 35, A2 10, A3 10 rows/9 objects, A4 177, A5 9, A6 15, B1 92; known T7 control included in A1'
- label: Testable at frozen n>=3 per filter
  value: 'A1 35/35, A2 9/10, A3 0/9, A4 38/177, A5 9/9, A6 15/15, B1 53/92 targets'
  dim: 'Kepler coverage is mostly 2 exposures in one visit cluster; NEP and s1020_p09-p12 have at most 2 exposures per filter'
- label: Screen passers (targets)
  value: 'A1 1 (known T7, F062 mismatch), A4 10, A6 6 (all F062), B1 2; A2/A3/A5 0'
  dim: 'Controls: Kepler disc 14/45 tested, COSMOS non-UCD 2/67, UCD-field ensembles 0.1 to 22.6 per cent per filter test'
- label: Claim-ready variables
  value: 0 in all tiers
  dim: 'frozen rules: >1 filter or split-half, epoch-scramble p<0.01, ensemble rate <1 per cent, pixel and latent checks'
- label: Injection recovery (174 control curves)
  value: 'box +/-20%: 48%; sinusoid 20% amp: 29-49%; 10% amp: 1-16%; 5%: 0%'
  dim: 'periods 0.5/5/30 d; sensitivity is to roughly 20 per cent and larger changes, tier systematics permitting'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062, 1020, 1012, 1015, 1049 and 1087; data processed and served by the Roman Science Operations Center at STScI (MAST). Target lists: the ucd search candidates_b1 table and the pm search candidate tables (unpublished/preliminary, used read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062, 1020, 1012, 1015, 1049, 1087
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No claim-ready variable; 20% box steps recovered 48%, 10% sinusoids 1-16%
  plot:
    mode: line
    x_label: Injected fractional semi-amplitude (sinusoid, P=30 d)
    y_label: Fraction passing the frozen screen (174 control curves)
    y_ref: 0.5
    series:
    - label: "Sinusoid injections (P=30 d)"
      color: "#257de0"
      points:
      - [0.05, 0.0, 0.0]
      - [0.10, 0.161, 0.0]
      - [0.20, 0.494, 0.0]
      - [0.40, 0.718, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the light curves and tables from the read-only pm/ucd L4 products and the public bucket.'
  data_inputs: 'Read-only L4 detection tables from work/ucd and work/pm in the project repository (aggregated from the public Roman bucket); L2 pixel spot-checks by HTTP range reads from the public bucket (nothing kept); Skydex index in this repository'
---

## Evidence

The starting lists are the ucd search candidate table (147 rows, 146 unique objects, one known T7 dwarf WISEA J035231.80-491059.4 as control; that batch is paused and unpublished, so its members are treated here only as targets and are not claimed as dwarfs by this entry), the pm Kepler table (program 1087; class ultracool dwarf candidate, 177 rows; that list is preliminary), the pm COSMOS table (program 1049; UCD/T-dwarf rows, 9) and the pm EDFS table (program 1062; 15 rows, supplementary). The Kepler magnitude window inherited from the pm search is blind to white dwarfs hotter than about 10,000 K; that does not affect ultracool targets but the disc-dwarf control ensemble inherits the same window. Rules were frozen in a dated file before any flux was measured: tiers, epoch sets from the exposure indexes, 1.0 arcsec matching to Level-4 psf_flux, no image_flags cut (the OTHER_BAD_PIXEL bit 30 fraction was measured instead: 8.7 per cent of matched points, 10.2 per cent of S/N>=10 points; DO_NOT_USE bit 0: 0.0 per cent), a constant-flux chi-square on per-epoch weighted means per filter (screen: p<1e-4 and epoch-to-epoch range >=15 per cent of the median flux, at least 3 points in at least 2 epochs; single-visit tier: p<1e-4, point range >=20 per cent, at least two 3.5-sigma deviants), and claim-ready rules requiring a second filter or a split-half replication, an epoch-scramble p<0.01, an ensemble pass rate below 1 per cent, and pixel plus latent-predecessor checks. Match verification: the separation function on the known T7 pair gives 2.13 arcsec (catalogue epoch about 10 years before Roman at 131 mas/yr, allowed 5 arcsec for that check); median matched separations are 0.003 to 0.012 arcsec per tier (Kepler 0.004 arcsec); the T7 control is constant within about 2 per cent in F106/F129/F158/F184 between the two EFS dates, while its F129 median flux differs by 0.47 mag from the ucd table value (other filters agree within 0.05 mag) — the internal consistency, not that table value, is what the test uses.

## Measured

- **Tier A1, EDFS 1062 (35 rows, 2026-09-29 and 2026-10-11, six filters).** All 35 testable. One screen pass: the known T7 control in F062 only, where its matched detections are 0.81 to 0.87 arcsec from the catalogue position with fluxes 49 to 188 nJy varying between exposures — mismatched faint sources where the T7 is essentially undetected in F062, not variability of the dwarf. No other target passes in any filter. The same-field ensemble (master-catalogue stars matched in F129 magnitude, identical code) passes at 22.6 per cent of filter tests in F062 and 3.4 to 4.4 per cent in F087 to F184, so even the non-F062 screen is systematics-limited at the 15 per cent amplitude level for bright formal errors.
- **Tier A2, s1020_p04 (10 rows, 2026-10-24 and 2026-11-01).** 9 testable, 0 pass. Ensemble pass rate 2.3 per cent of filter tests (1.2 to 3.3 per cent per filter).
- **Tier A3, NEP (10 rows, 9 unique objects after a 0.007 arcsec cross-field position merge, 2026-10-25 and 2026-10-30).** At most 2 matched points per filter per target, below the frozen n>=3, so 0 testable. This is an insufficiency statement, not a non-variability statement. The NEP ensemble itself passes at 0.9 to 1.4 per cent per filter test.
- **Tier A4, Kepler 1087 F146 (177 rows).** Only 38 targets have at least 3 matched points (most have exactly 2 exposures, in one visit cluster); 14 targets (37 with controls) have 2 epochs. Ten of the 38 pass the screen, against 14 of 45 testable disc-dwarf controls passing identically. Epoch ratios (2026-11-03 cluster over 2026-10-09/10) have median 1.27, 65 per cent outside plus or minus 15 per cent and 27 per cent above a factor 2, for targets and controls alike. Field neighbours of a passer show the same factor 2 to 6 ratios between the two visit exposures, and for one exposure the local programme parquet matches the public bucket catalogue exactly, so the scale inconsistency sits in the released Level-4 fluxes between visits (detector-pair dependent), not in the local copies. Epoch scrambles of the passers give p=0.31 to 0.67. No Kepler claim is possible; within-visit pairs (n=2) cannot test variability either.
- **Tier A5, COSMOS 1049 (9 rows, 2026-10-24, 2026-11-12, 2026-12-08; F062+F158).** All 9 testable, 0 pass. Non-UCD pm rows as controls: 2 of 67 pass (both F062, amplitudes 0.15 and 0.18).
- **Tier A6, EDFS pm supplementary (15 rows, same 1062 dates).** Six pass, all in F062 only, all brighter in epoch 1: every testable row has an F062 epoch ratio of 1.11 to 1.24 (median 1.164), while F087 to F184 ratios are 0.90 to 1.12 (medians 1.00 to 1.02). A field-wide F062 epoch offset in the pm detection magnitudes, consistent with the 22.6 per cent A1-field ensemble rate in F062. Epoch scrambles p=0.016 to 0.060 fail the frozen 0.01. Pixel aperture photometry of one passer confirms the plus 20 per cent F062 pixel increase — a real flux-scale offset in the images between dates, present for the whole field, not a property of the individual objects. The six passers are exactly the rows already in the published EDFS proper-motion entry (Skydex index, 0.0 arcsec); no new position is claimed here.
- **Tier B, single-visit s1020 fields (92 rows).** 53 testable (p09 to p12 have at most 2 exposures per filter and are untestable). Two passers: RUC J222636.4-082550.3 (s1020_p07, F158) is a catalogue artefact — the dip exposure shows normal pixel aperture flux (933 nJy against 959 and 472 to 581 in neighbours) where the catalogue gives 154 nJy at 0.40 arcsec separation. RUC J151649.6-033615.7 (s1020_p00, F129 and F158) shows a genuine pixel dip in the _0003 exposures of several filters, but same-field ensemble stars fail the identical screen at 15.3 per cent in F129 and 14.0 per cent in F158, so it is not claim-ready under the frozen ensemble rule and is left unresolved. Latent-predecessor checks (same detector pixel in the two preceding exposures, Level-4 catalogues from the bucket) on both passers and on one Kepler and one A6 representative: no saturated or bright predecessor within 6 pixels in any checked pair (the only within-6-pixel sources are the targets themselves at AB 22 to 23 in repeat exposures). Known-object bycatch (read-only tables, 2026-12-12): SIMBAD within 5 arcsec is none for both Tier B passers (ucd novelty table, which also reports no Gaia DR3, CatWISE, Euclid coverage, VizieR-list or ultracoolsheet counterpart, and no Skydex-index row within 10 arcsec); the Kepler representative passer has a CatWISE proper-motion counterpart and an USNO-B row in the pm known-object table; VSX was not queried (no bycatch table on disk) and is recorded as not checked. Nothing has been sent to any variable-star index.

## Inferred

Sensitivity from injections into 174 control light curves through the identical screen: box steps of plus or minus 20 per cent after the first epoch are recovered in 48 per cent of trials, plus or minus 10 per cent in 0 per cent; sinusoids of 20 per cent semi-amplitude are recovered in 29 to 49 per cent (periods 5, 0.5 and 30 d), 10 per cent in 1 to 16 per cent, 5 per cent in 0 per cent. Combined with the ensemble rates, the defensible limits are: in EDFS 1062 (non-F062), s1020_p04 and COSMOS, no epoch-to-epoch changes above roughly 20 to 50 per cent (12 d, 8 d and 45 d baselines respectively) beyond systematics, with the screen returning zero new passers; in F062 in EDFS a field-wide plus 16 per cent epoch offset must be removed before any per-object statement below about 25 per cent is possible. For Kepler F146 across the two visit clusters, and for NEP and s1020_p09 to p12 at n=2 per filter, these catalogue data support no variability limit at all. Within single visits (Tier B fields with 4 exposures per filter), the screen plus pixel check excludes catalogue-level dips except for the one unresolved p00 case above.

## Confidence

High confidence in the negative claim-ready verdict: it does not rest on the screen alone — every passer fails at least one independent frozen check (second filter, scramble, ensemble rate, or pixels), and the two systematic tiers (Kepler visit scale, EDFS F062 offset) are demonstrated on control populations and field neighbours, not inferred from the targets. Confidence in the injection fractions is moderate: injections replace control fluxes by smooth signals keeping the original errors, so they measure screen sensitivity to catalogue-level changes, not pixel-level detection efficiency for blended sources. The T7 F129 table discrepancy (0.47 mag against the ucd table, other filters agreeing) is unexplained and is stated here rather than resolved; it does not affect relative variability within this search.

## Left out

- Tier A3 (NEP) and s1020_p09 to p12 targets: untestable at n>=3 per filter with catalogue fluxes; a forced-photometry epoch-mean comparison at n=2 per filter was not attempted because the frozen rules require 3 points.
- Kepler targets with exposures in only one visit cluster (139 of 177): no cross-visit test possible, and their 2 within-visit points cannot test variability.
- Stage-A-only ucd fields (s1020_p13 to p18, n1089_p00, p1084_p00) and non-UCD pm classes were excluded by the frozen target definition (controls excepted).
- VSX: not checked. HST/ACS epochs in COSMOS exist in the pm products but were excluded by the Roman-only rule.
- The latent test covers the vetted passers and representatives only, not every target; no claim rests on an unvetted single-visit source.

## Open questions

- What sets the Kepler visit-cluster flux ratios (median 1.27, detector-pair dependent factors up to about 6)? Until the released Level-4 psf_flux scales are reconciled per detector and visit, Kepler F146 catalogue fluxes should not be compared across visits at better than tens of per cent.
- What causes the EDFS F062 epoch-1 offset (median plus 16 per cent, all 14 testable pm rows and 22.6 per cent of the ucd-field ensemble)? A per-epoch F062 recalibration would reopen Tier A1/A6 F062 at the few-per-cent level.
- Is the s1020_p00 _0003-exposure depression (present in pixels, in several filters, recovered in _0004 at a different pixel) an exposure-level effect in that field's third dither, and does the unresolved passer RUC J151649.6-033615.7 vary in any second visit? A second Roman visit to that field would settle it.

## Reproduce

The attached code bundle contains the frozen dated rules (with dated amendments), the target and light-curve builder (read-only pm/ucd Level-4 products), the frozen statistics with epoch scrambles, split halves, flag sensitivity and injections, the UCD-field ensemble, the pixel and latent vetting (range-read L2 cutouts, predecessor Level-4 catalogues deleted after use), the figure and summary scripts, and this entry builder. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle.
"""
open(f"{SKY}/roman-ucd-candidate-variability-search-limits.md", "w").write(entry)
print("entry bytes:", len(entry.encode()))
