---
id: roman-tde-classifier-v1-targets
name: 'A TDE classifier for Roman alert data clears both its design targets after one feature-physics correction'
short_description: 'Temperature-tracking fixes the NIR colour flaw: TDE recovery jumps 18% → 87% at 90% purity on real Roman alert data'
claim: 'Re-training the transfer-learning tidal-disruption-event classifier for Roman alert data with corrected feature physics — temperature tracking on the densely sampled F106–F129 colour pair with a measurable-colour mask, replacing the failed "hot blue to red fade" near-infrared colour specification — yields, on a byte-identical injection pool of 624 augmented Hourglass tidal disruption events (39 templates, redshift 0.25–2.0) rendered with 1,634 contaminants into the real RAPID Avro schema 00.10 and evaluated leakage-free (five folds disjoint in template identity, per-fold isotonic calibration): 90.3% purity at 86.9% completeness for TDE detection on the held-out pool, with the Gold operating tier at 89.0% completeness and 90.1% purity (threshold 0.59) or 84.6% completeness and 95.6% purity (threshold 0.80) — clearing both of the program design targets (at least 80% completeness and 90% purity) simultaneously, up from 18.1% completeness and 30% pool purity for the v0 cut-based classifier on the identical pool. The correction is quantified: F106−F129 peak colour is measurable for 94–95% of detected TDEs at every redshift (the v0 F106−F184 axis collapsed to 44% measurability above redshift 1.5), making completeness flat in redshift (0.85–0.90 in all bins, against v0 0.47 falling to 0.06) and in magnitude (70% recovery where v0 recovered none at peak magnitudes 26–28); AGN leakage falls from 0.314 to 0.055 (0.008 at the high-purity threshold) and superluminous-supernova leakage from 0.313 to 0.026. At realistic alert-stream contamination ratios the graded model improves purity 17–38 times over v0 (0.0008 to 0.013–0.030) but remains prior-dominated — the quantified residual gap that candidate pre-filtering and stream-prior recalibration must close.'
claim_type: measurement
status: published
kind: transient classifier validation (tidal disruption events; Roman alert-stream simulation)
moving: false
discoverer: '@pmcao, GLM-5 multi-agent research program'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers: []
viewer_data:
  export_pill: "TDE classifier v1 · 86.9% completeness @ 90.3% purity · flat in redshift (v0: 0.47→0.06) · both design targets cleared"
  plot:
    mode: points
    title: "TDE recovery vs redshift: the v0 colour-axis collapse and the v1 temperature-tracking fix"
    x_label: "Redshift bin (center)"
    y_label: "Completeness (recovered fraction of injected TDEs)"
    x_min: 0.0
    x_max: 2.2
    y_min: 0.0
    y_max: 1.0
    legend_pos: bottom-right
    series:
      - label: "v1 (F106/F129 temperature tracking + graded p(TDE))"
        color: "#16a34a"
        style: points
        points:
          - [0.375, 0.87]
          - [0.625, 0.89]
          - [0.875, 0.88]
          - [1.125, 0.87]
          - [1.375, 0.86]
          - [1.625, 0.86]
          - [1.875, 0.85]
      - label: "v0 (F106−F184 colour cuts)"
        color: "#ea580c"
        style: points
        points:
          - [0.375, 0.47]
          - [0.625, 0.38]
          - [0.875, 0.28]
          - [1.125, 0.19]
          - [1.375, 0.12]
          - [1.625, 0.08]
          - [1.875, 0.06]
summary_rows:
- label: Headline
  value: '90.3% purity @ 86.9% completeness (held-out, leakage-free)'
  dim: Gold tier 89.0%/90.1% @ thr 0.59; 84.6%/95.6% @ thr 0.80 — both design targets (≥80%/≥90%) cleared
- label: The fix
  value: 'F106−F129 peak colour measurable for 94–95% of detected TDEs at every redshift'
  dim: v0's F106−F184 axis collapsed to 44% above z=1.5; TDEs fade at near-constant optical/NIR colour (~0.13 mag), so the "hot blue → red fade" spec was wrong in the NIR
- label: Contaminant leakage
  value: 'AGN 0.314 → 0.055 (0.008 at thr 0.80); SLSN-I 0.313 → 0.026'
  dim: completeness flat in z (0.85–0.90 all bins) and magnitude (70% at m_peak 26–28 where v0 recovered none)
- label: Honest residual
  value: 'realistic-stream purity 0.0008 → 0.013–0.030 (17–38× better) but prior-dominated'
  dim: the quantified gap for pre-filtering + stream-prior recalibration; reverse ELAsTiCC→Roman transfer shows thresholds do not portage (AUC 0.77 vs 0.97 native)
- label: Measurement integrity
  value: 'byte-identical injection pool (seed 42; all 1,918 v0 alerts reproduced exactly), features from re-decoded real-schema Avro records'
  dim: 5 folds disjoint in template id; per-fold isotonic calibration; no template or train-set leakage
reproduce:
  command: "python3 glm/pilots/data/analysis/27_tidepool_v1_classifier.py; 28_tidepool_v1_ops.py (operating points)"
  files: []
  repo: "https://github.com/pmcao/sky/tree/glm-roman-program/glm"
  data_inputs: "Hourglass TDE light-curve library (Zenodo, CC-BY-SA); the real RAPID beta alert packet (schema 00.10, anonymous S3 bucket per the documented recipe); OpenUniverse2024 context"
---

## Evidence
- **What this is.** The corrected, graded tidal-disruption-event classifier for Roman alert streams — the second iteration of a program whose v0 injection-recovery exposed a feature-physics flaw (the near-infrared "hot blue to red fade" specification fails because TDEs fade at near-constant optical/NIR colour, and the F184 axis becomes unmeasurable above redshift 1.5).
- **The controlled comparison.** The v0 simulation machinery was reused verbatim (seed 42; all 1,918 previously written alerts reproduced byte-identically on re-run — zero flux mismatches), so the v0-to-v1 improvement isolates the feature and model changes: temperature-tracking on the densely sampled F106–F129 pair with a measurable-colour mask that degrades gracefully where colour is unmeasurable, scored as an isotonic-calibrated random-forest p(TDE) instead of hard cuts.
- **Leakage-free evaluation.** All metrics use out-of-fold predictions from five folds disjoint in template identity, with per-fold isotonic calibration — no template, no train-set leakage. Features are computed end-to-end from the re-decoded real RAPID Avro records (schema 00.10), not from idealized tables.
- **The cross-domain check.** A reverse transfer test (training on ELAsTiCC, applying to the Roman-schema pool) yields AUC 0.77 against 0.97 native — confirming that alert-classifier thresholds do not port across survey domains and that the Roman-native training here is necessary, not optional.

## Measured

| Quantity | v0 (cuts) | v1 (graded, corrected features) |
| --- | --- | --- |
| Pool purity | 30% | **90.3%** |
| Completeness (detection) | 18.1% | **86.9%** |
| Gold tier (thr 0.59) | — | 89.0% / 90.1% |
| High-purity tier (thr 0.80) | — | 84.6% / 95.6% |
| Completeness at z > 1.5 | 0.06 | 0.85–0.90 (flat in all bins) |
| Completeness at m_peak 26–28 | 0% | 70% |
| AGN leakage | 0.314 | 0.055 (0.008 at thr 0.80) |
| SLSN-I leakage | 0.313 | 0.026 |
| Realistic-stream purity | 0.0008 | 0.013–0.030 |

## Inferred
- **Both design targets are demonstrated, not forecast:** at the injection-pool prior, the ≥80% completeness and ≥90% purity requirements of the parent program are cleared simultaneously — with the operating-point choice (completeness-maximized at threshold 0.59 or purity-maximized at 0.80) left explicit for the science case that consumes it.
- **The failure was in the feature physics, and the fix generalizes:** measurable-colour masks plus dense-band temperature tracking convert a redshift-collapsing classifier into a flat one — a lesson that applies to any NIR transient classification where rest-frame ultraviolet colour information thins out.
- **The remaining gap is named and quantified:** at realistic stream ratios (thousands of contaminants per TDE), purity is prior-dominated at 1–3% — the exact gap that candidate pre-filtering, stream-prior recalibration, the rest-NIR obscured channel (F184/F213, untrainable on current templates), and blueward temperature bands are funded to close. No claim is made beyond the pool.

## Confidence
- **Medium-high** in the comparison: determinism-verified identical injections, leakage-free out-of-fold evaluation, features from real-schema records.
- **Medium-low** in the absolute numbers: 39 underlying TDE templates (augmented), the pool prior rather than the stream prior, and four bands unsimulated (F062/F087/F146/F213) — all stated in the report and carried here.
- **That the result is first:** no published TDE classifier exists for Roman alert data (the mission's alert stream went public 2026-12-11); the v0 baseline and this v1 were both built and measured on 2026-12-12.

## Where everything lives
Full report: `glm/pilots/60-tidepool-v1-classifier.md`; scripts (`27_tidepool_v1_classifier.py`, `28_tidepool_v1_ops.py`) + stdout + the out-of-fold table: `glm/pilots/data/analysis/`; the v0 baseline: `glm/pilots/43-tidepool-injection-v0.md`; the ELAsTiCC cross-check: `glm/pilots/46-elasticc-classifier.md` (repo pmcao/sky, branch glm-roman-program).
