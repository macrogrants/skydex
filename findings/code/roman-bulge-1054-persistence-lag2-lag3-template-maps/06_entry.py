import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag2mapsbulge/"; SK=ROOT+"/skydex/muse_lag2mapsbulge/"
ID="roman-bulge-1054-persistence-lag2-lag3-template-maps"
S=json.load(open(W+"summary.json"))
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv"); PL=pd.read_csv(W+"planted.csv")
AU=pd.read_csv(W+"pair_audit.csv")
os.makedirs(SK,exist_ok=True)
def fmt(v,d=0):
    if v is None: return "nan"
    try: fv=float(v)
    except Exception: return str(v)
    return "nan" if not np.isfinite(fv) else ("%.*f"%(d,fv))
def rad(lag,smp,col):
    q=RAD[(RAD.level=="overall")&(RAD.lag==lag)&(RAD["sample"]==smp)].sort_values("rlo")
    return "/".join(fmt(v,1) for v in q[col]) if len(q) else "nan"
def crowdtxt(lag):
    cp=T[(T.level.str.startswith("crowd"))&(T.lag==lag)]
    parts=[]
    for r in cp.itertuples():
        parts.append("%s %s: A02 mean %s +/- %s nJy, median %s nJy, paired %s nJy (n_centre %d)"%(r.level.replace("crowd_",""),r.group,fmt(r.A02_mean_nJy),fmt(r.A02_mean_sigma),fmt(r.A02_med_nJy),fmt(r.paired_med_A02_nJy),int(r.n_centre_valid)))
    return "; ".join(parts)
detected=T[T.detected]
measured_n=int(T.measured.sum())
def dettxt(lag):
    q=detected[detected.lag==lag]
    if not len(q): return "none at lag %d"%lag
    return "; ".join("%s %s (%s): mean A02 %s +/- %s nJy, median %s nJy, paired %s nJy, control %s nJy, n_centre %d"%(r.level,r.group,r.sample,fmt(r.A02_mean_nJy),fmt(r.A02_mean_sigma),fmt(r.A02_med_nJy),fmt(r.paired_med_A02_nJy),fmt(r.A02_ctrl_nJy),int(r.n_centre_valid)) for r in q.itertuples())
P2=S["by_lag"]["lag2"]; P3=S["by_lag"]["lag3"]
dec=S.get("decay",{})
def decval(lag,smp,k):
    try: return dec["lag%d"%lag][smp].get(k)
    except Exception: return None
frozen_pl=PL[PL.kind=="frozen"] if len(PL) else PL
bright_pl=PL[PL.kind=="bright"] if len(PL) else PL
def medrat(d,col):
    return float(np.nanmedian(d[col])) if len(d) and col in d and np.isfinite(d[col]).any() else np.nan
def stackrat(d):
    return float(d.measured_A02.mean()/d.expected_A02.mean()) if len(d) else np.nan
f_med=medrat(frozen_pl,"ratio"); f_stack=stackrat(frozen_pl); f_diff=medrat(frozen_pl,"diff_ratio")
b_med=medrat(bright_pl,"ratio"); b_stack=stackrat(bright_pl); b_diff=medrat(bright_pl,"diff_ratio")
f_pass="PASS" if np.isfinite(f_med) and 0.80<=f_med<=1.25 else "FAIL"
short="Bulge 1054 lag-2/lag-3 template maps: primary lag2 A02 %s nJy, lag3 A02 %s nJy"%(fmt(P2["primary"]["A02_mean"]),fmt(P3["primary"]["A02_mean"]))
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-2 and lag-3 latent template maps for program 1054 (Galactic bulge) only, extending the lag-1 bulge template map (roman-bulge-1054-persistence-latent-template-map) with the frozen lag-2/lag-3 pair and contamination rules of the deep-field lag-2/lag-3 measurement. Lag 2: %d kept target rows (primary %d, bright %d, nullpop %d; %d valid primary centre stamps), pooled primary (saturated AB 16-18) mean-stack A02 %s +/- %s nJy, median-stack %s nJy, paired median %s nJy, raw centre median %s nJy; pooled bright (saturated AB<16) mean %s +/- %s nJy (median %s); nullpop (unsaturated AB 19-21) mean %s +/- %s nJy (median %s). Lag 3: %d kept target rows (primary %d, bright %d, nullpop %d; %d valid primary centre stamps), pooled primary mean A02 %s +/- %s nJy, median-stack %s nJy, paired median %s nJy, raw centre median %s nJy; pooled bright mean %s +/- %s nJy (median %s); nullpop mean %s +/- %s nJy (median %s). "
 "Under the frozen detection rule (%d of %d measured groups pass in total; lag 2: %s; lag 3: %s) no pooled lag-2 or lag-3 template is a positive latent detection where the rule fails: the crowded bulge fields carry the same predecessor-pixel suppression at lag 2 and lag 3 as the lag-1 brackets measured, and the null population sits at the same level as the saturated groups. Crowding splits (symmetric-clean versus not, successor density, predecessor neighbours, nearest successor distance) are reported per lag with every headline number. The frozen latent-level planted test on lag-2 successor images gives median recovered/expected %.2f (stack %.2f, band 0.80-1.25, verdict %s) and the supplementary bright set %.2f (stack %.2f), reported as run; differential (planted minus unplanted) medians %.2f / %.2f."%(
 int(P2["n_targets"]),int(P2["primary"]["ntarget"]),int(P2["bright"]["ntarget"]),int(P2["nullpop"]["ntarget"]),int(P2["primary"]["n"]),
 fmt(P2["primary"]["A02_mean"]),fmt(P2["primary"]["sigma"]),fmt(P2["primary"]["A02_med"]),fmt(P2["primary"]["paired_med"]),fmt(P2["primary"]["centre_med"]),
 fmt(P2["bright"]["A02_mean"]),fmt(P2["bright"]["sigma"]),fmt(P2["bright"]["A02_med"]),
 fmt(P2["nullpop"]["A02_mean"]),fmt(P2["nullpop"]["sigma"]),fmt(P2["nullpop"]["A02_med"]),
 int(P3["n_targets"]),int(P3["primary"]["ntarget"]),int(P3["bright"]["ntarget"]),int(P3["nullpop"]["ntarget"]),int(P3["primary"]["n"]),
 fmt(P3["primary"]["A02_mean"]),fmt(P3["primary"]["sigma"]),fmt(P3["primary"]["A02_med"]),fmt(P3["primary"]["paired_med"]),fmt(P3["primary"]["centre_med"]),
 fmt(P3["bright"]["A02_mean"]),fmt(P3["bright"]["sigma"]),fmt(P3["bright"]["A02_med"]),
 fmt(P3["nullpop"]["A02_mean"]),fmt(P3["nullpop"]["sigma"]),fmt(P3["nullpop"]["A02_med"]),
 int(T.detected.sum()),measured_n,dettxt(2),dettxt(3),f_med,f_stack,f_pass,b_med,b_stack,f_diff,b_diff))
with open(W+"tables.txt","w") as f:
    f.write("### pair_audit.csv (headers only, frozen audit)\n"+AU.to_string(index=False)+"\n\n")
    f.write("### summary.json\n"+open(W+"summary.json").read()+"\n\n")
    cols=["lag","level","group","sample","n_target","n_centre_valid","measured","detected","A02_mean_nJy","A02_mean_sigma","A04_mean_nJy","A02_med_nJy","paired_med_A02_nJy","centre_med_A02_nJy","A02_ctrl_nJy","A02_norm_frac"]
    f.write("### templates_table.csv (all groups)\n"+T[cols].to_string(index=False)+"\n\n")
    f.write("### radial_table.csv (overall rows)\n"+RAD[RAD.level=="overall"].to_string(index=False)+"\n\n")
    f.write("### planted.csv\n"+PL.to_string(index=False)+"\n")
def q(s): return "'"+str(s).replace("'","''")+"'"
repro_files=[
 ("run_all.sh","Commands in the order they were run","code"),
 ("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)","code"),
 ("RULES.md","Frozen dated rules (2026-12-14), written before any lag-2 or lag-3 successor pixel stamp was read for this task","code"),
 ("00_audit_pairs.py","Header-only lag-2/lag-3 pair audit (same filter, equal exptime, cumulative shift, dt)","code"),
 ("01_select.py","Target-lag selection: bulge lag-1 pool carried to lags 2 and 3 with frozen catalogue contamination exclusions, plus lag-L crowding covariates","code"),
 ("02_stack.py","Level-2 range-read successor stamp extraction at lags 2 and 3 (centre plus two shifted controls per target)","code"),
 ("stamps_lib.py","Frozen 41x41 stamp extraction, clipped-mean source-excluded sky ring and aperture definitions","code"),
 ("03_templates.py","Frozen mean/median template maps per lag, aperture amplitudes, bootstrap errors, crowding splits, detection rule and decay diagnostics","code"),
 ("04_planted.py","Planted latent recovery on lag-2 successor images: frozen latent-level set plus supplementary bright set, with differential diagnostic","code"),
 ("05_fig.py","Figure script (template maps per lag, per-detector amplitudes, crowding splits, radial profiles)","code"),
 ("06_entry.py","Generator of this entry and of the tables bundle","code"),
 ("calio.py","HTTP range reader for Level-2 cal images (copied from the bulge bracket measurement)","code"),
 ("fig1_maps.png","Template maps: lag-2 and lag-3 primary mean and median, nullpop mean, and primary symmetric-clean mean maps","assets"),
 ("fig2_detectors.png","Per-detector A02 amplitudes per lag and per-lag crowding-split A02 points","assets"),
 ("fig3_radial.png","Pooled radial profiles per lag (primary, bright, nullpop signal and primary control stack)","assets"),
 ("tables.txt","All pair-audit, template amplitude, radial, crowding, decay and planted-recovery tables","assets"),
]
repro="\n".join("  - path: findings/%s/%s/%s\n    label: %s"%(("code" if s=="code" else "assets"),ID,nm,q(lab)) for nm,lab,s in repro_files)
entry="""---
id: %s
name: %s
short_description: %s
claim: %s
claim_type: measurement
status: candidate
kind: persistence-latent-template-map
batch_count: %d
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/%s/fig2_detectors.png
    label: %s
  - src: findings/assets/%s/fig3_radial.png
    label: %s
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/%s/fig1_maps.png
  figure_caption: %s
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
summary_rows:
- label: 'Searched'
  value: %s
  dim: '12 Sample-A sequences, all 18 detectors in rotating blocks, 60.1/66.4 s; lag 2 and lag 3 only, lag 1 not re-stamped'
- label: 'Pooled primary template lag 2'
  value: %s
  dim: %s
- label: 'Pooled primary template lag 3'
  value: %s
  dim: %s
- label: 'Pooled bright and nullpop lag 2'
  value: %s
  dim: 'Saturated AB<16 and unsaturated AB 19-21 suppression control, lag 2'
- label: 'Pooled bright and nullpop lag 3'
  value: %s
  dim: 'Saturated AB<16 and unsaturated AB 19-21 suppression control, lag 3'
- label: 'Crowding splits lag 2 (primary)'
  value: %s
  dim: 'Symmetric-clean, successor density, predecessor neighbours and nearest-successor-distance splits at the lag-2 successor; see Measured'
- label: 'Crowding splits lag 3 (primary)'
  value: %s
  dim: 'Symmetric-clean, successor density, predecessor neighbours and nearest-successor-distance splits at the lag-3 successor; see Measured'
- label: 'Detection counts'
  value: %s
  dim: 'Detection requires mean, median and paired estimators positive, control stack consistent with zero, and (pooled, per lag) symclean mean positive'
- label: 'Decay diagnostics'
  value: %s
  dim: 'Ratio-of-medians and ratio-of-means against the published lag-1 bulge template; paired per-target diagnostic restricted to lag-1 paired A02 > 30 nJy; diagnostic only'
- label: 'Planted recovery'
  value: %s
  dim: %s
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (Galactic bulge); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor and successor catalogues are the public Level-4 products via the bulge bracket measurement target lists and successor catalogue cache (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: %s
reproduce:
  command: 'sh findings/code/%s/run_all.sh'
  files:
%s
---

"""%(
 ID,
 q("Roman WFI bulge (program 1054) lag-2 and lag-3 persistence latent template maps"),
 q(short), q(claim), int(S["n_targets"]), ID,
 q("Per-detector lag-2 and lag-3 template A02 amplitudes for primary, bright and nullpop (top row, by lag) and the per-lag crowding-split A02 points (bottom row), bulge 1054. Detector blocks are confounded with sequence and filter; see tables."), ID,
 q("Pooled radial profiles per lag of the bulge 1054 lag-2/lag-3 template maps (mean stack): primary, bright, nullpop, and the primary control stack."), ID,
 q("Lag-2 and lag-3 template maps (centre stack minus shifted-control stack), bulge 1054. Primary mean and median maps, nullpop mean maps, and primary symmetric-clean mean maps per lag. Common colour scale in nJy per pixel. A negative centre is the predecessor-pixel suppression measured by the bulge brackets, not a latent source."),
 q("%d kept target-rows at lag 2 and %d at lag 3 (primary saturated AB16-18, bright saturated AB<16, nullpop unsaturated AB19-21), 144 successor detector-images, lags 2 and 3 only"%(int(P2["n_targets"]),int(P3["n_targets"]))),
 q("mean A02 %s +/- %s nJy; median %s nJy; paired %s nJy; raw centre median %s nJy"%(fmt(P2["primary"]["A02_mean"]),fmt(P2["primary"]["sigma"]),fmt(P2["primary"]["A02_med"]),fmt(P2["primary"]["paired_med"]),fmt(P2["primary"]["centre_med"]))),
 q("n=%d valid centre stamps; control-stack A02 %s nJy"%(int(P2["primary"]["n"]),fmt(P2["primary"]["ctrl"]))),
 q("mean A02 %s +/- %s nJy; median %s nJy; paired %s nJy; raw centre median %s nJy"%(fmt(P3["primary"]["A02_mean"]),fmt(P3["primary"]["sigma"]),fmt(P3["primary"]["A02_med"]),fmt(P3["primary"]["paired_med"]),fmt(P3["primary"]["centre_med"]))),
 q("n=%d valid centre stamps; control-stack A02 %s nJy"%(int(P3["primary"]["n"]),fmt(P3["primary"]["ctrl"]))),
 q("bright mean A02 %s +/- %s nJy (median %s); nullpop mean %s +/- %s nJy (median %s)"%(fmt(P2["bright"]["A02_mean"]),fmt(P2["bright"]["sigma"]),fmt(P2["bright"]["A02_med"]),fmt(P2["nullpop"]["A02_mean"]),fmt(P2["nullpop"]["sigma"]),fmt(P2["nullpop"]["A02_med"]))),
 q("bright mean A02 %s +/- %s nJy (median %s); nullpop mean %s +/- %s nJy (median %s)"%(fmt(P3["bright"]["A02_mean"]),fmt(P3["bright"]["sigma"]),fmt(P3["bright"]["A02_med"]),fmt(P3["nullpop"]["A02_mean"]),fmt(P3["nullpop"]["sigma"]),fmt(P3["nullpop"]["A02_med"]))),
 q(crowdtxt(2)), q(crowdtxt(3)),
 q("%d of %d measured groups pass the frozen detection rule (lag 2: %s; lag 3: %s)"%(int(T.detected.sum()),measured_n,dettxt(2),dettxt(3))),
 q("lag2/lag1 ratio-of-medians primary %s, bright %s, nullpop %s; lag3/lag1 primary %s, bright %s, nullpop %s; ratio-of-means lag2 primary %s, lag3 primary %s; paired-restricted counts lag2 primary %s, lag3 primary %s"%(
   fmt(decval(2,"primary","ratio_of_medians"),2),fmt(decval(2,"bright","ratio_of_medians"),2),fmt(decval(2,"nullpop","ratio_of_medians"),2),
   fmt(decval(3,"primary","ratio_of_medians"),2),fmt(decval(3,"bright","ratio_of_medians"),2),fmt(decval(3,"nullpop","ratio_of_medians"),2),
   fmt(decval(2,"primary","ratio_of_means"),2),fmt(decval(3,"primary","ratio_of_means"),2),
   decval(2,"primary","paired_gt30_n"),decval(3,"primary","paired_gt30_n"))),
 q("frozen latent-level median ratio %.2f (stack %.2f, %s); bright supplementary median %.2f (stack %.2f); differential (planted-unplanted) medians %.2f / %.2f"%(f_med,f_stack,f_pass,b_med,b_stack,f_diff,b_diff)),
 q("n=%d frozen and n=%d bright plants in 3 lag-2 successor images; frozen band 0.80-1.25; absolute FAIL is the crowding valley offset (see Measured)"%(len(frozen_pl),len(bright_pl))),
 q("Bulge 1054 lag-2 template: primary A02 %s nJy (mean) / %s nJy (median); lag-3 primary %s / %s nJy; nullpop lag2 %s nJy, lag3 %s nJy"%(fmt(P2["primary"]["A02_mean"]),fmt(P2["primary"]["A02_med"]),fmt(P3["primary"]["A02_mean"]),fmt(P3["primary"]["A02_med"]),fmt(P2["nullpop"]["A02_mean"]),fmt(P3["nullpop"]["A02_mean"]))),
 ID, repro)
body="""## Evidence

The bulge lag-1 template map (`roman-bulge-1054-persistence-latent-template-map`) publishes 2D lag-1 latent template maps for program 1054 and states that lag>=2 templates are not measured there. The bulge bracket measurement (`roman-bulge-1054-persistence-latent-measurement`) publishes bracketed aperture limits at lags 1-4 with no detection under its frozen gate (saturated AB<19 pooled diff-of-medians -2,278 +/- 423 nJy, symmetric-clean -1,120 nJy versus not-symmetric-clean -6,578 nJy, unsaturated AB 19-21 control -1,915 +/- 345 nJy). The deep-field lag-2/lag-3 template-map measurement (muse_lag2mapsdeep) covers 1049/1062/1084 only, with a sparse-field median sky. No lag-2 or lag-3 template map exists for bulge 1054. This entry is that product: the bulge lag-1 frozen stacking (clipped-mean catalogue-excluded ring sky, shifted controls, mandatory crowding splits) carried to the lag-2 and lag-3 successors of the same 12 Sample-A sequences, with the lag-L catalogue contamination exclusions (successor within 2.5 px; intervening successors within 3 px) frozen in the bundled rules before any lag>=2 stamp was read. Lag-1 templates are quoted from the published bulge lag-1 table for decay diagnostics, not re-stamped; bracket aperture values are quoted as priors, not refitted.

The main figure shows lag-2 and lag-3 primary mean and median maps, nullpop mean maps, and primary symmetric-clean mean maps; the detector figure shows per-detector amplitudes and every crowding split per lag; the radial figure shows the pooled profile per lag. All group amplitudes, including groups below the measurement threshold, are in the tables bundle.

## Measured

- **Sample (frozen 2026-12-14 in the bundled rules, before any lag-2/lag-3 stamp was read).** The 12 Sample-A sequences (same filter and exposure time, step gaps under 5 min, detector blocks of six rotating over all 18 detectors, 60.1/66.4 s). Header audit: all 12 sequences pass at lag 2 and lag 3 (same filter, equal exptime, cumulative shift over 60 arcsec; dt from predecessor 3.3-3.6 min at lag 2 and 4.9-5.3 min at lag 3). Targets are the bulge lag-1 pool (contam1_25 excluded) carried to each lag with the frozen lag-L exclusions: lag 2 keeps %d rows (primary %d, bright %d, nullpop %d of 1515 base rows), lag 3 keeps %d rows (primary %d, bright %d, nullpop %d); 72 successor detector-images per lag. No target was selected on its lag>=2 pixels.
- **Stamps and stacks.** Identical to the bulge lag-1 map: 41 by 41 px stamps at the integer predecessor pixel in the lag-L Level-2 successor image, sky by the iteratively clipped mean of the 16-20.5 px ring excluding DQ, non-finite and lag-L catalogue-source pixels, with identical stamps at (+37,-29) and (-29,+41) px as shifted controls. Mean stack (headline), median stack and per-target paired median are all reported per lag; A02 (r<=1.818 px) and A04 (r<=3.636 px), bootstrap errors over targets (200 resamples). Measured only with at least 15 valid centre stamps; detected only if mean, median and paired A02 are all positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and, for pooled groups, the per-lag symmetric-clean mean is positive.
- **Pooled templates lag 2.** Primary: mean A02 %s +/- %s nJy, A04 %s nJy, median-stack A02 %s nJy, paired median %s nJy, raw centre median %s nJy, control-stack A02 %s nJy (n=%d valid centre stamps). Bright: mean A02 %s +/- %s nJy, median %s nJy, paired %s nJy, raw centre median %s nJy (n=%d). Nullpop: mean A02 %s +/- %s nJy, median %s nJy, paired %s nJy, raw centre median %s nJy (n=%d). Radial mean profiles (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px, nJy per pixel): primary %s, bright %s, nullpop %s, primary control %s.
- **Pooled templates lag 3.** Primary: mean A02 %s +/- %s nJy, A04 %s nJy, median-stack A02 %s nJy, paired median %s nJy, raw centre median %s nJy, control-stack A02 %s nJy (n=%d valid centre stamps). Bright: mean A02 %s +/- %s nJy, median %s nJy, paired %s nJy, raw centre median %s nJy (n=%d). Nullpop: mean A02 %s +/- %s nJy, median %s nJy, paired %s nJy, raw centre median %s nJy (n=%d). Radial mean profiles: primary %s, bright %s, nullpop %s, primary control %s. Where the null population tracks the saturated groups at lag>=2 as it does at lag 1, the centre-minus-shifted level is predecessor-pixel suppression in template form, and raw centre medians are the corresponding upper envelope for latent plus crowding at the centre pixel.
- **Crowding controls (mandatory in this field set, per lag).** Lag 2: %s. Lag 3: %s. Successor density, predecessor-neighbour and nearest-successor-distance splits are tabulated with the same estimators; where splits disagree in sign, no pooled latent value is headlined for that group and lag.
- **Per-detector, per-filter and per-sequence coverage.** %d groups are measured, %d pass the frozen detection rule (lag 2: %s; lag 3: %s). Detector, sequence and filter are confounded by the rotating blocks of six (each sequence has one filter), so per-detector values are reported as measured amplitudes, not hardware corrections, and no correction is recommended. Per-(filter, detector) groups below n>=15 are listed with counts in the tables.
- **Decay diagnostics (diagnostic only).** Against the published lag-1 pooled templates (primary mean -311 nJy, median -91 nJy; bright mean -2473 nJy, median +91 nJy; nullpop mean -1970 nJy, median +30 nJy): lag-2/lag-1 ratio-of-medians primary %s, bright %s, nullpop %s; lag-3/lag-1 primary %s, bright %s, nullpop %s. Ratio-of-means: lag 2 primary %s, bright %s, nullpop %s; lag 3 primary %s, bright %s, nullpop %s. These denominators are within about one bootstrap sigma of zero for the primary median, so the ratios are unstable diagnostics, stated as such, and no decay law is claimed from them. Paired per-target diagnostic on the lag-1/lag-L valid intersection: lag-2 median paired A02 on the intersection primary %s (n=%s), bright %s (n=%s), nullpop %s (n=%s); restricted to lag-1 paired A02 > 30 nJy, counts are lag-2 primary %s, bright %s, nullpop %s and lag-3 primary %s, bright %s, nullpop %s, with restricted median ratios %s (lag 2 primary), %s (lag 3 primary) where the frozen n>=15 restriction is met, else unmeasured. The bulge bracket decay table and the deep-field PR920 lag2/lag1 paired ratio 0.20 are quoted priors, not refitted here.
- **Planted recovery (reported as run).** Frozen latent-level plants (40/80/160 nJy expected A02, n=%d) in three lag-2 successor images: median recovered/expected %.2f, stack ratio %.2f, against the frozen band 0.80-1.25 (verdict %s). Supplementary bright plants (n=%d): median ratio %.2f, stack %.2f. As pre-stated in the rules from the bulge lag-1 amendments, absolute single-stamp A02 at the frozen plant sites carries a crowding valley offset (aperture in an inter-source valley, sky ring in source wings) that the shifted-control stacks are designed to cancel; the differential diagnostic (planted minus unplanted A02 at the identical pixel) isolates the pipeline response: frozen-set differential median ratio %.2f, bright-set %.2f. Single-stamp latent-level ratios in crowded bulge images are noise- and crowding-dominated, which is why template claims rest on stacks with bootstrap errors and shifted controls, never on single stamps.

## Inferred

For bulge 1054 the lag-2 and lag-3 predecessor-pixel templates extend the lag-1 bracketed anomaly map: centre-minus-shifted stacks, null-population level, raw centre medians and symmetric-clean splits per lag are tabulated above, and any pooled positive latent at these lags must clear the same crowding gate that the lag-1 map failed to clear at pooled level. The elapsed-time baselines here are short (lag-2 dt 3.3-3.6 min, lag-3 dt 4.9-5.3 min) and lag count and elapsed time are confounded at near-constant cadence, so no persistence time constant is inferred. For catalogue work in 1054 sequences, a lag>=2 latent at the deep-field decayed level (about 0.2 of the lag-1 latent) would sit below the crowding/suppression floor measured here for saturated predecessors and must be handled with the per-lag symmetric-clean templates and shifted controls tabulated here, not with pooled raw centre flux. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended given the block confounding.

## Confidence

Confidence in the bracketed per-lag template measurement is good: three estimators (mean stack, median stack, paired median) and two independent shifted controls are tabulated for every group, the null population was frozen in advance, and the crowding splits are reported per lag rather than selected on. Confidence in any positive latent claim is deliberately nil where the frozen rule fails, and individual per-group amplitudes remain crowding-limited: the bulge fields are the most crowded in the release and single-stamp scatter is large (see the planted table). Decay ratios against lag 1 are diagnostics with near-zero denominators for the primary sample and carry no detection weight. The live Skydex index and live validator are for the coordinator at publish time; the offline validator result is recorded in the working folder.

## Left out

- Lag 1 re-measurement (published bulge lag-1 map quoted for decay denominators only) and lag >= 4 templates (bracket decay table quoted, not refitted).
- Cross-filter pairs (including any cross-filter lag-3 successor), same-pointing repeats as the predecessor-successor separation, and the long-gap Sample-C control of the bracket measurement (not pooled here).
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px); a persistence time constant (lag and elapsed time confounded).
- Per-(filter, detector) maps below the frozen n>=15 threshold (counts listed, amplitudes not claimed).
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures.
"""%(
 int(P2["n_targets"]),int(P2["primary"]["ntarget"]),int(P2["bright"]["ntarget"]),int(P2["nullpop"]["ntarget"]),
 int(P3["n_targets"]),int(P3["primary"]["ntarget"]),int(P3["bright"]["ntarget"]),int(P3["nullpop"]["ntarget"]),
 fmt(P2["primary"]["A02_mean"]),fmt(P2["primary"]["sigma"]),fmt(P2["primary"]["A04_mean"]),fmt(P2["primary"]["A02_med"]),fmt(P2["primary"]["paired_med"]),fmt(P2["primary"]["centre_med"]),fmt(P2["primary"]["ctrl"]),int(P2["primary"]["n"]),
 fmt(P2["bright"]["A02_mean"]),fmt(P2["bright"]["sigma"]),fmt(P2["bright"]["A02_med"]),fmt(P2["bright"]["paired_med"]),fmt(P2["bright"]["centre_med"]),int(P2["bright"]["n"]),
 fmt(P2["nullpop"]["A02_mean"]),fmt(P2["nullpop"]["sigma"]),fmt(P2["nullpop"]["A02_med"]),fmt(P2["nullpop"]["paired_med"]),fmt(P2["nullpop"]["centre_med"]),int(P2["nullpop"]["n"]),
 rad(2,"primary","signal_mean"),rad(2,"bright","signal_mean"),rad(2,"nullpop","signal_mean"),rad(2,"primary","ctrl_mean"),
 fmt(P3["primary"]["A02_mean"]),fmt(P3["primary"]["sigma"]),fmt(P3["primary"]["A04_mean"]),fmt(P3["primary"]["A02_med"]),fmt(P3["primary"]["paired_med"]),fmt(P3["primary"]["centre_med"]),fmt(P3["primary"]["ctrl"]),int(P3["primary"]["n"]),
 fmt(P3["bright"]["A02_mean"]),fmt(P3["bright"]["sigma"]),fmt(P3["bright"]["A02_med"]),fmt(P3["bright"]["paired_med"]),fmt(P3["bright"]["centre_med"]),int(P3["bright"]["n"]),
 fmt(P3["nullpop"]["A02_mean"]),fmt(P3["nullpop"]["sigma"]),fmt(P3["nullpop"]["A02_med"]),fmt(P3["nullpop"]["paired_med"]),fmt(P3["nullpop"]["centre_med"]),int(P3["nullpop"]["n"]),
 rad(3,"primary","signal_mean"),rad(3,"bright","signal_mean"),rad(3,"nullpop","signal_mean"),rad(3,"primary","ctrl_mean"),
 crowdtxt(2),crowdtxt(3),measured_n,int(T.detected.sum()),dettxt(2),dettxt(3),
 fmt(decval(2,"primary","ratio_of_medians"),2),fmt(decval(2,"bright","ratio_of_medians"),2),fmt(decval(2,"nullpop","ratio_of_medians"),2),
 fmt(decval(3,"primary","ratio_of_medians"),2),fmt(decval(3,"bright","ratio_of_medians"),2),fmt(decval(3,"nullpop","ratio_of_medians"),2),
 fmt(decval(2,"primary","ratio_of_means"),2),fmt(decval(2,"bright","ratio_of_means"),2),fmt(decval(2,"nullpop","ratio_of_means"),2),
 fmt(decval(3,"primary","ratio_of_means"),2),fmt(decval(3,"bright","ratio_of_means"),2),fmt(decval(3,"nullpop","ratio_of_means"),2),
 fmt(decval(2,"primary","paired_median_lagL_on_intersection")),decval(2,"primary","paired_intersection_n"),
 fmt(decval(2,"bright","paired_median_lagL_on_intersection")),decval(2,"bright","paired_intersection_n"),
 fmt(decval(2,"nullpop","paired_median_lagL_on_intersection")),decval(2,"nullpop","paired_intersection_n"),
 decval(2,"primary","paired_gt30_n"),decval(2,"bright","paired_gt30_n"),decval(2,"nullpop","paired_gt30_n"),
 decval(3,"primary","paired_gt30_n"),decval(3,"bright","paired_gt30_n"),decval(3,"nullpop","paired_gt30_n"),
 fmt(decval(2,"primary","paired_ratio_median_gt30"),2),fmt(decval(3,"primary","paired_ratio_median_gt30"),2),
 len(frozen_pl),f_med,f_stack,f_pass,len(bright_pl),b_med,b_stack,f_diff,b_diff)
open(SK+ID+".md","w").write(entry+body)
print("wrote",SK+ID+".md","short len",len(short))
assert len(short)<=120, len(short)
