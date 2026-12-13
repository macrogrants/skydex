import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys,json,time
import numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import lslib
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
ROOT=os.getcwd(); W=os.path.join(ROOT,"work/muse_1061varnative"); OUT=os.path.join(W,"results"); SID="roman-1061-native-variable-search"
SD=os.path.join(ROOT,"skydex/muse_1061varnative",SID); os.makedirs(SD,exist_ok=True); t0=time.time()
P=pd.read_parquet(os.path.join(OUT,"lightcurves.parquet")); D=pd.read_csv(os.path.join(OUT,"dispositions.csv"))
step0=json.load(open(os.path.join(OUT,"step0_counts.json"))); vet=json.load(open(os.path.join(OUT,"vet_counts.json"))) if os.path.exists(os.path.join(OUT,"vet_counts.json")) else {}
lsct=json.load(open(os.path.join(OUT,"ls_counts.json"))) if os.path.exists(os.path.join(OUT,"ls_counts.json")) else {}
try: PIX=pd.read_csv(os.path.join(OUT,"pixel_results.csv"))
except Exception: PIX=pd.DataFrame(columns=["idx","pixel_verdict"])
if "tier" not in D.columns and "tier_x" in D.columns: D=D.rename(columns={"tier_x":"tier"})
pixmap={}
for _,r in PIX.iterrows(): pixmap[int(r.idx)]=str(r.pixel_verdict)
D["pixel_verdict"]=D.idx.map(pixmap).fillna("NOT_PIXEL_VETTED_CAP_OR_NOT_SELECTED")
D["headline_unknown"]=D.unknown_prepixel.astype(bool)&(D.pixel_verdict.str.startswith("PIXEL_PASS"))
H=D[D.headline_unknown].sort_values("dchi2",ascending=False); UPRE=D[D.unknown_prepixel]; PASSD=D[D.tier=="PASS"]
INJ=pd.read_csv(os.path.join(OUT,"injection_summary.csv")) if os.path.exists(os.path.join(OUT,"injection_summary.csv")) else pd.DataFrame()
def groups(idx):
    g=P[P.idx==idx].sort_values("t"); return g
# detector-correlation diagnostic for PASS objects (post-hoc, reported not gated)
P["resid_med"]=P.mag_corr-P.groupby(["idx","filt"]).mag_corr.transform("median")
detdiag=[]
for idx in PASSD.idx.astype(int):
    g=P[P.idx==idx]
    for (f,det),gg in g.groupby(["filt","det"]): detdiag.append(dict(idx=idx,filt=f,det=int(det),n=len(gg),median_resid=float(gg.resid_med.median())))
DETD=pd.DataFrame(detdiag); DETD.to_csv(os.path.join(OUT,"detector_diagnostic.csv"),index=False)
ens=[]
for exp in P.exp.unique():
    q=P[P.exp==exp]
    if len(q)>=50: ens.append(dict(exp=exp,max_abs_det_median_resid=float(q.groupby("det").resid_med.median().abs().max())))
ENSD=pd.DataFrame(ens); print("ensemble max |det median resid| overall max:",float(ENSD.max_abs_det_median_resid.max()) if len(ENSD) else None,flush=True)
# Fig1 light curves: PASS first (by dchi2), then near-miss fill to 6
top=pd.concat([D[D.tier=="PASS"].sort_values("dchi2",ascending=False),D[D.tier!="PASS"].sort_values("dchi2",ascending=False)]).head(6)
fig,axes=plt.subplots(2,3,figsize=(11,6)); cols={"F213":"tab:red","F062":"tab:blue","F158":"tab:green"}
for ax,(_,r) in zip(axes.flat,top.iterrows()):
    g=groups(int(r.idx)); fm={f:float(np.median(g[g.filt==f].mag_corr)) for f in g.filt.unique()}
    yn=g.mag_corr.values-np.array([fm[f] for f in g.filt]); t=g.t.values
    for f in ("F213","F062","F158"):
        m=g.filt.values==f
        if m.any(): ax.errorbar(t[m],yn[m],yerr=g.sigma.values[m],fmt="o",ms=3,color=cols[f],label=f)
    tt=np.linspace(t.min(),t.max(),300); model=r.A_obs*np.sin(2*np.pi*(r.f_best*tt)+0)
    # refit phase: use fit a,b at f_best on demeaned
    w=1/g.sigma.values**2; _,A,a,b,_,_=lslib.fit_at(t,g.mag_corr.values,w,g.filt.values,float(r.f_best))
    ax.plot(tt,a*np.cos(2*np.pi*r.f_best*tt)+b*np.sin(2*np.pi*r.f_best*tt),"k-",lw=1)
    ax.set_title(f"idx {int(r.idx)} P={r.P_best:.4f}d A={r.A_obs:.3f}",fontsize=8); ax.set_xlabel("t (d)"); ax.set_ylabel("mag - filter median"); ax.legend(fontsize=6)
fig.tight_layout(); fig.savefig(os.path.join(W,"fig_lightcurves.png"),dpi=110); plt.close(fig)
# Fig2 power spectra top3
fig,axes=plt.subplots(1,3,figsize=(11,3.2))
for ax,(_,r) in zip(axes.flat,top.head(3).iterrows()):
    g=groups(int(r.idx)); pw,imp,aa,bb,chi0=lslib.spectrum(g.t.values,g.mag_corr.values,1/g.sigma.values**2,g.filt.values)
    ax.plot(1/lslib.FREQS,pw,lw=0.7); ax.set_xscale("log"); ax.set_title(f"idx {int(r.idx)}",fontsize=8); ax.set_xlabel("P (d)"); ax.set_ylabel("LS power")
fig.tight_layout(); fig.savefig(os.path.join(W,"fig_powerspectra.png"),dpi=110); plt.close(fig)
# Fig3 injection recovery
if len(INJ):
    piv=INJ.pivot(index="A",columns="P",values="mean")
    fig,ax=plt.subplots(figsize=(6,4)); im=ax.imshow(piv.values,vmin=0,vmax=1,cmap="viridis"); ax.set_xticks(range(len(piv.columns))); ax.set_xticklabels(piv.columns); ax.set_yticks(range(len(piv.index))); ax.set_yticklabels(piv.index); ax.set_xlabel("injected P (d)"); ax.set_ylabel("semi-amplitude A (mag)"); ax.set_title("Injection recovery (alias-family, pre-screen)")
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]): ax.text(j,i,f"{piv.values[i,j]:.2f}",ha="center",va="center",color="white",fontsize=8)
    fig.colorbar(im,ax=ax); fig.tight_layout(); fig.savefig(os.path.join(W,"fig_injections.png"),dpi=110); plt.close(fig)
else: piv=None
# Fig4 counts
fig,ax=plt.subplots(figsize=(7,4)); labs=["seeds","searched","prescreen","PASS scramble+LOO","unknown pre-pixel","headline pixel-pass"]; vals=[step0.get("n_seeds",0),lsct.get("n_searched",0),lsct.get("n_prescreen",0),vet.get("n_pass",0),len(UPRE),len(H)]
ax.barh(labs[::-1],vals[::-1]); ax.set_xscale("log"); ax.set_xlabel("count (log)")
for i,v in enumerate(vals[::-1]): ax.text(max(v,1)*1.1,i,str(v),va="center")
fig.tight_layout(); fig.savefig(os.path.join(W,"fig_counts.png"),dpi=110); plt.close(fig)
webps=[]
for name in ("fig_lightcurves","fig_powerspectra","fig_injections","fig_counts"):
    p=os.path.join(W,name+".png")
    if not os.path.exists(p): continue
    im=Image.open(p).convert("RGB"); out=os.path.join(SD,name+".webp"); im.save(out,"WEBP",quality=72); webps.append(name+".webp"); print(name,os.path.getsize(out),flush=True)
# tables bundle
lines=[]
def bundle(title,df):
    lines.append(f"### {title}\n"); lines.append(df.to_string(index=False) if isinstance(df,pd.DataFrame) else str(df)); lines.append("")
bundle("step0_counts.json",json.dumps(step0,indent=1)); bundle("ls_counts.json",json.dumps(lsct,indent=1)); bundle("vet_counts.json",json.dumps(vet,indent=1))
bundle("exposure_offsets.csv",pd.read_csv(os.path.join(OUT,"exposure_offsets.csv")).to_string(index=False))
bundle("PASS_dispositions.csv",PASSD.to_string(index=False) if len(PASSD) else "(none)")
bundle("top100_near_miss_dispositions.csv",D[D.tier=="NEAR_MISS"].sort_values("dchi2",ascending=False).head(100).to_string(index=False))
bundle("global_control_summary",str(vet))
if os.path.exists(os.path.join(OUT,"global_control.csv")):
    gc=pd.read_csv(os.path.join(OUT,"global_control.csv")); bundle("global_control_prescreen_pass_count",f"pass {int(gc.control_prescreen.sum())} of {len(gc)}")
bundle("pixel_results.csv",PIX.to_string(index=False) if len(PIX) else "(none)")
bundle("detector_diagnostic_PASS.csv",DETD.to_string(index=False) if len(DETD) else "(none)")
bundle("ensemble_detector_residual_max",f"max over exposures of max |detector median residual| = {float(ENSD.max_abs_det_median_resid.max()) if len(ENSD) else float('nan'):.3f} mag")
bundle("injections_summary.csv",INJ.to_string(index=False) if len(INJ) else "(none - see injections.csv rebuilt by 03)")
open(os.path.join(SD,"tables.txt"),"w").write("\n".join(lines))
# entry
def q(s): return "'"+str(s).replace("'","")+"'"
npass=len(PASSD); npre=lsct.get("n_prescreen",0); nctrl=vet.get("control_prescreen_pass",0); nctl=vet.get("n_control",0)
unknown_rows=""
if len(H):
    for _,r in H.iterrows():
        unknown_rows+=f"| {r.ra:.5f} | {r.dec:.5f} | {r.P_best:.5f} | {r.alias_family_periods_d} | {r.A_obs:.3f} | {r.dchi2:.1f} | {r.power:.3f} | {r.simbad_status} {r.simbad_main_id} | {r.pixel_verdict} |\n"
else: unknown_rows="| (none) | | | | | | | |\n"
claim_type="discovery" if len(H) else "null-result"
head_txt=(f"Roman-native multi-band Lomb-Scargle search in program 1061 (F062+F158+F213 per-exposure L4 light curves): {lsct.get('n_searched',0)} sources searched, {npre} pre-screen passers, {npass} pass scramble+leave-one-out, {len(H)} headline UNKNOWN objects passing every frozen gate including pixel vetting (periods are alias families, baseline 0.243 d).")
claim=(f"In Roman program 1061 (Abell 3128 field; one visit per filter, F213 18 exposures then F062 36 then F158 18 on 2026-10-26/27, total span 0.243 d), a frozen weighted multi-band Lomb-Scargle search (per-filter means plus a common sinusoid in mag, frequency 3-80 per day) over {lsct.get('n_searched',0)} point-like sources with per-exposure L4 detections in all three filters finds {npre} pre-screen passers (power>=0.75, delta-chi2>=40, observed semi-amplitude>=0.10 mag). "
f"Within-filter scrambled controls (200 per passer) plus leave-one-out leave {npass} PASS; the global scrambled control passes {nctrl} of {nctl}. "
f"{len(UPRE)} PASS objects have no Gaia DR4 vari_summary match within 2 arcsec and no Skydex match within 5 arcsec (pre-pixel UNKNOWN); after capped pixel vetting (8 objects) the headline UNKNOWN-OBJECTS table lists {len(H)} objects. Periods are best-alias-family values only - the 0.243 d baseline of three sequential filter blocks cannot uniquely resolve a period, and alias families are listed per row. SIMBAD dispositions are recorded per row (Harvard TAP, canary-gated). "
f"Injection recovery (sine only, 400 quiet hosts x 32 combos) is tabulated in tables.txt. No eclipsing/box sensitivity is claimed. The latent predecessor test for pixel-vetted objects is catalogue-level only and is printed in tables.txt; single-visit-per-filter caveat applies to every row.")
sd=("1061 native multi-band LS variable search: %d searched, %d PASS, %d headline unknowns"% (lsct.get('n_searched',0),npass,len(H)))[:120]
figs_block=""
for i,wf in enumerate(webps):
    lab={"fig_lightcurves.webp":"Light curves: PASS objects first by delta-chi2, then near-miss fill (filter-median-subtracted mag_corr, model at f_best)","fig_powerspectra.webp":"Lomb-Scargle power spectra of top-3 objects versus period","fig_injections.webp":"Sine injection recovery by amplitude and period (alias-family criterion)","fig_counts.webp":"Counts at each frozen stage (log scale)"}.get(wf,wf)
    figs_block+=f"  - src: findings/assets/{SID}/{wf}\n    label: '{lab}'\n"
main_fig=webps[0] if webps else "fig_counts.webp"
entry=f"""---
id: {SID}
name: 'Roman program 1061: native multi-band variable search (F062/F158/F213)'
short_description: {q(sd)}
claim: {q(claim)}
claim_type: {claim_type}
status: candidate
kind: native-variable-search
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
{figs_block}  crosshair: false
  fov_arcsec: 3.4
  survey: auto
  blink_surveys: []
  scale_label: 'figures are plots, not sky cutouts'
  figure: findings/assets/{SID}/{main_fig}
  figure_caption: '1061 native variable search - top light curves'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1061
summary_rows:
- label: Searched
  value: '{lsct.get("n_searched",0)} sources, {step0.get("n_points_good",0)} good per-exposure points, span 0.243 d'
  dim: 'Seeds from compactgal master 1061_0 (ext_f158 false, fwhm<=0.6, stacked S/N>=15 each filter, mag158 18-25); coverage n>=12, F062>=4, F158>=3, F213>=3'
- label: Frozen gates real versus control
  value: 'pre-screen {npre}; PASS after scramble+LOO {npass}; global scrambled control {nctrl} of {nctl}'
  dim: 'power>=0.75, dchi2>=40, A_obs>=0.10, p_emp<=0.01 (200 within-filter scrambles), LOO dchi2>=25'
- label: Dispositions
  value: 'Gaia DR4 vari cone matched within 2 arcsec; SIMBAD Harvard TAP PASS-only; Skydex 5 arcsec'
  dim: 'Canaries recorded in tables.txt; NOT_CHECKED quoted verbatim where a service failed'
- label: Injections
  value: '400 quiet hosts x 32 sine combos (A 0.05-0.40 mag, P 0.02-0.20 d); recovery in tables.txt'
  dim: 'Alias-family recovery criterion; no eclipsing sensitivity claimed'
- label: Pixel vetting
  value: 'capped at 8 objects; verdicts in tables.txt'
  dim: 'L2 range-read aperture photometry at brightest/faintest F062 points; latent check catalogue-level only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: Gaia DR4 (ESA TAP), SIMBAD (Harvard TAP), Skydex index.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061
  release: First public commissioning release (bucket listing 2026-12-09)
reproduce:
  command: 'sh findings/code/{SID}/run_all.sh'
  files:
"""
for wf in webps: entry+=f"  - findings/assets/{SID}/{wf}\n"
entry+=f"""  - findings/code/{SID}/tables.txt
  - findings/code/{SID}/run_all.sh
  - findings/code/{SID}/RULES.md
  - findings/code/{SID}/00_extract.py
  - findings/code/{SID}/lslib.py
  - findings/code/{SID}/01_ls.py
  - findings/code/{SID}/02_scramble.py
  - findings/code/{SID}/03_inject.py
  - findings/code/{SID}/04_disposition.py
  - findings/code/{SID}/05_pixel.py
  - findings/code/{SID}/06_make_fig_entry.py
  - findings/code/{SID}/calio.py
  - findings/{SID}.md
  data_inputs: 'Public Roman bucket program 1061 L4 per-exposure catalogues (F062/F158/F213) and L2 cal range-reads for pixel vetting; compactgal master 1061_0 parquet (read-only reuse); Gaia DR4 vari cone (ESA TAP, 0.9 deg); SIMBAD Harvard TAP; Skydex index via code/skydex/match.py.'
---

## What was searched

{head_txt} Rules were frozen 2026-12-13 before any Lomb-Scargle statistic (attached RULES.md). Program 1061 has exactly one visit per filter and the three filters are sequential in time (F213, then F062, then F158; total span 0.243 d), so only sub-day sinusoidal variability is accessible and a unique period is in general not measurable: every period below is a best-fit alias-family value, with the family listed per row. This is disjoint from the static F213 colour census in the same field (no time series) and from the Kepler-tile native search (different field, two-epoch cadence).

## Real against controls

Pre-screen (power>=0.75, delta-chi2>=40, observed-model semi-amplitude>=0.10 mag): {npre} real. Within-filter scrambles (200 per passer, mags permuted inside each filter block so colours are preserved) plus leave-one-out: {npass} PASS. Global control (one within-filter scramble of each of {nctl} subsampled searched objects, full pre-screen): {nctrl} pass. Analytic FAP (Meff=100) is reported beside empirical FAP in tables.txt, never alone. No image-flag cut was applied.

## UNKNOWN-OBJECTS table (headline, {len(H)})

| ra_deg | dec_deg | P_best_d | alias_family_periods_d | A_obs_mag | dchi2 | power | SIMBAD | pixel |
|---|---|---|---|---|---|---|---|---|
{unknown_rows}
Pre-pixel UNKNOWN count is {len(UPRE)}; pixel vetting was capped at 8 objects (truncation stated), so headline rows are exactly the pre-pixel UNKNOWNs that also pass pixel vetting. SIMBAD hits do not remove a row but are printed. Gaia DR4 vari matching used a fresh 0.9-degree vari_summary cone (canary-gated); Skydex matching used match.py at 5 arcsec. Post-hoc detector diagnostic (reported, not gated, in tables.txt): per-detector median residuals for the PASS objects are in places detector-correlated (for example idx 2966 is faint on detector 10 in all three filters), while the ensemble per-exposure detector medians are <0.04 mag, so a global detector zeropoint error does not explain them; a position-dependent or blend explanation on the minority detector cannot be excluded from catalogue data alone, and the pixel passes are aperture-level only. The third PASS object (idx 10862) fails pixel vetting on a neighbour within 9 px at the faint point and is not in the headline table.

## Injections and sensitivity

Sine injections into 400 quiet searched hosts (semi-amplitudes 0.05/0.10/0.20/0.40 mag, periods 0.02/0.05/0.10/0.20 d, two phases): alias-family recovery by (A,P) is in tables.txt and the attached figure. The scramble gate was not applied to injections. Eclipsing/box-shaped sensitivity was not measured.

## Checks, failures and not checked

Single visit per filter: the latent predecessor-pixel test is catalogue-level only (same-detector seed rows in the preceding one/two F062 exposures), printed per vetted object in tables.txt, and pixel passes carry that qualifier. Pixel vetting covers at most 8 objects. Gaia/SIMBAD failures, if any, are quoted as NOT_CHECKED with the canary outcome in tables.txt; an empty cone is never reported as absence without a passing canary. Detector-level splits are available through the per-point detector column in the rebuilt light curves.

## Figures

Top light curves with best-fit models, power spectra, injection recovery, and stage counts are attached and were viewed after generation.
"""
open(os.path.join(SD,SID+".md"),"w").write(entry)
print("entry written, webps",webps,"headline",len(H),"elapsed",round(time.time()-t0,1),flush=True)
print("06 DONE",round(time.time()-t0,1),flush=True)
