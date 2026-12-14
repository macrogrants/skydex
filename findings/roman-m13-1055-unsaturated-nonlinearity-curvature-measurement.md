---
id: roman-m13-1055-unsaturated-nonlinearity-curvature-measurement
name: "Roman M13 program 1055 F146 stare: unsaturated nonlinearity curvature per detector and date vs Gaia prediction (transform-dominated residual; no detector attribution)"
short_description: 'M13 1055 F146 unsaturated curvature vs Gaia: anchor k=-0.0089 is transform-dominated; wide-fit k~0'
claim: 'Measurement only; no new source is claimed. In Roman program 1055 (M13 stare, F146, 66.41 s, two dates 2026-10-02 and 2026-11-04/05), unsaturated startable units (one source, one detector, one date; sat_frac=0, catalogue quality pass, sharpness 0.3-1.3) matched to Gaia DR4 propagated to the Roman epoch within 0.10 arcsec, with second Gaia neighbour at least 2.5 arcsec away and nearest Roman neighbour at least 2.5 arcsec away (strict crowded-core hygiene), give 3955 headline units (date0 1563, date1 2392; colour-guarded fit sample 3877; the cluster core inside 5 arcmin contributes essentially none). A Gaia prediction fitted only on the regressor-side faint anchor (G at least 19.5, 2720 units, residual MAD 0.154 mag) gives the primary transform; differential logR versus predicted magnitude (reference bin predicted mag 20-21) in the brightest populated bin (18-19, n=449) is +0.072 dex pooled (bright stars brighter than the anchor prediction, not suppressed), and the pooled flux-slope coefficient is k=-0.00889 (permutation SD 0.00060, 200 logR permutations within detector-date by colour strata, exceedance 0.000; per-detector dispersion no larger than label-permuted controls). The frozen attribution guard fails: the colour halves differ (blue k=-0.00519, red k=-0.03340, difference -0.02821 with combined SE 0.00119), and labelled sensitivity transforms collapse the signal (published bright-flux wide transform k=+0.00212; own wide fit k=-0.00081; cubic-colour anchor k=-0.00563; anchor self-null k=+0.00294). A planted curvature increment of 0.005 is recovered as +0.00500 through the identical fit (PASS). Verdict: a flux-dependent residual exists under the faint-anchor transform but is transform/SED-relation dominated; NO detector nonlinearity in the unsaturated regime is attributed, and under wide transforms the curvature is consistent with zero at the |k| about 0.002 level. The saturated regime is out of scope (the M13 bright-flux entry covers it). UNKNOWN-OBJECTS headline = 0 (all units are matched known Gaia/Roman stars).'
claim_type: measurement
status: candidate
kind: unsaturated-nonlinearity-curvature-measurement
batch_count: 16
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
  - src: findings/assets/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/fig_pooled_bins.png
    label: 'Differential logR by predicted-mag bin per date and pooled (reference bin 20-21 at zero); n annotated.'
  - src: findings/assets/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/fig_perdet.png
    label: 'Per-(detector,date) flux-slope k with analytic errors; grey band is the 99th percentile of permutation |k|; blue points pass the frozen measurable rule.'
  - src: findings/assets/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/fig_colour.png
    label: 'Left: colour-split k (blue vs red halves differ strongly). Right: k under labelled sensitivity transforms and the anchor self-null.'
  - src: findings/assets/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/fig_controls.png
    label: 'Left: pooled k under isolation/separation tiers T2-T5 (T4 loose-separation tier has n=24). Right: planted, permutation, dispersion and split-half control numbers.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/fig_pooled_bins.png
  figure_caption: "Differential logR (Roman over Gaia-predicted flux) by Gaia-predicted F146 magnitude bin, per date and pooled, reference bin predicted mag 20-21. The brightest populated bin is brighter than the faint-anchor prediction; the controls show this is transform-dominated, not detector suppression."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1055 M13 unsaturated nonlinearity curvature measurement roman-m13-1055-unsaturated-nonlinearity-curvature-measurement
- M13 (NGC 6205) F146 stare, date0 2026-10-02 and date1 2026-11-04/05
- Distinct from the M13 bright-flux saturated recovery (saturated regime; this entry is unsaturated only)
- Distinct from muse_m13bf brighter-fatter (PSF shape vs flux; no Gaia prediction)
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13 stare); public products via STScI MAST; Gaia DR4 cached cone (read-only reuse)"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055 (M13); Gaia DR4
  release: First public Roman commissioning release; startable time-series table and Gaia DR4 cone reused read-only
reproduce:
  command: "bash findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/run_all.sh (run from the project root on kurn; steps are load-gated at 40, never started at 48 or above, 1 worker, nice/ionice, single-threaded)"
  files:
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/run_all.sh
    label: 'attached file run_all.sh'
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/RULES.md
    label: 'attached file RULES.md'
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/00_audit.py
    label: 'attached file 00_audit.py'
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/00b_counts.py
    label: 'attached file 00b_counts.py'
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/01_build.py
    label: 'attached file 01_build.py'
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/02_fit.py
    label: 'attached file 02_fit.py'
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/03_measure.py
    label: 'attached file 03_measure.py'
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/04_pixels.py
    label: 'attached file 04_pixels.py'
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/05_figs.py
    label: 'attached file 05_figs.py'
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/06_entry.py
    label: 'attached file 06_entry.py'
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/gated_run.py
    label: 'attached file gated_run.py'
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/calcut.py
    label: 'attached file calcut.py'
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/common.py
    label: 'attached file common.py'
  - path: findings/code/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/tables.txt
    label: 'attached file tables.txt'
  - path: findings/assets/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/fig_pooled_bins.png
    label: 'attached figure fig_pooled_bins.png'
  - path: findings/assets/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/fig_perdet.png
    label: 'attached figure fig_perdet.png'
  - path: findings/assets/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/fig_colour.png
    label: 'attached figure fig_colour.png'
  - path: findings/assets/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement/fig_controls.png
    label: 'attached figure fig_controls.png'
  - path: findings/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement.md
    label: 'this entry'
  data_inputs: "work/m13 startable table (read-only), Gaia DR4 cone from the M13 DR4 work (read-only), published M13 bright-flux transform coefficients quoted for sensitivity S-A only, muse_m13bf slim catalogues and L2 range reads for the pixel subset. No new downloads except L2 range-read stamps (nothing retained)."
summary_rows:
- label: "Sample (frozen)"
  value: "3955 headline units (date0 1563, date1 2392); colour-guarded fit sample 3877; 16 of 29 detector-date groups measurable"
  dim: "Unsaturated (sat_frac=0), Gaia separation at most 0.10 arcsec, Gaia isolation and Roman nearest neighbour at least 2.5 arcsec; core inside 5 arcmin essentially absent"
- label: "Pooled curvature (primary anchor transform)"
  value: "k=-0.00889 +- 0.00047; date0 k=-0.00526, date1 k=-0.01079; quadratic q=-0.0994 mag/mag2"
  dim: "k>0 would mean bright-end suppression; the measured k is negative (bright excess) under the faint-anchor transform"
- label: "Attribution guard"
  value: "FAILS: colour halves differ by -0.02821 (combined SE 0.00119); wide-transform k=-0.00081 consistent with zero"
  dim: "Reported as transform/SED-relation dominated residual; no detector nonlinearity attributed"
- label: "UNKNOWN-OBJECTS"
  value: "0 headline (measurement; no object claimed)"
  dim: "All units are matched known Gaia/Roman stars"
---

## Evidence

Rules were frozen in a dated file on 2026-12-14 before any Gaia-predicted flux, logR, or curvature statistic was computed (Amendment A1, a sign-convention mechanics fix in the k estimator with the first run discarded, is dated in the attached rules). Dedup at freeze: the Wave-32 nonlinearity siblings cover disjoint footprints (deep fields 1049/1062/1084, Kepler 1087, bulge 1054), and published M13 entries cover the saturated regime (bright-flux recovery), brighter-fatter PSF shape, variables, and other observables — none measures unsaturated photometric residual curvature per detector/date in 1055. The Skydex 1055 index has no unsaturated-nonlinearity entry. Counts-only audit before freezing: the startable table holds 560789 source-detector-date rows; strict hygiene (separation, Gaia isolation, Roman isolation, unsaturated) leaves an outer-field isolated sample by construction, and my own DR4 match agrees with the sibling M13 DR4 match on 99.96% of common tight matches (date1 cross-check in the tables).

## Measured

- **Transform (primary):** fitted only on regressor-side faint-anchor headline units (G at least 19.5, 2720 units, 2525 kept after clipping, residual MAD 0.154 mag): m_pred = a + b*(G-19.5) + c*(bp_rp-1) + d*(bp_rp-1)^2 with coefficients in the tables (anchor slope b is shallower than wide-fit slopes, the expected faint-end attenuation signature). Labelled sensitivities: S-A published bright-flux linear coefficients (wide fit on unsaturated controls), S-B own wide fit, S-C cubic-colour anchor. Measurement units use the anchor 1-99 percentile colour range.
- **Binned differential logR (primary transform, reference predicted mag 20-21):** pooled dlogR = +0.0720 dex at [18,19) (n=449), +0.0104 at [19,20) (n=1316), 0 at [20,21) (n=1930); the [17,18) bin has n=6 pooled and is not interpreted. Per-date values and per-detector-date bins are tabled. The sign is bright-end EXCESS (brighter than anchor prediction), opposite to flux suppression.
- **Flux-slope k (logR = alpha - k*x, x=1 at predicted mag 20.5):** pooled k=-0.00889 +- 0.00047 (analytic), date0 k=-0.00526 +- 0.00080, date1 k=-0.01079 +- 0.00060; quadratic q (group intercepts) = -0.0994 +- 0.0028 mag/mag2. Amplitude A (bright minus faint dm) = -0.180 mag pooled. Per-detector-date k for the 16 measurable groups (of 29 present) is tabled and plotted; most measurable groups are negative (excess sign), detector dispersion real 0.00536 versus detector-label permutation median 0.00687 (no detector excess dispersion).
- **Permutation control C1:** permuting logR within (detector-date by colour-tertile) strata (200 reps): SD 0.00060, 99th percentile of |k| 0.00412, fraction at least the real pooled |k| = 0.000; max-group exceedance 0.000. The primary-transform residual trend is not a permutation artefact.
- **Colour split C2 (attribution guard):** blue-half k=-0.00519 +- 0.00058, red-half k=-0.03340 +- 0.00104; difference -0.02821 +- 0.00119. The halves disagree in magnitude by far more than their errors: a common detector gain curve cannot produce this; the trend is colour/transform associated.
- **Anchor self-null and transform sensitivities C3:** k inside the anchor units = +0.00294 +- 0.00125; under S-A (published wide coefficients) k=+0.00212 +- 0.00046 (opposite sign), under S-B (own wide fit) k=-0.00081 +- 0.00045 (consistent with zero), under S-C (cubic colour) k=-0.00563 +- 0.00046. The curvature therefore collapses or flips under wide-baseline transforms: it is dominated by the faint-anchor extrapolation, not by detector counts.
- **Isolation/separation tiers C5:** T2 (Roman neighbour 1.5-2.5 arcsec) k=-0.00512 (n=6107), T3 (separation at most 0.05 arcsec) k=-0.00878 (n=3730) — same transform, so these test crowding hygiene on the primary scale; T5 (no Gaia isolation) has n=26 and T4 (loose separation 0.10-0.50 arcsec) n=24 with k=+0.194: both tiers are near-empty under the other strict cuts in this crowded field and carry no interpretation beyond their stated counts. Radial strata C6: headline core (r inside 5 arcmin) n=1 (unmeasurable, stated); outer strata tabled.
- **Split halves C8:** gid-parity halves k even=-0.00901, odd=-0.00920 (same sign, similar size).
- **Aperture diagnostic C7:** median med_ap02/med_psf falls from 0.702 at predicted [20,21) to 0.656 at [18,19) (table attached); a mild brightward catalogue-estimator drift, reported as diagnostic only.
- **Planted validation:** injected increment 0.005 recovered as +0.00500 through the identical clipped fit; PASS=True. Null plant returns the real k exactly.
- **Pixel second way:** seeded subset n_targets=57, fetched 57, PASS 57 (fraction 1.0), saturated-DQ in 5x5 = 0, nonlinear-DQ = 0, aper8/psf ratio range 0.9294117437042367 to 1.2312262852815352. The subset checks the catalogue scale and unsaturated DQ state at the bright end of the headline domain; it does not rescue an attribution the colour and transform controls reject.
- **UNKNOWN-OBJECTS:** 0. No object is claimed; every unit is a matched known source.

## Inferred

Under the frozen detection rule the primary-transform residual passes permutation, date-sign, and colour-sign checks, so a flux-dependent residual of the Roman-versus-Gaia relation exists in this sample. Under the frozen attribution guard it is NOT detector nonlinearity: the colour halves disagree strongly, wide transforms collapse it to zero (or flip its sign), and its sign is bright-end excess rather than suppression. The consistent reading is faint-anchor slope attenuation (anchor b shallower than wide fits) propagating into bright-end extrapolation, i.e. SED-relation curvature of the empirical Gaia-to-F146 transform in a crowded field — the same failure mode the deep-field and bulge siblings documented. The publishable measurement is therefore a limits statement: in the unsaturated regime (predicted mag 17-21.5, isolated outer-field stars), curvature under wide-baseline transforms is consistent with zero at |k| at the 0.002 level, per detector/date groups are tabled, and no bright-end flux suppression is detected. The cluster core remains unmeasured cleanly at any flux: strict isolation removes it, and looser tiers are crowding-dominated (stated as a sensitivity limit, following the bulge sibling).

## Confidence

High for the internal arithmetic (frozen estimator, planted recovery exact, permutation distributions, match cross-check 99.96%). High that the primary-anchor trend is transform-dominated (three independent sensitivity transforms plus the colour split agree). Moderate for the absolute |k| limit level, which inherits the wide-transform slope uncertainty in a crowded field. No confidence is claimed for the core (r inside 5 arcmin) at any brightness.

## Left out

- Saturated regime (sat_frac above 0, most stars brighter than predicted mag about 18): excluded by construction; the M13 bright-flux entry measures it.
- Cluster core: strict isolation leaves n=1 headline unit inside 5 arcmin; core curvature is unmeasured here, not null.
- Bright end below predicted mag 17: no headline units (saturation plus isolation); nothing is claimed brighter than the tabled bins.
- Per-exposure peak-count modelling: units aggregate a full date stare; a counts nonlinearity would also appear here, but the transform controls already reject attribution.
- Latent/persistence test: not applicable (no source claimed), stated in the rules. External catalogues: not queried (all units are matched known sources; no object claimed).

## Open questions

- Would a transform fitted on a wider, cleaner Gaia baseline (for example with spectroscopic or multi-filter Roman colours per star) reveal any residual per-detector curvature above the |k| about 0.002 level reached here?
- Does the deep-field sibling F146-equivalent behaviour (single filter here) match this field at the same wide-transform limit?

## Reproduce

The attached code bundle contains the frozen dated rules with Amendment A1, the gated run_all.sh, every pipeline script in order (counts audit, own DR4 match for both dates, anchor plus sensitivity transforms, curvature measurement with controls C1-C8 and planted validation, pixel subset with copied range reader, figures, this entry generator), and the tables bundle with every quoted number.
