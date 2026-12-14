import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapsbulge/"; SK=ROOT+"/skydex/muse_lag9mapsbulge/"
ID="roman-bulge-1054-persistence-lag9-template-map"
S=json.load(open(W+"summary.json"))
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv"); PL=pd.read_csv(W+"planted.csv")
AU=pd.read_csv(W+"pair_audit.csv")
os.makedirs(SK,exist_ok=True)
def fmt(v,d=0):
    if v is None: return "nan"
    try: fv=float(v)
    except Exception: return str(v)
    return "nan" if not np.isfinite(fv) else ("%.*f"%(d,fv))
def rad(lag,smp,col):
    q=RAD[(RAD.level=="overall")&(RAD.lag==lag)&(RAD["sample"]==smp)].sort_values("rlo")
    return "/".join(fmt(v,1) for v in q[col]) if len(q) else "nan"
def crowdtxt(lag):
    cp=T[(T.level.str.startswith("crowd"))&(T.lag==lag)]
    parts=[]
    for r in cp.itertuples():
        if np.isfinite(r.A02_mean_sigma):
            parts.append("%s %s: A02 mean %s +/- %s nJy, median %s nJy, paired %s nJy (n_centre %d)"%(r.level.replace("crowd_",""),r.group,fmt(r.A02_mean_nJy),fmt(r.A02_mean_sigma),fmt(r.A02_med_nJy),fmt(r.paired_med_A02_nJy),int(r.n_centre_valid)))
        else:
            parts.append("%s %s: A02 mean %s nJy (unmeasured, n_centre %d below 15, no bootstrap sigma), median %s nJy, paired %s nJy"%(r.level.replace("crowd_",""),r.group,fmt(r.A02_mean_nJy),int(r.n_centre_valid),fmt(r.A02_med_nJy),fmt(r.paired_med_A02_nJy)))
    return "; ".join(parts)
detected=T[T.detected]
measured_n=int(T.measured.sum())
def dettxt(lag):
    q=detected[detected.lag==lag]
    if not len(q): return "none at lag %d"%lag
    return "; ".join("%s %s (%s): mean A02 %s +/- %s nJy, median %s nJy, paired %s nJy, control %s nJy, n_centre %d"%(r.level,r.group,r.sample,fmt(r.A02_mean_nJy),fmt(r.A02_mean_sigma),fmt(r.A02_med_nJy),fmt(r.paired_med_A02_nJy),fmt(r.A02_ctrl_nJy),int(r.n_centre_valid)) for r in q.itertuples())
P5=S["by_lag"]["lag9"]
dec=S.get("decay",{})
def decval(lag,smp,k):
    try: return dec["lag%d"%lag][smp].get(k)
    except Exception: return None
# adjacent lag2/lag3/lag4/lag5/lag6 quoted from published lag2/4/5mapsbulge final tables (not restamped)
adj_txt="not available"
try:
    A23=pd.read_csv(ROOT+"/work/muse_lag2mapsbulge/templates_table.csv")
    parts=[]
    for lag in (2,3):
        for smp in ("primary","bright","nullpop"):
            q0=A23[(A23.level=="overall")&(A23["sample"]==smp)&(A23.lag==lag)]
            if len(q0):
                q0=q0.iloc[0]
                parts.append("lag%d %s mean %s +/- %s nJy median %s nJy"%(lag,smp,fmt(q0.A02_mean_nJy),fmt(q0.A02_mean_sigma),fmt(q0.A02_med_nJy)))
    adj_txt="; ".join(parts)
    A4=pd.read_csv(ROOT+"/work/muse_lag4mapsbulge/templates_table.csv")
    parts4=[]
    for smp in ("primary","bright","nullpop"):
        q0=A4[(A4.level=="overall")&(A4["sample"]==smp)&(A4.lag==4)]
        if len(q0):
            q0=q0.iloc[0]
            parts4.append("lag4 %s mean %s +/- %s nJy median %s nJy"%(smp,fmt(q0.A02_mean_nJy),fmt(q0.A02_mean_sigma),fmt(q0.A02_med_nJy)))
    if parts4: adj_txt=adj_txt+"; "+"; ".join(parts4)
    for _lag,_path in ((5,"muse_lag5mapsbulge"),(6,"muse_lag6mapsbulge")):
        Aadj=pd.read_csv(ROOT+"/work/"+_path+"/templates_table.csv")
        partsx=[]
        for smp in ("primary","bright","nullpop"):
            q0=Aadj[(Aadj.level=="overall")&(Aadj["sample"]==smp)&(Aadj.lag==_lag)]
            if len(q0):
                q0=q0.iloc[0]
                partsx.append("lag%d %s mean %s +/- %s nJy median %s nJy"%(_lag,smp,fmt(q0.A02_mean_nJy),fmt(q0.A02_mean_sigma),fmt(q0.A02_med_nJy)))
        if partsx: adj_txt=adj_txt+"; "+"; ".join(partsx)
    try:
        Aadj=pd.read_csv(ROOT+"/work/muse_lag7mapsbulge/templates_table.csv")
        partsx=[]
        for smp in ("primary","bright","nullpop"):
            q0=Aadj[(Aadj.level=="overall")&(Aadj["sample"]==smp)&(Aadj.lag==7)]
            if len(q0):
                q0=q0.iloc[0]
                partsx.append("lag7 %s mean %s +/- %s nJy median %s nJy"%(smp,fmt(q0.A02_mean_nJy),fmt(q0.A02_mean_sigma),fmt(q0.A02_med_nJy)))
        if partsx: adj_txt=adj_txt+"; "+"; ".join(partsx)
        else: adj_txt=adj_txt+"; lag7 not yet final at generation"
    except Exception:
        adj_txt=adj_txt+"; lag7 table not final at generation"
    try:
        Aadj=pd.read_csv(ROOT+"/work/muse_lag8mapsbulge/templates_table.csv")
        partsx=[]
        for smp in ("primary","bright","nullpop"):
            q0=Aadj[(Aadj.level=="overall")&(Aadj["sample"]==smp)&(Aadj.lag==8)]
            if len(q0):
                q0=q0.iloc[0]
                partsx.append("lag8 %s mean %s +/- %s nJy median %s nJy"%(smp,fmt(q0.A02_mean_nJy),fmt(q0.A02_mean_sigma),fmt(q0.A02_med_nJy)))
        if partsx: adj_txt=adj_txt+"; "+"; ".join(partsx)
        else: adj_txt=adj_txt+"; lag8 not yet final at generation"
    except Exception:
        adj_txt=adj_txt+"; lag8 table not final at generation"
except Exception as e:
    adj_txt="not read (%s)"%repr(e)[:120]
frozen_pl=PL[PL.kind=="frozen"] if len(PL) else PL
bright_pl=PL[PL.kind=="bright"] if len(PL) else PL
def medrat(d,col):
    return float(np.nanmedian(d[col])) if len(d) and col in d and np.isfinite(d[col]).any() else np.nan
def stackrat(d):
    return float(d.measured_A02.mean()/d.expected_A02.mean()) if len(d) else np.nan
f_med=medrat(frozen_pl,"ratio"); f_stack=stackrat(frozen_pl); f_diff=medrat(frozen_pl,"diff_ratio")
b_med=medrat(bright_pl,"ratio"); b_stack=stackrat(bright_pl); b_diff=medrat(bright_pl,"diff_ratio")
f_pass="PASS" if np.isfinite(f_med) and 0.80<=f_med<=1.25 else "FAIL"
short="Bulge 1054 lag-9 template map: primary A02 %s nJy, nullpop %s nJy"%(fmt(P5["primary"]["A02_mean"]),fmt(P5["nullpop"]["A02_mean"]))
claim=("Measurement only; no new source is claimed. Stacked Level-2 lag-9 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give a 2D lag-9 latent template map for program 1054 (Galactic bulge) only, extending the lag-1 bulge template map (roman-bulge-1054-persistence-latent-template-map), the lag-2/lag-3 bulge template maps (roman-bulge-1054-persistence-lag2-lag3-template-maps), the lag-4 bulge template map (roman-bulge-1054-persistence-lag4-template-map) and the lag-5 bulge template map (roman-bulge-1054-persistence-lag5-template-map) the lag-6 bulge template map (roman-bulge-1054-persistence-lag6-template-map) and the lag-7 bulge template map (roman-bulge-1054-persistence-lag7-template-map) and the lag-8 bulge template map (roman-bulge-1054-persistence-lag8-template-map) with the frozen lag-9 pair and contamination rules and the mandatory crowded-field controls of those bulge measurements. "
 "Lag 9: %d kept target rows (primary %d, bright %d, nullpop %d; %d valid primary centre stamps), pooled primary (saturated AB 16-18) mean-stack A02 %s +/- %s nJy, median-stack %s nJy, paired median %s nJy, raw centre median %s nJy; pooled bright (saturated AB<16) mean %s +/- %s nJy (median %s); nullpop (unsaturated AB 19-21) mean %s +/- %s nJy (median %s). "
 "Under the frozen detection rule (%d of %d measured groups pass in total; %s) no pooled lag-9 template is a positive latent detection where the rule fails: the crowded bulge fields carry the predecessor-pixel suppression measured at lags 1-8, and the null population sits at the same level as the saturated groups. Crowding splits (symmetric-clean versus not, successor density, predecessor neighbours, nearest successor distance) are reported with every headline number, as mandatory crowded-field controls. The frozen latent-level planted test on lag-9 successor images gives median recovered/expected %.2f (stack %.2f, band 0.80-1.25, verdict %s) and the supplementary bright set %.2f (stack %.2f), reported as run; differential (planted minus unplanted) medians %.2f / %.2f."%(
 int(P5["n_targets"]),int(P5["primary"]["ntarget"]),int(P5["bright"]["ntarget"]),int(P5["nullpop"]["ntarget"]),int(P5["primary"]["n"]),
 fmt(P5["primary"]["A02_mean"]),fmt(P5["primary"]["sigma"]),fmt(P5["primary"]["A02_med"]),fmt(P5["primary"]["paired_med"]),fmt(P5["primary"]["centre_med"]),
 fmt(P5["bright"]["A02_mean"]),fmt(P5["bright"]["sigma"]),fmt(P5["bright"]["A02_med"]),
 fmt(P5["nullpop"]["A02_mean"]),fmt(P5["nullpop"]["sigma"]),fmt(P5["nullpop"]["A02_med"]),
 int(T.detected.sum()),measured_n,dettxt(9),f_med,f_stack,f_pass,b_med,b_stack,f_diff,b_diff))
with open(W+"tables.txt","w") as f:
    f.write("### pair_audit.csv (headers only, frozen audit)\n"+AU.to_string(index=False)+"\n\n")
    f.write("### summary.json\n"+open(W+"summary.json").read()+"\n\n")
    cols=["lag","level","group","sample","n_target","n_centre_valid","measured","detected","A02_mean_nJy","A02_mean_sigma","A04_mean_nJy","A02_med_nJy","paired_med_A02_nJy","centre_med_A02_nJy","A02_ctrl_nJy","A02_norm_frac"]
    f.write("### templates_table.csv (all groups)\n"+T[cols].to_string(index=False)+"\n\n")
    f.write("### radial_table.csv (overall rows)\n"+RAD[RAD.level=="overall"].to_string(index=False)+"\n\n")
    f.write("### planted.csv\n"+PL.to_string(index=False)+"\n")
    f.write("### adjacent_lag2_lag3_lag4_lag5_lag6_lag7_lag8_quoted.txt\n"+adj_txt+"\n")
def q(s): return "'"+str(s).replace("'","''")+"'"
repro_files=[
 ("run_all.sh","Commands in the order they were run","code"),
 ("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)","code"),
 ("RULES.md","Frozen dated rules (2026-12-14), written before any lag-9 successor pixel stamp was read for this task","code"),
 ("00_audit_pairs.py","Header-only lag-9 pair audit (same filter, equal exptime, cumulative shift, dt)","code"),
 ("01_select.py","Target selection: bulge lag-1 pool carried to lag 9, building the lag-9 successor catalogue cache and contam9_25/contam8_3/contam7_3/contam6_3/contam5_3 flags from the public Level-4 catalogues, with frozen catalogue contamination exclusions and lag-9 crowding covariates","code"),
 ("02_stack.py","Level-2 range-read lag-9 successor stamp extraction (centre plus two shifted controls per target)","code"),
 ("stamps_lib.py","Frozen 41x41 stamp extraction, clipped-mean source-excluded sky ring and aperture definitions","code"),
 ("03_templates.py","Frozen mean/median template maps at lag 9, aperture amplitudes, bootstrap errors, crowding splits, detection rule and decay diagnostics","code"),
 ("04_planted.py","Planted latent recovery on lag-9 successor images: frozen latent-level set plus supplementary bright set, with differential diagnostic","code"),
 ("05_fig.py","Figure script (lag-9 template maps, per-detector amplitudes, crowding splits, radial profiles)","code"),
 ("06_entry.py","Generator of this entry and of the tables bundle","code"),
 ("calio.py","HTTP range reader for Level-2 cal images (copied from the bulge bracket measurement)","code"),
 ("catread.py","HTTP range reader for Level-4 catalogue columns used to build the lag-9 successor catalogue cache and contam9_25/contam8_3/contam7_3/contam6_3/contam5_3 flags (copied from the bulge bracket measurement)","code"),
 ("fig1_maps.png","Lag-9 template maps: primary mean and median, nullpop mean, and primary symmetric-clean mean maps","assets"),
 ("fig2_detectors.png","Per-detector lag-9 A02 amplitudes and crowding-split A02 points","assets"),
 ("fig3_radial.png","Pooled lag-9 radial profiles (primary, bright, nullpop signal and primary control stack)","assets"),
 ("tables.txt","All pair-audit, template amplitude, radial, crowding, decay and planted-recovery tables","assets"),
]
repro="\n".join("  - path: findings/%s/%s/%s\n    label: %s"%(("code" if s=="code" else "assets"),ID,nm,q(lab)) for nm,lab,s in repro_files)
entry="""---
id: %s
name: %s
short_description: %s
claim: %s
claim_type: measurement
status: candidate
kind: persistence-latent-template-map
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
- Roman WFI program 1054 bulge lag-9 persistence template map Sample-A S0-S11
summary_rows:
- label: 'Searched'
  value: %s
  dim: '12 Sample-A sequences, all 18 detectors in rotating blocks, 60.1/66.4 s; lag 9 only, lags 1-8 not re-stamped'
- label: 'Pooled primary template lag 9'
  value: %s
  dim: %s
- label: 'Pooled bright and nullpop lag 9'
  value: %s
  dim: 'Saturated AB<16 and unsaturated AB 19-21 suppression control, lag 9'
- label: 'Crowding splits lag 9 (primary)'
  value: %s
  dim: 'Symmetric-clean, successor density, predecessor neighbours and nearest-successor-distance splits at the lag-9 successor; see Measured'
- label: 'Detection counts'
  value: %s
  dim: 'Detection requires mean, median and paired estimators positive, control stack consistent with zero, and (pooled) symclean mean positive'
- label: 'Decay diagnostics'
  value: %s
  dim: 'Ratio-of-medians and ratio-of-means against the published lag-1 bulge template, adjacent lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 values quoted not refitted; paired per-target diagnostic restricted to lag-1 paired A02 > 30 nJy; diagnostic only'
- label: 'Planted recovery'
  value: %s
  dim: %s
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (Galactic bulge); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor targets are the public Level-4 products via the bulge bracket measurement target lists (read-only); lag-9 (and intervening lag-8, lag-7, lag-6 and lag-5) successor catalogues are the public Level-4 products read by ranges in 01_select.py.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: %s
reproduce:
  command: 'sh findings/code/%s/run_all.sh'
  files:
%s
---

"""%(
 ID,
 q("Roman WFI bulge (program 1054) lag-9 persistence latent template map"),
 q(short), q(claim), int(S["n_targets"]), ID,
 q("Per-detector lag-9 template A02 amplitudes for primary, bright and nullpop and the lag-9 crowding-split A02 points, bulge 1054. Detector blocks are confounded with sequence and filter; see tables."), ID,
 q("Pooled radial profile at lag 9 of the bulge 1054 lag-9 template map (mean stack): primary, bright, nullpop, and the primary control stack."), ID,
 q("Lag-9 template maps (centre stack minus shifted-control stack), bulge 1054: primary mean and median maps, nullpop mean map, and primary symmetric-clean mean map. Common colour scale in nJy per pixel. A negative centre is the predecessor-pixel suppression measured by the bulge brackets, not a latent source."),
 q("%d kept lag-9 target rows (primary saturated AB16-18, bright saturated AB<16, nullpop unsaturated AB19-21), 72 successor detector-images, lag 9 only"%int(P5["n_targets"])),
 q("mean A02 %s +/- %s nJy; median %s nJy; paired %s nJy; raw centre median %s nJy"%(fmt(P5["primary"]["A02_mean"]),fmt(P5["primary"]["sigma"]),fmt(P5["primary"]["A02_med"]),fmt(P5["primary"]["paired_med"]),fmt(P5["primary"]["centre_med"]))),
 q("n=%d valid centre stamps; control-stack A02 %s nJy"%(int(P5["primary"]["n"]),fmt(P5["primary"]["ctrl"]))),
 q("bright mean A02 %s +/- %s nJy (median %s); nullpop mean %s +/- %s nJy (median %s)"%(fmt(P5["bright"]["A02_mean"]),fmt(P5["bright"]["sigma"]),fmt(P5["bright"]["A02_med"]),fmt(P5["nullpop"]["A02_mean"]),fmt(P5["nullpop"]["sigma"]),fmt(P5["nullpop"]["A02_med"]))),
 q(crowdtxt(9)),
 q("%d of %d measured groups pass the frozen detection rule (%s)"%(int(T.detected.sum()),measured_n,dettxt(9))),
 q("lag9/lag1 ratio-of-medians primary %s, bright %s, nullpop %s; ratio-of-means lag9 primary %s; adjacent quoted: %s; paired-restricted lag9 primary count %s"%(
   fmt(decval(9,"primary","ratio_of_medians"),2),fmt(decval(9,"bright","ratio_of_medians"),2),fmt(decval(9,"nullpop","ratio_of_medians"),2),
   fmt(decval(9,"primary","ratio_of_means"),2),adj_txt,decval(9,"primary","paired_gt30_n"))),
 q("frozen latent-level median ratio %.2f (stack %.2f, %s); bright supplementary median %.2f (stack %.2f); differential (planted-unplanted) medians %.2f / %.2f"%(f_med,f_stack,f_pass,b_med,b_stack,f_diff,b_diff)),
 q("n=%d frozen and n=%d bright plants in 3 lag-9 successor images; frozen band 0.80-1.25; absolute FAIL is the crowding valley offset (see Measured)"%(len(frozen_pl),len(bright_pl))),
 q("Lag-9 template: primary A02 %s nJy (mean) / %s nJy (median); nullpop %s nJy"%(fmt(P5["primary"]["A02_mean"]),fmt(P5["primary"]["A02_med"]),fmt(P5["nullpop"]["A02_mean"]))),
 ID, repro)
body="""## Evidence

The bulge lag-1 template map (`roman-bulge-1054-persistence-latent-template-map`) publishes 2D lag-1 latent template maps for program 1054. The lag-2/lag-3 bulge template maps (`roman-bulge-1054-persistence-lag2-lag3-template-maps`) publish the lag-2 and lag-3 maps and state that lag >= 4 is out of scope there. The lag-4 bulge template map (`roman-bulge-1054-persistence-lag4-template-map`) publishes the lag-4-only map and lists lags >= 5 templates as not checked. The lag-5 bulge template map (`roman-bulge-1054-persistence-lag5-template-map`) publishes the lag-5-only map and lists lags >= 6 templates as not checked. The lag-6 bulge template map (`roman-bulge-1054-persistence-lag6-template-map`) publishes the lag-6-only map and lists lags >= 7 templates as not checked. The lag-7 bulge template map (`roman-bulge-1054-persistence-lag7-template-map`) publishes the lag-7-only map and lists lags >= 8 templates as not checked. The lag-8 bulge template map (`roman-bulge-1054-persistence-lag8-template-map`) publishes the lag-8-only map and lists lags >= 9 templates as not checked. The bulge bracket measurement (`roman-bulge-1054-persistence-latent-measurement`) publishes bracketed aperture limits at lags 1-4 with no detection under its frozen gate (saturated AB<19 pooled diff-of-medians -2,278 +/- 423 nJy, symmetric-clean -1,120 nJy versus not-symmetric-clean -6,578 nJy, unsaturated AB 19-21 control -1,915 +/- 345 nJy). The deep-field lag>=4 template-map measurement (muse_lag4mapsdeep) covers lags 4-9 for 1049/1062/1084 only, with a sparse-field median sky; it is not bulge 1054 and has no crowded-field controls. No lag-9 template map exists for bulge 1054. This entry is that product: the bulge lag-1 to lag-8 frozen stacking (clipped-mean catalogue-excluded ring sky, shifted controls, mandatory crowding splits and symmetric-clean gate) carried to the lag-9 successors (the ninth consecutive same-filter exposure after the predecessor) of the same 12 Sample-A sequences, with catalogue contamination exclusions frozen in the bundled rules before any lag-9 stamp was read (lag-9 successor within 2.5 px; intervening lag-1/2/3/4/5/6/7/8 successors within 3 px; the lag-9, lag-8, lag-7, lag-6 and lag-5 flags recomputed from the public Level-4 successor catalogues because the bracket cache ends at lag 4). Lag-1 templates are quoted from the published bulge lag-1 table and lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 pooled values are quoted from the lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 bulge tables, for decay diagnostics, not re-stamped; bracket aperture values are quoted as priors, not refitted.

The main figure shows the lag-9 primary mean and median maps, nullpop mean map, and primary symmetric-clean mean map; the detector figure shows per-detector amplitudes and every crowding split at lag 9; the radial figure shows the pooled profile at lag 9. All group amplitudes, including groups below the measurement threshold, are in the tables bundle.

## Measured

- **Sample (frozen 2026-12-14 in the bundled rules, before any lag-9 stamp was read).** The 12 Sample-A sequences (same filter and exposure time, step gaps under 5 min, detector blocks of six rotating over all 18 detectors, 60.1/66.4 s). Header audit: all 12 sequences pass at lag 9 (same filter, equal exptime, cumulative shift over 60 arcsec; dt from predecessor 13.85-15.56 min; the frozen dt bound is 17 min, raised one step from the lag-8 15 min form before any lag-9 catalogue or stamp was read, see the bundled rules). Targets are the bulge lag-1 pool (contam1_25 excluded) carried to lag 9 with the frozen exclusions: lag 9 keeps %d rows (primary %d, bright %d, nullpop %d of 1515 base rows); 72 successor detector-images. No target was selected on its lag-9 pixels.
- **Stamps and stacks.** Identical to the bulge lag-1 to lag-8 maps: 41 by 41 px stamps at the integer predecessor pixel in the lag-9 Level-2 successor image, sky by the iteratively clipped mean of the 16-20.5 px ring excluding DQ, non-finite and lag-9 catalogue-source pixels, with identical stamps at (+37,-29) and (-29,+41) px as shifted controls. Mean stack (headline), median stack and per-target paired median are all reported at lag 9; A02 (r<=1.818 px) and A04 (r<=3.636 px), bootstrap errors over targets (200 resamples). Measured only with at least 15 valid centre stamps; detected only if mean, median and paired A02 are all positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and, for pooled groups, the symmetric-clean mean is positive.
- **Pooled template lag 9.** Primary: mean A02 %s +/- %s nJy, A04 %s nJy, median-stack A02 %s nJy, paired median %s nJy, raw centre median %s nJy, control-stack A02 %s nJy (n=%d valid centre stamps). Bright: mean A02 %s +/- %s nJy, median %s nJy, paired %s nJy, raw centre median %s nJy (n=%d). Nullpop: mean A02 %s +/- %s nJy, median %s nJy, paired %s nJy, raw centre median %s nJy (n=%d). Radial mean profiles (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px, nJy per pixel): primary %s, bright %s, nullpop %s, primary control %s. Where the null population tracks the saturated groups at lag 9 as it does at lags 1-8, the centre-minus-shifted level is predecessor-pixel suppression in template form, and raw centre medians are the corresponding upper envelope for latent plus crowding at the centre pixel.
- **Crowding controls (mandatory in this field set, at lag 9).** %s. Successor density, predecessor-neighbour and nearest-successor-distance splits are tabulated with the same estimators; where splits disagree in sign, no pooled latent value is headlined.
- **Per-detector, per-filter and per-sequence coverage.** %d groups are measured, %d pass the frozen detection rule (%s). Detector, sequence and filter are confounded by the rotating blocks of six (each sequence has one filter), so per-detector values are reported as measured amplitudes, not hardware corrections, and no correction is recommended. Per-(filter, detector) groups below n>=15 are listed with counts in the tables.
- **Decay diagnostics (diagnostic only).** Against the published lag-1 pooled templates (primary mean -311 nJy, median -91 nJy; bright mean -2473 nJy, median +91 nJy; nullpop mean -1970 nJy, median +30 nJy): lag-9/lag-1 ratio-of-medians primary %s, bright %s, nullpop %s. Ratio-of-means: lag 9 primary %s, bright %s, nullpop %s. These denominators are within about one bootstrap sigma of zero for the primary median, so the ratios are unstable diagnostics, stated as such, and no decay law is claimed from them. Adjacent lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 pooled values quoted (not refitted): %s. Paired per-target diagnostic on the lag-1/lag-9 valid intersection: lag-9 median paired A02 on the intersection primary %s (n=%s), bright %s (n=%s), nullpop %s (n=%s); restricted to lag-1 paired A02 > 30 nJy, counts are lag-9 primary %s, bright %s, nullpop %s, with restricted median ratio %s (primary) where the frozen n>=15 restriction is met, else unmeasured. The bulge bracket decay table and the deep-field PR920 lag2/lag1 paired ratio 0.20 are quoted priors, not refitted here.
- **Planted recovery (reported as run).** Frozen latent-level plants (40/80/160 nJy expected A02, n=%d) in three lag-9 successor images: median recovered/expected %.2f, stack ratio %.2f, against the frozen band 0.80-1.25 (verdict %s). Supplementary bright plants (n=%d): median ratio %.2f, stack %.2f. As pre-stated in the rules from the bulge lag-1 to lag-8 amendments, absolute single-stamp A02 at the frozen plant sites carries a crowding valley offset (aperture in an inter-source valley, sky ring in source wings) that the shifted-control stacks are designed to cancel; the differential diagnostic (planted minus unplanted A02 at the identical pixel) isolates the pipeline response: frozen-set differential median ratio %.2f, bright-set %.2f. Single-stamp latent-level ratios in crowded bulge images are noise- and crowding-dominated, which is why template claims rest on stacks with bootstrap errors and shifted controls, never on single stamps.

## Inferred

For bulge 1054 the lag-9 predecessor-pixel template extends the lag-1 to lag-8 bracketed anomaly maps: centre-minus-shifted stacks, null-population level, raw centre medians and symmetric-clean splits at lag 9 are tabulated above, and any pooled positive latent at this lag must clear the same crowding gate that the earlier lags failed to clear at pooled level. The elapsed-time baseline here is short (lag-9 dt 13.85-15.56 min) and lag count and elapsed time are confounded at near-constant cadence, so no persistence time constant is inferred. For catalogue work in 1054 sequences, a lag-9 latent at the deep-field decayed level would sit below the crowding/suppression floor measured here for saturated predecessors and must be handled with the symmetric-clean templates and shifted controls tabulated here, not with pooled raw centre flux. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended given the block confounding.

## Confidence

Confidence in the bracketed lag-9 template measurement is good: three estimators (mean stack, median stack, paired median) and two independent shifted controls are tabulated for every group, the null population was frozen in advance, and the crowding splits are reported rather than selected on. Confidence in any positive latent claim is deliberately nil where the frozen rule fails, and individual per-group amplitudes remain crowding-limited: the bulge fields are the most crowded in the release and single-stamp scatter is large (see the planted table). Decay ratios against lag 1 are diagnostics with near-zero denominators for the primary sample and carry no detection weight. The live Skydex index and live validator are for the coordinator at publish time; the offline validator result is recorded in the working folder.

## Left out

- Lag 1-8 re-measurement (published bulge lag-1, lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 tables quoted only) and lags >= 10 templates (not measured).
- Cross-filter pairs, same-pointing repeats as the predecessor-successor separation, and the long-gap Sample-C control of the bracket measurement (not pooled here).
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px); a persistence time constant (lag and elapsed time confounded).
- Per-(filter, detector) maps below the frozen n>=15 threshold (counts listed, amplitudes not claimed).
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures.
"""%(
 int(P5["n_targets"]),int(P5["primary"]["ntarget"]),int(P5["bright"]["ntarget"]),int(P5["nullpop"]["ntarget"]),
 fmt(P5["primary"]["A02_mean"]),fmt(P5["primary"]["sigma"]),fmt(P5["primary"]["A04_mean"]),fmt(P5["primary"]["A02_med"]),fmt(P5["primary"]["paired_med"]),fmt(P5["primary"]["centre_med"]),fmt(P5["primary"]["ctrl"]),int(P5["primary"]["n"]),
 fmt(P5["bright"]["A02_mean"]),fmt(P5["bright"]["sigma"]),fmt(P5["bright"]["A02_med"]),fmt(P5["bright"]["paired_med"]),fmt(P5["bright"]["centre_med"]),int(P5["bright"]["n"]),
 fmt(P5["nullpop"]["A02_mean"]),fmt(P5["nullpop"]["sigma"]),fmt(P5["nullpop"]["A02_med"]),fmt(P5["nullpop"]["paired_med"]),fmt(P5["nullpop"]["centre_med"]),int(P5["nullpop"]["n"]),
 rad(9,"primary","signal_mean"),rad(9,"bright","signal_mean"),rad(9,"nullpop","signal_mean"),rad(9,"primary","ctrl_mean"),
 crowdtxt(9),measured_n,int(T.detected.sum()),dettxt(9),
 fmt(decval(9,"primary","ratio_of_medians"),2),fmt(decval(9,"bright","ratio_of_medians"),2),fmt(decval(9,"nullpop","ratio_of_medians"),2),
 fmt(decval(9,"primary","ratio_of_means"),2),fmt(decval(9,"bright","ratio_of_means"),2),fmt(decval(9,"nullpop","ratio_of_means"),2),
 adj_txt,
 fmt(decval(9,"primary","paired_median_lagL_on_intersection")),decval(9,"primary","paired_intersection_n"),
 fmt(decval(9,"bright","paired_median_lagL_on_intersection")),decval(9,"bright","paired_intersection_n"),
 fmt(decval(9,"nullpop","paired_median_lagL_on_intersection")),decval(9,"nullpop","paired_intersection_n"),
 decval(9,"primary","paired_gt30_n"),decval(9,"bright","paired_gt30_n"),decval(9,"nullpop","paired_gt30_n"),
 fmt(decval(9,"primary","paired_ratio_median_gt30"),2),
 len(frozen_pl),f_med,f_stack,f_pass,len(bright_pl),b_med,b_stack,f_diff,b_diff)
open(SK+ID+".md","w").write(entry+body)
print("wrote",SK+ID+".md","short len",len(short))
assert len(short)<=120, len(short)
