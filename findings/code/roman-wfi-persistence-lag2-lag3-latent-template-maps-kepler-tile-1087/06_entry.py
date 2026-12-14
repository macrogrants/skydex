import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag2mapskep/"; D=ROOT+"/skydex/muse_lag2mapskep/"
ID="roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087"
S={lag:json.load(open(W+"summary_lag%d.json"%lag)) for lag in (2,3)}
R={lag:pd.read_csv(W+"templates_table_lag%d.csv"%lag) for lag in (2,3)}
Md={lag:pd.read_csv(W+"median_table_lag%d.csv"%lag) for lag in (2,3)}
RAD={lag:pd.read_csv(W+"radial_table_lag%d.csv"%lag) for lag in (2,3)}
P={lag:pd.read_csv(W+"planted_lag%d.csv"%lag) for lag in (2,3)}
Tg={lag:pd.read_csv(W+"targets_lag%d.csv"%lag,dtype={"prog":str}) for lag in (2,3)}
def ov(lag,smp): return R[lag][(R[lag].level=="overall")&(R[lag]["sample"]==smp)].iloc[0]
def med(lag,smp): return Md[lag][(Md[lag].level=="overall")&(Md[lag].group=="all_%s"%smp)].iloc[0]
def cln(lag): return R[lag][(R[lag].level=="clean_pooled")&(R[lag].group=="primary_clean")].iloc[0]
def clnm(lag): return Md[lag][(Md[lag].level=="clean_pooled")&(Md[lag].group=="primary_clean")].iloc[0]
def plant(lag,kind):
    q=P[lag][P[lag].kind==kind]; qv=q[np.isfinite(q.ratio)]
    return dict(n=int(len(qv)),med=float(np.median(qv.ratio)) if len(qv) else float("nan"),
        stack=float(qv.measured_A02.mean()/qv.expected_A02.mean()) if len(qv) else float("nan"),
        scat=float(np.std(qv.measured_A02-qv.expected_A02)) if len(qv) else float("nan"),
        emin=float(q.expected_A02.min()) if len(q) else float("nan"),emax=float(q.expected_A02.max()) if len(q) else float("nan"))
def radstr(lag,smp):
    q=RAD[lag][(RAD[lag].level=="overall")&(RAD[lag].group=="all_%s"%smp)&(RAD[lag]["sample"]==smp)].sort_values("rlo")
    return ", ".join("%.1f (%d-%d px)"%(r.signal_raw,int(r.rlo),int(r.rhi)) for r in q.itertuples())
def detcounts(lag):
    dp=R[lag][(R[lag].level=="det_pooled")&(R[lag]["sample"]=="primary")]
    return int(dp.measured.sum()),int(dp.detected.sum()),dp
def verdict(row): return "DETECTED" if bool(row.detected) else "NOT a detection under the frozen rule (a limit)"
nprim=int((Tg[2]["sample"]=="primary").sum()); nbright=int((Tg[2]["sample"]=="bright").sum()); nnull=int((Tg[2]["sample"]=="nullpop").sum())
lines=[]
for lag in (2,3):
    op,ob,on=ov(lag,"primary"),ov(lag,"bright"),ov(lag,"nullpop")
    mp,mb,mn=med(lag,"primary"),med(lag,"bright"),med(lag,"nullpop")
    cp,cm=cln(lag),clnm(lag)
    nmeas,ndet,dp=detcounts(lag)
    dpm=Md[lag][(Md[lag].level=="det_pooled")&(Md[lag]["sample"]=="primary")]
    pf,pb=plant(lag,"frozen"),plant(lag,"bright")
    fpass="PASS" if 0.80<=pf["med"]<=1.25 else "FAIL"
    ab15=R[lag][(R[lag].level=="ab_slice")&(R[lag].group=="primary_ab15_16")].iloc[0]
    ab16=R[lag][(R[lag].level=="ab_slice")&(R[lag].group=="primary_ab16_17")].iloc[0]
    lines.append(dict(lag=lag,op=op,ob=ob,on=on,mp=mp,mb=mb,mn=mn,cp=cp,cm=cm,nmeas=nmeas,ndet=ndet,
        dpm_min=float(dpm.median_stack_A02_raw.min()),dpm_max=float(dpm.median_stack_A02_raw.max()),
        pf=pf,pb=pb,fpass=fpass,ab15=ab15,ab16=ab16,
        nvalp=int(op.n_centre_valid),nvalb=int(ob.n_centre_valid),nvaln=int(on.n_centre_valid)))
L2,L3=lines
short=("Kepler tile 1087 F146 lag-2/lag-3 latent template maps: primary median A02 %.0f nJy (lag2), %.0f nJy (lag3), null %.0f/%.0f nJy"
       % (L2["mp"].median_stack_A02_raw,L3["mp"].median_stack_A02_raw,L2["mn"].median_stack_A02_raw,L3["mn"].median_stack_A02_raw))
def lagclaim(x):
    return ("lag %d: pooled primary mean-stack A02 %.1f +/- %.1f nJy (normalised %.3g, A04 %.1f nJy, peak %.1f nJy/pixel, control-stack A02 %.1f nJy; %s), median-stack A02 %.1f nJy with paired per-target median %.1f nJy, radial mean profile %s nJy/pixel; bright saturated AB<15 slice mean A02 %.1f +/- %.1f nJy (median stack %.1f nJy); unsaturated AB19-21 null mean A02 %.1f +/- %.1f nJy (median stack %.1f nJy); clean primary subset (no succ1/succ2 catalogue flag at the pred pixel, %d targets) mean A02 %.1f +/- %.1f nJy and median-stack %.1f nJy; of 18 per-detector primary groups %d are measured and %d pass the frozen detection rule; frozen planted test at 10/20/40 nJy median ratio %.3f (%s, band 0.80-1.25), stack %.3f, single-stamp scatter %.1f nJy (n=%d), bright supplementary median %.3f stack %.3f (n=%d)"
      % (x["lag"],x["op"].A02_raw_nJy,x["op"].A02_raw_sigma,x["op"].A02_norm_frac,x["op"].A04_raw_nJy,x["op"].peak_nJy_pix,x["op"].A02_ctrl_raw_nJy,verdict(x["op"]),x["mp"].median_stack_A02_raw,x["mp"].paired_median_A02_raw,radstr(x["lag"],"primary"),x["ob"].A02_raw_nJy,x["ob"].A02_raw_sigma,x["mb"].median_stack_A02_raw,x["on"].A02_raw_nJy,x["on"].A02_raw_sigma,x["mn"].median_stack_A02_raw,int(x["cp"].n_target),x["cp"].A02_raw_nJy,x["cp"].A02_raw_sigma,x["cm"].median_stack_A02_raw,x["nmeas"],x["ndet"],x["pf"]["med"],x["fpass"],x["pf"]["stack"],x["pf"]["scat"],x["pf"]["n"],x["pb"]["med"],x["pb"]["stack"],x["pb"]["n"]))
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-2 and lag-3 latent template maps per detector for program 1087 (Kepler tile, F146 only, 28.46223 s exposures) in separated-pointing quadruple pairs only (%d predecessor targets per lag: %d primary saturated AB15-17, %d bright saturated AB<15, %d capped unsaturated AB19-21 null; 96 successor detector-images per lag; identical targets and frozen stacking geometry to the lag-1 Kepler map task, lag 2 = pred to succ2 and lag 3 = pred to succ3). " % (len(Tg[2]),nprim,nbright,nnull)
  + lagclaim(L2) + ". " + lagclaim(L3) +
  ". For comparison the quoted lag-1 map gives pooled primary median-stack A02 23.5 nJy (mean stack 7.5 +/- 21.5 nJy, not a detection under the same frozen rule) and the quoted bracket diff-of-medians are 17.8 (lag1), 3.1 (lag2) and -2.3 nJy (lag3) for pooled saturated AB<19; no lag-1 stamp is re-read here.")
def q(s): return "'" + str(s).replace(chr(39),chr(39)*2) + "'"
codefiles=[("run_all.sh","Commands in the order they were run"),("run_resume.sh","Detached resume chain for the post-stamp steps after the first chain was terminated with its launching SSH session (mechanics only, see RULES amendment)"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),("RULES.md","Frozen dated rules (2026-12-14), written before any lag-2/lag-3 successor pixel stamp was read"),("01_select.py","Pair and target selection: identical 2421-target sample to the lag-1 Kepler map task, succ2/succ3 per lag"),("02_stack.py","Level-2 range-read successor stamp extraction per lag (centre plus two shifted controls per target)"),("stamps_lib.py","Frozen 41x41 stamp extraction, sky ring and aperture definitions (copied unchanged from the lag-1 map task)"),("03_templates.py","Frozen mean-stack template maps per lag, aperture amplitudes, bootstrap errors, detection rule and clean-subset diagnostic"),("03b_median.py","Median-stack and paired-median diagnostic table per lag"),("03c_medmaps.py","Median-stack template maps per lag used in the figure"),("04_planted.py","Planted latent recovery per lag at 10/20/40 nJy plus supplementary bright set"),("05_fig.py","Figure script (lag-2/lag-3 template maps, per-detector amplitudes, radial profiles with quoted lag-1 reference)"),("06_entry.py","Generator of this entry"),("calio.py","HTTP range reader for Level-2 cal images (copied unchanged from the lag-1 map task)")]
repro="\n".join("  - path: findings/code/%s/%s\n    label: %s"%(ID,f,q(l)) for f,l in codefiles)
repro+="\n"+"\n".join("  - path: findings/assets/%s/%s\n    label: %s"%(ID,f,q(l)) for f,l in [("fig1_maps.png","Template maps per lag: pooled primary mean (frozen headline), pooled primary median, null median and bright median"),("fig2_detectors.png","Per-detector lag-2 and lag-3 A02 amplitudes (raw mean stack with median markers, and normalised primary)"),("fig3_radial.png","Pooled radial profiles per lag with the quoted lag-1 primary median profile as reference"),("tables.txt","All lag-2 and lag-3 template amplitude tables (mean stack, median diagnostic, radial profiles, planted recovery)")])
def measbul(x):
    return ("- **Lag %d pooled primary template (saturated AB15-17, n=%d valid centre stamps).** Mean stack: A02 %.1f +/- %.1f nJy, normalised %.3g of predecessor kron flux; A04 %.1f nJy; peak %.1f nJy/pixel; control-stack A02 %.1f nJy; under the frozen detection rule %s. Median stack (diagnostic): A02 %.1f nJy, paired per-target median %.1f nJy (p16 %.1f, p84 %.1f, paired n=%d). Radial mean profile (nJy/pixel): %s. AB sub-slices (mean stack): AB15-16 A02 %.1f +/- %.1f nJy (n=%d valid), AB16-17 A02 %.1f +/- %.1f nJy (n=%d valid). Per-detector primary: %d of 18 measured, %d pass the frozen detection rule; per-detector median-stack A02 spans %.1f to %.1f nJy. Each detector is sampled in only 5-6 of the 16 quads, so date/quad and detector are partially confounded; no hardware correction is claimed.\n"
    "- **Lag %d bright slice (saturated AB<15, secondary, n=%d valid) and null population (unsaturated AB19-21, n=%d valid).** Bright mean A02 %.1f +/- %.1f nJy (normalised %.3g), median stack %.1f nJy, paired median %.1f nJy. Null mean A02 %.1f +/- %.1f nJy, median stack %.1f nJy, paired median %.1f nJy. The bright slice is never pooled into the primary.\n"
    "- **Lag %d clean diagnostic and planted recovery.** Clean primary subset (no succ1/succ2 catalogue source flag at the pred pixel; %d targets, %d valid): mean A02 %.1f +/- %.1f nJy, median stack %.1f nJy. Planted at expected A02 10/20/40 nJy in three real successor images of this lag: median recovered/expected %.3f against the frozen band 0.80-1.25 (verdict %s), stack ratio %.3f, single-stamp scatter %.1f nJy (n=%d); supplementary bright plants (%.0f-%.0f nJy, n=%d) median %.3f, stack %.3f, scatter %.1f nJy. Single-stamp scatter at latent level in these 28 s images exceeds the plant levels, so the planted test is a pipeline-recovery and sensitivity statement; the stacked-template bootstrap error is the operative sensitivity."
    % (x["lag"],x["nvalp"],x["op"].A02_raw_nJy,x["op"].A02_raw_sigma,x["op"].A02_norm_frac,x["op"].A04_raw_nJy,x["op"].peak_nJy_pix,x["op"].A02_ctrl_raw_nJy,verdict(x["op"]),x["mp"].median_stack_A02_raw,x["mp"].paired_median_A02_raw,x["mp"].paired_p16,x["mp"].paired_p84,int(x["mp"].paired_n),radstr(x["lag"],"primary"),x["ab15"].A02_raw_nJy,x["ab15"].A02_raw_sigma,int(x["ab15"].n_centre_valid),x["ab16"].A02_raw_nJy,x["ab16"].A02_raw_sigma,int(x["ab16"].n_centre_valid),x["nmeas"],x["ndet"],x["dpm_min"],x["dpm_max"],
       x["lag"],x["nvalb"],x["nvaln"],x["ob"].A02_raw_nJy,x["ob"].A02_raw_sigma,x["ob"].A02_norm_frac,x["mb"].median_stack_A02_raw,x["mb"].paired_median_A02_raw,x["on"].A02_raw_nJy,x["on"].A02_raw_sigma,x["mn"].median_stack_A02_raw,x["mn"].paired_median_A02_raw,
       x["lag"],int(x["cp"].n_target),int(x["cp"].n_centre_valid),x["cp"].A02_raw_nJy,x["cp"].A02_raw_sigma,x["cm"].median_stack_A02_raw,x["pf"]["med"],x["fpass"],x["pf"]["stack"],x["pf"]["scat"],x["pf"]["n"],x["pb"]["emin"],x["pb"]["emax"],x["pb"]["n"],x["pb"]["med"],x["pb"]["stack"],x["pb"]["scat"]))
entry="""---
id: %s
name: %s
short_description: %s
claim: %s
claim_type: measurement
status: candidate
kind: kepler1087-persistence-lag2-lag3-latent-template-maps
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
- Roman WFI program 1087 Kepler tile lag-2 lag-3 latent template maps F146
summary_rows:
- label: 'Searched'
  value: %s
  dim: '16 separated quadruples, pred to succ2 (lag2) and pred to succ3 (lag3), F146 28.46223 s only, rotating six-detector blocks, all 18 detectors'
- label: 'Lag2 pooled primary template'
  value: %s
  dim: %s
- label: 'Lag3 pooled primary template'
  value: %s
  dim: %s
- label: 'Bright and null populations'
  value: %s
  dim: %s
- label: 'Clean diagnostic'
  value: %s
  dim: 'Primary subset with no succ1/succ2 catalogue flag at the pred pixel (intermediate/direct contamination guard); succ3 direct contamination unflagged in the design table'
- label: 'Per-detector coverage'
  value: %s
  dim: 'Per-detector groups are the (filter, detector) groups: 1087 is F146 only'
- label: 'Planted recovery'
  value: %s
  dim: %s
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087 (Kepler tile, F146); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket. Predecessor catalogue data via the public Level-4 catalogues as tabulated by the prior Kepler bracket measurement (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1087
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: %s
reproduce:
  command: 'sh findings/code/%s/run_all.sh'
  files:
%s
---

## Evidence

The lag-1 Kepler map measurement (%s) publishes 2D lag-1 latent template maps per detector for program 1087 (pooled primary mean-stack A02 7.5 +/- 21.5 nJy, not a detection under the frozen rule; median-stack A02 23.5 nJy, paired median 22.2 nJy), and the Kepler bracket measurement (%s) publishes forced-aperture brackets at lags 1-3 (pooled saturated AB<19 centre diff-of-medians 17.8, 3.1 and -2.3 nJy at lags 1, 2 and 3). Neither publishes a 2D stacked template map at lag 2 or lag 3 for any field in program 1087. This entry is that lag-2/lag-3 map product: identical 2421 predecessors, identical 41 by 41 px stamps, shifted controls, ring sky, DQ masking, apertures and bootstrap as the lag-1 map task, with the successor image taken two and three exposures after the predecessor instead of one. Lag-1 numbers and bracket numbers above are quoted, not refitted; no lag-1 stamp is re-read here.

## Measured

- **Sample (frozen before any lag-2/lag-3 successor pixel was read).** Separated pointing only: the 16 quadruples of the prior bracket sample (four consecutive F146 exposures, 28.46223 s, step gaps under 15 min, pointing shifts over 60 arcsec per step), in rotating six-detector blocks so all 18 detectors including wfi06 are sampled (96 successor detector-images per lag). Lag-2 elapsed gaps are 2.80-4.70 min and lag-3 gaps 4.06-6.99 min except quad A3 at 16.54 min (design table). Targets are the prior isolated catalogue predecessors with the lag-1 contamination flag false, identical to the lag-1 map task: primary saturated AB15-17 (%d targets), bright saturated AB<15 (%d targets, secondary slice), null unsaturated AB19-21 capped at 30 per detector (%d targets). No target was selected on its lag-2/lag-3 successor pixels.
- **Stamps and stacks.** Identical frozen definitions to the lag-1 map task: 41 by 41 px stamp at the integer predecessor pixel, sky = median of the 16-20.5 px ring excluding DQ/non-finite pixels, DQ set NaN, controls at (+37,-29) and (-29,+41) px in the same successor image, validity as in the rules. Headline template = mean centre stack minus mean control stack; median stack and paired per-target median are diagnostics. A02 sums the template within 1.818 px, A04 within 3.636 px; bootstrap over targets (200 resamples). A group is measured only with at least 15 valid centre stamps and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero. A predeclared clean diagnostic restricts the pooled primary to rows with no succ1 or succ2 catalogue-source flag at the predecessor pixel (intermediate illumination and, for lag 2, direct successor contamination above the prior catalogue flux cut); direct succ3 contamination has no such flag in the design table and is not excluded anywhere.
%s
%s
- **Lag ladder (measured here vs quoted lag-1/bracket values).** The quoted lag-1 pooled primary median-stack A02 is 23.5 nJy (mean stack 7.5 +/- 21.5 nJy, control-stack A02 43.5 nJy, not detected under the same rule); the lag-2 and lag-3 median-stack values measured above (%s) sit against that reference in fig1 and fig3, and the quoted bracket diff-of-medians decay 17.8 to 3.1 to -2.3 nJy (lags 1-3, pooled saturated AB<19) is the aperture-level expectation of the same decay. Whether each lag passes the frozen mean-stack detection rule is stated per lag in the bullets above; a median-stack excess without a mean-stack detection is reported as a diagnostic, not promoted.

## Inferred

The lag-2 and lag-3 template maps extend the Kepler-tile latent template from lag 1 to two and three exposures after a saturated predecessor at 28 s: whatever central template concentration survives at these lags is shown per lag in the pooled median maps and radial profiles, against the null population measured identically and against the quoted lag-1 median profile in fig3. Elapsed time and exposure count increase together in this sample (lag-2 gaps 2.8-4.7 min, lag-3 gaps mostly 4.1-7.0 min), so the ladder is an exposure-count ladder at near-constant short spacing, not a clean elapsed-time law; quad A3 (lag-3 gap 16.5 min) is a single mixed point, not a split. For latent flagging in catalogue work on 1087, a lag-2/lag-3 correction should use the per-lag templates tabulated here rather than rescaling the lag-1 template, and the bright AB<15 slice should not be pooled with AB15-17 at any lag. Nothing here re-adjudicates any named source.

## Confidence

Confidence in a lag-2/lag-3 template rests on the same checks as the lag-1 map: the unsaturated null population measured identically in the same successor images, the shifted-control stacks entering the frozen detection rule, the clean-subset diagnostic guarding catalogue-flagged intermediate/direct contamination, and the planted recovery at each lag. The frozen mean stack is outlier-dominated in these crowded 28 s stamps (lag-1 pooled bootstrap sigma 21.5 nJy on a 7.5 nJy mean), so per-lag verdicts are stated group by group from the tables and no claim rests on a mean amplitude that fails its rule. The planted tests are reported as run: single-stamp scatter at the 10/20/40 nJy latent levels bounds single-stamp readings, while the stacked bootstrap error bounds the template. Direct succ3 catalogue contamination is unflagged (stated), so a small number of directly contaminated lag-3 centre stamps cannot be excluded by the design flags; the median diagnostic is the robust summary under that limitation.

## Left out

- Lag-1 templates re-measured (quoted from %s only) and any lag beyond 3.
- Same-pointing repeats and any pair with shift <=60 arcsec, excluded by design (separated-pointing samples only).
- Cross-filter pairs (none exist in program 1087, F146 only).
- Predecessor peak-pixel fluence (saturation flag and kron AB used); sub-pixel template structure below integer-centre rounding (disclosed blurring under 0.5 px); a clean elapsed-time versus exposure-count separation (confounded, stated); direct succ3 catalogue contamination flags (absent in the design table).
- The full stamp cubes (2421 targets by 3 stamps per lag) are not bundled; the scripts rebuild them from the public bucket by range reads.

## Open questions

- A fluence-normalised lag-2/lag-3 template (stamps normalised by predecessor peak-pixel fluence) would test whether the per-detector spread tightens at these lags.
- A joint lag ladder across the 28 s Kepler tile and the deep-field map tasks (60 s, 297 s, 306.8 s) can test exposure-time dependence of the decay shape, not only the aperture amplitude.
- Whether the lag-3 template wing differs in radial shape from lag 1 can be tested once direct succ3 contamination flags are tabulated.

## Reproduce

The attached code bundle contains the dated frozen rules, the pair and target selection (read-only inputs from the prior bracket measurement), the Level-2 range-read stamp extraction per lag, the mean-stack template construction with bootstrap errors and clean diagnostic, the median diagnostics, the planted recovery per lag, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range reads and never written to disk. The working stamp cubes are not bundled; the scripts rebuild them. All tables are concatenated in the attached tables.txt.
"""%(ID,q("Roman WFI persistence lag-2/lag-3 latent template maps, Kepler tile program 1087 (F146, 28 s)"),q(short),q(claim),2421,ID,q("Per-detector lag-2 and lag-3 template amplitudes pooled over quads: raw mean-stack A02 with median-stack markers (top) and normalised primary A02 (bottom), bootstrap errors."),ID,q("Pooled radial profiles per lag: median-stack primary, bright and null profiles (dotted triangles), primary mean-stack profile (solid) and the quoted lag-1 primary median profile (dashed grey)."),ID,q("Lag-2/lag-3 latent template maps (centre stack minus shifted-control stack) for program 1087 F146. Per lag: pooled primary mean stack (frozen headline estimator, saturated AB15-17), pooled primary median stack, null-population median stack and bright saturated AB<15 median stack. Common colour scale in nJy per pixel, set by the pooled primary median maps."),q("%d targets per lag (%d primary saturated AB15-17, %d bright AB<15, %d null AB19-21 capped), 96 successor detector-images per lag"%(len(Tg[2]),nprim,nbright,nnull)),
q("lag2 mean A02 %.1f +/- %.1f nJy; median stack %.1f nJy; %s"%(L2["op"].A02_raw_nJy,L2["op"].A02_raw_sigma,L2["mp"].median_stack_A02_raw,verdict(L2["op"]))),q("n=%d valid centre stamps; control-stack A02 %.1f nJy"%(L2["nvalp"],L2["op"].A02_ctrl_raw_nJy)),
q("lag3 mean A02 %.1f +/- %.1f nJy; median stack %.1f nJy; %s"%(L3["op"].A02_raw_nJy,L3["op"].A02_raw_sigma,L3["mp"].median_stack_A02_raw,verdict(L3["op"]))),q("n=%d valid centre stamps; control-stack A02 %.1f nJy"%(L3["nvalp"],L3["op"].A02_ctrl_raw_nJy)),
q("bright mean A02 %.1f / %.1f nJy (lag2/lag3): median %.1f / %.1f nJy; null mean %.1f / %.1f nJy, median %.1f / %.1f nJy"%(L2["ob"].A02_raw_nJy,L3["ob"].A02_raw_nJy,L2["mb"].median_stack_A02_raw,L3["mb"].median_stack_A02_raw,L2["on"].A02_raw_nJy,L3["on"].A02_raw_nJy,L2["mn"].median_stack_A02_raw,L3["mn"].median_stack_A02_raw)),
q("bright slice is secondary and never pooled into primary; null population measured identically in the same successor images"),
q("lag2 clean mean %.1f +/- %.1f nJy (median %.1f); lag3 clean mean %.1f +/- %.1f nJy (median %.1f)"%(L2["cp"].A02_raw_nJy,L2["cp"].A02_raw_sigma,L2["cm"].median_stack_A02_raw,L3["cp"].A02_raw_nJy,L3["cp"].A02_raw_sigma,L3["cm"].median_stack_A02_raw)),
q("%d/%d lag2 and %d/%d lag3 pooled per-detector primary groups pass the frozen detection rule (measured groups in tables)"%(L2["ndet"],L2["nmeas"],L3["ndet"],L3["nmeas"])),
q("lag2 frozen median %.3f (%s), stack %.3f; lag3 frozen median %.3f (%s), stack %.3f"%(L2["pf"]["med"],L2["fpass"],L2["pf"]["stack"],L3["pf"]["med"],L3["fpass"],L3["pf"]["stack"])),
q("n=%d per lag at 10/20/40 nJy; bright median %.3f / %.3f; scatter %.1f / %.1f nJy"%(L2["pf"]["n"],L2["pb"]["med"],L3["pb"]["med"],L2["pf"]["scat"],L3["pf"]["scat"])),
q("Pooled lag-2/lag-3 latent templates: see summary rows and Measured"),ID,repro,
"roman-wfi-persistence-latent-template-maps-kepler-tile-1087","roman-wfi-persistence-kepler-tile-1087-measurement",
nprim,nbright,nnull,measbul(L2),measbul(L3),
"lag2 median %.1f nJy and lag3 median %.1f nJy"%(L2["mp"].median_stack_A02_raw,L3["mp"].median_stack_A02_raw),
"roman-wfi-persistence-latent-template-maps-kepler-tile-1087")
os.makedirs(D,exist_ok=True)
open(D+ID+".md","w").write(entry)
with open(W+"tables.txt","w") as f:
    for lag in (2,3):
        for name,df in [("templates_table_lag%d.csv (mean-stack amplitudes, all groups)"%lag,R[lag]),("median_table_lag%d.csv (median-stack diagnostic)"%lag,Md[lag]),("radial_table_lag%d.csv"%lag,RAD[lag]),("planted_lag%d.csv"%lag,P[lag])]:
            f.write("### %s\n"%name); f.write(df.to_csv(index=False)); f.write("\n")
        f.write("### summary_lag%d.json\n"%lag); f.write(json.dumps(S[lag],indent=1)); f.write("\n\n")
print("entry written",ID,"claim chars",len(claim),"short chars",len(short))
