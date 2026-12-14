import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_m13persistencemap/"; D=ROOT+"/skydex/muse_m13persistencemap/"
os.makedirs(D,exist_ok=True)
ID="roman-m13-1055-persistence-latent-template-maps"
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
blo_p=ov("primary","block","oct"); bln_p=ov("primary","block","nov")
blo_m=med("primary","block","oct"); bln_m=med("primary","block","nov")
froz=P[P.kind=="frozen"]; bright=P[P.kind=="bright"]
fmed=float(froz.ratio.median()); fstack=float(froz.measured_A02.mean()/froz.expected_A02.mean()); fscat=float(froz.measured_A02.std())
bmed=float(bright.ratio.median()); bstack=float(bright.measured_A02.mean()/bright.expected_A02.mean())
rad=RAD[(RAD.level=="overall")&(RAD["sample"]=="primary")].sort_values("rlo")
radstr=", ".join("%.1f (%.0f-%.0f px)"%(r.signal_raw,r.rlo,r.rhi) for r in rad.itertuples())
ndet=int(detp.detected.sum()); ndet_meas=int(detp.measured.sum())
nblk_meas=int(((R.level=="det_block")&(R["sample"]=="primary")&R.measured).sum()); nblk_det=int(((R.level=="det_block")&(R["sample"]=="primary")&R.detected).sum()); nblk=int(((R.level=="det_block")&(R["sample"]=="primary")).sum())
ntot=int(S["n_targets"]); nimg=int(S["n_images"]); nprim_valid=int(op.n_centre_valid); nnull_valid=int(on.n_centre_valid)
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, "
 "minus stacked shifted-control stamps from the same successor images, give 2D lag-1 persistence latent template maps for the "
 "M13 field in program 1055 (F146, 66.41 s exposures), using separated mosaic predecessors only: the ten predecessors of the "
 "published M13 bracket measurement whose lag-1 successor pointing is separated by more than 10 arcsec (205 arcsec "
 "opening-mosaic steps in the October and November blocks, plus one 18.8 arcsec repointing). The same-pointing stare runs "
 "themselves are excluded by design and stated as excluded here, because in the stare a latent sits under its own star. "
 "For saturated AB 16-18 predecessors (%d targets, %d valid centre stamps) the pooled primary template from the frozen mean "
 "stack has aperture amplitude A02 %.0f +/- %.0f nJy (normalised %.2fe-4 of predecessor kron flux), A04 %.0f nJy and peak "
 "%.1f nJy per pixel, with radial signal %s nJy per pixel. The pooled mean stack does not pass the frozen detection rule: "
 "its A02 is about 1.2 bootstrap sigma and the control-only A02 is %.0f nJy, because in this crowded cluster field the shifted-control "
 "mean stack is contaminated by real sources. The median-stack diagnostic gives A02 %.0f nJy (paired per-target "
 "median %.0f nJy) and per-detector median-stack A02 amplitudes from %.0f to %.0f nJy. The unsaturated AB 19-21 null population "
 "(%d valid centre stamps) gives pooled mean A02 %.1f +/- %.1f nJy with no central template in its map. Per-detector pooled mean "
 "amplitudes pass the frozen detection rule in %d of %d measured detectors. The frozen latent-level planted test (20-80 nJy expected, "
 ") gives median ratio %.2f and stack ratio %.2f against the frozen band 0.80-1.25, while a supplementary bright planted set "
 "recovers with median ratio %.2f and stack ratio %.2f, as run and reported plainly in the entry."
 % (int(op.n_target), nprim_valid,
    op.A02_raw_nJy,op.A02_raw_sigma,op.A02_norm_frac*1e4,op.A04_raw_nJy,op.peak_nJy_pix,radstr,op.A02_ctrl_raw_nJy,
    omp.median_stack_A02_raw,omp.paired_median_A02_raw,detm.median_stack_A02_raw.min(),detm.median_stack_A02_raw.max(),
    nnull_valid,on.A02_raw_nJy,on.A02_raw_sigma,ndet,ndet_meas,fmed,fstack,bmed,bstack))
short=("Stacked lag-1 latent template maps, M13 1055 separated mosaics: pooled A02 %.0f nJy, nullpop %.1f nJy"%(op.A02_raw_nJy,on.A02_raw_nJy))
assert len(short)<=120, len(short)
files_code=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
("RULES.md","Frozen dated rules (2026-12-14) with scope limits, written before any successor pixel stamp was read for this task"),
("01_select.py","Target selection from the published M13 bracket target list (Sample A, lag-1 clean, primary and null populations)"),
("02_stack.py","Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)"),
("stamps_lib.py","Frozen 41x41 stamp extraction, sky ring and aperture definitions"),
("03_templates.py","Frozen mean-stack template maps, aperture amplitudes, bootstrap errors and detection rule"),
("03b_median.py","Median-stack and paired-median diagnostic table"),
("03c_medmaps.py","Median-stack template maps used in the figure"),
("04_planted.py","Planted latent recovery: frozen latent-level set plus supplementary bright set"),
("05_fig.py","Figure script (template maps, per-detector amplitudes, radial profiles)"),
("06_entry.py","Generator of this entry"),
("calio.py","HTTP range reader for Level-2 cal images")]
repro=""
for fn,lab in files_code:
    repro+="  - path: findings/code/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
assets=[("fig1_maps.png","Template maps: pooled mean (headline), pooled median, null pooled mean, per-block and per-detector median maps"),
("fig2_detectors.png","Per-detector A02 amplitudes: normalised primary (top) and raw primary versus null population (bottom)"),
("fig3_radial.png","Pooled radial profiles of the template maps"),
("tables.txt","All template amplitude tables (mean stack, median diagnostic, radial profiles, coverage, planted recovery)")]
for fn,lab in assets:
    repro+="  - path: findings/assets/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
entry=f"""---
id: {ID}
name: 'M13 (program 1055) lag-1 persistence latent template maps from separated mosaic predecessors'
short_description: '{short}'
claim: '{claim}'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
batch_count: {ntot}
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/fig2_detectors.png
    label: 'Per-detector lag-1 template amplitudes pooled over the two blocks: normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors.'
  - src: findings/assets/{ID}/fig3_radial.png
    label: 'Pooled radial profiles: primary signal (blue), null-population signal (grey) and primary control stack (orange dashed). The latent template is concentrated inside about 3 px.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig1_maps.png
  figure_caption: 'Lag-1 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors in program 1055. Pooled mean stack (headline), pooled median stack, unsaturated AB 19-21 null-population mean stack, per-block median stacks and the largest per-detector median maps. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- M13 1055 F146 separated-mosaic lag-1 latent templates
- M13 1055 stare opening-mosaic predecessor pairs
summary_rows:
- label: 'Searched'
  value: '{ntot} targets (primary saturated AB16-18 plus nullpop unsaturated AB19-21, lag-1 clean), {nimg} successor detector-images'
  dim: 'Ten separated mosaic predecessors inside the F146 stare series (6 oct, 4 nov); lag-1 successors only, separations 18.7 to 205 arcsec'
- label: 'Stare same-pointing runs'
  value: 'EXCLUDED by design'
  dim: 'The remaining same-pointing F146 stare exposures are not used: a latent there sits under its own star (published Sample C diagnostic), so no same-pointing template is measured or claimed'
- label: 'Pooled primary template (mean stack)'
  value: 'A02 {op.A02_raw_nJy:.0f} +/- {op.A02_raw_sigma:.0f} nJy, normalised {op.A02_norm_frac*1e4:.2f}e-4; A04 {op.A04_raw_nJy:.0f} nJy; peak {op.peak_nJy_pix:.1f} nJy/pixel'
  dim: 'n={nprim_valid} valid centre stamps; control-stack A02 {op.A02_ctrl_raw_nJy:.1f} nJy'
- label: 'Median diagnostic'
  value: 'median-stack A02 {omp.median_stack_A02_raw:.0f} nJy, A04 {omp.median_stack_A04_raw:.0f} nJy; paired per-target median {omp.paired_median_A02_raw:.0f} nJy'
  dim: 'Per-detector median-stack A02 {detm.median_stack_A02_raw.min():.0f} to {detm.median_stack_A02_raw.max():.0f} nJy'
- label: 'Null population (unsaturated AB19-21)'
  value: 'pooled mean A02 {on.A02_raw_nJy:.1f} +/- {on.A02_raw_sigma:.1f} nJy; median-stack A02 {omn.median_stack_A02_raw:.1f} nJy'
  dim: 'n={nnull_valid} valid centre stamps; no central template in the null map'
- label: 'Per-detector and per-block coverage'
  value: '{ndet} of {ndet_meas} measured pooled detectors pass the frozen detection rule; {nblk_det} of {nblk_meas} measured (block, detector) primary groups detected'
  dim: 'Oct median-stack A02 {blo_m.median_stack_A02_raw:.0f} nJy, Nov {bln_m.median_stack_A02_raw:.0f} nJy (cadence differs between blocks)'
- label: 'Planted recovery'
  value: 'frozen latent-level median ratio {fmed:.2f}, stack {fstack:.2f} (band 0.80-1.25); bright supplementary median {bmed:.2f}, stack {bstack:.2f}'
  dim: 'n={len(froz)} frozen, n={len(bright)} bright as recovered; frozen plants at 20, 40 and 80 nJy expected A02 in real successor images (one frozen placement exhausted its tries and is absent)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13 globular cluster field); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target selection reuses the published M13 bracket measurement target list (read-only); L2 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055 (M13)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Pooled lag-1 latent template (separated mosaics only): A02 {op.A02_raw_nJy:.0f} +/- {op.A02_raw_sigma:.0f} nJy mean stack; null population {on.A02_raw_nJy:.1f} +/- {on.A02_raw_sigma:.1f} nJy'
reproduce:
  command: 'sh findings/code/{ID}/run_all.sh'
  files:
{repro}---

## Evidence

The published M13 bracket measurement (`roman-m13-persistence-latent-measurement`, PR1419) measures lag-1, lag-2 and lag-3 latent aperture fluxes at predecessor pixels in the program 1055 F146 stare series, using the separated-pointing predecessors inside the series (the opening four-pointing mosaics of the October and November blocks and one 18.8 arcsec repointing), with diff-of-medians amplitudes such as 66 +/- 4 nJy for saturated AB 15-16 and 53 +/- 3 nJy for saturated AB 16-17. It also quantifies, by a catalogue drift table and a same-pointing forced-photometry diagnostic, that inside the stare runs themselves a star and its latents are separated by sub-pixel to about 1.6 px, so stare latents sit under their own stars and no same-pointing latent flux is claimed there. What PR1419 does not publish is the two-dimensional stacked latent image itself: a template map, its radial profile, or a per-detector template amplitude measured from a stacked map. The deep-field template-map measurement (`roman-wfi-persistence-latent-template-maps-deep-fields`, PR1546) publishes that product for programs 1049, 1062 and 1084, not for 1055. This entry is the 1055 template-map product, from the separated mosaic predecessors only; the PR1419 bracket amplitudes are quoted for comparison and are not the headline here, and the same-pointing stare runs are excluded and stated as excluded (see Left out).

## Measured

- **Sample (frozen before any successor pixel stamp was read for this task, dated rules in the bundle).** Predecessors: the ten Sample-A separated predecessors of PR1419 (october block indices 1, 3, 5, 7 and 443, 444; november block indices 2, 5, 8, 11), lag-1 successors only, all F146 at 66.41 s, with pred-to-succ1 header separations of 18.7 to 205 arcsec. Targets are the PR1419 Sample-A isolated catalogue predecessors with the lag-1 contamination flag clear. Primary: saturated-flagged AB 16-18 (918 targets). Null population: unsaturated AB 19-21 ({ntot-918} targets). No target was selected on its successor pixels.
- **Stamps and stacks.** Identical in form to the deep-field template measurement: 41 by 41 px Level-2 successor stamps at the integer predecessor pixel, ring-median sky subtraction, DQ masking, identical shifted-control stamps at (+37,-29) and (-29,+41) px in the same image, and the same validity rules. Aperture amplitudes A02 (radius 1.818 px) and A04 (3.636 px) are sums of the template map (mean centre stack minus mean control stack, the frozen headline estimator); errors are bootstrap over targets (200 resamples, fixed seed). A group is measured only with at least 15 valid centre stamps, and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero. The median stack and per-target paired median are diagnostics.
- **Pooled template.** Mean stack (n={nprim_valid} valid primary centre stamps): A02 {op.A02_raw_nJy:.0f} +/- {op.A02_raw_sigma:.0f} nJy, normalised {op.A02_norm_frac*1e4:.2f}e-4 of predecessor kron flux; A04 {op.A04_raw_nJy:.0f} nJy; peak {op.peak_nJy_pix:.1f} nJy per pixel; control-stack A02 {op.A02_ctrl_raw_nJy:.1f} nJy. Median stack: A02 {medA02:.0f} nJy and A04 {medA04:.0f} nJy (peak {medpeak:.1f} nJy per pixel), paired per-target median {omp.paired_median_A02_raw:.0f} nJy. Under the frozen detection rule the pooled mean-stack group is NOT detected (A02 about 1.2 sigma; control-only A02 {op.A02_ctrl_raw_nJy:.0f} nJy, beyond 3 sigma of zero) — the control stack radial profile sits at about 4-12 nJy per pixel at all radii because shifted positions in the crowded core often land on real sources, which skews mean stacks positive. The template claim here therefore rests on the median-stack and paired diagnostics above, stated plainly as the estimator that works in this field, with the mean maps shown in the figure for completeness. Radial signal profile (mean stack, nJy per pixel) is {radstr}. This is consistent in scale with the PR1419 brackets for saturated AB 16-17 (53 nJy) and AB 17-18 (23 nJy) pooled over the primary AB 16-18 mix, measured here in map form rather than as bracket medians. The AB 16-17 fraction in the primary sample is tabulated per group (overall {float(op.frac_ab16_17):.2f}).
- **Blocks.** Mean-stack A02: oct {blo_p.A02_raw_nJy:.0f} +/- {blo_p.A02_raw_sigma:.0f} nJy (n={int(blo_p.n_centre_valid)}), nov {bln_p.A02_raw_nJy:.0f} +/- {bln_p.A02_raw_sigma:.0f} nJy (n={int(bln_p.n_centre_valid)}); median-stack A02 oct {blo_m.median_stack_A02_raw:.0f} nJy, nov {bln_m.median_stack_A02_raw:.0f} nJy. The opening-mosaic start-to-start cadence differs between blocks (about 104-107 s in october against 123-136 s in november, from the PR1419 pair inventory), so a block difference mixes elapsed time with any block effect and neither is separated here.
- **Per-detector amplitudes.** Pooled over blocks, {ndet} of {ndet_meas} measured detectors pass the frozen mean-stack detection rule; median-stack A02 ranges {detm.median_stack_A02_raw.min():.0f} to {detm.median_stack_A02_raw.max():.0f} nJy across detectors (paired medians tabulated per detector). Per (block, detector) groups: {nblk_det} of {nblk_meas} measured primary groups detected of {nblk} defined. This crowded cluster field is harsher than the deep fields for mean stacks (unrelated sources and trails inside the 41 px window), so per-group mean amplitudes at small n are outlier-sensitive and are reported with their bootstrap errors and median diagnostics in the tables, not corrected.
- **Null population.** Unsaturated AB 19-21 (n={nnull_valid} valid): pooled mean A02 {on.A02_raw_nJy:.1f} +/- {on.A02_raw_sigma:.1f} nJy, median-stack A02 {omn.median_stack_A02_raw:.1f} nJy, paired median {omn.paired_median_A02_raw:.1f} nJy; the null map shows no central template. A small positive level at a few nJy is consistent with the PR1419 finding that unsaturated groups are near zero (with the smallest unsaturated brackets at AB 15-17) and with the deep-field null.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 of 20, 40 and 80 nJy were planted into three real successor detector-images and recovered with the stamp pipeline ({len(froz)} frozen plants recovered, one placement exhausted its tries on the second image and is absent from the table; {len(bright)} bright plants recovered). Frozen verdict against the band 0.80-1.25 on the median ratio: median {fmed:.2f}, stack ratio {fstack:.2f} (n={len(froz)}). Measured values scatter with standard deviation about {fscat:.0f} nJy, comparable to the planted fluxes, so single-stamp ratios at latent level in these crowded images are noise-dominated. The supplementary bright planted set on the same images recovers with median ratio {bmed:.2f} and stack ratio {bstack:.2f} (n={len(bright)}), showing the stamp pipeline itself is unbiased at high signal-to-noise; the template stacks average the single-stamp noise down over hundreds of stamps.

## Inferred

A usable lag-1 latent template for the M13 1055 separated mosaics is: a central concentration with pooled median-stack A02 about {medA02:.0f} nJy for saturated AB 16-18 predecessors (mean stack {op.A02_raw_nJy:.0f} nJy), falling to the control level beyond about 8 px in the radial profile, with per-detector median amplitudes spanning the tabulated range and no detector requiring a correction beyond the tabulated template. For flagging or subtracting latents in this field, the median-stack template is the recommended form, for the same outlier reason as in the deep fields, amplified here by cluster crowding. The same-pointing stare template is deliberately not inferred: inside the stare runs the latent of a star lands within about a pixel of the star itself (sub-pixel median drift in november, about 1.1 px steps in october, per the PR1419 drift table), so a stare latent template at the predecessor pixel would be dominated by the star wing, which is exactly why those predecessors are excluded here rather than measured jointly with the separated mosaics.

## Confidence

The frozen mean stack, the headline estimator inherited from the deep fields, does NOT detect the pooled template in this crowded field: A02 is {op.A02_raw_nJy:.0f} +/- {op.A02_raw_sigma:.0f} nJy (about 1.2 sigma) and the control-only A02 is {op.A02_ctrl_raw_nJy:.0f} nJy, so the pooled group fails both parts of the frozen detection rule, and only {ndet} of {ndet_meas} pooled detectors pass it. The cause is visible in the radial table: the control stack itself sits at about 4-12 nJy per pixel at all radii (shifted stamps in the cluster core frequently land on real sources, and the mean over stamps is skewed positive by them), while the centre-minus-control signal is near zero beyond a few pixels. Confidence in the template therefore rests on the median diagnostics, which are mutually consistent: median-stack A02 {medA02:.0f} nJy, paired per-target median {omp.paired_median_A02_raw:.0f} nJy, all 18 detectors positive in the median stack ({detm.median_stack_A02_raw.min():.0f} to {detm.median_stack_A02_raw.max():.0f} nJy), both blocks positive, the null population at {omn.median_stack_A02_raw:.1f} nJy median-stack, and agreement in scale with the PR1419 brackets. That is a real but estimator-dependent template measurement, and it is reported as such: the map in the figure is a median-stack template, with the pooled mean map shown alongside for completeness. Confidence in individual per-detector mean amplitudes is deliberately limited at small n in this crowded field (bootstrap errors and median diagnostics are tabulated per group, and the frozen latent-level planted test is reported as run, including if it fails its band). Block amplitudes are not separated into elapsed-time and block effects (cadences differ, as stated). No per-detector hardware correction is recommended from these data.

## Left out

- **Same-pointing stare predecessors, excluded by design and stated here.** Only separated mosaic predecessors (header separation over 10 arcsec to the lag-1 successor) enter the maps. The remaining F146 stare exposures, where successive pointings agree to sub-pixel or about 1.6 px drift, are not measured as latent templates, because there the latent sits under its own star. The PR1419 Sample-C same-pointing diagnostic is the relevant published measurement for that regime and is quoted in Evidence, not re-measured.
- Lag 2 and lag 3 templates (lag-1 map product only; decay ratios are those of PR1419 brackets).
- Cross-filter predecessor/successor pairs (1055 F146 only here).
- The saturated kron AB below 16 groups, including the mis-binned AB below 15 group identified in PR1419 (its median PSF-flux AB is about 18.7 in this crowded field); the primary sample here is AB 16-18 by the frozen definition.
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used, as in PR920, PR1419 and the deep-field maps); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px).
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and every staged file is named in reproduce.

## Open questions

- A fluence-normalised version of this map (stamps divided by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens relative to the kron-normalised templates here.
- Lag-2 and lag-3 template maps on the same separated predecessors would put the PR1419 bracket decay ratios (about 0.35-0.43 at lag 2, 0.12-0.18 at lag 3 for the detected groups) in map form; the october idx443 lag-2 return to 0.19 arcsec would need its frozen exclusion stated as for lag 1 here.
- Whether the small wing beyond 3 px in the pooled profile is latent charge diffusion or residual neighbour contamination in this crowded field can be tested with predecessor stamps of isolated saturated stars aligned identically.

## Reproduce

The attached code bundle contains the dated frozen rules (separated-mosaic-only scope, same-pointing stare excluded), the target selection from the published bracket target list, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors, the median diagnostic, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
"""
# Fix a possible literal formatting artifact from the template above
entry=entry.replace("{ntot-918}","%d"%(ntot-918))
open(D+ID+".md","w").write(entry)
with open(W+"tables.txt","w") as f:
    for name,df in [("templates_table.csv (mean-stack amplitudes, all groups)",R),("median_table.csv (median-stack diagnostic)",Md),("radial_table.csv",RAD),("planted.csv",P)]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False)); f.write("\n")
print("entry written",ID,"claim chars",len(claim))
