import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag7maps1043/"; D=ROOT+"/skydex/muse_lag7maps1043/"
LMW=ROOT+"/work/muse_1043persistencemap/"; L2W=ROOT+"/work/muse_lag2maps1043/"
L4W=ROOT+"/work/muse_lag4maps1043/"; L5W=ROOT+"/work/muse_lag5maps1043/"; L6W=ROOT+"/work/muse_lag6maps1043/"; PW=ROOT+"/work/muse_1043persistence/"
os.makedirs(D,exist_ok=True)
ID="roman-1043-persistence-lag-7-template-maps"
R=pd.read_csv(W+"templates_table.csv"); Md=pd.read_csv(W+"median_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
DEC=pd.read_csv(W+"decay_table.csv")
P=pd.read_csv(W+"planted.csv"); S=json.load(open(W+"summary.json"))
AUD=pd.read_csv(W+"pair_audit.csv"); TB=pd.read_csv(W+"targets_by_lag.csv")
MM=np.load(W+"median_maps.npz")
R1=pd.read_csv(LMW+"templates_table.csv"); M1=pd.read_csv(LMW+"median_table.csv")
R23=pd.read_csv(L2W+"templates_table.csv"); M23=pd.read_csv(L2W+"median_table.csv")
R4=pd.read_csv(L4W+"templates_table.csv"); M4=pd.read_csv(L4W+"median_table.csv")
R5=pd.read_csv(L5W+"templates_table.csv"); M5=pd.read_csv(L5W+"median_table.csv")
R6=pd.read_csv(L6W+"templates_table.csv"); M6=pd.read_csv(L6W+"median_table.csv")
def ov(df,ts,smp,lag=None,lev="overall",grp="all"):
    q=df[(df.level==lev)&(df.group==grp)&(df["sample"]==smp)&(df.tilesamp==ts)]
    if lag is not None and "lag" in df.columns: q=q[q.lag==lag]
    return q.iloc[0] if len(q) else None
def medA02(ts,smp,lag):
    k="overall|all|%s|%s|lag%d|signal_median"%(smp,ts,lag)
    if k not in MM: return np.nan
    yy,xx=np.mgrid[-20:21,-20:21]; rr=np.hypot(xx,yy)
    return float(np.nansum(MM[k][rr<=1.818]))
def medref(df,ts,smp,lag=None):
    q=ov(df,ts,smp,lag)
    return float(q.median_stack_A02_raw) if q is not None else np.nan
def meanref(df,ts,smp,lag=None):
    q=ov(df,ts,smp,lag)
    if q is None: return np.nan,np.nan
    return float(q.A02_raw_nJy),float(q.A02_raw_sigma)
A7p=ov(R,"A","primary",7); A7s=ov(R,"A","sat1618",7); A7n=ov(R,"A","nullpop",7)
B7p=ov(R,"B","primary",7); B7s=ov(R,"B","sat1618",7); B7n=ov(R,"B","nullpop",7)
def detcount(ts,smp):
    q=R[(R.level=="det_pooled")&(R.lag==7)&(R.tilesamp==ts)&(R["sample"]==smp)]
    return int(q.detected.sum()),int(q.measured.sum())
ndA,ndAm=detcount("A","primary"); ndB,ndBm=detcount("B","primary")
ab={}
for ts in ("A","B"):
    ab[(ts,"lt15")]=ov(R,ts,"primary",7,"absub","ab_lt15"); ab[(ts,"1516")]=ov(R,ts,"primary",7,"absub","ab_15_16")
froz=P[P.kind=="frozen"]; bright=P[P.kind=="bright"]
fmed=float(froz.ratio.median()) if len(froz) else np.nan
fstack=float(froz.measured_A02.mean()/froz.expected_A02.mean()) if len(froz) else np.nan
fdiff=float(froz.diff_ratio.median()) if len(froz) and "diff_ratio" in froz else np.nan
bmed=float(bright.ratio.median()) if len(bright) else np.nan
bstack=float(bright.measured_A02.mean()/bright.expected_A02.mean()) if len(bright) else np.nan
fband="PASS" if 0.80<=fstack<=1.25 else "FAIL"
def dec(ts,smp):
    q=DEC[(DEC.tilesamp==ts)&(DEC["sample"]==smp)]
    return q.iloc[0] if len(q) else None
dA=dec("A","primary")
lag1A2v,lag1A2s=meanref(R1,"A","primary")
lag1medA=medref(M1,"A","primary")
lag2medA=medref(M23,"A","primary",2); lag3medA=medref(M23,"A","primary",3)
lag2A2v,lag2A2s=meanref(R23,"A","primary",2); lag3A2v,lag3A2s=meanref(R23,"A","primary",3)
lag4medA=medref(M4,"A","primary",4); lag4A2v,lag4A2s=meanref(R4,"A","primary",4)
lag5medA=medref(M5,"A","primary",5); lag5A2v,lag5A2s=meanref(R5,"A","primary",5)
lag6medA=medref(M6,"A","primary",6); lag6A2v,lag6A2s=meanref(R6,"A","primary",6)
ntot_rows=int(len(TB)); nkeep=int(S.get("n_target_lag_rows",0)); nimg=int(S.get("n_images",0))
nexcl=int(TB.contamL.sum())
dtA_min=float(AUD[AUD.samp=="A"].dt_from_pred_min.min()); dtA_max=float(AUD[AUD.samp=="A"].dt_from_pred_min.max())
dtB_days_min=float(AUD[AUD.samp=="B"].dt_from_pred_min.min()/1440.0); dtB_days_max=float(AUD[AUD.samp=="B"].dt_from_pred_min.max()/1440.0)
disp_min=float(AUD.det_disp_min_px.min()); step_med_max=float(AUD.step_disp_median_px.max())
nmeas=int(R.measured.sum()); ndet=int(R.detected.sum())
# lag-7 successor filters per pair (audit, catalogue/header only)
auf=AUD.copy()
nBswitch=int(((auf.samp=="B")&(auf.succ7_filt!=auf.succ1_filt)).sum())
AfiltA=",".join(sorted(set(auf[auf.samp=="A"].succ7_filt.astype(str))))
# elapsed since last tile-A illumination end, Sample A: pairs.csv dt_lasttile_end_to_succstart + audit dt_from_succ1
PR=pd.read_csv(PW+"pairs.csv",dtype={"pair_id":str})
_a=AUD[AUD.samp=="A"].merge(PR[["pair_id","dt_lasttile_end_to_succstart_min"]],left_on="pair_id",right_on="pair_id",how="left")
elA=(_a.dt_lasttile_end_to_succstart_min.astype(float)+_a.dt_from_succ1_min.astype(float))
elA_min=float(elA.min()); elA_max=float(elA.max())
def detword(q): return "passes" if bool(q.detected) else "does not pass"
def r6(ts,smp,col):
    if dA is None: return np.nan
    return float(getattr(dA,col))
def radstr(lag,ts,smp):
    rad=RAD[(RAD.level=="overall")&(RAD.lag==lag)&(RAD.tilesamp==ts)&(RAD["sample"]==smp)].sort_values("rlo")
    return ", ".join("%.1f (%.0f-%.0f px)"%(r.signal_raw,r.rlo,r.rhi) for r in rad.itertuples())
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, "
 "minus stacked shifted-control stamps from the same successor images, give 2D lag-7 persistence latent template maps for the "
 "program 1043 main pointing only (66.41 s exposures, epochs E1-E3), in the tile-step-separated geometry of the published program 1043 "
 "bracket measurement (PR1412) and its lag-1, lag-2/lag-3, lag-4, lag-5 and lag-6 template-map follow-ups: Sample A, three within-epoch tile steps (F158 last "
 "repeat of a tile to the second F158 exposure of the next tile, the seventh consecutive main-inventory successor after the first tile-B F062 exposure, "
 "start-to-start %.1f-%.1f min from the F158 predecessor, elapsed bracket about %.0f-%.0f min since the last tile-A illumination ended, so the mapped "
 "latent is the combined decayed latent of the tile-A sequence), and "
 "Sample B, three cross-date tile jumps at %.1f-%.1f days (seventh consecutive main-inventory successor; its filter switches for %d of 6 pairs relative "
 "to the lag-1 successor, stated in the entry), reported only as a "
 "separate days-lag bracket and never pooled with Sample A. Lags 1 to 6 are not re-stamped; their published template amplitudes are the "
 "references here. For Sample-A saturated AB<16 predecessors the pooled primary template mean-stack aperture amplitude A02 is "
 "%.0f +/- %.0f nJy at lag 7 (normalised %.2fe-6 of predecessor psf flux, n=%d valid centre stamps); under the frozen detection rule "
 "(mean A02 over 3 bootstrap sigma and control-only A02 within 3 sigma of zero) the lag-7 group %s the rule. Median-stack A02 is "
 "%.1f nJy at lag 7, against published median stacks %.1f nJy (lag 1), %.1f nJy (lag 2), %.1f nJy (lag 3), %.1f nJy (lag 4), %.1f nJy (lag 5) and %.1f nJy (lag 6) "
 "(diagnostic median ratios "
 "lag7/lag1 %.2f, lag7/lag2 %.2f, lag7/lag3 %.2f, lag7/lag4 %.2f, lag7/lag5 %.2f, lag7/lag6 %.2f). Sample-B primary (days lag) gives A02 %.1f +/- %.1f nJy at lag 7, a long-lag bracket "
 "only. The frozen latent-level planted test (10, 20 and 40 nJy expected, 36 plants in real lag-7 successor images) gives stack ratio "
 "%.2f (frozen band 0.80-1.25 on the stack ratio, verdict %s as run), median ratio %.2f, with a supplementary bright set at median %.2f "
 "and a differential diagnostic median %.2f. Sky subtraction here is the clipped-mean ring of the published 1043 bracket measurement, not "
 "the median ring of the deep-fields maps, and normalisation is by predecessor psf flux, as in that measurement."
 % (dtA_min,dtA_max,elA_min,elA_max,dtB_days_min,dtB_days_max,nBswitch,
    A7p.A02_raw_nJy,A7p.A02_raw_sigma,A7p.A02_norm_frac*1e6,int(A7p.n_centre_valid),detword(A7p),
    medA02("A","primary",7),lag1medA,lag2medA,lag3medA,lag4medA,lag5medA,lag6medA,
    r6("A","primary","median_ratio_lag7_over_lag1"),
    r6("A","primary","median_ratio_lag7_over_lag2"),
    r6("A","primary","median_ratio_lag7_over_lag3"),
    r6("A","primary","median_ratio_lag7_over_lag4"),
    r6("A","primary","median_ratio_lag7_over_lag5"),
    r6("A","primary","median_ratio_lag7_over_lag6"),
    B7p.A02_raw_nJy,B7p.A02_raw_sigma,fstack,fband,fmed,bmed,fdiff))
short=("Tile-step lag-7 latent template maps, program 1043: Sample-A primary lag7 A02 %.0f +/- %.0f nJy"%(A7p.A02_raw_nJy,A7p.A02_raw_sigma))
assert len(short)<=120, len(short)
files_code=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
("00_audit_pairs.py","Pair audit: lag-7 successor exposure times, filters and catalogue astrometric displacements (catalogue positions only, no successor pixel flux)"),
("RULES.md","Frozen dated rules (2026-12-14) with scope limits, written before any lag-7 successor pixel stamp was read for this task"),
("01_select.py","Target selection: lag-1 map target rows carried to lag 7 with catalogue-only lag-7 contamination exclusions (successor plus all intervening lags 1 to 6)"),
("02_stack.py","Level-2 range-read lag-7 successor stamp extraction (centre plus two shifted controls per target, clipped-mean ring sky with successor-catalogue exclusion)"),
("stamps_lib.py","Frozen 41x41 stamp extraction, clipped-mean sky ring and aperture definitions (copied verbatim from the lag-2 map agent)"),
("03_templates.py","Frozen mean-stack template maps at lag 7, aperture amplitudes, paired diagnostic, bootstrap errors and detection rule"),
("03b_median.py","Median-stack diagnostic table and median template maps used in the figure"),
("03d_decay.py","Diagnostic lag-7/lag-1, lag-7/lag-2, lag-7/lag-3, lag-7/lag-4, lag-7/lag-5 and lag-7/lag-6 ratios against the published lag-1, lag-2/lag-3, lag-4, lag-5 and lag-6 template tables (Sample A only)"),
("04_planted.py","Planted latent recovery at lag-7 levels: frozen stack-ratio set plus supplementary bright set and differential diagnostic"),
("05_fig.py","Figure script (template maps, per-detector amplitudes, radial profiles)"),
("06_entry.py","Generator of this entry"),
("calio.py","HTTP range reader for Level-2 cal images")]
repro=""
for fn,lab in files_code:
    repro+="  - path: findings/code/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
assets=[("fig1_maps.png","Template maps: Sample-A lag-7 primary mean (headline) and median stacks, Sample-A lag-7 nullpop mean, Sample-B lag-7 primary mean"),
("fig2_detectors.png","Per-detector A02 amplitudes at lag 7 for Samples A and B with bootstrap errors (raw and psf-normalised)"),
("fig3_radial.png","Pooled radial profiles of the template maps at lag 7 (Sample A primary signal and control stack, Sample A null and sat1618, Sample B primary)"),
("tables.txt","All template amplitude tables (mean stack, median diagnostic, radial profiles, decay diagnostics, pair audit, planted recovery)")]
for fn,lab in assets:
    repro+="  - path: findings/assets/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
entry=f"""---
id: {ID}
name: 'Program 1043 main pointing tile-step persistence lag-7 latent template maps'
short_description: '{short}'
claim: '{claim}'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
batch_count: {nkeep}
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/fig2_detectors.png
    label: 'Per-detector lag-7 template amplitudes: Sample A primary, sat1618 and null populations and Sample B primary, raw top and psf-normalised bottom, with bootstrap errors.'
  - src: findings/assets/{ID}/fig3_radial.png
    label: 'Pooled radial profiles at lag 7: Sample A primary, sat1618 and null signal, Sample B primary signal and the Sample A primary control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig1_maps.png
  figure_caption: 'Lag-7 latent template maps (centre stack minus shifted-control stack) for the program 1043 tile-step geometry, Samples A and B never pooled. Sample A lag-7 primary mean stack (headline), lag-7 primary median, lag-7 nullpop mean and Sample B lag-7 primary mean. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Program 1043 main pointing F158 to F158 tile-step lag-7 latent templates
- Program 1043 main pointing sampled cross-date tile jumps lag-7 latent templates
summary_rows:
- label: 'Searched'
  value: '{nkeep} kept target-lag rows of {ntot_rows} ({nexcl} excluded by the frozen lag-7 catalogue contamination tests), primary saturated AB<16, sat1618 saturated AB16-18, nullpop unsaturated AB19-21; {nimg} lag-7 successor detector-images'
  dim: 'Sample A three tile steps (lag 7 at {dtA_min:.1f}-{dtA_max:.1f} min from the F158 predecessor; elapsed bracket about {elA_min:.0f}-{elA_max:.0f} min since last tile-A light) plus Sample B three cross-date jumps at {dtB_days_min:.1f}-{dtB_days_max:.1f} days, never pooled across samples'
- label: 'Sample-A primary template, lag 7 (mean stack)'
  value: 'A02 {A7p.A02_raw_nJy:.0f} +/- {A7p.A02_raw_sigma:.0f} nJy, normalised {A7p.A02_norm_frac*1e6:.2f}e-6 of pred psf; A04 {A7p.A04_raw_nJy:.0f} nJy; peak {A7p.peak_nJy_pix:.1f} nJy/pixel'
  dim: 'n={int(A7p.n_centre_valid)} valid centre stamps; frozen rule {detword(A7p)} (control-stack A02 {A7p.A02_ctrl_raw_nJy:.1f} nJy); paired median {float(A7p.paired_med_A02):.1f} nJy; median-stack A02 {medA02("A","primary",7):.1f} nJy'
- label: 'Lag-1 to lag-6 references and decay diagnostics (Sample A primary)'
  value: 'lag-1 mean A02 {lag1A2v:.0f} +/- {lag1A2s:.0f} nJy, lag-2 mean {lag2A2v:.0f} +/- {lag2A2s:.0f} nJy, lag-3 mean {lag3A2v:.0f} +/- {lag3A2s:.0f} nJy, lag-4 mean {lag4A2v:.0f} +/- {lag4A2s:.0f} nJy, lag-5 mean {lag5A2v:.0f} +/- {lag5A2s:.0f} nJy, lag-6 mean {lag6A2v:.0f} +/- {lag6A2s:.0f} nJy; median stacks {lag1medA:.1f} / {lag2medA:.1f} / {lag3medA:.1f} / {lag4medA:.1f} / {lag5medA:.1f} / {lag6medA:.1f} nJy; median ratios lag7/lag1 {r6("A","primary","median_ratio_lag7_over_lag1"):.2f}, lag7/lag2 {r6("A","primary","median_ratio_lag7_over_lag2"):.2f}, lag7/lag3 {r6("A","primary","median_ratio_lag7_over_lag3"):.2f}, lag7/lag4 {r6("A","primary","median_ratio_lag7_over_lag4"):.2f}, lag7/lag5 {r6("A","primary","median_ratio_lag7_over_lag5"):.2f}, lag7/lag6 {r6("A","primary","median_ratio_lag7_over_lag6"):.2f}'
  dim: 'diagnostics only, lags 1 to 6 not re-stamped; PR1412 quoted lag-2/lag-1 centre-median ratios 0.86 (AB<15) and 1.02 (AB15-16) are aperture brackets, not refit here; no decay law fitted'
- label: 'Sample-A sat1618 and null populations'
  value: 'sat AB16-18 A02 {A7s.A02_raw_nJy:.1f} +/- {A7s.A02_raw_sigma:.1f} nJy, nullpop A02 {A7n.A02_raw_nJy:.1f} +/- {A7n.A02_raw_sigma:.1f} nJy'
  dim: 'median-stack A02 {medA02("A","sat1618",7):.1f} nJy (sat1618) and {medA02("A","nullpop",7):.1f} nJy (nullpop); nullpop is a real control for estimator bias'
- label: 'Sample-A AB subgroups of primary'
  value: 'AB<15 A02 {ab[("A","lt15")].A02_raw_nJy:.0f} +/- {ab[("A","lt15")].A02_raw_sigma:.0f} nJy (n={int(ab[("A","lt15")].n_centre_valid)}), AB15-16 {ab[("A","1516")].A02_raw_nJy:.0f} +/- {ab[("A","1516")].A02_raw_sigma:.0f} nJy (n={int(ab[("A","1516")].n_centre_valid)})'
  dim: 'map-form counterparts of the PR1412 lag-1 brackets (AB<15 DOM 19.9 nJy, AB15-16 DOM 10.0 nJy, quoted)'
- label: 'Sample-B days-lag bracket'
  value: 'primary A02 {B7p.A02_raw_nJy:.1f} +/- {B7p.A02_raw_sigma:.1f} nJy, sat1618 {B7s.A02_raw_nJy:.1f} +/- {B7s.A02_raw_sigma:.1f} nJy, nullpop {B7n.A02_raw_nJy:.1f} +/- {B7n.A02_raw_sigma:.1f} nJy'
  dim: '{dtB_days_min:.1f}-{dtB_days_max:.1f} day lags (lag-7 successor filter switches for {nBswitch} of 6 pairs relative to lag 1; see audit table); long-lag bracket only, never pooled with Sample A and never in a decay ratio; per-detector primary pass count {ndB}/{ndBm} measured'
- label: 'Per-detector coverage (Sample A primary)'
  value: '{ndA} of {ndAm} measured detectors pass the frozen rule; {ndet} of {nmeas} measured groups overall pass'
  dim: 'no detector correction recommended from pooled values'
- label: 'Planted recovery'
  value: 'frozen latent-level stack ratio {fstack:.2f} (band 0.80-1.25, verdict {fband}), median ratio {fmed:.2f}; bright supplementary median {bmed:.2f}, stack {bstack:.2f}; differential diagnostic median {fdiff:.2f}'
  dim: 'n={len(froz)} frozen at 10, 20 and 40 nJy expected A02, n={len(bright)} bright, in real lag-7 successor images; reported as run'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1043 (CAR-201 Ice Characterization, imaging), main pointing; data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target selection reuses the published program 1043 bracket measurement target list (read-only); Level-2 lag-7 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1043 main pointing
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Tile-step lag-7 template (Sample A primary): A02 {A7p.A02_raw_nJy:.0f} +/- {A7p.A02_raw_sigma:.0f} nJy mean stack; days-lag Sample B lag-7 primary {B7p.A02_raw_nJy:.1f} nJy'
reproduce:
  command: 'sh findings/code/{ID}/run_all.sh'
  files:
{repro}---

## Evidence

The published program 1043 bracket measurement (`roman-1043-persistence-latent-measurement`, PR1412) measures forced aperture fluxes at predecessor pixels in the program 1043 main pointing, in the only separated-repeat geometry this program offers: Sample A, three within-epoch tile steps (F158 last repeat of a tile to F062 exposures of the next tile, start-to-start 34.5-35.1 min at the first tile-B exposure, with the predecessor pixel re-illuminated by the intervening tile-A filters so the elapsed bracket is about 10-11 min since the last tile-A illumination to 35 min since the F158 predecessor), and Sample B, three cross-date tile jumps at 3.4-6.8 days. PR1412 detects saturated AB<15 and AB15-16 in Sample A at lag 1 and quotes lag-2/lag-1 centre-median ratios of 0.86 and 1.02 for those groups; it publishes no two-dimensional template map at any lag. The lag-1 template-map follow-up (`roman-1043-persistence-latent-template-map`, muse_1043persistencemap) publishes the 2D stacked latent image at lag 1 only. The lag-2/lag-3 template maps (`roman-1043-persistence-lag-2-lag-3-template-maps`, muse_lag2maps1043) publish lags 2 and 3 only, the lag-4 template maps (`roman-1043-persistence-lag-4-template-maps`, muse_lag4maps1043) publish lag 4 only, and the lag-5 template maps (`roman-1043-persistence-lag-5-template-maps`, muse_lag5maps1043) publish lag 5 only, and the lag-6 template maps (`roman-1043-persistence-lag-6-template-maps`, muse_lag6maps1043, PR1604) publish lag 6 only, each stating the next lag as out of scope. The deep-field lag-4-to-lag-9 template maps (muse_lag4mapsdeep) cover programs 1049/1062/1084 only. This entry is the program 1043 lag-7 template-map product in the same tile-step geometry and with the same frozen stacking estimator; lag-1/2/3/4/5/6 amplitudes are quoted from their tables as decay references and are not re-measured.

## Measured

- **Sample (frozen before any lag-7 successor pixel stamp was read for this task, dated rules in the bundle).** Pairs: PR1412 Sample A (3 tile steps, F158 predecessor, all 18 detectors) carried to the seventh consecutive main-inventory successor on tile B (the second F158 exposure of tile B, about 1.4 min after lag 6 and a filter switch from the F062 lags 1-5), and Sample B (3 cross-date jumps x 2 filters, rotating detector blocks of six) carried to the seventh consecutive main-inventory successor (at lag 7 the filter switches relative to the lag-1 successor for {nBswitch} of 6 pairs; step displacement from lag 1 still small in median, per-pair filters in the audit table); Samples A and B never pooled. Audit (times, filters and catalogue astrometry only): every passing lag-7 successor exists at the same 66.41 s exposure time as its predecessor, per-detector predecessor-to-successor displacements are at least {disp_min:.0f} px, and lag-1-to-lag-7 step displacements are at most {step_med_max:.2f} px in median over detectors. The lag-7 successor filter for Sample A is {AfiltA}; the audit table lists it per pair. Targets: the lag-1 map target rows (PR1412 lag-1-clean isolated predecessors, displacement at least 20 px) carried to lag 7, with frozen additional catalogue-only lag-7 contamination exclusions ({nexcl} of {ntot_rows} target-lag rows excluded; successor at 2.5 px plus all intervening lags 1, 2, 3, 4, 5 and 6 at 3 px, each at its own filter). Primary: saturated AB_psf<16 (the range PR1412 detected); sat1618: saturated AB16-18 (deep-fields definition verbatim); nullpop: unsaturated AB19-21. Normalisation is by predecessor psf_flux (this program compact cache has no kron columns). No target was selected on its lag-7 pixels in this task.
- **Stamps and stacks.** 41 by 41 px Level-2 successor stamps at the integer predecessor pixel in the lag-7 successor images, sky = iteratively clipped MEAN of the 16-20.5 px ring excluding DQ/non-finite pixels and pixels within 3 px of any lag-7 successor catalogue source (the PR1412 estimator; the deep-fields maps use a median ring, stated here as a difference), DQ masking, shifted controls at (+37,-29) and (-29,+41) px in the same image, and the usual validity rules. Aperture amplitudes A02 (radius 1.818 px) and A04 (3.636 px) are sums of the template map (mean centre stack minus mean control stack, the frozen headline estimator); errors are bootstrap over targets (200 resamples, fixed seed). A group is measured only with at least 15 valid centre stamps, and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero. Median stacks and the per-target paired median are diagnostics.
- **Sample-A primary template.** Lag 7 (n={int(A7p.n_centre_valid)} valid centre stamps): mean-stack A02 {A7p.A02_raw_nJy:.0f} +/- {A7p.A02_raw_sigma:.0f} nJy, normalised {A7p.A02_norm_frac*1e6:.2f}e-6 of predecessor psf flux; A04 {A7p.A04_raw_nJy:.0f} nJy; peak {A7p.peak_nJy_pix:.1f} nJy per pixel; control-stack A02 {A7p.A02_ctrl_raw_nJy:.1f} nJy; paired per-target median {float(A7p.paired_med_A02):.1f} nJy; median-stack A02 {medA02("A","primary",7):.1f} nJy; radial signal profile (mean stack, nJy per pixel) {radstr(7,"A","primary")}. Under the frozen detection rule this group {detword(A7p)}. Elapsed bracket: lag 7 is {dtA_min:.1f}-{dtA_max:.1f} min from the F158 predecessor start (about {elA_min:.0f}-{elA_max:.0f} min since the last tile-A illumination ended); the mapped latent is the combined tile-A-sequence latent, not a clean single-exposure decay point. Subgroups in map form (mean stack): AB<15 A02 {ab[("A","lt15")].A02_raw_nJy:.0f} +/- {ab[("A","lt15")].A02_raw_sigma:.0f} nJy (n={int(ab[("A","lt15")].n_centre_valid)}) and AB15-16 {ab[("A","1516")].A02_raw_nJy:.0f} +/- {ab[("A","1516")].A02_raw_sigma:.0f} nJy (n={int(ab[("A","1516")].n_centre_valid)}), against the PR1412 lag-1 brackets (DOM 19.9 and 10.0 nJy) and its quoted lag-2/lag-1 centre-median ratios (0.86 and 1.02); the map A02 is a mean-stack sum, the bracket a difference of medians, so exact equality is not expected.
- **Decay diagnostics (not a decay law).** Median-stack A02 ratios (Sample A primary, this lag 7 against the lag-1 median stack {lag1medA:.1f} nJy, the lag-2 median stack {lag2medA:.1f} nJy, the lag-3 median stack {lag3medA:.1f} nJy, the lag-4 median stack {lag4medA:.1f} nJy, the lag-5 median stack {lag5medA:.1f} nJy and the lag-6 median stack {lag6medA:.1f} nJy): lag7/lag1 = {r6("A","primary","median_ratio_lag7_over_lag1"):.2f}, lag7/lag2 = {r6("A","primary","median_ratio_lag7_over_lag2"):.2f}, lag7/lag3 = {r6("A","primary","median_ratio_lag7_over_lag3"):.2f}, lag7/lag4 = {r6("A","primary","median_ratio_lag7_over_lag4"):.2f}, lag7/lag5 = {r6("A","primary","median_ratio_lag7_over_lag5"):.2f}, lag7/lag6 = {r6("A","primary","median_ratio_lag7_over_lag6"):.2f}. Mean-stack references: lag 1 {lag1A2v:.0f} +/- {lag1A2s:.0f} nJy, lag 2 {lag2A2v:.0f} +/- {lag2A2s:.0f} nJy, lag 3 {lag3A2v:.0f} +/- {lag3A2s:.0f} nJy, lag 4 {lag4A2v:.0f} +/- {lag4A2s:.0f} nJy, lag 5 {lag5A2v:.0f} +/- {lag5A2s:.0f} nJy, lag 6 {lag6A2v:.0f} +/- {lag6A2s:.0f} nJy; mean ratios are tabulated in decay_table.csv but are not interpretable where a denominator is consistent with zero. The lag-6 to lag-7 step in Sample A stays in F158 within tile B, about 1.4 min after lag 6 at {dtA_min:.1f}-{dtA_max:.1f} min elapsed from the F158 predecessor (about {elA_min:.0f}-{elA_max:.0f} min since last tile-A light), so these diagnostics do not fit a decay law; Sample B is never in a ratio.
- **Sat1618 and null populations (Sample A).** Saturated AB16-18: A02 {A7s.A02_raw_nJy:.1f} +/- {A7s.A02_raw_sigma:.1f} nJy (n={int(A7s.n_centre_valid)}), median stack {medA02("A","sat1618",7):.1f} nJy. Unsaturated AB19-21 null: A02 {A7n.A02_raw_nJy:.1f} +/- {A7n.A02_raw_sigma:.1f} nJy (n={int(A7n.n_centre_valid)}), median stack {medA02("A","nullpop",7):.1f} nJy. The null populations are real controls for estimator bias at the predecessor pixel, not by themselves latent measurements.
- **Sample B (days-lag bracket).** Primary: A02 {B7p.A02_raw_nJy:.1f} +/- {B7p.A02_raw_sigma:.1f} nJy (n={int(B7p.n_centre_valid)}), median stack {medA02("B","primary",7):.1f} nJy; sat1618 {B7s.A02_raw_nJy:.1f} +/- {B7s.A02_raw_sigma:.1f} nJy; nullpop {B7n.A02_raw_nJy:.1f} +/- {B7n.A02_raw_sigma:.1f} nJy. Per-detector Sample-B primary pass count under the frozen rule: {ndB} of {ndBm} measured. At {dtB_days_min:.1f}-{dtB_days_max:.1f} day lags the expected latent is effectively zero under any minutes-scale decay, so Sample B is a systematics bracket in map form, never pooled with Sample A and never used in a decay ratio. Its lag-7 successor filter switches relative to lag 1 for {nBswitch} of 6 pairs (see audit table); persistence is a detector effect, so this changes only the sky/catalogue the stamps are read against, stated per pair.
- **Per-detector amplitudes.** Sample-A primary pooled detectors pass the frozen mean-stack rule in {ndA} of {ndAm} measured detectors at lag 7. Across all {nmeas} measured groups at lag 7 exactly {ndet} pass the frozen rule; any passing group is tabulated in templates_table.csv and, at this group count, a small pass count is consistent with multiple-groups false positives and is reported in the tables rather than promoted as a detector finding. Detector, pair and (in Sample B) filter are partially confounded (rotating blocks of six; Sample A is F158 predecessor to F158 successor at lag 7 with F062 intervening lags 1-5 and F158 lag 6 intervening), so no hardware correction is recommended from pooled values, and per-group mean amplitudes at small n are reported with bootstrap errors and median diagnostics in the tables.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 of 10, 20 and 40 nJy were planted into three real lag-7 successor detector-images and recovered with the stamp pipeline ({len(froz)} frozen plants; {len(bright)} bright supplementary plants, {bmed:.2f} median ratio). Frozen verdict against the 0.80-1.25 band on the STACK ratio (mean measured / mean expected; single-stamp ratios at these levels are noise-dominated in individual 66.41 s images, as frozen in advance following the lag-2/lag-4/lag-5/lag-6 levels): stack {fstack:.2f}, median ratio {fmed:.2f} (verdict {fband}). The pre-frozen differential diagnostic (planted minus unplanted at the identical pixel) gives median {fdiff:.2f}; it does not change the frozen verdict. The bright supplementary set gives median {bmed:.2f} and stack {bstack:.2f} against the median-ratio band, reported separately as run.

## Inferred

A usable tile-step latent template at lag 7 for the program 1043 main pointing is: in Sample A, a central concentration for saturated AB<16 predecessors with pooled mean-stack A02 {A7p.A02_raw_nJy:.0f} nJy at lag 7 (median stack {medA02("A","primary",7):.1f} nJy; lag-1/2/3/4/5/6 mean stacks {lag1A2v:.0f} / {lag2A2v:.0f} / {lag3A2v:.0f} / {lag4A2v:.0f} / {lag5A2v:.0f} / {lag6A2v:.0f} nJy for comparison), falling to the control level beyond a few pixels in the radial profile, with the AB16-18 group and the unsaturated null populations at their tabulated levels; in Sample B, a days-lag bracket consistent with the tabulated amplitude. For flagging or subtracting latents in this program at the seventh separated successor, the tabulated Sample-A primary template (with its elapsed bracket of about {elA_min:.0f}-{elA_max:.0f} min since the last tile-A illumination) is the applicable form; it must not be read as a clean lag-7 decay point at about {dtA_min:.0f}-{dtA_max:.0f} min, nor pooled with same-exposure-time lag laws from other programs, because the predecessor pixel was re-illuminated at the same pointing between the F158 predecessor and the tile-B successors, and the lag-6 to lag-7 step within tile B stays in the tile-B F158 block about 1.4 min later.

## Confidence

The frozen mean stack is the headline estimator and its verdict is reported as run for every group, with bootstrap errors, control-only amplitudes, median diagnostics and paired medians tabulated per group so that estimator-dependent readings are visible rather than hidden. The primary Sample-A group {detword(A7p)} the frozen detection rule at lag 7. The map amplitudes are consistent in scale with the lag-1/2/3/4/5/6 templates and PR1412 brackets for the same target selection where the estimators overlap. Confidence limits are: the elapsed-time bracket (combined tile-A sequence, not a single predecessor exposure); cross-filter Sample A (F158 predecessor to F158 lag-7 successor with F062 lags 1-5 and F158 lag 6 intervening, so filter dependence is not separable); Sample B detector/filter confounding; integer-centre rounding under 0.5 px; predecessor peak fluence not measured (saturation flag and psf AB used, as PR920/PR1412); and the frozen latent-level planted verdict {fband} at stack {fstack:.2f} (median {fmed:.2f}, bright supplementary median {bmed:.2f}), which bounds single-stamp reliability but not the stacked templates, whose noise averages down over the tabulated stamp counts. No per-detector hardware correction is recommended from these data. Lag-1/2/3/4/5/6 templates are quoted from their measurements, not re-measured, so lag-7 ratios inherit those measurements estimator and target validity at their lags.

## Left out

- Same-pointing repeats as a predecessor-successor separation (within-date repeats and same-tile returns, displacements at most about 2.5 px), excluded by design and stated here: a latent there sits under its own star, and PR1412 Sample C is the published displacement-only treatment of that regime. The lag-7 successors measured here are separated tile-step repeats (predecessor displacement at least {disp_min:.0f} px; lag-1-to-lag-7 steps at most about {step_med_max:.1f} px in median).
- Lags 1, 2, 3, 4, 5 and 6 (not re-stamped; published/draft tables are the references) and lag >= 8 repeats, out of the frozen scope.
- The F213-last-tile-exposure pair at about 10 min (identified in PR1412 as an open question; the frozen pair list here is PR1412s, unchanged).
- Predecessor peak-pixel fluence (catalogue saturation flag and psf AB used); cross-filter latent colours; sub-pixel template structure below the integer-centre rounding.
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and every staged file is named in reproduce.

## Open questions

- A template for the about-10-min F213-last-exposure pair (PR1412 open question) would separate the elapsed-bracket ambiguity in Sample A.
- A fluence-normalised version (stamps divided by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens relative to the psf-normalised templates here.
- Whether the lag-7 level follows the lag-1 to lag-6 median sequence under a common estimator at a future common re-measurement (not done here, by the frozen lag-7-only scope).

## Reproduce

The attached code bundle contains the dated frozen rules (tile-step scope, Samples A and B never pooled), the pair audit, the target selection from the published lag-1 map target list with lag-7 contamination exclusions, the Level-2 range-read stamp extraction with clipped-mean ring sky, the mean-stack template construction with bootstrap errors, the median diagnostic, the decay diagnostics against the lag-1, lag-2/lag-3, lag-4, lag-5 and lag-6 tables, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
"""
open(D+ID+".md","w").write(entry)
with open(W+"tables.txt","w") as f:
    for name,src in [("templates_table.csv (mean-stack amplitudes, all groups)",W+"templates_table.csv"),
                     ("median_table.csv (median-stack diagnostic)",W+"median_table.csv"),
                     ("radial_table.csv",W+"radial_table.csv"),
                     ("decay_table.csv (diagnostic lag-7 ratios)",W+"decay_table.csv"),
                     ("pair_audit.csv",W+"pair_audit.csv"),
                     ("planted.csv",W+"planted.csv")]:
        f.write("### %s\n"%name); f.write(open(src).read()); f.write("\n")
print("entry written",ID,"claim chars",len(claim))
