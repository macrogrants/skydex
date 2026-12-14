import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lmcpersistencemap/"; D=ROOT+"/skydex/muse_lmcpersistencemap/"
ID="roman-lmc-persistence-latent-template-maps"
os.makedirs(D,exist_ok=True)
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
pfm=Md[(Md.level=="prog_filt")&(Md["sample"]=="primary")].sort_values("group")
def pfstr():
    return ", ".join("%s %.0f nJy"%(g.split("_")[1].upper(),r.median_stack_A02_raw) for g,r in zip(pfm.group,pfm.itertuples()))
def prog_row(grp,smp="primary"):
    q=R[(R.level=="program")&(R.group==grp)&(R["sample"]==smp)]
    return q.iloc[0] if len(q) else None
def prog_med(grp,smp="primary"):
    q=Md[(Md.level=="program")&(Md.group==grp)&(Md["sample"]==smp)]
    return q.iloc[0] if len(q) else None
j=prog_row("1018jump"); jl=prog_med("1018jump"); lo=prog_row("1018long"); lol=prog_med("1018long")
froz=P[P.kind=="frozen"]; bright=P[P.kind=="bright"]
fmed=float(froz.ratio.median()) if len(froz) else float("nan"); fstack=float(froz.measured_A02.mean()/froz.expected_A02.mean()) if len(froz) else float("nan"); fscat=float(froz.measured_A02.std()) if len(froz) else float("nan")
bmed=float(bright.ratio.median()) if len(bright) else float("nan"); bstack=float(bright.measured_A02.mean()/bright.expected_A02.mean()) if len(bright) else float("nan")
rad=RAD[(RAD.level=="overall")&(RAD["sample"]=="primary")].sort_values("rlo")
radstr=", ".join("%.1f (%.0f-%.0f px)"%(r.signal_raw,r.rlo,r.rhi) for r in rad.itertuples())
ndet=int(detp.detected.sum())
sel=R[(R.level=="prog_filt_det")&(R["sample"]=="primary")&(R.group.str.startswith("1006"))]
nmeas=int(sel.measured.sum()); ndetg=int(sel.detected.sum()); ngrp=int(len(sel))
nprim=int(op.n_target); nnull=int(on.n_target)
ntot=nprim+nnull
valp=int(op.n_centre_valid); valn=int(on.n_centre_valid)
def fmtrow(q):
    if q is None: return "unmeasured (below the n>=15 threshold)"
    return "A02 %.0f +/- %.0f nJy (n=%d valid, detected=%s)"%(q.A02_raw_nJy,q.A02_raw_sigma,int(q.n_centre_valid),bool(q.detected))
def fmtmed(q):
    if q is None: return "unmeasured"
    return "median-stack A02 %.0f nJy, paired median %.0f nJy"%(q.median_stack_A02_raw,q.paired_median_A02_raw)
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, "
 "minus stacked shifted-control stamps from the same successor images, give 2D lag-1 latent template maps per detector and filter "
 "for saturated AB 16-18 predecessors in Roman programs 1006 and 1018 (the LMC fields; %d targets). "
 "A header audit first: program 1006 has 728 same-filter equal-exposure-time separated lag-1 pairs (shifts over 60 arcsec, gaps under 15 min), while program 1018 has none - its three epochs are different pointings and rolls, within-epoch consecutive shifts are about 0.3 arcsec (same pointing, latent inseparable from the star at lag 1, excluded), and its only separated transitions are the 10.7 min tile jump (exposure times 66.4 to 19.0 s) and a 12.0-day epoch change. "
 "The frozen headline therefore uses the earliest two separated lag-1 pairs per filter in program 1006 (16 pairs, 8 filters, all 18 detectors; 66.4 s exposures, 60.1 s in F146), with the 1018 tile jump and the 12-day successor reported as separate groups and never pooled in. "
 "The pooled 1006 primary template (mean stack) has A02 %.0f +/- %.0f nJy (normalised %.2fe-4 of predecessor kron flux) and A04 %.0f nJy, with radial profile %s nJy per pixel; the median-stack diagnostic gives A02 %.0f nJy (paired per-target median %.0f nJy), and the unsaturated AB 19-21 null population gives mean A02 %.1f +/- %.1f nJy and median-stack A02 %.1f nJy. "
 "Program 1018 tile-jump group: mean %s; median diagnostic: %s. The 12-day control group: mean %s; median: %s. "
 "Per-detector mean-stack amplitudes pass the frozen detection rule in %d of 18 pooled 1006 detectors. "
 "The frozen latent-level planted test gives median ratio %.2f and stack ratio %.2f (n=12 at 40-160 nJy; single-stamp scatter about %.0f nJy), while a supplementary bright planted set recovers with median ratio %.2f and stack ratio %.2f."
 % (ntot,op.A02_raw_nJy,op.A02_raw_sigma,op.A02_norm_frac*1e4,op.A04_raw_nJy,radstr,omp.median_stack_A02_raw,omp.paired_median_A02_raw,on.A02_raw_nJy,on.A02_raw_sigma,omn.median_stack_A02_raw,
    fmtrow(j),fmtmed(jl),fmtrow(lo),fmtmed(lol),ndet,fmed,fstack,fscat,bmed,bstack))
short='Stacked lag-1 latent template maps per detector/filter, LMC 1006/1018: pooled A02 %.0f nJy, null %.1f nJy'%(op.A02_raw_nJy,on.A02_raw_nJy)
assert len(short)<=120, len(short)
files_code=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
("RULES.md","Frozen dated rules (2026-12-14) with any mechanics amendments, written before any successor pixel stamp was read; includes the separated-repeats audit outcome"),
("00_audit.py","Header-only separated-repeats audit for programs 1006/1018 and frozen pair selection"),
("01_select.py","Target selection (earliest two separated lag-1 pairs per 1006 filter; frozen 1018 tile-jump and 12-day groups)"),
("02_stack.py","Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)"),
("stamps_lib.py","Frozen 41x41 stamp extraction, sky ring and aperture definitions (same as the deep-fields template-map measurement)"),
("03_templates.py","Frozen mean-stack template maps, aperture amplitudes, bootstrap errors and detection rule"),
("03b_median.py","Median-stack and paired-median diagnostic table"),
("03c_medmaps.py","Median-stack template maps used in the figure"),
("04_planted.py","Planted latent recovery: frozen latent-level set plus supplementary bright set"),
("05_fig.py","Figure script (template maps, per-detector amplitudes, radial profiles)"),
("06_entry.py","Generator of this entry"),
("calio.py","HTTP range reader for Level-2 cal images (pattern copied from the published deep-fields template-map measurement)"),
("catread.py","HTTP range reader for Level-4 catalogue columns (pattern copied from the published LMC persistence measurement)")]
repro=""
for fn,lab in files_code:
    repro+="  - path: findings/code/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
assets=[("fig1_maps.png","Template maps: 1006 pooled mean (headline), 1006 pooled median, null pooled mean, largest measured 1006 group median maps, and the 1018 tile-jump median map"),
("fig2_detectors.png","Per-detector A02 amplitudes for program 1006: normalised primary (top) and raw primary versus null population (bottom), with bootstrap errors"),
("fig3_radial.png","Pooled radial profiles: 1006 primary signal, 1006 null signal, primary control stack, and the two separate 1018 primary groups"),
("tables.txt","All template amplitude tables (mean stack, median diagnostic, radial profiles, coverage, planted recovery), plus the separated-repeats audit summary and selected pairs")]
for fn,lab in assets:
    repro+="  - path: findings/assets/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
entry="""---
id: %s
name: 'Roman WFI lag-1 persistence latent template maps in the LMC fields (programs 1006 and 1018)'
short_description: '%s'
claim: '%s'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps-lmc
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
    label: 'Per-detector lag-1 template amplitudes for program 1006 pooled over filter: normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors. See the median diagnostic in the tables for outlier-dominated detectors.'
  - src: findings/assets/%s/fig3_radial.png
    label: 'Pooled radial profiles: program 1006 primary signal (blue), null-population signal (grey) and primary control stack (orange dashed), plus the separate 1018 tile-jump (10.7 min, unequal exposure times) and 12-day control groups (dotted).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/%s/fig1_maps.png
  figure_caption: 'Lag-1 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors in the LMC fields. Panels: program 1006 pooled mean stack (the frozen headline estimator), program 1006 pooled median stack (diagnostic), program 1006 unsaturated AB 19-21 null-population mean stack, median maps for the largest measured (filter, detector) groups in program 1006, and the program 1018 tile-jump median map (separate group; predecessor 66.4 s, successor 19.0 s). Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI LMC program 1006 latent template maps
- Roman WFI LMC program 1018 latent template maps
summary_rows:
- label: 'Searched'
  value: '%d targets (%d primary saturated AB16-18, %d null unsaturated AB19-21 capped), program 1006 plus two separate program 1018 groups'
  dim: '1006 earliest two separated lag-1 pairs per filter (16 pairs, 8 filters, all 18 detectors); 1018 tile jump (10.7 min) and 12-day successor as separate groups'
- label: 'Pooled primary template, program 1006 (mean stack)'
  value: 'A02 %.0f +/- %.0f nJy, normalised %.2fe-4; A04 %.0f nJy; peak %.1f nJy/pixel'
  dim: 'n=%d valid centre stamps; control-stack A02 %.1f nJy'
- label: 'Median diagnostic, program 1006'
  value: 'median-stack A02 %.0f nJy, A04 %.0f nJy; paired per-target median %.0f nJy'
  dim: 'Per-detector median-stack A02 %.0f to %.0f nJy'
- label: 'Null population (unsaturated AB19-21, program 1006)'
  value: 'pooled mean A02 %.1f +/- %.1f nJy; median-stack A02 %.1f nJy'
  dim: 'n=%d valid centre stamps'
- label: 'Program 1018 groups (separate, never pooled)'
  value: 'tile jump: %s; 12-day control: %s'
  dim: '1018 has no equal-exposure-time separated lag-1 pair; within-epoch repeats are same-pointing (median shift 0.3 arcsec) and excluded'
- label: 'Per-detector and per-group coverage (program 1006)'
  value: '%d of 18 pooled detectors pass the frozen mean-stack detection rule; %d of %d measured primary (filter, detector) groups detected'
  dim: 'Groups below 15 valid centre stamps are listed as insufficient, not measured'
- label: 'Planted recovery'
  value: 'frozen latent-level median ratio %.2f (band 0.80-1.25), stack %.2f; bright supplementary median %.2f, stack %.2f'
  dim: 'n=12 each unless the planted image set was smaller; single-stamp A02 scatter about %.0f nJy in the planted images'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1006 and 1018 (Large Magellanic Cloud fields); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor and successor fluxes use the public Level-4 catalogues; template stamps use the public Level-2 cal images read by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1006 and 1018
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Pooled lag-1 latent template, program 1006: A02 %.0f +/- %.0f nJy (mean) / %.0f nJy (median) for saturated AB16-18; null population %.1f +/- %.1f nJy'
reproduce:
  command: 'sh findings/code/%s/run_all.sh'
  files:
%s---

## Evidence

The published deep-field decay law (`roman-wfi-persistence-decay-law`) measures median lag-1 latent aperture fluxes in programs 1084 and 1049, and the deep-fields template-map measurement (`roman-wfi-persistence-latent-template-maps-deep-fields`) publishes the 2D stacked latent maps for programs 1049, 1062 and 1084. For the LMC fields, the published persistence measurement in this repository (`roman-lmc-persistence-latent-measurement`, programs 1006 and 1018) reports aperture brackets: no predecessor group passes its frozen detection gate, the saturated AB15-18 brackets are centred at or below zero, and a 100-200 nJy predecessor-pixel suppression relative to shifted pixels is documented in these dense fields, with a clean sparse-field limit at the 1018 tile jump (saturated AB<19 diff-of-medians -0.3 +/- 5.0 nJy, latent below about 10 nJy at 10.7 min). Neither LMC measurement publishes a two-dimensional stacked latent template map, its radial profile, or a map amplitude from stacked centre-minus-control stamps. This entry is that map product for the LMC programs only; the earlier aperture brackets are quoted for comparison and not refitted, and no deep-field target or number is re-measured or pooled.

A separated-repeats audit was run first (header inventory only, in the bundle). Program 1006 (744 exposures, 8 filters by 93, 2026-11-09 to 2026-11-10) has 728 same-filter equal-exposure-time consecutive pairs with pointing shifts over 60 arcsec and gaps under 15 min. Program 1018 (865 F146 exposures) has none: its three segments (216 exposures on 2026-11-17 at roll about 153.6 deg; one 19.0 s tile-jump exposure at roll 114.8 deg; 648 exposures on 2026-11-29/30 at roll 166.4 deg) are different pointings and rolls, within-segment consecutive shifts have median 0.3 arcsec, and the only separated transitions are segment-A last exposure to the tile-jump exposure (10.71 min, shift 72834 arcsec, exposure times 66.41 to 18.97 s) and the tile-jump exposure to segment-B first exposure (12.0 days). Within-epoch 1018 repeats are therefore same-pointing: at lag 1 the star still occupies the predecessor pixel, so a latent template cannot be separated there, and those repeats are excluded by design (stated here and in the frozen rules). The 1018 headline contribution is instead its single separated tile-jump pair as a separate group, with the 12-day successor as a long-gap control.

The main figure shows the program 1006 pooled mean-stack template, the pooled median-stack template, the null-population map, median maps for the largest measured (filter, detector) groups, and the 1018 tile-jump median map. The detector figure shows per-detector amplitudes pooled over filter for program 1006, and the radial figure shows the pooled profiles including the two separate 1018 groups. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any successor pixel was read; dated rules in the bundle).** Lag-1 pairs only. Program 1006: the earliest two separated lag-1 pairs per filter (consecutive exposures, same filter, exposure times equal within 2 percent, gap under 15 min, pointing shift over 60 arcsec; in practice shifts of 66.8 arcsec and gaps of about 1.9 min; 66.41 s exposures except the F146 block at 60.09 s), all 18 detectors, 16 pairs. Program 1018: the tile-jump pair and the 12-day successor pair as separate groups (above). Targets are isolated catalogue predecessors (no neighbour above 1 percent of target kron flux within 12 px, over 25 px from every edge) with no successor-catalogue source above 0.5 percent of the predecessor kron flux within 2.5 px. The primary sample is saturated-flagged predecessors with kron AB 16-18 (%d targets); the null population is unsaturated AB 19-21 predecessors capped at 30 per (group, filter, detector) (%d targets). No target was selected on its successor pixels.
- **Stamps and stacks.** For each target, a 41 by 41 pixel stamp is cut from the Level-2 successor image at the integer predecessor pixel, sky-subtracted by the median of the 16-20.5 px ring, with DQ pixels masked; identical stamps at (+37,-29) and (-29,+41) px in the same image form the controls. A stamp is invalid if it crosses the image edge, has fewer than 100 usable ring pixels, has any masked pixel within 3 px of centre, or is more than 20 percent masked. Of %d centre stamps, %d are valid; the control stamps are tabulated in the bundle. The headline template is the mean centre stack minus the mean control stack for program 1006 (the 1018 groups are never pooled in); the median stack and per-target paired median are reported as diagnostics. Aperture amplitudes A02 (radius 1.818 px) and A04 (3.636 px) are sums of the template map; errors are bootstrap over targets (200 resamples, seed fixed in the rules). A group is measured only with at least 15 valid centre stamps, and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero.
- **Pooled template, program 1006.** Mean stack (n=%d valid primary centre stamps): A02 %.0f +/- %.0f nJy, normalised %.2fe-4 of predecessor kron flux; A04 %.0f nJy; peak %.1f nJy per pixel; control-stack A02 %.1f nJy. Median stack: A02 %.0f nJy and A04 %.0f nJy (peak %.1f nJy per pixel), paired per-target median %.0f nJy. The radial signal profile (mean stack, nJy per pixel by annulus) is %s. The control stack and null profile in the figure and tables show whether the dense-field predecessor-pixel suppression documented in the earlier LMC aperture measurement appears in stamp form at each radius; the median and paired estimators are the crowding-robust diagnostics.
- **Per-detector amplitudes (program 1006, pooled over filter).** Mean-stack normalised A02 fractions and the count passing the frozen detection rule (%d of 18) are tabulated and plotted; median-stack per-detector A02 values range from %.0f to %.0f nJy. Detector, filter and pair are partially confounded in the pooled groups (the F146 pairs are 60.09 s, the others 66.41 s), so the pooled per-detector spread is reported as measured amplitudes, not as a hardware correction. Per-filter median-stack A02 values (program 1006) are: %s.
- **Null population.** Unsaturated AB 19-21 predecessors (n=%d valid in program 1006): pooled mean A02 %.1f +/- %.1f nJy, median-stack A02 %.1f nJy, paired median %.1f nJy. The null template in the figure shows whether any central signal is present for unsaturated predecessors under identical processing.
- **Program 1018 groups.** Tile jump (predecessor segment-A last exposure, 66.41 s; successor the 19.0 s tile-jump exposure 10.71 min later at a pointing 72834 arcsec away; separate group, exposure-time ratio 0.29): mean %s; median diagnostic: %s. Twelve-day successor (tile-jump exposure to segment-B first exposure; expected latent effectively zero, reported as a time control): mean %s; median diagnostic: %s. These groups are consistent or inconsistent with the earlier sparse-field tile-jump limit (latent below about 10 nJy at 10.7 min for saturated AB<19 in the aperture bracket measurement) only through the tabulated values; the different predecessor brightness bins and stamp estimator are stated here so the two are not conflated.
- **Coverage and detection counts (program 1006).** Of %d primary (filter, detector) groups defined by the sampled pairs, %d meet the n>=15 measurement threshold and %d pass the frozen detection rule. Insufficient groups are listed in the tables with their counts, not their amplitudes.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 of 40, 80 and 160 nJy were planted into three real program 1006 successor images and recovered with the stamp pipeline. Frozen latent-level set: median recovered/expected %.2f against the frozen band 0.80-1.25, stack ratio %.2f, single-plant scatter about %.0f nJy. Supplementary bright planted set on the same images: median ratio %.2f, stack ratio %.2f (n=%d planted rows in the frozen set). The stamp extraction, sky ring and aperture code are assessed from both sets together with the single-stamp scatter, exactly as reported in the tables.

## Inferred

The LMC latent template in map form is the program 1006 pooled template above: a central concentration (or its absence at the quoted limits) for saturated AB 16-18 predecessors at 66.4 s cadence (60.1 s in F146), falling off with the tabulated radial profile, with per-detector median amplitudes spanning the range quoted. The unsaturated null template at the quoted level is the operational control: if it is consistent with a few nJy while the primary template is not, saturation remains the predictor in the LMC fields as in the deep fields; if both are consistent with zero, the correct reading is a quantified limit in these dense fields, where single stamps are dominated by unrelated sky sources and the earlier aperture measurement already showed that tens-of-nJy latents do not survive dense-field crowding systematics without the bracket treatment. Program 1018 contributes no equal-exposure-time separated template: its epochs are different pointings and rolls, its within-epoch repeats are same-pointing, and its only usable separated pair is the unequal-exposure-time tile jump, quoted separately. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the filter/pair confounding in the pooled detector groups.

## Confidence

Confidence is governed by the dense-field systematics stated in advance: single-stamp scatter (tabulated via the bootstrap errors, the paired percentiles and the planted scatter) is far larger in the LMC fields than in the deep fields, so pooled amplitudes are credible only where the mean, median and paired estimators and the null population agree as tabulated, and individual per-group mean amplitudes at small n are deliberately reported as limits. The planted recovery at latent level and at bright level bounds what the stamp pipeline itself contributes. The 1018 groups rest on single pairs with unequal exposure times (tile jump) or a 12-day gap (control) and are reported as separate measurements, not as part of any pooled detection.

## Left out

- Lag 2 and lag 3 templates (this is a lag-1 map product only; decay and brackets are those of the earlier LMC aperture measurement).
- Program 1018 within-epoch repeats (same pointing; latent inseparable from the star at lag 1) and any cross-epoch pooling of program 1018 (epochs are different pointings and rolls).
- Cross-filter predecessor/successor pairs, excluded by design.
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px); elapsed-time versus exposure-count separation (near-constant cadence within each program 1006 filter block).
- The full stamp cube (retained in the working folder) is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figure. Mean-stack per-group maps are not shown individually where they are outlier-dominated; their amplitudes are tabulated.
- The remaining separated lag-1 pairs of program 1006 (728 qualifying consecutive pairs exist; the earliest two per filter are the frozen sample) are not stacked here.

## Open questions

- A fluence-based template (normalising stamps by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector amplitude spread tightens relative to the kron-normalised values here.
- Stacking the remaining program 1006 separated pairs (or the specific later pairs with 307 arcsec steps) would test whether the earliest-pair templates are stable against pair choice in dense fields.
- Whether any small wing in the radial profile is charge diffusion in the latent release or residual neighbour contamination can be tested with predecessor stamps of isolated saturated stars aligned identically.

## Reproduce

The attached code bundle contains the dated frozen rules (with any mechanics amendments), the header-only separated-repeats audit, the pair and target selection, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors, the median diagnostic, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
"""
vals=(ID,short,claim,ntot,ID,ID,ID,
  ntot,nprim,nnull,op.A02_raw_nJy,op.A02_raw_sigma,op.A02_norm_frac*1e4,op.A04_raw_nJy,op.peak_nJy_pix,valp,op.A02_ctrl_raw_nJy,
  omp.median_stack_A02_raw,omp.median_stack_A04_raw,omp.paired_median_A02_raw,detm.median_stack_A02_raw.min(),detm.median_stack_A02_raw.max(),
  on.A02_raw_nJy,on.A02_raw_sigma,omn.median_stack_A02_raw,valn,
  fmtrow(j),fmtrow(lo),ndet,ndetg,nmeas,fmed,fstack,bmed,bstack,fscat,
  op.A02_raw_nJy,op.A02_raw_sigma,omp.median_stack_A02_raw,on.A02_raw_nJy,on.A02_raw_sigma,ID,repro,
  nprim,nnull,ntot,int(S["n_centre_valid"]),valp,op.A02_raw_nJy,op.A02_raw_sigma,op.A02_norm_frac*1e4,op.A04_raw_nJy,op.peak_nJy_pix,op.A02_ctrl_raw_nJy,
  omp.median_stack_A02_raw,omp.median_stack_A04_raw,medpeak,omp.paired_median_A02_raw,radstr,
  ndet,detm.median_stack_A02_raw.min(),detm.median_stack_A02_raw.max(),pfstr(),
  valn,on.A02_raw_nJy,on.A02_raw_sigma,omn.median_stack_A02_raw,omn.paired_median_A02_raw,
  fmtrow(j),fmtmed(jl),fmtrow(lo),fmtmed(lol),
  ngrp,nmeas,ndetg,fmed,fstack,fscat,bmed,bstack,len(P[P.kind=="frozen"]))
entry = entry % vals
open(D+ID+".md","w").write(entry)
# tables.txt bundle
with open(W+"tables.txt","w") as f:
    f.write("### audit_summary.txt (separated-repeats header audit)\n")
    f.write(open(W+"audit_summary.txt").read()); f.write("\n")
    f.write("### pairs_selected.csv\n")
    f.write(open(W+"pairs_selected.csv").read()); f.write("\n")
    for name,df in [("templates_table.csv (mean-stack amplitudes, all groups)",R),("median_table.csv (median-stack diagnostic)",Md),("radial_table.csv",RAD),("planted.csv",P)]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False)); f.write("\n")
print("entry written",ID,"claim chars",len(claim))
