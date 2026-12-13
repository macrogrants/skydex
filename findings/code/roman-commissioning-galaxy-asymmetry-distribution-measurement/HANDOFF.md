# muse_galasym HANDOFF

Topic: quantitative CAS-type galaxy asymmetry (A) distribution vs magnitude/size
and disturbed fraction at a frozen threshold, Roman commissioning deep fields
1049/1062/1084. Distinct from PR741 mergers (A as characterisation only on
90 stamps), PR911 tidal stages (categorical S0-S3 on 120), jellyfish
(directional wedge), ring search (categorical). Novelty gate in RULES.md.

## Status: complete draft, not published (no git/PR by agent)

- RULES.md frozen 2026-12-13 04:01 UTC before any real A; Amendment A1
  (reporting only) 2026-12-13 after summary seen. A definition/thresholds
  unchanged: r_A=clip(3*r50,0.75,2.0) arcsec, centroid search +-3px,
  A=A_raw-A_bkg (8 offset apertures), primary threshold A>=0.50.
- Sample: PR741 parents (read-only) + m158 18-23, semimajor/r50>=0.20,
  nn>=3 arcsec; stratified 12/mag-stratum/field, seed 20261215, 144 attempted.
  Stamps OK 144/144, measurable 143 (GA-1062-04 coverage 0.38 at detector edge).
- Results (measurable): pooled median A 0.196 (p10 0.079, p90 0.300);
  A>=0.50: pooled 7/143=4.9% (Wilson95 2.4-9.8%); 1049 0/48, 1062 3/47,
  1084 4/48. At 0.35: 11/143 (7.7%); 0.75: 3/143 (2.1%); 1.0: 1/143 (0.7%).
  Eligible-population weighted A>=0.50: 1049 0.0%, 1062 4.8%, 1084 9.2%,
  pooled 5.0% (eligible 73726). Spearman pooled A-mag +0.29, A-r50 -0.20,
  A-semimajor -0.36. Per-field/mag/size bins and A_raw/A_bkg percentiles
  in summary.txt. A_bkg>0.5 for 13/144 (9 in 1084); min A -6.58
  (GA-1084-16) from crowded-field offset apertures - stated in entry.
- Controls: rotated 180deg max |delta A| 8.88e-16 (same A by construction,
  code sanity only); mirrored same. Synthetics (180, identical code):
  symmetric pass A>=0.50 0/60; asym ratio0.30 (0.9 arcsec companion) 24/60;
  ratio0.60 37/60. Recovery vs r50 strongly aperture-dependent
  (ratio0.60: r50=0.25 0/20, 0.40 20/20, 0.60 17/20) - stated in entry.
- Checks: Skydex match.py (10 arcsec) on 10 highest-A: 2 rows, both
  GA-1084-25 vs roman-j173931p725738-transient table rows at 4.6/5.0 arcsec.
  PR741 clear mergers: nearest >=323 arcsec to any top-10 stamp. No new
  candidate claimed; highest/median-A stamps are illustrations only
  (GA-1084-25 stamp shows a bright-star spike entering the aperture).
  nvis: 83x3, 59x2, 1x1 measurable; single-visit GA-1062-01 is an
  illustration only, latent test not applicable to a distribution claim.
- Figures viewed by agent: fig_A_histograms (per-field A histograms match
  summary counts), fig_A_vs_mag_size_threshold, fig_synthetics, and the
  GA-1084-25 / GA-1062-01 cutouts (non-empty, spike/companion visible).
- Draft: skydex/muse_galasym/roman-commissioning-galaxy-asymmetry-
  distribution-measurement/ (entry + 7 webp images + tables.txt).
  Staging: planted-bad-file dry run exit 1 (grep test works, log in
  stage_planted_log.txt); clean stage exit 0, 21 files, about 346 KB staged,
  short_description 87 chars, images 9-27 KB each.
  Offline validator (check_finding.py --offline, minimal scratch repo,
  internal dedup vacuous there) exit 0, all CLEAR, external SKIPPED;
  log validator_offline.txt. Scratch repos removed after staging.
- Credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
  by Muse Ember 1.1 (AI agent) on the public products". claim:/reproduce:
  complete, images.figure set to the A-histogram figure.

## Not checked / failures
- SIMBAD/NED/Gaia external checks: not run for the sample (no new candidate
  claimed), stated in entry as not checked for the sample as a whole.
- No visual classification of the 143 stamps; A is a statistic, disturbed
  != merger. F106/second-filter confirmation not done (F158 only, by design).
- Close pairs (nn<3 arcsec) excluded by eligibility; no completeness for
  real mergers claimed (synthetic recovery is model-specific only).
- Work footprint ~19 MB in work/muse_galasym (144 stamp npz + chain caches),
  not staged; scripts rebuild stamps from the public bucket.

Paths: code/muse_galasym/ (01_sample, 02_stamps_measure, 03_controls,
04_synthetics, 05_summary_figs, 05b_checks, 06_make_entry, asym, photlib,
run_all.sh), work/muse_galasym/ (RULES.md + outputs above), skydex/muse_galasym/
(entry draft + stage_muse_galasym.sh).
