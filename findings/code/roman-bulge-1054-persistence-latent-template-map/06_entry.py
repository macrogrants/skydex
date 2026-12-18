import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_bulgepersistencemap/"; SK=ROOT+"/skydex/muse_bulgepersistencemap/"
ID="roman-bulge-1054-persistence-latent-template-map"
S=json.load(open(W+"summary.json"))
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv"); PL=pd.read_csv(W+"planted.csv")
def row(level,sample,group=None):
    q=T[(T.level==level)&(T["sample"]==sample)]
    if group: q=q[q.group==group]
    return q.iloc[0] if len(q) else None
def fmt(v,d=0):
    return "nan" if v is None or (isinstance(v,float) and not np.isfinite(v)) else ("%.*f"%(d,float(v)))
def rad(smp,col):
    q=RAD[(RAD.level=="overall")&(RAD["sample"]==smp)].sort_values("rlo")
    return "/".join(fmt(v,1) for v in q[col]) if len(q) else "nan"
P=S.get("primary",{}); B=S.get("bright",{}); Nu=S.get("nullpop",{})
dp=T[(T.level=="det_pooled")&(T["sample"]=="primary")]
det_meas=int(dp.measured.sum()); det_pos=int((dp.A02_mean_nJy>0).sum())
detected_groups=int(T.detected.sum()); measured_groups=int(T.measured.sum())
det_rows=T[T.detected]
det_txt="; ".join("%s %s (%s): mean A02 %s +/- %s nJy, median %s nJy, paired %s nJy, control %s nJy, n_centre %d"%(r.level,r.group,r.sample,fmt(r.A02_mean_nJy),fmt(r.A02_mean_sigma),fmt(r.A02_med_nJy),fmt(r.paired_med_A02_nJy),fmt(r.A02_ctrl_nJy),int(r.n_centre_valid)) for r in det_rows.itertuples()) if len(det_rows) else "none"
crowd=T[T.level.str.startswith("crowd")]
def crowdtxt():
    parts=[]
    for r in crowd.itertuples():
        parts.append("%s %s: A02 mean %s +/- %s nJy, median %s nJy, paired median %s nJy (n_centre %d)"%(
            r.level.replace("crowd_",""),r.group,fmt(r.A02_mean_nJy),fmt(r.A02_mean_sigma),fmt(r.A02_med_nJy),fmt(r.paired_med_A02_nJy),int(r.n_centre_valid)))
    return "; ".join(parts)
frozen_pl=PL[PL.kind=="frozen"] if len(PL) else PL; bright_pl=PL[PL.kind=="bright"] if len(PL) else PL
f_pass = "PASS" if np.isfinite(np.nanmedian(frozen_pl.ratio)) and 0.80<=float(np.nanmedian(frozen_pl.ratio))<=1.25 else "FAIL"
f_diff=float(np.nanmedian(frozen_pl.diff_ratio)) if len(frozen_pl) and "diff_ratio" in frozen_pl else np.nan
b_diff=float(np.nanmedian(bright_pl.diff_ratio)) if len(bright_pl) and "diff_ratio" in bright_pl else np.nan
f_med=float(np.nanmedian(frozen_pl.ratio)) if len(frozen_pl) else np.nan
f_stack=float(frozen_pl.measured_A02.mean()/frozen_pl.expected_A02.mean()) if len(frozen_pl) else np.nan
b_med=float(np.nanmedian(bright_pl.ratio)) if len(bright_pl) else np.nan
b_stack=float(bright_pl.measured_A02.mean()/bright_pl.expected_A02.mean()) if len(bright_pl) else np.nan
short="Bulge 1054 lag-1 latent template maps: primary A02 %s nJy, bright %s nJy, nullpop %s nJy"%(fmt(P.get("A02_mean")),fmt(B.get("A02_mean")),fmt(Nu.get("A02_mean")))
assert len(short)<=120, (len(short),short)
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-1 latent template maps for program 1054 (Galactic bulge) only, from the 12 lag-1 pairs of the bulge bracket sample (%d targets, %d valid primary centre stamps, %d valid bright centre stamps, %d valid null-population centre stamps). "
"Pooled primary (saturated AB 16-18) mean-stack A02 is %s +/- %s nJy with median-stack A02 %s nJy, paired per-target median %s nJy and raw centre median %s nJy; pooled bright (saturated AB<16) mean A02 is %s +/- %s nJy (median %s nJy, paired %s nJy, raw centre median %s nJy); the unsaturated AB 19-21 null population gives mean A02 %s +/- %s nJy (median %s nJy, raw centre median %s nJy), so the null population sits at the same predecessor-pixel level as the saturated groups, exactly as the frozen bulge brackets predicted (-1,915 +/- 345 nJy diff-of-medians for AB 19-21 and -2,278 +/- 423 nJy for saturated AB<19). "
"Under the frozen detection rule (%d of %d measured groups pass, the single pass being sequence S3 bright) the pooled bulge template is a bracketed predecessor-pixel anomaly map, not a pooled positive latent detection: raw centre medians bound latent plus crowding at the centre pixel, while centre-minus-shifted stacks measure the suppression. Crowding splits are reported with every headline number (symmetric-clean versus not, successor density, predecessor neighbours, nearest successor distance); in the most crowded fields of the release these splits, not the pooled stack alone, carry the interpretation. "
"The frozen latent-level planted test gives median recovered/expected %.2f (stack %.2f, band 0.80-1.25) and the supplementary bright set %.2f (stack %.2f), reported as run.")%(
 int(S.get("n_targets",0)), int(P.get("n",0)), int(B.get("n",0)), int(Nu.get("n",0)),
 fmt(P.get("A02_mean")),fmt(P.get("sigma")),fmt(P.get("A02_med")),fmt(P.get("paired_med")),fmt(P.get("centre_med")),
 fmt(B.get("A02_mean")),fmt(B.get("sigma")),fmt(B.get("A02_med")),fmt(B.get("paired_med")),fmt(B.get("centre_med")),
 fmt(Nu.get("A02_mean")),fmt(Nu.get("sigma")),fmt(Nu.get("A02_med")),fmt(Nu.get("centre_med")),
 detected_groups,measured_groups,f_med,f_stack,b_med,b_stack)
# tables bundle
with open(W+"tables.txt","w") as f:
    for name,fn in [("templates_table.csv","templates_table.csv"),("radial_table.csv","radial_table.csv"),("planted.csv","planted.csv"),("targets_all.csv head","targets_all.csv")]:
        f.write("### %s\n"%name)
        txt=open(W+fn).read()
        if name.startswith("targets"): txt="\n".join(txt.splitlines()[:60])+"\n[truncated in bundle; full file rebuilt by 01_select.py]\n"
        f.write(txt); f.write("\n")
    f.write("### summary.json\n"+open(W+"summary.json").read()+"\n")
def q(s): return "'"+str(s).replace("'","''")+"'"
repro_files=[
 ("run_all.sh","Commands in the order they were run","code"),
 ("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)","code"),
 ("RULES.md","Frozen dated rules (2026-12-14), written before any successor pixel stamp was read for this task","code"),
 ("01_select.py","Target selection from the bulge bracket Sample-A lag-1 pairs, plus successor-catalogue crowding covariates","code"),
 ("02_stack.py","Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)","code"),
 ("stamps_lib.py","Frozen 41x41 stamp extraction, clipped-mean source-excluded sky ring and aperture definitions","code"),
 ("03_templates.py","Frozen mean/median template maps, aperture amplitudes, bootstrap errors, crowding splits and detection rule","code"),
 ("04_planted.py","Planted latent recovery: frozen latent-level set plus supplementary bright set","code"),
 ("05_fig.py","Figure script (template maps, per-detector amplitudes, crowding splits, radial profiles)","code"),
 ("06_entry.py","Generator of this entry and of the tables bundle","code"),
 ("calio.py","HTTP range reader for Level-2 cal images (copied from the bulge bracket measurement)","code"),
 ("fig1_maps.png","Template maps: pooled mean and median for primary, bright and nullpop, plus primary symclean and not-symclean","assets"),
 ("fig2_detectors.png","Per-detector A02 amplitudes and crowding-split A02 points","assets"),
 ("fig3_radial.png","Pooled radial profiles of the template maps","assets"),
 ("tables.txt","All template amplitude, radial, crowding, coverage and planted-recovery tables","assets"),
]
repro="\n".join("  - path: findings/%s/%s/%s\n    label: %s"%(("code" if s=="code" else "assets"),ID,nm,q(lab)) for nm,lab,s in repro_files)
entry=f"""---
id: {ID}
name: 'Roman WFI bulge (program 1054) lag-1 persistence latent template maps'
short_description: {q(short)}
claim: {q(claim)}
claim_type: measurement
status: candidate
kind: persistence-latent-template-map
batch_count: {int(S.get("n_targets",0))}
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/fig2_detectors.png
    label: 'Per-detector lag-1 template A02 amplitudes for primary, bright and nullpop (top) and the crowding-split A02 points (bottom), bulge 1054. Detector blocks are confounded with sequence and filter; see tables.'
  - src: findings/assets/{ID}/fig3_radial.png
    label: 'Pooled radial profiles of the bulge 1054 lag-1 template maps (mean stack): primary, bright, nullpop, and the primary control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig1_maps.png
  figure_caption: 'Lag-1 template maps (centre stack minus shifted-control stack), bulge 1054. Pooled mean and median maps for the primary (saturated AB 16-18), bright (saturated AB<16) and nullpop (unsaturated AB 19-21) samples, plus primary symmetric-clean and not-symmetric-clean mean maps. Common colour scale in nJy per pixel. A negative centre is the predecessor-pixel suppression measured by the bulge brackets, not a latent source.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
summary_rows:
- label: 'Searched'
  value: '{int(S.get("n_targets",0))} targets (primary saturated AB16-18, bright saturated AB<16, nullpop unsaturated AB19-21), 72 successor detector-images, lag 1 only'
  dim: '12 Sample-A lag-1 pairs from the bulge bracket measurement, all 18 detectors in rotating blocks, 60.1/66.4 s'
- label: 'Pooled primary template'
  value: 'mean A02 {fmt(P.get("A02_mean"))} +/- {fmt(P.get("sigma"))} nJy; median {fmt(P.get("A02_med"))} nJy; paired {fmt(P.get("paired_med"))} nJy; raw centre median {fmt(P.get("centre_med"))} nJy'
  dim: 'n={int(P.get("n",0))} valid centre stamps; control-stack A02 {fmt(P.get("ctrl"))} nJy; normalised {P.get("norm")} +/- {P.get("sigma_norm")}'
- label: 'Pooled bright template'
  value: 'mean A02 {fmt(B.get("A02_mean"))} +/- {fmt(B.get("sigma"))} nJy; median {fmt(B.get("A02_med"))} nJy; paired {fmt(B.get("paired_med"))} nJy; raw centre median {fmt(B.get("centre_med"))} nJy'
  dim: 'n={int(B.get("n",0))} valid centre stamps; saturated AB<16'
- label: 'Null population'
  value: 'mean A02 {fmt(Nu.get("A02_mean"))} +/- {fmt(Nu.get("sigma"))} nJy; median {fmt(Nu.get("A02_med"))} nJy; paired {fmt(Nu.get("paired_med"))} nJy; raw centre median {fmt(Nu.get("centre_med"))} nJy'
  dim: 'n={int(Nu.get("n",0))} valid centre stamps; unsaturated AB19-21, the suppression control'
- label: 'Crowding splits (primary)'
  value: '{crowdtxt()}'
  dim: 'Symmetric-clean, successor density, predecessor neighbours and nearest-successor-distance splits; see Measured'
- label: 'Detection counts'
  value: '{detected_groups} of {measured_groups} measured groups pass the frozen detection rule ({det_txt}); all 18 per-detector primary groups are unmeasured (n<15)'
  dim: 'Detection requires mean, median and paired estimators positive, control stack consistent with zero, and (pooled) symclean mean positive'
- label: 'Planted recovery'
  value: 'frozen latent-level median ratio {f_med:.2f} (stack {f_stack:.2f}); bright supplementary median {b_med:.2f} (stack {b_stack:.2f}); differential (planted-unplanted) medians {f_diff:.2f} / {b_diff:.2f}'
  dim: 'n={len(frozen_pl)} frozen and n={len(bright_pl)} bright plants in 3 successor images; frozen band 0.80-1.25; absolute FAIL is the crowding valley offset'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (Galactic bulge); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor and successor catalogues are the public Level-4 products via the bulge bracket measurement target lists and successor catalogue cache (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Bulge 1054 lag-1 template: primary A02 {fmt(P.get("A02_mean"))} nJy (mean) / {fmt(P.get("A02_med"))} nJy (median); nullpop {fmt(Nu.get("A02_mean"))} nJy'
reproduce:
  command: 'sh findings/code/{ID}/run_all.sh'
  files:
{repro}
---

## Evidence

The deep-field template-map measurement (`roman-wfi-persistence-latent-template-maps-deep-fields`) publishes 2D lag-1 latent template maps for programs 1049, 1062 and 1084. The bulge bracket measurement (`roman-bulge-1054-persistence-latent-measurement`) publishes bracketed aperture limits for program 1054 at lags 1-4 and finds no detection under its frozen gate: saturated AB<19 pooled diff-of-medians -2,278 +/- 423 nJy, symmetric-clean -1,120 nJy versus not-symmetric-clean -6,578 nJy, with the unsaturated AB 19-21 control at the same level (-1,915 +/- 345 nJy). Neither product is a bulge template map: no stacked 2D predecessor-pixel image, radial profile or map amplitude exists for program 1054. This entry is that map product, built on the bulge bracket Sample-A lag-1 pairs and targets (read-only, not re-selected on successor pixels) with the deep-field stacking method adapted by the bulge frozen sky estimator (clipped-mean ring excluding successor catalogue sources) and with crowding splits treated as headline results. Aperture brackets from the earlier measurement are quoted for comparison, not refitted.

The main figure shows pooled mean and median maps for the primary, bright and null-population samples and the primary symmetric-clean contrast; the detector figure shows per-detector amplitudes and every crowding split; the radial figure shows the pooled profile. All group amplitudes, including groups below the measurement threshold, are in the tables bundle.

## Measured

- **Sample (frozen 2026-12-14 in the bundled rules, before any successor stamp was read for this task).** Lag 1 only: the 12 Sample-A pairs (same filter and exposure time, gaps about 1.6-2.3 min, shifts 237-1470 arcsec, detector blocks of six rotating over all 18 detectors, 60.1/66.4 s), targets with the frozen lag-1 contamination exclusion applied. Primary is saturated AB 16-18 ({int(P.get("ntarget",0))} targets, {int(P.get("n",0))} valid centre stamps), bright is saturated AB<16 ({int(B.get("ntarget",0))} targets, {int(B.get("n",0))} valid), and the frozen null population is unsaturated AB 19-21 ({int(Nu.get("ntarget",0))} targets, {int(Nu.get("n",0))} valid). No target was selected on its successor pixels.
- **Stamps and stacks.** 41 by 41 px stamps at the integer predecessor pixel in the Level-2 successor image, sky-subtracted by the iteratively clipped mean of the 16-20.5 px ring excluding DQ, non-finite and catalogue-source pixels (the bulge frozen estimator), with identical stamps at (+37,-29) and (-29,+41) px as shifted controls. Mean stack (headline as in the deep maps), median stack and per-target paired median are all reported; A02 (r<=1.818 px) and A04 (r<=3.636 px) are sums of the template map, bootstrap errors over targets (200 resamples). A group is measured only with at least 15 valid centre stamps; detected only if mean, median and paired A02 are all positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and, for pooled groups, the symmetric-clean mean is positive.
- **Pooled templates.** Primary: mean A02 {fmt(P.get("A02_mean"))} +/- {fmt(P.get("sigma"))} nJy, A04 {fmt(P.get("A04_mean"))} nJy, median-stack A02 {fmt(P.get("A02_med"))} nJy, paired median {fmt(P.get("paired_med"))} nJy, raw centre median {fmt(P.get("centre_med"))} nJy, control-stack A02 {fmt(P.get("ctrl"))} nJy, normalised {P.get("norm")} +/- {P.get("sigma_norm")}. Bright: mean A02 {fmt(B.get("A02_mean"))} +/- {fmt(B.get("sigma"))} nJy, median {fmt(B.get("A02_med"))} nJy, paired {fmt(B.get("paired_med"))} nJy, raw centre median {fmt(B.get("centre_med"))} nJy. Nullpop: mean A02 {fmt(Nu.get("A02_mean"))} +/- {fmt(Nu.get("sigma"))} nJy, median {fmt(Nu.get("A02_med"))} nJy, paired {fmt(Nu.get("paired_med"))} nJy, raw centre median {fmt(Nu.get("centre_med"))} nJy. Radial mean profiles (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px, nJy per pixel): primary {rad("primary","signal_mean")}, bright {rad("bright","signal_mean")}, nullpop {rad("nullpop","signal_mean")}, primary control {rad("primary","ctrl_mean")}. The null population tracking the saturated groups at the same negative centre-minus-shifted level is the template-map form of the bracket result: predecessor pixels in these crowded fields carry a suppression anomaly of order 1-2 microJy in aperture sums, and raw centre medians (tabulated above) are the corresponding upper envelope for latent plus crowding at the centre pixel. No positive latent template is claimed where the frozen rule fails.
- **Crowding controls (mandatory in this field set).** {crowdtxt()}. Successor density, predecessor-neighbour and nearest-successor-distance splits are tabulated with the same estimators for every split; where splits disagree in sign, no pooled latent value is headlined for that group. The symmetric-clean map in the main figure is the cleanest template this sample supports, and the not-symmetric-clean map shows the crowding contribution that the bracket measurement quantified (symclean DOM -1,120 nJy versus not-symclean -6,578 nJy for saturated AB<19 there).
- **Per-detector, per-filter and per-sequence coverage.** {measured_groups} groups are measured, {detected_groups} pass the frozen detection rule: {det_txt}. That single pass is one sequence-level bright group (S3, F087, detectors 1-6) out of 91 measured groups and does not survive pooling: the pooled bright, primary and nullpop templates all fail, and the pooled bright symmetric-clean mean is negative (see crowding splits above). It is reported as run, with the multiple-groups caveat stated here, and is not claimed as a latent detection for the bulge sample. All 18 per-detector primary groups are unmeasured individually (at most 12 valid centre stamps each, below the frozen n>=15 threshold; raw mean values are tabulated with counts and no bootstrap sigma). Detector, sequence and filter are confounded by the rotating blocks of six (each sequence has one filter), so pooled per-detector values are reported as measured amplitudes, not hardware corrections, and no correction is recommended. Per-(filter, detector) groups are mostly below the n>=15 threshold individually and are listed with counts in the tables.
- **Planted recovery (reported as run).** Frozen latent-level plants (40/80/160 nJy expected A02, n={len(frozen_pl)}) in three real successor images: median recovered/expected {f_med:.2f}, stack ratio {f_stack:.2f}, against the frozen band 0.80-1.25. Supplementary bright plants (n={len(bright_pl)}): median ratio {b_med:.2f}, stack {b_stack:.2f}. The frozen-set verdict is {f_pass} and the bright-set stack ratio is reported above as run. The absolute planted aperture sums cluster near -3,000 nJy almost independent of planted flux: at the frozen plant sites (>=25 px from any catalogue source) the aperture sits in an inter-source valley while the sky ring still contains source wings, a crowding offset of thousands of nJy that the shifted-control stacks are designed to cancel. The differential diagnostic (planted minus unplanted A02 at the identical pixel, same extract code; amendment v3 in the rules) isolates the pipeline response: frozen-set differential median ratio {f_diff:.2f}, bright-set {b_diff:.2f}. Single-stamp latent-level ratios in crowded bulge images are therefore noise- and crowding-dominated, which is why template claims rest on stacks with bootstrap errors and shifted controls, never on single stamps.

## Inferred

For bulge 1054 the usable lag-1 predecessor-pixel template is a bracketed anomaly map: the centre-minus-shifted stacks measure suppression (negative A02 where the frozen rule is applied as written), the raw centre medians bound latent plus crowding from above at the centre pixel, and the symmetric-clean split is the least crowding-contaminated centre estimate this sample supports. The unsaturated null population carrying the same anomaly level means saturation is not the operative predictor of the centre-pixel offset in these fields at the 1-2 microJy level — the predecessor pixel itself, crowded or not, is offset. For catalogue work in 1054 sequences, latents at the deep-field level (about 1.5e-4 of predecessor flux) would sit well below this crowding/suppression floor for saturated AB<16 predecessors and must be handled with the symmetric-clean templates and shifted controls tabulated here, not with the pooled raw centre flux. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended given the block confounding.

## Confidence

Confidence in the bracketed template measurement is good: three estimators (mean stack, median stack, paired median) and two independent shifted controls are tabulated for every group, the null population was frozen in advance and tracks the saturated groups as the earlier brackets predicted, and the crowding splits are reported rather than selected on. Confidence in any positive latent claim is deliberately nil where the frozen rule fails, and individual per-group amplitudes remain crowding-limited: the bulge fields are the most crowded in the release, single-stamp scatter is large (see the planted table), and pooled detector values are confounded with sequence and filter. The live Skydex index and live validator are for the coordinator at publish time; the offline validator result is recorded in the working folder.

## Left out

- Lag 2-4 templates (lag-1 map product only; the bracket decay table is quoted, not refitted).
- Cross-filter pairs, same-pointing repeats, and the long-gap Sample-C control of the bracket measurement (not pooled here).
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px).
- Per-(filter, detector) maps below the frozen n>=15 threshold (counts listed, amplitudes not quoted).
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures.
"""
open(SK+ID+".md","w").write(entry)
print("wrote",SK+ID+".md","short len",len(short))
print("claim len",len(claim))
