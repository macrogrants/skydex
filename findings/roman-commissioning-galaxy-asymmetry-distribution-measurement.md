---
id: roman-commissioning-galaxy-asymmetry-distribution-measurement
name: "Roman commissioning deep fields - galaxy CAS-type asymmetry distribution measurement"
short_description: CAS-type A distribution for 144 bright extended galaxies in Roman fields 1049/1062/1084
claim: A CAS-type asymmetry index A (180-degree rotation comparison, size-adaptive aperture, centroid minimisation, background/masked-noise correction; RULES.md frozen 2026-12-13 before any real A) was measured on a stratified random sample of bright extended F158 galaxies (18<=m158<=23, semimajor and r50 >=0.20 arcsec, nearest catalogue neighbour >=3 arcsec; 12 per magnitude stratum per field, 143 measurable of 144 attempted) in Roman commissioning programs 1049, 1062 and 1084. Pooled median A is 0.196; at the frozen threshold A>=0.50 the disturbed fraction is 7/143 = 4.9% (Wilson 95% 2.4-9.8%), with per-field fractions 1049 0/48, 1062 3/47, 1084 4/48 (see tables for thresholds 0.35/0.75/1.0 and eligible-population-weighted values). Spearman A-magnitude +0.29 and A-r50 -0.20 pooled. Rotated stamps return the same A by construction (max |delta A| 8.88e-16). Synthetic symmetric stamps pass A>=0.50 at 0/60; asymmetric synthetics with a 0.30-flux companion at 0.9 arcsec recover 24/60 and with a 0.60-flux companion 37/60, so the fraction is a statistic-defined disturbed fraction for this eligible sample, not a merger rate. No new candidate is claimed.
claim_type: measurement
status: candidate
kind: galaxy-asymmetry-distribution-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-commissioning-galaxy-asymmetry-distribution-measurement/ga-ga-1084-25.webp
    label: GA-1084-25 (program 1084, highest-A example; RA 264.886252 Dec +72.957752, m158 21.35, A=1.173); illustration only, no candidate claimed
  - src: findings/assets/roman-commissioning-galaxy-asymmetry-distribution-measurement/ga-ga-1062-01.webp
    label: GA-1062-01 (program 1062, highest-A example; RA 58.658206 Dec -49.065720, m158 19.39, A=0.991); illustration only, no candidate claimed
  - src: findings/assets/roman-commissioning-galaxy-asymmetry-distribution-measurement/ga-ga-1062-25.webp
    label: GA-1062-25 (program 1062, highest-A example; RA 58.147899 Dec -49.444863, m158 21.42, A=0.795); illustration only, no candidate claimed
  - src: findings/assets/roman-commissioning-galaxy-asymmetry-distribution-measurement/ga-ga-1062-28.webp
    label: GA-1062-28 (program 1062, median-A example; RA 58.414334 Dec -49.563259, m158 21.33, A=0.196); illustration only, no candidate claimed
  - src: findings/assets/roman-commissioning-galaxy-asymmetry-distribution-measurement/figure2-arrays.webp
    label: "Disturbed fraction vs A threshold (left), A vs F158 magnitude (centre) and A vs catalogue r50 (right), per program; red line is the frozen threshold 0.50"
  - src: findings/assets/roman-commissioning-galaxy-asymmetry-distribution-measurement/figure3-synthetics.webp
    label: "Synthetic symmetric (null), ratio-0.30 and ratio-0.60 asymmetric stamps through the identical A code; red line is 0.50"
  cutout_label: "L3 sky-cell coadd cutouts, 9.96 arcsec across, F158; red circle is the A aperture (radius r_A, size-adaptive, 0.75-2.0 arcsec)"
  fov_arcsec: 9.96
  scale_label: "9.96 arcsec across (181 pixels at 0.055 arcsec)"
  figure: findings/assets/roman-commissioning-galaxy-asymmetry-distribution-measurement/figure.webp
  figure_caption: "CAS-type A distributions per program for the 144-galaxy stratified sample (measurable n shown per panel); dashed lines at 0.35/0.75/1.0 and solid red at the frozen primary threshold 0.50. A is background-corrected; see the second attached figure for fraction-vs-threshold and A vs magnitude/size."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1049, 1062 and 1084
summary_rows:
- label: Sample
  value: "144 attempted, 143 measurable (12 per mag stratum per field)"
  dim: "PR741 parents read-only, extra cuts m158<=23, semimajor/r50>=0.20 arcsec, nn>=3 arcsec; seed 20261215 in RULES.md"
- label: Pooled A
  value: "median 0.196; A>=0.50 7/143 (4.9%, Wilson95 2.4-9.8%)"
  dim: "per-field counts in claim and tables; thresholds 0.35/0.75/1.0 also tabulated"
- label: A vs magnitude / size
  value: "Spearman A-mag +0.29, A-r50 -0.20 (pooled)"
  dim: "per-field and per-bin values in tables.txt"
- label: Rotated-stamp control
  value: "max |A - A_rot180| = 8.88e-16"
  dim: "same A by construction (code sanity check, not a false-positive control)"
- label: Synthetic recovery at A>=0.50
  value: "symmetric 0/60 pass; asym 0.30 24/60; asym 0.60 37/60"
  dim: "identical A code on model stamps only; not a real-merger completeness"
- label: Known-object / candidate status
  value: "no new candidate claimed"
  dim: "Skydex index check (match.py, 10 arcsec) on the 10 highest-A examples: 2 row(s) returned (see tables.txt for ids). Highest-A stamps are illustrations only."
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Skydex index via code/skydex/match.py."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "A>=0.50 disturbed fraction is statistic-defined for the eligible sample; synthetic recovery bounds what it can mean"
  plot:
    mode: line
    x_label: "A threshold"
    y_label: "Fraction of measurable galaxies with A >= threshold"
    y_ref: 0.1
    series:
    - label: "Program 1049 (n=48)"
      color: "#257de0"
      points:
      - [0.35, 0.042, 0.0]
      - [0.50, 0.000, 0.0]
      - [0.75, 0.000, 0.0]
      - [1.00, 0.000, 0.0]
    - label: "Program 1062 (n=47)"
      color: "#f47230"
      points:
      - [0.35, 0.106, 0.0]
      - [0.50, 0.064, 0.0]
      - [0.75, 0.043, 0.0]
      - [1.00, 0.000, 0.0]
    - label: "Program 1084 (n=48)"
      color: "#2ca02c"
      points:
      - [0.35, 0.083, 0.0]
      - [0.50, 0.083, 0.0]
      - [0.75, 0.021, 0.0]
      - [1.00, 0.021, 0.0]
reproduce:
  command: "See attached code bundle and run_all.sh; 01_sample.py builds the frozen stratified sample from the PR741 parents (read-only), 02_stamps_measure.py renders F158 stamps and measures A with asym.py, 03_controls.py runs rotated/mirrored controls, 04_synthetics.py runs synthetic null/recovery, 05_summary_figs.py tabulates and plots, 05b_checks.py runs the Skydex check, 06_make_entry.py builds this entry. photlib.py is the copied range-request L3 reader."
  data_inputs: "Public Roman bucket L3 coadds by range requests (nothing retained except stamp npz in the work folder) and cached L4 catalogues via the PR741 parents (work/muse_mergers/parent_*.parquet, read-only); Skydex index via match.py"
---

## What was measured

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC). The dated rules file (RULES.md, frozen 2026-12-13 before any real A was computed, attached) defines the parent, cuts, aperture, centroid search, background correction, thresholds and controls. Novelty gate first: the merging-galaxy entry PR741 measured A only as characterisation on its 90 top-ranked/control stamps (explicitly not as evidence), the tidal-stage census PR911 used A>=1.0 only to split S3 from S0 on the same 120 stamps, the jellyfish entry used a directional wedge for cluster tails, and the ring entry is a categorical search. None reports an A distribution vs magnitude/size on a systematic bright-extended sample with a frozen disturbed threshold and synthetic recovery, which is the measurement here. The eligible sample (m158<=23, semimajor and r50 >=0.20 arcsec, catalogue nearest neighbour >=3 arcsec so no neighbour centre sits inside the maximum 2.0 arcsec A aperture) is stratified-drawn 12 per magnitude stratum per field (seed 20261215); close-pair systems inside 3 arcsec are excluded by design, so all fractions below are for this eligible population (parent eligible counts per field are in the tables, and eligible-population-weighted fractions are tabulated there).

## A definition

Stamps are 181x181 px F158 L3 coadds (up to 3 visits, inverse-variance combined). Background is the median of the 3.0-4.9 arcsec annulus, subtracted. The aperture radius is size-adaptive, r_A = clip(3*r50, 0.75, 2.0) arcsec. The rotation centre is searched over integer offsets +-3 px by +-3 px about the catalogue pixel and the centre minimising A_raw is used (ties by smallest offset). A_raw = sum|Iclip - Iclip180| / sum(Iclip) over the aperture (both pixels of a pair finite; negatives clipped after background subtraction, as in the earlier PR741 characterisation). The masked-noise/background term A_bkg is the median, over 8 offset apertures at +-3.2 arcsec and (+-2.3,+-2.3) arcsec, of sum|Bclip - Bclip180| divided by the galaxy denominator; A = A_raw - A_bkg. The primary frozen disturbed threshold is A>=0.50, with 0.35/0.75/1.0 reported as sensitivity. A is a morphology statistic: A>=0.50 is called disturbed here, not a proven merger.

## Results

143 of 144 attempted stamps are measurable (coverage>=0.80 in the A aperture; failures are tabulated in measure.csv). Pooled median A is 0.196 (p10-p90 in tables). At A>=0.50: pooled 7/143 = 4.9% (Wilson 95% 2.4-9.8%); 1049 0/48, 1062 3/47, 1084 4/48. Fractions at 0.35, 0.75 and 1.0, per-field and per-magnitude-stratum fractions, size-bin fractions, percentiles of A, A_raw and A_bkg, and eligible-population-weighted fractions are all in the attached tables (summary.txt) and the attached fraction-vs-threshold figure. Spearman correlations (pooled) are A-magnitude +0.29 and A-r50 -0.20; per-field values are tabulated. nvis158 per stamp is in measure.csv (measurable stamps: 83 with 3 visits, 59 with 2, 1 with 1); the distribution rests mainly on multi-visit coadds and no candidate is claimed from any stamp, so no latent-image candidate test applies to this distribution measurement. The single one-visit stamp happens to be the second-highest A example (GA-1062-01) and is attached as an illustration only, with that status stated here.

## Controls and synthetics

Rotated stamps (180 deg) must give the same A by construction: the statistic compares a stamp with its 180-deg rotation and the centroid search and offset-aperture set are symmetric about the centre. The recomputation on every measurable stamp gives max |A - A_rot180| = 8.88e-16 (mirrored stamps in tables.txt), verifying the code; this is a sanity check, not a false-positive control. Synthetic stamps through the identical A code (180 stamps: symmetric elliptical Gaussians, and the same models plus a companion of flux ratio 0.30 or 0.60 at 0.9 arcsec separation, at two flux levels, noise at the median real-stamp annulus sigma): symmetric pass A>=0.50 at 0/60, ratio-0.30 recover 24/60, ratio-0.60 recover 37/60 (full vs-threshold table in synthetics_summary.txt). The synthetic false-pass and recovery rates bound the meaning of the real fraction: the A>=0.50 fraction counts galaxies whose light is asymmetric at the level these models probe, and neither completeness for real mergers nor a merger rate is claimed.

## Limits and checks

Skydex index check (match.py, 10 arcsec) on the 10 highest-A examples: 2 row(s) returned (see tables.txt for ids). The three highest-A and one median-A stamps are attached as illustrations only; no candidate is claimed from A alone, and an A>=0.50 galaxy may be a merger, a clumpy disk, a blend residual, or an artefact in the coadd. The nn>=3 arcsec eligibility cut removes the closest pairs (which are handled categorically in PR741/PR911), the aperture adapts to catalogue r50 (so A for very large galaxies is truncated at 2.0 arcsec), and 1084 includes the trail-affected field noted in PR741 (its per-field fraction should be read with that in mind). A_bkg exceeds 0.5 for 13 of 144 stamps and the most negative A is -6.58 (GA-1084-16), because in crowded fields an offset background aperture can land on a neighbouring source while the galaxy denominator is small; A_raw percentiles are tabulated alongside A so this tail is visible. Synthetic recovery depends strongly on assigned r50 through the frozen aperture rule (ratio-0.60 models at A>=0.50: r50=0.25 arcsec 0/20, r50=0.40 arcsec 20/20, r50=0.60 arcsec 17/20; at r50=0.25 arcsec the 0.9 arcsec companion lies mostly outside r_A=0.75 arcsec). SIMBAD and other external known-object checks were not run for the sample because no new candidate is claimed; that is recorded here as not checked for the sample as a whole, with only the Skydex-index check above on the highest-A examples.

