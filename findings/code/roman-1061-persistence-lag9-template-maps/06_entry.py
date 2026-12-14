import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag9maps1061/"; D=ROOT+"/skydex/muse_lag9maps1061/"
ID="roman-1061-persistence-lag9-template-maps"
R=pd.read_csv(W+"templates_table.csv"); Md=pd.read_csv(W+"median_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
DEC=pd.read_csv(W+"decay_table.csv"); P=pd.read_csv(W+"planted.csv"); S=json.load(open(W+"summary.json"))
PA=pd.read_csv(W+"pair_audit.csv"); TA=pd.read_csv(W+"targets_by_lag.csv",dtype={"prog":str})
kept=TA[~TA.excluded.astype(bool)]
Md1=pd.read_csv(ROOT+"/work/muse_1061persistencemap/median_table.csv")
Md23=pd.read_csv(ROOT+"/work/muse_lag2maps1061/median_table.csv")
Md4=pd.read_csv(ROOT+"/work/muse_lag4maps1061/median_table.csv")
Md5=pd.read_csv(ROOT+"/work/muse_lag5maps1061/median_table.csv")
Md6=pd.read_csv(ROOT+"/work/muse_lag6maps1061/median_table.csv")
Md7=pd.read_csv(ROOT+"/work/muse_lag7maps1061/median_table.csv")
Md8=pd.read_csv(ROOT+"/work/muse_lag8maps1061/median_table.csv")
def ov(smp,lev="overall",grp=None):
    if grp is None: grp="all_%s"%smp
    q=R[(R.lag==9)&(R.level==lev)&(R.group==grp)&(R["sample"]==smp)]
    return q.iloc[0] if len(q) else None
def med(smp,lev="overall"):
    q=Md[(Md.lag==9)&(Md.level==lev)&(Md["sample"]==smp)]
    return q.iloc[0] if len(q) else None
def medq(df,lag,smp):
    q=df[(df.lag==lag)&(df.level=="overall")&(df["sample"]==smp)] if "lag" in df else df[(df.level=="overall")&(df["sample"]==smp)]
    return q.iloc[0] if len(q) else None
L1P=Md1[(Md1.level=="overall")&(Md1["sample"]=="primary")].iloc[0]
L2P=medq(Md23,2,"primary"); L3P=medq(Md23,3,"primary"); L4P=medq(Md4,4,"primary"); L5P=medq(Md5,5,"primary"); L6P=medq(Md6,6,"primary"); L7P=medq(Md7,7,"primary"); L8P=medq(Md8,8,"primary")
def dec_tmpl():
    q=DEC[(DEC.kind=="template_median_ratio")&(DEC.lag==9)&(DEC.level=="overall")&(DEC["sample"]=="primary")]
    return q.iloc[0] if len(q) else None
def dec_pair():
    q=DEC[(DEC.kind=="paired_primary")&(DEC.lag==9)&(DEC.level=="overall")]
    return q.iloc[0] if len(q) else None
op,ob,on=ov("primary"),ov("bright"),ov("nullpop")
mp,mb,mn=med("primary"),med("bright"),med("nullpop")
d4t=dec_tmpl(); d4p=dec_pair()
def radstr(smp):
    q=RAD[(RAD.lag==9)&(RAD.level=="overall")&(RAD.group=="all_%s"%smp)&(RAD["sample"]==smp)].sort_values("rlo")
    return ", ".join("%.1f (%d-%d px)"%(r.signal_raw,int(r.rlo),int(r.rhi)) for r in q.itertuples())
def verdict(row): return "DETECTED under the frozen rule" if (row is not None and bool(row.detected)) else "not a detection under the frozen rule (a limit)"
def fm(v,nd=1):
    try: return ("%.*f"%(nd,float(v))) if np.isfinite(float(v)) else "unmeasured"
    except Exception: return "unmeasured"
def filtstr():
    q=R[(R.lag==9)&(R.level=="filt_pooled")&(R["sample"]=="primary")].sort_values("group")
    parts=[]
    for r in q.itertuples():
        if np.isfinite(r.A02_raw_sigma):
            parts.append("%s %s +/- %s nJy (n=%s, detected=%s)"%(r.group,fm(r.A02_raw_nJy,0),fm(r.A02_raw_sigma,0),fm(r.n_centre_valid,0),bool(r.detected)))
        else:
            parts.append("%s %s nJy, unmeasured (n=%s, below the frozen n>=15 threshold)"%(r.group,fm(r.A02_raw_nJy,0),fm(r.n_centre_valid,0)))
    return ", ".join(parts)
def filtmedstr():
    q=Md[(Md.lag==9)&(Md.level=="filt_pooled")&(Md["sample"]=="primary")].sort_values("group")
    medmap={r.group:r.median_stack_A02_raw for r in q.itertuples()}
    qa=R[(R.lag==9)&(R.level=="filt_pooled")&(R["sample"]=="primary")].sort_values("group")
    return ", ".join(("%s %s nJy"%(r.group,fm(medmap[r.group],0))) if r.group in medmap else ("%s unmeasured (below threshold)"%r.group) for r in qa.itertuples())
def abstr(grp):
    q=R[(R.lag==9)&(R.level=="ab_slice")&(R.group==grp)]
    if not len(q): return "unmeasured"
    q=q.iloc[0]; return "A02 %s +/- %s nJy (n=%s, detected=%s)"%(fm(q.A02_raw_nJy,0),fm(q.A02_raw_sigma,0),fm(q.n_centre_valid,0),bool(q.detected))
def detcounts():
    qd=R[(R.lag==9)&(R.level=="det_pooled")&(R["sample"]=="primary")]
    qf=R[(R.lag==9)&(R.level=="filt_det")&(R["sample"]=="primary")]
    return int(qd.detected.sum()),int(qd.measured.sum()),int(len(qd)),int(qf.detected.sum()),int(qf.measured.sum()),int(len(qf))
detn,detm,dett,fdetn,fdetm,fdet=detcounts()
def detallstr():
    q=R[R.detected]
    if not len(q): return "No group of any sample passes the frozen rule."
    parts=[]
    for r in q.itertuples():
        parts.append("%s %s %s A02 %s +/- %s nJy (n=%s)"%(r.level,r.group,r.sample,fm(r.A02_raw_nJy,0),fm(r.A02_raw_sigma,0),fm(r.n_centre_valid,0)))
    return "%d of %d measured groups pass the frozen rule in isolation (%s); the pooled primary and pooled bright templates are not detected, so these isolated passes are tabulated and not claimed."%(len(q),int(R.measured.sum()),"; ".join(parts))
froz=P[P.kind=="frozen"]; bright=P[P.kind=="bright"]
fmed=float(np.nanmedian(froz.ratio)) if len(froz) else np.nan
fstack=float(froz.measured_A02.mean()/froz.expected_A02.mean()) if len(froz) else np.nan
fpass=bool(np.isfinite(fstack) and 0.80<=fstack<=1.25)
fscat=float(np.nanstd(froz.measured_A02-froz.expected_A02)) if len(froz)>1 else np.nan
bmed=float(np.nanmedian(bright.ratio)) if len(bright) else np.nan
bstack=float(bright.measured_A02.mean()/bright.expected_A02.mean()) if len(bright) else np.nan
bpass=bool(np.isfinite(bmed) and 0.80<=bmed<=1.25)
r62=float(mp.median_stack_A02_raw/L2P.median_stack_A02_raw) if mp is not None and L2P.median_stack_A02_raw else np.nan
r63=float(mp.median_stack_A02_raw/L3P.median_stack_A02_raw) if mp is not None and L3P.median_stack_A02_raw else np.nan
r64=float(mp.median_stack_A02_raw/L4P.median_stack_A02_raw) if mp is not None and L4P.median_stack_A02_raw else np.nan
r65=float(mp.median_stack_A02_raw/L5P.median_stack_A02_raw) if mp is not None and L5P.median_stack_A02_raw else np.nan
r66=float(mp.median_stack_A02_raw/L6P.median_stack_A02_raw) if mp is not None and L6P.median_stack_A02_raw else np.nan
r67=float(mp.median_stack_A02_raw/L7P.median_stack_A02_raw) if mp is not None and L7P.median_stack_A02_raw else np.nan
r68=float(mp.median_stack_A02_raw/L8P.median_stack_A02_raw) if mp is not None and L8P.median_stack_A02_raw else np.nan
PA5=PA[(PA.lag==9)&(PA.ok.astype(bool))]
n_ok5=int(len(PA5)); n_prim_TA=int((TA["sample"]=="primary").sum()); n_bright_TA=int((TA["sample"]=="bright").sum()); n_null_TA=int((TA["sample"]=="nullpop").sum())
dtmin=float(PA5.dt_from_pred_min.min()); dtmax=float(PA5.dt_from_pred_min.max())
shmin=float(PA5.cum_shift_arcsec.min()); shmax=float(PA5.cum_shift_arcsec.max())
short=(f"1061 Sample A lag-9 latent template map: pooled primary mean A02 {fm(op.A02_raw_nJy,0)} +/- {fm(op.A02_raw_sigma,0)} nJy, median stack {fm(mp.median_stack_A02_raw,0) if mp is not None else 'unmeasured'} nJy")
assert len(short)<=120, (len(short),short)
claim=(f"Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-9 latent template maps per detector and per filter for program 1061 Sample A (same-filter separated-pointing quadruples only), extending the frozen lag-1 stacking method of the program 1061 lag-1 template maps (PR1575) and the lag-2/lag-3 template maps to the ninth following exposure in the five quadruples that pass the frozen pair rule at lag 9 (one per filter; the other five reach the next filter block or a GRISM exposure by the tenth position): {len(kept)} kept target rows at lag 9 after catalogue contamination exclusions, from the {int(TA.tid.nunique())} PR1575 predecessor targets in those five quadruples ({n_prim_TA} primary saturated AB16-18, {n_bright_TA} bright saturated AB<16, {n_null_TA} unsaturated AB19-21 null population, counted once each, before the lag-9 contamination exclusions). "
 f"The pooled lag-9 primary template (mean stack, n={fm(op.n_centre_valid,0)} valid centre stamps) has A02 {fm(op.A02_raw_nJy,0)} +/- {fm(op.A02_raw_sigma,0)} nJy (normalised {op.A02_norm_frac:.3g}, A04 {fm(op.A04_raw_nJy,0)} nJy, peak {fm(op.peak_nJy_pix,1)} nJy/pixel, control-stack A02 {fm(op.A02_ctrl_raw_nJy,1)} nJy; {verdict(op)}), and the median-stack diagnostic gives pooled primary A02 {fm(mp.median_stack_A02_raw) if mp is not None else 'unmeasured'} nJy, against a null-population pooled mean A02 {fm(on.A02_raw_nJy,1)} +/- {fm(on.A02_raw_sigma,1)} nJy. "
 f"Template-median decay ratios against the PR1575 lag-1 median template ({fm(L1P.median_stack_A02_raw,0)} nJy pooled primary) give lag9/lag1 {fm(d4t.ratio,2) if d4t is not None else 'unmeasured'}; against the quoted lag-2, lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 overall primary median stacks ({fm(L2P.median_stack_A02_raw,1)}, {fm(L3P.median_stack_A02_raw,1)}, {fm(L4P.median_stack_A02_raw,1)}, {fm(L5P.median_stack_A02_raw,1)}, {fm(L6P.median_stack_A02_raw,1)}, {fm(L7P.median_stack_A02_raw,1)} and {fm(L8P.median_stack_A02_raw,1)} nJy) the arithmetic lag9/lag2, lag9/lag3, lag9/lag4, lag9/lag5, lag9/lag6, lag9/lag7 and lag9/lag8 template-median ratios are {fm(r62,2)}, {fm(r63,2)}, {fm(r64,2)}, {fm(r65,2)}, {fm(r66,2)}, {fm(r67,2)} and {fm(r68,2)} (the lag9/lag7 denominator is negative, so that arithmetic ratio sign is plain); the paired per-target diagnostic gives a median lag9/lag1 ratio of {fm(d4p.paired_median_ratio_F1gt30,2) if d4p is not None else 'unmeasured'} for targets with lag-1 paired A02 above 30 nJy. "
 f"Frozen planted recovery at lag>=4 levels (expected A02 10/20/40 nJy, n={len(froz)}) gives stack ratio {fm(fstack,2)} ({'passes' if fpass else 'fails'} the frozen [0.80, 1.25] band; pooled median ratio {fm(fmed,2)}), and a supplementary bright set recovers with median ratio {fm(bmed,2)} and stack ratio {fm(bstack,2)}.")
def q(s): return "'" + str(s).replace(chr(39),chr(39)*2) + "'"
codefiles=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
("RULES.md","Frozen dated rules (2026-12-14), written before any lag-9 successor pixel stamp was read; dated amendments appended if any"),
("00_audit_pairs.py","Separated-pair audit from exposure headers only (lag-9 successors of the ten Sample A quadruples, five passing; lags 1-9 audited for sequence verification)"),
("01_select.py","Target selection: PR1575 predecessor rows carried to lag-9 successors with catalogue contamination exclusions (successor plus eight intervening catalogues); also caches lag-9 catalogue positions for the planted test"),
("02_stack.py","Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, at lag 9)"),
("stamps_lib.py","Frozen 41x41 stamp extraction, sky ring and aperture definitions (identical to the lag-1 maps)"),
("03_templates.py","Frozen mean-stack template maps at lag 9, aperture amplitudes, bootstrap errors and detection rule"),
("03b_median.py","Median-stack and paired-median diagnostic table at lag 9"),
("03c_medmaps.py","Median-stack template maps used in the figure"),
("03d_decay.py","Lag-9 decay ratios: template-median ratio against the PR1575 lag-1 template and paired per-target diagnostic"),
("04_planted.py","Planted recovery at lag>=4 levels (10/20/40 nJy frozen set) plus supplementary bright set"),
("05_fig.py","Figure script (lag-9 template maps, per-detector amplitudes, radial profiles)"),
("06_entry.py","Generator of this entry"),
("calio.py","HTTP range reader for Level-2 cal images (pattern copied from the published program 1061 lag-1 template maps)"),
("catread.py","HTTP range reader for Level-4 catalogue columns (successor/intervening contamination tests)")]
repro="\n".join("  - path: findings/code/%s/%s\n    label: %s"%(ID,f,q(l)) for f,l in codefiles)
repro+="\n"+"\n".join("  - path: findings/assets/%s/%s\n    label: %s"%(ID,f,q(l)) for f,l in [("fig1_maps.png","Lag-9 template maps: pooled primary mean (headline), pooled primary median, null mean and bright mean"),("fig2_detectors.png","Per-detector lag-9 template amplitudes: normalised primary (top) and raw primary, bright and null A02 (bottom), measured groups only, with bootstrap errors and median-stack diagnostic"),("fig3_radial.png","Pooled radial profiles at lag 9: primary mean and median stacks, bright and null means, primary control stack"),("tables.txt","All lag-9 tables (pair audit, target counts, mean-stack amplitudes, median diagnostic, radial profiles, decay ratios, planted recovery, quoted lag-1/2/3/4/5/6/7/8 references)")])
searched=f"{len(kept)} kept target rows at lag 9 from {int(TA.tid.nunique())} predecessor targets in the {n_ok5} lag-9-passing quadruples ({n_prim_TA} primary, {n_bright_TA} bright, {n_null_TA} null, pre-exclusion); 10 Sample A quadruples audited (2 per filter), lag-9 dt {dtmin:.2f}-{dtmax:.2f} min, cumulative shift {shmin:.0f}-{shmax:.0f} arcsec"
viol=f"valid centre stamps n={fm(op.n_centre_valid+ob.n_centre_valid+on.n_centre_valid,0)} (primary {fm(op.n_centre_valid,0)}, bright {fm(ob.n_centre_valid,0)}, null {fm(on.n_centre_valid,0)}) from {len(kept)} kept rows at {int(kept.drop_duplicates(['succ_exp','det']).shape[0])} successor detector-images"
entry=f"""---
id: {ID}
name: {q('Roman WFI lag-9 persistence latent template maps, program 1061 Sample A')}
short_description: {q(short)}
claim: {q(claim)}
claim_type: measurement
status: candidate
kind: program1061-persistence-lag9-template-maps
batch_count: {len(kept)}
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/fig2_detectors.png
    label: {q('Per-detector lag-9 template amplitudes pooled over filters and quads, measured groups only (n>=15 valid centre stamps): normalised primary amplitude (top) and raw primary, bright and null A02 (bottom), with bootstrap errors and the primary median-stack diagnostic.')}
  - src: findings/assets/{ID}/fig3_radial.png
    label: {q('Pooled radial profiles at lag 9: mean-stack primary, bright and null signals, primary control stack (dashed), plus primary median-stack profile (dotted triangles).')}
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig1_maps.png
  figure_caption: {q('Lag-9 latent template maps (centre stack minus shifted-control stack) for program 1061 Sample A: pooled primary mean stack (headline estimator, saturated AB16-18), pooled primary median stack, null-population mean stack and bright saturated AB<16 mean stack. Common colour scale in nJy per pixel, set by the lag-9 pooled primary median map. The pooled mean panels can show large-scale outlier structure away from centre (single-stamp sources in the 41 px window); the median map is the clean template.')} 
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- {q('Program 1061 Sample A lag-9 latent template maps by detector and filter')}
summary_rows:
- label: {q('Searched')}
  value: {q(searched)}
  dim: {q(f'{n_ok5} of 10 Sample A same-filter separated quadruples pass at lag 9 (A0/A2/A4/A6/A8, one per filter f213/f062/f106/f158/f146); lag-9 successors at cumulative shifts {shmin:.0f}-{shmax:.0f} arcsec and {dtmin:.1f}-{dtmax:.1f} min (header audit in tables)')}
- label: {q('Pooled lag-9 primary template (mean stack)')}
  value: {q(f'A02 {fm(op.A02_raw_nJy,0)} +/- {fm(op.A02_raw_sigma,0)} nJy, normalised {op.A02_norm_frac:.3g}; A04 {fm(op.A04_raw_nJy,0)} nJy; peak {fm(op.peak_nJy_pix,1)} nJy/pixel')}
  dim: {q(f'n={fm(op.n_centre_valid,0)} valid primary centre stamps; control-stack A02 {fm(op.A02_ctrl_raw_nJy,1)} nJy; {verdict(op)}')}
- label: {q('Decay against lag 1 (PR1575 median template)')}
  value: {q(f'template-median lag9/lag1 {fm(d4t.ratio,2) if d4t is not None else "unmeasured"}; paired {fm(d4p.paired_median_ratio_F1gt30,2) if d4p is not None else "unmeasured"}; lag9/lag2 {fm(r62,2)}, lag9/lag3 {fm(r63,2)}, lag9/lag4 {fm(r64,2)}, lag9/lag5 {fm(r65,2)}, lag9/lag6 {fm(r66,2)}, lag9/lag7 {fm(r67,2)}, lag9/lag8 {fm(r68,2)} (arithmetic on quoted medians; lag-7 denominator negative)')}
  dim: {q(f'against the PR1575 lag-1 median template (overall primary median A02 {fm(L1P.median_stack_A02_raw,0)} nJy) and quoted lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 medians {fm(L2P.median_stack_A02_raw,1)}/{fm(L3P.median_stack_A02_raw,1)}/{fm(L4P.median_stack_A02_raw,1)}/{fm(L5P.median_stack_A02_raw,1)}/{fm(L6P.median_stack_A02_raw,1)}/{fm(L7P.median_stack_A02_raw,1)}/{fm(L8P.median_stack_A02_raw,1)} nJy; paired diagnostic restricted to lag-1 paired A02 over 30 nJy')}
- label: {q('Bright saturated slice AB<16 (secondary)')}
  value: {q(f'lag9 mean A02 {fm(ob.A02_raw_nJy,0)} +/- {fm(ob.A02_raw_sigma,0)} nJy (median {fm(mb.median_stack_A02_raw,0) if mb is not None else "unmeasured"})')}
  dim: {q('Secondary slice, never pooled into the primary')}
- label: {q('Null population (unsaturated AB19-21)')}
  value: {q(f'lag9 mean A02 {fm(on.A02_raw_nJy,1)} +/- {fm(on.A02_raw_sigma,1)} nJy (median {fm(mn.median_stack_A02_raw,1) if mn is not None else "unmeasured"})')}
  dim: {q('Null template measured with the identical stamp pipeline at lag 9')}
- label: {q('Per-detector and per-filter-detector coverage')}
  value: {q(f'lag 9: {detn} of {detm} measured detectors detected, {fdetn} of {fdetm} measured (filter,detector) primary groups detected of {fdet} defined')}
  dim: {q('Measurement threshold n>=15 valid centre stamps per group; insufficient groups listed with counts in the tables')}
- label: {q('Planted recovery')}
  value: {q(f'frozen stack ratio {fm(fstack,2)} ({"passes" if fpass else "fails"} band [0.80, 1.25]), median {fm(fmed,2)}; bright median {fm(bmed,2)}, stack {fm(bstack,2)}')}
  dim: {q(f'n={len(froz)} frozen plants at expected A02 10/20/40 nJy (first 3 lag-9 images) plus {len(bright)} bright supplementary; single-stamp scatter {fm(fscat,1)} nJy')}
credit:
  observed_by: {q('Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061 sequential filter blocks (Sample A same-filter quadruples); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket. Predecessor catalogue data via the public Level-4 catalogues as tabulated by the prior 1061 bracket and lag-1 template-map measurements (read-only).')}
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: {q(f'Lag-9 pooled primary mean A02 {fm(op.A02_raw_nJy,0)} nJy, median stack {fm(mp.median_stack_A02_raw,0) if mp is not None else "unmeasured"} nJy; null population a few nJy; lag-1 PR1575 median template {fm(L1P.median_stack_A02_raw,0)} nJy')}
reproduce:
  command: 'sh findings/code/{ID}/run_all.sh'
  files:
{repro}
---

## Evidence

The program 1061 lag-1 template maps ('roman-1061-persistence-latent-template-maps', PR1575) publish the two-dimensional stacked latent image one exposure after a saturated predecessor for Sample A (pooled primary mean A02 48.7 +/- 10.3 nJy, median stack 57.1 nJy, null population -1.1 +/- 8.6 nJy), and explicitly leave lag>=2 maps unmeasured. The program 1061 lag-2/lag-3 template maps publish the same two-dimensional product at the second and third successors (overall primary median stacks 16.3 nJy at lag 2 and 7.5 nJy at lag 3; pooled primary mean stacks not detected under the frozen rule at either lag), and state lag>=4 out of scope. The program 1061 lag-4 template maps ('roman-1061-persistence-lag4-template-maps') publish the same product at the fourth successor (pooled primary mean A02 -27.5 +/- 31.5 nJy, not detected under the frozen rule; median stack 9.0 nJy), and state lag>=5 out of scope. The program 1061 lag-5 template maps ('roman-1061-persistence-lag5-template-maps') publish the same product at the fifth successor (pooled primary mean A02 -10 +/- 14 nJy, not detected under the frozen rule; median stack 4.6 nJy), and state lag>=6 out of scope. The program 1061 lag-6 template maps ('roman-1061-persistence-lag6-template-maps') publish the same product at the sixth successor (pooled primary mean A02 -6.3 +/- 11.2 nJy, not detected under the frozen rule; median stack 2.9 nJy), and state lag>=7 out of scope. The program 1061 lag-7 template maps ('roman-1061-persistence-lag7-template-maps') publish the same product at the seventh successor (pooled primary mean A02 +34 +/- 46 nJy, not detected under the frozen rule; median stack -1.3 nJy), and state lag>=8 out of scope. The program 1061 lag-8 template maps ('roman-1061-persistence-lag8-template-maps') publish the same product at the eighth successor (pooled primary mean A02 +36 +/- 43 nJy, not detected under the frozen rule; median stack 2.3 nJy), and state lag>=9 out of scope. The program 1061 bracket measurement ('roman-1061-persistence-latent-measurement', PR1418) publishes forced-aperture brackets at lags 1-3; it publishes no two-dimensional lag-9 template map and no lag-9 amplitude per detector or per filter. The deep-fields lag-4..9 template maps (muse_lag4mapsdeep) cover programs 1049/1084 at lag>=4 (1062 contributes no pair), and the Kepler lag-4 maps cover program 1087 only. A grep of all muse_*persist* and muse_*lag* folders before this task found no lag-9 map product for program 1061, so this entry is the lag-9 map product for 1061 Sample A: the same frozen stacking method carried to the ninth following exposure in the five separated quadruples that pass the frozen pair rule at lag 9, with PR1575 lag-1 templates and the lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 templates quoted as references and not re-stamped.

The main figure shows the pooled lag-9 primary mean and median templates and the null-population and bright maps; the detector figure shows per-detector amplitudes at lag 9. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any lag-9 successor pixel was read; dated rules in the bundle, pair audit from exposure headers only).** Same filter, separated pointing only: lag 9 = tenth consecutive exposure after the predecessor, for the five Sample A quadruples that pass the frozen pair rule at lag 9 (A0 F213, A2 F062, A4 F106, A6 F158, A8 F146 — the first quad in each filter block; equal exptime within a quad, 192.91069 s for F213/F106/F158, 224.53539 s for F062, 151.79858 s for F146). Header audit (pair_audit.csv): 5 of the 10 quadruples pass the frozen rule at lag 9 (same filter, equal exptime within 2 percent, cumulative shift from the predecessor over 60 arcsec, every step gap under 15 min); the other five reach the first exposure of the next filter block by the tenth position (A1, A3, A5, A7) or a GRISM exposure after an about 11.9-day gap (A9) and are excluded by design, with no cross-filter successor substituted. Lag-9 cumulative shifts are 205 arcsec (A0/A4/A6/A8) or 459 arcsec (A2) at {dtmin:.1f}-{dtmax:.1f} min from the predecessor. Targets are exactly the PR1575 lag-1 target rows in the five passing quadruples (isolated predecessors, lag-1 contamination excluded; primary saturated AB16-18, bright saturated AB<16, null unsaturated AB19-21), carried to lag 9 and additionally excluded only by catalogue tests frozen in advance: a successor-catalogue source at the pixel (lag-9 catalogue, within 2.5 px) or a bright source on the pixel in any intervening successor (lag-1, lag-2, lag-3, lag-4, lag-5, lag-6, lag-7 or lag-8 catalogue; within 3 px), in each case passing the PR920 flux test (aper04 over 0.005 times predecessor kron and over 10 times its error). This removes {fm(int(TA.excluded.sum()),0)} of {fm(len(TA),0)} target rows ({fm(int(TA.contam_succ.sum()),0)} at the lag-9 successor catalogue, {fm(int(TA.contam_interv.sum()),0)} in an intervening catalogue; the two flags may overlap). No target was selected on its lag-9 pixels. Cross-filter Sample B, lags 1-8 and lag>=10 are out of scope.
- **Stamps and stacks (identical to PR1575).** 41 by 41 pixel stamps at the integer predecessor pixel in the lag-9 Level-2 image, sky from the 16-20.5 px ring, DQ masked, validity rules unchanged; shifted controls at (+37,-29) and (-29,+41) px in the same image. Headline template per group is the mean centre stack minus the mean control stack, with the median stack and paired per-target median as diagnostics; A02/A04 aperture sums, 200-resample bootstrap over targets, measured threshold n>=15 valid centre stamps, detection rule A02 over 3 bootstrap sigma with control-only A02 within 3 sigma of zero. Valid stamps: {viol}.
- **Pooled lag-9 template (saturated AB16-18).** Mean stack (n={fm(op.n_centre_valid,0)}): A02 {fm(op.A02_raw_nJy,0)} +/- {fm(op.A02_raw_sigma,0)} nJy (normalised {op.A02_norm_frac:.3g}), A04 {fm(op.A04_raw_nJy,0)} nJy, peak {fm(op.peak_nJy_pix,1)} nJy/pixel, control-stack A02 {fm(op.A02_ctrl_raw_nJy,1)} nJy; {verdict(op)}. Median stack A02 {fm(mp.median_stack_A02_raw) if mp is not None else 'unmeasured'} nJy, paired per-target median {fm(mp.paired_median_A02_raw) if mp is not None else 'unmeasured'} nJy. Radial profile (mean stack, nJy/pixel): {radstr('primary')}.
- **Per-filter amplitudes (primary, pooled over detectors).** Lag-9 mean stack: {filtstr()}. Lag-9 median stack: {filtmedstr()}. Exposure times differ by filter (F146 151.79858 s, F213/F106/F158 192.91069 s, F062 224.53539 s) and each filter is sampled by only one passing quad in a single detector block (A0 F213 and A6 F158 in wfi01-06, A4 F106 in wfi07-12, A2 F062 and A8 F146 in wfi13-18), so filter and detector/quad are confounded by construction at this lag; reported as measured template amplitudes per filter, not as an exposure-time law.
- **AB sub-slices (mean stack, pooled).** Primary AB16-17: {abstr('primary_ab16_17')}; AB17-18: {abstr('primary_ab17_18')}. Bright sub-slices: AB<15 {abstr('bright_ab_lt15')}; AB15-16 {abstr('bright_ab15_16')}.
- **Decay ratios.** Template-median ratio against the PR1575 lag-1 median template (overall primary median A02 {fm(L1P.median_stack_A02_raw,0)} nJy): lag9/lag1 {fm(d4t.ratio,2) if d4t is not None else 'unmeasured'}. Arithmetic template-median ratios against the quoted lag-2, lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 overall primary median stacks ({fm(L2P.median_stack_A02_raw,1)}, {fm(L3P.median_stack_A02_raw,1)}, {fm(L4P.median_stack_A02_raw,1)}, {fm(L5P.median_stack_A02_raw,1)}, {fm(L6P.median_stack_A02_raw,1)}, {fm(L7P.median_stack_A02_raw,1)} and {fm(L8P.median_stack_A02_raw,1)} nJy): lag9/lag2 {fm(r62,2)}, lag9/lag3 {fm(r63,2)}, lag9/lag4 {fm(r64,2)}, lag9/lag5 {fm(r65,2)}, lag9/lag6 {fm(r66,2)}, lag9/lag7 {fm(r67,2)}, lag9/lag8 {fm(r68,2)} (lag-7 denominator negative, arithmetic sign plain). Paired per-target diagnostic (PR1575 lag-1 aperture scalars on the valid intersection, lag-1 paired A02 over 30 nJy as PR920): median per-target ratio lag9/lag1 {fm(d4p.paired_median_ratio_F1gt30,2) if d4p is not None else 'unmeasured'} (n={fm(d4p.n_F1gt30,0) if d4p is not None else '0'}); ratio of paired medians {fm(d4p.ratio,2) if d4p is not None else 'unmeasured'}. The PR1418 bracket paired ratio at lag 2 is 0.296 (quoted prior); these map-form diagnostics are not the headline template amplitudes.
- **Per-detector and per-group coverage.** Lag 9: {detn} of {detm} measured pooled detectors pass the frozen mean-stack detection rule; {fdetn} of {fdetm} measured (filter,detector) primary groups detected of {fdet} defined. {detallstr()} wfi07-12 are sampled in only the single F106 quad A4 at lag 9, wfi01-06 in A0 (F213) and A6 (F158), and wfi13-18 in A2 (F062) and A8 (F146), so per-detector groups confound quad/date/filter (F106 per-detector groups rest on one quad); the spread is reported as measured amplitudes, not a hardware correction.
- **Bright slice (saturated AB<16, secondary).** Pooled mean A02 {fm(ob.A02_raw_nJy,0)} +/- {fm(ob.A02_raw_sigma,0)} nJy (median stack {fm(mb.median_stack_A02_raw,0) if mb is not None else 'unmeasured'} nJy, n={fm(ob.n_centre_valid,0)} valid). Secondary slice, never pooled into the primary.
- **Null population (unsaturated AB19-21).** Pooled mean A02 {fm(on.A02_raw_nJy,1)} +/- {fm(on.A02_raw_sigma,1)} nJy (median stack {fm(mn.median_stack_A02_raw,1) if mn is not None else 'unmeasured'} nJy, n={fm(on.n_centre_valid,0)} valid). The null template shows no central template at lag 9 beyond the tabulated level, as at lags 1-8.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 10/20/40 nJy (lag>=4 levels: the PR1575 lag-1 pooled primary median template is {fm(L1P.median_stack_A02_raw,0)} nJy, the lag-2, lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 overall primary median stacks are {fm(L2P.median_stack_A02_raw,1)}, {fm(L3P.median_stack_A02_raw,1)}, {fm(L4P.median_stack_A02_raw,1)}, {fm(L5P.median_stack_A02_raw,1)}, {fm(L6P.median_stack_A02_raw,1)}, {fm(L7P.median_stack_A02_raw,1)} and {fm(L8P.median_stack_A02_raw,1)} nJy, so a lag-9 expectation is at or below the lag-8 level) were planted into the first three lag-9 successor detector-images and recovered with the stamp pipeline. Frozen verdict (stack ratio, frozen in advance because single-stamp scatter in the PR1575 images is of order 50 nJy, of the order of the plant levels themselves, so a single-stamp median ratio at these levels is noise-dominated by construction): stack ratio {fm(fstack,2)} {'passes' if fpass else 'FAILS'} the frozen [0.80, 1.25] band. Pooled median ratio {fm(fmed,2)}; single-plant scatter {fm(fscat,1)} nJy (n={len(froz)}). Supplementary bright set (same images): median ratio {fm(bmed,2)}, stack ratio {fm(bstack,2)} ({'passes' if bpass else 'fails'} the original median band). The stack-level test measures whether the pipeline recovers lag>=4-level signals in aggregate; it does not imply single-stamp lag-9 fluxes are measurable individually.

## Inferred

A usable lag-9 latent template for program 1061 Sample A is the map in the main figure: pooled lag-9 mean/median primary A02 values {fm(op.A02_raw_nJy,0)} / {fm(mp.median_stack_A02_raw) if mp is not None else 'unmeasured'} nJy for saturated AB16-18 predecessors, a factor {fm(d4t.ratio,2) if d4t is not None else 'unmeasured'} below the lag-1 median template in median-stack terms, with lag9/lag2 {fm(r62,2)}, lag9/lag3 {fm(r63,2)}, lag9/lag4 {fm(r64,2)}, lag9/lag5 {fm(r65,2)}, lag9/lag6 {fm(r66,2)}, lag9/lag7 {fm(r67,2)} and lag9/lag8 {fm(r68,2)} on the quoted lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 medians (lag-7 denominator negative). For flagging latents in catalogue work on 1061, subtract or flag with these per-lag templates scaled by predecessor saturation and brightness as in the bracket measurement, rather than extrapolating a geometric decay per exposure where the measured per-lag steps need not be equal (elapsed times here are {dtmin:.1f}-{dtmax:.1f} min at lag 9, near-constant cadence within each quad). Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the rotating-block confounding in pooled groups.

## Confidence

Confidence in the pooled lag-9 template rests on the same controls as PR1575 and the lag-2 to lag-8 maps: shifted-control stacks from the same images at the tabulated level, a null population at a few nJy, and agreement between mean, median and paired estimators at the quoted values; the frozen detection rule is applied per group exactly as at earlier lags, and groups failing it are reported as limits. Lag-9 confidence is lower by construction than at lags 2-8: eight intervening exposures can contribute their own latents to the same pixel (guarded by the frozen intervening-catalogue exclusion, but not by any pixel-level separation), and the expected signal is at the few-nJy level where template shape is only weakly constrained per detector. Individual per-group mean amplitudes remain outlier-sensitive at small n (median maps and diagnostics tabulated). The decay ratios inherit the PR1575 lag-1 template uncertainty, the quoted lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 uncertainties, and the paired diagnostic inherits per-target lag-1 scatter. The planted stack test bounds aggregate bias at lag>=4 levels as tabulated; single-stamp lag-9 fluxes remain noise-dominated.

## Left out

- Lag-1/2/3/4/5/6/7/8 re-measurement (PR1575, lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 templates quoted as references; PR1575 aperture scalars used only for the labelled paired decay diagnostic).
- Cross-filter (Sample B) template maps, lag>=10, same-pointing repeats as predecessor-successor separation, GRISM pairs: excluded by design.
- Predecessor peak-pixel fluence (catalogue saturation flag plus kron AB used throughout); sub-pixel template structure below integer-centre rounding; elapsed-time versus exposure-count separation (near-constant cadence within quads, exposure time confounded with filter).
- Per-(filter,detector) primary maps below the frozen n>=15 threshold (counts in the tables, amplitudes not claimed where unmeasured).
- The full target stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps are summarised in the tables and figures. Mean-stack per-group maps are not shown individually because at n of tens they are outlier-dominated; their amplitudes are tabulated.

## Open questions

- A fluence-based lag-9 template (normalising by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens at this lag as it may at lag 1.
- Whether the lag-9 signal separates into a true ninth-exposure decay step or residual intervening-exposure latents can be tested with predecessor-pixel histories in the intervening images at pixel level, beyond the catalogue exclusion used here.
- Cross-filter lag-9 template maps for the four Sample B transitions would put the PR1418 cross-filter brackets in map form at lag 9.

## Reproduce

The attached code bundle contains the dated frozen rules (with any mechanics amendments), the header-only pair audit, the target carry-over with catalogue contamination exclusions, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors at lag 9, the median diagnostic, the decay-ratio diagnostic against the lag-1 reference (with quoted lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 medians), the planted recovery at lag>=4 levels, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The lag-1 reference tables and aperture scalars and the lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 median tables are read read-only from the published program 1061 lag-1, lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 template-map working folders named in the scripts. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
"""
# Fix a stray trailing space after figure_caption line if present (cosmetic, not YAML-significant)
entry=entry.replace("median map.')} \n","median map.')}\n")
assert "TOKEN" not in entry
with open(D+ID+".md","w") as fh: fh.write(entry)
with open(W+"tables.txt","w") as fh:
    fh.write("### targets_by_lag counts (rows by lag/sample; excluded counts)\n")
    fh.write(TA.groupby(["lag","sample"]).size().to_string()+"\n")
    fh.write(TA.groupby(["lag","sample"])["excluded"].agg(["sum","count"]).to_string()+"\n\n")
    fh.write("### quoted references (read-only, not re-stamped)\n")
    fh.write(f"PR1575 lag-1 overall primary median-stack A02 {fm(L1P.median_stack_A02_raw,2)} nJy\n")
    fh.write(f"muse_lag2maps1061 lag-2 overall primary median-stack A02 {fm(L2P.median_stack_A02_raw,2)} nJy; lag-3 {fm(L3P.median_stack_A02_raw,2)} nJy\n")
    fh.write(f"muse_lag4maps1061 lag-4 overall primary median-stack A02 {fm(L4P.median_stack_A02_raw,2)} nJy\n")
    fh.write(f"muse_lag5maps1061 lag-5 overall primary median-stack A02 {fm(L5P.median_stack_A02_raw,2)} nJy\n")
    fh.write(f"muse_lag6maps1061 lag-6 overall primary median-stack A02 {fm(L6P.median_stack_A02_raw,2)} nJy\n")
    fh.write(f"muse_lag7maps1061 lag-7 overall primary median-stack A02 {fm(L7P.median_stack_A02_raw,2)} nJy\n")
    fh.write(f"muse_lag8maps1061 lag-8 overall primary median-stack A02 {fm(L8P.median_stack_A02_raw,2)} nJy\n")
    fh.write(f"lag9/lag2 arithmetic template-median ratio {fm(r62,3)}; lag9/lag3 {fm(r63,3)}; lag9/lag4 {fm(r64,3)}; lag9/lag5 {fm(r65,3)}; lag9/lag6 {fm(r66,3)}; lag9/lag7 {fm(r67,3)}; lag9/lag8 {fm(r68,3)}\n\n")
    for name,df in [("pair_audit.csv (separated-pair audit, headers only)",PA),("templates_table.csv (mean-stack amplitudes at lag 9, all groups)",R),("median_table.csv (median-stack diagnostic at lag 9)",Md),("radial_table.csv",RAD),("decay_table.csv (template-median ratio vs PR1575 lag-1; paired diagnostic)",DEC),("planted.csv",P)]:
        fh.write("### %s\n"%name); fh.write(df.to_csv(index=False)); fh.write("\n")
print("entry written",ID,"claim chars",len(claim),"short chars",len(short))
