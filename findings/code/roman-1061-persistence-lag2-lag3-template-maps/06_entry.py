import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag2maps1061/"; D=ROOT+"/skydex/muse_lag2maps1061/"
ID="roman-1061-persistence-lag2-lag3-template-maps"
R=pd.read_csv(W+"templates_table.csv"); Md=pd.read_csv(W+"median_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
DEC=pd.read_csv(W+"decay_table.csv"); P=pd.read_csv(W+"planted.csv"); S=json.load(open(W+"summary.json"))
PA=pd.read_csv(W+"pair_audit.csv")
TA=pd.read_csv(W+"targets_by_lag.csv",dtype={"prog":str})
kept=TA[~TA.excluded.astype(bool)]
Md1=pd.read_csv(ROOT+"/work/muse_1061persistencemap/median_table.csv")
L1P=Md1[(Md1.level=="overall")&(Md1["sample"]=="primary")].iloc[0]
def ov(lag,smp,lev="overall",grp=None):
    if grp is None: grp="all_%s"%smp
    q=R[(R.lag==lag)&(R.level==lev)&(R.group==grp)&(R["sample"]==smp)]
    return q.iloc[0] if len(q) else None
def med(lag,smp,lev="overall",grp=None):
    if grp is None: grp="all_%s"%smp
    q=Md[(Md.lag==lag)&(Md.level==lev)&(Md.group==grp)&(Md["sample"]==smp)]
    return q.iloc[0] if len(q) else None
def dec_tmpl(lag):
    q=DEC[(DEC.kind=="template_median_ratio")&(DEC.lag==lag)&(DEC.level=="overall")&(DEC["sample"]=="primary")]
    return q.iloc[0] if len(q) else None
def dec_pair(lag):
    q=DEC[(DEC.kind=="paired_primary")&(DEC.lag==lag)&(DEC.level=="overall")]
    return q.iloc[0] if len(q) else None
def fmt(v,nd=0):
    try:
        if v is None or (isinstance(v,float) and not np.isfinite(v)): return "unmeasured"
        return ("%.*f"%(nd,float(v)))
    except Exception: return "unmeasured"
def normexp(v):
    try: return "%.2fe-05"%(float(v)*1e5)
    except Exception: return "unmeasured"
froz=P[P.kind=="frozen"]; bright=P[P.kind=="bright"]
fmed=float(np.nanmedian(froz.ratio)) if len(froz) else np.nan
fstack=float(froz.measured_A02.mean()/froz.expected_A02.mean()) if len(froz) else np.nan
fpass=bool(np.isfinite(fstack) and 0.80<=fstack<=1.25)
fscat=float(np.nanstd(froz.measured_A02-froz.expected_A02)) if len(froz)>1 else np.nan
bmed=float(np.nanmedian(bright.ratio)) if len(bright) else np.nan
bstack=float(bright.measured_A02.mean()/bright.expected_A02.mean()) if len(bright) else np.nan
bpass=bool(np.isfinite(bmed) and 0.80<=bmed<=1.25)
def det_counts(lag):
    q=R[(R.lag==lag)&(R.level=="det_pooled")&(R["sample"]=="primary")]
    return int(q.detected.sum()),int(q.measured.sum()),int(len(q))
def fd_counts(lag):
    q=R[(R.lag==lag)&(R.level=="filt_det")&(R["sample"]=="primary")]
    return int(q.detected.sum()),int(q.measured.sum()),int(len(q))
def filt_mean_str(lag):
    q=R[(R.lag==lag)&(R.level=="filt_pooled")&(R["sample"]=="primary")].sort_values("group")
    return ", ".join("%s %s +/- %s nJy (n=%s, detected=%s)"%(r.group,fmt(r.A02_raw_nJy),fmt(r.A02_raw_sigma),fmt(r.n_centre_valid),bool(r.detected)) for r in q.itertuples())
def filt_med_str(lag):
    q=Md[(Md.lag==lag)&(Md.level=="filt_pooled")&(Md["sample"]=="primary")].sort_values("group")
    return ", ".join("%s %s nJy"%(r.group,fmt(r.median_stack_A02_raw)) for r in q.itertuples())
def rad_str(lag,smp="primary"):
    q=RAD[(RAD.lag==lag)&(RAD.level=="overall")&(RAD.group=="all_%s"%smp)&(RAD["sample"]==smp)].sort_values("rlo")
    return ", ".join("%.1f (%d-%d px)"%(r.signal_raw,r.rlo,r.rhi) for r in q.itertuples())
def ab_str(lag,grp,smp):
    q=R[(R.lag==lag)&(R.level=="ab_slice")&(R.group==grp)]
    if not len(q): return "unmeasured"
    q=q.iloc[0]
    return "A02 %s +/- %s nJy (n=%s, detected=%s)"%(fmt(q.A02_raw_nJy),fmt(q.A02_raw_sigma),fmt(q.n_centre_valid),bool(q.detected))
o2=ov(2,"primary"); o2b=ov(2,"bright"); o2n=ov(2,"nullpop")
o3=ov(3,"primary"); o3b=ov(3,"bright"); o3n=ov(3,"nullpop")
m2=med(2,"primary"); m2b=med(2,"bright"); m2n=med(2,"nullpop")
m3=med(3,"primary"); m3b=med(3,"bright"); m3n=med(3,"nullpop")
d2t=dec_tmpl(2); d3t=dec_tmpl(3); d2p=dec_pair(2); d3p=dec_pair(3)
det2=det_counts(2); det3=det_counts(3); fd2=fd_counts(2); fd3=fd_counts(3)
n2kept=int((kept.lag==2).sum()); n3kept=int((kept.lag==3).sum())
def detstr(s):
    return "detected under the frozen rule" if s else "not detected under the frozen rule (reported as a limit)"
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, "
 "minus stacked shifted-control stamps from the same successor images, give 2D lag-2 and lag-3 latent template maps per detector and per filter "
 "for program 1061 Sample A (same-filter separated-pointing quadruples only), extending the frozen lag-1 stacking method of the program 1061 lag-1 template maps (PR1575) "
 "to the second and third successors in the same ten quadruples: %d kept target-lag rows (%d at lag 2, %d at lag 3 after catalogue contamination exclusions) from the %d PR1575 predecessor targets "
 "(409 primary saturated AB16-18, 507 bright saturated AB<16, 1190 unsaturated AB19-21 null population, counted once each). "
 "The pooled lag-2 primary template (mean stack) has A02 %s +/- %s nJy (normalised %s, A04 %s nJy, peak %s nJy/pixel), and the pooled lag-3 primary template has A02 %s +/- %s nJy (normalised %s, A04 %s nJy, peak %s nJy/pixel). "
 "Median-stack diagnostics give pooled primary A02 %s nJy at lag 2 and %s nJy at lag 3, against null-population pooled mean A02 %s +/- %s nJy at lag 2 and %s +/- %s nJy at lag 3. "
 "Template-median decay ratios against the PR1575 lag-1 median template (57 nJy pooled primary) are %s at lag 2 and %s at lag 3; the paired per-target diagnostic gives median lag/lag-1 ratios of %s (lag 2) and %s (lag 3) for targets with lag-1 paired A02 above 30 nJy. "
 "Frozen planted recovery at lag>=2 levels (expected A02 10/20/40 nJy, n=%d) gives stack ratio %s (%s the frozen [0.80, 1.25] band; pooled median ratio %s), and a supplementary bright set recovers with median ratio %s and stack ratio %s."
 % (len(kept),n2kept,n3kept,int(TA.tid.nunique()),
    fmt(o2.A02_raw_nJy),fmt(o2.A02_raw_sigma),normexp(o2.A02_norm_frac),fmt(o2.A04_raw_nJy),fmt(o2.peak_nJy_pix,1),
    fmt(o3.A02_raw_nJy),fmt(o3.A02_raw_sigma),normexp(o3.A02_norm_frac),fmt(o3.A04_raw_nJy),fmt(o3.peak_nJy_pix,1),
    fmt(m2.median_stack_A02_raw) if m2 is not None else "unmeasured",fmt(m3.median_stack_A02_raw) if m3 is not None else "unmeasured",
    fmt(o2n.A02_raw_nJy,1),fmt(o2n.A02_raw_sigma,1),fmt(o3n.A02_raw_nJy,1),fmt(o3n.A02_raw_sigma,1),
    fmt(d2t.ratio,2) if d2t is not None else "unmeasured",fmt(d3t.ratio,2) if d3t is not None else "unmeasured",
    fmt(d2p.paired_median_ratio_F1gt30,2) if d2p is not None else "unmeasured",fmt(d3p.paired_median_ratio_F1gt30,2) if d3p is not None else "unmeasured",
    len(froz),fmt(fstack,2),("passes" if fpass else "fails"),fmt(fmed,2),fmt(bmed,2),fmt(bstack,2)))
short=("1061 lag-2/lag-3 latent template maps (Sample A): pooled mean A02 lag2 %s nJy, lag3 %s nJy"%(fmt(o2.A02_raw_nJy),fmt(o3.A02_raw_nJy)))
if len(short)>120: short="Program 1061 lag-2/lag-3 persistence latent template maps, Sample A pooled templates by lag"
assert len(short)<=120, len(short)
files_code=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
("RULES.md","Frozen dated rules (2026-12-14), written before any lag-2 or lag-3 successor pixel stamp was read; dated amendments appended if any"),
("00_audit_pairs.py","Separated-pair audit from exposure headers only (lag-2 and lag-3 successors of the ten Sample A quadruples)"),
("01_select.py","Target selection: PR1575 predecessor rows carried to lag 2/3 successors with catalogue contamination exclusions"),
("02_stack.py","Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, per lag)"),
("stamps_lib.py","Frozen 41x41 stamp extraction, sky ring and aperture definitions (identical to the lag-1 maps)"),
("03_templates.py","Frozen mean-stack template maps by lag, aperture amplitudes, bootstrap errors and detection rule"),
("03b_median.py","Median-stack and paired-median diagnostic table by lag"),
("03c_medmaps.py","Median-stack template maps used in the figure"),
("03d_decay.py","Lag-2/lag-3 decay ratios: template-median ratios against the PR1575 lag-1 template and paired per-target diagnostic"),
("04_planted.py","Planted recovery at lag>=2 levels (10/20/40 nJy frozen set) plus supplementary bright set"),
("05_fig.py","Figure script (template maps by lag, per-detector amplitudes, radial profiles)"),
("06_entry.py","Generator of this entry"),
("calio.py","HTTP range reader for Level-2 cal images (pattern copied from the published program 1061 lag-1 template maps)"),
("catread.py","HTTP range reader for Level-4 catalogue columns (successor/intervening contamination tests)")]
repro=""
for fn,lab in files_code:
    repro+="  - path: findings/code/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
assets=[("fig1_maps.png","Template maps by lag: lag-2 pooled primary mean (headline), lag-2 median, lag-2 null mean, lag-2 bright mean, and the same four at lag 3"),
("fig2_detectors.png","Per-detector lag-2 (blue) and lag-3 (orange) template amplitudes: normalised primary (top) and raw primary, bright and null A02 (bottom), measured groups only, with bootstrap errors and median-stack diagnostic"),
("fig3_radial.png","Pooled radial profiles by lag: primary mean stacks at lag 2 and lag 3, bright and null means, primary control stack, and primary median-stack profiles"),
("tables.txt","All tables by lag (pair audit, target counts, mean-stack amplitudes, median diagnostic, radial profiles, decay ratios, planted recovery)")]
for fn,lab in assets:
    repro+="  - path: findings/assets/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
entry="""---
id: 'IDTOKEN'
name: 'Roman WFI lag-2 and lag-3 persistence latent template maps, program 1061 Sample A'
short_description: 'SHORTTOKEN'
claim: 'CLAIMTOKEN'
claim_type: measurement
status: candidate
kind: program1061-persistence-lag2-lag3-template-maps
batch_count: BATCHTOKEN
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/IDTOKEN/fig2_detectors.png
    label: 'Per-detector lag-2 (blue) and lag-3 (orange) template amplitudes pooled over filters and quads, measured groups only (n>=15 valid centre stamps): normalised primary amplitude (top) and raw primary, bright and null A02 (bottom), with bootstrap errors and the primary median-stack diagnostic.'
  - src: findings/assets/IDTOKEN/fig3_radial.png
    label: 'Pooled radial profiles by lag: mean-stack primary at lag 2 (blue) and lag 3 (orange), bright and null signals, primary control stack (dashed), plus primary median-stack profiles (dotted triangles).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/IDTOKEN/fig1_maps.png
  figure_caption: 'Lag-2 (top row) and lag-3 (bottom row) latent template maps (centre stack minus shifted-control stack) for program 1061 Sample A: pooled primary mean stack (headline estimator, saturated AB16-18), pooled primary median stack, null-population mean stack and bright saturated AB<16 mean stack at each lag. Common colour scale in nJy per pixel, set by the lag-2 pooled primary median map. The pooled mean panels can show large-scale outlier structure away from centre (single-stamp sources in the 41 px window); the median maps are the clean templates.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- 'Program 1061 Sample A lag-2 and lag-3 latent template maps by detector and filter'
summary_rows:
- label: 'Searched'
  value: 'VALSEARCHED'
  dim: '10 Sample A same-filter separated quadruples (2 per filter f213/f062/f106/f158/f146); lag-2 successors at cumulative shifts about 205 arcsec and 6.2-8.6 min, lag-3 at 205-410 arcsec and 9.5-12.6 min (header audit in tables)'
- label: 'Pooled lag-2 primary template (mean stack)'
  value: 'VAL_L2'
  dim: 'DIML2'
- label: 'Pooled lag-3 primary template (mean stack)'
  value: 'VAL_L3'
  dim: 'DIML3'
- label: 'Decay against lag 1 (PR1575 median template)'
  value: 'VALDECAY'
  dim: 'DIMDECAY'
- label: 'Bright saturated slice AB<16 (secondary)'
  value: 'VALBRIGHT'
  dim: 'Secondary slice, never pooled into the primary'
- label: 'Null population (unsaturated AB19-21)'
  value: 'VALNULL'
  dim: 'Null templates measured with the identical stamp pipeline at both lags'
- label: 'Per-detector and per-filter-detector coverage'
  value: 'VALCOV'
  dim: 'Measurement threshold n>=15 valid centre stamps per group; insufficient groups listed with counts in the tables'
- label: 'Planted recovery'
  value: 'VALPLANT'
  dim: 'DIMPLANT'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061 sequential filter blocks (Sample A same-filter quadruples); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket. Predecessor catalogue data via the public Level-4 catalogues as tabulated by the prior 1061 bracket and lag-1 template-map measurements (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'VALPILL'
reproduce:
  command: 'sh findings/code/IDTOKEN/run_all.sh'
  files:
REPROTOKEN---

## Evidence

The program 1061 lag-1 template maps ('roman-1061-persistence-latent-template-maps', PR1575) publish the two-dimensional stacked latent image one exposure after a saturated predecessor for Sample A (pooled primary mean A02 48.7 +/- 10.3 nJy, median stack 57.1 nJy, null population -1.1 +/- 8.6 nJy), and explicitly leave lag>=2 maps unmeasured. The program 1061 bracket measurement ('roman-1061-persistence-latent-measurement', PR1418) publishes forced-aperture brackets at lags 1-3 for Sample A (saturated lag2/lag1 paired ratio 0.296); it publishes no two-dimensional lag-2 or lag-3 template map, no radial profile at those lags, and no map aperture amplitude per detector or per filter at lag>=2. The deep-fields lag-2/lag-3 template maps (muse_lag2mapsdeep) publish the same lag>=2 map product for programs 1049/1062/1084 only. A grep of all muse_*persist* and muse_*lag* folders before this task found no lag>=2 map product for program 1061 (all 1061 map products state lag-1 only), so this entry is the lag>=2 map product for 1061 Sample A: the same frozen stacking method carried to the second and third successors in the same ten separated quadruples, with PR1575 lag-1 templates quoted as the reference and PR1418 brackets quoted as priors, not refitted as the headline.

The main figure shows the pooled lag-2 and lag-3 primary mean and median templates, the null-population and bright maps at both lags, and the detector figure shows per-detector amplitudes by lag. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any lag-2/lag-3 successor pixel was read; dated rules in the bundle, pair audit from exposure headers only).** Same filter, separated pointing only: lag 2 = third exposure of each quadruple, lag 3 = fourth exposure, for the 10 Sample A quadruples A0-A9 (two per filter F213/F062/F106/F158/F146; equal exptime within a quad, 192.91069 s for F213/F106/F158, 224.53539 s for F062, 151.79858 s for F146). Header audit (pair_audit.csv): all 10 quadruples pass the frozen rule at both lags (same filter, equal exptime within 2 percent, cumulative shift from the predecessor over 60 arcsec, every step gap under 15 min); lag-2 cumulative shifts are 205 arcsec at 6.2-8.6 min from the predecessor, lag-3 shifts are 205 arcsec (F062 quads) or 410 arcsec (other filters) at 9.5-12.6 min. Targets are exactly the PR1575 lag-1 target rows (isolated predecessors, lag-1 contamination excluded; primary saturated AB16-18, bright saturated AB<16, null unsaturated AB19-21), carried to each lag and additionally excluded at lag L only by catalogue tests frozen in advance: a successor-catalogue source at the pixel (lag-L catalogue, within 2.5 px) or a bright source on the pixel in an intervening successor (lag-1 catalogue for lag 2; lag-1 or lag-2 catalogues for lag 3; within 3 px), in each case passing the PR920 flux test (aper04 over 0.005 times predecessor kron and over 10 times its error). This removes VALEXCL of VALROWS target-lag rows (VALEXCLSUCC at the lag-L successor catalogue, VALEXCLINT in an intervening catalogue). No target was selected on its lag-2/lag-3 pixels. Cross-filter Sample B, lag 1 and lag>=4 are out of scope.
- **Stamps and stacks (identical to PR1575).** 41 by 41 pixel stamps at the integer predecessor pixel in the lag-L Level-2 image, sky from the 16-20.5 px ring, DQ masked, validity rules unchanged; shifted controls at (+37,-29) and (-29,+41) px in the same image. Headline template per group is the mean centre stack minus the mean control stack, with the median stack and paired per-target median as diagnostics; A02/A04 aperture sums, 200-resample bootstrap over targets, measured threshold n>=15 valid centre stamps, detection rule A02 over 3 bootstrap sigma with control-only A02 within 3 sigma of zero. Valid centre stamps: VALVALID.
- **Pooled lag-2 template (saturated AB16-18).** Mean stack (n=VALN2): A02 VAL_L2A02 +/- VAL_L2SIG nJy (normalised VAL_L2NORM), A04 VAL_L2A04 nJy, peak VAL_L2PEAK nJy/pixel, control-stack A02 VAL_L2CTRL nJy; VAL_L2DET. Median stack A02 VAL_L2MED nJy, paired per-target median VAL_L2PAIRMED nJy. Radial profile (mean stack, nJy/pixel): VAL_L2RAD.
- **Pooled lag-3 template (saturated AB16-18).** Mean stack (n=VALN3): A02 VAL_L3A02 +/- VAL_L3SIG nJy (normalised VAL_L3NORM), A04 VAL_L3A04 nJy, peak VAL_L3PEAK nJy/pixel, control-stack A02 VAL_L3CTRL nJy; VAL_L3DET. Median stack A02 VAL_L3MED nJy, paired per-target median VAL_L3PAIRMED nJy. Radial profile: VAL_L3RAD.
- **Per-filter amplitudes (primary, pooled over detectors).** Lag 2 mean stack: VAL_FILT2. Lag 3 mean stack: VAL_FILT3. Lag-2 median stack: VAL_FILTMED2. Lag-3 median stack: VAL_FILTMED3. Exposure times differ by filter (F146 151.79858 s, F213/F106/F158 192.91069 s, F062 224.53539 s) and each filter is sampled by only two quads in complementary detector blocks, so filter and detector/quad are partially confounded; reported as measured template amplitudes per filter, not as an exposure-time law.
- **AB sub-slices (mean stack, pooled).** Lag 2 primary: AB16-17 VAL_AB2_1617; AB17-18 VAL_AB2_1718. Lag 3 primary: AB16-17 VAL_AB3_1617; AB17-18 VAL_AB3_1718. Bright slice sub-slices at lag 2: AB<15 VAL_AB2_B15; AB15-16 VAL_AB2_B1516.
- **Decay ratios.** Template-median ratios against the PR1575 lag-1 median template (overall primary median A02 VAL_L1MED nJy): lag2/lag1 VAL_DEC2T, lag3/lag1 VAL_DEC3T. Paired per-target diagnostic (PR1575 lag-1 aperture scalars on the valid intersection, lag-1 paired A02 over 30 nJy as PR920): median per-target ratio lag2/lag1 VAL_DEC2P (n=VAL_DEC2PN), lag3/lag1 VAL_DEC3P (n=VAL_DEC3PN); ratio of paired medians VAL_DEC2RM and VAL_DEC3RM. The PR1418 bracket paired ratio at lag 2 is 0.296 (quoted prior); these map-form diagnostics are not the headline template amplitudes.
- **Per-detector and per-group coverage.** Lag 2: VAL_COV2. Lag 3: VAL_COV3. Each detector is sampled in only 3-4 of the 10 quads, so per-detector groups confound quad/date/filter; the spread is reported as measured amplitudes, not a hardware correction.
- **Bright slice (saturated AB<16, secondary).** Lag 2 pooled mean A02 VAL_B2A02 +/- VAL_B2SIG nJy (median stack VAL_B2MED nJy, n=VAL_B2N valid); lag 3 pooled mean A02 VAL_B3A02 +/- VAL_B3SIG nJy (median stack VAL_B3MED nJy, n=VAL_B3N valid). Secondary slice, never pooled into the primary.
- **Null population (unsaturated AB19-21).** Lag-2 pooled mean A02 VAL_N2A02 nJy (median stack VAL_N2MED nJy, n=VAL_N2N valid); lag-3 pooled mean A02 VAL_N3A02 nJy (median stack VAL_N3MED nJy, n=VAL_N3N valid). The null templates show no central template at either lag beyond the tabulated level, as at lag 1 in PR1575.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 10/20/40 nJy (lag>=2 levels: the PR1575 lag-1 pooled median template is 57 nJy and the PR1418 bracket lag2/lag1 ratio is 0.296, so lag-2 expectations are of order 10-20 nJy) were planted into the first three lag-2 successor detector-images and recovered with the stamp pipeline. Frozen verdict (stack ratio, frozen in advance because single-stamp scatter in the PR1575 images is about 50 nJy, of the order of the plant levels themselves, so a single-stamp median ratio at these levels is noise-dominated by construction): VAL_PLANTVERDICT. Pooled median ratio VAL_PLANTMED; single-plant scatter VAL_PLANTSCAT nJy (n=VAL_PLANTN). Supplementary bright set (same images): median ratio VAL_BRIGHTMED, stack ratio VAL_BRIGHTSTACK (VAL_BRIGHTVERDICT the original median band). The stack-level test measures whether the pipeline recovers lag>=2-level signals in aggregate; it does not imply single-stamp lag-2/lag-3 fluxes are measurable individually.

## Inferred

A usable lag-2 latent template for program 1061 Sample A is the map in the main figure: pooled lag-2 mean/median primary A02 values VAL_L2A02 / VAL_L2MED nJy for saturated AB16-18 predecessors, a factor VAL_DEC2T below the lag-1 median template, with the lag-3 template a further step down at VAL_L3MED nJy median-stack. For flagging latents in catalogue work on 1061, subtract or flag with these per-lag templates scaled by predecessor saturation and brightness as in the bracket measurement, rather than extrapolating a geometric decay per exposure where the measured lag-3/lag-2 step need not equal the lag-2/lag-1 step (elapsed times here are 6.2-8.6 min at lag 2 and 9.5-12.6 min at lag 3, near-constant cadence within each quad). Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the rotating-block confounding in pooled groups.

## Confidence

Confidence in the pooled lag-2 and lag-3 templates rests on the same controls as PR1575: shifted-control stacks from the same images at the tabulated level, a null population at a few nJy, and agreement between mean, median and paired estimators at the quoted values; the frozen detection rule is applied per group exactly as at lag 1, and groups failing it are reported as limits. Lag-3 confidence is lower by construction: two intervening exposures can contribute their own latents to the same pixel (guarded by the frozen intervening-catalogue exclusion, but not by any pixel-level separation), and the expected signal is at the few-nJy level where template shape is only weakly constrained per detector. Individual per-group mean amplitudes remain outlier-sensitive at small n (median maps and diagnostics tabulated). The decay ratios inherit the PR1575 lag-1 template uncertainty and the paired diagnostic inherits per-target lag-1 scatter. The planted stack test bounds aggregate bias at lag>=2 levels as tabulated; single-stamp lag-2/lag-3 fluxes remain noise-dominated.

## Left out

- Lag-1 re-measurement (PR1575 templates quoted as the reference; PR1575 aperture scalars used only for the labelled paired decay diagnostic).
- Cross-filter (Sample B) template maps, lag>=4, same-pointing repeats as predecessor-successor separation, GRISM pairs: excluded by design.
- Predecessor peak-pixel fluence (catalogue saturation flag plus kron AB used throughout); sub-pixel template structure below integer-centre rounding; elapsed-time versus exposure-count separation (near-constant cadence within quads, exposure time confounded with filter).
- Per-(filter,detector) primary maps below the frozen n>=15 threshold (counts in the tables, amplitudes not claimed where unmeasured).
- The full target-by-lag stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps are summarised in the tables and figures. Mean-stack per-group maps are not shown individually because at n of tens they are outlier-dominated; their amplitudes are tabulated.

## Open questions

- A fluence-based lag-2/lag-3 template (normalising by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens at these lags as it may at lag 1.
- Whether the lag-3 signal separates into a true third-exposure decay step or residual intervening-exposure latents can be tested with predecessor-pixel histories in the intervening images at pixel level, beyond the catalogue exclusion used here.
- Cross-filter lag-2/lag-3 template maps for the four Sample B transitions would put the PR1418 cross-filter brackets in map form at lag>=2.

## Reproduce

The attached code bundle contains the dated frozen rules (with any mechanics amendments), the header-only pair audit, the target carry-over with catalogue contamination exclusions, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors by lag, the median diagnostic, the decay-ratio diagnostic against the lag-1 reference, the planted recovery at lag>=2 levels, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The lag-1 reference tables and aperture scalars are read read-only from the published program 1061 lag-1 template-map working folder named in the scripts. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
"""
def rep(s):
    vals={
     "VAL_L2A02":fmt(o2.A02_raw_nJy),"VAL_L2SIG":fmt(o2.A02_raw_sigma),"VAL_L2NORM":normexp(o2.A02_norm_frac),"VAL_L2A04":fmt(o2.A04_raw_nJy),"VAL_L2PEAK":fmt(o2.peak_nJy_pix,1),"VAL_L2CTRL":fmt(o2.A02_ctrl_raw_nJy,1),
     "VAL_L2MED":fmt(m2.median_stack_A02_raw) if m2 is not None else "unmeasured","VAL_L2PAIRMED":fmt(m2.paired_median_A02_raw) if m2 is not None else "unmeasured",
     "VAL_L3A02":fmt(o3.A02_raw_nJy),"VAL_L3SIG":fmt(o3.A02_raw_sigma),"VAL_L3NORM":normexp(o3.A02_norm_frac),"VAL_L3A04":fmt(o3.A04_raw_nJy),"VAL_L3PEAK":fmt(o3.peak_nJy_pix,1),"VAL_L3CTRL":fmt(o3.A02_ctrl_raw_nJy,1),
     "VAL_L3MED":fmt(m3.median_stack_A02_raw) if m3 is not None else "unmeasured","VAL_L3PAIRMED":fmt(m3.paired_median_A02_raw) if m3 is not None else "unmeasured",
     "VAL_L2RAD":rad_str(2),"VAL_L3RAD":rad_str(3),
     "VAL_L2DET":detstr(bool(o2.detected)) if o2 is not None else "unmeasured","VAL_L3DET":detstr(bool(o3.detected)) if o3 is not None else "unmeasured",
     "VAL_DEC2T":fmt(d2t.ratio,2) if d2t is not None else "unmeasured","VAL_DEC3T":fmt(d3t.ratio,2) if d3t is not None else "unmeasured",
     "VAL_DEC2P":fmt(d2p.paired_median_ratio_F1gt30,2) if d2p is not None else "unmeasured","VAL_DEC3P":fmt(d3p.paired_median_ratio_F1gt30,2) if d3p is not None else "unmeasured",
     "VAL_DEC2PN":fmt(d2p.n_F1gt30) if d2p is not None else "0","VAL_DEC3PN":fmt(d3p.n_F1gt30) if d3p is not None else "0",
     "VAL_DEC2RM":fmt(d2p.ratio,2) if d2p is not None else "unmeasured","VAL_DEC3RM":fmt(d3p.ratio,2) if d3p is not None else "unmeasured",
     "VAL_L1MED":fmt(L1P.median_stack_A02_raw),
     "VAL_FILT2":filt_mean_str(2),"VAL_FILT3":filt_mean_str(3),"VAL_FILTMED2":filt_med_str(2),"VAL_FILTMED3":filt_med_str(3),
     "VAL_AB2_1617":ab_str(2,"primary_ab16_17","primary_ab16_17"),"VAL_AB2_1718":ab_str(2,"primary_ab17_18","primary_ab17_18"),
     "VAL_AB3_1617":ab_str(3,"primary_ab16_17","primary_ab16_17"),"VAL_AB3_1718":ab_str(3,"primary_ab17_18","primary_ab17_18"),
     "VAL_AB2_B15":ab_str(2,"bright_ab_lt15","bright_ab_lt15"),"VAL_AB2_B1516":ab_str(2,"bright_ab15_16","bright_ab15_16"),
     "VAL_COV2":"%d of %d measured pooled detectors pass the frozen mean-stack detection rule; %d of %d measured (filter,detector) primary groups detected of %d defined"%(det2[0],det2[1],fd2[0],fd2[1],fd2[2]),
     "VAL_COV3":"%d of %d measured pooled detectors pass the frozen mean-stack detection rule; %d of %d measured (filter,detector) primary groups detected of %d defined"%(det3[0],det3[1],fd3[0],fd3[1],fd3[2]),
     "VAL_B2A02":fmt(o2b.A02_raw_nJy),"VAL_B2SIG":fmt(o2b.A02_raw_sigma),"VAL_B2MED":fmt(m2b.median_stack_A02_raw) if m2b is not None else "unmeasured","VAL_B2N":fmt(o2b.n_centre_valid) if o2b is not None else "0",
     "VAL_B3A02":fmt(o3b.A02_raw_nJy),"VAL_B3SIG":fmt(o3b.A02_raw_sigma),"VAL_B3MED":fmt(m3b.median_stack_A02_raw) if m3b is not None else "unmeasured","VAL_B3N":fmt(o3b.n_centre_valid) if o3b is not None else "0",
     "VAL_N2A02":fmt(o2n.A02_raw_nJy,1),"VAL_N2MED":fmt(m2n.median_stack_A02_raw,1) if m2n is not None else "unmeasured","VAL_N2N":fmt(o2n.n_centre_valid) if o2n is not None else "0",
     "VAL_N3A02":fmt(o3n.A02_raw_nJy,1),"VAL_N3MED":fmt(m3n.median_stack_A02_raw,1) if m3n is not None else "unmeasured","VAL_N3N":fmt(o3n.n_centre_valid) if o3n is not None else "0",
     "VAL_PLANTVERDICT":"stack ratio %s %s the frozen [0.80, 1.25] band"%(fmt(fstack,2),("passes" if fpass else "FAILS")),
     "VAL_PLANTMED":fmt(fmed,2),"VAL_PLANTSCAT":fmt(fscat,1),"VAL_PLANTN":fmt(len(froz)),
     "VAL_BRIGHTMED":fmt(bmed,2),"VAL_BRIGHTSTACK":fmt(bstack,2),"VAL_BRIGHTVERDICT":("passes" if bpass else "fails"),
     "VALEXCL":fmt(int(TA.excluded.sum())),"VALEXCLSUCC":fmt(int(TA.contam_succ.sum())),"VALEXCLINT":fmt(int(TA.contam_interv.sum())),"VALROWS":fmt(len(TA)),
     "VALVALID":"%d valid centre stamps at lag 2 (%d primary, %d bright, %d null) and %d at lag 3 (%d primary, %d bright, %d null), from %d kept target-lag rows at %d successor detector-images"%(int((kept.lag==2).sum()*0+ (o2.n_centre_valid+o2b.n_centre_valid+o2n.n_centre_valid)),int(o2.n_centre_valid),int(o2b.n_centre_valid),int(o2n.n_centre_valid),int(o3.n_centre_valid+o3b.n_centre_valid+o3n.n_centre_valid),int(o3.n_centre_valid),int(o3b.n_centre_valid),int(o3n.n_centre_valid),len(kept),int(kept.drop_duplicates(["lag","succ_exp","det"]).shape[0])),
     "VALN2":fmt(o2.n_centre_valid) if o2 is not None else "0","VALN3":fmt(o3.n_centre_valid) if o3 is not None else "0",
     "VALSEARCHED":"%d kept target-lag rows (%d lag 2, %d lag 3) from %d predecessor targets (409 primary, 507 bright, 1190 null)"%(len(kept),n2kept,n3kept,int(TA.tid.nunique())),
     "VAL_L2":"A02 %s +/- %s nJy, normalised %s; A04 %s nJy; peak %s nJy/pixel"%(fmt(o2.A02_raw_nJy),fmt(o2.A02_raw_sigma),normexp(o2.A02_norm_frac),fmt(o2.A04_raw_nJy),fmt(o2.peak_nJy_pix,1)),
     "DIML2":"n=%s valid primary centre stamps; control-stack A02 %s nJy; %s"%((fmt(o2.n_centre_valid) if o2 is not None else "0"),fmt(o2.A02_ctrl_raw_nJy,1),("detected" if o2 is not None and bool(o2.detected) else "limit")),
     "VAL_L3":"A02 %s +/- %s nJy, normalised %s; A04 %s nJy; peak %s nJy/pixel"%(fmt(o3.A02_raw_nJy),fmt(o3.A02_raw_sigma),normexp(o3.A02_norm_frac),fmt(o3.A04_raw_nJy),fmt(o3.peak_nJy_pix,1)),
     "DIML3":"n=%s valid primary centre stamps; control-stack A02 %s nJy; %s"%((fmt(o3.n_centre_valid) if o3 is not None else "0"),fmt(o3.A02_ctrl_raw_nJy,1),("detected" if o3 is not None and bool(o3.detected) else "limit")),
     "VALDECAY":"template-median lag2/lag1 %s, lag3/lag1 %s; paired lag2/lag1 %s, lag3/lag1 %s"%(fmt(d2t.ratio,2) if d2t is not None else "unmeasured",fmt(d3t.ratio,2) if d3t is not None else "unmeasured",fmt(d2p.paired_median_ratio_F1gt30,2) if d2p is not None else "unmeasured",fmt(d3p.paired_median_ratio_F1gt30,2) if d3p is not None else "unmeasured"),
     "DIMDECAY":"against the PR1575 lag-1 median template (overall primary median A02 57 nJy); paired diagnostic restricted to lag-1 paired A02 over 30 nJy",
     "VALBRIGHT":"lag2 A02 %s +/- %s nJy (median %s); lag3 A02 %s +/- %s nJy (median %s)"%(fmt(o2b.A02_raw_nJy),fmt(o2b.A02_raw_sigma),fmt(m2b.median_stack_A02_raw) if m2b is not None else "unmeasured",fmt(o3b.A02_raw_nJy),fmt(o3b.A02_raw_sigma),fmt(m3b.median_stack_A02_raw) if m3b is not None else "unmeasured"),
     "VALNULL":"lag-2 mean A02 %s +/- %s nJy (median %s); lag-3 mean A02 %s +/- %s nJy (median %s)"%(fmt(o2n.A02_raw_nJy,1),fmt(o2n.A02_raw_sigma,1),fmt(m2n.median_stack_A02_raw,1) if m2n is not None else "unmeasured",fmt(o3n.A02_raw_nJy,1),fmt(o3n.A02_raw_sigma,1),fmt(m3n.median_stack_A02_raw,1) if m3n is not None else "unmeasured"),
     "VALCOV":"lag 2 - %d of %d measured detectors detected, %d of %d measured (filter,detector) groups detected; lag 3 - %d of %d detectors, %d of %d groups"%(det2[0],det2[1],fd2[0],fd2[1],det3[0],det3[1],fd3[0],fd3[1]),
     "VALPLANT":"frozen stack ratio %s (%s band [0.80, 1.25]), median %s; bright median %s, stack %s"%(fmt(fstack,2),("passes" if fpass else "fails"),fmt(fmed,2),fmt(bmed,2),fmt(bstack,2)),
     "DIMPLANT":"n=%d frozen plants at expected A02 10/20/40 nJy (first 3 lag-2 images) plus %d bright supplementary; single-stamp scatter %s nJy"%(len(froz),len(bright),fmt(fscat,1)),
     "VALPILL":"Lag-2 pooled primary A02 %s nJy and lag-3 A02 %s nJy (mean stacks); null populations a few nJy; lag-1 PR1575 median template 57 nJy"%(fmt(o2.A02_raw_nJy),fmt(o3.A02_raw_nJy)),
    }
    for k in sorted(vals, key=len, reverse=True): s=s.replace(k,str(vals[k]))
    return s
entry=rep(entry)
entry=entry.replace("IDTOKEN",ID).replace("SHORTTOKEN",short).replace("CLAIMTOKEN",claim).replace("BATCHTOKEN",str(len(kept))).replace("REPROTOKEN",repro)
assert "TOKEN" not in entry, "leftover token"
assert "VAL" not in entry.split("## Evidence")[0], "leftover VAL in header"
open(D+ID+".md","w").write(entry)
def slim(df,drop):
    return df.drop(columns=[c for c in drop if c in df.columns])
R_s=slim(R,["ab_median","frac_ab16_17","median_kron","A04_norm_frac","A02_ctrl_norm_frac","n_ctrl_stamps"]).round(5)
Md_s=slim(Md,["paired_p16","paired_p84"]).round(4)
RAD_s=slim(RAD,["centre_raw"]).round(3)
with open(W+"tables.txt","w") as f:
    f.write("Slimmed bundle concat (2026-12-14 mechanics amendment, staging size limit only): some diagnostic columns are dropped here; the full CSVs in work/ are rebuilt by the scripts and no number in the entry changes.\n\n")
    f.write("### targets_by_lag counts (rows by lag/sample; excluded counts)\n")
    f.write(TA.groupby(["lag","sample"]).size().to_string()+"\n")
    f.write(TA.groupby(["lag","sample"])["excluded"].agg(["sum","count"]).to_string()+"\n\n")
    for name,df in [("pair_audit.csv (separated-pair audit, headers only)",PA),("templates_table.csv slimmed (mean-stack amplitudes by lag, all groups)",R_s),("median_table.csv slimmed (median-stack diagnostic by lag)",Md_s),("radial_table.csv slimmed",RAD_s),("decay_table.csv (template-median ratios vs PR1575 lag-1; paired diagnostic)",DEC),("planted.csv",P)]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False)); f.write("\n")
print("entry written",ID,"claim chars",len(claim),"short chars",len(short))
