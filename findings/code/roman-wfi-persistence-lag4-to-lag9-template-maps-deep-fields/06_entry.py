import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag4mapsdeep/"; D=ROOT+"/skydex/muse_lag4mapsdeep/"
ID="roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields"
R=pd.read_csv(W+"templates_table.csv"); Md=pd.read_csv(W+"median_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
DEC=pd.read_csv(W+"decay_table.csv"); P=pd.read_csv(W+"planted.csv"); S=json.load(open(W+"summary.json"))
PA=pd.read_csv(W+"pair_audit.csv",dtype={"prog":str})
TA=pd.read_csv(W+"targets_by_lag.csv",dtype={"prog":str})
kept=TA[~TA.excluded.astype(bool)]
LAGS=sorted(R.lag.unique().astype(int))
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
def normstr(q):
    return ("%.2fe-4"%(q.A02_norm_frac*1e4)) if (q is not None and np.isfinite(q.A02_norm_frac)) else "unmeasured"
def det_counts(lag):
    q=R[(R.lag==lag)&(R.level=="det_pooled")&(R["sample"]=="primary")]
    return int(q.detected.sum()), int(len(q))
def group_counts(lag):
    q=R[(R.lag==lag)&(R.level=="prog_filt_det")&(R["sample"]=="primary")]
    return int(q.detected.sum()), int(q.measured.sum()), int(len(q))
def prog_med_str(lag,prog):
    q=Md[(Md.lag==lag)&(Md.level=="prog_filt")&(Md["sample"]=="primary")&(Md.group.str.startswith(prog+"_"))]
    if not len(q): return "unmeasured"
    return ", ".join("%s %.0f nJy"%(g.split("_")[1],v) for g,v in zip(q.group,q.median_stack_A02_raw))
def rad_str(lag):
    q=RAD[(RAD.lag==lag)&(RAD.level=="overall")&(RAD["sample"]=="primary")].sort_values("rlo")
    return ", ".join("%.1f (%.0f-%.0f px)"%(r.signal_raw,r.rlo,r.rhi) for r in q.itertuples())
def progs_at(lag):
    q=PA[(PA.lag==lag)&(PA.ok==True)]
    return "+".join(sorted(q.prog.unique()))
froz=P[P.kind=="frozen"]; bright=P[P.kind=="bright"]
fmed=float(np.nanmedian(froz.ratio)) if len(froz) and np.isfinite(froz.ratio).any() else np.nan
fstack=float(froz.measured_A02.mean()/froz.expected_A02.mean()) if len(froz) else np.nan
fpass=bool(np.isfinite(fstack) and 0.80<=fstack<=1.25)
fscat=float(froz.measured_A02.std()) if len(froz)>1 else np.nan
bmed=float(np.nanmedian(bright.ratio)) if len(bright) and np.isfinite(bright.ratio).any() else np.nan
bstack=float(bright.measured_A02.mean()/bright.expected_A02.mean()) if len(bright) else np.nan
bpass=bool(np.isfinite(bmed) and 0.80<=bmed<=1.25)
fprog=", ".join("%s stack %.2f (n=%d)"%(prog,float(g.measured_A02.mean()/g.expected_A02.mean()),len(g)) for prog,g in froz.groupby("prog")) if len(froz) else "unmeasured"
# adjacent-lag (lag2/lag3) pooled median templates from the lag2mapsdeep draft tables, if present
lag23txt="the lag-2/lag-3 template maps of muse_lag2mapsdeep (wave 44)"
try:
    _p2=ROOT+"/work/muse_lag2mapsdeep/median_table.csv"; _p3=ROOT+"/work/muse_lag2mapsdeep/templates_table.csv"
    if os.path.exists(_p2):
        _m=pd.read_csv(_p2); _vals=[]
        for _lag in (2,3):
            _q=_m[(_m.lag==_lag)&(_m.level=="overall")&(_m["sample"]=="primary")]
            if len(_q): _vals.append("lag-%d median-stack A02 %s nJy"%( _lag, fmt(float(_q.median_stack_A02_raw.iloc[0]))))
        if _vals: lag23txt="the lag-2/lag-3 template maps of muse_lag2mapsdeep (wave 44; pooled overall primary "+"; ".join(_vals)+")"
except Exception:
    pass
lagparts=[]
for lag in LAGS:
    o=ov(lag,"primary"); on=ov(lag,"nullpop"); m=med(lag,"primary")
    lagparts.append("lag %d (%s) pooled primary mean A02 %s +/- %s nJy (normalised %s, A04 %s nJy, peak %s nJy/pixel, n=%s valid centre stamps; %s under the frozen rule; median-stack diagnostic %s nJy; null-population mean A02 %s +/- %s nJy)"%(
        lag,progs_at(lag),fmt(o.A02_raw_nJy) if o is not None else "unmeasured",fmt(o.A02_raw_sigma) if o is not None else "unmeasured",normstr(o),fmt(o.A04_raw_nJy) if o is not None else "unmeasured",fmt(o.peak_nJy_pix,1) if o is not None else "unmeasured",fmt(o.n_centre_valid) if o is not None else "0",
        ("detected" if (o is not None and bool(o.detected)) else "not detected"),fmt(m.median_stack_A02_raw) if m is not None else "unmeasured",fmt(on.A02_raw_nJy,1) if on is not None else "unmeasured",fmt(on.A02_raw_sigma,1) if on is not None else "unmeasured"))
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, "
 "minus stacked shifted-control stamps from the same successor images, give 2D latent template maps at lags 4 through 9 for saturated AB 16-18 predecessors "
 "in programs 1049 and 1084 (program 1062 has no same-filter separated successor at any lag 4-9 in the header audit, 0 of 6 at every lag, and contributes no lag>=4 template), "
 "extending the frozen lag-1 stacking method of the deep-fields lag-1 template maps (PR1546) and the lag-2/lag-3 maps to the fourth and later successors, "
 "%d kept target-lag rows after catalogue contamination exclusions, %d valid centre stamps (primary plus null population) pooled over lags 4-9. Pooled results by lag are - "%(len(kept),int(S.get("n_centre_valid",0)))
 + "; ".join(lagparts) + ". "
 "Template-median decay ratios against the PR1546 lag-1 median template (lag-1 pooled median A02 64 nJy) are "
 + ", ".join("lag%d/lag1 %s"%(lag,fmt(dec_tmpl(lag).ratio,2) if dec_tmpl(lag) is not None else "unmeasured") for lag in LAGS)
 + "; paired per-target lag/lag-1 median ratios for targets with lag-1 paired A02 above 30 nJy are "
 + ", ".join("lag%d %s"%(lag,fmt(dec_pair(lag).paired_median_ratio_F1gt30,2) if dec_pair(lag) is not None else "unmeasured") for lag in LAGS) + ". "
 "Frozen planted recovery at lag>=4 levels (expected A02 10/20/40 nJy, n=%d) gives stack ratio %s (%s the frozen [0.80, 1.25] band; pooled median ratio %s), and a supplementary bright set recovers with median ratio %s and stack ratio %s."%(
    len(froz),fmt(fstack,2),("passes" if fpass else "fails"),fmt(fmed,2),fmt(bmed,2),fmt(bstack,2)))
short=("Lag-4 to lag-9 latent template maps in deep fields 1049/1062/1084 (1062 audited, no lag>=4 pair; lag-4 pooled A02 %s nJy)"%fmt(ov(4,"primary").A02_raw_nJy))
assert ": " not in claim, "colon-space in claim plain scalar"
assert ": " not in short, "colon-space in short_description plain scalar"
if len(short)>120: short="Lag-4 to lag-9 latent template maps in deep fields 1049/1062/1084, pooled by lag"
assert len(short)<=120, len(short)
files_code=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
("RULES.md","Frozen dated rules (2026-12-16) with any mechanics amendments, written before any lag>=4 successor pixel stamp was read"),
("00_audit_pairs.py","Separated-pair audit from exposure headers only for lags 4-9 (1049 lag4 4/4, lags5-7 2/4; 1084 lag4 3/8, lags5-7 8/8, lag8 3/8, lag9 7/8; 1062 0/6 at every lag)"),
("01_select.py","Target selection - PR1546 predecessor rows carried to passing lag>=4 successors with successor and intervening catalogue contamination exclusions"),
("02_stack.py","Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, per lag)"),
("stamps_lib.py","Frozen 41x41 stamp extraction, sky ring and aperture definitions (identical to the lag-1 and lag-2/lag-3 maps)"),
("03_templates.py","Frozen mean-stack template maps by lag, aperture amplitudes, bootstrap errors and detection rule"),
("03b_median.py","Median-stack and paired-median diagnostic table by lag"),
("03c_medmaps.py","Median-stack template maps used in the figure"),
("03d_decay.py","Decay ratios by lag - template-median ratios against PR1546 lag-1 and paired per-target diagnostic"),
("04_planted.py","Planted recovery at lag>=4 levels (10/20/40 nJy frozen set, first lag-4 image of 1049 and 1084) plus supplementary bright set"),
("05_fig.py","Figure script (template maps by lag, per-detector amplitudes, radial profiles)"),
("06_entry.py","Generator of this entry"),
("calio.py","HTTP range reader for Level-2 cal images (pattern copied from the published deep-field lag-1 template maps)")]
repro=""
for fn,lab in files_code:
    repro+="  - path: findings/code/%s/%s\n    label: %s\n"%(ID,fn,lab)
assets=[("fig1_maps.png","Template maps by lag - for each lag 4-9 the pooled primary mean stack (headline), pooled primary median stack and pooled null-population mean stack"),
("fig2_detectors.png","Per-detector lag>=4 template amplitudes pooled within lag - normalised primary A02 (top) and raw primary versus null-population A02 (bottom), with bootstrap errors"),
("fig3_radial.png","Pooled radial profiles by lag - primary signal, null-population signal and the lag-4 primary control stack"),
("tables.txt","Main tables by lag (mean-stack amplitudes, median diagnostic, decay ratios, pair audit, target counts, planted recovery)"),
("tables_radial.txt","Radial profiles by lag for all groups (mean-stack template radial means)")]
for fn,lab in assets:
    repro+="  - path: findings/assets/%s/%s\n    label: %s\n"%(ID,fn,lab)
# summary rows (plain scalars - no colon-space inside values/dims)
srows=[]
srows.append(("- label: Searched\n  value: %d kept target-lag rows at lags 4-9 from %d predecessor targets (1049 and 1084 pairs; 1062 audit 0 of 6 at every lag 4-9, not measured)\n  dim: Saturated AB16-18 primary plus unsaturated AB19-21 null population, PR1546 target rows carried to each passing lag"%(len(kept),int(TA.tid.nunique()))))
for lag in LAGS:
    o=ov(lag,"primary")
    srows.append(("- label: Pooled lag-%d primary template (mean stack)\n  value: A02 %s +/- %s nJy, normalised %s, A04 %s nJy, peak %s nJy/pixel\n  dim: n=%s valid primary centre stamps, %s only, control-stack A02 %s nJy, %s"%(
        lag,fmt(o.A02_raw_nJy),fmt(o.A02_raw_sigma),normstr(o),fmt(o.A04_raw_nJy),fmt(o.peak_nJy_pix,1),fmt(o.n_centre_valid),progs_at(lag),fmt(o.A02_ctrl_raw_nJy,1),("detected" if bool(o.detected) else "limit"))))
srows.append(("- label: Decay against lag 1 (PR1546 median template)\n  value: template-median ratios %s\n  dim: Overall primary pooled median A02 at lag 1 is 64 nJy in PR1546 (paired diagnostic in tables)"%", ".join("lag%d/lag1 %s"%(lag,fmt(dec_tmpl(lag).ratio,2) if dec_tmpl(lag) is not None else "unmeasured") for lag in LAGS)))
srows.append(("- label: Null population (unsaturated AB19-21)\n  value: %s\n  dim: Null templates measured with the identical stamp pipeline at every lag 4-9"%("; ".join("lag%d mean A02 %s +/- %s nJy"%(lag,fmt(ov(lag,"nullpop").A02_raw_nJy,1),fmt(ov(lag,"nullpop").A02_raw_sigma,1)) for lag in LAGS))))
covtxt="; ".join("lag%d %d of %d detectors detected, %d of %d measured groups detected"%(lag,det_counts(lag)[0],det_counts(lag)[1],group_counts(lag)[0],group_counts(lag)[1]) for lag in LAGS)
srows.append(("- label: Per-detector and per-group coverage\n  value: %s\n  dim: Measurement threshold n>=15 valid centre stamps per group; insufficient groups listed with counts in the tables"%covtxt))
srows.append(("- label: Planted recovery at lag>=4 levels\n  value: frozen stack ratio %s (%s band [0.80, 1.25]), median %s; bright median %s, stack %s\n  dim: n=%d frozen plants at expected A02 10/20/40 nJy (first lag-4 image of 1049 and 1084) plus %d bright supplementary; single-stamp scatter %s nJy"%(fmt(fstack,2),("passes" if fpass else "fails"),fmt(fmed,2),fmt(bmed,2),fmt(bstack,2),len(froz),len(bright),fmt(fscat))))
summary_rows="\n".join(srows)
pill=("Lag-4 template A02 %s nJy pooled (mean stack), lags 5-9 tabulated by lag; null populations a few nJy; 1062 no lag>=4 pair"%fmt(ov(4,"primary").A02_raw_nJy))
perlagParas=""
for lag in LAGS:
    o=ov(lag,"primary"); on=ov(lag,"nullpop"); m=med(lag,"primary"); mn=med(lag,"nullpop"); dc=det_counts(lag); gc=group_counts(lag)
    perlagParas+=("- **Pooled lag-%d template (%s).** Mean stack (n=%s valid primary centre stamps): A02 %s nJy (normalised %s), A04 %s nJy, peak %s nJy/pixel, control-stack A02 %s nJy; detected under the frozen rule: %s. Median stack A02 %s nJy, paired per-target median %s nJy. Radial profile (mean stack, nJy/pixel): %s. Null population (n=%s): pooled mean A02 %s nJy, median-stack %s nJy. Coverage: %d of %d pooled detectors pass the frozen mean-stack detection rule; %d of %d measured (program, filter, detector) primary groups detected. Per-program lag-%d median-stack A02 by filter: 1049 (%s); 1084 (%s).\n"%(
        lag,progs_at(lag),fmt(o.n_centre_valid),fmt(o.A02_raw_nJy),normstr(o),fmt(o.A04_raw_nJy),fmt(o.peak_nJy_pix,1),fmt(o.A02_ctrl_raw_nJy,1),("detected" if bool(o.detected) else "not detected under the frozen rule (reported as a limit)"),
        fmt(m.median_stack_A02_raw) if m is not None else "unmeasured",fmt(m.paired_median_A02_raw) if m is not None else "unmeasured",rad_str(lag),
        fmt(on.n_centre_valid),fmt(on.A02_raw_nJy,1),fmt(mn.median_stack_A02_raw,1) if mn is not None else "unmeasured",dc[0],dc[1],gc[0],gc[1],lag,prog_med_str(lag,"1049"),prog_med_str(lag,"1084")))
entry="""---
id: IDTOKEN
name: Roman WFI lag-4 to lag-9 persistence latent template maps in the deep fields (programs 1049, 1062 and 1084)
short_description: SHORTTOKEN
claim: CLAIMTOKEN
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
batch_count: BATCHTOKEN
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-16"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/IDTOKEN/fig2_detectors.png
    label: Per-detector lag>=4 template amplitudes pooled within lag (lags 4-9, distinct colours) - normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors. Program 1062 contributes no lag>=4 rows and wfi06 has none at any lag>=4.
  - src: findings/assets/IDTOKEN/fig3_radial.png
    label: Pooled radial profiles by lag - primary signal at lags 4-9, null-population signals (dotted) and the lag-4 primary control stack (grey dashed).
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/IDTOKEN/fig1_maps.png
  figure_caption: Lag-4 to lag-9 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors. Rows are lags 4 to 9; columns are the pooled primary mean stack (headline), the pooled primary median stack, and the pooled null-population mean stack. Program 1062 has no same-filter separated successor at lags 4-9 (header audit 0 of 6 at every lag) and appears in no row; lags 8-9 rest on program 1084 only. Common colour scale in nJy per pixel.
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049 lag-4 to lag-7 persistence templates
- Roman WFI program 1084 lag-4 to lag-9 persistence templates
- Roman WFI program 1062 lag>=4 audit gap persistence
summary_rows:
SUMMARYROWS
credit:
  observed_by: Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target rows are the published lag-1 template-map target list for the same programs (read-only); lag>=4 successors are later exposures in the same separated sequences, chosen by the frozen header audit in the bundle.
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: PILLTOKEN
reproduce:
  command: sh findings/code/IDTOKEN/run_all.sh
  files:
REPROTOKEN---

## Evidence

The published lag-1 template maps for these programs (roman-wfi-persistence-latent-template-maps-deep-fields, PR1546) measure the two-dimensional stacked latent image one exposure after a saturated predecessor, per detector and filter, and explicitly leave lag>=2 unmeasured. The lag-2/lag-3 maps for the same fields (LAG23TOKEN; wave 44 of the same frozen stacking series) extend that product to the second and third successors and explicitly exclude lag>=4. The decay law for programs 1049 and 1084 (roman-wfi-persistence-decay-law, PR920) measures lags 1-3 only, as forced aperture medians, with no lag>=4 measurement and no two-dimensional template map at any lag. A grep of all muse_persist* and muse_lag2maps* folders, of Skydex findings, and of the project progress log before this task found no lag>=4 template-map product for programs 1049, 1062 or 1084 (the parallel lag-4 agent in wave 47 covers the Kepler tile, program 1087, only), so this entry is the lag>=4 map product the earlier entries left out: the same frozen stacking method carried to the fourth through ninth successors in the same separated sequences, with PR920 aperture decay values, PR1546 lag-1 templates and the lag-2/lag-3 maps quoted as priors and references, not refitted as the headline.

The main figure shows, for each lag 4-9, the pooled primary mean and median templates and the null-population map. The detector figure shows per-detector amplitudes by lag, and the radial figure shows the pooled profiles by lag. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any lag>=4 successor pixel was read; dated rules in the bundle, pair audit from exposure headers only).** Successors are consecutive exposures in each program sequence: for 1049 and 1084 the 4th to 9th successors of the twelve PR920 triples, kept only where the frozen audit passes (same filter, exposure time within 2 percent, every step gap under 15 min, elapsed under 90 min, cumulative pointing shift over 60 arcsec). Audit pass counts by lag - 1049: lag 4 passes 4 of 4 triples, lags 5-7 pass 2 of 4, lags 8-9 pass 0 of 4; 1084: lag 4 passes 3 of 8 (five triples are 4-exposure pointing cycles whose lag-4 exposure returns to the predecessor pointing with cumulative shift about 0 arcsec and is excluded), lags 5-7 pass 8 of 8, lag 8 passes 3 of 8 (the same cycle triples return at lag 8), lag 9 passes 7 of 8. For 1062 the audit was run on the same six earliest separated lag-1 pairs at every lag 4-9 and passes 0 of 6 at every lag (the fourth and later successors are the next filter block, a return to the predecessor pointing, or unequal exposure time), so program 1062 contributes no lag>=4 template and no cross-filter successor is substituted. Predecessor targets are exactly the PR1546 lag-1 target rows (isolated, lag-1 contamination excluded; primary saturated AB16-18, null unsaturated AB19-21 capped), carried to each passing lag and additionally excluded at lag L only by catalogue tests frozen in advance - a successor-catalogue source at the pixel (lag-L catalogue, within 2.5 px) or a bright source on the pixel in any intervening successor (lags 1 to L-1, within 3 px, same PR920 flux test). This removes ROWSEXCL of ROWSTOT target-lag rows; as the frozen rules anticipated, the intervening test removes most cycle-triple targets at 1084 lags 5-7 and 9 because the predecessor star itself re-sits on the pixel at lags 4 and 8. No target was selected on its lag>=4 pixels, and no required catalogue was missing (0 untestable rows).
- **Stamps and stacks (identical to PR1546 and the lag-2/lag-3 maps).** 41 by 41 pixel stamps at the integer predecessor pixel in the lag-L Level-2 image, sky from the 16-20.5 px ring, DQ masked, validity rules unchanged; shifted controls at (+37,-29) and (-29,+41) px in the same image. Headline template per group is the mean centre stack minus the mean control stack, with the median stack and paired per-target median as diagnostics; A02/A04 aperture sums, 200-resample bootstrap over targets, measured threshold n>=15, detection rule A02 over 3 bootstrap sigma with control-only A02 within 3 sigma of zero. Valid centre stamps pooled over lags 4-9: STAMPSVALID.
PERLAGPARAS
- **Decay ratios.** Template-median ratios against the PR1546 lag-1 median template (overall primary), by lag: DECAYT. Paired per-target diagnostic (PR1546 lag-1 aperture scalars on the valid intersection, lag-1 paired A02 over 30 nJy as PR920), median per-target ratio by lag: DECAYP (counts in the tables). These are compared with the PR920 aperture values at lags 2-3 (0.20 paired at lag 2, 0.13 by ratio of medians at lag 3) and with LAG23TOKEN in the text; they are not the headline template amplitudes. Elapsed time from predecessor is stated per lag in the pair-audit table (1049 steps about 2 min, 1084 steps about 5.5-6 min, longer for one 1084 triple), so lag and elapsed time remain confounded within each program, as at lags 1-3.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 10/20/40 nJy were planted into the first lag-4 successor image of each program with a lag-4 pair (1049 and 1084, 12 per image, 24 total) and recovered with the stamp pipeline. Frozen verdict (stack ratio, frozen in advance because single-stamp scatter at these levels is of order 100 nJy in the 60 s images, per PR1546): PLANTVERDICT. Per-program stack ratios: PLANTPROG. Pooled median ratio PLANTMED; single-plant scatter PLANTSCAT nJy. Supplementary bright set (same images): median ratio BRIGHTMED, stack ratio BRIGHTSTACK (BRIGHTVERDICT the original median band). The stack-level test measures whether the pipeline recovers lag>=4-level signals in aggregate; it does not imply single-stamp lag>=4 fluxes are measurable individually.

## Inferred

A usable very-late latent template for the deep fields is the map set in the main figure: pooled primary mean/median A02 values by lag are tabulated above, falling from the lag-1 values of PR1546 (pooled median-stack A02 64 nJy) through the lag-2/lag-3 values of LAG23TOKEN to the lag>=4 values here. For flagging latents in catalogue work, subtract or flag with these per-lag templates scaled by predecessor saturation and brightness as in the decay law, rather than extrapolating a geometric decay per exposure, because the measured step from lag to lag need not be constant and elapsed gaps differ by program. Program 1062 has no measured lag>=4 template in this release by the same-filter audit (its separated sequences are only two exposures per pointing per filter); a cross-filter lag>=4 latent, if ever measured, would need its own filter-bound calibration and is not implied here. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the program/filter confounding in pooled groups (as PR1546).

## Confidence

Confidence in each pooled lag template rests on the same controls as PR1546: shifted-control stacks from the same images near zero at the tabulated level, a null population at a few nJy, and agreement between mean, median and paired estimators at the quoted values; the frozen detection rule is applied per group exactly as at lags 1-3, and groups failing it are reported as limits. Confidence decreases with lag by construction: more intervening exposures can contribute their own latents to the same pixel (guarded by the frozen intervening-catalogue exclusion, which removes the bulk of the affected cycle-triple targets, but not by any pixel-level separation), the expected signal is at the few-nJy level where template shape is only weakly constrained per detector, and lags 8-9 rest on program 1084 alone with a single-visit elapsed-time confound. Individual per-group mean amplitudes remain outlier-sensitive at small n (median maps shown); the decay ratios inherit the PR1546 lag-1 template uncertainty and the paired diagnostic inherits per-target lag-1 scatter. The planted stack test bounds aggregate bias at lag>=4 levels as tabulated; single-stamp lag>=4 fluxes remain noise-dominated.

## Left out

- Lag 1, lag-2 and lag-3 re-measurement (PR1546 and lag2mapsdeep templates quoted as references; PR1546 aperture scalars used only for the labelled paired decay diagnostic).
- Program 1062 at every lag>=4 (same-filter separated audit 0 of 6 at lags 4-9; cross-filter successors excluded by design, as PR920/PR1546).
- Lag 10 and beyond (audit horizon frozen at lags 4-9 before any stamp was read; later separated successors in the same sequences are not measured here even where headers would pass).
- Same-pointing returns as predecessor-successor separation (cumulative shift at or below 60 arcsec excluded, including the 1084 cycle-triple lags 4 and 8); cross-filter predecessor/successor pairs; predecessor peak-pixel fluence (catalogue saturation flag plus kron AB used throughout); sub-pixel template structure below integer-centre rounding; elapsed-time versus exposure-count separation (near-constant cadence within each program, different across programs).
- wfi06 at lag>=4 (absent from the 1049/1084 rotation and present in the deep fields only through 1062 lag-1/2 rows).
- The full target-by-lag stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures. Mean-stack per-group maps are not shown individually because at n of tens they are outlier-dominated; their amplitudes are tabulated.

## Open questions

- A fluence-based template at lags>=4 (normalising by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens at these lags as it may at lag 1.
- Whether the residual lag>=5 signal separates into a true late decay tail or residual intervening-exposure latents can be tested with predecessor-pixel histories in the intervening images at pixel level, beyond the catalogue exclusion used here (the cycle-triple exclusions show where pixel histories matter most).
- Lag>=4 templates for the other persistencemap programs (1007, 1026, 1043, 1061, Kepler 1087 covered in parallel, M13, bulge, ecliptic and LMC fields measured at lag 1 by other agents) would complete the exposure-time ladder at lag>=4 in map form.

## Reproduce

The attached code bundle contains the dated frozen rules (with any mechanics amendments), the header-only pair audit for lags 4-9, the target carry-over with catalogue contamination exclusions, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors by lag, the median diagnostic, the decay-ratio diagnostic against the lag-1 reference, the planted recovery at lag>=4 levels, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The lag-1 reference tables and aperture scalars are read read-only from the published lag-1 template-map working folders named in the scripts, and the lag-2/lag-3 reference values are read from the lag2mapsdeep working tables named in the generator. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt and tables_radial.txt files.
"""
entry=entry.replace("IDTOKEN",ID).replace("SHORTTOKEN",short).replace("CLAIMTOKEN",claim).replace("BATCHTOKEN",str(len(kept))).replace("REPROTOKEN",repro)
entry=entry.replace("SUMMARYROWS",summary_rows).replace("PILLTOKEN",pill).replace("PERLAGPARAS",perlagParas)
entry=entry.replace("LAG23TOKEN",lag23txt)
entry=entry.replace("ROWSEXCL",fmt(int(TA.excluded.sum()))).replace("ROWSTOT",fmt(len(TA)))
entry=entry.replace("STAMPSVALID","%d valid centre stamps from %d kept target-lag rows (per-lag counts in the tables)"%(int(S.get("n_centre_valid",0)),len(kept)))
entry=entry.replace("DECAYT",", ".join("lag%d/lag1 %s"%(lag,fmt(dec_tmpl(lag).ratio,2) if dec_tmpl(lag) is not None else "unmeasured") for lag in LAGS))
entry=entry.replace("DECAYP",", ".join("lag%d %s"%(lag,fmt(dec_pair(lag).paired_median_ratio_F1gt30,2) if dec_pair(lag) is not None else "unmeasured") for lag in LAGS))
entry=entry.replace("PLANTVERDICT","stack ratio %s %s the frozen [0.80, 1.25] band"%(fmt(fstack,2),("passes" if fpass else "FAILS")))
entry=entry.replace("PLANTPROG",fprog).replace("PLANTMED",fmt(fmed,2)).replace("PLANTSCAT",fmt(fscat))
entry=entry.replace("BRIGHTMED",fmt(bmed,2)).replace("BRIGHTSTACK",fmt(bstack,2)).replace("BRIGHTVERDICT",("passes" if bpass else "fails"))
assert "TOKEN" not in entry, "leftover token"
head=entry.split("reproduce:")[0]
assert "%" not in head, "percent sign in header"
open(D+ID+".md","w").write(entry)
with open(W+"tables.txt","w") as f:
    f.write("### targets_by_lag counts (kept rows by lag/program/sample; excluded counts)\n")
    f.write(TA.groupby(["lag","prog","sample"]).size().to_string()+"\n")
    f.write(TA.groupby(["lag","prog","sample"])["excluded"].sum().to_string()+"\n\n")
    for name,df in [("pair_audit.csv (separated-pair audit lags 4-9, headers only)",PA),("templates_table.csv (mean-stack amplitudes by lag, all groups)",R),("median_table.csv (median-stack diagnostic by lag)",Md),("decay_table.csv (template-median ratios vs PR1546 lag-1; paired diagnostic)",DEC),("planted.csv",P)]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False)); f.write("\n")
with open(W+"tables_radial.txt","w") as f:
    f.write("### radial_table.csv (radial means by lag and group)\n"); f.write(RAD.to_csv(index=False)); f.write("\n")
print("entry written",ID,"claim chars",len(claim),"short chars",len(short),"lags",LAGS)
