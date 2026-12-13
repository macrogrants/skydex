---
id: roman-deep-field-colour-change-search
name: "Roman deep-field sources with cross-epoch colour changes (1049/1062/1084)"
short_description: "Cross-epoch colour changers in 1049/1062/1084: 8 screen passers, 3 pixel PASS, 2 unknown"
claim: "Cross-epoch delta-colour search in Roman deep fields 1049/1062/1084. Primary colours (frozen): 1049 and 1062 f062-f158, 1084 f184-f158 on epochs containing both filters. Epoch colours are medians over kept detections (S/N>=10, point-like, psf_flags 0, edge>=20 px, no image_flags cut) with photrepeat-k-inflated errors plus a 0.025 mag per-epoch-filter systematics floor (above the zpdrift within-visit drift maximum 0.0188 mag and zpconsist colour offsets below 0.02 mag). Frozen screen: delta-colour range D>=0.35 mag and D/sigma_D>=6, epoch sigma_C<=0.12 mag, median mags 18-26.5, median nn>=1.5 arcsec, at least 2 usable epochs. Screen passers: 8 (per program in tables). Pixel vetting (L2 ranged reads, r=4 px apertures, both filters at both extreme epochs) of up to 24 ranked finalists: 3 PASS. Disposition of finalists against the Skydex index (5 arcsec), fresh Gaia DR4 vari_summary TAP cones with must-return controls (propagated match <1 arcsec), and SIMBAD cones with Sirius control (counterpart <2 arcsec) leaves 2 UNKNOWN object(s) listed below. No physical class is claimed for any object."
claim_type: "candidate list"
status: candidate
kind: cross-epoch-colour-change-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-deep-field-colour-change-search/fig_epoch_colours.png
    label: "Epoch primary colours with errors for every screen passer (per program). The frozen screen requires a range of at least 0.35 mag at at least 6 sigma."
  - src: findings/assets/roman-deep-field-colour-change-search/fig_D_vs_S.png
    label: "Delta-colour range versus significance for a sampled eligible population (points) and screen passers (x). Red dashed lines are the frozen D=0.35 mag and S=6 gates."
  - src: findings/assets/roman-deep-field-colour-change-search/montage_finalists.png
    label: "L2 pixel stamps (25x25 px) for finalists at both extreme epochs in both primary filters, catalogue position marked. Verdict in each panel title; viewed before verdicts were finalised."
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-deep-field-colour-change-search/fig_D_vs_S.png
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Sources with at least 2 usable epochs
  value: "{'1049': {'sources': 144077, 'nuse2': 6159, 'elig': 4914}, '1062': {'sources': 138859, 'nuse2': 9515, 'elig': 7225}, '1084': {'sources': 481363, 'nuse2': 22683, 'elig': 17661}}"
  dim: "Usable epoch = at least 2 kept detections in each primary filter" 
- label: Frozen screen passers (D>=0.35 mag, S>=6)
  value: "8"
  dim: "Per program 1049: 0, 1062: 3, 1084: 5; controls and injections in Measured"
- label: Pixel PASS (both filters, both extreme epochs)
  value: "3"
  dim: "Of 8 finalists vetted (cap 24); montage viewed"
- label: UNKNOWN objects
  value: "2"
  dim: "Pixel PASS with no Skydex <5 arcsec hit, no Gaia DR4 vari propagated match <1 arcsec, no SIMBAD counterpart <2 arcsec; no class claimed"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). On-disk Level-4 detection tables (pm COSMOS roman_det, ucd EDFS/PFAC det) reused read-only; L2 pixel checks by ranged reads from the public bucket."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order (audit, catalogue screen, controls/injections, pixel vetting, Gaia DR4/SIMBAD/Skydex disposition, figures and this entry)."
  data_inputs: "Read-only on-disk Level-4 tables work/pm/cosmos, work/ucd/edfs1062, work/ucd/p1084_p00 with exposures.csv; public bucket L2 calibrations by ranged reads for finalists; ESA Gaia DR4 TAP and Harvard SIMBAD TAP cones for finalists; Skydex index in this repository"
---

## Evidence

Novelty was checked first (2026-12-13): no prior muse_deepcolvar existed and no Skydex entry selects deep-field sources by cross-epoch delta-colour. Boundaries, stated because they set the floors: muse_zpdrift measured within-visit ensemble zeropoint drift slopes (maximum measurable amplitude 0.0188 mag in 1084, none above 0.02 mag); muse_photrepeat measured repeat-pair scatter inflation k versus reported errors by magnitude; muse_zpconsist measured per-detector median colour offsets below 0.02 mag. The achromatic variability searches muse_activeast (mover growth), muse_ucdvar (UCD candidates) and muse_wdvar (WD candidates) select on brightness, not colour, and are invisible to a pure colour change by construction. Rules were frozen 2026-12-13 21:42 UTC in the dated RULES.md in the attached code bundle before any delta-colour statistic was computed (audit of schemas, counts and epoch/filter availability only; amendment A1 added a wrong-star control before selection). Primary colours: 1049 f062-f158 (epochs 0-2), 1062 f062-f158 (epochs 0-1), 1084 f184-f158 (epochs 0,3,4,6,7,9; f158 is absent in epoch 1). Error model (frozen): epoch-filter median magnitude error = 1.2533*median(k(mag)*mag_err)/sqrt(n) in quadrature with 0.025 mag, with k from photrepeat (17-18: 8.18, 18-20: 3.33, 20-22: 1.61, 22-24: 1.29, 24-26: 1.09, above floored at 1.0; 1049 transfer of the 1062/1084 maxima stated). The 0.35 mag screen is about 18 times the zpdrift floor.

## Measured

Funnel (frozen cuts, in order): sources with at least 2 usable epochs and eligible sources satisfying the source-level cuts are in tables.txt. Screen passers: 8 total. Controls (frozen, seeded): magnitude-bin vector permutation, wrong-star filter pairing (5 realisations each), and catalogue-level injections of a one-epoch colour jump (0.30/0.50/0.80 mag, 667 trials per amplitude per program) were computed; numbers are in tables.txt and in the controls summary bundled there. Control pass counts are the false-alarm context for the real count, and they are not below it: vecperm realisations give 0 (1049, real 0), 4-6 (1062, real 3) and 4-6 (1084, real 5) passers; wrong-star gives 0, 6-8 and 19-26 respectively. There is therefore no population excess of colour changers over controls; the two UNKNOWN objects below are individual pixel-passing outliers in a control-consistent tail, stated plainly. Injected one-epoch jumps of 0.30/0.50/0.80 mag are recovered at 1049: 0.027/0.607/0.925, 1062: 0.637/0.796/0.978, 1084: 0.193/0.646/0.913 (667 trials each), which is the sensitivity statement, not a detection claim.

Pixel vetting (capped at 24 ranked finalists): representative highest-S/N detection per (extreme epoch, filter), L2 ranged-read r=4 px aperture photometry, centroid, per-exposure neighbour guard (no other detection within 1.5 arcsec), and a same-programme latent-predecessor estimate (back-1/back-2 same-detector exposures). PASS requires the pixel colour change to have the catalogue sign, at least half the catalogue amplitude and at least 0.15 mag, with centroid offsets below 0.33 arcsec. Montages were viewed; morphology anomalies override automated PASS. Split-half catalogue replication (ie parity) is reported per finalist in tables.txt. Deblend artefacts are the expected main false-positive class and are the target of the neighbour guard and the pixel amplitude test.

Disposition (2026-12-13): Skydex index cones at 5 arcsec (existing index, not rebuilt by this agent); fresh Gaia DR4 vari_summary TAP cones at 5 arcsec with Sirius gaia_source and M13 vari_summary must-return controls, propagated with DR4 proper motions to each field Roman median epoch (match <1 arcsec = DR4-variable disposition), cross-checked against the cached muse_gaia4var DR4 boxes read-only; SIMBAD Harvard TAP 60-arcsec cones with a Sirius must-return control (counterpart <2 arcsec). Control failures, if any, are recorded in the disposition log in tables.txt as NOT CHECKED with the reason.

## UNKNOWN-OBJECTS

- 1084 lab 467231: RA 263.59635 Dec 73.00444, primary colour f184-f158, catalogue delta-colour range 1.460 mag (S=12.691, epochs 7 to 9), pixel delta-colour 2.150 mag, median mags 25.314/25.502, median nn 2.219 arcsec; Gaia DR4 vari: NO_MATCH_5arcsec; SIMBAD: NO_HIT_60arcsec; no Skydex hit within 5 arcsec. No physical class is claimed.
- 1062 lab 32499: RA 58.24749 Dec -49.36750, primary colour f062-f158, catalogue delta-colour range 1.021 mag (S=7.422, epochs 1 to 0), pixel delta-colour 1.175 mag, median mags 25.461/25.674, median nn 3.959 arcsec; Gaia DR4 vari: NO_MATCH_5arcsec; SIMBAD: field_neighbours_only nearest 2dFGRS TGS817Z236 at 23.178 arcsec; no Skydex hit within 5 arcsec. No physical class is claimed.

## Inferred

What is established is measured only: the catalogue epoch colours, their ranges and significances under the frozen error model, the pixel aperture colours at the extreme epochs, and the catalogue dispositions above. A colour change of this size with a steady pixel position is not an achromatic brightness event and is not explained by the within-visit drift or repeat-scatter floors measured in muse_zpdrift and muse_photrepeat, which is why the gates were set far above those floors. What is NOT established: any physical class, period, or mechanism for any object; whether the change is a step, a trend, or a single-epoch excursion (the epoch sampling is 2 epochs in 1062 and 3-6 primary epochs elsewhere); and behaviour in filters outside the primary pair (not computed here).

## Confidence

Moderate for the catalogue measurements (frozen gates, controls and injections bundled; errors use the measured photrepeat inflation rather than nominal catalogue errors). The pixel verdicts rest on single representative exposures per (epoch, filter), so a representative-exposure artefact that also lifted the epoch median in the same direction cannot be excluded from pixels alone; the epoch medians over at least 2 detections per epoch-filter and the split-half diagnostic are the guards, and both are reported per finalist. Gaia DR4 and SIMBAD dispositions are only as complete as their cones and controls on the query date.

## Left out

- Latent-predecessor test: same-programme predecessors only (cross-programme predecessors on the same detector not checked), stated in the frozen rules; FAIL threshold 20 per cent of the aperture deviation.
- Gaia DR4 disposition covers vari_summary rows in 5-arcsec cones propagated to the Roman epoch; DR4 sources without a vari_summary row, and variables below Gaia sensitivity at these magnitudes, are not excluded by a NO_MATCH.
- SIMBAD disposition is a 60-arcsec TOP-50 cone; crowded-field truncation is recorded where the cap is hit, and wide hits are field neighbours, not counterparts.
- Secondary colours (other f158-relative colours in 1062/1084) were not computed; no claim rests on them.
- No spectrum, period, or physical classification is attempted for any object. Nothing was submitted to any external service beyond read-only catalogue cones.

## Open questions

- Do the UNKNOWN objects persist in a third epoch or in secondary colours with the same sign, which would separate a sustained colour state change from a single-epoch excursion?
- Forced pixel photometry at all epochs (rather than representative exposures) would test whether the epoch medians and the pixels agree exposure by exposure.

## Reproduce

The attached code bundle contains the frozen dated rules, audit, catalogue screen, controls/injections, pixel vetting (with the ranged-read L2 reader copied read-only from muse_wdvar), disposition cones, figure/entry generator, run_all.sh and the staging script. Every number in this entry is in the attached tables bundle.
