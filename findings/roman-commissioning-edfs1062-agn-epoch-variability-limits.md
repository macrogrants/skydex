---
id: roman-commissioning-edfs1062-agn-epoch-variability-limits
name: "Roman commissioning images: cross-epoch variability of catalogue-selected AGN candidates in EDFS (program 1062), with ensemble-star renormalisation"
short_description: "EDFS 1062 catalogue AGN epoch variability: no excess over stars after renormalisation; 1 pixel-verified brightening"
claim: "In EDFS program 1062 (epochs 2026-09-29 and 2026-10-11, six filters), 46 of 959 testable catalogue-selected AGN candidates pass a frozen cross-epoch screen (>=15% change at >=5 sigma including a per-filter ensemble floor, in at least two filters with the same sign) after per-filter ensemble-star renormalisation, against 110 of 1213 ensemble stars and 0 of 10 disc dwarfs through the identical pipeline; no passer passes the frozen scramble rule, so none is claim-ready under the frozen rules. One passer (tid 709) is nevertheless a pixel-verified brightening at fixed position in L3 coadds and is dispositioned as a candidate whose nature (variable nucleus or transient) is open; the AGN screen fraction is below the star control fraction, so no population excess is claimed and the entry is a scoped limit with its floor."
claim_type: null-result
status: candidate
kind: agn-epoch-variability-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-edfs1062-agn-epoch-variability-limits/renorm_factors.png
    label: "Per-filter epoch flux scale and scatter from ensemble stars only (the frozen renormalisation)"
  - src: findings/assets/roman-commissioning-edfs1062-agn-epoch-variability-limits/frac_hist.png
    label: "Renormalised fractional changes: ensemble stars, catalogue AGN, disc dwarfs"
  - src: findings/assets/roman-commissioning-edfs1062-agn-epoch-variability-limits/screen_rates.png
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
- Roman WFI program 1062 (EDFS / HL-TDS)
summary_rows:
- label: AGN screen candidates
  value: "46 of 959 testable (0.048)"
  dim: "Wilson 95% [0.036, 0.063]; Milliquas 0/2, eROSITA 0/23, WISE-only 46/934"
- label: Ensemble stars (control + renormalisation)
  value: "110 of 1213 testable (0.091)"
  dim: "Wilson 95% [0.076, 0.108]; these stars alone define R and the floor per filter"
- label: Disc dwarfs (control)
  value: "0 of 10 testable"
  dim: "pm EDFS rows with cls containing dwarf, identical pipeline"
- label: Claim-ready under frozen rules
  value: "0 (scramble rule)"
  dim: "minimum scramble p among AGN passers is 0.134; tid 709 is pixel-verified separately (see Measured)"
- label: Epochs
  value: "2026-09-29 vs 2026-10-11 (12.6 d)"
  dim: "six filters F062-F184; at most two sub-visit points per filter per epoch"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1062; data processed and served by the Roman Science Operations Center at STScI (MAST). AGN catalogue flags and cached Level-4 rows reused read-only from project products named in the entry."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1062
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "EDFS 1062 AGN epoch variability: AGN 46/959 vs stars 110/1213 after renormalisation; 1 pixel-verified brightening"
  plot:
    mode: line
    x_label: Filter index
    y_label: Renormalisation R (epoch1 over epoch0, ensemble stars)
    series:
    - label: "R per filter (F062,F087,F106,F129,F158,F184)"
      color: "#257de0"
      style: line+points
      points:
      - [0, 1.0632]
      - [1, 1.0023]
      - [2, 1.0030]
      - [3, 1.0146]
      - [4, 1.0185]
      - [5, 1.0063]
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the AGN sample, renormalisation, screen, scrambles, injections and pixel checks from the read-only project Level-4 products named in the entry."
  data_inputs: "Cached program-1062 Level-4 rows and AGN flags (Milliquas/eROSITA/AllWISE) read-only from project products; L3 F158 coadds for pixel verification of tid 709"
---

## Evidence
- **Scope and novelty.** EDFS program 1062 only, catalogue-selected AGN candidates only. This does not overlap the PFAC changing-sources batch (PR786, program 1084, blind), the variable-nuclei entry (PR787, COSMOS 1049 and PFAC 1084, which explicitly excludes two-date fields including hltds1062), the PFAC periodic census (PR754), or the ultracool-dwarf limits (PR743). PR743 is the systematics input: it documented per-visit Level-4 flux-scale offsets in EDFS (F062) and much worse in Kepler, so no raw cross-epoch catalogue ratio is interpreted here.
- **Frozen rules.** Cuts were written to a dated file on 2026-12-12 before any AGN epoch comparison, with dated amendments A1 (Roman position refinement), A2 (dwarf-list bugfix), A3/A4 (pixel subsample scope) and A5 (own-cell rematching bugfix, below). No threshold was changed after seeing AGN results; A5 changed which catalogue rows are matched, not the cuts.
- **A matching bug, found by the pixel check and fixed.** The first pass matched targets against all sky-cell parquets pooled and picked up duplicate inconsistent rows from other cells, producing factors of 10-50 catalogue changes for sources that are constant at the 2% level in their own cell (recorded in the work logs; first-pass fractions are discarded). The results below use own-cell matching only: each target is matched per visit and filter within its own sky cell. This is the deblend/duplicate-row lesson of the earlier variable searches applied at the catalogue-join level.
- **Samples.** AGN candidates: deduplicated (2 arcsec) union of Milliquas v8, eROSITA eRASS1 and AllWISE W1-W2 >= 0.8 Vega (e_W1, e_W2 < 0.4), refined to the nearest Roman source (2 arcsec, or 10 arcsec for eROSITA-only). Controls, identical pipeline: ensemble stars (point-like, bright, isolated; these alone define the renormalisation) and pm EDFS dwarf rows (cls containing dwarf, 10 rows).
- **Renormalisation and floor.** Per filter, R is the median epoch1/epoch0 ratio of ensemble-star epoch means and the floor is 1.4826xMAD of their log ratios. Epoch-1 fluxes of all samples are divided by R and the floor is added in quadrature to every fractional-change error. Screen: |frac| >= 15% and >= 5 sigma including the floor. Candidate: at least two passing filters, same sign. Scramble: epoch labels permuted within target and filter (200 permutations).

## Measured
Renormalisation and amplitude floor per filter (ensemble stars only; amplitude floor = max(15%, 5 x floor)):
 f062 R=1.0632 floor=0.1224 n=1053 amp-floor=61%
 f087 R=1.0023 floor=0.0643 n=1049 amp-floor=32%
 f106 R=1.0030 floor=0.0540 n=1069 amp-floor=27%
 f129 R=1.0146 floor=0.0652 n=1074 amp-floor=33%
 f158 R=1.0185 floor=0.0526 n=1081 amp-floor=26%
 f184 R=1.0063 floor=0.0456 n=1055 amp-floor=23%

Screen candidates (at least two passing filters, same sign): AGN 46/959 = 0.048 [0.036, 0.063]; stars 110/1213 = 0.091 [0.076, 0.108]; dwarfs 0/10. The AGN fraction is below the star fraction (difference -0.043 +/- 0.011), so there is no population excess to claim; the 95% upper limit on a positive screen-level excess is effectively zero at this screen, and injection recovery (tables.txt) is 14-19% for 20% steps and 82-85% for 50% steps at candidate level, which bounds what could have been seen.
Flag breakdown (testable AGN): Milliquas 0/2 candidates, eROSITA 0/23, WISE-only 46/934. The two bona fide catalogue subsets are too small to measure a fraction (Wilson upper limits are in tables.txt); all 46 screen candidates are WISE-colour objects.



Strongest AGN screen passers (tid is the row in agn_targets_infield.csv; scramble p; catalogue psf and same-row aperture04 fractional changes per passing filter):
| tid | RA | Dec | pass filters | scramble p | frac psf / aper04 |
|---|---|---|---|---|---|
| 677 | 58.75896 | -49.29658 | f129,f158 | 0.149 | f129 psf 0.04 aper04 0.00; f158 psf 12.60 aper04 33.41 |
| 709 | 58.79215 | -49.36079 | f062,f087,f106,f129,f158,f184 | 0.294 | f062 psf 15.30 aper04 9.46; f087 psf 33.99 aper04 7.19; f106 psf 21.99 aper04 4.87; f129 psf 17.51 aper04 3.80; f158 psf 15.67 aper04 3.43; f184 psf 12.25 aper04 3.09 |
| 295 | 58.39408 | -49.37462 | f106,f129,f158,f184 | 0.507 | f106 psf 1.45 aper04 1.04; f129 psf 2.00 aper04 1.26; f158 psf 2.51 aper04 1.49; f184 psf 2.81 aper04 1.54 |
| 692 | 58.77841 | -49.32450 | f106,f158 | 0.154 | f106 psf 0.63 aper04 0.15; f158 psf 1.82 aper04 0.75 |
| 336 | 58.44324 | -49.63842 | f087,f129,f184 | 0.159 | f087 psf -0.14 aper04 -0.01; f129 psf 1.95 aper04 -0.23; f184 psf 0.11 aper04 0.02 |
| 398 | 58.51489 | -49.80704 | f087,f106,f129,f158,f184 | 0.517 | f087 psf 2.33 aper04 0.33; f106 psf 2.35 aper04 0.38; f129 psf 1.95 aper04 0.29; f158 psf 1.91 aper04 0.33; f184 psf 1.70 aper04 0.41 |
| 767 | 58.84793 | -49.57038 | f087,f106,f129,f184 | 0.622 | f087 psf 1.06 aper04 3.03; f106 psf 0.23 aper04 0.64; f129 psf 0.41 aper04 1.16; f184 psf 1.18 aper04 1.90 |
| 318 | 58.42874 | -49.33287 | f062,f087 | 0.328 | f062 psf 1.12 aper04 0.74; f087 psf 1.30 aper04 0.79 |

- **tid 709 (RA 58.79215, Dec -49.36079) is a pixel-verified brightening.** In L3 F158 coadds at the fixed Roman position (0.44 arcsec aperture, cell 057m50x37y53), epoch 0 flux is 3.3 (peak pixel 1.74, brightest pixel 0.55 arcsec away) and epoch 1 flux is 165 (peak 9.71 at the position): a factor about 50 at fixed sky position, seen in both epoch-1 sub-visits and in all six catalogue filters. Its nature is open: a variable nucleus of the WISE-colour source at this position, or a transient at/near it, are both possible; no spectrum exists. It fails the frozen scramble rule only because permutations of 1-2 points per epoch cannot reach p < 0.05, which is stated rather than waived. Known-object checks (2026-12-12): Skydex index none within 10 arcsec; TNS Fink mirror (control cone verified) none within 10 arcsec; SIMBAD (verified TAP path) none within 10 arcsec; NED only WISEA J035510.11-492138.7 itself with blank type. The latent-image test is partial: the brightening persists in two independent epoch-1 sub-visits at different pointings and in six filters, which a single-exposure latent cannot do, but a same-detector-pixel predecessor check on Level-2 exposures was not run and is recorded as not checked.
- The other seven passers above show the usual failure modes: neighbour/deblend switches between visits (tid 677, 336: aperture fractions near zero or opposite sign while psf fractions are large), centroid shifts of 0.3-0.6 arcsec between epochs (tid 295, 398), or aperture changes much smaller than psf changes (tid 692). They are dispositioned unresolved/artefact-suspect, not candidates. The remaining 39 AGN screen passers are in tables.txt with the same checks not run per object.

## Inferred
At the stated floor (23-61% amplitude depending on filter) and 12.6 d baseline, catalogue-selected AGN candidates in EDFS 1062 do not vary more often than ensemble stars. A 50% step in most AGN would have produced a candidate in about 85% of injections, against 4.8% observed, so a large-amplitude variable fraction above a few percent is excluded; sensitivity to 20% steps is poor (recovery below 20% at candidate level) and no limit at that amplitude is claimed beyond the recovery numbers. tid 709 shows that individual large brightenings exist in this sample and are recoverable at pixel level even when the frozen catalogue rules cannot certify them.

## Confidence
Moderate for the population limit: the renormalisation is measured from about a thousand stars per filter, controls run through the identical pipeline, and injections go through the identical screen. Low for any individual passer except tid 709, whose fixed-position L3 measurement is independent of the catalogue flux scale. The scramble control is weak by construction at 1-2 points per epoch/filter and is reported, not relied on.

## Left out
- Other fields (PFAC/COSMOS are PR786/PR787 scope) and variability-selected (non-catalogue) sources.
- Kepler catalogue fluxes (PR743 systematics), not used.
- Pixel stamps for the 39 weaker AGN passers and for star/dwarf passers (controls); aperture-proxy checks cover the eight strongest AGN passers.
- Level-2 latent-predecessor check for tid 709 (not checked, see above).

## Open questions
- What is tid 709: a changing-look nucleus flare or a transient at the WISE position? A spectrum and a third epoch decide.
- What per-detector recalibration would lower the F062 floor (log scatter 0.12) to the level of the other filters?

## Reproduce
Scripts and tables in findings/code/roman-commissioning-edfs1062-agn-epoch-variability-limits/; run_all.sh in order (load gate, one worker). Inputs: Roman program 1062 Level-3/Level-4 public products and the read-only project catalogues named above. The discarded first-pass pooled matching and its logs are retained in the work folder for audit and are not part of the staged bundle.
