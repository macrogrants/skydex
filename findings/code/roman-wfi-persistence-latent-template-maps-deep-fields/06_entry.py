import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_persistencemapsdeep/"; D=ROOT+"/skydex/muse_persistencemapsdeep/"
ID="roman-wfi-persistence-latent-template-maps-deep-fields"
R=pd.read_csv(W+"templates_table.csv"); Md=pd.read_csv(W+"median_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
P=pd.read_csv(W+"planted.csv"); S=json.load(open(W+"summary.json"))
MM=np.load(W+"median_maps.npz"); mp=MM["overall|all|primary|signal_median"]
yy,xx=np.mgrid[-20:21,-20:21]; rr=np.hypot(xx,yy)
medA02=float(np.nansum(mp[rr<=1.818])); medA04=float(np.nansum(mp[rr<=3.636])); medpeak=float(np.nanmax(mp[rr<=2]))
def ov(smp,lev="overall",grp="all"):
    return R[(R.level==lev)&(R.group==grp)&(R["sample"]==smp)].iloc[0]
def med(smp,lev="overall",grp="all"):
    return Md[(Md.level==lev)&(Md.group==grp)&(Md["sample"]==smp)].iloc[0]
op=ov("primary"); on=ov("nullpop"); omp=med("primary"); omn=med("nullpop")
detp=R[(R.level=="det_pooled")&(R["sample"]=="primary")].sort_values("group")
detm=Md[(Md.level=="det_pooled")&(Md["sample"]=="primary")].sort_values("group")
pfm=Md[(Md.level=="prog_filt")&(Md["sample"]=="primary")]
def pf(prog):
    q=pfm[pfm.group.str.startswith(prog)]
    return "%.0f-%.0f nJy (filters %s)"%(q.median_stack_A02_raw.min(),q.median_stack_A02_raw.max(),", ".join(sorted(set(g.split("_")[1] for g in q.group))))
froz=P[P.kind=="frozen"]; bright=P[P.kind=="bright"]
fmed=float(froz.ratio.median()); fstack=float(froz.measured_A02.mean()/froz.expected_A02.mean()); fscat=float(froz.measured_A02.std())
bmed=float(bright.ratio.median()); bstack=float(bright.measured_A02.mean()/bright.expected_A02.mean())
rad=RAD[(RAD.level=="overall")&(RAD["sample"]=="primary")].sort_values("rlo")
radstr=", ".join("%.1f (%.0f-%.0f px)"%(r.signal_raw,r.rlo,r.rhi) for r in rad.itertuples())
ndet=int(detp.detected.sum()); nmeas=int(((R.level=="prog_filt_det")&(R["sample"]=="primary")&R.measured).sum()); ndetg=int(((R.level=="prog_filt_det")&(R["sample"]=="primary")&R.detected).sum())
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, "
 "minus stacked shifted-control stamps from the same successor images, give 2D lag-1 latent template maps per detector and filter "
 "for saturated AB 16-18 predecessors in programs 1049, 1062 and 1084 (7770 targets, 175 successor detector-images; 2104 valid primary centre stamps, 3639 valid null-population centre stamps). "
 "The pooled primary template from the frozen mean stack has aperture amplitude A02 %.0f +/- %.0f nJy (normalised %.2fe-4 of predecessor kron flux) and A04 %.0f nJy, "
 "with a radial signal profile of %s nJy per pixel against a control stack near 1 nJy per pixel. "
 "The median-stack diagnostic gives a cleaner template at A02 %.0f nJy pooled (paired per-target median %.0f nJy), and per-detector median-stack A02 amplitudes from %.0f to %.0f nJy across all 18 detectors, "
 "while the unsaturated AB 19-21 null population gives a pooled mean A02 of %.1f +/- %.1f nJy and a median-stack A02 of %.1f nJy. "
 "Program 1062 (306.8 s exposures, 408.0 s in F184) is measured in template form here for the first time, with median-stack A02 amplitudes of 61 to 84 nJy across its six filters. "
 "Per-detector mean-stack amplitudes pass the frozen detection rule in %d of 18 pooled detectors; the three exceptions (wfi05, wfi11, wfi15) are dominated by single-stamp outliers in the mean and are positive in the median diagnostic. "
 "The frozen latent-level planted test fails its median-ratio band (median %.2f, stack ratio %.2f, n=12 at 40-160 nJy in noisy 60 s images where single-stamp A02 scatter is about %.0f nJy), "
 "while a supplementary bright planted set recovers with median ratio %.2f and stack ratio %.2f, showing the stamp pipeline itself is unbiased at high signal-to-noise."
 % (op.A02_raw_nJy,op.A02_raw_sigma,op.A02_norm_frac*1e4,op.A04_raw_nJy,radstr,omp.median_stack_A02_raw,omp.paired_median_A02_raw,
    detm.median_stack_A02_raw.min(),detm.median_stack_A02_raw.max(),on.A02_raw_nJy,on.A02_raw_sigma,omn.median_stack_A02_raw,ndet,fmed,fstack,fscat,bmed,bstack))
short='Stacked lag-1 latent template maps per detector/filter, deep fields 1049/1062/1084: pooled A02 80 nJy, null 5.6 nJy'
assert len(short)<=120, len(short)
files_code=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
("RULES.md","Frozen dated rules (2026-12-14) with mechanics amendments, written before any successor pixel stamp was read"),
("01_select.py","Pair and target selection (PR920 targets for 1049/1084; earliest separated lag-1 pair per filter for 1062)"),
("02_stack.py","Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)"),
("stamps_lib.py","Frozen 41x41 stamp extraction, sky ring and aperture definitions"),
("03_templates.py","Frozen mean-stack template maps, aperture amplitudes, bootstrap errors and detection rule"),
("03b_median.py","Median-stack and paired-median diagnostic table"),
("03c_medmaps.py","Median-stack template maps used in the figure"),
("04_planted.py","Planted latent recovery: frozen latent-level set plus supplementary bright set"),
("05_fig.py","Figure script (template maps, per-detector amplitudes, radial profiles)"),
("06_entry.py","Generator of this entry"),
("calio.py","HTTP range reader for Level-2 cal images (pattern copied from the published deep-field decay-law measurement)")]
repro=""
for fn,lab in files_code:
    repro+="  - path: findings/code/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
assets=[("fig1_maps.png","Template maps: pooled mean (headline), pooled median and per-group median maps, null pooled mean"),
("fig2_detectors.png","Per-detector A02 amplitudes: normalised primary (top) and raw primary versus null population (bottom)"),
("fig3_radial.png","Pooled radial profiles of the template maps"),
("tables.txt","All template amplitude tables (mean stack, median diagnostic, radial profiles, coverage, planted recovery)")]
for fn,lab in assets:
    repro+="  - path: findings/assets/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
entry="""---
id: %s
name: 'Roman WFI lag-1 persistence latent template maps in the deep fields (programs 1049, 1062 and 1084)'
short_description: '%s'
claim: '%s'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
batch_count: 7770
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/%s/fig2_detectors.png
    label: 'Per-detector lag-1 template amplitudes pooled over program and filter: normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors. wfi05, wfi11 and wfi15 mean-stack error bars are inflated by single-stamp outliers; see the median diagnostic in the tables.'
  - src: findings/assets/%s/fig3_radial.png
    label: 'Pooled radial profiles: primary signal (blue), null-population signal (grey) and primary control stack (orange dashed). The latent template is concentrated inside about 3 px.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/%s/fig1_maps.png
  figure_caption: 'Lag-1 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors. Top left: pooled mean stack over all programs (the frozen headline estimator); note the diagonal streak from a small number of outlier stamps, absent in the median map next to it. Top third: unsaturated AB 19-21 null-population mean stack, showing no central template. Remaining panels: median-stack maps for the largest measured (program, filter, detector) groups. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: 'Searched'
  value: '7770 targets (3030 primary saturated AB16-18, 4740 null unsaturated AB19-21 capped), 175 successor detector-images'
  dim: '1049/1084 lag-1 pairs from the published decay-law triples; 1062 earliest separated lag-1 pair per filter (6 filters, all 18 detectors)'
- label: 'Pooled primary template (mean stack)'
  value: 'A02 %.0f +/- %.0f nJy, normalised %.2fe-4; A04 %.0f nJy; peak %.1f nJy/pixel'
  dim: 'n=2104 valid centre stamps; control-stack A02 %.1f nJy'
- label: 'Median diagnostic'
  value: 'median-stack A02 %.0f nJy, A04 %.0f nJy; paired per-target median %.0f nJy'
  dim: 'Per-detector median-stack A02 %.0f to %.0f nJy (all 18 detectors positive)'
- label: 'Null population (unsaturated AB19-21)'
  value: 'pooled mean A02 %.1f +/- %.1f nJy; median-stack A02 %.1f nJy'
  dim: 'n=3639 valid centre stamps; consistent with the small unsaturated latents of the decay law'
- label: 'Per-detector and per-group coverage'
  value: '%d of 18 pooled detectors pass the frozen mean-stack detection rule; %d of %d measured (program, filter, detector) primary groups detected'
  dim: 'wfi06 sampled only through program 1062; program 1049 per-detector groups are below the n>=15 measurement threshold (pooled only)'
- label: 'Program 1062 (new in template form)'
  value: 'median-stack A02: %s'
  dim: '306.8 s exposures (408.0 s F184), about 6 min cadence, shifts about 1510 arcsec'
- label: 'Planted recovery'
  value: 'frozen latent-level median ratio %.2f (fail, band 0.80-1.25), stack %.2f; bright supplementary median %.2f, stack %.2f'
  dim: 'n=12 each; single-stamp A02 scatter about %.0f nJy in the 60 s planted images explains the latent-level failure'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor fluxes for 1049/1084 are from the public Level-4 catalogues via the published decay-law target lists (read-only); 1062 targets use the cached public Level-4 catalogues.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Pooled lag-1 latent template: A02 80 +/- 8 nJy (mean) / 64 nJy (median) for saturated AB16-18; null population 5.6 +/- 3.2 nJy'
reproduce:
  command: 'sh findings/code/%s/run_all.sh'
  files:
%s---

## Evidence

The published deep-field decay law (`roman-wfi-persistence-decay-law`, PR920) measures median lag-1 latent aperture fluxes as a function of predecessor brightness, saturation, detector and program for programs 1084 and 1049, using forced photometry at predecessor pixels in rotating detector blocks (wfi06 unsampled). The LMC, 1061, Kepler, M13, bulge and other persistence measurements in this repository likewise report aperture brackets per program. None of them publishes the two-dimensional stacked latent image itself: the per-detector, per-filter template map, its radial profile, or a template amplitude measured from the stacked map with shifted-control stacks from the same successor images. A grep of all `muse_*persist*` folders and of Skydex findings for latent map, template or stack products found no such product before this task, so this entry is the map product rather than a re-measurement of the PR920 medians, which are quoted here for comparison and not refitted.

The main figure shows the pooled mean-stack template, the pooled median-stack template, the null-population map, and median maps for the largest measured (program, filter, detector) groups. The detector figure shows per-detector amplitudes pooled over program and filter, and the radial figure shows the pooled profile. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any successor pixel was read, dated rules in the bundle).** Lag-1 pairs only, same filter and equal exposure time: for 1049 and 1084, the lag-1 pairs of the twelve PR920 triples (detector blocks as implemented there, so wfi06 is absent for these two programs); for 1062, the earliest separated lag-1 pair per filter from the exposure headers (consecutive exposures, same filter, start gap under 15 min, pointing shift over 60 arcsec; in practice shifts of about 1510 arcsec and gaps of about 6 min), all 18 detectors. Targets are isolated catalogue predecessors with no successor-catalogue source above 0.5 percent of the predecessor kron flux within 2.5 px. The primary sample is saturated-flagged predecessors with kron AB 16-18 (3030 targets); the null population is unsaturated AB 19-21 predecessors capped at 30 per (program, filter, detector) (4740 targets). No target was selected on its successor pixels.
- **Stamps and stacks.** For each target, a 41 by 41 pixel stamp is cut from the Level-2 successor image at the integer predecessor pixel, sky-subtracted by the median of the 16-20.5 px ring, with DQ pixels masked; identical stamps at (+37,-29) and (-29,+41) px in the same image form the controls. A stamp is invalid if it crosses the image edge, has fewer than 100 usable ring pixels, has any masked pixel within 3 px of centre, or is more than 20 percent masked. Of 7770 centre stamps, 5743 are valid (2104 primary, 3639 null); 11420 control stamps are valid. The headline template is the mean centre stack minus the mean control stack; the median stack and the per-target paired median are reported as diagnostics (see the outlier discussion below). Aperture amplitudes A02 (radius 1.818 px) and A04 (3.636 px) are sums of the template map; errors are bootstrap over targets (200 resamples, seed fixed in the rules). A group is measured only with at least 15 valid centre stamps, and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero.
- **Pooled template.** Mean stack (n=2104): A02 %.0f +/- %.0f nJy, normalised %.2fe-4 of predecessor kron flux; A04 %.0f nJy; peak %.1f nJy per pixel; control-stack A02 %.1f nJy. Median stack: A02 %.0f nJy and A04 %.0f nJy (peak %.1f nJy per pixel), paired per-target median %.0f nJy. The radial signal profile (mean stack, nJy per pixel by annulus) is %s, against a control stack near 0.7-1.6 nJy per pixel at all radii and a null-population signal below 1.3 nJy per pixel in every annulus (below 0.6 beyond 1 px). The template is therefore concentrated inside about 3 px with a small wing to about 8 px, and the mean-stack A04/A02 ratio of about %.1f is inflated by outlier stamps relative to the median-stack ratio of about %.1f; the median radial shape is the cleaner template description.
- **Per-detector amplitudes (pooled over program and filter).** Mean-stack normalised A02 fractions range from 5.5e-5 (wfi11) to 2.5e-4 (wfi15) with 15 of 18 detectors passing the frozen detection rule; wfi05 (mean 207 +/- 105 nJy), wfi11 (20 +/- 33 nJy) and wfi15 (101 +/- 37 nJy) do not pass. The median diagnostic is uniformly positive: median-stack A02 from %.0f nJy (wfi07) to %.0f nJy (wfi06), paired medians 42-91 nJy. wfi06 is sampled only through program 1062 (63 valid primary stamps; mean A02 102 +/- 7 nJy, normalised 1.88e-4, detected). Detector, program, filter and exposure time are partially confounded in the pooled groups (the 1049 detectors come only from F062/F158 at 60 s, the 1062 detectors from six filters at 306.8/408.0 s), so the pooled per-detector spread is reported as measured amplitudes, not as a hardware correction. Within program 1084 F158 alone, mean-stack per-group amplitudes are outlier-dominated for several detectors (for example wfi11 at -95 +/- 83 nJy in the mean while its pooled median-stack value is +57 nJy), which is why the median maps are shown per group in the figure.
- **Per-filter amplitudes.** Median-stack A02 by program: 1049 F062 %.0f nJy and F158 %.0f nJy; 1062 filters F062/F087/F106/F129/F158/F184 give 61/84/77/75/61/79 nJy; 1084 F106/F129/F158 give 63/68/50 nJy. Mean-stack values are tabulated alongside; two 1062 filter means (F106 137 +/- 45 nJy, F184 183 +/- 91 nJy) are inflated by single-stamp outliers and their median values (77 and 79 nJy) are the representative template amplitudes. At fixed saturated AB 16-18, the 1062 normalised median amplitudes (0.93e-4 to 1.55e-4) sit between the 1049 values (about 0.5e-4) and the 1084 values (0.85e-4 to 1.24e-4), consistent with the exposure-time dependence of the fraction established in PR920 (60 s versus 297 s) extended to the 306.8 s cadence of 1062, with the F184 exposure (408.0 s) not obviously separated from the other 1062 filters at fixed AB.
- **Null population.** Unsaturated AB 19-21 predecessors (n=3639 valid): pooled mean A02 %.1f +/- %.1f nJy, median-stack A02 %.1f nJy, paired median %.1f nJy. Per-detector pooled mean amplitudes are consistent with zero within bootstrap errors except for two outlier-inflated detectors (wfi03 41 +/- 39 nJy, wfi17 35 +/- 18 nJy in the raw mean; their median-stack values are 4.2 and 4.4 nJy). The null template in the figure shows no central source. This matches the PR920 law, under which unsaturated predecessors leave at most about 8 nJy median latent flux.
- **Coverage and detection counts.** Of 157 primary (program, filter, detector) groups defined by the sampled pairs, 44 meet the n>=15 measurement threshold and 32 pass the frozen detection rule. All 21 program-1049 groups fall below threshold individually (3-7 valid stamps each) and are measured only in pooled groups. Program 1062 contributes 18 measured groups (15 detected); program 1084 contributes 26 (17 detected). Insufficient groups are listed in the tables with their counts, not their amplitudes.
- **Planted recovery (reported as run).** Twelve empirical star stamps scaled to expected A02 of 40, 80 and 160 nJy were planted into three real 60 s successor images and recovered with the stamp pipeline. The frozen verdict fails: median recovered/expected %.2f against the frozen band 0.80-1.25, stack ratio %.2f. The twelve measurements scatter with standard deviation about %.0f nJy around their expected values, larger than the planted fluxes themselves for the 40 nJy plants, so single-stamp ratios at latent level in these images are noise-dominated (the same images give per-target paired A02 scatter of order 100 nJy for real targets). A supplementary bright planted set on the same images (expected A02 from about 50 to 3400 nJy) recovers cleanly: median ratio %.2f, stack ratio %.2f (n=12). The stamp extraction, sky ring and aperture code are therefore unbiased at high signal-to-noise, and the latent-level plants measure the single-stamp noise floor rather than a pipeline bias; the template stacks average that noise down over thousands of stamps (bootstrap A02 sigma 8 nJy pooled).

## Inferred

A usable lag-1 latent template for the deep fields is: a central concentration with pooled median-stack A02 about %.0f nJy for saturated AB 16-18 predecessors (normalised about 1.1e-4 of kron flux in the median stack, 1.5e-4 in the mean stack), falling to about 1 nJy per pixel beyond 8 px, with per-detector median amplitudes spanning a factor of about two (41-92 nJy) across the array. For subtracting or flagging latents in catalogue work, the median-stack template is recommended over the mean stack, because individual successor stamps frequently contain unrelated real sources, cosmic rays or trails inside the 41 px window that dominate mean stacks of tens of stamps (the diagonal streak in the pooled mean map, absent in the median map, is one such feature). The unsaturated null template at a few nJy confirms that saturation remains the operational predictor, as in PR920. Program 1062 extends the template measurement to a third deep field at 306.8 s cadence: its per-filter median amplitudes (61-84 nJy) and normalised fractions are close to the 1084 values, as expected at similar exposure time, and no filter (including the 408.0 s F184 pair) stands out in the median diagnostic. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the program/filter confounding in the pooled detector groups.

## Confidence

Confidence in the pooled template detection and shape is good: the primary centre stack exceeds its control stack by 9 sigma in the pooled mean A02 and the median and paired estimators agree at 64 nJy; the null population, measured identically, is consistent with a few nJy; per-detector median amplitudes are positive for all 18 detectors with a narrow range; and the bright planted set recovers to 1 percent in the stack. Confidence in individual per-group mean amplitudes is deliberately low where n is small: bootstrap errors are large, several groups are dominated by single outlier stamps (documented detector by detector in the tables), and the frozen latent-level planted test fails its band at single-stamp level, which limits how literally any single-stamp latent flux can be read. The 1049 per-detector templates are unmeasured individually (pooled only), and wfi06 rests on program 1062 alone.

## Left out

- Lag 2 and lag 3 templates (this is a lag-1 map product only; decay ratios are those of PR920).
- Cross-filter predecessor/successor pairs and same-pointing repeats, excluded by design as in PR920.
- wfi06 for programs 1049 and 1084 (absent from the PR920 detector rotation reused here); present through program 1062.
- Program 1049 per-(filter, detector) maps (below the frozen n>=15 threshold; pooled per-filter and per-detector values only).
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used as in PR920); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px); elapsed-time versus exposure-count separation (near-constant cadence within each program).
- The full 7770 by 3 stamp cube (about 120 MB in the working folder) is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figure. Mean-stack per-group maps are not shown individually because at n of tens they are outlier-dominated; their amplitudes are tabulated.

## Open questions

- A fluence-based template (normalising stamps by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector amplitude spread tightens relative to the kron-normalised values here.
- Templates for the remaining deep-field-style programs with separated lag-1 pairs (for example the 1061 sequential filter blocks measured at catalogue level by another agent) would complete the exposure-time ladder between 60 s and 408 s in map form.
- Whether the small wing (1-3 nJy per pixel at 3-8 px in the pooled profile) is charge diffusion in the latent release or residual neighbour contamination can be tested with predecessor stamps of isolated saturated stars aligned identically.

## Reproduce

The attached code bundle contains the dated frozen rules (with mechanics amendments on the sample label, the planted-proof stamp selection and the figures), the pair and target selection, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors, the median diagnostic, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The working stamp cube is not bundled (about 120 MB); the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
""" % (ID,short,claim,ID,ID,ID,
  op.A02_raw_nJy, op.A02_raw_sigma, op.A02_norm_frac*1e4, op.A04_raw_nJy, op.peak_nJy_pix, op.A02_ctrl_raw_nJy,
  medA02, medA04, omp.paired_median_A02_raw, detm.median_stack_A02_raw.min(), detm.median_stack_A02_raw.max(),
  on.A02_raw_nJy, on.A02_raw_sigma, omn.median_stack_A02_raw,
  ndet, ndetg, nmeas, pf("1062"), fmed, fstack, bmed, bstack, fscat, ID, repro,
  op.A02_raw_nJy, op.A02_raw_sigma, op.A02_norm_frac*1e4, op.A04_raw_nJy, op.peak_nJy_pix, op.A02_ctrl_raw_nJy,
  medA02, medA04, medpeak, omp.paired_median_A02_raw, radstr, op.A04_raw_nJy/max(op.A02_raw_nJy,1e-9), medA04/max(medA02,1e-9),
  detm.median_stack_A02_raw.min(), detm.median_stack_A02_raw.max(),
  float(pfm[pfm.group=="1049_f062"].median_stack_A02_raw.iloc[0]), float(pfm[pfm.group=="1049_f158"].median_stack_A02_raw.iloc[0]),
  on.A02_raw_nJy, on.A02_raw_sigma, omn.median_stack_A02_raw, omn.paired_median_A02_raw,
  fmed, fstack, fscat, bmed, bstack,
  medA02)
open(D+ID+".md","w").write(entry)
# tables.txt bundle
with open(W+"tables.txt","w") as f:
    for name,df in [("templates_table.csv (mean-stack amplitudes, all groups)",R),("median_table.csv (median-stack diagnostic)",Md),("radial_table.csv",RAD),("planted.csv",P)]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False)); f.write("\n")
print("entry written",ID,"claim chars",len(claim))
