import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_1007persistencemap/"; D=ROOT+"/skydex/muse_1007persistencemap/"
os.makedirs(D,exist_ok=True)
ID="roman-1007-persistence-latent-template-maps"
R=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
P=pd.read_csv(W+"planted.csv"); S=json.load(open(W+"summary.json"))
AUD=open(W+"audit.txt").read() if os.path.exists(W+"audit.txt") else ""
def ov(batch,smp,lev="overall",grp="all"):
    q=R[(R.level==lev)&(R.group==grp)&(R.batch==batch)&(R["sample"]==smp)]
    return q.iloc[0] if len(q) else None
def fmt(q):
    if q is None: return "unmeasured"
    return "A02 %.0f +/- %.0f nJy (n=%d valid centre stamps, measured=%s, detected=%s)"%(q.A02_raw_nJy,q.A02_raw_sigma,int(q.n_centre_valid),bool(q.measured),bool(q.detected))
a_p=ov("A","primary"); a_b=ov("A","bright"); a_n=ov("A","nullpop")
c_p=ov("C","primary"); c_b=ov("C","bright"); c_n=ov("C","nullpop")
froz=P[P.kind=="frozen"]; bright=P[P.kind=="bright"]
fmed=float(froz.ratio.median()) if len(froz) else np.nan; fstack=float(froz.measured_A02.mean()/froz.expected_A02.mean()) if len(froz) else np.nan
bmed=float(bright.ratio.median()) if len(bright) else np.nan; bstack=float(bright.measured_A02.mean()/bright.expected_A02.mean()) if len(bright) else np.nan
fpass=bool(np.isfinite(fmed) and 0.80<=fmed<=1.25)
def detcount(batch,smp,lev="det_pooled"):
    q=R[(R.level==lev)&(R.batch==batch)&(R["sample"]==smp)]
    return int(q.detected.sum()),int(q.measured.sum()),int(len(q))
ndet_ap=detcount("A","primary"); ndet_ab=detcount("A","bright"); ndet_cp=detcount("C","primary")
crowd=R[(R.level=="crowd")&(R.batch=="A")]
def crowd_str(smp):
    q=crowd[crowd["sample"]==smp]
    return "; ".join("%s: mean A02 %.0f +/- %.0f nJy (median-stack %.0f, paired %.0f, n=%d)"%(r.group,r.A02_raw_nJy,r.A02_raw_sigma,r.A02_median_stack_nJy,r.paired_median_A02_nJy,int(r.n_centre_valid)) for r in q.itertuples())
rad=RAD[(RAD.level=="overall")&(RAD.batch=="A")&(RAD["sample"]=="primary")].sort_values("rlo")
radstr=", ".join("%.1f (%.0f-%.0f px)"%(r.signal_raw,r.rlo,r.rhi) for r in rad.itertuples())
claim=(("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, "
 "minus stacked shifted-control stamps from the same successor images, give 2D lag-1 persistence latent template maps for program 1007 "
 "(17-pointing Kepler-field mosaic, 8 filters, 66.41 s exposures and 60.09 s in F146), from separated predecessors only. "
 "Sample A is 16 same-filter visit jumps (shifts 222-228 arcsec, lag-1 gaps about 1.8-2.0 min); Sample C is the 7 cross-filter "
 "filter-block boundaries (shifts about 1353 arcsec, gaps about 2.1-2.3 min), reported separately and never pooled with Sample A. "
 "The same-pointing within-visit repeats (408 steps, median shift 0.09 arcsec) and lags 2-4 are excluded by design and stated as excluded. "
 "Sample A primary (saturated AB16-18): %s, median-stack A02 %.0f nJy, paired median %.0f nJy. "
 "Sample A bright (saturated AB<16): %s. Sample A null population (unsaturated AB19-21): %s. "
 "Sample C primary: %s; Sample C bright: %s. Radial profile for Sample A primary (mean signal, nJy per pixel) is %s. "
 "Per-detector Sample-A primary groups pass the frozen detection rule in %d of %d measured detectors. "
 "The frozen latent-level planted test (20-80 nJy expected) gives median ratio %.2f and stack ratio %.2f against the frozen band 0.80-1.25 "
 "(%s), while a supplementary bright planted set gives median ratio %.2f and stack ratio %.2f, as run and reported plainly."
 % (fmt(a_p),a_p.A02_median_stack_nJy,a_p.paired_median_A02_nJy,fmt(a_b),fmt(a_n),fmt(c_p),fmt(c_b),radstr,ndet_ap[0],ndet_ap[1],fmed,fstack,("PASS" if fpass else "FAIL"),bmed,bstack)))
claim=claim.replace("'","")
short=("Program 1007 lag-1 latent template maps, separated A and cross-filter C: A primary A02 %.0f nJy, A null %.1f nJy"%(a_p.A02_raw_nJy,a_n.A02_raw_nJy))
assert len(short)<=120, len(short)
files_code=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
("RULES.md","Frozen dated rules (2026-12-14) with repeat audit and scope limits, written before any successor pixel stamp was read for this task"),
("01_select.py","Repeat audit plus target selection from the published program 1007 bracket target list (lag-1 clean, A and C batches, primary bright and null populations, crowding covariates)"),
("02_stack.py","Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)"),
("stamps_lib.py","Frozen 41x41 stamp extraction, sky ring and aperture definitions"),
("03_templates.py","Frozen mean-stack template maps, median and paired diagnostics, aperture amplitudes, bootstrap errors, crowding splits and detection rule"),
("04_planted.py","Planted latent recovery, frozen latent-level set plus supplementary bright set"),
("05_fig.py","Figure script (template maps, per-detector amplitudes, radial profiles)"),
("06_entry.py","Generator of this entry"),
("calio.py","HTTP range reader for Level-2 cal images")]
repro=""
for fn,lab in files_code:
    repro+="  - path: findings/code/%s/%s\n    label: '%s'\n"%(ID,fn,lab.replace("'",""))
assets=[("fig1_maps.png","Template maps: Sample-A pooled mean primary bright and null maps, Sample-A primary median and symmetric-clean maps, Sample-C pooled primary mean and median and bright mean maps"),
("fig2_detectors.png","Per-detector Sample-A A02 amplitudes: normalised primary (top) and raw primary bright and null A02 (bottom), with bootstrap errors"),
("fig3_radial.png","Pooled radial profiles of the template maps"),
("tables.txt","All template amplitude tables (mean stack with median and paired diagnostics, radial profiles, crowding splits, coverage, planted recovery and the repeat audit)")]
for fn,lab in assets:
    repro+="  - path: findings/assets/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
ntot=int(S["n_targets"]); nimg=int(S["n_images"])
entry="""---
id: %s
name: 'Program 1007 lag-1 persistence latent template maps from separated predecessors'
short_description: '%s'
claim: '%s'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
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
    label: 'Per-detector lag-1 template amplitudes for Sample A pooled over filters and sequences: normalised primary amplitude (top) and raw primary, bright and null-population A02 (bottom), with bootstrap errors.'
  - src: findings/assets/%s/fig3_radial.png
    label: 'Pooled radial profiles: Sample-A primary, bright and null signal, Sample-A primary control stack (orange dashed) and Sample-C primary signal (dashed blue). The latent template is concentrated inside about 3 px.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/%s/fig1_maps.png
  figure_caption: 'Lag-1 latent template maps (centre stack minus shifted-control stack) for program 1007. Top row: Sample-A pooled mean primary (headline), primary median, bright mean and null-population mean maps. Bottom row: Sample-A primary symmetric-clean mean map, Sample-C cross-filter pooled primary mean and median maps, and Sample-C bright mean map. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Program 1007 Kepler-field mosaic lag-1 latent template maps
- 1007 Sample-A separated-pointing lag-1 sequences
- 1007 Sample-C cross-filter boundary lag-1 sequences
summary_rows:
- label: 'Repeat audit and searched sample'
  value: 'Sample A 16 same-filter visit jumps (222-228 arcsec) plus Sample C 7 cross-filter boundaries (about 1353 arcsec); %d targets, %d successor detector-images'
  dim: 'Same-pointing within-visit repeats (408 steps) excluded by design; lags 2-4 excluded from this map product'
- label: 'Sample A primary template (saturated AB16-18)'
  value: '%s'
  dim: 'Median-stack A02 %.0f nJy; paired median %.0f nJy; control-stack A02 %.1f nJy'
- label: 'Sample A bright template (saturated AB<16)'
  value: '%s'
  dim: 'Median-stack A02 %.0f nJy; paired median %.0f nJy'
- label: 'Sample A null population (unsaturated AB19-21)'
  value: '%s'
  dim: 'Median-stack A02 %.1f nJy; paired median %.1f nJy; no central template expected'
- label: 'Sample C cross-filter primary template'
  value: '%s'
  dim: 'Never pooled with Sample A; median-stack A02 %.0f nJy, paired median %.0f nJy'
- label: 'Per-detector coverage (Sample A primary)'
  value: '%d of %d measured detectors pass the frozen detection rule (bright %d of %d; Sample C primary %d of %d measured)'
  dim: 'Detector, sequence and filter are partially confounded (rotating blocks of six); no hardware correction recommended'
- label: 'Planted recovery'
  value: 'Frozen latent-level median ratio %.2f, stack %.2f (band 0.80-1.25, %s); bright supplementary median %.2f, stack %.2f'
  dim: 'n=%d frozen, n=%d bright as recovered, in real successor images at 20, 40 and 80 nJy expected A02'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007 (Kepler-field mosaic, 17 pointings by 8 filters by 4 repeats); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target selection reuses the published program 1007 bracket measurement target list (read-only); Level-2 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Program 1007 lag-1 latent templates: Sample-A primary A02 %.0f nJy mean stack; Sample-A null %.1f nJy; Sample-C primary %.0f nJy'
reproduce:
  command: 'sh findings/code/%s/run_all.sh'
  files:
%s---

## Evidence

The published program 1007 bracket measurement (`roman-1007-persistence-latent-measurement`, PR1425) measures lag-1 to lag-4 latent aperture fluxes at predecessor pixels in Samples A and C of program 1007, with diff-of-medians amplitudes of 192 +/- 11 nJy for saturated AB<15, 148 +/- 7 nJy for AB15-16, 72 +/- 6 nJy for AB16-17 and 28 +/- 6 nJy for AB17-18 in Sample A, a pooled saturated AB<19 diff-of-medians of 116 +/- 6 nJy, an unsaturated AB19-21 bracket of 5 +/- 2 nJy (paired median about 0), cross-filter Sample-C saturated brackets of 95 +/- 18 nJy (AB<15) to 61 +/- 15 nJy (AB17-18), and a symmetric-clean saturated AB<19 bracket of 95 +/- 3 nJy against 314 +/- 17 nJy when not symmetric-clean. It also reports bracket decay over successor-visit repeats 1-4 and a planted-stamp median recovered ratio of 1.04 (n=12). What PR1425 does not publish is the two-dimensional stacked latent image itself: a template map, its radial profile, or a per-detector template-map amplitude measured from a stacked map. The deep-field template-map measurement (`roman-wfi-persistence-latent-template-maps-deep-fields`, PR1546) publishes that product for programs 1049, 1062 and 1084, not for 1007. This entry is the 1007 template-map product; the PR1425 bracket amplitudes above are quoted for comparison and are not the headline here.

## Measured

- **Repeat audit (frozen before any successor pixel stamp was read).** Program 1007 has 544 exposures in 136 visits (17 pointings by 8 filters, 4 repeats per visit). Within-visit repeat steps are same-pointing (median shift 0.09 arcsec) and are excluded: a latent there sits on its own star. Sample A is the 16 same-filter visit jumps of PR1425 (2 per filter, predecessor repeat 4 to successor repeat 1, shifts 222-228 arcsec, lag-1 gaps 1.79-2.00 min, 66.41 s except F146 at 60.09 s). Sample C is the 7 filter-block boundaries (shifts about 1353 arcsec, gaps 2.11-2.26 min), never pooled with Sample A. Lags 2-4 are repeats of the successor visit at the same pointing and detector pixel as lag 1; they are excluded from this map product, and the PR1425 decay (saturated AB<15 centre medians 192, 74, 38, 27 nJy at lags 1-4) is quoted in Evidence, not re-measured.
- **Sample (frozen).** Targets are the PR1425 lag-1-clean predecessor rows: Sample A primary saturated AB16-18 (%d targets), bright saturated AB<16 (%d), nullpop unsaturated AB19-21 (%d); Sample C primary (%d), bright (%d), nullpop (%d). No target was selected on its successor pixels. Crowding covariates (successor catalogue distances, density within 16 px, symmetric-clean flag) are computed in 01_select.py from the PR1425 successor catalogue cache.
- **Stamps and stacks.** Identical in form to the deep-field template measurement: 41 by 41 px Level-2 successor stamps at the integer predecessor pixel, ring-median sky subtraction, DQ masking, identical shifted-control stamps at (+37,-29) and (-29,+41) px in the same image, and the same validity rules. Aperture amplitudes A02 (radius 1.818 px) and A04 (3.636 px) are sums of the template map (mean centre stack minus mean control stack, the frozen headline estimator); errors are bootstrap over targets (200 resamples, fixed seed). A group is measured only with at least 15 valid centre stamps, and detected only if mean A02 is positive and above 3 bootstrap sigma, the control-only A02 is within 3 sigma of zero, the median-stack and paired-median A02 are positive, and (for pooled overall primary/bright) the symmetric-clean mean A02 is positive. The median stack and per-target paired median are diagnostics reported for every group.
- **Sample-A pooled templates.** Primary: %s (median-stack A02 %.0f nJy, paired median %.0f nJy, control-stack A02 %.1f nJy). Bright: %s (median-stack %.0f nJy, paired %.0f nJy). Null population: %s (median-stack %.1f nJy, paired %.1f nJy); the null map shows no central template, consistent with the PR1425 unsaturated AB19-21 bracket near zero in paired median. Radial signal profile for Sample-A primary (mean stack, nJy per pixel) is %s. These are consistent in scale with the PR1425 brackets pooled over the same AB mixes, now measured in map form. The mean maps in fig1 nevertheless show smeared trail pixels from a few successor stamps (most visibly in the bright and Sample-C mean panels, which saturate the common colour scale), while the median maps show the clean central template; the tabulated mean amplitudes carry their bootstrap errors and the median/paired diagnostics alongside for exactly this reason.
- **Sample-C cross-filter templates (never pooled).** Primary: %s (median-stack %.0f nJy, paired %.0f nJy). Bright: %s (median-stack %.0f nJy, paired %.0f nJy). Null: %s. Sample C is a separate lag-1 product across filter boundaries at about 2.2 min, including the two exposure-time-ratio boundaries into and out of the 60.09 s F146 block; no Sample-A/C pooled number is formed anywhere in this entry.
- **Per-detector, per-filter and per-sequence amplitudes.** Sample-A primary pooled detectors pass the frozen rule in %d of %d measured detectors (bright %d of %d); Sample-C primary in %d of %d measured. Per-filter and per-sequence and per-(filter,detector) groups are tabulated with the same estimators and the measured/detected flags. Detector, sequence and filter are partially confounded (each Sample-A sequence is one filter on one rotating block of six detectors), so pooled amplitudes mix those axes and no per-detector, per-filter or per-sequence correction is recommended from them.
- **Crowding splits (Sample A, mandatory).** Primary: %s. Bright: %s. Splits that disagree in sign are stated as such in the tables and no latent value is headlined from a group whose crowding splits disagree in sign without that statement. In this sparse mosaic most primary/bright targets are symmetric-clean, unlike the bulge maps.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 of 20, 40 and 80 nJy were planted into three real Sample-A successor detector-images and recovered with the stamp pipeline (%d frozen plants, %d bright plants recovered). Frozen verdict against the band 0.80-1.25 on the median ratio: median %.2f, stack ratio %.2f (%s). The supplementary bright planted set recovers with median ratio %.2f and stack ratio %.2f; the template stacks average single-stamp noise down over hundreds of stamps.

## Inferred

A usable lag-1 latent template for program 1007 is: a central concentration inside about 3 px with the Sample-A primary, bright and Sample-C amplitudes tabulated above (mean-stack headline values with median and paired diagnostics alongside), falling to the control level by about 8 px in the radial profiles tabulated. For flagging or subtracting latents in these fields, the per-batch (A or C), per-sample pooled template is the recommended form, with per-detector templates used only where a group is measured and passes the frozen rule. The same-pointing template is deliberately not inferred: inside a visit the four repeats share a pointing to about 0.1 arcsec, so a same-pointing latent template at the predecessor pixel would be dominated by the star itself, which is exactly why same-pointing repeats are excluded here rather than measured jointly with the separated predecessors. Lags 2-4 templates are likewise not inferred from these maps; the decay in map form would need its own frozen product.

## Confidence

Confidence rests on the frozen rule applied as written: pooled Sample-A and Sample-C groups are called detected only where the mean stack, the control stack, the median stack, the paired median and the symmetric-clean gate all pass (see Measured for the per-group flags, and templates_table.csv in the bundle for every group). The null population, the shifted controls and the planted recovery bound the failure modes: if the frozen planted test fails its band it is reported as FAIL above, and the mean-stack amplitudes then carry that stated caveat. Per-detector and per-(filter,detector) amplitudes at small n are outlier-sensitive and are reported with bootstrap errors and median diagnostics, not corrected. Sample-A and Sample-C amplitudes are never pooled, and same-filter versus cross-filter differences are not attributed to filter physics here (elapsed time, exposure-time ratio at the F146 boundaries, detector block and sequence are confounded). No correction beyond the tabulated templates is recommended.

## Left out

- **Same-pointing within-visit repeats, excluded by design and stated here.** The 408 repeat-to-repeat steps inside visits (median shift 0.09 arcsec) are not measured as latent templates, because there the latent sits under its own star. The PR1425 same-pointing repeat design is the relevant published measurement for that regime and is quoted in Evidence, not re-measured.
- Lags 2, 3 and 4 templates (lag-1 map product only; decay ratios are those of the PR1425 brackets).
- Any pooled A+C amplitude (Sample A same-filter and Sample C cross-filter are reported separately throughout).
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used, as in PR920, PR1425 and the deep-field maps); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px).
- Every AB/saturation bin outside the three frozen map samples (primary, bright, nullpop); the PR1425 per-bin brackets cover those.
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and every staged file is named in reproduce.

## Open questions

- Lag-2 to lag-4 template maps on the same Sample-A predecessors would put the PR1425 bracket decay ratios in map form; they were excluded here by the frozen lag-1-only scope.
- A fluence-normalised version of these maps (stamps divided by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether per-detector spread tightens relative to the kron-normalised templates here.
- Whether the small wing beyond 3 px in the pooled profiles is latent charge diffusion or residual neighbour contamination can be tested with predecessor stamps of isolated saturated stars aligned identically.

## Reproduce

The attached code bundle contains the dated frozen rules (repeat audit, separated-only scope with same-pointing repeats and lags 2-4 excluded), the target selection from the published program 1007 bracket target list, the Level-2 range-read stamp extraction, the mean-stack template construction with median and paired diagnostics, bootstrap errors, crowding splits and the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
""" % (ID,short,claim,ntot,ID,ID,ID,
    ntot,nimg,
    fmt(a_p),a_p.A02_median_stack_nJy,a_p.paired_median_A02_nJy,a_p.A02_ctrl_raw_nJy,
    fmt(a_b),a_b.A02_median_stack_nJy,a_b.paired_median_A02_nJy,
    fmt(a_n),a_n.A02_median_stack_nJy,a_n.paired_median_A02_nJy,
    fmt(c_p),c_p.A02_median_stack_nJy,c_p.paired_median_A02_nJy,
    ndet_ap[0],ndet_ap[1],ndet_ab[0],ndet_ab[1],ndet_cp[0],ndet_cp[1],
    fmed,fstack,("PASS" if fpass else "FAIL"),bmed,bstack,len(froz),len(bright),
    a_p.A02_raw_nJy,a_n.A02_raw_nJy,c_p.A02_raw_nJy,
    ID,repro,
    int(ov("A","primary").n_target),int(ov("A","bright").n_target),int(ov("A","nullpop").n_target),
    int(ov("C","primary").n_target),int(ov("C","bright").n_target),int(ov("C","nullpop").n_target),
    fmt(a_p),a_p.A02_median_stack_nJy,a_p.paired_median_A02_nJy,a_p.A02_ctrl_raw_nJy,
    fmt(a_b),a_b.A02_median_stack_nJy,a_b.paired_median_A02_nJy,
    fmt(a_n),a_n.A02_median_stack_nJy,a_n.paired_median_A02_nJy,radstr,
    fmt(c_p),c_p.A02_median_stack_nJy,c_p.paired_median_A02_nJy,
    fmt(c_b),c_b.A02_median_stack_nJy,c_b.paired_median_A02_nJy,
    fmt(c_n),
    ndet_ap[0],ndet_ap[1],ndet_ab[0],ndet_ab[1],ndet_cp[0],ndet_cp[1],
    crowd_str("primary"),crowd_str("bright"),
    len(froz),len(bright),fmed,fstack,("PASS" if fpass else "FAIL"),bmed,bstack)
open(D+ID+".md","w").write(entry)
with open(W+"tables.txt","w") as f:
    f.write("### audit.txt (repeat structure, catalogue only)\n"+AUD+"\n")
    rad=RAD[RAD.level=="overall"]
    for name,df in [("templates_table.csv (all groups: mean stack, median stack, paired median, control stack, bootstrap errors, measured and detected flags)",R),("radial_table.csv (overall pooled groups only; per-group radial profiles are rebuilt by 03_templates.py)",rad),("planted.csv",P)]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False,float_format="%.6g")); f.write("\n")
print("entry written",ID,"claim chars",len(claim))
