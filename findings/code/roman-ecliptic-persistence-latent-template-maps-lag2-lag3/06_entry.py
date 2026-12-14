import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag2mapsecliptic/"; SK=ROOT+"/skydex/muse_lag2mapsecliptic/"
ID="roman-ecliptic-persistence-latent-template-maps-lag2-lag3"
S=json.load(open(W+"summary.json"))
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv"); PL=pd.read_csv(W+"planted.csv"); DEC=pd.read_csv(W+"decay_table.csv"); TB=pd.read_csv(W+"targets_by_lag.csv")
SAMP=["S120","S294","S307","S307Q"]
def fmt(v,d=0):
    return "nan" if v is None or (isinstance(v,float) and not np.isfinite(v)) else ("%.*f"%(d,float(v)))
def rad(lag,es,smp,col):
    q=RAD[(RAD.level=="overall")&(RAD.lag==lag)&(RAD.esample==es)&(RAD["sample"]==smp)].sort_values("rlo")
    return "/".join(fmt(v,1) for v in q[col]) if len(q) else "nan"
def ov(lag,es,smp): return S.get("lag%d"%lag,{}).get(es,{}).get(smp,{}) or {}
detected_groups=int(T.detected.sum()); measured_groups=int(T.measured.sum())
det_rows=T[T.detected]
det_txt="; ".join("lag%d %s %s (%s/%s): mean A02 %s +/- %s nJy, median %s nJy, paired %s nJy, control %s nJy, n_centre %d"%(r.lag,r.level,r.group,r.esample,r.sample,fmt(r.A02_mean_nJy),fmt(r.A02_mean_sigma),fmt(r.A02_med_nJy),fmt(r.paired_med_A02_nJy),fmt(r.A02_ctrl_nJy),int(r.n_centre_valid)) for r in det_rows.itertuples()) if len(det_rows) else "none"
def crowd_txt():
    parts=[]
    for r in T[T.level.str.startswith("crowd_primary")].itertuples():
        sig=fmt(r.A02_mean_sigma)
        sigtxt=(" +/- %s nJy"%sig) if sig!="nan" else " (no bootstrap sigma; unmeasured under the frozen n>=15 rule)"
        parts.append("lag%d %s %s: A02 mean %s%s, median %s nJy, paired %s nJy (n_centre %d)"%(r.lag,r.esample,r.group,fmt(r.A02_mean_nJy),sigtxt,fmt(r.A02_med_nJy),fmt(r.paired_med_A02_nJy),int(r.n_centre_valid)))
    return "; ".join(parts)
frozen_pl=PL[PL.kind=="frozen"] if len(PL) else PL; bright_pl=PL[PL.kind=="bright"] if len(PL) else PL
f_stack=float(frozen_pl.measured_A02.mean()/frozen_pl.expected_A02.mean()) if len(frozen_pl) else np.nan
f_pass="PASS" if np.isfinite(f_stack) and 0.80<=f_stack<=1.25 else "FAIL"
f_med=float(np.nanmedian(frozen_pl.ratio)) if len(frozen_pl) else np.nan
f_diff=float(np.nanmedian(frozen_pl.diff_ratio)) if len(frozen_pl) and "diff_ratio" in frozen_pl else np.nan
b_med=float(np.nanmedian(bright_pl.ratio)) if len(bright_pl) else np.nan
b_stack=float(bright_pl.measured_A02.mean()/bright_pl.expected_A02.mean()) if len(bright_pl) else np.nan
b_diff=float(np.nanmedian(bright_pl.diff_ratio)) if len(bright_pl) and "diff_ratio" in bright_pl else np.nan
per_lines=[]
for lag in (2,3):
    for es in SAMP:
        p=ov(lag,es,"primary"); nu=ov(lag,es,"nullpop"); b=ov(lag,es,"bright")
        if not p and not nu and not b:
            per_lines.append("lag%d %s: no coverage (no such lag in this sample)"%(lag,es)); continue
        per_lines.append("lag%d %s primary mean A02 %s +/- %s nJy (median %s, paired %s, raw centre median %s, control %s, n=%d, detected=%s); bright mean %s +/- %s nJy (median %s, n=%d); nullpop mean A02 %s +/- %s nJy (median %s, n=%d)"%(
            lag,es,fmt(p.get("A02_mean")),fmt(p.get("sigma")),fmt(p.get("A02_med")),fmt(p.get("paired_med")),fmt(p.get("centre_med")),fmt(p.get("ctrl")),int(p.get("n",0)),p.get("detected"),
            fmt(b.get("A02_mean")),fmt(b.get("sigma")),fmt(b.get("A02_med")),int(b.get("n",0)),
            fmt(nu.get("A02_mean")),fmt(nu.get("sigma")),fmt(nu.get("A02_med")),int(nu.get("n",0))))
per_es_txt=" | ".join(per_lines)
def dec_txt():
    parts=[]
    for r in DEC[DEC["sample"]=="primary"].itertuples():
        parts.append("lag%d %s primary ratio-of-means %s, ratio-of-medians %s, paired per-target median ratio %s (n=%d, lag-1 paired >30 nJy)"%(r.lag,r.esample,fmt(r.ratio_mean,2),fmt(r.ratio_med,2),fmt(r.paired_ratio_med,2),int(r.paired_n)))
    return "; ".join(parts)
kept2=int(((TB.lag==2)&(~TB.excluded.astype(bool))).sum()); kept3=int(((TB.lag==3)&(~TB.excluded.astype(bool))).sum())
nrows2=int((TB.lag==2).sum()); nrows3=int((TB.lag==3).sum())
cs2=int(TB[TB.lag==2].contam_succ.sum()); ci2=int(TB[TB.lag==2].contam_interv.sum()); cs3=int(TB[TB.lag==3].contam_succ.sum()); ci3=int(TB[TB.lag==3].contam_interv.sum())
short="Ecliptic 1020/1083 lag-2/lag-3 latent template maps per exposure-time class, never pooled; stare excluded"
assert len(short)<=120, (len(short),short)
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-2 and lag-3 latent template maps for the ecliptic programs 1020 and 1083, per exposure-time class / sample and per lag, NEVER pooled across samples, exposure times, or lags (S120 120.17 s strip, S294 294.11 s strip, S307 306.76 s Sep-15 second-of-pair, S307Q 306.76 s Oct stepping quadruples; the two 306.76 s samples are also kept separate), extending the published ecliptic lag-1 template maps (lag 1 is not re-stamped here; it is the read-only reference for the decay diagnostics) to %d lag-2 and %d lag-3 target-lag rows (%d and %d kept after the frozen catalogue contamination exclusions). Only separated steps (cumulative pointing shift over 60 arcsec, header-audited per item) are used; the single-pointing 1083 stare (120 exposures, zero separated steps) is excluded and stated as excluded, and S307 has no lag 3 in this sample (coverage gap, no substitute successor). "
"Per (lag, sample), primary (saturated AB 16-18) template: %s. "
"Under the frozen detection rule (%d of %d measured groups pass) a group is a detected positive latent template only if mean, median and paired A02 are positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and (overall per (lag, sample)) the symmetric-clean mean is positive; groups failing any item are bracketed template limits, not detections. "
"The frozen latent-level planted test (10/20/40 nJy, first lag-L successor image per (lag, sample), %d plants) gives stack recovered/expected %.2f (median ratio %.2f, frozen verdict band 0.80-1.25 on the stack ratio, verdict %s) and the supplementary bright set %.2f median (stack %.2f); differential (planted minus unplanted at the identical pixel) medians are %.2f (frozen) and %.2f (bright), reported as run. "
"Decay diagnostics against the published lag-1 maps (ratios per class only, no pooled decay law): %s.")%(
 kept2,kept3,nrows2,nrows3,per_es_txt,detected_groups,measured_groups,len(frozen_pl),f_stack,f_med,f_pass,b_med,b_stack,f_diff,b_diff,dec_txt())
with open(W+"tables.txt","w") as f:
    TT=pd.read_csv(W+"templates_table.csv")
    tcols=["level","group","lag","esample","sample","n_target","n_centre_valid","measured","detected","A02_mean_nJy","A02_mean_sigma","A04_mean_nJy","A02_med_nJy","paired_med_A02_nJy","centre_med_A02_nJy","A02_ctrl_nJy","A02_norm_frac"]
    f.write("### templates_table.csv (compact: all %d groups, amplitude columns, rounded)\n"%len(TT))
    f.write(TT[tcols].round(4).to_csv(index=False)); f.write("\n")
    RR=RAD[RAD.level.isin(["overall"]+[("crowd_primary_%s"%s) for s in SAMP])]
    f.write("### radial_table.csv (compact: overall and crowding levels only, %d of %d rows, rounded)\n"%(len(RR),len(RAD)))
    f.write(RR.round(3).to_csv(index=False)); f.write("\n")
    f.write("### planted.csv\n"); f.write(open(W+"planted.csv").read()); f.write("\n")
    f.write("### decay_table.csv\n"); f.write(open(W+"decay_table.csv").read()); f.write("\n")
    f.write("### targets_by_lag.csv head\n")
    txt="\n".join(open(W+"targets_by_lag.csv").read().splitlines()[:80])+"\n[truncated in bundle; full file rebuilt by 01_select.py]\n"
    f.write(txt); f.write("\n")
    f.write("### pair_audit.csv\n"); f.write(open(W+"pair_audit.csv").read()); f.write("\n")
    f.write("### summary.json\n"+open(W+"summary.json").read()+"\n")
def q(s): return "'"+str(s).replace("'","''")+"'"
repro_files=[
 ("run_all.sh","Commands in the order they were run","code"),
 ("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)","code"),
 ("RULES.md","Frozen dated rules (2026-12-14), written before any lag-2/lag-3 successor pixel stamp was read for this task, after the header-only pair audit","code"),
 ("00_audit_pairs.py","Header-only pair audit: same filter, equal exposure time, cumulative shift over 60 arcsec and elapsed time per (item, lag)","code"),
 ("01_select.py","Target selection: exact ecliptic lag-1 map target list carried to lag 2/3, catalogue-only lag-L contamination exclusions, per-lag crowding covariates; stare excluded","code"),
 ("02_stack.py","Level-2 range-read lag-2/lag-3 successor stamp extraction (centre plus two shifted controls per target)","code"),
 ("stamps_lib.py","Frozen 41x41 stamp extraction, clipped-mean source-excluded sky ring and aperture definitions (identical to the ecliptic lag-1 maps)","code"),
 ("03_templates.py","Frozen mean/median template maps per (lag, sample), never pooled, aperture amplitudes, bootstrap errors, crowding splits, detection rule and decay diagnostics","code"),
 ("04_planted.py","Planted latent recovery at lag>=2 levels: frozen 10/20/40 nJy set with stack-ratio verdict plus supplementary bright set, first lag-L image per (lag, sample)","code"),
 ("05_fig.py","Figure script (template maps per (lag, sample), per-detector amplitudes, crowding splits, radial profiles, decay points)","code"),
 ("06_entry.py","Generator of this entry and of the tables bundle","code"),
 ("calio.py","HTTP range reader for Level-2 cal images (copied from the ecliptic lag-1 maps)","code"),
 ("catread.py","HTTP range reader for Level-4 catalogue columns for the lag-L successor contamination test (copied from the PR1417 ecliptic brackets)","code"),
 ("fig1_maps.png","Template maps per (lag, sample): lag-2 and lag-3 primary mean and nullpop mean; S307 lag-3 marked as no coverage","assets"),
 ("fig2_detectors.png","Per-detector primary A02 amplitudes per (lag, sample), within class only","assets"),
 ("fig2b_crowding.png","Crowding-split (symclean, density) primary A02 points per (lag, sample)","assets"),
 ("fig3_radial.png","Radial profiles per (lag, sample) of the template maps","assets"),
 ("fig4_decay.png","Primary template A02 by sample at lags 1 (published), 2 and 3: separate points per class, no pooled decay law","assets"),
 ("tables.txt","All template amplitude, radial, crowding, coverage, decay and planted-recovery tables","assets"),
]
repro="\n".join("  - path: findings/%s/%s/%s\n    label: %s"%(("code" if s=="code" else "assets"),ID,nm,q(lab)) for nm,lab,s in repro_files)
summary_rows=[]
for lag in (2,3):
    for es in SAMP:
        p=ov(lag,es,"primary"); nu=ov(lag,es,"nullpop"); b=ov(lag,es,"bright")
        if not p and not nu and not b:
            summary_rows.append(f"""- label: 'lag{lag} {es} (no coverage)'
  value: 'S307 has lags 1-2 only in the PR1417 sample; no lag-3 successor exists and none is substituted'
  dim: 'Coverage gap stated wherever lag-3 coverage is described'""")
            continue
        summary_rows.append(f"""- label: 'lag{lag} {es} primary template (sat AB16-18)'
  value: 'mean A02 {fmt(p.get("A02_mean"))} +/- {fmt(p.get("sigma"))} nJy; median {fmt(p.get("A02_med"))} nJy; paired {fmt(p.get("paired_med"))} nJy; raw centre median {fmt(p.get("centre_med"))} nJy; control {fmt(p.get("ctrl"))} nJy; detected={p.get("detected")}'
  dim: 'n={int(p.get("n",0))} valid centre stamps of {int(p.get("ntarget",0))} targets; normalised {p.get("norm")} +/- {p.get("sigma_norm")}; never pooled across samples or lags'""")
        summary_rows.append(f"""- label: 'lag{lag} {es} bright and nullpop'
  value: 'bright sat AB<16 mean A02 {fmt(b.get("A02_mean"))} +/- {fmt(b.get("sigma"))} nJy (median {fmt(b.get("A02_med"))} nJy, n={int(b.get("n",0))}); nullpop unsat AB19-21 mean A02 {fmt(nu.get("A02_mean"))} +/- {fmt(nu.get("sigma"))} nJy (median {fmt(nu.get("A02_med"))} nJy, n={int(nu.get("n",0))})'
  dim: 'Within lag{lag} {es} only; radial primary signal mean (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px): {rad(lag,es,"primary","signal_mean")} nJy/px'""")
summary_rows_txt="\n".join(summary_rows)
entry=f"""---
id: {ID}
name: 'Roman WFI ecliptic (programs 1020 and 1083) lag-2 and lag-3 persistence latent template maps by exposure-time class'
short_description: {q(short)}
claim: {q(claim)}
claim_type: measurement
status: candidate
kind: persistence-latent-template-map
batch_count: {int(S.get("n_targets",0))}
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/fig2_detectors.png
    label: 'Per-detector lag-2/lag-3 primary template A02 per (lag, sample), within class only, ecliptic 1020/1083. Detector blocks rotate within each sample; see tables.'
  - src: findings/assets/{ID}/fig2b_crowding.png
    label: 'Crowding splits by (lag, sample) (symmetric-clean versus not, successor density at the (lag, sample) median): primary mean A02 with bootstrap errors.'
  - src: findings/assets/{ID}/fig3_radial.png
    label: 'Radial profiles per (lag, sample) of the ecliptic lag-2/lag-3 template maps (mean stack): primary signal, nullpop signal, and primary control stack.'
  - src: findings/assets/{ID}/fig4_decay.png
    label: 'Primary template A02 by sample at lag 1 (published lag-1 map, read-only reference), lag 2 and lag 3 (this task): separate points per exposure-time class, no pooled decay law fitted.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig1_maps.png
  figure_caption: 'Lag-2 and lag-3 template maps (centre stack minus shifted-control stack), ecliptic 1020/1083, rows are lag-2 primary mean, lag-2 nullpop mean, lag-3 primary mean and lag-3 nullpop mean, columns the four exposure-time-class samples (S120 120 s, S294 294 s, S307 306.76 s Sep-15, S307Q 306.76 s Oct stepping, never pooled across samples or lags). Common colour scale in nJy per pixel set from the primary median maps. S307 has no lag 3 (coverage gap). The 1083 single-pointing stare is excluded; only separated steps are used.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1020
- Roman WFI program 1083
summary_rows:
{summary_rows_txt}
- label: 'Crowding splits (primary, per (lag, sample))'
  value: '{crowd_txt()}'
  dim: 'Symmetric-clean and successor-density splits within each (lag, sample); see Measured'
- label: 'Detection counts'
  value: '{detected_groups} of {measured_groups} measured groups pass the frozen detection rule ({det_txt})'
  dim: 'Detection requires mean, median and paired estimators positive, mean over 3 bootstrap sigma, control stack consistent with zero, and (overall per (lag, sample)) symclean mean positive. Samples, exposure-time classes and lags are never pooled.'
- label: 'Planted recovery'
  value: 'frozen latent-level stack ratio {f_stack:.2f} (median ratio {f_med:.2f}, verdict {f_pass} against the frozen 0.80-1.25 stack band); bright supplementary median {b_med:.2f} (stack {b_stack:.2f}); differential medians {f_diff:.2f} / {b_diff:.2f}'
  dim: 'n={len(frozen_pl)} frozen (10/20/40 nJy) and n={len(bright_pl)} bright plants, first lag-L successor image per (lag, sample); single-stamp ratios at these levels are noise-dominated by construction (see Measured)'
- label: 'Decay diagnostics vs the published lag-1 maps'
  value: '{dec_txt()}'
  dim: 'Ratios per class only (template mean/median ratios and a paired per-target diagnostic restricted to lag-1 paired A02 over 30 nJy); no pooled decay law across classes is fitted'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 (ecliptic field visits and strip) and 1083 (Orion strip; the single-pointing stare is excluded here); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor and successor catalogues are the public Level-4 products via the PR1417 ecliptic bracket measurement target lists and successor catalogue cache (read-only), and the published lag-1 ecliptic template-map target list and tables (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Ecliptic lag-2/lag-3 templates per exposure-time class and lag, never pooled; 1083 stare excluded; S307 lag-3 absent'
reproduce:
  command: 'sh findings/code/{ID}/run_all.sh'
  files:
{repro}
---

## Evidence

The published ecliptic lag-1 template-map entry (`roman-ecliptic-persistence-latent-template-map`) gives 2D lag-1 latent maps for programs 1020/1083 per exposure-time class/sample (S120 120.17 s, S294 294.11 s, S307 and S307Q 306.76 s, never pooled), and states lag>=2 templates were not measured. PR1417 (`roman-ecliptic-persistence-latent-measurement`) gives forced-aperture brackets at lags 1-3 for the same samples (saturated lag2/lag1 about 0.10-0.31) but no 2D stacked map, radial profile or per-detector map amplitude at lag>=2. The deep-field lag-2/lag-3 map entry covers programs 1049/1062/1084 only. This entry is the ecliptic lag-2/lag-3 map product: the identical frozen stacking method and sky estimator as the ecliptic lag-1 maps, the exact lag-1 map target list carried to the lag-2/lag-3 successors of the PR1417 separated-step pairs (read-only; targets were not re-selected on successor pixels), kept strictly per (lag, sample) and never pooled across samples, exposure times, or lags. Lag 1 is not re-stamped; the published lag-1 amplitudes are used read-only as the reference for the decay diagnostics. Only separated steps (cumulative pointing shift over 60 arcsec, header-audited item by item in the bundled audit table) are used. The 1083 stare pointing (303.187, -19.973; 120 exposures, zero separated steps) is excluded throughout, as in PR1417 and the lag-1 maps. S307 has no lag 3 in the PR1417 sample: there is no separated same-filter successor two steps after its _0002 predecessors within the segment design, so S307 lag 3 is a stated coverage gap and no substitute exposure is used.

The main figure shows per-(lag, sample) primary mean and null-population mean maps on a common scale (lag-2 rows, then lag-3 rows; the S307 lag-3 cell is marked as no coverage); the detector figure shows per-detector primary amplitudes within each (lag, sample); the crowding figure shows the symmetric-clean and density splits; the radial figure shows the per-(lag, sample) profiles; the decay figure shows primary A02 at lags 1/2/3 per sample as separate points. All group amplitudes, including groups below the measurement threshold, are in the tables bundle.

## Measured

- **Sample (frozen 2026-12-14 in the bundled rules, before any lag-2/lag-3 successor stamp was read for this task; the header-only pair audit was run first and is bundled).** Lag 2 for all four samples and lag 3 for S120/S294/S307Q (S307 lag 3 absent by design of the PR1417 sample), separated steps only, the 1083 stare excluded: S120 (1020 strip, 120.17 s, lag-2/3 elapsed about 7.7-8.0 / 10.6-10.9 min), S294 (1083 strip, 294.11 s, about 11.1 / 16.8-16.9 min), S307 (1020 2026-09-15 A-A-B-B second-of-pair, 306.76 s, lag-2 successor at pointing B about 10.9 min), S307Q (1020 Oct stepping quadruples, 306.76 s, about 11.9-12.3 / 17.8-18.3 min). Targets are the exact ecliptic lag-1 map list (primary saturated AB 16-18, bright saturated AB<16, null population unsaturated AB 19-21; {kept2} lag-2 and {kept3} lag-3 kept rows of {nrows2} and {nrows3} target-lag rows) with two frozen catalogue-only exclusions per lag: intervening-successor contamination (lag-2 catalogue sources within 3 px passing the PR1417 flux test for lag 3; lag-1 for lag 2: {ci2} rows at lag 2, {ci3} at lag 3) and lag-L successor contamination (source within 2.5 px passing the same test: {cs2} rows at lag 2, {cs3} at lag 3). Samples and lags are never pooled with each other, including the two 306.76 s samples. No target was selected on its lag-2/lag-3 pixels.
- **Stamps and stacks.** Identical to the ecliptic lag-1 maps: 41 by 41 px stamps at the integer predecessor pixel in the Level-2 lag-L successor image, sky-subtracted by the iteratively clipped mean of the 16-20.5 px ring excluding DQ, non-finite and lag-L successor catalogue-source pixels, with identical stamps at (+37,-29) and (-29,+41) px as shifted controls in the same successor image. Mean stack (headline, as in the lag-1 maps), median stack and per-target paired median are all reported; A02 (r<=1.818 px) and A04 (r<=3.636 px) are sums of the template map, bootstrap errors over targets (200 resamples). A group is measured only with at least 15 valid centre stamps; detected only if mean, median and paired A02 are all positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and, for overall per-(lag, sample) groups, the symmetric-clean mean is positive.
- **Per-(lag, sample) templates.** {per_es_txt}. Radial mean profiles (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px, nJy per pixel, primary): """ + "; ".join("lag%d %s %s"%(lag,es,rad(lag,es,"primary","signal_mean")) for lag in (2,3) for es in SAMP if ov(lag,es,"primary")) + f""". Normalised primary A02 (fraction of predecessor kron): """ + "; ".join("lag%d %s %s +/- %s"%(lag,es,ov(lag,es,"primary").get("norm"),ov(lag,es,"primary").get("sigma_norm")) for lag in (2,3) for es in SAMP if ov(lag,es,"primary")) + f""". These per-(lag, sample) map amplitudes are the 2D form of the PR1417 lag-2/lag-3 aperture brackets; the maps add the spatial template, radial fall-off and per-detector amplitudes at lag>=2 within each exposure-time class. Decay diagnostics against the published lag-1 maps (per class only): {dec_txt()}. No decay or fluence law is fitted across classes or lags; elapsed-time and lag-count decay are confounded within a sample (near-constant cadence), as in PR1417.
- **Crowding controls.** {crowd_txt()}. Each split is within one (lag, sample), with the symmetric-clean covariate recomputed on the lag-L successor catalogue; where a split is unmeasured or disagrees with the overall sign, that is stated in the tables and no pooled value is offered as a substitute.
- **Per-detector, per-filter and per-item coverage.** {measured_groups} groups are measured, {detected_groups} pass the frozen detection rule: {det_txt}. Detector blocks of six rotate within each sample and each item has one filter, so detector, item and filter are partially confounded within a sample; pooled-within-(lag, sample) per-detector values are reported as measured amplitudes, not hardware corrections, and no correction is recommended. Per-(filter, detector) groups within a (lag, sample) are listed with counts in the tables; groups below the frozen n>=15 threshold are listed as unmeasured with raw values, not quoted as amplitudes.
- **Planted recovery (reported as run).** Frozen latent-level plants at lag>=2 levels (10/20/40 nJy expected A02 — the lag-1 primary means are 64-120 nJy and PR1417 saturated lag2/lag1 is about 0.10-0.31, so lag>=2 templates of order 6-40 nJy are expected, while single-stamp A02 scatter is of order 100 nJy) in the first lag-L successor image of each (lag, sample): pooled stack recovered/expected {f_stack:.2f} against the frozen band 0.80-1.25 (verdict {f_pass}; the stack ratio is the frozen verdict statistic at these levels because a single-stamp median ratio is noise-dominated by construction), pooled median ratio {f_med:.2f}, n={len(frozen_pl)}. Per-(lag, sample) stack and median ratios are in the tables bundle, as run. Supplementary bright plants (n={len(bright_pl)}): median ratio {b_med:.2f}, stack {b_stack:.2f}. The differential diagnostic (planted minus unplanted A02 at the identical pixel, same extract code) gives frozen-set median ratio {f_diff:.2f} and bright-set {b_diff:.2f}; it isolates the pipeline response from any local background offset and does not change the frozen verdict. Template claims rest on stacks with bootstrap errors and shifted controls, never on single stamps.

## Inferred

Within each exposure-time class separately, the lag-2 and lag-3 template maps give the spatial form of the latents that PR1417 brackets in aperture sums at those lags: whether a central template persists at the predecessor pixel two and three separated exposures later, how it falls with radius, and its per-(lag, sample) amplitude relative to the published lag-1 map of the same class (decay diagnostics tabulated per class; no pooled decay law across the 120/294/307 s classes or the two 306.76 s patterns is fitted here). For catalogue work in these fields, the per-(lag, sample) templates tabulated here are the appropriate latent-image predictor for separated-step sequences at lag 2 and lag 3; the 1083 stare, which has no separated step, cannot be corrected from these templates and remains excluded, and S307 lag 3 has no template because the sample has no such successor. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated within-sample amplitudes is recommended given the block confounding.

## Confidence

Confidence in the per-(lag, sample) template measurement is good where the frozen detection rule passes in full (mean, median and paired estimators, shifted controls, null population, symmetric-clean gate per overall group), and the audit trail (rules frozen before any lag-2/lag-3 stamp was read, header pair audit bundled, planted test reported as run including its frozen stack band) is in the bundled files. Confidence is weaker at lag 3, where amplitudes are smallest: groups failing any frozen item are reported as bracketed limits, not detections, and the per-(lag, sample) stack ratios of the planted test are tabulated as run alongside the pooled verdict. The live Skydex index and live validator are for the coordinator at publish time; the offline validator result is recorded in the working folder.

## Left out

- Lag 1 (published ecliptic lag-1 maps, used read-only as the decay reference) and lag >= 4.
- S307 lag 3 (no such successor in the PR1417 sample; coverage gap, no substitute exposure used).
- The 1083 single-pointing stare and any same-pointing repeat (no separated step; cannot be corrected from these templates).
- Cross-filter pairs and any pooling across exposure-time classes, across the two 306.76 s samples, or across lags.
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px).
- Per-(filter, detector) maps below the frozen n>=15 threshold (counts listed, amplitudes not quoted).
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures.
"""
open(SK+ID+".md","w").write(entry)
print("wrote",SK+ID+".md","short len",len(short))
print("claim len",len(claim))
