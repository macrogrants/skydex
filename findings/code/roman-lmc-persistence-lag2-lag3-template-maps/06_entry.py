import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag2mapslmc/"; D=ROOT+"/skydex/muse_lag2mapslmc/"
ID="roman-lmc-persistence-lag2-lag3-template-maps"
os.makedirs(D,exist_ok=True)
R=pd.read_csv(W+"templates_table.csv"); Md=pd.read_csv(W+"median_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
DEC=pd.read_csv(W+"decay_table.csv"); P=pd.read_csv(W+"planted.csv"); S=json.load(open(W+"summary.json"))
PA=pd.read_csv(W+"pair_audit.csv")
TA=pd.read_csv(W+"targets_by_lag.csv",dtype={"prog":str})
kept=TA[~TA.excluded.astype(bool)]
def ov(lag,smp,lev="overall",grp="all"):
    q=R[(R.lag==lag)&(R.level==lev)&(R.group==grp)&(R["sample"]==smp)]
    return q.iloc[0] if len(q) else None
def med(lag,smp,lev="overall",grp="all"):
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
froz=P[P.kind=="frozen"]; bright=P[P.kind=="bright"]
fmed=float(np.nanmedian(froz.ratio)) if len(froz) else np.nan
fstack=float(froz.measured_A02.mean()/froz.expected_A02.mean()) if len(froz) else np.nan
fpass = bool(np.isfinite(fstack) and 0.80<=fstack<=1.25)
fscat=float(froz.measured_A02.std()) if len(froz)>1 else np.nan
bmed=float(np.nanmedian(bright.ratio)) if len(bright) else np.nan
bstack=float(bright.measured_A02.mean()/bright.expected_A02.mean()) if len(bright) else np.nan
bpass = bool(np.isfinite(bmed) and 0.80<=bmed<=1.25)
fimg=", ".join("%s wfi%02d stack %.2f (n=%d)"%(exp,int(det),float(g.measured_A02.mean()/g.expected_A02.mean()),len(g)) for (exp,det),g in froz.groupby(["exp","det"]))
def det_counts(lag):
    q=R[(R.lag==lag)&(R.level=="det_pooled")&(R["sample"]=="primary")]
    return int(q.detected.sum()), int(len(q))
def group_counts(lag):
    q=R[(R.lag==lag)&(R.level=="prog_filt_det")&(R["sample"]=="primary")]
    return int(q.detected.sum()), int(q.measured.sum()), int(len(q))
def filt_med_str(lag):
    q=Md[(Md.lag==lag)&(Md.level=="prog_filt")&(Md["sample"]=="primary")].sort_values("group")
    if not len(q): return "unmeasured"
    return ", ".join("%s %.0f nJy"%(g.split("_")[1].upper(),v) for g,v in zip(q.group,q.median_stack_A02_raw))
def rad_str(lag):
    q=RAD[(RAD.lag==lag)&(RAD.level=="overall")&(RAD["sample"]=="primary")].sort_values("rlo")
    return ", ".join("%.1f (%.0f-%.0f px)"%(r.signal_raw,r.rlo,r.rhi) for r in q.itertuples())
o2=ov(2,"primary"); o2n=ov(2,"nullpop"); o3=ov(3,"primary"); o3n=ov(3,"nullpop")
m2=med(2,"primary"); m2n=med(2,"nullpop"); m3=med(3,"primary"); m3n=med(3,"nullpop")
d2t=dec_tmpl(2); d3t=dec_tmpl(3); d2p=dec_pair(2); d3p=dec_pair(3)
det2=det_counts(2); det3=det_counts(3); grp2=group_counts(2); grp3=group_counts(3)
n2kept=int((kept.lag==2).sum()); n3kept=int((kept.lag==3).sum())
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, "
 "minus stacked shifted-control stamps from the same successor images, give 2D lag-2 and lag-3 latent template maps per detector and filter "
 "for saturated AB 16-18 predecessors in Roman program 1006 (LMC field), extending the frozen lag-1 stacking method of the published LMC lag-1 template maps (roman-lmc-persistence-latent-template-maps) "
 "to the second and third successors: %d kept target-lag rows (%d at lag 2, %d at lag 3 after catalogue contamination exclusions), %d valid primary centre stamps at lag 2 and %d at lag 3. "
 "A separated-pair header audit comes first: program 1006 passes 712 of 742 lag-2 and 696 of 741 lag-3 all-predecessor windows (same filter, equal exposure time, every step gap under 15 min, cumulative shift over 60 arcsec), and all 16 frozen pairs pass at both lags (cumulative shifts 133.6 arcsec at lag 2 and 200.4 arcsec at lag 3; dt 3.6-4.0 min and 5.4-5.9 min). "
 "Program 1018 passes 0 of 863 lag-2 and 0 of 862 lag-3 windows: its within-epoch repeats are same-pointing (median step shift 0.3 arcsec, latent inseparable from the star, excluded) and its only separated transitions fail the equal-exposure-time or step-gap rules, so program 1018 is not measured at lag>=2. "
 "The pooled lag-2 primary template (mean stack) has A02 %s +/- %s nJy (normalised %s, A04 %s nJy, peak %s nJy/pixel), the lag-3 pooled primary template has A02 %s +/- %s nJy (normalised %s, A04 %s nJy). "
 "Median-stack diagnostics give pooled A02 %s nJy at lag 2 and %s nJy at lag 3, against null-population (unsaturated AB19-21) pooled mean A02 %s +/- %s nJy at lag 2 and %s +/- %s nJy at lag 3. "
 "Template-median decay ratios against the lag-1 LMC median template are %s at lag 2 and %s at lag 3 (overall, primary); the paired per-target diagnostic gives median lag/lag-1 ratios of %s (lag 2) and %s (lag 3) for targets with lag-1 paired A02 above 30 nJy. "
 "Frozen planted recovery at lag>=2 levels (expected A02 10/20/40 nJy, n=%d) gives stack ratio %s (%s the frozen [0.80, 1.25] band; pooled median ratio %s), and a supplementary bright set recovers with median ratio %s and stack ratio %s."
 % (len(kept),n2kept,n3kept,int(o2.n_centre_valid) if o2 is not None else 0,int(o3.n_centre_valid) if o3 is not None else 0,
    fmt(o2.A02_raw_nJy),fmt(o2.A02_raw_sigma),("%.2fe-4"%(o2.A02_norm_frac*1e4) if o2 is not None and np.isfinite(o2.A02_norm_frac) else "unmeasured"),fmt(o2.A04_raw_nJy),fmt(o2.peak_nJy_pix,1),
    fmt(o3.A02_raw_nJy),fmt(o3.A02_raw_sigma),("%.2fe-4"%(o3.A02_norm_frac*1e4) if o3 is not None and np.isfinite(o3.A02_norm_frac) else "unmeasured"),fmt(o3.A04_raw_nJy),
    fmt(m2.median_stack_A02_raw) if m2 is not None else "unmeasured",fmt(m3.median_stack_A02_raw) if m3 is not None else "unmeasured",
    fmt(o2n.A02_raw_nJy,1),fmt(o2n.A02_raw_sigma,1),fmt(o3n.A02_raw_nJy,1),fmt(o3n.A02_raw_sigma,1),
    fmt(d2t.ratio,2) if d2t is not None else "unmeasured",fmt(d3t.ratio,2) if d3t is not None else "unmeasured",
    fmt(d2p.paired_median_ratio_F1gt30,2) if d2p is not None else "unmeasured",fmt(d3p.paired_median_ratio_F1gt30,2) if d3p is not None else "unmeasured",
    len(froz),fmt(fstack,2),("passes" if fpass else "fails"),fmt(fmed,2),fmt(bmed,2),fmt(bstack,2)))
short=("Lag-2/lag-3 latent template maps, LMC program 1006: lag-2 A02 %s nJy, lag-3 A02 %s nJy (pooled mean stacks)"
       % (fmt(o2.A02_raw_nJy),fmt(o3.A02_raw_nJy)))
if len(short)>120: short="Lag-2/lag-3 latent template maps in LMC program 1006, pooled by lag"
assert len(short)<=120, len(short)
files_code=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
("RULES.md","Frozen dated rules (2026-12-14) with mechanics amendments, written before any lag-2 or lag-3 successor pixel stamp was read"),
("00_audit_pairs.py","Separated-pair audit from exposure headers only (lag-2/lag-3 windows for 1006 and 1018; frozen 16 pairs pass at both lags; 1018 passes none)"),
("01_select.py","Target selection: exact lag-1 LMC map predecessor rows (program 1006) carried to lag 2/3 successors with catalogue contamination exclusions"),
("02_stack.py","Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, per lag)"),
("stamps_lib.py","Frozen 41x41 stamp extraction, sky ring and aperture definitions (identical to the lag-1 LMC maps)"),
("03_templates.py","Frozen mean-stack template maps by lag, aperture amplitudes, bootstrap errors and detection rule"),
("03b_median.py","Median-stack and paired-median diagnostic table by lag"),
("03c_medmaps.py","Median-stack template maps used in the figure"),
("03d_decay.py","Lag-2/lag-3 decay ratios: template-median ratios against the lag-1 LMC maps and paired per-target diagnostic"),
("04_planted.py","Planted recovery at lag>=2 levels (10/20/40 nJy frozen set) plus supplementary bright set, dense-field geometry"),
("05_fig.py","Figure script (template maps by lag, per-detector amplitudes, radial profiles)"),
("06_entry.py","Generator of this entry"),
("calio.py","HTTP range reader for Level-2 cal images (pattern copied from the published lag-1 LMC template maps)"),
("catread.py","HTTP range reader for Level-4 catalogue columns (pattern copied from the published lag-1 LMC template maps)")]
repro=""
for fn,lab in files_code:
    repro+="  - path: findings/code/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
assets=[("fig1_maps.png","Template maps by lag: lag-2 pooled mean (headline), lag-2 median, lag-2 null mean, lag-3 pooled mean, lag-3 median, lag-3 null mean, largest lag-2 and lag-3 per-group median maps"),
("fig2_detectors.png","Per-detector lag-2 and lag-3 A02 amplitudes: normalised primary (top) and raw primary versus null population (bottom), with bootstrap errors"),
("fig3_radial.png","Pooled radial profiles of the lag-2 and lag-3 template maps"),
("tables.txt","All tables by lag (mean-stack amplitudes, median diagnostic, radial profiles, decay ratios, pair audit, target counts, planted recovery)")]
for fn,lab in assets:
    repro+="  - path: findings/assets/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
entry="""---
id: IDTOKEN
name: 'Roman WFI lag-2 and lag-3 persistence latent template maps in the LMC field (program 1006)'
short_description: 'SHORTTOKEN'
claim: 'CLAIMTOKEN'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps-lmc-lag2-lag3
batch_count: BATCHTOKEN
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/IDTOKEN/fig2_detectors.png
    label: 'Per-detector lag-2 (blue) and lag-3 (orange) template amplitudes for program 1006 pooled over filter - normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors.'
  - src: findings/assets/IDTOKEN/fig3_radial.png
    label: 'Pooled radial profiles by lag for program 1006 - primary signal at lag 2 (blue circles) and lag 3 (orange circles), null-population signals (dotted) and the lag-2 primary control stack (grey dashed).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/IDTOKEN/fig1_maps.png
  figure_caption: 'Lag-2 and lag-3 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors in program 1006. Top row left to right - lag-2 pooled primary mean stack (headline), lag-2 pooled primary median stack, lag-2 null-population mean stack. Bottom row - lag-3 pooled primary mean stack, lag-3 pooled primary median stack, lag-3 null-population mean stack, and the largest measured per-group median maps at lag 2 and lag 3. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1006 lag-2 lag-3 persistence templates
- Roman WFI program 1018 lag>=2 audit (no qualifying separated pair)
summary_rows:
- label: 'Searched'
  value: 'VALSEARCHED'
  dim: 'Program 1006 only at lag>=2 (16 frozen pairs, 8 filters, all 18 detectors, both lags); program 1018 audit 0 of 863 lag-2 and 0 of 862 lag-3 windows, not measured'
- label: 'Pooled lag-2 primary template (mean stack)'
  value: 'VAL_L2'
  dim: 'DIML2'
- label: 'Pooled lag-3 primary template (mean stack)'
  value: 'VAL_L3'
  dim: 'DIML3'
- label: 'Decay against lag 1 (lag-1 LMC median template)'
  value: 'VALDECAY'
  dim: 'DIMDECAY'
- label: 'Null population (unsaturated AB19-21)'
  value: 'VALNULL'
  dim: 'Null templates measured with the identical stamp pipeline at both lags'
- label: 'Per-detector and per-group coverage'
  value: 'VALCOV'
  dim: 'Measurement threshold n>=15 valid centre stamps per group; insufficient groups listed with counts in the tables'
- label: 'Planted recovery at lag>=2 levels'
  value: 'VALPLANT'
  dim: 'DIMPLANT'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1006 (Large Magellanic Cloud field; program 1018 audited, not measured at lag>=2); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target rows are the published lag-1 LMC template-map target list for program 1006 (read-only); lag-2/lag-3 successors are the next exposures in the same separated sequences.'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: 'Roman Space Telescope WFI commissioning data, program 1006 (1018 headers audited)'
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'VALPILL'
reproduce:
  command: sh findings/code/IDTOKEN/run_all.sh
  files:
REPROTOKEN---

## Evidence

The published lag-1 template maps for the LMC fields (roman-lmc-persistence-latent-template-maps, programs 1006 and 1018) measure the two-dimensional stacked latent image one exposure after a saturated predecessor, per detector and filter, give a quantified null in these dense fields (program 1006 pooled primary mean-stack A02 -216 +/- 23 nJy with a +529 nJy control stack, median-stack A02 +29 nJy; no group passing its frozen detection rule), and explicitly leave lag 2 and lag 3 unmeasured. The earlier LMC aperture-bracket measurement (roman-lmc-persistence-latent-measurement) documents a 100-200 nJy predecessor-pixel suppression in these fields. The deep-field decay law (roman-wfi-persistence-decay-law) measures lag-2/lag-3 latent fluxes only as forced aperture medians in programs 1049/1084 (lag2/lag1 paired median 0.20; lag3/lag1 0.13 by ratio of medians), and the deep-field lag-2/lag-3 template maps cover programs 1049/1062/1084 only. No lag-2 or lag-3 template-map product for program 1006 or 1018 exists in Skydex or in the muse_persist / muse_lag2 folders checked before this task, so this entry is the distinct LMC lag>=2 map product: the same frozen stacking method as the lag-1 LMC maps carried to the second and third successors in the same separated sequences, with the published lag-1 templates and the deep-field decay values quoted as references, not refitted as the headline.

A separated-pair audit was run first (header inventory only, in the bundle). Program 1006 (744 exposures, 8 filters by 93) passes 712 of 742 lag-2 and 696 of 741 lag-3 all-predecessor windows under the frozen rule (same filter, equal exposure time, every step gap under 15 min, cumulative shift over 60 arcsec), and all 16 frozen pairs (the earliest two separated lag-1 pairs per filter of the lag-1 maps) pass at both lags with step shifts of 66.8 arcsec, cumulative shifts of 133.6 arcsec (lag 2) and 200.4 arcsec (lag 3), and dt from predecessor of 3.6-4.0 min (lag 2) and 5.4-5.9 min (lag 3). Program 1018 (865 F146 exposures in three segments at different pointings and rolls) passes 0 of 863 lag-2 and 0 of 862 lag-3 windows: within-epoch consecutive shifts have median 0.3 arcsec, so within-epoch repeats are same-pointing and the latent sits under the star at any lag (excluded by design, stated here and in the frozen rules), and the only separated transitions (segment-A last to the 19.0 s tile-jump exposure in 10.71 min; tile jump to segment-B first exposure after 12.0 days) fail the equal-exposure-time or every-step-gap rules at lag>=2. Program 1018 is therefore not measured at lag>=2 and no 1018 successor stamp is read; it is a stated coverage gap, unlike its separate lag-1 tile-jump group in the lag-1 maps.

The main figure shows the pooled lag-2 and lag-3 primary mean and median templates, the null-population maps at both lags, and the largest measured per-group median maps. The detector figure shows per-detector amplitudes by lag for program 1006, and the radial figure shows the pooled profiles by lag. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any lag-2/lag-3 successor pixel was read; dated rules in the bundle, pair audit from exposure headers only).** Program 1006 only. Successors are the second (lag 2) and third (lag 3) exposures after each predecessor in the 16 frozen pairs (earliest two separated lag-1 pairs per filter; audit above). Predecessor targets are exactly the lag-1 LMC map rows for program 1006 (isolated, lag-1 contamination excluded; primary saturated AB16-18, null unsaturated AB19-21 capped at 30 per (filter, detector)), carried to each lag and additionally excluded at lag L only by catalogue tests frozen in advance: a successor-catalogue source at the pixel (lag-L catalogue, within 2.5 px) or a bright source on the pixel in an intervening successor (lag-1 catalogue for lag 2; lag-1 or lag-2 catalogues for lag 3; within 3 px, same flux test). This removes VALEXCL of VALROWS target-lag rows. No target was selected on its lag-2/lag-3 pixels. Program 1018 contributes no lag>=2 pair (audit gap above); no cross-filter, unequal-exposure-time or long-gap successor is substituted.
- **Stamps and stacks (identical to the lag-1 LMC maps).** 41 by 41 pixel stamps at the integer predecessor pixel in the lag-L Level-2 image, sky from the 16-20.5 px ring, DQ masked, validity rules unchanged; shifted controls at (+37,-29) and (-29,+41) px in the same image. Headline template per group is the mean centre stack minus the mean control stack, with the median stack and paired per-target median as diagnostics; A02/A04 aperture sums, 200-resample bootstrap over targets, measured threshold n>=15, detection rule A02 over 3 bootstrap sigma with control-only A02 within 3 sigma of zero. Valid centre stamps: VALVALID.
- **Pooled lag-2 template (program 1006).** Mean stack (n=VALN2): A02 VAL_L2A02 nJy (normalised VAL_L2NORM), A04 VAL_L2A04 nJy, peak VAL_L2PEAK nJy/pixel, control-stack A02 VAL_L2CTRL nJy; detected under the frozen rule: VAL_L2DET. Median stack A02 VAL_L2MED nJy, paired per-target median VAL_L2PAIRMED nJy. Radial profile (mean stack, nJy/pixel): VAL_L2RAD.
- **Pooled lag-3 template (program 1006).** Mean stack (n=VALN3): A02 VAL_L3A02 nJy (normalised VAL_L3NORM), A04 VAL_L3A04 nJy, peak VAL_L3PEAK nJy/pixel, control-stack A02 VAL_L3CTRL nJy; detected: VAL_L3DET. Median stack A02 VAL_L3MED nJy, paired per-target median VAL_L3PAIRMED nJy. Radial profile: VAL_L3RAD.
- **Decay ratios.** Template-median ratios against the lag-1 LMC median template (overall primary; lag-1 median-stack A02 +29 nJy): lag2/lag1 VAL_DEC2T, lag3/lag1 VAL_DEC3T. Paired per-target diagnostic (lag-1 LMC aperture scalars on the valid intersection, lag-1 paired A02 over 30 nJy as in the deep-field decay law): median per-target ratio lag2/lag1 VAL_DEC2P (n=VAL_DEC2PN), lag3/lag1 VAL_DEC3P (n=VAL_DEC3PN); ratio of paired medians VAL_DEC2RM and VAL_DEC3RM. These are compared with the deep-field PR920 aperture values 0.20 (lag 2, paired) and 0.13 (lag 3, ratio of medians) in the text; they are diagnostics on a lag-1 reference that is itself a dense-field null-ward median, and are not the headline template amplitudes.
- **Per-detector and per-group coverage (program 1006).** Lag 2: VAL_COV2. Lag 3: VAL_COV3. Per-filter median-stack A02 (primary): lag 2 (VAL_F_L2); lag 3 (VAL_F_L3). Insufficient groups are listed in the tables with counts, not amplitudes; pooled groups are measured even where per-group counts fall below threshold.
- **Null population.** Unsaturated AB19-21 predecessors measured identically at each lag: lag-2 pooled mean A02 VAL_N2A02 nJy, median-stack VAL_N2MED nJy (n=VAL_N2N valid); lag-3 pooled mean A02 VAL_N3A02 nJy, median-stack VAL_N3MED nJy (n=VAL_N3N valid). The null templates are the operational control for any central signal in the primary templates at each lag.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 10/20/40 nJy (the lag>=2 levels: the deep-field decay expectation, about 0.2 times a lag-1 template, applied to the LMC lag-1 median template of +29 nJy gives of order 6 nJy at lag 2, so 10/20/40 nJy brackets the expected levels) were planted into the first 3 lag-2 successor detector-images of program 1006 (12 per image, 36 total; dense-field placement geometry frozen in the rules) and recovered with the stamp pipeline. Frozen verdict (stack ratio, frozen in advance because single-stamp scatter in these dense 66 s images was about 275 nJy in the lag-1 planted test): VAL_PLANTVERDICT. Per-image stack ratios: VAL_PLANTIMG. Pooled median ratio VAL_PLANTMED; single-plant scatter VAL_PLANTSCAT nJy. Supplementary bright set (same images): median ratio VAL_BRIGHTMED, stack ratio VAL_BRIGHTSTACK (VAL_BRIGHTVERDICT the original median band). The stack-level test measures whether the pipeline recovers lag>=2-level signals in aggregate in dense fields; it does not imply single-stamp lag-2 fluxes are measurable individually. The lag-1 LMC planted test at 40-160 nJy failed its band (median -0.73, stack -0.26); the same dense-field systematics apply here and are reported as run.

## Inferred

The lag>=2 latent templates for the LMC field are the maps in the main figure: pooled lag-2 and lag-3 mean/median A02 values VAL_L2A02 / VAL_L2MED nJy and VAL_L3A02 / VAL_L3MED nJy for saturated AB16-18 predecessors in program 1006, with radial profiles VAL_L2RADREPR (lag 2) and VAL_L3RAD (lag 3), and template-median decay ratios against the lag-1 LMC median template of VAL_DEC2T (lag 2) and VAL_DEC3T (lag 3). Whether either lag passes the frozen detection rule, and whether the primary template stands above the null template and the control stack at the tabulated levels, is read from those tabulated values: in these dense fields the lag-1 maps already showed a large negative mean-stack suppression affecting primary and null alike, so a lag>=2 primary amplitude is a latent measurement only to the extent that the mean, median, paired and null estimators agree as tabulated, and otherwise it is a quantified limit. No decay-law extrapolation to lag>=2 in the LMC fields is recommended from these values alone, and program 1018 contributes no lag>=2 template (same-pointing within-epoch repeats excluded; separated transitions fail the frozen pair rules). Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the filter/pair confounding in pooled groups (the F146 pairs are 60.09 s, the others 66.41 s).

## Confidence

Confidence is governed by the dense-field systematics stated in advance and measured at lag 1: single-stamp scatter (bootstrap errors, paired percentiles, planted scatter) is far larger in program 1006 than in the deep fields, the lag-1 control stack was +529 nJy at A02, and the lag-1 planted test failed its band at 40-160 nJy. Pooled lag>=2 amplitudes are therefore credible only where mean, median, paired and null estimators agree as tabulated, and per-group mean amplitudes at small n are reported as limits. Two intervening exposures can contribute their own latents to the same pixel at lag 3 (guarded by the frozen intervening-catalogue exclusion, but not by pixel-level separation). The decay ratios inherit the lag-1 LMC median-template uncertainty (a +29 nJy median diagnostic on a null-ward mean stack), so ratios near a zero or negative lag-1 reference are unstable and are reported as diagnostics only. The planted stack test bounds aggregate bias at lag>=2 levels as tabulated.

## Left out

- Lag 1 re-measurement (published lag-1 LMC templates quoted as the reference; lag-1 aperture scalars used only for the labelled paired decay diagnostic).
- Program 1018 at lag>=2 (0 of 863 lag-2 and 0 of 862 lag-3 windows pass the frozen separated-pair rule; within-epoch repeats are same-pointing and excluded, stated here and in the frozen rules; the tile-jump and 12-day transitions are not substituted at lag>=2).
- Lag 4 and beyond; cross-filter predecessor/successor pairs; unequal-exposure-time or long-gap successors; predecessor peak-pixel fluence (catalogue saturation flag plus kron AB used throughout); sub-pixel template structure below integer-centre rounding; elapsed-time versus exposure-count separation (near-constant 1.9 min cadence; lag-2 dt 3.6-4.0 min, lag-3 dt 5.4-5.9 min).
- The remaining separated lag-2/lag-3 windows of program 1006 (712 lag-2 and 696 lag-3 all-predecessor windows pass the audit; the frozen earliest-two-pairs-per-filter sample is what is stacked here).
- The full target-by-lag stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures. Mean-stack per-group maps are not shown individually because in dense fields at n of tens they are outlier-dominated; their amplitudes are tabulated.

## Open questions

- Stacking the remaining separated lag-2/lag-3 windows of program 1006 would test whether the frozen earliest-pair templates are stable against pair choice in dense fields, and would shrink the pooled bootstrap errors.
- A fluence-based lag-2/lag-3 template (normalising by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens at these lags as it may at lag 1.
- Whether any lag-3 signal separates into a true third-exposure decay step or residual intervening-exposure latents can be tested with predecessor-pixel histories in the intervening images at pixel level, beyond the catalogue exclusion used here.

## Reproduce

The attached code bundle contains the dated frozen rules (with any mechanics amendments), the header-only separated-pair audit for programs 1006/1018, the target carry-over with catalogue contamination exclusions, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors by lag, the median diagnostic, the decay-ratio diagnostic against the lag-1 LMC reference, the planted recovery at lag>=2 levels, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The lag-1 reference tables and aperture scalars are read read-only from the published lag-1 LMC template-map working folder named in the scripts. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
"""
def rep(s):
    vals={
     "VAL_L2A02":fmt(o2.A02_raw_nJy),"VAL_L2SIG":fmt(o2.A02_raw_sigma),"VAL_L2NORM":("%.2fe-4"%(o2.A02_norm_frac*1e4) if o2 is not None and np.isfinite(o2.A02_norm_frac) else "unmeasured"),
     "VAL_L2A04":fmt(o2.A04_raw_nJy),"VAL_L2PEAK":fmt(o2.peak_nJy_pix,1),"VAL_L2CTRL":fmt(o2.A02_ctrl_raw_nJy,1),
     "VAL_L2MED":fmt(m2.median_stack_A02_raw) if m2 is not None else "unmeasured","VAL_L2PAIRMED":fmt(m2.paired_median_A02_raw) if m2 is not None else "unmeasured",
     "VAL_L3A02":fmt(o3.A02_raw_nJy),"VAL_L3SIG":fmt(o3.A02_raw_sigma),"VAL_L3NORM":("%.2fe-4"%(o3.A02_norm_frac*1e4) if o3 is not None and np.isfinite(o3.A02_norm_frac) else "unmeasured"),
     "VAL_L3A04":fmt(o3.A04_raw_nJy),"VAL_L3PEAK":fmt(o3.peak_nJy_pix,1),"VAL_L3CTRL":fmt(o3.A02_ctrl_raw_nJy,1),
     "VAL_L3MED":fmt(m3.median_stack_A02_raw) if m3 is not None else "unmeasured","VAL_L3PAIRMED":fmt(m3.paired_median_A02_raw) if m3 is not None else "unmeasured",
     "VAL_L2RAD":rad_str(2),"VAL_L3RAD":rad_str(3),"VAL_L2RADREPR":rad_str(2),
     "VAL_L2DET":("detected" if bool(o2.detected) else "not detected under the frozen rule (reported as a limit)"),
     "VAL_L3DET":("detected" if bool(o3.detected) else "not detected under the frozen rule (reported as a limit)"),
     "VAL_DEC2T":fmt(d2t.ratio,2) if d2t is not None else "unmeasured","VAL_DEC3T":fmt(d3t.ratio,2) if d3t is not None else "unmeasured",
     "VAL_DEC2P":fmt(d2p.paired_median_ratio_F1gt30,2) if d2p is not None else "unmeasured","VAL_DEC3P":fmt(d3p.paired_median_ratio_F1gt30,2) if d3p is not None else "unmeasured",
     "VAL_DEC2PN":fmt(d2p.n_F1gt30) if d2p is not None else "0","VAL_DEC3PN":fmt(d3p.n_F1gt30) if d3p is not None else "0",
     "VAL_DEC2RM":fmt(d2p.ratio,2) if d2p is not None else "unmeasured","VAL_DEC3RM":fmt(d3p.ratio,2) if d3p is not None else "unmeasured",
     "VAL_COV2":"%d of %d pooled detectors pass the frozen mean-stack detection rule; %d of %d measured (filter, detector) primary groups detected"%(det2[0],det2[1],grp2[0],grp2[1]),
     "VAL_COV3":"%d of %d pooled detectors pass the frozen mean-stack detection rule; %d of %d measured (filter, detector) primary groups detected"%(det3[0],det3[1],grp3[0],grp3[1]),
     "VAL_F_L2":filt_med_str(2),"VAL_F_L3":filt_med_str(3),
     "VAL_N2A02":fmt(o2n.A02_raw_nJy,1),"VAL_N2MED":fmt(m2n.median_stack_A02_raw,1) if m2n is not None else "unmeasured","VAL_N2N":fmt(o2n.n_centre_valid),
     "VAL_N3A02":fmt(o3n.A02_raw_nJy,1),"VAL_N3MED":fmt(m3n.median_stack_A02_raw,1) if m3n is not None else "unmeasured","VAL_N3N":fmt(o3n.n_centre_valid),
     "VAL_PLANTVERDICT":"stack ratio %s %s the frozen [0.80, 1.25] band"%(fmt(fstack,2),("passes" if fpass else "FAILS")),
     "VAL_PLANTIMG":fimg,"VAL_PLANTMED":fmt(fmed,2),"VAL_PLANTSCAT":fmt(fscat),
     "VAL_BRIGHTMED":fmt(bmed,2),"VAL_BRIGHTSTACK":fmt(bstack,2),"VAL_BRIGHTVERDICT":("passes" if bpass else "fails"),
     "VALEXCL":fmt(int(TA.excluded.sum())),"VALROWS":fmt(len(TA)),
     "VALVALID":"%d valid centre stamps at lag 2 (%d primary, %d null) and %d at lag 3 (%d primary, %d null), from %d kept target-lag rows"%(int(S.get("n_centre_valid",0)),int(o2.n_centre_valid) if o2 is not None else 0,int(o2n.n_centre_valid) if o2n is not None else 0,int(o3.n_centre_valid) if o3 is not None else 0,int(o3.n_centre_valid) if o3 is not None else 0,int(o3n.n_centre_valid) if o3n is not None else 0,len(kept)),
     "VALN2":fmt(o2.n_centre_valid) if o2 is not None else "0","VALN3":fmt(o3.n_centre_valid) if o3 is not None else "0",
     "VALSEARCHED":"%d kept target-lag rows (%d lag 2, %d lag 3) from %d program 1006 predecessor targets; saturated AB16-18 primary plus unsaturated AB19-21 null population"%(len(kept),n2kept,n3kept,int(TA.tid.nunique())),
     "VAL_L2":"A02 %s +/- %s nJy, normalised %s; A04 %s nJy; peak %s nJy/pixel"%(fmt(o2.A02_raw_nJy),fmt(o2.A02_raw_sigma),("%.2fe-4"%(o2.A02_norm_frac*1e4) if o2 is not None and np.isfinite(o2.A02_norm_frac) else "unmeasured"),fmt(o2.A04_raw_nJy),fmt(o2.peak_nJy_pix,1)),
     "DIML2":"n=%s valid primary centre stamps; control-stack A02 %s nJy; %s"%((fmt(o2.n_centre_valid) if o2 is not None else "0"),fmt(o2.A02_ctrl_raw_nJy,1),("detected" if o2 is not None and bool(o2.detected) else "limit")),
     "VAL_L3":"A02 %s +/- %s nJy, normalised %s; A04 %s nJy; peak %s nJy/pixel"%(fmt(o3.A02_raw_nJy),fmt(o3.A02_raw_sigma),("%.2fe-4"%(o3.A02_norm_frac*1e4) if o3 is not None and np.isfinite(o3.A02_norm_frac) else "unmeasured"),fmt(o3.A04_raw_nJy),fmt(o3.peak_nJy_pix,1)),
     "DIML3":"n=%s valid primary centre stamps; control-stack A02 %s nJy; %s"%((fmt(o3.n_centre_valid) if o3 is not None else "0"),fmt(o3.A02_ctrl_raw_nJy,1),("detected" if o3 is not None and bool(o3.detected) else "limit")),
     "VALDECAY":"template-median lag2/lag1 %s, lag3/lag1 %s; paired lag2/lag1 %s, lag3/lag1 %s"%(fmt(d2t.ratio,2) if d2t is not None else "unmeasured",fmt(d3t.ratio,2) if d3t is not None else "unmeasured",fmt(d2p.paired_median_ratio_F1gt30,2) if d2p is not None else "unmeasured",fmt(d3p.paired_median_ratio_F1gt30,2) if d3p is not None else "unmeasured"),
     "DIMDECAY":"against the lag-1 LMC median template (overall primary median A02 +29 nJy); paired diagnostic restricted to lag-1 paired A02 over 30 nJy",
     "VALNULL":"lag-2 mean A02 %s +/- %s nJy (median %s); lag-3 mean A02 %s +/- %s nJy (median %s)"%(fmt(o2n.A02_raw_nJy,1),fmt(o2n.A02_raw_sigma,1),fmt(m2n.median_stack_A02_raw,1) if m2n is not None else "unmeasured",fmt(o3n.A02_raw_nJy,1),fmt(o3n.A02_raw_sigma,1),fmt(m3n.median_stack_A02_raw,1) if m3n is not None else "unmeasured"),
     "VALCOV":"lag 2 - %d of %d pooled detectors detected, %d of %d measured groups detected; lag 3 - %d of %d detectors, %d of %d groups"%(det2[0],det2[1],grp2[0],grp2[1],det3[0],det3[1],grp3[0],grp3[1]),
     "VALPLANT":"frozen stack ratio %s (%s band [0.80, 1.25]), median %s; bright median %s, stack %s"%(fmt(fstack,2),("passes" if fpass else "fails"),fmt(fmed,2),fmt(bmed,2),fmt(bstack,2)),
     "DIMPLANT":"n=%d frozen plants at expected A02 10/20/40 nJy (first 3 lag-2 successor images) plus %d bright supplementary; single-stamp scatter %s nJy"%(len(froz),len(bright),fmt(fscat)),
     "VALPILL":"Lag-2 template A02 %s nJy and lag-3 A02 %s nJy pooled (mean stacks, program 1006); null populations tabulated"%(fmt(o2.A02_raw_nJy),fmt(o3.A02_raw_nJy)),
    }
    for k in sorted(vals, key=len, reverse=True): s=s.replace(k,str(vals[k]))
    return s
entry=rep(entry)
entry=entry.replace("IDTOKEN",ID).replace("SHORTTOKEN",short).replace("CLAIMTOKEN",claim).replace("BATCHTOKEN",str(len(kept))).replace("REPROTOKEN",repro)
assert "TOKEN" not in entry, "leftover token"
assert "VAL_" not in entry and "VALDECAY" not in entry and "DIM" not in entry.split("data:")[0], "leftover VAL token in header"
open(D+ID+".md","w").write(entry)
with open(W+"tables.txt","w") as f:
    f.write("### targets_by_lag counts (kept rows by lag/sample; excluded counts)\n")
    f.write(TA.groupby(["lag","sample"]).size().to_string()+"\n")
    f.write(TA.groupby(["lag","sample"])["excluded"].sum().to_string()+"\n\n")
    f.write("### audit_summary.txt (separated-pair header audit)\n")
    f.write(open(W+"audit_summary.txt").read()); f.write("\n")
    for name,df in [("pair_audit.csv (separated-pair audit, headers only)",PA),("templates_table.csv (mean-stack amplitudes by lag, all groups)",R),("median_table.csv (median-stack diagnostic by lag)",Md),("radial_table.csv",RAD),("decay_table.csv (template-median ratios vs lag-1 LMC maps; paired diagnostic)",DEC),("planted.csv",P)]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False, float_format="%.5g")); f.write("\n")
print("entry written",ID,"claim chars",len(claim),"short chars",len(short))
