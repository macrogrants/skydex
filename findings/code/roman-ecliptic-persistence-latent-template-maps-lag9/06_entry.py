import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapsecliptic/"; SK=ROOT+"/skydex/muse_lag9mapsecliptic/"
ID="roman-ecliptic-persistence-latent-template-maps-lag9"
S=json.load(open(W+"summary.json"))
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv"); PL=pd.read_csv(W+"planted.csv"); DEC=pd.read_csv(W+"decay_table.csv"); TB=pd.read_csv(W+"targets_by_lag.csv")
SAMP=["S120","S294","S307","S307Q"]; MEAS=["S120","S294"]
def fmt(v,d=0):
    return "nan" if v is None or (isinstance(v,float) and not np.isfinite(v)) else ("%.*f"%(d,float(v)))
def rad(es,smp,col):
    q=RAD[(RAD.level=="overall")&(RAD.lag==9)&(RAD.esample==es)&(RAD["sample"]==smp)].sort_values("rlo")
    return "/".join(fmt(v,1) for v in q[col]) if len(q) else "nan"
def ov(es,smp): return ((S.get("lag9",{}).get(es,{}) or {}).get(smp) or {})
detected_groups=int(T.detected.sum()); measured_groups=int(T.measured.sum())
det_rows=T[T.detected]
det_txt="; ".join("lag9 %s %s/%s (%s/%s): mean A02 %s +/- %s nJy, median %s nJy, paired %s nJy, control %s nJy, n_centre %d"%(r.level,r.group,r.esample,r.esample,r.sample,fmt(r.A02_mean_nJy),fmt(r.A02_mean_sigma),fmt(r.A02_med_nJy),fmt(r.paired_med_A02_nJy),fmt(r.A02_ctrl_nJy),int(r.n_centre_valid)) for r in det_rows.itertuples()) if len(det_rows) else "none"
def crowd_txt():
    parts=[]
    for r in T[T.level.str.startswith("crowd_primary")].itertuples():
        sig=fmt(r.A02_mean_sigma)
        sigtxt=(" +/- %s nJy"%sig) if sig!="nan" else " (no bootstrap sigma; unmeasured under the frozen n>=15 rule)"
        parts.append("lag9 %s %s: A02 mean %s%s, median %s nJy, paired %s nJy (n_centre %d)"%(r.esample,r.group,fmt(r.A02_mean_nJy),sigtxt,fmt(r.A02_med_nJy),fmt(r.paired_med_A02_nJy),int(r.n_centre_valid)))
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
for es in SAMP:
    p=ov(es,"primary"); nu=ov(es,"nullpop"); b=ov(es,"bright")
    if not p and not nu and not b:
        per_lines.append("lag9 %s: no coverage (audit 0/7; the lag-9 exposure is in a different filter block)"%es); continue
    per_lines.append("lag9 %s primary mean A02 %s +/- %s nJy (median %s, paired %s, raw centre median %s, control %s, n=%d, detected=%s); bright mean %s +/- %s nJy (median %s, n=%d); nullpop mean A02 %s +/- %s nJy (median %s, n=%d)"%(
        es,fmt(p.get("A02_mean")),fmt(p.get("sigma")),fmt(p.get("A02_med")),fmt(p.get("paired_med")),fmt(p.get("centre_med")),fmt(p.get("ctrl")),int(p.get("n",0)),p.get("detected"),
        fmt(b.get("A02_mean")),fmt(b.get("sigma")),fmt(b.get("A02_med")),int(b.get("n",0)),
        fmt(nu.get("A02_mean")),fmt(nu.get("sigma")),fmt(nu.get("A02_med")),int(nu.get("n",0))))
per_es_txt=" | ".join(per_lines)
_zz=np.load(W+"aperture_scalars.npz"); _A=_zz["A02"][:,0]; _V=_zz["valid"][:,0].astype(bool)
_out=[]
for _es in MEAS:
    _TK=pd.read_csv(W+"targets_kept.csv"); _m=(_TK["sample"].to_numpy()==_es)
    _idx=np.where(_m)[0]; _vi=_idx[_V[_idx]]; _vals=_A[_vi]
    _imax=int(_vi[int(np.argmax(_vals))]) if len(_vals) else -1
    _dmax=float(_TK["succ_dist_centre"].iloc[_imax]) if _imax>=0 and "succ_dist_centre" in _TK else float("nan")
    _out.append("lag9 %s centre-stamp A02 max %s nJy (largest stamp: nearest lag-9 successor catalogue source %s px from the centre pixel), 99th percentile %s nJy"%(_es,fmt(float(np.max(_vals))) if len(_vals) else "nan",fmt(_dmax,1),fmt(float(np.percentile(_vals,99))) if len(_vals) else "nan"))
out_txt="; ".join(_out)+"; single-stamp outliers and any mean-versus-median differences are reported as run, not removed; template claims rest on the frozen detection rule (mean, median, paired, shifted controls), never on single stamps"
def dec_txt():
    parts=[]
    for r in DEC[DEC["sample"]=="primary"].itertuples():
        parts.append("lag9 %s primary lag9/lag1 ratio-of-means %s, ratio-of-medians %s, lag9/lag2 %s, lag9/lag3 %s, lag9/lag4 %s, lag9/lag5 %s, lag9/lag6 %s, lag9/lag7 %s, lag9/lag8 %s, paired per-target vs lag-1 median ratio %s (n=%d, lag-1 paired >30 nJy)"%(r.esample,fmt(r.ratio_mean,2),fmt(r.ratio_med,2),fmt(r.ratio_mean_lag2,2) if "ratio_mean_lag2" in DEC else "nan",fmt(r.ratio_mean_lag3,2) if "ratio_mean_lag3" in DEC else "nan",fmt(r.ratio_mean_lag4,2) if "ratio_mean_lag4" in DEC else "nan",fmt(r.ratio_mean_lag5,2) if "ratio_mean_lag5" in DEC else "nan",fmt(r.ratio_mean_lag6,2) if "ratio_mean_lag6" in DEC else "nan",fmt(r.ratio_mean_lag7,2) if "ratio_mean_lag7" in DEC else "nan",fmt(r.ratio_mean_lag8,2) if "ratio_mean_lag8" in DEC else "nan",fmt(r.paired_ratio_med,2),int(r.paired_n)))
    return "; ".join(parts)
kept=int((~TB.excluded.astype(bool)).sum()); nrows=int(len(TB))
csn=int(TB.contam_succ.sum()); cin=int(TB.contam_interv.sum()); cm3=int(TB.contam_mid3.sum()) if "contam_mid3" in TB else 0; cm4=int(TB.contam_mid4.sum()) if "contam_mid4" in TB else 0; cm5=int(TB.contam_mid5.sum()) if "contam_mid5" in TB else 0; cm6=int(TB.contam_mid6.sum()) if "contam_mid6" in TB else 0; cm7=int(TB.contam_mid7.sum()) if "contam_mid7" in TB else 0; cm8=int(TB.contam_mid8.sum()) if "contam_mid8" in TB else 0
short="Ecliptic 1020/1083 lag-9 latent template maps per exposure-time class, never pooled; stare excluded"
assert len(short)<=120, (len(short),short)
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-9 latent template maps for the ecliptic programs 1020 and 1083, per exposure-time class / sample, NEVER pooled across samples, exposure times, or lags (S120 120.17 s strip and S294 294.11 s strip measured; S307 and S307Q 306.76 s have no lag-9 pair under the frozen criteria and are stated coverage gaps), extending the published ecliptic lag-1 maps, the ecliptic lag-2/lag-3 maps, the ecliptic lag-4 maps, the ecliptic lag-5 maps, the ecliptic lag-6 maps, the ecliptic lag-7 maps and the ecliptic lag-8 maps (none is re-stamped here; they are read-only references for the decay diagnostics) to %d lag-9 target rows (%d kept after the frozen catalogue contamination exclusions). Only separated steps (cumulative pointing shift over 60 arcsec, same filter, equal exposure time, header-audited per item) are used; the single-pointing 1083 stare (120 exposures, zero separated steps) is excluded and stated as excluded. "
"Per sample, primary (saturated AB 16-18) template: %s. "
"Under the frozen detection rule (%d of %d measured groups pass) a group is a detected positive latent template only if mean, median and paired A02 are positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and (overall per sample) the symmetric-clean mean is positive; groups failing any item are bracketed template limits, not detections. "
"The frozen latent-level planted test (10/20/40 nJy, first lag-9 successor image per measured sample, %d plants) gives stack recovered/expected %.2f (median ratio %.2f, frozen verdict band 0.80-1.25 on the stack ratio, verdict %s) and the supplementary bright set %.2f median (stack %.2f); differential (planted minus unplanted at the identical pixel) medians are %.2f (frozen) and %.2f (bright), reported as run. "
"Decay diagnostics against the published lag-1, lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 maps (ratios per class only, no pooled decay law): %s.")%(
 nrows,kept,per_es_txt,detected_groups,measured_groups,len(frozen_pl),f_stack,f_med,f_pass,b_med,b_stack,f_diff,b_diff,dec_txt())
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
 ("RULES.md","Frozen dated rules (2026-12-14), written before any lag-9 successor pixel stamp was read for this task, after the header-only pair audit","code"),
 ("00_audit_pairs.py","Header-only lag-9 pair audit: same filter, equal exposure time, cumulative shift over 60 arcsec, step gaps and elapsed time per item","code"),
 ("01_select.py","Target selection: exact ecliptic lag-1 map target list carried to lag 9 for S120/S294, catalogue-only intervening (lags 1-8) and lag-9 successor contamination exclusions, lag-9 crowding covariates; stare excluded","code"),
 ("02_stack.py","Level-2 range-read lag-9 successor stamp extraction (centre plus two shifted controls per target)","code"),
 ("stamps_lib.py","Frozen 41x41 stamp extraction, clipped-mean source-excluded sky ring and aperture definitions (identical to the ecliptic lag-1/lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 maps)","code"),
 ("03_templates.py","Frozen mean/median lag-9 template maps per sample, never pooled, aperture amplitudes, bootstrap errors, crowding splits, detection rule and decay diagnostics","code"),
 ("04_planted.py","Planted latent recovery at lag>=2 levels: frozen 10/20/40 nJy set with stack-ratio verdict plus supplementary bright set, first lag-9 image per measured sample","code"),
 ("05_fig.py","Figure script (lag-9 template maps per sample, per-detector amplitudes, crowding splits, radial profiles, decay points)","code"),
 ("06_entry.py","Generator of this entry and of the tables bundle","code"),
 ("calio.py","HTTP range reader for Level-2 cal images (copied from the ecliptic lag-1/lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 maps)","code"),
 ("catread.py","HTTP range reader for Level-4 catalogue columns for the lag-9 contamination tests (copied from the PR1417 ecliptic brackets)","code"),
 ("fig1_maps.png","Lag-9 template maps per sample: primary mean and nullpop mean; S307 and S307Q marked as no lag-9 coverage","assets"),
 ("fig2_detectors.png","Per-detector primary A02 amplitudes at lag 9 per sample, within class only","assets"),
 ("fig2b_crowding.png","Crowding-split (symclean, density) primary A02 points at lag 9 per sample","assets"),
 ("fig3_radial.png","Radial profiles per sample of the lag-9 template maps","assets"),
 ("fig4_decay.png","Primary template A02 by sample at lags 1 (published), 2 and 3 (lag-2/lag-3 maps), 4 (lag-4 map), 5 (lag-5 map), 6 (lag-6 map), 7 (lag-7 map), 8 (lag-8 map) and 9 (this task): separate points per class, no pooled decay law","assets"),
 ("tables.txt","All lag-9 template amplitude, radial, crowding, coverage, decay and planted-recovery tables, plus the pair audit","assets"),
]
repro="\n".join("  - path: findings/%s/%s/%s\n    label: %s"%(("code" if s=="code" else "assets"),ID,nm,q(lab)) for nm,lab,s in repro_files)
summary_rows=[]
for es in SAMP:
    p=ov(es,"primary"); nu=ov(es,"nullpop"); b=ov(es,"bright")
    if not p and not nu and not b:
        summary_rows.append(f"""- label: 'lag9 {es} (no coverage)'
  value: 'Audit passes 0 of 7 items: the 9th consecutive exposure is in a different filter block, so no lag-9 successor exists under the frozen criteria and none is substituted'
  dim: 'Coverage gap stated wherever lag-9 coverage is described'""")
        continue
    summary_rows.append(f"""- label: 'lag9 {es} primary template (sat AB16-18)'
  value: 'mean A02 {fmt(p.get("A02_mean"))} +/- {fmt(p.get("sigma"))} nJy; median {fmt(p.get("A02_med"))} nJy; paired {fmt(p.get("paired_med"))} nJy; raw centre median {fmt(p.get("centre_med"))} nJy; control {fmt(p.get("ctrl"))} nJy; detected={p.get("detected")}'
  dim: 'n={int(p.get("n",0))} valid centre stamps of {int(p.get("ntarget",0))} targets; normalised {p.get("norm")} +/- {p.get("sigma_norm")}; never pooled across samples or lags'""")
    summary_rows.append(f"""- label: 'lag9 {es} bright and nullpop'
  value: 'bright sat AB<16 mean A02 {fmt(b.get("A02_mean"))} +/- {fmt(b.get("sigma"))} nJy (median {fmt(b.get("A02_med"))} nJy, n={int(b.get("n",0))}); nullpop unsat AB19-21 mean A02 {fmt(nu.get("A02_mean"))} +/- {fmt(nu.get("sigma"))} nJy (median {fmt(nu.get("A02_med"))} nJy, n={int(nu.get("n",0))})'
  dim: 'Within lag9 {es} only; radial primary signal mean (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px): {rad(es,"primary","signal_mean")} nJy/px'""")
summary_rows_txt="\n".join(summary_rows)
entry=f"""---
id: {ID}
name: 'Roman WFI ecliptic (programs 1020 and 1083) lag-9 persistence latent template maps by exposure-time class'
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
    label: 'Per-detector lag-9 primary template A02 per sample, within class only, ecliptic 1020/1083. Detector blocks rotate within each sample; see tables.'
  - src: findings/assets/{ID}/fig2b_crowding.png
    label: 'Crowding splits at lag 9 by sample (symmetric-clean versus not, successor density at the sample median): primary mean A02 with bootstrap errors.'
  - src: findings/assets/{ID}/fig3_radial.png
    label: 'Radial profiles per sample of the ecliptic lag-9 template maps (mean stack): primary signal, nullpop signal, and primary control stack.'
  - src: findings/assets/{ID}/fig4_decay.png
    label: 'Primary template A02 by sample at lag 1 (published lag-1 map, read-only reference), lags 2 and 3 (ecliptic lag-2/lag-3 maps, read-only), lag 4 (ecliptic lag-4 map, read-only), lag 5 (ecliptic lag-5 map, read-only), lag 6 (ecliptic lag-6 map, read-only), lag 7 (ecliptic lag-7 map, read-only), lag 8 (ecliptic lag-8 map, read-only) and lag 9 (this task): separate points per exposure-time class, no pooled decay law fitted.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig1_maps.png
  figure_caption: 'Lag-9 template maps (centre stack minus shifted-control stack), ecliptic 1020/1083, rows are lag-9 primary mean and lag-9 nullpop mean, columns the four exposure-time-class samples (S120 120 s and S294 294 s measured; S307 and S307Q 306.76 s have no lag-9 pair under the frozen criteria and are marked as no coverage; never pooled across samples or lags). Common colour scale in nJy per pixel set from the primary median maps. The 1083 single-pointing stare is excluded; only separated steps are used.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- ecliptic 1020 strip S120 lag-9 persistence template maps
- ecliptic 1083 strip S294 lag-9 persistence template maps
summary_rows:
{summary_rows_txt}
- label: 'Crowding splits (primary, per sample at lag 9)'
  value: '{crowd_txt()}'
  dim: 'Symmetric-clean and successor-density splits within each sample; see Measured'
- label: 'Detection counts'
  value: '{detected_groups} of {measured_groups} measured groups pass the frozen detection rule ({det_txt})'
  dim: 'Detection requires mean, median and paired estimators positive, mean over 3 bootstrap sigma, control stack consistent with zero, and (overall per sample) symclean mean positive. Samples, exposure-time classes and lags are never pooled.'
- label: 'Planted recovery'
  value: 'frozen latent-level stack ratio {f_stack:.2f} (median ratio {f_med:.2f}, verdict {f_pass} against the frozen 0.80-1.25 stack band); bright supplementary median {b_med:.2f} (stack {b_stack:.2f}); differential medians {f_diff:.2f} / {b_diff:.2f}'
  dim: 'n={len(frozen_pl)} frozen (10/20/40 nJy) and n={len(bright_pl)} bright plants, first lag-9 successor image per measured sample; single-stamp ratios at these levels are noise-dominated by construction (see Measured)'
- label: 'Decay diagnostics vs the published lag-1, lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 maps'
  value: '{dec_txt()}'
  dim: 'Ratios per class only (template mean/median ratios and a paired per-target diagnostic against lag 1 restricted to lag-1 paired A02 over 30 nJy); no pooled decay law across classes is fitted'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 (ecliptic field visits and strip) and 1083 (Orion strip; the single-pointing stare is excluded here); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor and successor catalogues are the public Level-4 products via the PR1417 ecliptic bracket measurement target lists and successor catalogue cache (read-only), and the published lag-1, lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 ecliptic template-map target lists and tables (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Ecliptic lag-9 templates per exposure-time class, never pooled; 1083 stare excluded; S307/S307Q lag-9 absent'
reproduce:
  command: 'sh findings/code/{ID}/run_all.sh'
  files:
{repro}
---

## Evidence

The published ecliptic lag-1 template-map entry (`roman-ecliptic-persistence-latent-template-map`) gives 2D lag-1 latent maps for programs 1020/1083 per exposure-time class/sample (S120 120.17 s, S294 294.11 s, S307 and S307Q 306.76 s, never pooled), and states lag>=2 templates were not measured. PR1417 (`roman-ecliptic-persistence-latent-measurement`) gives forced-aperture brackets at lags 1-3 for the same samples (saturated lag2/lag1 about 0.10-0.31) but no 2D stacked map. The ecliptic lag-2/lag-3 map entry (`roman-ecliptic-persistence-latent-template-maps-lag2-lag3`) extends the identical method to lags 2 and 3 (S307 lag 3 absent) and explicitly leaves lag>=4 out of scope. The ecliptic lag-4 map entry (roman-ecliptic-persistence-latent-template-maps-lag4) extends the identical method to lag 4 for S120/S294 and explicitly leaves lag>=5 out of scope. The ecliptic lag-5 map entry (roman-ecliptic-persistence-latent-template-maps-lag5) extends the identical method to lag 5 for S120/S294 and explicitly leaves lag>=6 out of scope. The ecliptic lag-6 map entry (roman-ecliptic-persistence-latent-template-maps-lag6) extends the identical method to lag 6 for S120/S294. The ecliptic lag-7 map entry (roman-ecliptic-persistence-latent-template-maps-lag7) extends the identical method to lag 7 for S120/S294 (S307/S307Q no coverage at lag 7). The ecliptic lag-8 map entry (roman-ecliptic-persistence-latent-template-maps-lag8) extends the identical method to lag 8 for S120/S294 (S307/S307Q no coverage at lag 8). The deep-field lag-4-to-lag-9 map work covers programs 1049/1062/1084 only, and the Kepler lag-4/lag-6 work tile 1087 only. This entry is the ecliptic lag-9 map product: the identical frozen stacking method and sky estimator, the exact lag-1 map target list carried to the lag-9 successors of the PR1417 separated-step pairs (read-only; targets were not re-selected on successor pixels), kept strictly per sample and never pooled across samples, exposure times, or lags. Lag 1, 2, 3, 4, 5, 6, 7 and 8 are not re-stamped; their published amplitudes are read-only decay references. Only separated steps (same filter, equal exposure time, cumulative pointing shift over 60 arcsec, every step gap under 15 min, header-audited item by item in the bundled audit table) are used. The 1083 stare pointing (303.187, -19.973; 120 exposures, zero separated steps) is excluded throughout. For S307 and S307Q the ninth consecutive exposure after each predecessor is in a different filter block, so those two 306.76 s samples have no lag-9 pair under the frozen criteria: stated coverage gaps, no substitute exposure used.

The main figure shows per-sample primary mean and null-population mean lag-9 maps on a common scale (the S307 and S307Q cells are marked as no coverage); the detector figure shows per-detector primary amplitudes within each sample; the crowding figure shows the symmetric-clean and density splits; the radial figure shows the per-sample profiles; the decay figure shows primary A02 at lags 1/2/3/4/5/6/7/8/9 per sample as separate points. All group amplitudes, including groups below the measurement threshold, are in the tables bundle.

## Measured

- **Sample (frozen 2026-12-14 in the bundled rules, before any lag-9 successor stamp was read for this task; the header-only pair audit was run first and is bundled).** Lag 9 for S120 (1020 strip, 120.17 s, 7/7 items pass; elapsed 33.6-34.6 min; cumulative shifts 67487-67731 arcsec, about 18.8 deg, to the lag-9 strip tile) and S294 (1083 strip, 294.11 s, 5/5 items; elapsed 50.5-50.6 min; cumulative shifts about 4243 arcsec); S307 and S307Q pass 0/7 each and contribute no lag-9 template. The 1083 stare is excluded. Targets are the exact ecliptic lag-1 map list (primary saturated AB 16-18, bright saturated AB<16, null population unsaturated AB 19-21; {kept} lag-9 kept rows of {nrows} target-lag rows) with frozen catalogue-only exclusions: intervening-successor contamination at lags 1-8 ({cin} rows, of which {cm3} by the lag-3 catalogue test, {cm4} by the lag-4 catalogue test, {cm5} by the lag-5 catalogue test, {cm6} by the lag-6 catalogue test, {cm7} by the lag-7 catalogue test and {cm8} by the lag-8 catalogue test computed for this task) and lag-9 successor contamination ({csn} rows). Samples are never pooled with each other, including the two 306.76 s samples (neither measured at lag 9). No target was selected on its lag-9 pixels.
- **Stamps and stacks.** Identical to the ecliptic lag-1, lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 maps: 41 by 41 px stamps at the integer predecessor pixel in the Level-2 lag-9 successor image, sky-subtracted by the iteratively clipped mean of the 16-20.5 px ring excluding DQ, non-finite and lag-9 successor catalogue-source pixels, with identical stamps at (+37,-29) and (-29,+41) px as shifted controls in the same successor image. Mean stack (headline), median stack and per-target paired median are all reported; A02 (r<=1.818 px) and A04 (r<=3.636 px) are sums of the template map, bootstrap errors over targets (200 resamples). A group is measured only with at least 15 valid centre stamps; detected only if mean, median and paired A02 are all positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and, for overall per-sample groups, the symmetric-clean mean is positive.
- **Per-sample templates.** {per_es_txt}. Radial mean profiles (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px, nJy per pixel, primary): """ + "; ".join("lag9 %s %s"%(es,rad(es,"primary","signal_mean")) for es in MEAS if ov(es,"primary")) + f""". Normalised primary A02 (fraction of predecessor kron): """ + "; ".join("lag9 %s %s +/- %s"%(es,ov(es,"primary").get("norm"),ov(es,"primary").get("sigma_norm")) for es in MEAS if ov(es,"primary")) + f""". Decay diagnostics against the published lag-1, lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 maps (per class only): {dec_txt()}. No decay or fluence law is fitted across classes; elapsed-time and lag-count decay are confounded within a sample (near-constant cadence), as in PR1417. {out_txt}.
- **Crowding controls.** {crowd_txt()}. Each split is within one sample, with the symmetric-clean covariate recomputed on the lag-9 successor catalogue; where a split is unmeasured or disagrees with the overall sign, that is stated in the tables and no pooled value is offered as a substitute.
- **Per-detector, per-filter and per-item coverage.** {measured_groups} groups are measured, {detected_groups} pass the frozen detection rule: {det_txt}. {detected_groups} passing group(s) among {measured_groups} measured groups are tabulated as run; no detection population is claimed from any single subgroup, and any overall per-sample group is judged only by the frozen rule above (its detected flag is in the per-sample templates and tables). Detector blocks of six rotate within each sample and each item has one filter, so detector, item and filter are partially confounded within a sample; pooled-within-sample per-detector values are reported as measured amplitudes, not hardware corrections, and no correction is recommended. Per-(filter, detector) groups within a sample are listed with counts in the tables; groups below the frozen n>=15 threshold are listed as unmeasured with raw values, not quoted as amplitudes.
- **Planted recovery (reported as run).** Frozen latent-level plants at lag>=2 levels (10/20/40 nJy expected A02 — lag-1 primary means are 64-120 nJy, PR1417 saturated lag2/lag1 is about 0.10-0.31, and the lag-2 to lag-8 primary means are of order a few nJy or less in S120 (S294 mean stacks are outlier-dominated as run at some earlier lags, medians of order a few nJy), while single-stamp A02 scatter is of order 100 nJy) in the first lag-9 successor image of each measured sample: pooled stack recovered/expected {f_stack:.2f} against the frozen band 0.80-1.25 (verdict {f_pass}; the stack ratio is the frozen verdict statistic at these levels because a single-stamp median ratio is noise-dominated by construction), pooled median ratio {f_med:.2f}, n={len(frozen_pl)}. Per-sample stack and median ratios are in the tables bundle, as run. Supplementary bright plants (n={len(bright_pl)}): median ratio {b_med:.2f}, stack {b_stack:.2f}. The differential diagnostic (planted minus unplanted A02 at the identical pixel, same extract code) gives frozen-set median ratio {f_diff:.2f} and bright-set {b_diff:.2f}; it isolates the pipeline response from any local background offset and does not change the frozen verdict. Template claims rest on stacks with bootstrap errors and shifted controls, never on single stamps.

## Inferred

Within each measured exposure-time class separately, the lag-9 template maps give the spatial form of any latent that persists at the predecessor pixel nine separated exposures later, its radial fall-off, and its per-sample amplitude relative to the published lag-1, lag-2, lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 maps of the same class (decay diagnostics tabulated per class; no pooled decay law across the 120/294/307 s classes or the two 306.76 s patterns is fitted here). For catalogue work in these fields, the per-sample lag-9 templates tabulated here are the appropriate latent-image predictor for separated-step sequences at lag 9 in the S120 and S294 patterns; the 1083 stare, which has no separated step, cannot be corrected from these templates and remains excluded, and S307/S307Q have no lag-9 template because their samples have no qualifying lag-9 successor. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated within-sample amplitudes is recommended given the block confounding.

## Confidence

Confidence in the per-sample lag-9 template measurement is good where the frozen detection rule passes in full (mean, median and paired estimators, shifted controls, null population, symmetric-clean gate per overall group), and the audit trail (rules frozen before any lag-9 stamp was read, header pair audit bundled, planted test reported as run including its frozen stack band) is in the bundled files. Confidence is weaker at lag 9, where amplitudes are smallest and expected at or below the lag-2 to lag-8 levels: groups failing any frozen item are reported as bracketed limits, not detections, and the per-sample stack ratios of the planted test are tabulated as run alongside the pooled verdict. The live Skydex index and live validator are for the coordinator at publish time; the offline validator result is recorded in the working folder.

## Left out

- Lags 1, 2, 3, 4, 5, 6, 7 and 8 (published ecliptic maps, used read-only as decay references) and lag >= 10.
- S307 and S307Q at lag 9 (no qualifying successor under the frozen criteria; coverage gaps, no substitute exposures used).
- The 1083 single-pointing stare and any same-pointing repeat (no separated step; cannot be corrected from these templates).
- Cross-filter pairs and any pooling across exposure-time classes or across the two 306.76 s samples.
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px).
- Per-(filter, detector) maps below the frozen n>=15 threshold (counts listed, amplitudes not quoted).
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures.
"""
import os as _os
_os.makedirs(SK,exist_ok=True)
open(SK+ID+".md","w").write(entry)
print("wrote",SK+ID+".md","short len",len(short))
print("claim len",len(claim))
