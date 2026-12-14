import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapsm13/"; D=ROOT+"/skydex/muse_lag9mapsm13/"
os.makedirs(D,exist_ok=True)
ID="roman-m13-1055-persistence-lag9-latent-template-maps"
R=pd.read_csv(W+"templates_table.csv"); Md=pd.read_csv(W+"median_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
DEC=pd.read_csv(W+"decay_table.csv"); P=pd.read_csv(W+"planted.csv"); S=json.load(open(W+"summary.json"))
PA=pd.read_csv(W+"pair_audit.csv"); TA=pd.read_csv(W+"targets_by_lag.csv",dtype={"prog":str})
kept=TA[~TA.excluded.astype(bool)]
LAG=9
def ov(smp,lev="overall",grp="all"):
    q=R[(R.lag==LAG)&(R.level==lev)&(R.group==grp)&(R["sample"]==smp)]
    return q.iloc[0] if len(q) else None
def med(smp,lev="overall",grp="all"):
    q=Md[(Md.lag==LAG)&(Md.level==lev)&(Md.group==grp)&(Md["sample"]==smp)]
    return q.iloc[0] if len(q) else None
def dec_tmpl():
    q=DEC[(DEC.kind=="template_median_ratio")&(DEC.lag==LAG)&(DEC.level=="overall")&(DEC["sample"]=="primary")]
    return q.iloc[0] if len(q) else None
def dec_pair():
    q=DEC[(DEC.kind=="paired_primary")&(DEC.lag==LAG)&(DEC.level=="overall")]
    return q.iloc[0] if len(q) else None
def fmt(v,nd=0):
    try:
        if v is None or (isinstance(v,float) and not np.isfinite(v)): return "unmeasured"
        return ("%.*f"%(nd,float(v)))
    except Exception: return "unmeasured"
def normstr(o):
    return ("%.2fe-4"%(o.A02_norm_frac*1e4)) if o is not None and np.isfinite(o.A02_norm_frac) else "unmeasured"
def verdict(o):
    return "detected under the frozen rule" if o is not None and bool(o.detected) else "not detected under the frozen rule (reported as a limit)"
def radstr():
    q=RAD[(RAD.lag==LAG)&(RAD.level=="overall")&(RAD["sample"]=="primary")].sort_values("rlo")
    return ", ".join("%.1f (%.0f-%.0f px)"%(r.signal_raw,r.rlo,r.rhi) for r in q.itertuples())
def det_counts(lev):
    q=R[(R.lag==LAG)&(R.level==lev)&(R["sample"]=="primary")]
    return int(q.detected.sum()),int(q.measured.sum()),int(len(q))
def blk_med_str(blk):
    m=med("primary","block",blk)
    return ("%.0f nJy (n=%d)"%(m.median_stack_A02_raw,m.n_centre)) if m is not None else "unmeasured"
op=ov("primary"); on=ov("nullpop"); mp=med("primary"); mn=med("nullpop")
dtmpl=dec_tmpl(); dpair=dec_pair()
detp=det_counts("det_pooled"); detb=det_counts("det_block")
froz=P[P.kind=="frozen"]; bright=P[P.kind=="bright"]
fmed=float(np.nanmedian(froz.ratio)) if len(froz) else np.nan
fstack=float(froz.measured_A02.mean()/froz.expected_A02.mean()) if len(froz) else np.nan
fpass=bool(np.isfinite(fstack) and 0.80<=fstack<=1.25)
fscat=float(froz.measured_A02.std()) if len(froz)>1 else np.nan
bmed=float(np.nanmedian(bright.ratio)) if len(bright) else np.nan
bstack=float(bright.measured_A02.mean()/bright.expected_A02.mean()) if len(bright) else np.nan
bpass=bool(np.isfinite(bmed) and 0.80<=bmed<=1.25)
fblk=", ".join("%s stack %.2f (n=%d)"%(b,float(g.measured_A02.mean()/g.expected_A02.mean()),len(g)) for b,g in froz.groupby("block")) if len(froz) else "unmeasured"
fblocks=sorted(froz.block.unique().tolist()) if len(froz) else []
fplant_claim=("n=%d plants as run (%s)"%(len(froz),"/".join(fblocks))) if fblocks else "no frozen plants executed as run"
fplant_exec=("the %d nov plants only; the oct block is untested by the planted recovery because the oct image yielded no valid source stamp under the frozen top-60 rule"%len(froz)) if fblocks==["nov"] else (("12 plants in each of the oct and nov first lag-9 images") if fblocks==["nov","oct"] else ("no frozen plants executed (no valid source under the frozen top-60 rule in either first image)" if not fblocks else "%d plants in the %s block only"%(len(froz),"/".join(fblocks))))
fplant_dim=("first lag-9 image per block" if fblocks==["nov","oct"] else ("nov first lag-9 image only as run; oct yielded no valid source" if fblocks==["nov"] else ("no plants executed" if not fblocks else "executed blocks: "+"/".join(fblocks))))
fplant_conf=("%s block only as run, n=%d"%("/".join(fblocks),len(froz))) if fblocks else "no plants executed as run"
pa4=PA[PA.lag==LAG]; pa4ok=pa4[pa4.ok==True]; pa4bad=pa4[pa4.ok!=True]
fail_txt=", ".join("%s (separation %.2f arcsec, dt %.0f s)"%(r.pred_id,float(r.sep_arcsec),float(r.dt_s)) for r in pa4bad.itertuples()) or "none"
sep_lo=float(pa4ok.sep_arcsec.min()); sep_hi=float(pa4ok.sep_arcsec.max()); dt_lo=float(pa4ok.dt_s.min()); dt_hi=float(pa4ok.dt_s.max())
# quoted lag-1 reference (read-only published tables)
Md1=pd.read_csv(ROOT+"/work/muse_m13persistencemap/median_table.csv")
q1=Md1[(Md1.level=="overall")&(Md1.group=="all")&(Md1["sample"]=="primary")]
lag1_med=float(q1.median_stack_A02_raw.iloc[0]) if len(q1) else np.nan
R1=pd.read_csv(ROOT+"/work/muse_m13persistencemap/templates_table.csv")
q1m=R1[(R1.level=="overall")&(R1.group=="all")&(R1["sample"]=="primary")]
lag1_mean=float(q1m.A02_raw_nJy.iloc[0]) if len(q1m) else np.nan
lag1_sig=float(q1m.A02_raw_sigma.iloc[0]) if len(q1m) else np.nan
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, "
 "minus stacked shifted-control stamps from the same successor images, give a 2D lag-9 persistence latent template map "
 "for the M13 field in program 1055 (F146, 66.41 s exposures), extending the frozen lag-1 stacking method of the published "
 "M13 lag-1 template maps, and the lag-2/lag-3 method, to the ninth successor of the same separated mosaic predecessors: "
 "%d of the 10 predecessors pass the header audit at lag 9 (%s excluded, stated), %d kept target rows after catalogue "
 "contamination exclusions, %d valid primary centre stamps. The same-pointing stare runs are excluded by design, as at "
 "lags 1-8. The pooled lag-9 primary template (mean stack) has A02 %s +/- %s nJy (normalised %s, A04 %s nJy, peak %s "
 "nJy/pixel, control-stack A02 %s nJy; %s); median-stack diagnostic A02 %s nJy (paired per-target median %s nJy), against "
 "null-population (unsaturated AB19-21) pooled mean A02 %s +/- %s nJy and median-stack %s nJy. Template-median decay "
 "ratio against the published lag-1 median template is %s (overall, primary; lag-1 median-stack A02 %s nJy, mean stack "
 "%s +/- %s nJy); the paired per-target diagnostic gives median lag9/lag1 ratio %s for targets with lag-1 paired A02 "
 "above 30 nJy (n=%s). Per-block lag-9 primary median-stack A02: oct %s, nov %s. Frozen planted recovery at lag-9 levels "
 "(expected A02 10/20/40 nJy, %s) gives stack ratio %s (%s the frozen [0.80, 1.25] band; pooled median ratio %s, "
 "single-plant scatter %s nJy), and a supplementary bright set recovers with median ratio %s and stack ratio %s."
 % (len(pa4ok),fail_txt,len(kept),int(op.n_centre_valid) if op is not None else 0,
    fmt(op.A02_raw_nJy),fmt(op.A02_raw_sigma),normstr(op),fmt(op.A04_raw_nJy),fmt(op.peak_nJy_pix,1),
    fmt(op.A02_ctrl_raw_nJy,1),verdict(op),fmt(mp.median_stack_A02_raw) if mp is not None else "unmeasured",
    fmt(mp.paired_median_A02_raw) if mp is not None else "unmeasured",fmt(on.A02_raw_nJy,1),fmt(on.A02_raw_sigma,1),
    fmt(mn.median_stack_A02_raw,1) if mn is not None else "unmeasured",
    fmt(dtmpl.ratio,2) if dtmpl is not None else "unmeasured",fmt(lag1_med),fmt(lag1_mean),fmt(lag1_sig),
    fmt(dpair.paired_median_ratio_F1gt30,2) if dpair is not None else "unmeasured",
    fmt(dpair.n_F1gt30) if dpair is not None else "0",blk_med_str("oct"),blk_med_str("nov"),
    fplant_claim,fmt(fstack,2),("passes" if fpass else "fails"),fmt(fmed,2),fmt(fscat,1),fmt(bmed,2),fmt(bstack,2)))
short=("M13 1055 lag-9 latent template map, separated mosaics: pooled primary A02 %s nJy (mean stack), median %s nJy"
       % (fmt(op.A02_raw_nJy),fmt(mp.median_stack_A02_raw) if mp is not None else "unmeasured"))
if len(short)>120: short="M13 1055 lag-9 latent template map from separated mosaic predecessors (pooled primary A02 in summary)"
assert len(short)<=120, len(short)
def q(s): return "'" + str(s).replace(chr(39),chr(39)*2) + "'"
codefiles=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
("RULES.md","Frozen dated rules (2026-12-14) with scope limits, written before any lag-9 successor pixel stamp was read"),
("00_audit_pairs.py","Separated-pair header audit lags 1-10 (lag 9 measured; oct A_oct_4 and A_oct_8 fail separation at lag 9; lag 10 audited, not measured); lags 1-3 reproduce PR1419 pairs exactly"),
("01_select.py","Target selection: published M13 lag-1 map target rows carried to lag-9 successors with catalogue contamination exclusions (intervening lags 1-8)"),
("02_stack.py","Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, lag 9)"),
("stamps_lib.py","Frozen 41 by 41 stamp extraction, sky ring and aperture definitions (identical to the lag-1 maps)"),
("03_templates.py","Frozen mean-stack template maps, aperture amplitudes, bootstrap errors and detection rule (lag 9)"),
("03b_median.py","Median-stack and paired-median diagnostic table (lag 9)"),
("03c_medmaps.py","Median-stack template maps used in the figure"),
("03d_decay.py","Lag-9 decay ratios: template-median ratio against the published lag-1 maps and paired per-target diagnostic"),
("04_planted.py","Planted latent recovery at lag-9 levels (10/20/40 nJy frozen set) plus supplementary bright set"),
("05_fig.py","Figure script (lag-9 template maps, per-detector amplitudes, radial profile with quoted lag-1 profile)"),
("06_entry.py","Generator of this entry"),
("calio.py","HTTP range reader for Level-2 cal images (pattern copied from the published M13 lag-1 template maps)"),
("catread.py","HTTP range reader for Level-4 catalogue columns (pattern copied from the published M13 bracket measurement)")]
repro="\n".join("  - path: findings/code/%s/%s\n    label: %s"%(ID,f,q(l)) for f,l in codefiles)
assets=[("fig1_maps.png","Lag-8 template maps: pooled primary mean stack (headline), pooled primary median stack, null-population mean stack and the largest measured per-detector primary median map"),
("fig2_detectors.png","Per-detector lag-9 A02 amplitudes: normalised primary (top) and raw primary versus null population (bottom), with bootstrap errors"),
("fig3_radial.png","Pooled lag-9 radial profiles (primary signal, null signal, primary control stack) with the quoted published lag-1 primary mean profile"),
("tables.txt","All tables (pair audit, mean-stack amplitudes, median diagnostic, radial profiles, decay ratios, target counts, planted recovery)")]
repro+="\n"+"\n".join("  - path: findings/assets/%s/%s\n    label: %s"%(ID,f,q(l)) for f,l in assets)
entry="""---
id: %s
name: %s
short_description: %s
claim: %s
claim_type: measurement
status: candidate
kind: m13-1055-persistence-lag9-latent-template-maps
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
- M13 1055 F146 separated-mosaic lag-9 latent template map
summary_rows:
- label: 'Searched'
  value: %s
  dim: %s
- label: 'Pooled lag-9 primary template (mean stack)'
  value: %s
  dim: %s
- label: 'Decay against lag 1 (published M13 lag-1 median template, quoted)'
  value: %s
  dim: %s
- label: 'Null population (unsaturated AB19-21)'
  value: %s
  dim: 'Null template measured with the identical stamp pipeline at lag 9'
- label: 'Per-detector and per-group coverage'
  value: %s
  dim: 'Measurement threshold n>=15 valid centre stamps per group; insufficient groups listed with counts in the tables'
- label: 'Planted recovery at lag-9 levels'
  value: %s
  dim: %s
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13, F146); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target rows are the published M13 lag-1 template-map target list for the same predecessors (read-only); lag-9 successors are the ninth exposures in the same separated sequences.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: %s
reproduce:
  command: 'sh findings/code/%s/run_all.sh'
  files:
%s
---

## Evidence

The published M13 lag-1 template maps (`roman-m13-1055-persistence-latent-template-maps`) measure the two-dimensional stacked latent image one exposure after a saturated predecessor, per detector and block, from the ten separated mosaic predecessors inside the F146 stare series, and explicitly leave lag 2 and beyond unmeasured in the headline maps. The published M13 lag-2/lag-3 template maps (`roman-m13-1055-persistence-lag2-lag3-template-maps`, batch PR1591) carry the same frozen stacking to lags 2 and 3 on the same predecessors (pooled primary median-stack A02 14.4 nJy at lag 2 and 6.0 nJy at lag 3) and state lag 4 and beyond out of scope. The published M13 lag-4 template maps (`roman-m13-1055-persistence-lag4-latent-template-maps`, batch PR1594) measure lag 4 only on the same predecessors (pooled primary mean-stack A02 -53.6 +/- 21.3 nJy, not detected; median-stack diagnostic +6.0 nJy; template-median lag4/lag1 ratio 0.14) and state lags 5-9 not measured. The M13 lag-5 task (`roman-m13-1055-persistence-lag5-latent-template-maps`) measures lag 5 only on the same predecessors (pooled primary mean-stack A02 -70.2 +/- 34.6 nJy, not detected; median-stack diagnostic +1.1 nJy; 0 of 107 measured groups detected) and states lags 6-9 not measured. The M13 lag-6 task (`roman-m13-1055-persistence-lag6-latent-template-maps`, batched PR1606) measures lag 6 only on the same predecessors (pooled primary mean-stack A02 -40.9 +/- 16.9 nJy, not detected; median-stack diagnostic +2.8 nJy; template-median lag6/lag1 ratio 0.07; 0 of 107 measured groups detected; planted stack ratio 0.943 PASS) and states lags 7-9 not measured. The M13 lag-7 task (`roman-m13-1055-persistence-lag7-latent-template-maps`) measures lag 7 only on the same predecessors, its header audit passes 8 of 10 at lag 7 (A_oct_4 and A_oct_8 fail separation) and states lags 8-9 not measured (pooled primary mean-stack A02 -6.9 +/- 15.1 nJy, not detected; median-stack diagnostic +1.7 nJy; 0 of 103 measured groups detected; planted stack ratio 1.191 PASS, nov-only as run). The M13 lag-8 task (`roman-m13-1055-persistence-lag8-latent-template-maps`) measures lag 8 only on the same predecessors (pooled primary mean-stack A02 -23.5 +/- 15.5 nJy, not detected; median-stack diagnostic +2.5 nJy; template-median lag8/lag1 ratio 0.06; 0 of 103 measured groups detected; planted stack ratio 0.941 PASS, nov-only as run) and states lag 9 not measured. The M13 bracket measurement (`roman-m13-persistence-latent-measurement`, PR1419) measures lag-2 and lag-3 latent fluxes only as forced aperture bracket medians (saturated diff-of-medians lag2/lag1 0.35-0.40, lag3/lag1 0.11-0.14); it publishes no two-dimensional template map at any lag and no lag-4, lag-5, lag-6, lag-7, lag-8 or lag-9 value. The lag4mapsdeep task (lags 4-9) covers programs 1049/1062/1084 only and the parallel lag4mapskep and lag5mapskep tasks cover Kepler tile 1087 only. A grep of skydex_repo/findings before this task found no lag-9 template-map product anywhere, and no M13 lag-9 product. This entry is therefore the M13 lag-9 map product: the same frozen stacking method carried to the ninth successor in the same separated sequences, with the lag4mapsdeep horizon criteria (every step gap under 15 min, elapsed dt under 90 min, intervening-catalogue exclusions over all intervening lags 1-8) and PR1419 aperture decay values, the published lag-1 templates and the published lag-2/lag-3 template medians, lag-4, lag-5, lag-6, lag-7 and lag-8 values quoted as priors and references, not refitted as the headline. The main figure shows the pooled lag-9 primary mean and median templates, the null-population map, and the largest measured per-detector median map. The detector figure shows per-detector amplitudes at lag 9, and the radial figure shows the pooled lag-9 profile against the quoted published lag-1 primary profile. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any lag-9 successor pixel was read; dated rules in the bundle, pair audit from exposure headers only).** Successors are consecutive F146 exposures in each separated sequence: the ninth successor of the eight predecessors passing the audit (same filter, equal 66.41 s exposure, cumulative separation over 10 arcsec, every step gap under 15 min, elapsed dt under 90 min; lag-9 separations %.1f-%.1f arcsec, dt %.0f-%.0f s). The other two predecessors (%s) fail at lag 9 and contribute no template, stated as coverage gaps. Lag 10 is included in the header audit (lags 1-10 in the tables) and is NOT measured here (frozen horizon limit, stated). The same-pointing stare runs themselves are excluded by design, as in the lag-1 maps: a latent there sits under its own star. Predecessor targets are exactly the published lag-1 map rows (isolated, lag-1 contamination excluded; primary saturated AB16-18, null unsaturated AB19-21; %d rows), carried to lag 9 and additionally excluded at lag 9 only by catalogue tests frozen in advance: a lag-9 successor-catalogue source at the pixel (within 2.5 px) or a bright source on the pixel in any intervening successor (lag-1, lag-2, lag-3, lag-4, lag-5, lag-6, lag-7 or lag-8 catalogue, within 3 px), PR920/PR1419 thresholds. This removes %d of %d target rows. No target was selected on its lag-9 pixels.
- **Stamps and stacks (identical to the lag-1 maps).** 41 by 41 pixel stamps at the integer predecessor pixel in the lag-9 Level-2 image, sky from the 16-20.5 px ring, DQ masked, validity rules unchanged; shifted controls at (+37,-29) and (-29,+41) px in the same image. Headline template per group is the mean centre stack minus the mean control stack, with the median stack and paired per-target median as diagnostics (the working estimator in this crowded field at lag 1); A02/A04 aperture sums, 200-resample bootstrap over targets, measured threshold n>=15, detection rule A02 over 3 bootstrap sigma with control-only A02 within 3 sigma of zero. Valid centre stamps at lag 9: %d primary, %d null, from %d kept target rows.
- **Pooled lag-9 template.** Mean stack (n=%d): A02 %s +/- %s nJy (normalised %s), A04 %s nJy, peak %s nJy/pixel, control-stack A02 %s nJy; %s. Median stack A02 %s nJy, paired per-target median %s nJy. Per-block primary median-stack A02: oct %s, nov %s. Radial profile (mean stack, nJy/pixel): %s.
- **Decay against lag 1 (diagnostic).** Template-median ratio lag9/lag1 %s (overall primary; published lag-1 median-stack A02 %s nJy, mean stack %s +/- %s nJy quoted, not refitted). Paired per-target diagnostic (published lag-1 aperture scalars on the valid intersection, lag-1 paired A02 over 30 nJy): median per-target ratio lag9/lag1 %s (n=%s); ratio of paired medians %s. These sit below the PR1419 bracket ladder (lag2/lag1 0.35-0.40, lag3/lag1 0.11-0.14) as a further decay step; they are diagnostics, not the headline template amplitude.
- **Per-detector and per-group coverage.** Lag 9: %d of %d measured pooled detectors pass the frozen detection rule; %d of %d measured (block, detector) primary groups pass. Insufficient groups are listed in the tables with counts, not amplitudes; pooled groups are measured even where per-group counts fall below threshold.
- **Null population.** Unsaturated AB19-21 predecessors measured identically at lag 9: pooled mean A02 %s +/- %s nJy, median-stack %s nJy (n=%d valid). The null template shows no central template beyond the tabulated level, as at lags 1-8.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 10/20/40 nJy (the lag-9 level set kept identical to the lag-2/lag-3, lag-4, lag-5, lag-6, lag-7, lag-8 and deep-field tasks for comparability; the PR1419 ladder puts the lag-9 expectation at or below the few-nJy lag-3/lag-4 level (published lag-5 median 1.1 nJy, lag-6 median 2.8 nJy, lag-7 median 1.7 nJy, lag-8 median 2.5 nJy)) were planted into the first lag-9 successor image of each block (12 per image planned, 24 total planned) and recovered with the stamp pipeline; as run, the executed frozen set is %s. Frozen verdict (stack ratio, frozen in advance because single-stamp scatter in the crowded 66 s images is tens of nJy at lag 1): stack ratio %s (%s the frozen [0.80, 1.25] band). Per-block stack ratios: %s. Pooled median ratio %s; single-plant scatter %s nJy. Supplementary bright set (same images as run): median ratio %s, stack ratio %s (%s the original median band). The stack-level test measures whether the pipeline recovers lag-9-level signals in aggregate; it does not imply single-stamp lag-9 fluxes are measurable individually.

## Inferred

A usable lag-9 latent template for M13 is the map in the main figure: pooled lag-9 mean/median A02 values %s / %s nJy for saturated AB16-18 predecessors, a factor %s below the published lag-1 median template on the template-median diagnostic, with radial profile %s. For flagging latents in catalogue work in this field, use this per-lag template scaled by predecessor saturation and brightness as in the bracket decay law, rather than extrapolating a geometric decay per exposure where the measured lag-3/lag-2 step need not equal the lag-2/lag-1 step (elapsed gaps differ by block: oct lag-9 dt 796-818 s vs nov 792-884 s). Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the block/elapsed-time confounding in pooled groups (as at lag 1).

## Confidence

Confidence in the pooled lag-9 template rests on the same controls as the lag-1 maps: shifted-control stacks from the same images tabulated per group (pooled control-stack A02 %s nJy, so the mean stack is control/outlier-sensitive as at lags 1-8), a null population at the tabulated level, and median and paired diagnostics near zero at the quoted values; the frozen detection rule is applied per group exactly as at lag 1, and groups failing it are reported as limits. Lag-9 confidence is lower by construction than at lags 1-8: eight intervening exposures can contribute their own latents to the same pixel (guarded by the frozen intervening-catalogue exclusion, but not by any pixel-level separation), and the expected signal is at the few-nJy level where template shape is only weakly constrained per detector. Individual per-group mean amplitudes remain outlier-sensitive at small n in this crowded field (median maps shown); the decay ratios inherit the published lag-1 template uncertainty and the paired diagnostic inherits per-target lag-1 scatter. The planted stack test (%s) bounds aggregate bias at lag-9 levels as tabulated; single-stamp lag-9 fluxes remain noise-dominated.

## Left out

- Lag-1, lag-2, lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 re-measurement (published lag-1 templates quoted as the reference and used only for the labelled paired decay diagnostic; published lag-2/lag-3 template medians, the lag-4 values, the lag-5 values, the lag-6 values, the lag-7 values and the lag-8 values from their final tables quoted as priors).
- The failing predecessors at lag 9 (%s; header audit separations under 1 arcsec, stated gaps, not pooled over), and lag 10 although it is included in the header audit (lags 1-10; frozen horizon limit).
- Lag 11 and beyond; cross-filter predecessor/successor pairs; same-pointing stare templates (excluded by design, stated in the Evidence); predecessor peak-pixel fluence (catalogue saturation flag plus kron AB used throughout); sub-pixel template structure below integer-centre rounding; elapsed-time versus exposure-count separation (near-constant cadence within each block, different across blocks).
- The full target stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures. Mean-stack per-group maps are not shown individually because at n of tens they are outlier-dominated in this crowded field; their amplitudes are tabulated.

## Open questions

- A fluence-based lag-9 template (normalising by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens at this lag as it may at lag 1.
- Whether the lag-9 signal separates into a true ninth-exposure decay step or residual intervening-exposure latents can be tested with predecessor-pixel histories in the intervening images at pixel level, beyond the catalogue exclusion used here.
- Lag 10 template maps for the same ten predecessors (header audit lags 1-10 in the bundle) would extend this ladder, as the deep-field lag-4..9 task does for its fields.

## Reproduce

The attached code bundle contains the dated frozen rules, the header-only pair audit, the target carry-over with catalogue contamination exclusions, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors, the median diagnostic, the decay-ratio diagnostic against the lag-1 reference, the planted recovery at lag-9 levels, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images and Level-4 catalogue columns are read by range requests and never written to disk. The lag-1 reference tables and aperture scalars are read read-only from the published M13 lag-1 template-map working folders named in the scripts. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
"""%(ID,q("M13 (program 1055) lag-9 persistence latent template map from separated mosaic predecessors"),q(short),q(claim),len(kept),ID,q("Per-detector lag-9 template amplitudes pooled over the two blocks - normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors."),ID,q("Pooled lag-9 radial profile - primary signal, null-population signal and primary control stack, with the quoted published lag-1 primary mean profile (grey dashed)."),ID,q("Lag-9 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors in program 1055, separated mosaic predecessors only. Left to right - lag-9 pooled primary mean stack (headline), lag-9 pooled primary median stack, lag-9 null-population mean stack, and the largest measured per-detector primary median map. Common colour scale in nJy per pixel."),
q("%d kept target rows (%d primary, %d null) from %d predecessor targets in %d of 10 separated pairs; saturated AB16-18 primary plus unsaturated AB19-21 null population"%(len(kept),int((kept["sample"]=="primary").sum()),int((kept["sample"]=="nullpop").sum()),int(TA.tid.nunique()),len(pa4ok))),
q("Same-pointing stare runs excluded by design; the failing predecessors (%s) excluded at lag 9, stated gaps"%fail_txt),
q("A02 %s +/- %s nJy, normalised %s; A04 %s nJy; peak %s nJy/pixel"%(fmt(op.A02_raw_nJy),fmt(op.A02_raw_sigma),normstr(op),fmt(op.A04_raw_nJy),fmt(op.peak_nJy_pix,1))),
q("n=%s valid primary centre stamps; control-stack A02 %s nJy; %s"%(fmt(op.n_centre_valid) if op is not None else "0",fmt(op.A02_ctrl_raw_nJy,1),verdict(op))),
q("template-median lag9/lag1 %s; paired lag9/lag1 %s (lag-1 paired A02 over 30 nJy, n=%s)"%(fmt(dtmpl.ratio,2) if dtmpl is not None else "unmeasured",fmt(dpair.paired_median_ratio_F1gt30,2) if dpair is not None else "unmeasured",fmt(dpair.n_F1gt30) if dpair is not None else "0")),
q("against the published M13 lag-1 median template (overall primary median-stack A02 %s nJy); paired diagnostic restricted to lag-1 paired A02 over 30 nJy"%fmt(lag1_med)),
q("mean A02 %s +/- %s nJy (median %s, n=%s valid)"%(fmt(on.A02_raw_nJy,1),fmt(on.A02_raw_sigma,1),fmt(mn.median_stack_A02_raw,1) if mn is not None else "unmeasured",fmt(on.n_centre_valid) if on is not None else "0")),
q("%d of %d measured pooled detectors pass the frozen mean-stack detection rule; %d of %d measured (block, detector) primary groups pass"%(detp[0],detp[1],detb[0],detb[1])),
q("frozen stack ratio %s (%s band [0.80, 1.25]), median %s; bright median %s, stack %s"%(fmt(fstack,2),("passes" if fpass else "fails"),fmt(fmed,2),fmt(bmed,2),fmt(bstack,2))),
q("n=%d frozen plants at expected A02 10/20/40 nJy (%s) plus %d bright supplementary; single-stamp scatter %s nJy"%(len(froz),fplant_dim,len(bright),fmt(fscat))),
q("Lag-9 template A02 %s nJy pooled (mean stack); null population at the tabulated level"%fmt(op.A02_raw_nJy)),ID,repro,
sep_lo,sep_hi,dt_lo,dt_hi,fail_txt,int(TA.tid.nunique()),int(TA.excluded.sum()),len(TA),
int(op.n_centre_valid) if op is not None else 0,int(on.n_centre_valid) if on is not None else 0,len(kept),
int(op.n_centre_valid) if op is not None else 0,fmt(op.A02_raw_nJy),fmt(op.A02_raw_sigma),normstr(op),fmt(op.A04_raw_nJy),fmt(op.peak_nJy_pix,1),fmt(op.A02_ctrl_raw_nJy,1),verdict(op),
fmt(mp.median_stack_A02_raw) if mp is not None else "unmeasured",fmt(mp.paired_median_A02_raw) if mp is not None else "unmeasured",
blk_med_str("oct"),blk_med_str("nov"),radstr(),
fmt(dtmpl.ratio,2) if dtmpl is not None else "unmeasured",fmt(lag1_med),fmt(lag1_mean),fmt(lag1_sig),
fmt(dpair.paired_median_ratio_F1gt30,2) if dpair is not None else "unmeasured",fmt(dpair.n_F1gt30) if dpair is not None else "0",
fmt(dpair.ratio,2) if dpair is not None else "unmeasured",
detp[0],detp[1],detb[0],detb[1],
fmt(on.A02_raw_nJy,1),fmt(on.A02_raw_sigma,1),fmt(mn.median_stack_A02_raw,1) if mn is not None else "unmeasured",int(on.n_centre_valid) if on is not None else 0,
fplant_exec,fmt(fstack,2),("passes" if fpass else "FAILS"),fblk,fmt(fmed,2),fmt(fscat,1),fmt(bmed,2),fmt(bstack,2),("passes" if bpass else "fails"),
fmt(op.A02_raw_nJy),fmt(mp.median_stack_A02_raw) if mp is not None else "unmeasured",fmt(dtmpl.ratio,2) if dtmpl is not None else "unmeasured",radstr(),fmt(op.A02_ctrl_raw_nJy,1),fplant_conf,fail_txt)
assert "TOKEN" not in entry
open(D+ID+".md","w").write(entry)
with open(W+"tables.txt","w") as f:
    f.write("### targets_by_lag counts (rows by lag/block/sample; excluded counts)\n")
    f.write(TA.groupby(["lag","block","sample"]).size().to_string()+"\n")
    f.write(TA.groupby(["lag","block","sample"])["excluded"].sum().to_string()+"\n\n")
    for name,df in [("pair_audit.csv (separated-pair audit, headers only, lags 1-9)",PA),("templates_table.csv (mean-stack amplitudes, lag 9, all groups)",R),("median_table.csv (median-stack diagnostic, lag 9)",Md),("radial_table.csv",RAD),("decay_table.csv (template-median ratio vs published lag-1; paired diagnostic)",DEC),("planted.csv",P)]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False)); f.write("\n")
    f.write("### summary.json\n"); f.write(json.dumps(S,indent=1)); f.write("\n")
print("entry written",ID,"claim chars",len(claim),"short chars",len(short))
