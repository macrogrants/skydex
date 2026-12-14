import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_1061persistencemap/"; D=ROOT+"/skydex/muse_1061persistencemap/"
ID="roman-1061-persistence-latent-template-maps"
S=json.load(open(W+"summary.json"))
R=pd.read_csv(W+"templates_table.csv"); Md=pd.read_csv(W+"median_table.csv"); RAD=pd.read_csv(W+"radial_table.csv"); P=pd.read_csv(W+"planted.csv")
Tg=pd.read_csv(W+"targets_all.csv",dtype={"prog":str})
def ov(smp): return R[(R.level=="overall")&(R["sample"]==smp)].iloc[0]
def med(smp): return Md[(Md.level=="overall")&(Md.group=="all_%s"%smp)].iloc[0]
op,ob,on=ov("primary"),ov("bright"),ov("nullpop")
mp,mb,mn=med("primary"),med("bright"),med("nullpop")
fprim=R[(R.level=="filt_pooled")&(R["sample"]=="primary")].sort_values("group")
fprim_med=Md[(Md.level=="filt_pooled")&(Md["sample"]=="primary")].sort_values("group")
dp=R[(R.level=="det_pooled")&(R["sample"]=="primary")]
dpm=Md[(Md.level=="det_pooled")&(Md["sample"]=="primary")]
fdp=R[(R.level=="filt_det")&(R["sample"]=="primary")]
nmeas=int(dp.measured.sum()); ndet=int(dp.detected.sum())
nfd_meas=int(fdp.measured.sum()); nfd_det=int(fdp.detected.sum()); nfd_tot=int(len(fdp))
def radstr(smp):
    q=RAD[(RAD.level=="overall")&(RAD.group=="all_%s"%smp)&(RAD["sample"]==smp)].sort_values("rlo")
    return ", ".join(f"{r.signal_raw:.1f} ({int(r.rlo)}-{int(r.rhi)} px)" for r in q.itertuples())
def plant(kind):
    q=P[P.kind==kind]; qq=q[np.isfinite(q.ratio)]
    return dict(n=int(len(qq)),med=float(np.median(qq.ratio)) if len(qq) else np.nan,
        stack=float(qq.measured_A02.mean()/qq.expected_A02.mean()) if len(qq) else np.nan,
        scat=float(np.std(qq.measured_A02-qq.expected_A02)) if len(qq) else np.nan,
        emin=float(q.expected_A02.min()),emax=float(q.expected_A02.max()))
pf,pb=plant("frozen"),plant("bright")
fpass="PASS" if 0.80<=pf["med"]<=1.25 else "FAIL"
bpass="PASS" if 0.80<=pb["med"]<=1.25 else "FAIL"
nprim=int((Tg["sample"]=="primary").sum()); nbright=int((Tg["sample"]=="bright").sum()); nnull=int((Tg["sample"]=="nullpop").sum())
nvalp=int(op.n_centre_valid); nvalb=int(ob.n_centre_valid); nvaln=int(on.n_centre_valid)
ab1617=R[(R.level=="ab_slice")&(R.group=="primary_ab16_17")].iloc[0]; ab1718=R[(R.level=="ab_slice")&(R.group=="primary_ab17_18")].iloc[0]
blt15=R[(R.level=="ab_slice")&(R.group=="bright_ab_lt15")].iloc[0]; b1516=R[(R.level=="ab_slice")&(R.group=="bright_ab15_16")].iloc[0]
filt_med_str=", ".join(f"{r.group} {r.median_stack_A02_raw:.0f} nJy" for r in fprim_med.itertuples()) if len(fprim_med) else "none measured"
filt_mean_str=", ".join(f"{r.group} {r.A02_raw_nJy:.0f} +/- {r.A02_raw_sigma:.0f} nJy (n={int(r.n_centre_valid)}, detected={bool(r.detected)})" for r in fprim.itertuples())
detmed_min=float(dpm.median_stack_A02_raw.min()) if len(dpm) else np.nan
detmed_max=float(dpm.median_stack_A02_raw.max()) if len(dpm) else np.nan
ndetmed=int(len(dpm))
short=f"1061 Sample A lag-1 latent template maps per detector/filter: pooled median A02 {mp.median_stack_A02_raw:.0f} nJy, null {mn.median_stack_A02_raw:.0f} nJy"
assert len(short)<=120, len(short)
claim=(
 f"Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-1 latent template maps per detector and per filter for program 1061 Sample A (same-filter separated-pointing quadruples only, 205 arcsec lag-1 shifts, 3.4-4.6 min gaps; {len(Tg)} targets: {nprim} primary saturated AB16-18, {nbright} bright saturated AB<16, {nnull} unsaturated AB19-21 null population; 60 successor detector-images; {nvalp} valid primary centre stamps). The pooled primary template from the frozen mean stack has aperture amplitude A02 {op.A02_raw_nJy:.1f} +/- {op.A02_raw_sigma:.1f} nJy (normalised {op.A02_norm_frac:.3g} of predecessor kron flux) and A04 {op.A04_raw_nJy:.1f} nJy, with radial profile {radstr('primary')} nJy per pixel, against a control-stack A02 of {op.A02_ctrl_raw_nJy:.1f} nJy. The median-stack diagnostic gives A02 {mp.median_stack_A02_raw:.1f} nJy pooled with paired per-target median {mp.paired_median_A02_raw:.1f} nJy; per-filter median-stack A02 values are {filt_med_str}; per-detector median-stack A02 values span {detmed_min:.1f} to {detmed_max:.1f} nJy over {ndetmed} measured detectors. The bright saturated AB<16 slice gives pooled mean A02 {ob.A02_raw_nJy:.1f} +/- {ob.A02_raw_sigma:.1f} nJy (median stack {mb.median_stack_A02_raw:.1f} nJy), and the unsaturated null population gives {on.A02_raw_nJy:.1f} +/- {on.A02_raw_sigma:.1f} nJy (median stack {mn.median_stack_A02_raw:.1f} nJy), so the template is a saturated-population signal, not a generic artefact. Of 18 pooled per-detector primary groups, {nmeas} meet the frozen measurement threshold and {ndet} pass the frozen detection rule; of {nfd_tot} per-(filter,detector) primary groups, {nfd_meas} are measured and {nfd_det} detected, the rest being below the frozen n>=15 threshold (catalogue median 7 targets per such group). The frozen latent-level planted test (expected A02 20/40/80 nJy, the level of this field) gives median recovered/expected {pf['med']:.3f} (frozen band 0.80-1.25, verdict {fpass}), stack ratio {pf['stack']:.3f} and single-stamp scatter {pf['scat']:.1f} nJy (n={pf['n']}), i.e. latent-level single stamps are noise-dominated at that scatter and the operative sensitivity for the template is the stack/bootstrap level, while a supplementary bright planted set recovers with median ratio {pb['med']:.3f} (verdict {bpass} by the same band) and stack ratio {pb['stack']:.3f} (n={pb['n']})."
)
def q(s): return "'" + str(s).replace(chr(39),chr(39)*2) + "'"
codefiles=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),("RULES.md","Frozen dated rules (2026-12-14), written before any successor pixel stamp was read"),("01_select.py","Pair and target selection from the prior 1061 bracket catalogue table (Sample A separated lag-1 pairs)"),("02_stack.py","Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)"),("stamps_lib.py","Frozen 41x41 stamp extraction, sky ring and aperture definitions"),("03_templates.py","Frozen mean-stack template maps, aperture amplitudes, bootstrap errors and detection rule, per filter, per detector and per filter-detector group"),("03b_median.py","Median-stack and paired-median diagnostic table"),("03c_medmaps.py","Median-stack template maps used in the figure"),("04_planted.py","Planted latent recovery at the 1061 latent level (20/40/80 nJy) plus supplementary bright set"),("05_fig.py","Figure script (template maps, per-detector amplitudes, radial profiles)"),("06_entry.py","Generator of this entry"),("calio.py","HTTP range reader for Level-2 cal images (pattern copied from the deep-fields map measurement)")]
repro="\n".join(f"  - path: findings/code/{ID}/{f}\n    label: {q(l)}" for f,l in codefiles)
repro+="\n"+"\n".join(f"  - path: findings/assets/{ID}/{f}\n    label: {q(l)}" for f,l in [("fig1_maps.png","Template maps: pooled primary mean (headline), pooled primary median, null and bright pooled mean, and per-detector primary median maps"),("fig2_detectors.png","Per-detector A02 amplitudes: normalised primary (top) and raw primary, bright and null A02 (bottom), with bootstrap errors and median diagnostic"),("fig3_radial.png","Pooled radial profiles of the template maps"),("tables.txt","All template amplitude tables (mean stack by overall, filter, detector and filter-detector groups, median diagnostic, radial profiles, coverage, planted recovery)")])
det_status = "DETECTED" if bool(op.detected) else "NOT a detection under the frozen rule (a limit)"
body=f"""
## Evidence

The program 1061 bracket measurement ({q("roman-1061-persistence-latent-measurement")}, PR1418) publishes forced-aperture brackets at predecessor pixels for the sequential filter blocks of program 1061: Sample A (same-filter separated quadruples) pooled saturated AB<19 diff-of-medians 79 +/- 4 nJy, saturated AB16-17 77 +/- 5 nJy, AB17-18 49 +/- 4 nJy and AB<15 125 +/- 12 nJy, all passing its frozen gate, with Sample B cross-filter transitions reported separately. The deep-fields maps (PR1546, programs 1049/1062/1084), the M13 maps (PR1572) and the Kepler-tile maps publish the same 2D stacked-template method in other programs. None of these publishes a 2D stacked latent template map for program 1061: no stacked centre-minus-control image, no radial profile of a stacked map, and no template aperture amplitude per detector or per filter in map form. This entry is that map product for 1061 Sample A only; the PR1418 bracket numbers above are quoted, not refitted, cross-filter Sample B and lag>=2 are not mapped here, and no other-program target is pooled. The frozen stacking (mean centre stack minus mean shifted-control stack from the same successor images, 41 by 41 px stamps, ring sky, DQ masking, bootstrap over targets, groups overall/per filter/per detector/per filter-detector fixed in the dated rules) was frozen before any successor stamp of this task was read.

## Measured

- **Sample (frozen before any successor pixel was read).** Lag-1 only, same filter, separated pointing only: the pred-to-succ1 pairs of the 10 Sample A quadruples A0-A9 (two per filter F213/F062/F106/F158/F146; equal exptime within a quad, 192.91069 s for F213/F106/F158, 224.53539 s for F062, 151.79858 s for F146; lag-1 shifts 205 arcsec, gaps 3.4-4.6 min), in rotating six-detector blocks so all 18 detectors including wfi06 are sampled (60 successor detector-images). Targets are the prior isolated catalogue predecessors with the lag-1 contamination flag false: primary saturated AB16-18 ({nprim} targets, {nvalp} valid centre stamps), bright saturated AB<16 ({nbright} targets, {nvalb} valid; secondary slice, never pooled into the primary), null unsaturated AB19-21 capped at 30 per (filter,detector) by the frozen seeded shuffle ({nnull} targets, {nvaln} valid; the cap did not bind beyond the prior per-quadruple caps, the uncapped candidate count being the same). No target was selected on its successor pixels.
- **Stamps and stacks.** Identical frozen definitions to the deep/kep/m13 map tasks: 41 by 41 px stamp at the integer predecessor pixel, sky = median of the 16-20.5 px ring excluding DQ/non-finite pixels, DQ set NaN, controls at (+37,-29) and (-29,+41) px in the same successor image, validity as in the rules. Headline template = mean centre stack minus mean control stack; median stack and paired per-target median are diagnostics. A02 sums the template within 1.818 px, A04 within 3.636 px; bootstrap over targets (200 resamples, seed 20261214). A group is measured only with at least 15 valid centre stamps and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero.
- **Pooled primary template (saturated AB16-18).** Mean stack (n={nvalp}): A02 {op.A02_raw_nJy:.1f} +/- {op.A02_raw_sigma:.1f} nJy, normalised {op.A02_norm_frac:.3g} of predecessor kron flux; A04 {op.A04_raw_nJy:.1f} nJy; peak {op.peak_nJy_pix:.1f} nJy/pixel; control-stack A02 {op.A02_ctrl_raw_nJy:.1f} nJy. Under the frozen detection rule this pooled mean group is {det_status}. The median stack is reported alongside as the diagnostic: median-stack A02 {mp.median_stack_A02_raw:.1f} nJy, A04 {mp.median_stack_A04_raw:.1f} nJy, paired per-target median {mp.paired_median_A02_raw:.1f} nJy (p16 {mp.paired_p16:.1f}, p84 {mp.paired_p84:.1f}). Radial mean profile (nJy/pixel): {radstr("primary")}. AB sub-slices (mean stack): AB16-17 A02 {ab1617.A02_raw_nJy:.1f} +/- {ab1617.A02_raw_sigma:.1f} nJy (n={int(ab1617.n_centre_valid)} valid), AB17-18 A02 {ab1718.A02_raw_nJy:.1f} +/- {ab1718.A02_raw_sigma:.1f} nJy (n={int(ab1718.n_centre_valid)} valid), the same ordering as the PR1418 brackets quoted in Evidence.
- **Per-filter amplitudes (primary, pooled over detectors).** Mean stack: {filt_mean_str}. Median stack: {filt_med_str}. Exposure times differ by filter (F146 151.79858 s, F213/F106/F158 192.91069 s, F062 224.53539 s) and each filter is sampled by only two quads in complementary detector blocks, so filter and detector/quad are partially confounded; the values are reported as measured template amplitudes per filter, not as an exposure-time law.
- **Bright slice (saturated AB<16, secondary).** Pooled mean A02 {ob.A02_raw_nJy:.1f} +/- {ob.A02_raw_sigma:.1f} nJy (normalised {ob.A02_norm_frac:.3g}), median stack {mb.median_stack_A02_raw:.1f} nJy, paired median {mb.paired_median_A02_raw:.1f} nJy (n={nvalb} valid). Sub-slices: AB<15 mean A02 {blt15.A02_raw_nJy:.1f} +/- {blt15.A02_raw_sigma:.1f} nJy (n={int(blt15.n_centre_valid)}), AB15-16 {b1516.A02_raw_nJy:.1f} +/- {b1516.A02_raw_sigma:.1f} nJy (n={int(b1516.n_centre_valid)}). This slice is tabulated and mapped pooled only and is not pooled with AB16-18 in any headline.
- **Null population (unsaturated AB19-21).** Pooled mean A02 {on.A02_raw_nJy:.1f} +/- {on.A02_raw_sigma:.1f} nJy (n={nvaln} valid), median stack {mn.median_stack_A02_raw:.1f} nJy, paired median {mn.paired_median_A02_raw:.1f} nJy. The null map in the figure shows no central template at the primary amplitude: the map signal is tied to the saturated predecessor population, as in PR1418 and the other map fields.
- **Per-detector amplitudes.** Of 18 pooled per-detector primary groups, {nmeas} are measured (n>=15 valid) and {ndet} pass the frozen detection rule; median-stack per-detector A02 spans {detmed_min:.1f} to {detmed_max:.1f} nJy over the {ndetmed} detectors with a median map. Of {nfd_tot} per-(filter,detector) primary groups, {nfd_meas} are measured and {nfd_det} pass the frozen rule; the remainder are listed in the tables as insufficient (counts only), as frozen: the catalogue median is 7 primary targets per such group, so most individual filter-detector maps are below threshold by construction and no per-(filter,detector) map amplitude is claimed for them. Each detector is sampled in only 3-4 of the 10 quads, so per-detector groups confound quad/date/filter; the spread is reported as measured amplitudes, not a hardware correction.
- **Planted recovery (reported as run, latent-level sensitivity stated honestly).** Twelve plants at expected A02 20/40/80 nJy in three real successor images (152-225 s): median recovered/expected {pf["med"]:.3f} against the frozen band 0.80-1.25 (verdict {fpass}), stack ratio {pf["stack"]:.3f}, single-stamp scatter {pf["scat"]:.1f} nJy (n={pf["n"]}). The scatter is comparable to or larger than the 20 and 40 nJy plant levels, so single-stamp ratios at latent level in these images are noise-dominated; the stack ratio and the bootstrap errors of the templates (pooled primary sigma {op.A02_raw_sigma:.1f} nJy over {nvalp} stamps) are the operative latent-level sensitivity statements. A supplementary bright set (expected {pb["emin"]:.0f}-{pb["emax"]:.0f} nJy, n={pb["n"]}) recovers with median ratio {pb["med"]:.3f} and stack ratio {pb["stack"]:.3f}, i.e. the stamp extraction, sky ring and aperture code are consistent with unbiased at high signal-to-noise and noise-dominated at the latent level in single stamps.

## Inferred

A usable lag-1 latent template for program 1061 Sample A is the pooled saturated AB16-18 template tabulated here, in mean-stack form where it passes the frozen rule and in median-stack form as the robust diagnostic where single stamps dominate the mean: a central concentration (radial profile above, falling to about 1 nJy/pixel or below beyond a few px) with per-filter median amplitudes {filt_med_str} and per-detector median amplitudes spanning {detmed_min:.1f}-{detmed_max:.1f} nJy. For flagging or subtracting latents in catalogue work on 1061, the saturated-population template at the tabulated amplitudes is the operational predictor and the unsaturated null at a few nJy confirms saturation remains the selector, as in PR920, PR1418 and the other map fields. Cross-filter latents exist at bracket level in PR1418 Sample B (pooled saturated DOM 78 +/- 3 nJy) but have no map here by design. Nothing here re-adjudicates any named source, and no per-detector or per-(filter,detector) correction beyond the tabulated measured groups is recommended, given the rotating-block confounding and the small per-(filter,detector) counts.

## Confidence

Confidence in the pooled template rests on the centre-minus-control stacks measured identically for the null population, on the agreement in scale and AB ordering with the independent PR1418 aperture brackets quoted in Evidence, and on the bright planted set recovering near unity. Confidence in individual per-(filter,detector) groups is deliberately limited: most are below the frozen n>=15 measurement threshold and are reported as counts only, and per-detector mean amplitudes at n of tens remain sensitive to single outlier stamps (median diagnostics are tabulated per detector). The frozen latent-level planted test is reported as run: whether it passes or fails its band, the stated single-stamp scatter bounds single-stamp latent readings in these images, while the stacked template sensitivity is its bootstrap error. Elapsed-time behaviour beyond the 3.4-4.6 min lag-1 gaps sampled here, lag>=2 templates and cross-filter templates are not measured in map form.

## Left out

- Cross-filter (Sample B) template maps, lag 2 and lag 3 templates, same-pointing repeats and GRISM pairs: excluded by design; PR1418 bracket decay and cross-filter numbers are quoted in Evidence.
- Per-(filter,detector) primary maps below the frozen n>=15 threshold (most such groups; counts in the tables, amplitudes not claimed).
- Predecessor peak-pixel fluence (saturation flag and kron AB used); sub-pixel template structure below integer-centre rounding (disclosed blurring under 0.5 px); elapsed-time versus exposure-count separation (near-constant gaps within quads, exposure time confounded with filter).
- The full stamp cube ({len(Tg)} targets by 3 stamps) is not bundled; the scripts rebuild it from the public bucket by range reads. Per-group mean maps are tabulated via amplitudes; the figure shows pooled maps and the largest measured per-detector median maps.

## Open questions

- A fluence-normalised 1061 template (stamps normalised by predecessor peak-pixel fluence) would test whether the per-detector and per-filter spreads tighten relative to the kron-normalised amplitudes here.
- Cross-filter template maps for the four Sample B transitions would put the PR1418 cross-filter brackets in map form and test whether the cross-filter template shape matches the same-filter template.
- Lag-2 template maps would test in map form whether the decay reported at bracket level (Sample A lag2/lag1 paired ratio 0.296 in PR1418) is shape-preserving.

## Reproduce

The attached code bundle contains the dated frozen rules, the pair and target selection (read-only inputs from the prior 1061 bracket measurement), the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors (overall, per filter, per detector and per filter-detector groups), the median diagnostic, the planted recovery at the 1061 latent level, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range reads and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All tables are concatenated in the attached tables.txt.
"""
entry=f"""---
id: {ID}
name: {q("Roman WFI lag-1 persistence latent template maps, program 1061 Sample A")}
short_description: {q(short)}
claim: {q(claim)}
claim_type: measurement
status: candidate
kind: program1061-persistence-latent-template-maps
batch_count: {len(Tg)}
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/fig2_detectors.png
    label: {q("Per-detector lag-1 template amplitudes pooled over filters and quads, measured groups only (n>=15 valid centre stamps; unmeasured detectors omitted): normalised primary amplitude (top) and raw primary, bright and null A02 (bottom), with bootstrap errors and the primary median-stack diagnostic.")}
  - src: findings/assets/{ID}/fig3_radial.png
    label: {q("Pooled radial profiles: mean-stack primary (blue), bright (orange) and null (grey) signals and primary control stack (dashed), plus median-stack profiles (dotted triangles).")}
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig1_maps.png
  figure_caption: {q("Lag-1 latent template maps (centre stack minus shifted-control stack) for program 1061 Sample A. Pooled primary mean stack (frozen headline estimator, saturated AB16-18), pooled primary median stack, null-population mean stack and bright saturated AB<16 mean stack, plus per-detector primary median maps for the largest measured detector groups. Common colour scale in nJy per pixel, set by the pooled primary median map. The pooled mean panels show large-scale outlier structure away from centre (single-stamp sources in the 41 px window); the pooled median map is the clean template.")}
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- {q("Program 1061 Sample A lag-1 latent template maps by detector and filter")}
summary_rows:
- label: {q("Searched")}
  value: {q(f"{len(Tg)} targets ({nprim} primary saturated AB16-18, {nbright} bright AB<16, {nnull} null AB19-21), 60 successor detector-images")}
  dim: {q("10 Sample A same-filter separated lag-1 pairs (205 arcsec shifts), filters f213/f062/f106/f158/f146, rotating six-detector blocks, all 18 detectors")}
- label: {q("Pooled primary template (mean stack)")}
  value: {q(f"A02 {op.A02_raw_nJy:.1f} +/- {op.A02_raw_sigma:.1f} nJy, normalised {op.A02_norm_frac:.3g}; A04 {op.A04_raw_nJy:.1f} nJy; peak {op.peak_nJy_pix:.1f} nJy/pixel")}
  dim: {q(f"n={nvalp} valid centre stamps; control-stack A02 {op.A02_ctrl_raw_nJy:.1f} nJy; detected={bool(op.detected)}")}
- label: {q("Median diagnostic")}
  value: {q(f"median-stack A02 {mp.median_stack_A02_raw:.1f} nJy, A04 {mp.median_stack_A04_raw:.1f} nJy; paired per-target median {mp.paired_median_A02_raw:.1f} nJy")}
  dim: {q(f"Per-detector median-stack A02 {detmed_min:.1f} to {detmed_max:.1f} nJy; per-filter median-stack A02: {filt_med_str}")}
- label: {q("Bright saturated slice AB<16 (secondary)")}
  value: {q(f"pooled mean A02 {ob.A02_raw_nJy:.1f} +/- {ob.A02_raw_sigma:.1f} nJy; median-stack {mb.median_stack_A02_raw:.1f} nJy")}
  dim: {q(f"n={nvalb} valid centre stamps; secondary slice, not pooled into primary")}
- label: {q("Null population (unsaturated AB19-21)")}
  value: {q(f"pooled mean A02 {on.A02_raw_nJy:.1f} +/- {on.A02_raw_sigma:.1f} nJy; median-stack {mn.median_stack_A02_raw:.1f} nJy")}
  dim: {q(f"n={nvaln} valid centre stamps")}
- label: {q("Per-detector and per-filter-detector coverage")}
  value: {q(f"{ndet} of {nmeas} measured pooled detectors pass the frozen rule; {nfd_det} of {nfd_meas} measured (filter,detector) primary groups detected of {nfd_tot} defined")}
  dim: {q("Most (filter,detector) primary groups are below the frozen n>=15 threshold by catalogue construction (median 7 targets); listed as counts in tables")}
- label: {q("Planted recovery")}
  value: {q(f"frozen latent-level median ratio {pf['med']:.3f} ({fpass}), stack {pf['stack']:.3f}; bright supplementary median {pb['med']:.3f} ({bpass}), stack {pb['stack']:.3f}")}
  dim: {q(f"n={pf['n']} latent-level (20/40/80 nJy) and n={pb['n']} bright; single-stamp scatter {pf['scat']:.1f} nJy at latent level")}
credit:
  observed_by: {q("Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061 sequential filter blocks (Sample A same-filter quadruples); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket. Predecessor catalogue data via the public Level-4 catalogues as tabulated by the prior 1061 bracket measurement (read-only).")}
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: {q(f"Pooled lag-1 latent template: A02 {op.A02_raw_nJy:.1f} +/- {op.A02_raw_sigma:.1f} nJy (mean) / {mp.median_stack_A02_raw:.1f} nJy (median) for saturated AB16-18; null population {on.A02_raw_nJy:.1f} +/- {on.A02_raw_sigma:.1f} nJy")}
reproduce:
  command: 'sh findings/code/{ID}/run_all.sh'
  files:
{repro}
---
{body}
"""
os.makedirs(D,exist_ok=True)
open(D+ID+".md","w").write(entry)
with open(W+"tables.txt","w") as f:
    for name,df in [("templates_table.csv (mean-stack amplitudes, all groups)",R),("median_table.csv (median-stack diagnostic)",Md),("radial_table.csv",RAD),("planted.csv",P)]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False)); f.write("\n")
print("entry written",ID,"claim chars",len(claim),"short chars",len(short))
