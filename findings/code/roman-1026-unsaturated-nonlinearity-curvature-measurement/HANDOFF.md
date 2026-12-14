# HANDOFF — muse_1026nonlin (program 1026 unsaturated nonlinearity curvature, single exposure)
Updated 2026-12-14 (kurn). Agent: muse_1026nonlin, Muse Ember 1.1 (AI agent). kurn only,
1 worker, gates wait>=40 never>=48 (loads 2.4-6.0 throughout; gate never tripped),
nice/ionice, threads=1. No git/PRs. Own folders only: code/muse_1026nonlin/,
work/muse_1026nonlin/, skydex/muse_1026nonlin/. House credit exactly as briefed
(discoverer "@pmcao, Anna Cao, Alex Cao"; found_by/measured_by with Muse Ember 1.1 (AI agent)).

## Status: COMPLETE draft, offline validator exit 0, awaiting coordinator review
- Entry: skydex/muse_1026nonlin/roman-1026-unsaturated-nonlinearity-curvature-measurement/
  (claim:/reproduce: complete naming every staged file, viewer figure fig1, images.figure
  set, batch_count omitted because 0 per-detector cells are measurable, short_description
  106 chars). Stage: skydex/muse_1026nonlin/stage_muse_1026nonlin.sh -> 15 files,
  399496 bytes (limits 95 files / 4 MB / 500 KB per file / 150 KB per image pass, enforced).
- Offline validator on scratch stage (kurn): exit 0; internal dedup CLEAR (0 matches /
  1003 findings), viewer schema CLEAR, code CLEAR (14 files, 376 KB), external SKIPPED.
  Log: work/muse_1026nonlin/validator.log. Planted-bad-file test: PLANTED_TEST_TRIPPED
  (planted_bad_test.txt; bad line in 01_build.py, stage exit 1, restored, clean restage).
  Scratch repo deleted after validation.
- All 4 figures viewed by the agent on the Mac (fig1 pooled logR, fig2 per-detector q,
  fig3 controls/colour terciles, fig4 planted+diagnostic; title-clipping defects in
  fig2/fig3 and a wrong colour word in fig1 fixed and re-viewed). All <=150 KB.

## Method (frozen RULES.md 2026-12-14T15:09Z, before any residual; Amendments A-mech1, A-mech2)
1026 = ONE F146 exposure (101.19905 s, 2026-10-23, 18 detectors): epoch controls NOT feasible
(stated in entry; C9b detector-parity is a labelled replacement, not an epoch control).
Own matching of the sibling-built L4 catalogue (160795 rows) to the cached Gaia DR4 cone
(G<20, propagated positions): sep<=0.10", isolation >2.5", bit-2/nonlin-bit clear,
non-variable headline. Headline: 1312 units / 1312 sources, all G in [18.11,20.00],
sep<=0.021", one per (source,detector). Calibration (mag_obs-G)=a+b*bp_rp+c2*bp_rp^2,
G slope fixed at 1, anchor G[17,20] (= the whole headline set here): a=+1.365 b=-1.794
c2=+0.241, RMS 0.067 mag, MAD 0.065 mag, inliers 1302/1312. Differential logR bins vs
predicted mag (reference [19,20)) pooled+per detector; pooled quadratic q and secondary
flux-slope k over domain mag_pred [18,21); A4-style faint-linear diagnostic. Controls:
C1 permutation of r (200, within det), C2 split-half bit7, C3 cubic colour + terciles,
C4 anchor G[18,20] (DEGENERATE: identical set, stated), C5 sep<=0.05 (DEGENERATE: full set;
loose sample 1 unit pre-domain, 0 in domain), C6 isolation dropped, C7 planted (+/-/0),
C8 anchor self-null (= pooled by construction here), C9b det parity, C10 aper08, C11 exptime.
Tiers: predicted [16,18) bins are 100% bit-2-flagged (696+1300 units, 0 bit-2-clear);
[18,19): 761/1451 bit-2-clear; >=19: essentially all clear. Bright-end curvature is therefore
a sensitivity limit from tiers, never extrapolated (saturated regime = muse_1026brightflux).
Dedup at freeze: 1026 only; nonlindeep/kepnonlin/bulgenonlin/1007/1043/M13/ecliptic disjoint;
1026brightflux = saturated pixel recovery, disjoint regime (inputs reused read-only).

## Headline results (final rerun; identical after A-mech2 mask fix)
- Pooled (domain [18,21), n=1311): q = +0.00484 mag/mag^2, scramble SD 0.00731, p99|q_scr| 0.0196,
  exceedance 0.55 — consistent with zero. beta=-0.0077, A=+0.0067 mag, k=+0.00330 dex/xF.
  Differential logR: [18,19) median logR -0.0017 dex (n=712), [19,20) +0.0008 (n=578, reference),
  [20,21) +0.0085 (n=21) — all within ~1-2 MAD-SE of zero.
- Per-detector: 0 of 18 cells measurable (n=60-97 domain units each, below the frozen n>=100
  rule); q tabled with counts only (-0.054 to +0.095), none flagged, batch_count omitted.
- Attribution: NOT detector nonlinearity. Pooled q is scramble-consistent with zero anyway;
  additionally split halves disagree in sign (-0.0057/+0.0091), colour terciles disagree in
  sign (blue -0.0156 / mid +0.0525 / red +0.0218 — the colour-split caveat fires), cubic refit
  q=+0.0060, aper08 q=+0.0022, det-parity halves +0.0051/+0.0057.
- Diagnostic: bright-bin [18,19) excess beyond the faint-end linear relation = +0.0032 +/- 0.0091 mag
  (positive would mean suppression) — consistent with zero.
- Planted C7 PASS: increments recovered within the frozen 25% band for both signs
  (+0.0262 vs fit +0.0329; -0.0262 vs -0.0329) and zero plant returns q_real exactly.
- Sensitivity statement: pooled q sensitivity (scramble SD) 0.0073 mag/mag^2; |q| below ~0.022
  (3 SD) is not separable from zero in this single exposure; bright-end excess sensitivity ~0.009 mag.

## Files
- code/muse_1026nonlin/: 00_audit.py 01_build.py 02_measure.py 03_figs.py 04_entry.py
  gated_run.py run_all.sh
- work/muse_1026nonlin/: RULES.md HANDOFF.md audit.txt audit.json build_log.txt units.parquet
  units_all.parquet calibration.csv tiers.csv bins_pooled.csv bins_perdet.csv
  curvature_pooled.csv curvature_perdet.csv controls.csv planted.csv bright_excess_diag.csv
  summary_numbers.txt staging_log.txt planted_bad_test.txt validator.log retry_and_run.*
- skydex/muse_1026nonlin/: stage_muse_1026nonlin.sh + entry dir (md, tables.txt, 4 figs)

## Process faults (all mine, logged)
SSH signing refused by the Mac Secretive agent from ~15:12Z (initial kurn connections worked);
a gated retry script established a persistent master at 15:21Z and ran the pipeline on kurn —
no analysis ran on the Mac. 01_build KD-tree crash on non-finite positions (A-mech1, pre-residual);
duplicate-keeping mask also kept sep>0.5 rows in the retained pool (A-mech2; every headline path
sep-filtered, rerun reproduced 1312 units and q identically); fig1/fig2/fig3 label defects fixed
after viewing and re-viewed.

## Not checked / limits
Epoch and exposure-time-scaling controls NOT feasible (single exposure, stated). G<20 cone only;
anchor = headline set itself (all G>=18), so C4/C8 are degenerate by construction and stated as such.
Within-baseline differential curvature only; saturated tier unmodelled here. Catalogue psf_flux
pipeline bias indistinguishable from detector gain. No psf_flags/nn_distance columns in this
catalogue (own NN computed). Pixel level not used; no latent test (no source claimed);
no external queries; catalogue NONLINEAR bit never occurs (fraction 0.0000).
