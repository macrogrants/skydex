---
id: roman-commissioning-pfac1084-agn-epoch-variability-limits
name: "Roman commissioning images: cross-epoch variability of catalogue-selected AGN candidates in PFAC (program 1084), with ensemble-star renormalisation"
short_description: "PFAC 1084 catalogue AGN epoch variability: no excess over stars after renormalisation; 0 pixel-surviving candidates"
claim: "In PFAC program 1084 (early block 2026-10-01 to 2026-10-14 versus 2026-12-01, four testable filters), 7 of 551 testable catalogue-selected AGN candidates pass a frozen cross-epoch screen (>=15% change at >=5 sigma including a per-filter ensemble floor, in at least two filters with the same sign) after per-filter ensemble-star renormalisation, against 4 of 398 ensemble stars and 45 of 1330 deepvar stars through the identical pipeline; the AGN fraction does not exceed the star controls, and none of the 7 AGN passers survives the frozen aperture/centroid pixel-proxy check. The entry is therefore a scoped limit: the 95% upper limit on a positive screen-level excess over ensemble stars is 0.014, and no AGN epoch-variability candidate is claimed."
claim_type: null-result
status: candidate
kind: agn-epoch-variability-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-pfac1084-agn-epoch-variability-limits/renorm_factors.png
    label: "Per-filter epoch flux scale and scatter from ensemble stars only (the frozen renormalisation)"
  - src: findings/assets/roman-commissioning-pfac1084-agn-epoch-variability-limits/frac_hist.png
    label: "Renormalised fractional changes: ensemble stars, catalogue AGN, deepvar stars"
  - src: findings/assets/roman-commissioning-pfac1084-agn-epoch-variability-limits/screen_rates.png
    label: "Per-filter screen pass rates by sample"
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
- Roman WFI program 1084 (PFAC deep field)
summary_rows:
- label: AGN screen candidates
  value: "7 of 551 testable (0.013)"
  dim: "Wilson 95% [0.006, 0.026]; all WISE-colour, Milliquas 0 testable of 5 in the cached extract"
- label: Ensemble stars (control + renormalisation)
  value: "4 of 398 testable (0.010)"
  dim: "Wilson 95% [0.004, 0.026]; these stars alone define R and the floor per filter"
- label: deepvar stars (faint-star control)
  value: "45 of 1330 testable (0.034)"
  dim: "Wilson 95% [0.025, 0.045]; frozen deepvar sample through the identical pipeline, never claimed as AGN"
- label: Pixel-surviving candidates
  value: "0 of 7"
  dim: "aperture-proxy (aper04/aper08, centroid, neighbour) check on all 7 passers; scramble p<0.05 for 2 of 7 but both fail the aperture proxy"
- label: Epochs
  value: "2026-10-01..14 vs 2026-12-01"
  dim: "four testable filters (f106, f129, f158, f184); f087 occurs only in the early block in the 1084 cache"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). AGN catalogue flags and cached Level-4 rows reused read-only from project products named in the entry."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "PFAC 1084 AGN epoch variability: AGN 7/551 vs stars 4/398 after renormalisation; 0 pixel-surviving candidates"
  plot:
    mode: line
    x_label: Filter index
    y_label: Renormalisation R (epoch1 over epoch0, ensemble stars)
    series:
    - label: "R per filter (f106,f129,f158,f184)"
      color: "#257de0"
      style: line+points
      points:
      - [0, 1.0228]
      - [1, 0.9326]
      - [2, 0.9685]
      - [3, 1.0213]
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the AGN sample, renormalisation, screen, scrambles, injections and pixel proxy from the read-only project Level-4 products named in the entry."
  data_inputs: "Cached program-1084 Level-4 rows and AGN flags (Milliquas/AllWISE; no eROSITA PFAC fieldcat file exists in the cache) read-only from project products; deepvar frozen star sample read-only"
---

## Evidence
- **Scope and novelty.** PFAC program 1084 only, catalogue-selected AGN candidates only, mirroring the EDFS 1062 entry (roman-commissioning-edfs1062-agn-epoch-variability-limits, draft in this project) with its method adapted to a multi-date field. This does not overlap the PFAC changing-sources batch (PR786: blind strongest-tier positions, per-object reference/change dates, forced L2 photometry; no catalogue-AGN parent fraction), the variable-nuclei entry (PR787: galaxy nuclei only, compact objects excluded, catalogue-flagged AGN used as positive control with 4 PFAC flagged confirmed, >=3 dates at a 5% floor; it does not measure a compact-inclusive Milliquas/AllWISE parent through a two-block L4 screen), the PFAC periodic census (PR754 deepvar: stars only, used here as a diagnostics control), or the Gaia DR4 vari_agn cross-match (roman-gaia-dr4-vari-agn-crossmatch: classification-based membership; its PFAC epoch-variability column is recorded as not checked for lack of a ready per-epoch product). Dedupes against PR786, PR787, the Gaia vari_agn matched list, the EDFS 1062 AGN list and the Skydex index were run for every passer (see Measured); the nearest such counterpart to any passer is over 90 arcsec away except tid 1682 in the Skydex index (0.34 arcsec, a lens-candidate table row).
- **Frozen rules.** Cuts were written to a dated file on 2026-12-13 before any epoch comparison, with one dated amendment (A1: per-cell grid aggregation for memory; no threshold changed, no epoch flux compared at that point). Own-cell matching only, per the EDFS Amendment A5 lesson: each target is matched per visit and filter within its own sky cell, never against pooled cells.
- **Samples.** AGN candidates: deduplicated (2 arcsec) union of the cached PFAC field catalogues (Milliquas v8 extract, 5 rows; AllWISE rows with W1-W2 >= 0.8 Vega and e_W1, e_W2 < 0.4), refined to the nearest Roman source within 2 arcsec: 4437 deduplicated entries, 3413 in-field. There is no eROSITA tier: the cached PFAC field catalogues contain no eRASS1 file, and the project fieldcats status records an eRASS1 cone query over PFAC returning 0 rows. Controls, identical pipeline: ensemble stars (point-like, bright, isolated; 5000 selected, these alone define the renormalisation) and the deepvar frozen star sample (2656 stars). Testable means at least one point in each epoch block in a filter: AGN 3413 in-field -> 551 testable in at least one filter (328-523 per filter, because only 162 of 940 cells have both epoch blocks in the cached visits); stars 5000 -> 398; deepvar 2656 -> 1330.
- **Renormalisation and floor.** Per filter, R is the median late/early ratio of ensemble-star epoch means and the floor is 1.4826xMAD of their log ratios. Late fluxes of all samples are divided by R and the floor is added in quadrature to every fractional-change error. Screen: |frac| >= 15% and >= 5 sigma including the floor. Candidate: at least two passing filters, same sign. Scramble: epoch labels permuted within target and filter (200 permutations).
- **A calibration caveat, measured here.** The floor comes from the brightest stars (log scatter 0.028-0.038 per filter). The fainter deepvar stars through the identical pipeline have about twice that scatter (median |log ratio| 0.04-0.07) and a 27% any-filter screen rate, against 4% for the ensemble stars and 13% for the AGN. The frozen screen therefore inflates pass rates for faint sources; the AGN candidate fraction is nevertheless below the faint-star control fraction, so no excess is claimed under either control. Injection recovery quoted below is for the bright ensemble stars and overstates sensitivity for faint AGN by an unknown factor bounded by the deepvar comparison.

## Measured
Renormalisation and amplitude floor per filter (ensemble stars only; amplitude floor = max(15%, 5 x floor)):
  f106 R=1.0228 floor=0.0378 n=216 amp-floor=19%
  f129 R=0.9326 floor=0.0343 n=228 amp-floor=17%
  f158 R=0.9685 floor=0.0305 n=174 amp-floor=15%
  f184 R=1.0213 floor=0.0282 n=392 amp-floor=15%

Screen candidates (at least two passing filters, same sign): AGN 7/551 = 0.013 [0.006, 0.026]; ensemble stars 4/398 = 0.010 [0.004, 0.026]; deepvar stars 45/1330 = 0.034 [0.025, 0.045]. Excess over ensemble stars = +0.0027 +- 0.0069; 95% upper limit on a positive screen-level excess = 0.0140. Against the faint deepvar control the AGN fraction is lower by -0.0211. All 551 testable AGN are WISE-colour objects (Milliquas: 0 of 5 cached entries testable). Two of the 7 passers pass the scramble rule (p=0.005 each, the floor of 200 permutations); the minimum scramble p among AGN passers is 0.005, and both scramble passers fail the aperture proxy below.

AGN screen passers (tid is the row in agn_targets_infield.csv; psf frac is the renormalised catalogue change; a04/a08 are raw same-row aperture fractional changes):

| tid | RA | Dec | pass filters | scramble p | frac psf; aper04; aper08 |
|---|---|---|---|---|---|
| 1682 | 263.68497 | 73.25424 | f129,f158,f184 | 0.005 | f129 psf 2.57; f158 psf 3.60; f184 psf 0.18; f129 a04 0.51 a08 0.05; f158 a04 1.17 a08 0.30; f184 a04 0.06 a08 0.02 |
| 1790 | 263.87315 | 73.16375 | f106,f129 | 0.174 | f106 psf 0.74; f129 psf 1.29; f106 a04 0.10 a08 -0.08; f129 a04 -0.02 a08 -0.30 |
| 1502 | 263.43811 | 73.13186 | f106,f158,f184 | 0.433 | f106 psf 4.76; f158 psf 0.75; f184 psf 0.35; f106 a04 2.15 a08 0.15; f158 a04 0.24 a08 0.03; f184 a04 0.08 a08 0.02 |
| 1685 | 263.68832 | 72.89378 | f158,f184 | 0.333 | f158 psf -0.44; f184 psf -0.20; f158 a04 -0.13 a08 -0.00; f184 a04 -0.00 a08 0.03 |
| 1799 | 263.89598 | 73.04899 | f106,f129,f184 | 0.299 | f106 psf -0.48; f129 psf -0.53; f184 psf -0.28; f106 a04 -0.38 a08 -0.34; f129 a04 -0.46 a08 -0.40; f184 a04 -0.20 a08 -0.15 |
| 2112 | 264.41496 | 72.94155 | f106,f129 | 0.338 | f106 psf -0.47; f129 psf -0.27; f106 a04 0.19 a08 0.21; f129 a04 0.72 a08 0.74 |
| 1885 | 264.02812 | 73.07681 | f158,f184 | 0.005 | f158 psf 0.25; f184 psf 0.19; f158 a04 -0.02 a08 -0.02; f184 a04 0.02 a08 0.03 |

Dispositions (frozen pixel-proxy criteria: aperture sign/magnitude agreement, centroid shift <=0.3 arcsec, no neighbour within 1.5 arcsec):
- **tid 1682** (RA 263.68497, Dec 73.25424; scramble p=0.005): unresolved/artefact-suspect, not a candidate — aperture04/08 change near zero, opposite in sign, or much smaller than the psf change; centroid shift 0.45 arcsec between epochs; another grid source 0.26 arcsec away (deblend-suspect). Skydex dedupe within 10 arcsec: 0.34 arcsec from a lens-candidate table row (roman-j173416p731800-lens-candidate).
- **tid 1790** (RA 263.87315, Dec 73.16375; scramble p=0.174): unresolved/artefact-suspect, not a candidate — aperture04/08 change near zero, opposite in sign, or much smaller than the psf change; centroid shift 0.31 arcsec between epochs; another grid source 0.04 arcsec away (deblend-suspect). Skydex dedupe within 10 arcsec: none.
- **tid 1502** (RA 263.43811, Dec 73.13186; scramble p=0.433): unresolved/artefact-suspect, not a candidate — aperture04/08 change near zero, opposite in sign, or much smaller than the psf change; centroid shift 0.50 arcsec between epochs; another grid source 0.20 arcsec away (deblend-suspect). Skydex dedupe within 10 arcsec: none.
- **tid 1685** (RA 263.68832, Dec 72.89378; scramble p=0.333): unresolved/artefact-suspect, not a candidate — aperture04/08 change near zero, opposite in sign, or much smaller than the psf change; centroid shift 0.31 arcsec between epochs; another grid source 0.23 arcsec away (deblend-suspect). Skydex dedupe within 10 arcsec: none.
- **tid 1799** (RA 263.89598, Dec 73.04899; scramble p=0.299): unresolved/artefact-suspect, not a candidate — centroid shift 0.52 arcsec between epochs; another grid source 0.07 arcsec away (deblend-suspect). Skydex dedupe within 10 arcsec: none.
- **tid 2112** (RA 264.41496, Dec 72.94155; scramble p=0.338): unresolved/artefact-suspect, not a candidate — aperture04/08 change near zero, opposite in sign, or much smaller than the psf change; another grid source 0.30 arcsec away (deblend-suspect). Skydex dedupe within 10 arcsec: none.
- **tid 1885** (RA 264.02812, Dec 73.07681; scramble p=0.005): unresolved/artefact-suspect, not a candidate — aperture04/08 change near zero, opposite in sign, or much smaller than the psf change; another grid source 0.03 arcsec away (deblend-suspect). Skydex dedupe within 10 arcsec: none.
- **True-pixel (L3) check: not triggered.** The frozen rule runs L3 fixed-aperture photometry only for a passer surviving the aperture proxy; none of the 7 does, so no image was downloaded and no L3 measurement is claimed. **Latent statement:** no claim rests on a single date, so the latent-predecessor test is not applicable to any claimed object; it is recorded as not run, and the late epoch (2026-12-01, multiple visits and filters) would in any case need that test before any single-date brightening claim. **Known-object checks:** Skydex index within 10 arcsec for the 7 passers (one match, tid 1682 above, recorded); TNS-mirror and SIMBAD checks were not run because no passer survived the pixel proxy (recorded as not checked, not as negative results).
- Injections into ensemble-star epoch-1 fluxes (identical screen): candidate-level recovery 79-84% for 20% steps (x1.20: 269/340, x0.80: 287/340) and 97-99% for 50% steps, 1-3% for 10% steps (tables.txt). Per-filter recovery and the bright-star caveat above bound what could have been seen.

## Inferred
At the stated floor (15-19% amplitude) and the early-block to 2026-12-01 baseline, catalogue-selected AGN candidates in PFAC 1084 do not vary more often, at >=15% and >=5 sigma in at least two filters, than bright ensemble stars, and vary less often than faint deepvar stars through the same screen. The data exclude a large-amplitude (50% step) variable fraction above a few percent in this testable subset (injection recovery 97-99% against a 1.3% observed candidate rate, bright-star caveat noted), and bound any positive screen-level excess over bright stars to under 1.4% at 95%. Sensitivity is limited to the 551 testable subset (16% of the in-field parent) by the cached two-block coverage, and to WISE-colour objects (no testable Milliquas entry, no eROSITA tier in the PFAC cache).

## Confidence
Moderate for the population limit: renormalisation from hundreds of stars per filter, two independent star controls through the identical pipeline, injections through the identical screen, and candidate-level pixel-proxy checks on every passer. Low for any individual passer: all 7 fail the aperture proxy in the classic deblend pattern (psf change large, aperture change near zero or opposite, centroid shift or a neighbour within 0.31 arcsec). The scramble control is weak where points per epoch are few and is reported, not relied on.

## Left out
- Other fields (EDFS 1062 is the companion entry; COSMOS/Gaia-classification work is separate scope) and variability-selected (non-catalogue) sources, including the PR786/PR787 objects (deduped above, none within 90 arcsec of a passer except the Skydex lens-table row for tid 1682).
- Intermediate dates (2026-10-29, 2026-11-06/07) from the primary test by the frozen endpoint definition; f087 (early block only in the 1084 cache); December dates from other programs covering PFAC.
- L3 pixel stamps (not triggered, see above), latent-predecessor test (not applicable to any claim; not run), TNS/SIMBAD per-passer checks (not run; no survivor).
- An eROSITA-selected parent tier (no PFAC eRASS1 file in the cache) and the 5 cached Milliquas entries (none testable).

## Open questions
- Would a per-magnitude renormalisation floor (bright-star floor scaled to faint-source scatter, as the deepvar control suggests) change the AGN pass list? The frozen rules do not allow refitting it here.
- What is the nature of the 7 psf-variable, aperture-constant passers: deblend switches between the close grid neighbours flagged above, or genuine compact variability below the aperture-proxy sensitivity?

## Reproduce
Scripts and tables in findings/code/roman-commissioning-pfac1084-agn-epoch-variability-limits/; run_all.sh in order (load gate, one worker). Inputs: Roman program 1084 Level-4 public products as cached in the project highz catalogues and the read-only project catalogues named above. The per-cell grid build is rebuilt by 01_build.py; bulky grid/points dumps are not staged.
