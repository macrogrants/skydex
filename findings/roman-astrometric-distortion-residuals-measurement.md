---
id: roman-astrometric-distortion-residuals-measurement
name: "Roman per-detector astrometric distortion residuals in COSMOS (1049) and EDFS (1062): measurement"
batch_count: 36
short_description: "Per-detector distortion residuals: 1049 replicable ~2 mas field; 1062 none detected (split-half)"
claim: "Measurement, not a candidate list. Bright isolated Gaia DR3 stars (G 16-20, 5/6-parameter) were propagated to each Roman exposure epoch and matched to Level-4 detector catalogue rows in programs 1049 and 1062. After removing a per exposure-detector frame (affine where >=25 stars, translation otherwise), residuals pooled per physical detector in 1024-px bins give a raw amplitude A_det (median over detectors 2.99 mas in 1049, 1.73 mas in 1062; naive noise-only Monte Carlo 1.22 and 0.65 mas). The decisive control is split-half by star: in 1049 the two halves replicate the bin field (median r=0.66, signal estimate 2.12 mas, 17 of 18 detectors positive), while in 1062 they do not (median r=0.05, signal estimate 0 in all 18 detectors) - the 1062 bin excess is per-star Gaia propagation error repeated across exposures (median 11 unique stars per bin, 24 detections per star), not a detector-fixed field. No individual source is claimed."
claim_type: measurement
status: candidate
kind: astrometric-distortion-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS) and 1062 (Euclid Deep Field South), public products via STScI MAST; Gaia DR3; pm-search products read-only (roman_det, exposures)"
reproduce:
  command: "sh findings/code/roman-astrometric-distortion-residuals-measurement/run_all.sh"
  files:
    - path: findings/code/roman-astrometric-distortion-residuals-measurement/run_all.sh
      label: "Gated pipeline: field audit (01), known-pair canary (02), per-detector distortion measurement with shifted/split-half/planted controls (03), figures and summary numbers (04), diagnostic supplement (05), entry bundle build (07)"
    - path: findings/assets/roman-astrometric-distortion-residuals-measurement/tables_bundle.txt
      label: "All tables: field audit, per-detector amplitudes with noise MC, per-filter amplitudes, split-half agreement, variograms/structure scales, shifted controls, planted recovery, per-cell linear terms, diagnostic signal estimates, canary, frozen rules and split-half amendment"
  data_inputs: "Read-only pm-search products in work/pm (roman_det and exposures for 1049/1062; Gaia DR3 cone tables gaia_cosmos.csv and gaia_edfs1062.csv). Rules frozen 2026-12-13 before any residual was computed (bundle); one dated amendment fixes the split-half assignment (all Gaia source_ids are even, so the frozen parity split was degenerate)."
discovered_date: "2026-12-13"
viewer: figure
images:
  cutouts: []
  figure: findings/assets/roman-astrometric-distortion-residuals-measurement/fig_amplitude.webp
  figure_caption: "Per-detector 4x4-bin distortion amplitude A_det vs naive noise-only amplitude A_noise (Monte Carlo treating detections as independent; see split-half caveat in text), pooled over exposures and filters. Second figure in assets: residual vector fields for the largest-excess detectors."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049, 1062
- Distinct from PR906 (Roman-Gaia proper-motion anomaly census after a local 60-star frame; PM anomalies, not detector distortion) and from the per-detector PSF-shape census (catalogue shapes, not astrometric positions vs Gaia)
summary_rows:
- label: "1049 COSMOS distortion amplitude (raw, 4x4 bins)"
  value: "A_det median 2.99 mas over 18 detectors (range 1.72-4.03); A_noise MC median 1.22 mas"
  dim: "15,936 usable detections; 1,389 unique stars, median 27 unique stars per bin, 11 detections per star."
- label: "1049 split-half replicable signal"
  value: "median r=0.66 (range 0.37-0.75); signal estimate median 2.12 mas (17/18 detectors >0)"
  dim: "Halves are disjoint star sets (seeded permutation, amendment 2026-12-13); mean half-to-half bin difference median 2.83 mas."
- label: "1062 EDFS distortion amplitude (raw, 4x4 bins)"
  value: "A_det median 1.73 mas (range 1.16-3.11); A_noise MC median 0.65 mas; split-half signal estimate 0 in 18/18 detectors"
  dim: "30,960 usable detections; 1,300 unique stars, median 11 unique stars per bin, 24 detections per star; split-half r median 0.05 (range -0.23 to 0.26). No replicable detector-fixed field detected."
- label: "sample limits"
  value: "Gaia G 16-20, 5/6-parameter, isolated within 2.5 arcsec; Roman sn>=30, mag>=17.0, point-like"
  dim: "Parallax not applied in propagation; most cells are translation-frame only (affine cells 98/864 in 1049, 113/1728 in 1062)."
---

# Roman per-detector astrometric distortion residuals: measurement in programs 1049 and 1062

Measurement only. No candidate is claimed.

## What was audited and the final scope

Programs 1049 and 1062 were audited for three on-disk products: per-exposure detector catalogue rows (`roman_det`, with `det`, `x_psf`, `y_psf`, `xi`, `eta` per row), the exposure table (`ie` to MJD/filter), and a Gaia DR3 cone table. Both fields have all three (1049: 48 exposures, 2,292,643 det rows, 6,662 Gaia rows; 1062: 96 exposures, 11,267,500 det rows, 6,105 Gaia rows; all 18 detectors present in both). No downloads or external queries were needed. Other programs have no `work/pm` roman_det product and are out of scope.

## Method (frozen 2026-12-13 before residuals)

Gaia DR3 5/6-parameter sources with G 16.0-20.0 and no other Gaia source within 2.5 arcsec of the propagated position (3,362 in 1049, 3,000 in 1062) were propagated linearly in the tangent plane from 2016.0 to each exposure epoch (median dt 10.86 yr in 1049, 10.76 yr in 1062; parallax not applied, stated limit). Roman det rows were required to be point-like (`is_extended` false), sn>=30, mag>=17.0 in every filter (saturation guard), `psf_flags<=1`, edge>=50 px, catalogue neighbour beyond 2.5 arcsec, and sharpness 0.3-1.7 when finite; the `OTHER_BAD_PIXEL` flag was not a rejection cut (it affects 10.4% of passing 1049 rows and 15.4% of passing 1062 rows). Matches are unique within 0.5 arcsec per exposure-detector cell: 15,989 detections in 1049 (15,936 usable) and 31,100 in 1062 (30,960 usable).

Per exposure-detector cell a frame is removed before binning: a robust affine fit in detector coordinates where the cell has >=25 matches (98 of 864 cells in 1049, 113 of 1728 in 1062), translation only for 8-24 matches, cells below 8 excluded. The headline quantity is therefore the higher-order residual field pooled over exposures per physical detector, in 1024-px (4x4) bins, with a 512-px (8x8) secondary grid. A known-pair canary passed first: synthetic 10.000-arcsec pairs recover 10.0000 arcsec at Dec +2 and -49, and a real Gaia pair (11.498 arcsec at 2016.0, 11.433 arcsec propagated) measures 11.427 arcsec in Roman xi/eta, within the frozen 0.23-arcsec tolerance.

## Measured distortion amplitudes

- Raw 4x4-bin amplitude A_det (weighted rms of bin median vectors): 1049 median 2.99 mas over 18 detectors (range 1.72-4.03; largest det 12, 4.03 mas; smallest det 16, 1.72 mas); 1062 median 1.73 mas (range 1.16-3.11; largest det 11, 3.11 mas). Against a naive noise-only Monte Carlo (detections treated as independent, per-detector MAD 4.4/5.7 mas per axis in 1049 and 3.5/4.1 mas in 1062) the noise amplitudes are 1.22 and 0.65 mas median, so A_det exceeds the naive noise in all 36 detectors. That excess alone is not the result: see split-half.
- Split-half by star (disjoint star sets; seeded permutation per the dated amendment, because every Gaia source_id is even and the frozen parity split was degenerate): 1049 halves replicate the 4x4 bin field, median correlation r=0.66 (range 0.37-0.75 over detectors; median half-to-half bin difference 2.83 mas). The diagnostic signal-power estimate (full-sample power minus half-difference power/2) is median 2.12 mas, positive in 17 of 18 detectors. In 1062 the halves do not replicate: median r=0.05 (range -0.23 to 0.26), signal estimate 0 in all 18 detectors (signal power negative in all 18). The 1062 raw amplitude is therefore explained by per-star Gaia propagation errors repeated over exposures - median only 11 unique stars per 4x4 bin with 24 detections per star, versus 27 unique stars per bin and 11 detections per star in 1049 - and the naive Monte Carlo, which counts detections rather than unique stars, understates the bin noise there. No replicable detector-fixed field is detected in 1062 at the 1024-px scale; a per-star-error floor of order the half-difference scale (median mean-squared half difference about 15 mas^2 per bin vector) replaces it.
- Per-filter raw amplitudes (bundle table): 1049 F062 median 3.16 mas and F158 3.02 mas over detectors, consistent with a filter-common field; 1062 per-filter medians run 2.66 (F062) down to 1.70 mas (F184), but with signal estimate zero these are per-star-error amplitudes, not distortion measurements.
- Structure scale: at 512-px binning, 1049 has >=16 usable bins in only 1 of 18 detectors (det 5: lag correlation rho(512px)=0.52, interpolated crossing at 529 px - a single borderline detector, not a field-wide scale); the other 17 are NOT_MEASURED at the frozen bin-count rule. In 1062, rho at 512 px has median -0.03 over detectors and the variogram is flat (median gamma(512px)=9.0 mas^2, gamma(4096px)=8.8 mas^2): no replicable spatial structure at any lag from 512 to 4096 px. The replicable structure in 1049 is established at the 1024-px binning (split-half), not resolved finer.
- Controls: shifted Gaia positions (+/-30 arcsec Dec, +30 arcsec RA) yield 0-8 matched detections in 1049 and 1-83 in 1062 (none usable after cell cuts), against 15,989 and 31,100 real matched detections - chance matching cannot supply the bin fields. A planted detector field (20 mas sin/cos pattern in x, 15 mas in y) injected before frame removal is recovered with slope 0.95 (1049) and 0.90 (1062) and rms difference 2.62 and 2.51 mas, so the pipeline would have detected a replicable field of that form in either field; the 1062 null is not a pipeline blindness. Per-cell linear (affine) terms in the affine cells have median amplitude 2.1-3.3 mas across the detector - the same order as the higher-order residuals, and they are removed only in affine cells (most cells are translation-only, a stated limit).

## Implications for proper-motion searches

1. In 1049-like data (COSMOS mosaic), a search that ties Roman positions to an external frame without a per-detector/per-exposure local tie should budget a detector-fixed residual of about 2 mas (signal estimate; 3.0 mas raw) at 1024-px scales. Converted at the relevant baseline that is 0.20 mas/yr over the 10.8-yr Gaia-to-Roman propagation used here, 0.10 mas/yr over a 22-yr ACS-to-Roman baseline, or about 1 mas/yr over a 2-yr baseline - before any per-star Gaia error. Searches that already tie locally per exposure (as the pm search and PR906 do) absorb most of this; the number here is the floor for global-frame approaches and for any residual checker that pools detections per detector.
2. In 1062-like data (single deep tile, many repeated exposures), no replicable detector-fixed distortion is detected; the limiting systematic for bright-star binning is per-star propagated-position error repeated across exposures. Error budgets must count unique stars per bin (here median 11), not detections (here about 1,700 per detector), or they will understate bin noise by a factor of several and manufacture apparent distortion fields of 1-3 mas.
3. The 1049/1062 contrast is itself the caution: identical pipeline, opposite split-half verdicts. Any per-detector astrometric claim from pooled catalogue positions needs a disjoint-star split-half (or equivalent) replication test; raw amplitude over naive noise is not sufficient evidence.

## Limits and not checked

- Most exposure-detector cells are translation-frame only (affine 98/864 cells in 1049, 113/1728 in 1062), so any detector-common linear pattern can leak into the pooled residuals of translation cells; per-cell linear-term summaries are in the bundled summary table (full per-cell dump rebuilt by 03_main.py).
- Parallax is not applied in the Gaia propagation and radial velocity is assumed zero; both are per-star effects that the split-half test treats as noise (they do not replicate across disjoint star sets, and cannot fake the 1049 replication).
- The sample is Gaia G 16-20 isolated stars with Roman mag>=17.0; saturated brighter stars and crowded/faint stars are not measured. The 512-px structure scale is NOT_MEASURED in 17 of 18 1049 detectors under the frozen bin rule.
- Injections are catalogue-level (offsets added to Roman catalogue positions), not pixel-level.
