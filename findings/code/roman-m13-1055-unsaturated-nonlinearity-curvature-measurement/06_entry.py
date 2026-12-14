import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, json, textwrap
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W = os.path.join(ROOT, "work/muse_m13nonlin")
ID = "roman-m13-1055-unsaturated-nonlinearity-curvature-measurement"
OUT = os.path.join(ROOT, "skydex/muse_m13nonlin", ID)
os.makedirs(OUT, exist_ok=True)
S = json.load(open(os.path.join(W, "summary.json")))
CAL = json.load(open(os.path.join(W, "calib.json")))
PIX = json.load(open(os.path.join(W, "pixel_summary.json"))) if os.path.exists(os.path.join(W, "pixel_summary.json")) else {}
cal = pd.read_csv(os.path.join(W, "calibration.csv"))
bins = pd.read_csv(os.path.join(W, "bins.csv"))
G = pd.read_csv(os.path.join(W, "k_per_group.csv"))
ctr = pd.read_csv(os.path.join(W, "controls.csv"))
ap = pd.read_csv(os.path.join(W, "aperture_diag.csv"))
cut = pd.read_csv(os.path.join(W, "cutflow.csv"))
def f(x, n=4):
    return "nan" if x is None or (isinstance(x,float) and not np.isfinite(x)) else f"{x:+.{n}f}"
def g(x, n=4):
    return "nan" if x is None or (isinstance(x,float) and not np.isfinite(x)) else f"{x:.{n}f}"
pool = S["pool"]; perm = S["perm"]; col = S["colour"]; sens = S["sens"]; tiers = S["tiers"]
bp = bins[(bins.label=="pooled_all_dates")].set_index("bin_lo")
bd0 = bins[(bins.label=="per_date")&(bins.group.astype(str)=="0")].set_index("bin_lo")
bd1 = bins[(bins.label=="per_date")&(bins.group.astype(str)=="1")].set_index("bin_lo")
# tables bundle
T = []
def add(name, txt):
    T.append(f"### {name}\n{txt}\n")
add("cutflow.csv", cut.to_csv(index=False))
add("calibration.csv", cal.to_csv(index=False))
add("calib.json", json.dumps(CAL, indent=1))
add("bins_pooled_and_per_date.csv", bins[bins.label!="per_det_date"].to_csv(index=False))
add("bins_per_det_date.csv", bins[bins.label=="per_det_date"].to_csv(index=False))
add("k_per_group.csv", G.to_csv(index=False))
add("controls.csv", ctr.to_csv(index=False))
add("aperture_diag.csv", ap.to_csv(index=False))
add("pixel_summary.json", json.dumps(PIX, indent=1))
if os.path.exists(os.path.join(W, "pixel_subset.csv")):
    px = pd.read_csv(os.path.join(W, "pixel_subset.csv"))
    add("pixel_subset.csv", px.to_csv(index=False))
add("summary.json", json.dumps(S, indent=1, default=float))
rules = open(os.path.join(ROOT, "code/muse_m13nonlin/RULES.md")).read()
add("RULES.md (frozen, with Amendment A1)", rules)
open(os.path.join(OUT, "tables.txt"), "w").write("\n".join(T))

claim = (
 f"Measurement only; no new source is claimed. In Roman program 1055 (M13 stare, F146, 66.41 s, two dates "
 f"2026-10-02 and 2026-11-04/05), unsaturated startable units (one source, one detector, one date; "
 f"sat_frac=0, catalogue quality pass, sharpness 0.3-1.3) matched to Gaia DR4 propagated to the Roman epoch "
 f"within 0.10 arcsec, with second Gaia neighbour at least 2.5 arcsec away and nearest Roman neighbour "
 f"at least 2.5 arcsec away (strict crowded-core hygiene), give {3955} headline units "
 f"(date0 1563, date1 2392; colour-guarded fit sample 3877; the cluster core inside 5 arcmin contributes "
 f"essentially none). A Gaia prediction fitted only on the regressor-side faint anchor (G at least 19.5, "
 f"2720 units, residual MAD 0.154 mag) gives the primary transform; differential logR versus predicted "
 f"magnitude (reference bin predicted mag 20-21) in the brightest populated bin (18-19, n=449) is "
 f"+0.072 dex pooled (bright stars brighter than the anchor prediction, not suppressed), and the pooled "
 f"flux-slope coefficient is k={pool['all']['k']:+.5f} (permutation SD {perm['sd_all']:.5f}, 200 logR "
 f"permutations within detector-date by colour strata, exceedance {perm['exceed_all']:.3f}; "
 f"per-detector dispersion no larger than label-permuted controls). The frozen attribution guard fails: "
 f"the colour halves differ (blue k={col['blue']['k']:+.5f}, red k={col['red']['k']:+.5f}, difference "
 f"{col['diff']:+.5f} with combined SE {col['diff_se']:.5f}), and labelled sensitivity transforms collapse "
 f"the signal (published bright-flux wide transform k={sens['k_A']:+.5f}; own wide fit k={sens['k_B']:+.5f}; "
 f"cubic-colour anchor k={sens['k_C']:+.5f}; anchor self-null k={sens['anchor_k']:+.5f}). "
 f"A planted curvature increment of 0.005 is recovered as {S['planted']['incr']:+.5f} through the identical "
 f"fit (PASS). Verdict: a flux-dependent residual exists under the faint-anchor transform but is "
 f"transform/SED-relation dominated; NO detector nonlinearity in the unsaturated regime is attributed, "
 f"and under wide transforms the curvature is consistent with zero at the |k| about 0.002 level. "
 f"The saturated regime is out of scope (the M13 bright-flux entry covers it). "
 f"UNKNOWN-OBJECTS headline = 0 (all units are matched known Gaia/Roman stars)."
)
short = f"M13 1055 F146 unsaturated curvature vs Gaia: anchor k={pool['all']['k']:+.4f} is transform-dominated; wide-fit k~0"
assert len(short) <= 120, len(short)
def q(s):
    return "'" + str(s).replace("'", " ") + "'"
figs = [("fig_pooled_bins.png", "Differential logR by predicted-mag bin per date and pooled (reference bin 20-21 at zero); n annotated."),
        ("fig_perdet.png", "Per-(detector,date) flux-slope k with analytic errors; grey band is the 99th percentile of permutation |k|; blue points pass the frozen measurable rule."),
        ("fig_colour.png", "Left: colour-split k (blue vs red halves differ strongly). Right: k under labelled sensitivity transforms and the anchor self-null."),
        ("fig_controls.png", "Left: pooled k under isolation/separation tiers T2-T5 (T4 loose-separation tier has n=24). Right: planted, permutation, dispersion and split-half control numbers.")]
files_code = ["run_all.sh","RULES.md","00_audit.py","00b_counts.py","01_build.py","02_fit.py","03_measure.py","04_pixels.py","05_figs.py","06_entry.py","gated_run.py","calcut.py","common.py","tables.txt"]
repro = "\n".join([f"  - path: findings/code/{ID}/{fn}\n    label: 'attached file {fn}'" for fn in files_code] +
                  [f"  - path: findings/assets/{ID}/{fn}\n    label: 'attached figure {fn}'" for fn,_ in figs] +
                  [f"  - path: findings/{ID}.md\n    label: 'this entry'"])
imgblock = "\n".join([f"  - src: findings/assets/{ID}/{fn}\n    label: {q(lab)}" for fn,lab in figs])
pix_txt = (f"seeded subset n_targets={PIX.get('n_targets','nan')}, fetched {PIX.get('n_fetched','nan')}, "
           f"PASS {PIX.get('n_pass','nan')} (fraction {PIX.get('pass_frac','nan')}), saturated-DQ in 5x5 = {PIX.get('n_sat_dq','nan')}, "
           f"nonlinear-DQ = {PIX.get('n_nonlin_dq','nan')}, aper8/psf ratio range {PIX.get('ratio_min','nan')} to {PIX.get('ratio_max','nan')}") if PIX else "not yet run"
entry = f"""---
id: {ID}
name: "Roman M13 program 1055 F146 stare: unsaturated nonlinearity curvature per detector and date vs Gaia prediction (transform-dominated residual; no detector attribution)"
short_description: {q(short)}
claim: {q(claim)}
claim_type: measurement
status: candidate
kind: unsaturated-nonlinearity-curvature-measurement
batch_count: {int(S['n_measurable'])}
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
{imgblock}
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig_pooled_bins.png
  figure_caption: "Differential logR (Roman over Gaia-predicted flux) by Gaia-predicted F146 magnitude bin, per date and pooled, reference bin predicted mag 20-21. The brightest populated bin is brighter than the faint-anchor prediction; the controls show this is transform-dominated, not detector suppression."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1055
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
  command: "bash findings/code/{ID}/run_all.sh (run from the project root on kurn; steps are load-gated at 40, never started at 48 or above, 1 worker, nice/ionice, single-threaded)"
  files:
{repro}
  data_inputs: "work/m13 startable table (read-only), Gaia DR4 cone from the M13 DR4 work (read-only), published M13 bright-flux transform coefficients quoted for sensitivity S-A only, muse_m13bf slim catalogues and L2 range reads for the pixel subset. No new downloads except L2 range-read stamps (nothing retained)."
summary_rows:
- label: "Sample (frozen)"
  value: "3955 headline units (date0 1563, date1 2392); colour-guarded fit sample 3877; 16 of 29 detector-date groups measurable"
  dim: "Unsaturated (sat_frac=0), Gaia separation at most 0.10 arcsec, Gaia isolation and Roman nearest neighbour at least 2.5 arcsec; core inside 5 arcmin essentially absent"
- label: "Pooled curvature (primary anchor transform)"
  value: "k={pool['all']['k']:+.5f} +- {pool['all']['k_se']:.5f}; date0 k={pool['date0']['k']:+.5f}, date1 k={pool['date1']['k']:+.5f}; quadratic q={pool['all']['q_g']:+.4f} mag/mag2"
  dim: "k>0 would mean bright-end suppression; the measured k is negative (bright excess) under the faint-anchor transform"
- label: "Attribution guard"
  value: "FAILS: colour halves differ by {col['diff']:+.5f} (combined SE {col['diff_se']:.5f}); wide-transform k={sens['k_B']:+.5f} consistent with zero"
  dim: "Reported as transform/SED-relation dominated residual; no detector nonlinearity attributed"
- label: "UNKNOWN-OBJECTS"
  value: "0 headline (measurement; no object claimed)"
  dim: "All units are matched known Gaia/Roman stars"
---

## Evidence

Rules were frozen in a dated file on 2026-12-14 before any Gaia-predicted flux, logR, or curvature statistic was computed (Amendment A1, a sign-convention mechanics fix in the k estimator with the first run discarded, is dated in the attached rules). Dedup at freeze: the Wave-32 nonlinearity siblings cover disjoint footprints (deep fields 1049/1062/1084, Kepler 1087, bulge 1054), and published M13 entries cover the saturated regime (bright-flux recovery), brighter-fatter PSF shape, variables, and other observables — none measures unsaturated photometric residual curvature per detector/date in 1055. The Skydex 1055 index has no unsaturated-nonlinearity entry. Counts-only audit before freezing: the startable table holds 560789 source-detector-date rows; strict hygiene (separation, Gaia isolation, Roman isolation, unsaturated) leaves an outer-field isolated sample by construction, and my own DR4 match agrees with the sibling M13 DR4 match on 99.96% of common tight matches (date1 cross-check in the tables).

## Measured

- **Transform (primary):** fitted only on regressor-side faint-anchor headline units (G at least 19.5, 2720 units, 2525 kept after clipping, residual MAD 0.154 mag): m_pred = a + b*(G-19.5) + c*(bp_rp-1) + d*(bp_rp-1)^2 with coefficients in the tables (anchor slope b is shallower than wide-fit slopes, the expected faint-end attenuation signature). Labelled sensitivities: S-A published bright-flux linear coefficients (wide fit on unsaturated controls), S-B own wide fit, S-C cubic-colour anchor. Measurement units use the anchor 1-99 percentile colour range.
- **Binned differential logR (primary transform, reference predicted mag 20-21):** pooled dlogR = {bp.loc[18,'dlogR']:+.4f} dex at [18,19) (n={int(bp.loc[18,'n'])}), {bp.loc[19,'dlogR']:+.4f} at [19,20) (n={int(bp.loc[19,'n'])}), 0 at [20,21) (n={int(bp.loc[20,'n'])}); the [17,18) bin has n={int(bp.loc[17,'n'])} pooled and is not interpreted. Per-date values and per-detector-date bins are tabled. The sign is bright-end EXCESS (brighter than anchor prediction), opposite to flux suppression.
- **Flux-slope k (logR = alpha - k*x, x=1 at predicted mag 20.5):** pooled k={pool['all']['k']:+.5f} +- {pool['all']['k_se']:.5f} (analytic), date0 k={pool['date0']['k']:+.5f} +- {pool['date0']['k_se']:.5f}, date1 k={pool['date1']['k']:+.5f} +- {pool['date1']['k_se']:.5f}; quadratic q (group intercepts) = {pool['all']['q_g']:+.4f} +- {pool['all']['q_g_se']:.4f} mag/mag2. Amplitude A (bright minus faint dm) = {S['amps']['all']['A']:+.3f} mag pooled. Per-detector-date k for the 16 measurable groups (of 29 present) is tabled and plotted; most measurable groups are negative (excess sign), detector dispersion real {S['c4']['real_disp']:.5f} versus detector-label permutation median {S['c4']['perm_median']:.5f} (no detector excess dispersion).
- **Permutation control C1:** permuting logR within (detector-date by colour-tertile) strata (200 reps): SD {perm['sd_all']:.5f}, 99th percentile of |k| {perm['p99_all']:.5f}, fraction at least the real pooled |k| = {perm['exceed_all']:.3f}; max-group exceedance {perm['exceed_maxgrp']:.3f}. The primary-transform residual trend is not a permutation artefact.
- **Colour split C2 (attribution guard):** blue-half k={col['blue']['k']:+.5f} +- {col['blue']['k_se']:.5f}, red-half k={col['red']['k']:+.5f} +- {col['red']['k_se']:.5f}; difference {col['diff']:+.5f} +- {col['diff_se']:.5f}. The halves disagree in magnitude by far more than their errors: a common detector gain curve cannot produce this; the trend is colour/transform associated.
- **Anchor self-null and transform sensitivities C3:** k inside the anchor units = {sens['anchor_k']:+.5f} +- {sens['anchor_k_se']:.5f}; under S-A (published wide coefficients) k={sens['k_A']:+.5f} +- {sens['k_A_se']:.5f} (opposite sign), under S-B (own wide fit) k={sens['k_B']:+.5f} +- {sens['k_B_se']:.5f} (consistent with zero), under S-C (cubic colour) k={sens['k_C']:+.5f} +- {sens['k_C_se']:.5f}. The curvature therefore collapses or flips under wide-baseline transforms: it is dominated by the faint-anchor extrapolation, not by detector counts.
- **Isolation/separation tiers C5:** T2 (Roman neighbour 1.5-2.5 arcsec) k={tiers['T2_nn15']['k']:+.5f} (n={tiers['T2_nn15']['n']}), T3 (separation at most 0.05 arcsec) k={tiers['T3_sep05']['k']:+.5f} (n={tiers['T3_sep05']['n']}) — same transform, so these test crowding hygiene on the primary scale; T5 (no Gaia isolation) has n={tiers['T5_nogiso']['n']} and T4 (loose separation 0.10-0.50 arcsec) n={tiers['T4_loose']['n']} with k={tiers['T4_loose']['k']:+.3f}: both tiers are near-empty under the other strict cuts in this crowded field and carry no interpretation beyond their stated counts. Radial strata C6: headline core (r inside 5 arcmin) n=1 (unmeasurable, stated); outer strata tabled.
- **Split halves C8:** gid-parity halves k even={S['halves']['even']['k']:+.5f}, odd={S['halves']['odd']['k']:+.5f} (same sign, similar size).
- **Aperture diagnostic C7:** median med_ap02/med_psf falls from 0.702 at predicted [20,21) to 0.656 at [18,19) (table attached); a mild brightward catalogue-estimator drift, reported as diagnostic only.
- **Planted validation:** injected increment 0.005 recovered as {S['planted']['incr']:+.5f} through the identical clipped fit; PASS={S['planted']['pass_incr']}. Null plant returns the real k exactly.
- **Pixel second way:** {pix_txt}. The subset checks the catalogue scale and unsaturated DQ state at the bright end of the headline domain; it does not rescue an attribution the colour and transform controls reject.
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
"""
open(os.path.join(OUT, ID + ".md"), "w").write(entry)
print(f"entry {len(entry)} chars; short_description {len(short)} chars; tables {os.path.getsize(os.path.join(OUT,'tables.txt'))} bytes", flush=True)
