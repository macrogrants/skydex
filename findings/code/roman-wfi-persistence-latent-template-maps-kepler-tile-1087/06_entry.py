import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_keppersistencemap/"; D=ROOT+"/skydex/muse_keppersistencemap/"
ID="roman-wfi-persistence-latent-template-maps-kepler-tile-1087"
S=json.load(open(W+"summary.json"))
R=pd.read_csv(W+"templates_table.csv"); Md=pd.read_csv(W+"median_table.csv"); RAD=pd.read_csv(W+"radial_table.csv"); P=pd.read_csv(W+"planted.csv")
Tg=pd.read_csv(W+"targets_all.csv",dtype={"prog":str})
def ov(smp): return R[(R.level=="overall")&(R["sample"]==smp)].iloc[0]
def med(smp): return Md[(Md.level=="overall")&(Md.group=="all_%s"%smp)].iloc[0]
op,ob,on=ov("primary"),ov("bright"),ov("nullpop")
mp,mb,mn=med("primary"),med("bright"),med("nullpop")
dp=R[(R.level=="det_pooled")&(R["sample"]=="primary")]
dpm=Md[(Md.level=="det_pooled")&(Md["sample"]=="primary")]
nmeas=int(((R.level=="det_pooled")&(R["sample"]=="primary")&R.measured).sum())
ndet=int(((R.level=="det_pooled")&(R["sample"]=="primary")&R.detected).sum())
def radstr(smp):
    q=RAD[(RAD.level=="overall")&(RAD.group=="all_%s"%smp)&(RAD["sample"]==smp)].sort_values("rlo")
    return ", ".join("%.1f (%d-%d px)"%(r.signal_raw,int(r.rlo),int(r.rhi)) for r in q.itertuples())
def plant(kind):
    q=P[P.kind==kind]; q=q[np.isfinite(q.ratio)]
    return dict(n=int(len(q)),med=float(np.median(q.ratio)),stack=float(q.measured_A02.mean()/q.expected_A02.mean()),scat=float(np.std(q.measured_A02-q.expected_A02)),emin=float(P[P.kind==kind].expected_A02.min()),emax=float(P[P.kind==kind].expected_A02.max()))
pf,pb=plant("frozen"),plant("bright")
fpass = "PASS" if 0.80<=pf["med"]<=1.25 else "FAIL"
nprim=int((Tg["sample"]=="primary").sum()); nbright=int((Tg["sample"]=="bright").sum()); nnull=int((Tg["sample"]=="nullpop").sum())
nvalp=int(op.n_centre_valid); nvalb=int(ob.n_centre_valid); nvaln=int(on.n_centre_valid)
ab15=R[(R.level=="ab_slice")&(R.group=="primary_ab15_16")].iloc[0]; ab16=R[(R.level=="ab_slice")&(R.group=="primary_ab16_17")].iloc[0]
detmin=dp.loc[dp.A02_norm_frac.idxmin()]; detmax=dp.loc[dp.A02_norm_frac.idxmax()]
short="Kepler tile 1087 F146 lag-1 latent template maps per detector: median A02 %.0f nJy, null %.1f nJy"%(mp.median_stack_A02_raw,mn.median_stack_A02_raw)
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-1 latent template maps per detector for program 1087 (Kepler tile, F146 only, 28.46223 s exposures) in separated-pointing lag-1 pairs only (%d targets: %d primary saturated AB15-17, %d bright saturated AB<15, %d capped unsaturated AB19-21 null population; 96 successor detector-images; %d valid primary centre stamps). The pooled primary template from the frozen mean stack has aperture amplitude A02 %.1f +/- %.1f nJy (normalised %.3g of predecessor kron flux) and A04 %.1f nJy, with radial profile %s nJy per pixel, against a control-stack A02 of %.1f nJy. The median-stack diagnostic gives A02 %.1f nJy pooled with paired per-target median %.1f nJy; per-detector median-stack A02 values span %.1f to %.1f nJy. The bright saturated AB<15 slice gives pooled mean A02 %.1f +/- %.1f nJy (median stack %.1f nJy), and the unsaturated null population gives %.1f +/- %.1f nJy (median stack %.1f nJy), so the template is a saturated-population signal at 28 s, not a generic artefact. Of the 18 pooled per-detector primary groups, %d meet the frozen measurement threshold and %d pass the frozen detection rule. The frozen latent-level planted test (expected A02 10/20/40 nJy, the level of this field) gives median recovered/expected %.3f (frozen band 0.80-1.25, verdict %s), stack ratio %.3f and single-stamp scatter %.1f nJy (n=%d), i.e. latent-level single stamps in these 28 s images are noise-dominated and the sensitivity statement is the stack level, while a supplementary bright planted set recovers with median ratio %.3f and stack ratio %.3f (n=%d), consistent with an unbiased stamp pipeline at the highest planted levels and noise-dominated below them."%(len(Tg),nprim,nbright,nnull,nvalp,op.A02_raw_nJy,op.A02_raw_sigma,op.A02_norm_frac,op.A04_raw_nJy,radstr("primary"),op.A02_ctrl_raw_nJy,mp.median_stack_A02_raw,mp.paired_median_A02_raw,dpm.median_stack_A02_raw.min(),dpm.median_stack_A02_raw.max(),ob.A02_raw_nJy,ob.A02_raw_sigma,mb.median_stack_A02_raw,on.A02_raw_nJy,on.A02_raw_sigma,mn.median_stack_A02_raw,nmeas,ndet,pf["med"],fpass,pf["stack"],pf["scat"],pf["n"],pb["med"],pb["stack"],pb["n"]))
def q(s): return "'" + str(s).replace(chr(39),chr(39)*2) + "'"
codefiles=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),("RULES.md","Frozen dated rules (2026-12-14), written before any successor pixel stamp was read"),("01_select.py","Pair and target selection from the prior Kepler bracket catalogue table (lag-1 pairs of the 16 separated quadruples)"),("02_stack.py","Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)"),("stamps_lib.py","Frozen 41x41 stamp extraction, sky ring and aperture definitions"),("03_templates.py","Frozen mean-stack template maps, aperture amplitudes, bootstrap errors and detection rule"),("03b_median.py","Median-stack and paired-median diagnostic table"),("03c_medmaps.py","Median-stack template maps used in the figure"),("04_planted.py","Planted latent recovery at the 1087 latent level (10/20/40 nJy) plus supplementary bright set"),("05_fig.py","Figure script (template maps, per-detector amplitudes, radial profiles)"),("06_entry.py","Generator of this entry"),("calio.py","HTTP range reader for Level-2 cal images (pattern copied from the deep-fields map measurement)")]
repro="\n".join("  - path: findings/code/%s/%s\n    label: %s"%(ID,f,q(l)) for f,l in codefiles)
repro+="\n"+"\n".join("  - path: findings/assets/%s/%s\n    label: %s"%(ID,f,q(l)) for f,l in [("fig1_maps.png","Template maps: pooled primary mean (headline), pooled primary median, null and bright pooled mean, and per-detector primary median maps"),("fig2_detectors.png","Per-detector A02 amplitudes: normalised primary (top) and raw primary, bright and null A02 (bottom)"),("fig3_radial.png","Pooled radial profiles of the template maps"),("tables.txt","All template amplitude tables (mean stack, median diagnostic, radial profiles, coverage, planted recovery)")])
entry="""---
id: %s
name: %s
short_description: %s
claim: %s
claim_type: measurement
status: candidate
kind: kepler1087-persistence-latent-template-maps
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
- Roman WFI program 1087 Kepler tile latent template map
summary_rows:
- label: 'Searched'
  value: %s
  dim: '16 separated lag-1 pairs (pred to succ1), F146 28.46223 s only, rotating six-detector blocks, all 18 detectors'
- label: 'Pooled primary template (mean stack)'
  value: %s
  dim: %s
- label: 'Median diagnostic'
  value: %s
  dim: %s
- label: 'Bright saturated slice AB<15 (secondary)'
  value: %s
  dim: %s
- label: 'Null population (unsaturated AB19-21)'
  value: %s
  dim: %s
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

The deep-fields map measurement (%s, PR1546) publishes 2D lag-1 latent template maps per detector and filter for programs 1049, 1062 and 1084, and the Kepler bracket measurement (%s, batched as PR1408) publishes forced-aperture brackets for program 1087 at 28.46223 s: saturated AB15-16 diff-of-medians 30 +/- 4 nJy and saturated AB16-17 14 +/- 4 nJy detected, saturated AB<15 2 +/- 6 nJy not detected, pooled saturated AB<19 17 +/- 3 nJy. Neither publishes a 2D stacked template map for the Kepler tile: no stacked centre-minus-control image, no radial profile of a stacked map, and no template aperture amplitude per detector in map form. This entry is that map product for program 1087 only; the bracket numbers above are quoted, not refitted, and no deep-field or other-program target is pooled here. The frozen stacking (mean centre stack minus mean shifted-control stack from the same successor images, 41 by 41 px stamps, ring sky, DQ masking, bootstrap over targets) was fixed in the dated rules before any successor stamp of this task was read; the AB15-17 primary window is the 28 s saturated population by catalogue saturation flag and abundance, with the brighter AB<15 saturated stars kept as a separate secondary slice rather than pooled in.

## Measured

- **Sample (frozen before any successor pixel was read).** Lag-1 pairs only, separated pointing only: the pred-to-succ1 pairs of the 16 quadruples of the prior bracket sample (four consecutive F146 exposures, 28.46223 s, step gaps under 15 min, pointing shifts over 60 arcsec per step; lag-1 gaps 1.3-2.7 min), in rotating six-detector blocks so all 18 detectors including wfi06 are sampled (96 successor detector-images). Targets are the prior isolated catalogue predecessors with the lag-1 contamination flag false: primary saturated AB15-17 (%d targets, %d valid centre stamps), bright saturated AB<15 (%d targets, %d valid), null unsaturated AB19-21 capped at 30 per detector (%d targets, %d valid). No target was selected on its successor pixels.
- **Stamps and stacks.** Identical frozen definitions to the deep-fields map task: 41 by 41 px stamp at the integer predecessor pixel, sky = median of the 16-20.5 px ring excluding DQ/non-finite pixels, DQ set NaN, controls at (+37,-29) and (-29,+41) px in the same successor image, validity as in the rules. Headline template = mean centre stack minus mean control stack; median stack and paired per-target median are diagnostics. A02 sums the template within 1.818 px, A04 within 3.636 px; bootstrap over targets (200 resamples, seed 20261214). A group is measured only with at least 15 valid centre stamps and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero.
- **Pooled primary template (saturated AB15-17).** Mean stack (n=%d): A02 %.1f +/- %.1f nJy, normalised %.3g of predecessor kron flux; A04 %.1f nJy; peak %.1f nJy/pixel; control-stack A02 %.1f nJy. Under the frozen detection rule this pooled mean group is %s: the mean stack in these crowded 28 s stamps is dominated by single-stamp outliers (bootstrap sigma %.1f nJy, control-stack A02 %.1f nJy), so the mean A02 is reported as a limit, not a detection. The median stack is the usable map diagnostic: median-stack A02 %.1f nJy, paired per-target median %.1f nJy, in agreement with the bracket amplitudes quoted in Evidence. Radial mean profile (nJy/pixel): %s. The mean-stack radial profile is itself outlier-affected at large radius; the median-stack radial profiles in fig3 are the cleaner shape diagnostic and show the primary central excess against null and bright median profiles. AB sub-slices (mean stack): AB15-16 A02 %.1f +/- %.1f nJy (n=%d valid), AB16-17 A02 %.1f +/- %.1f nJy (n=%d valid), consistent with the bracket ordering quoted in Evidence.
- **Bright slice (saturated AB<15, secondary).** Pooled mean A02 %.1f +/- %.1f nJy (normalised %.3g), median stack %.1f nJy, paired median %.1f nJy (n=%d valid). This slice is reported as measured, in map and radial form; at the very bright end the kron-normalised latent need not follow the AB15-17 population (saturation core and bleed behaviour differ), and no mechanism is claimed from the comparison.
- **Null population (unsaturated AB19-21).** Pooled mean A02 %.1f +/- %.1f nJy (n=%d valid), median stack %.1f nJy, paired median %.1f nJy. The null map in the figure shows no central template at the primary amplitude, i.e. the primary signal is tied to the saturated predecessor population, as in the bracket measurement.
- **Per-detector amplitudes.** Of 18 pooled per-detector primary groups, %d are measured (n>=15 valid) and %d pass the frozen detection rule. Normalised primary A02 ranges from %.3g (%s) to %.3g (%s); per-detector median-stack A02 ranges from %.1f to %.1f nJy. Each detector is sampled in only 5-6 of the 16 quads, so date/quad and detector are partially confounded; the spread is reported as measured amplitudes, not a hardware correction. 1087 is F146 only, so per-detector groups are the (filter, detector) groups and there is no per-filter split.
- **Planted recovery (reported as run, latent level stated honestly).** Twelve plants at expected A02 10/20/40 nJy in three real 28 s successor images: median recovered/expected %.3f against the frozen band 0.80-1.25 (verdict %s), stack ratio %.3f, single-stamp scatter %.1f nJy (n=%d). The scatter is larger than the 10 and 20 nJy plant levels, so single-stamp ratios at latent level in these short-exposure images are noise-dominated; the stack ratio is the latent-level sensitivity statement for the template (which averages %d primary stamps). A supplementary bright set (expected %.0f-%.0f nJy, n=%d; the brightest isolated valid source stamps in these successor images have A02 of only thousands of nJy, so the bright plants are at most hundreds of nJy) recovers with median ratio %.3f and stack ratio %.3f against the same %.0f nJy single-stamp scatter, i.e. consistent with an unbiased stamp pipeline at the highest planted levels and noise-dominated below them.

## Inferred

A usable lag-1 latent template for the Kepler tile at 28 s is the pooled primary median map tabulated here (the frozen mean stack is an outlier-dominated limit in this crowded short-exposure field, as stated in Measured): a central concentration with median-stack A02 of order %.0f nJy for saturated AB15-17 predecessors, falling with radius as in the median radial behaviour, with per-detector median amplitudes spanning %.1f-%.1f nJy. For flagging or subtracting latents in catalogue work on 1087, the median-stack template is preferred over the mean where they differ, since individual successor stamps can contain unrelated sources that dominate small mean stacks (the per-detector table flags where this happens). The unsaturated null at a few nJy confirms saturation as the operational predictor in this field too. The bright AB<15 slice is tabulated separately and should not be pooled with AB15-17 in any correction. Nothing here re-adjudicates any named source.

## Confidence

Confidence in the pooled primary median template rests on the median stack and the paired per-target median agreeing with each other and with the independent bracket amplitudes quoted in Evidence, on the null population being near zero measured identically, and on the bright planted set recovering with median ratio near unity. The frozen mean stack does not pass its detection rule pooled (single-stamp outliers dominate it; see Measured), and no claim in this entry rests on the mean-stack amplitude alone. Confidence in individual per-detector mean amplitudes is deliberately limited where counts are small or single stamps dominate (bootstrap errors and median diagnostics are tabulated per detector). The frozen latent-level planted test is reported as run: if it fails its band, that limits single-stamp latent readings in 28 s images to the stated scatter, not the stacked template, whose bootstrap error is the operative sensitivity; if it passes, the same scatter numbers still bound single-stamp use. Elapsed-time behaviour beyond the 1.3-2.7 min lag-1 gaps sampled here is not measured.

## Left out

- Lag 2 and lag 3 templates (lag-1 map product only; decay diagnostics are those of the bracket entry).
- Same-pointing repeats and any pair with shift <=60 arcsec, excluded by design (separated-pointing samples only).
- Cross-filter pairs (none exist in program 1087, F146 only).
- Predecessor peak-pixel fluence (saturation flag and kron AB used); sub-pixel template structure below integer-centre rounding (disclosed blurring under 0.5 px); elapsed-time versus exposure-count separation (near-constant short gaps).
- The full stamp cube (about %d targets by 3 stamps) is not bundled; the scripts rebuild it from the public bucket by range reads. Per-group mean maps are tabulated via amplitudes; the figure shows pooled maps and the largest per-detector median maps.

## Open questions

- A fluence-normalised Kepler template (stamps normalised by predecessor peak-pixel fluence) would test whether the per-detector spread and the bright-slice difference tighten.
- Joint 28 s / 60 s / 297 s / 306.8 s template ladder (this entry plus the deep-fields maps) can test exposure-time dependence of the map shape, not only the aperture amplitude.
- Whether the bright-slice template wing differs in radial shape from AB15-17 can be tested with predecessor-aligned stamps of the same stars.

## Reproduce

The attached code bundle contains the dated frozen rules, the pair and target selection (read-only inputs from the prior bracket measurement), the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors, the median diagnostic, the planted recovery at the 1087 latent level, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range reads and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All tables are concatenated in the attached tables.txt.
"""%(ID,q("Roman WFI lag-1 persistence latent template maps, Kepler tile program 1087 (F146, 28 s)"),q(short),q(claim),len(Tg),ID,q("Per-detector lag-1 template amplitudes pooled over quads: normalised primary amplitude (top) and raw primary, bright and null A02 (bottom), with bootstrap errors."),ID,q("Pooled radial profiles: mean-stack primary (blue), bright (orange) and null (grey) signals and primary control stack (dashed), plus median-stack profiles (dotted triangles). The median primary template is concentrated inside about 3 px; mean profiles are outlier-affected at large radius."),ID,q("Lag-1 latent template maps (centre stack minus shifted-control stack) for program 1087 F146. Pooled primary mean stack (frozen headline estimator, saturated AB15-17; saturated here by single-stamp outliers, see Measured), pooled primary median stack (the usable map diagnostic, small central template at centre), null-population mean stack and bright saturated AB<15 mean stack, plus per-detector primary median maps for the largest measured detector groups. Common colour scale in nJy per pixel, set by the pooled median map."),q("%d targets (%d primary saturated AB15-17, %d bright AB<15, %d null AB19-21 capped), 96 successor detector-images"%(len(Tg),nprim,nbright,nnull)),q("A02 %.1f +/- %.1f nJy, normalised %.3g; A04 %.1f nJy; peak %.1f nJy/pixel"%(op.A02_raw_nJy,op.A02_raw_sigma,op.A02_norm_frac,op.A04_raw_nJy,op.peak_nJy_pix)),q("n=%d valid centre stamps; control-stack A02 %.1f nJy; detected=%s"%(nvalp,op.A02_ctrl_raw_nJy,bool(op.detected))),q("median-stack A02 %.1f nJy, A04 %.1f nJy; paired per-target median %.1f nJy"%(mp.median_stack_A02_raw,mp.median_stack_A04_raw,mp.paired_median_A02_raw)),q("Per-detector median-stack A02 %.1f to %.1f nJy"%(dpm.median_stack_A02_raw.min(),dpm.median_stack_A02_raw.max())),q("pooled mean A02 %.1f +/- %.1f nJy; median-stack %.1f nJy"%(ob.A02_raw_nJy,ob.A02_raw_sigma,mb.median_stack_A02_raw)),q("n=%d valid centre stamps; secondary slice, not pooled into primary"%nvalb),q("pooled mean A02 %.1f +/- %.1f nJy; median-stack %.1f nJy"%(on.A02_raw_nJy,on.A02_raw_sigma,mn.median_stack_A02_raw)),q("n=%d valid centre stamps"%nvaln),q("%d of 18 pooled detectors pass the frozen detection rule (%d measured)"%(ndet,nmeas)),q("frozen latent-level median ratio %.3f (%s), stack %.3f; bright median %.3f, stack %.3f"%(pf["med"],fpass,pf["stack"],pb["med"],pb["stack"])),q("n=%d latent-level (10/20/40 nJy) and n=%d bright; single-stamp scatter %.1f nJy at latent level"%(pf["n"],pb["n"],pf["scat"])),q("Pooled lag-1 latent template: A02 %.1f +/- %.1f nJy (mean) / %.1f nJy (median) for saturated AB15-17; null population %.1f +/- %.1f nJy"%(op.A02_raw_nJy,op.A02_raw_sigma,mp.median_stack_A02_raw,on.A02_raw_nJy,on.A02_raw_sigma)),ID,repro,
"roman-wfi-persistence-latent-template-maps-deep-fields","roman-wfi-persistence-kepler-tile-1087-measurement",
nprim,nvalp,nbright,nvalb,nnull,nvaln,
nvalp,op.A02_raw_nJy,op.A02_raw_sigma,op.A02_norm_frac,op.A04_raw_nJy,op.peak_nJy_pix,op.A02_ctrl_raw_nJy,("DETECTED" if bool(op.detected) else "NOT a detection under the frozen rule (a limit)"),op.A02_raw_sigma,op.A02_ctrl_raw_nJy,mp.median_stack_A02_raw,mp.paired_median_A02_raw,radstr("primary"),
ab15.A02_raw_nJy,ab15.A02_raw_sigma,int(ab15.n_centre_valid),ab16.A02_raw_nJy,ab16.A02_raw_sigma,int(ab16.n_centre_valid),
ob.A02_raw_nJy,ob.A02_raw_sigma,ob.A02_norm_frac,mb.median_stack_A02_raw,mb.paired_median_A02_raw,nvalb,
on.A02_raw_nJy,on.A02_raw_sigma,nvaln,mn.median_stack_A02_raw,mn.paired_median_A02_raw,
nmeas,ndet,detmin.A02_norm_frac,detmin.group,detmax.A02_norm_frac,detmax.group,dpm.median_stack_A02_raw.min(),dpm.median_stack_A02_raw.max(),
pf["med"],fpass,pf["stack"],pf["scat"],pf["n"],nvalp,pb["emin"],pb["emax"],pb["n"],pb["med"],pb["stack"],pb["scat"],
mp.median_stack_A02_raw,dpm.median_stack_A02_raw.min(),dpm.median_stack_A02_raw.max(),
len(Tg))
os.makedirs(D,exist_ok=True)
open(D+ID+".md","w").write(entry)
with open(W+"tables.txt","w") as f:
    for name,df in [("templates_table.csv (mean-stack amplitudes, all groups)",R),("median_table.csv (median-stack diagnostic)",Md),("radial_table.csv",RAD),("planted.csv",P)]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False)); f.write("\n")
print("entry written",ID,"claim chars",len(claim),"short chars",len(short))
