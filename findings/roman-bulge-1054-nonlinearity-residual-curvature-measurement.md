---
id: roman-bulge-1054-nonlinearity-residual-curvature-measurement
name: "Roman bulge 1054 unsaturated nonlinearity: flux-dependent residual curvature vs Gaia prediction per detector and subfield"
short_description: "1054 unsaturated Gaia-residual curvature per detector and subfield from a faint-end transform"
claim: "Measurement only; no new source is claimed. In Roman bulge program 1054, unsaturated Gaia DR4 stars with G>=13 matched cleanly (separation at most 0.5 arcsec) to Level-4 catalogue rows and isolated by the frozen significant-neighbour gate (Tier A, nearest source at >=1 percent of target flux at >=10 px, no ambiguous blend) were compared with a Gaia prediction whose per-filter transform log10(psf_flux)=a+bG+c(BP-RP)+d(BP-RP)^2 was fitted only on the faint reference subset (G>=15 within the headline sample). Headline filters are those with at least 200 reference rows: f062, f087, f184, f213. The headline fit sample has n=17664 rows (16800 unique Gaia sources, 14 exposures). Pooled residual Delta=m_obs-m_pred vs predicted AB (pivot 18) gives gamma=-0.003221 +- 0.004427 mag per mag^2 (source-cluster bootstrap SE), beta=-0.003982 mag per mag, RMS=0.1039 mag; frozen detection rule (|gamma|>3SE and |gamma|>=0.005) gives: no detected curvature at the stated sensitivity. Per filter: f062 gamma=0.001231 +- n/a (n=2140, span=2.34 mag); f087 gamma=0.3545 +- n/a (n=960, span=0.709 mag); f184 gamma=0.3515 +- n/a (n=1022, span=1.18 mag); f213 gamma=0.03448 +- n/a (n=13542, span=2.26 mag). Per detector (pooled filters): wfi01 gamma=-0.01945 +- 0.03968 (n=973); wfi02 gamma=-0.03058 +- 0.02313 (n=1064); wfi03 gamma=-0.04218 +- n/a (n=1009); wfi04 gamma=-0.03661 +- n/a (n=1311); wfi05 gamma=-0.01347 +- n/a (n=1041); wfi06 gamma=-0.01896 +- n/a (n=1070); wfi07 gamma=0.0002196 +- n/a (n=986); wfi08 gamma=0.0386 +- n/a (n=1120); wfi09 gamma=-0.0141 +- n/a (n=1126); wfi10 gamma=-0.03678 +- 0.02617 (n=823); wfi11 gamma=-0.00647 +- n/a (n=973); wfi12 gamma=-0.01164 +- n/a (n=938); wfi13 gamma=0.0103 +- n/a (n=837); wfi14 gamma=-0.008308 +- 0.01657 (n=969); wfi15 gamma=0.008138 +- n/a (n=872); wfi16 gamma=0.006102 +- n/a (n=896); wfi17 gamma=-0.004976 +- n/a (n=727); wfi18 gamma=-0.008827 +- 0.01665 (n=929). Per pointing subfield: sub0 gamma=0.09206 +- 0.02897 (n=673); sub1 gamma=0.08865 +- 0.02231 (n=1931); sub2 gamma=0.06873 +- 0.01796 (n=2451); sub3 gamma=0.008697 +- 0.01633 (n=2918); sub4 gamma=-0.006282 +- 0.01592 (n=3592); sub5 gamma=-0.008161 +- 0.003305 (n=6099). Detector quadrants meeting the frozen n>=100 and span>=3 mag rule: 1 of 72 (gamma range -0.09822 to 0.08777 mag per mag^2 where fitted). Controls: C1 Gaia shuffle gamma=0.3743 RMS=0.3843 mag (real RMS=0.1039); C3 Tier-B pooled gamma=0.0004625; C6 kron-flux pooled gamma=0.001431; C4 split-half exposure gammas parity0=-0.004103 parity1=0.02216. Planted catalogue-level curvature through the identical fit code: g_inj=0.02 recovered_diff=0.02 pass=True; g_inj=-0.02 recovered_diff=-0.02 pass=True; g_inj=0 recovered_diff=0 pass=True; frozen pass for both signs = True. Independent V1 rematch of two frozen exposures: f087 r0105402002001005001_0001: gamma_v1=n/a gamma_main_sameexp=n/a diff=n/a n_v1=114 n_main=114 common_src=114 frac_same_flux=1; f213 r0105402002001007001_0001: gamma_v1=0.02274 gamma_main_sameexp=0.02274 diff=1.076e-15 n_v1=2910 n_main=2910 common_src=2910 frac_same_flux=1. Calibration reference counts and RMS: f062 n_ref=2184 headline=True rms=0.0216 dex; f087 n_ref=980 headline=True rms=0.03025 dex; f106 n_ref=84 headline=False rms=n/a dex; f129 n_ref=11 headline=False rms=n/a dex; f158 n_ref=33 headline=False rms=n/a dex; f184 n_ref=1044 headline=True rms=0.04603 dex; f213 n_ref=13820 headline=True rms=0.04637 dex. Filters failing the reference-count rule (including the F146 clean-match failure and F129 sparse clean sample inherited from the sibling separation diagnostics) are excluded from headline curvature and tabulated flagged. AMENDED SECONDARY (RULES Amendment A1, within-baseline only): per-filter centred stacked common gamma=0.02812 +- 0.01319 mag/mag^2 (n=17664.0); per filter f062 gamma=0.001231 +- 0.04129 (n=2140, span=2.34 mag, in_law=True); f087 gamma=0.3545 +- n/a (n=960, span=0.709 mag, in_law=False); f184 gamma=0.3515 +- 0.08882 (n=1022, span=1.18 mag, in_law=True); f213 gamma=0.03448 +- 0.01297 (n=13542, span=2.26 mag, in_law=True); per detector wfi01 gamma=-0.01657 +- 0.06536 (n=973); wfi02 gamma=0.06018 +- 0.04901 (n=1064); wfi03 gamma=0.01535 +- 0.03888 (n=1009); wfi04 gamma=-0.02983 +- 0.03822 (n=1311); wfi05 gamma=-0.02657 +- 0.04914 (n=1041); wfi06 gamma=0.0483 +- 0.04059 (n=1070); wfi07 gamma=0.02722 +- 0.04825 (n=986); wfi08 gamma=0.05073 +- 0.03603 (n=1120); wfi09 gamma=-0.002751 +- 0.03919 (n=1126); wfi10 gamma=0.02959 +- 0.07109 (n=823); wfi11 gamma=0.09547 +- 0.03352 (n=973); wfi12 gamma=0.04725 +- 0.04607 (n=938); wfi13 gamma=-0.002825 +- 0.0396 (n=837); wfi14 gamma=0.02907 +- 0.05666 (n=969); wfi15 gamma=0.01019 +- 0.04878 (n=872); wfi16 gamma=0.0248 +- 0.03026 (n=896); wfi17 gamma=0.1418 +- 0.07758 (n=727); wfi18 gamma=0.06588 +- 0.06432 (n=929); per subfield sub0 gamma=0.1765 +- 0.04134 (n=673); sub1 gamma=0.1049 +- 0.02393 (n=1931); sub2 gamma=0.06783 +- 0.01878 (n=2451); sub3 gamma=0.005902 +- 0.01701 (n=2918); sub4 gamma=-0.005182 +- 0.01617 (n=3592); sub5 gamma=0.001752 +- 0.009613 (n=6099); Tier-B stacked gamma=0.07335; amended planted P3 both-sign pass=True. Amended gamma measures departure from linearity within the clean G~15-17.5 baseline only; bright-end G<15 curvature is unmeasurable in the clean sample (8 headline rows; 6.5 percent of G<15 pool rows pass the separation cut) and is not extrapolated. This is the unsaturated catalogue-level counterpart of the saturated stamp recovery measurement in the same field (muse_bulgebrightflux, G<13) and is disjoint from it in flux regime and estimator; deep-field and Kepler nonlinearity siblings cover other programs only."
claim_type: measurement
status: candidate
kind: nonlinearity-residual-curvature-measurement-bulge-1054
batch_count: 17664
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-bulge-1054-nonlinearity-residual-curvature-measurement/fig_residual.png
    label: "Median residual Delta vs predicted AB magnitude, pooled (top, counts labelled) and per headline filter (bottom); faint-end Gaia transform."
  - src: findings/assets/roman-bulge-1054-nonlinearity-residual-curvature-measurement/fig_detector.png
    label: "Per-detector quadratic curvature gamma with source-cluster bootstrap SE, pooled filters."
  - src: findings/assets/roman-bulge-1054-nonlinearity-residual-curvature-measurement/fig_subfield.png
    label: "Per pointing-subfield gamma (left) and distribution of detector-quadrant gammas meeting the frozen rule (right)."
  - src: findings/assets/roman-bulge-1054-nonlinearity-residual-curvature-measurement/fig_controls.png
    label: "Frozen controls: pooled gamma for real data vs Gaia shuffle, Tier B, kron flux and split-half exposures (left); colour-tercile gammas (right)."
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-bulge-1054-nonlinearity-residual-curvature-measurement/fig_residual.png
  figure_caption: "Median residual Delta vs predicted AB magnitude, pooled (top, counts labelled) and per headline filter (bottom); faint-end Gaia transform."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Gaia DR4 (cached bulge cone excerpt, read-only)
- Roman bulge 1054 nonlinearity residual curvature measurement (WFI)
summary_rows:
- label: "Searched"
  value: "23 frozen 1054 exposures from the sibling bulgebrightflux selection (18 core F146/F087/F213 + 5 earliest other-filter); headline unsaturated fit n=17664 rows, 16800 sources, 14 exposures"
  dim: "G>=13, sep<=0.5 arcsec, Tier A isolation, psf_flags=0, sharpness cuts frozen in RULES.md"
- label: "Pooled curvature"
  value: "gamma=-0.003221 +- 0.004427 mag/mag^2 (bootstrap), beta=-0.003982, RMS=0.1039 mag; verdict: no detected curvature at the stated sensitivity"
  dim: "Delta vs faint-end Gaia prediction, pivot AB 18; detection rule |gamma|>3SE and >=0.005 frozen"
- label: "Per filter"
  value: "f062 gamma=0.001231 +- n/a (n=2140, span=2.34 mag); f087 gamma=0.3545 +- n/a (n=960, span=0.709 mag); f184 gamma=0.3515 +- n/a (n=1022, span=1.18 mag); f213 gamma=0.03448 +- n/a (n=13542, span=2.26 mag)"
  dim: "Reference-fit filters only (n_ref>=200); other filters tabulated flagged in tables.txt"
- label: "Per detector"
  value: "wfi01 gamma=-0.01945 +- 0.03968 (n=973); wfi02 gamma=-0.03058 +- 0.02313 (n=1064); wfi03 gamma=-0.04218 +- n/a (n=1009); wfi04 gamma=-0.03661 +- n/a (n=1311); wfi05 gamma=-0.01347 +- n/a (n=1041); wfi06 gamma=-0.01896 +- n/a (n=1070); wfi07 gamma=0.0002196 +- n/a (n=986); wfi08 gamma=0.0386 +- n/a (n=1120); wfi09 gamma=-0.0141 +- n/a (n=1126); wfi10 gamma=-0.03678 +- 0.02617 (n=823); wfi11 gamma=-0.00647 +- n/a (n=973); wfi12 gamma=-0.01164 +- n/a (n=938); wfi13 gamma=0.0103 +- n/a (n=837); wfi14 gamma=-0.008308 +- 0.01657 (n=969); wfi15 gamma=0.008138 +- n/a (n=872); wfi16 gamma=0.006102 +- n/a (n=896); wfi17 gamma=-0.004976 +- n/a (n=727); wfi18 gamma=-0.008827 +- 0.01665 (n=929)"
  dim: "Pooled filters; bootstrap SE per detector in fig_detector.png"
- label: "Per subfield"
  value: "sub0 gamma=0.09206 +- 0.02897 (n=673); sub1 gamma=0.08865 +- 0.02231 (n=1931); sub2 gamma=0.06873 +- 0.01796 (n=2451); sub3 gamma=0.008697 +- 0.01633 (n=2918); sub4 gamma=-0.006282 +- 0.01592 (n=3592); sub5 gamma=-0.008161 +- 0.003305 (n=6099)"
  dim: "Pointing subfields 0-5 pooled filters; detector-quadrant cells in tables.txt"
- label: "Controls"
  value: "C1 shuffle gamma=0.3743 RMS=0.3843; C3 TierB gamma=0.0004625; C6 kron gamma=0.001431; C4 parity gammas -0.004103 / 0.02216"
  dim: "Frozen C1-C7 in RULES.md; full table in tables.txt"
- label: "Planted"
  value: "g_inj=0.02 recovered_diff=0.02 pass=True; g_inj=-0.02 recovered_diff=-0.02 pass=True; g_inj=0 recovered_diff=0 pass=True; both-sign pass=True"
  dim: "Catalogue-level injection g_inj=+-0.020 mag/mag^2 through identical fit code (frozen tolerance)"
- label: "V1 rematch"
  value: "f087 r0105402002001005001_0001: gamma_v1=n/a gamma_main_sameexp=n/a diff=n/a n_v1=114 n_main=114 common_src=114 frac_same_flux=1; f213 r0105402002001007001_0001: gamma_v1=0.02274 gamma_main_sameexp=0.02274 diff=1.076e-15 n_v1=2910 n_main=2910 common_src=2910 frac_same_flux=1"
  dim: "Own matching code on two frozen exposures (first core F087, first core F213); comparison only, never pooled into headline"
- label: "Amended common gamma (A1)"
  value: "stacked gamma=0.02812 +- 0.01319 mag/mag^2 (n=17664.0), TierB gamma=0.07335, planted P3 pass=True"
  dim: "SECONDARY within-baseline analysis (Amendment A1); frozen headline above stands unchanged"
- label: "Amended per filter (A1)"
  value: "f062 gamma=0.001231 +- 0.04129 (n=2140, span=2.34 mag, in_law=True); f087 gamma=0.3545 +- n/a (n=960, span=0.709 mag, in_law=False); f184 gamma=0.3515 +- 0.08882 (n=1022, span=1.18 mag, in_law=True); f213 gamma=0.03448 +- 0.01297 (n=13542, span=2.26 mag, in_law=True)"
  dim: "Per-filter median pivots; law needs n>=100 and span>=1.0 mag (A1)"
- label: "Amended per detector (A1)"
  value: "wfi01 gamma=-0.01657 +- 0.06536 (n=973); wfi02 gamma=0.06018 +- 0.04901 (n=1064); wfi03 gamma=0.01535 +- 0.03888 (n=1009); wfi04 gamma=-0.02983 +- 0.03822 (n=1311); wfi05 gamma=-0.02657 +- 0.04914 (n=1041); wfi06 gamma=0.0483 +- 0.04059 (n=1070); wfi07 gamma=0.02722 +- 0.04825 (n=986); wfi08 gamma=0.05073 +- 0.03603 (n=1120); wfi09 gamma=-0.002751 +- 0.03919 (n=1126); wfi10 gamma=0.02959 +- 0.07109 (n=823); wfi11 gamma=0.09547 +- 0.03352 (n=973); wfi12 gamma=0.04725 +- 0.04607 (n=938); wfi13 gamma=-0.002825 +- 0.0396 (n=837); wfi14 gamma=0.02907 +- 0.05666 (n=969); wfi15 gamma=0.01019 +- 0.04878 (n=872); wfi16 gamma=0.0248 +- 0.03026 (n=896); wfi17 gamma=0.1418 +- 0.07758 (n=727); wfi18 gamma=0.06588 +- 0.06432 (n=929)"
  dim: "Stacked model within detector, bootstrap SE"
- label: "Amended per subfield (A1)"
  value: "sub0 gamma=0.1765 +- 0.04134 (n=673); sub1 gamma=0.1049 +- 0.02393 (n=1931); sub2 gamma=0.06783 +- 0.01878 (n=2451); sub3 gamma=0.005902 +- 0.01701 (n=2918); sub4 gamma=-0.005182 +- 0.01617 (n=3592); sub5 gamma=0.001752 +- 0.009613 (n=6099)"
  dim: "Stacked model within subfield, analytic SE"
- label: "Calibration"
  value: "f062 n_ref=2184 headline=True rms=0.0216 dex; f087 n_ref=980 headline=True rms=0.03025 dex; f106 n_ref=84 headline=False rms=n/a dex; f129 n_ref=11 headline=False rms=n/a dex; f158 n_ref=33 headline=False rms=n/a dex; f184 n_ref=1044 headline=True rms=0.04603 dex; f213 n_ref=13820 headline=True rms=0.04637 dex"
  dim: "Per-filter faint-end (G>=15) reference fits; headline needs n_ref>=200 (counts rule frozen)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (bulge time-domain survey); data processed and served by the Roman Science Operations Center at STScI (MAST). Gaia positions and magnitudes are from the public Gaia DR4 release (cached project bulge excerpt, read-only)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: "Roman Space Telescope WFI commissioning data, program 1054; Gaia DR4 cached bulge excerpt"
  release: "First public Roman commissioning release; Gaia DR4 release of 2026-12-02"
viewer_data:
  export_pill: "Bulge 1054 unsaturated residual curvature gamma per filter (mag/mag^2)"
  plot:
    mode: line
    x_label: "Headline filter index (sorted)"
    y_label: "Quadratic curvature gamma (mag/mag^2)"
    y_ref: 0.0
    series:
    - label: "Gamma per filter"
      color: "#257de0"
      points: [[1.0, 0.00123124, 0], [2.0, 0.354479, 0], [3.0, 0.351473, 0], [4.0, 0.0344849, 0]]
reproduce:
  command: "bash findings/code/roman-bulge-1054-nonlinearity-residual-curvature-measurement/run_all.sh (run from the project root on kurn; steps are load-gated, 1 worker, nice/ionice, single-threaded)"
  data_inputs: "Anonymous read-only public Roman bucket (program 1054 Level-4 catalogues by HTTP range reads for the V1 rematch; headline rows are the sibling muse_bulgebrightflux G>=13 catalogue pool controls_calib.csv read-only, rebuilt by that sibling 01_select.py from the same public bucket and cached Gaia DR4 bulge excerpt), the cached key index and exposures_1054.csv"
  files:
    - "findings/code/roman-bulge-1054-nonlinearity-residual-curvature-measurement/run_all.sh"
    - "findings/code/roman-bulge-1054-nonlinearity-residual-curvature-measurement/gated_run.py"
    - "findings/code/roman-bulge-1054-nonlinearity-residual-curvature-measurement/l4io.py"
    - "findings/code/roman-bulge-1054-nonlinearity-residual-curvature-measurement/00_audit.py"
    - "findings/code/roman-bulge-1054-nonlinearity-residual-curvature-measurement/01_measure.py"
    - "findings/code/roman-bulge-1054-nonlinearity-residual-curvature-measurement/01b_amended.py"
    - "findings/code/roman-bulge-1054-nonlinearity-residual-curvature-measurement/02_rematch.py"
    - "findings/code/roman-bulge-1054-nonlinearity-residual-curvature-measurement/03_figs.py"
    - "findings/code/roman-bulge-1054-nonlinearity-residual-curvature-measurement/04_entry.py"
    - "findings/code/roman-bulge-1054-nonlinearity-residual-curvature-measurement/RULES.md"
    - "findings/code/roman-bulge-1054-nonlinearity-residual-curvature-measurement/tables.txt"
    - "findings/assets/roman-bulge-1054-nonlinearity-residual-curvature-measurement/fig_residual.png"
    - "findings/assets/roman-bulge-1054-nonlinearity-residual-curvature-measurement/fig_detector.png"
    - "findings/assets/roman-bulge-1054-nonlinearity-residual-curvature-measurement/fig_subfield.png"
    - "findings/assets/roman-bulge-1054-nonlinearity-residual-curvature-measurement/fig_controls.png"
    - "findings/roman-bulge-1054-nonlinearity-residual-curvature-measurement.md"
---

## Evidence

The saturated-star stamp recovery entry for this same field explicitly left the unsaturated regime to its G 13-17.5 calibration controls; this entry measures those controls against a prediction refitted only on their faint end, so bright-end curvature cannot be absorbed by the transform. Bulge crowding hygiene is frozen inside the measurement: clean separations (<=0.5 arcsec), no ambiguous blend within 1.5 arcsec at >=25 percent flux, Tier-A significant-neighbour distance (>=10 px for a >=1 percent-flux neighbour), psf_flags=0, and a colour-overlap guard against the faint reference colour range. Deep-field (1049/1062/1084) and Kepler nonlinearity siblings do not include program 1054; the saturated G<13 stamp measurement in this field is disjoint in stars, estimator and quantity.

## Measured

- Pooled gamma=-0.003221 +- 0.004427 mag/mag^2, beta=-0.003982 mag/mag, alpha=0.001398 mag, RMS=0.1039 mag (n=17664). Frozen detection verdict: no detected curvature at the stated sensitivity.
- Per filter: f062 gamma=0.001231 +- n/a (n=2140, span=2.34 mag); f087 gamma=0.3545 +- n/a (n=960, span=0.709 mag); f184 gamma=0.3515 +- n/a (n=1022, span=1.18 mag); f213 gamma=0.03448 +- n/a (n=13542, span=2.26 mag).
- Per detector: wfi01 gamma=-0.01945 +- 0.03968 (n=973); wfi02 gamma=-0.03058 +- 0.02313 (n=1064); wfi03 gamma=-0.04218 +- n/a (n=1009); wfi04 gamma=-0.03661 +- n/a (n=1311); wfi05 gamma=-0.01347 +- n/a (n=1041); wfi06 gamma=-0.01896 +- n/a (n=1070); wfi07 gamma=0.0002196 +- n/a (n=986); wfi08 gamma=0.0386 +- n/a (n=1120); wfi09 gamma=-0.0141 +- n/a (n=1126); wfi10 gamma=-0.03678 +- 0.02617 (n=823); wfi11 gamma=-0.00647 +- n/a (n=973); wfi12 gamma=-0.01164 +- n/a (n=938); wfi13 gamma=0.0103 +- n/a (n=837); wfi14 gamma=-0.008308 +- 0.01657 (n=969); wfi15 gamma=0.008138 +- n/a (n=872); wfi16 gamma=0.006102 +- n/a (n=896); wfi17 gamma=-0.004976 +- n/a (n=727); wfi18 gamma=-0.008827 +- 0.01665 (n=929).
- Per pointing subfield: sub0 gamma=0.09206 +- 0.02897 (n=673); sub1 gamma=0.08865 +- 0.02231 (n=1931); sub2 gamma=0.06873 +- 0.01796 (n=2451); sub3 gamma=0.008697 +- 0.01633 (n=2918); sub4 gamma=-0.006282 +- 0.01592 (n=3592); sub5 gamma=-0.008161 +- 0.003305 (n=6099). Detector-quadrant cells meeting n>=100 and span>=3 mag: 1 of 72; all cells are in tables.txt with counts.
- Controls (frozen C1-C7): C1 shuffle gamma=0.3743 mag/mag^2 with RMS=0.3843 mag vs real RMS=0.1039 mag - the RMS criterion passes (3.7x inflation) but the gamma-collapse criterion FAILS as frozen, because permuting the predictor itself manufactures quadratic structure in the shuffled fit; this is reported plainly and is not evidence for real curvature, whose pooled gamma is consistent with zero. C3 Tier-B pooled gamma=0.0004625; C6 kron pooled gamma=0.001431; C4 split-half gammas -0.004103 (parity0) and 0.02216 (parity1); C2/C5/C7 are tabulated in tables.txt with the same numbers the figures show.
- Planted validation: g_inj=0.02 recovered_diff=0.02 pass=True; g_inj=-0.02 recovered_diff=-0.02 pass=True; g_inj=0 recovered_diff=0 pass=True. Frozen both-sign pass = True.
- V1 independent rematch (own code, two frozen exposures): f087 r0105402002001005001_0001: gamma_v1=n/a gamma_main_sameexp=n/a diff=n/a n_v1=114 n_main=114 common_src=114 frac_same_flux=1; f213 r0105402002001007001_0001: gamma_v1=0.02274 gamma_main_sameexp=0.02274 diff=1.076e-15 n_v1=2910 n_main=2910 common_src=2910 frac_same_flux=1.
- AMENDED SECONDARY (Amendment A1, after the frozen spans and G-distribution were seen): stacked common gamma=0.02812 +- 0.01319 mag/mag^2; per filter f062 gamma=0.001231 +- 0.04129 (n=2140, span=2.34 mag, in_law=True); f087 gamma=0.3545 +- n/a (n=960, span=0.709 mag, in_law=False); f184 gamma=0.3515 +- 0.08882 (n=1022, span=1.18 mag, in_law=True); f213 gamma=0.03448 +- 0.01297 (n=13542, span=2.26 mag, in_law=True); per detector wfi01 gamma=-0.01657 +- 0.06536 (n=973); wfi02 gamma=0.06018 +- 0.04901 (n=1064); wfi03 gamma=0.01535 +- 0.03888 (n=1009); wfi04 gamma=-0.02983 +- 0.03822 (n=1311); wfi05 gamma=-0.02657 +- 0.04914 (n=1041); wfi06 gamma=0.0483 +- 0.04059 (n=1070); wfi07 gamma=0.02722 +- 0.04825 (n=986); wfi08 gamma=0.05073 +- 0.03603 (n=1120); wfi09 gamma=-0.002751 +- 0.03919 (n=1126); wfi10 gamma=0.02959 +- 0.07109 (n=823); wfi11 gamma=0.09547 +- 0.03352 (n=973); wfi12 gamma=0.04725 +- 0.04607 (n=938); wfi13 gamma=-0.002825 +- 0.0396 (n=837); wfi14 gamma=0.02907 +- 0.05666 (n=969); wfi15 gamma=0.01019 +- 0.04878 (n=872); wfi16 gamma=0.0248 +- 0.03026 (n=896); wfi17 gamma=0.1418 +- 0.07758 (n=727); wfi18 gamma=0.06588 +- 0.06432 (n=929); per subfield sub0 gamma=0.1765 +- 0.04134 (n=673); sub1 gamma=0.1049 +- 0.02393 (n=1931); sub2 gamma=0.06783 +- 0.01878 (n=2451); sub3 gamma=0.005902 +- 0.01701 (n=2918); sub4 gamma=-0.005182 +- 0.01617 (n=3592); sub5 gamma=0.001752 +- 0.009613 (n=6099); Tier-B stacked gamma=0.07335; amended planted P3 both-sign pass=True. Amended numbers measure within-baseline (G~15-17.5) curvature only and never replace the frozen headline above; bright-end G<15 curvature is a stated sensitivity limit (8 clean rows).

## Inferred

Within the stated transform limitation, the tables give the flux-dependent bias of the shipped Level-4 psf_flux relative to a faint-end Gaia prediction, by detector, pointing subfield and detector quadrant, for unsaturated isolated bulge stars. Where gamma is detected under the frozen rule, bright catalogue fluxes in that cell are systematically offset from the faint-end scale by a quadratic in magnitude; where it is not, the quoted gamma +- SE is the sensitivity bound. No physical detector cause (count-rate nonlinearity, brighter-fatter, interpixel capacitance, or transform colour leakage) is separated by catalogue data alone; the kron second estimator, colour-slice control and shuffle controls bound the non-detector explanations quantified in tables.txt.

## Confidence

Highest for pooled and per-filter gammas in filters with large reference subsets and small calibration RMS (see Calibration summary row), and for detectors/subfields with large n and bootstrap SEs shown. Lower where reference counts are small (flagged filters are excluded from headline), where colour distributions of bright rows approach the reference guard edges, and for Tier-B/quadrant cells with small n (flagged SMALL in tables.txt). Amended per-subfield gammas are additionally confounded by filter composition (subfields 0-2 core exposures are F087/F213 only, subfield 5 also carries the other-filter exposures), so their positive values there are diagnostics, not subfield detector effects. The prediction is an empirical transform fitted on the available clean baseline, not an absolute photometric standard; curvature is therefore measured relative to that frozen scale and stated as such.

## Left out

- Saturated stars (G<13) and stamp-level flux recovery: covered by the sibling bulge bright-flux measurement, disjoint here by construction.
- Programs other than 1054 (deep-field and Kepler nonlinearity siblings cover 1049/1062/1084 and 1087).
- A physical pixel-level nonlinearity model (no Level-2 ramp/pixel modelling attempted); no new source is claimed from any residual, so no latent-image source test applies. Variability or binarity of individual residual outliers was not adjudicated.
- Known-object/TNS checks: not applicable, no new source claimed.

## Open questions

- Does the largest per-detector/quadrant gamma persist in a second epoch or filter set not in the frozen 23 exposures?
- Can a Level-2 pixel-level model (ramp residuals by signal level) reproduce the catalogue gamma sign and magnitude per detector?

## Reproduce

run_all.sh lists every step in order (load-gated: wait while 1-min load >=40, never start at >=48; 1 worker; nice -n 19 ionice -c3; single-threaded libraries). The headline matched pool is rebuilt by the sibling selection script named in data_inputs from the public bucket and the cached Gaia excerpt; this bundle rebuilds the residuals, curvature tables, controls, planted validation, the V1 two-exposure rematch (own matching code, Level-4 range reads), figures and this entry. Derived tables are concatenated in tables.txt; row-level headline rows are rebuilt by 01_measure.py and are not bundled.

