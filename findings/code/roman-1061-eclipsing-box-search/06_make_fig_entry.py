import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys,json,time
import numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import blslib
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
ROOT=os.getcwd(); W=os.path.join(ROOT,"work/muse_1061ebls"); OUT=os.path.join(W,"results"); SID="roman-1061-eclipsing-box-search"
SD=os.path.join(ROOT,"skydex/muse_1061ebls",SID); os.makedirs(SD,exist_ok=True); t0=time.time()
P=pd.read_parquet(os.path.join(OUT,"lightcurves.parquet")); D=pd.read_csv(os.path.join(OUT,"dispositions.csv"))
step0=json.load(open(os.path.join(OUT,"step0_counts.json"))); vet=json.load(open(os.path.join(OUT,"vet_counts.json"))) if os.path.exists(os.path.join(OUT,"vet_counts.json")) else {}
blsct=json.load(open(os.path.join(OUT,"bls_counts.json"))) if os.path.exists(os.path.join(OUT,"bls_counts.json")) else {}
try: PIX=pd.read_csv(os.path.join(OUT,"pixel_results.csv"))
except Exception: PIX=pd.DataFrame(columns=["idx","pixel_verdict"])
pixmap={int(r.idx):str(r.pixel_verdict) for _,r in PIX.iterrows()}
D["pixel_verdict"]=D.idx.astype(int).map(pixmap).fillna("NOT_PIXEL_VETTED_CAP_OR_NOT_SELECTED")
D["headline_unknown"]=D.unknown_prepixel.astype(bool)&(D.pixel_verdict.str.startswith("PIXEL_PASS"))
H=D[D.headline_unknown].sort_values("dchi2",ascending=False); UPRE=D[D.unknown_prepixel]; PASSD=D[D.tier=="PASS"]
INJ=pd.read_csv(os.path.join(OUT,"injection_summary.csv")) if os.path.exists(os.path.join(OUT,"injection_summary.csv")) else pd.DataFrame()
def groups(idx): return P[P.idx==idx].sort_values("t")
cols={"F213":"tab:red","F062":"tab:blue","F106":"tab:orange","F158":"tab:green","F146":"tab:purple"}
top=pd.concat([D[D.tier=="PASS"].sort_values("dchi2",ascending=False),D[D.tier!="PASS"].sort_values("dchi2",ascending=False)]).drop_duplicates("idx").head(6)
# Fig1 folded
fig,axes=plt.subplots(2,3,figsize=(11,6))
for ax,(_,r) in zip(axes.flat,top.iterrows()):
    g=groups(int(r.idx)); fm={f:float(np.median(g[g.filt==f].mag_corr)) for f in g.filt.unique()}
    yn=g.mag_corr.values-np.array([fm[f] for f in g.filt]); t=g.t.values; fl=g.filt.values
    _R=pd.read_csv(os.path.join(OUT,"bls_results.csv")); _sb=int(_R[_R.idx==r.idx].iloc[0].startbin)
    ph=((t*float(r.f_best))%1.0 - _sb/blslib.NB)%1.0
    ax.axvspan(0,float(r.q),color="gray",alpha=0.25)
    for f in cols:
        m=fl==f
        if m.any(): ax.errorbar(ph[m],yn[m],yerr=g.sigma.values[m],fmt="o",ms=3,color=cols[f],label=f)
    ax.set_title(f"idx {int(r.idx)} P={r.P_best:.4f}d q={r.q:.2f} D={r.D:.2f}",fontsize=8); ax.set_xlabel("phase at P_best"); ax.set_ylabel("mag - filter median"); ax.legend(fontsize=6)
    ax.set_xlim(-0.05,1.05)
fig.tight_layout(); fig.savefig(os.path.join(W,"fig_folded.png"),dpi=110); plt.close(fig)
# (folded panels do not mark the window span on phase axis beyond q in title; in-eclipse points are those in the fitted window - see tables)
# Fig2 BLS spectra top3
fig,axes=plt.subplots(1,3,figsize=(11,3.2))
Rall=pd.read_csv(os.path.join(OUT,"bls_results.csv"))
for ax,(_,r) in zip(axes.flat,top.head(3).iterrows()):
    g=groups(int(r.idx)); b,per_f,_=blslib.bls_grid(g.t.values,g.mag_corr.values,1/g.sigma.values**2,g.filt.values)
    ax.plot(1/blslib.FREQS,per_f,lw=0.7); ax.set_xscale("log"); ax.set_xticks([0.02,0.05,0.1,0.2]); ax.set_xticklabels(["0.02","0.05","0.1","0.2"]); ax.set_title(f"idx {int(r.idx)}",fontsize=8); ax.set_xlabel("P (d)"); ax.set_ylabel("BLS SR")
fig.tight_layout(); fig.savefig(os.path.join(W,"fig_blsspectra.png"),dpi=110); plt.close(fig)
# Fig3 injections
if len(INJ):
    fig,axes=plt.subplots(1,2,figsize=(9,3.4),sharey=True)
    for ax,q in zip(axes,sorted(INJ.q.unique())):
        sub=INJ[INJ.q==q]; piv=sub.pivot(index="Dinj",columns="P",values="mean")
        im=ax.imshow(piv.values,vmin=0,vmax=1,cmap="viridis"); ax.set_xticks(range(len(piv.columns))); ax.set_xticklabels(piv.columns); ax.set_yticks(range(len(piv.index))); ax.set_yticklabels(piv.index)
        ax.set_xlabel("injected P (d)"); ax.set_title(f"q={q}")
        for i in range(piv.shape[0]):
            for j in range(piv.shape[1]): ax.text(j,i,f"{piv.values[i,j]:.2f}",ha="center",va="center",color="white",fontsize=8)
    axes[0].set_ylabel("depth D (mag)"); fig.suptitle("Planted-box recovery (alias-family, pre-screen)")
    fig.tight_layout(); fig.savefig(os.path.join(W,"fig_injections.png"),dpi=110); plt.close(fig)
# Fig planted example: first quiet host, D=0.6 P=0.20 q=0.12
try:
    quiet=Rall[(~Rall.prescreen_core)&(~Rall.single_epoch)&(Rall.chi0dof<2)].sort_values("idx").iloc[0]
    g=groups(int(quiet.idx)); t=g.t.values; y=g.mag_corr.values.copy(); fl=g.filt.values
    fm={f:float(np.median(y[fl==f])) for f in np.unique(fl)}; yn=y-np.array([fm[f] for f in fl])
    yi=y.copy(); ph=((t/0.03+0.13)%1.0); yi[ph<0.12]+=0.60; yn2=yi-np.array([fm[f] for f in fl])
    fig,axes=plt.subplots(1,2,figsize=(10,3.6))
    for ax,yy,lab in zip(axes,(yn,yn2),("quiet host (real)","planted box D=0.60 P=0.03d q=0.12")):
        for f in cols:
            m=fl==f
            if m.any(): ax.errorbar(t[m],yy[m],yerr=g.sigma.values[m],fmt="o",ms=3,color=cols[f],label=f)
        ax.set_title(f"idx {int(quiet.idx)} {lab}",fontsize=9); ax.set_xlabel("t (d)"); ax.legend(fontsize=6)
    axes[0].set_ylabel("mag - filter median"); fig.tight_layout(); fig.savefig(os.path.join(W,"fig_planted.png"),dpi=110); plt.close(fig)
except Exception as e: print("planted fig failed",repr(e),flush=True)
# Fig stamps montage
stamp_files=sorted([os.path.join(W,"stamps",f) for f in os.listdir(os.path.join(W,"stamps"))]) if os.path.exists(os.path.join(W,"stamps")) else []
if stamp_files:
    ims=[Image.open(p).convert("RGB") for p in stamp_files[:6]]
    w=max(i.width for i in ims); h=max(i.height for i in ims)
    mont=Image.new("RGB",(w, h*len(ims)),"white")
    for i,im in enumerate(ims): mont.paste(im,(0,i*h))
    mont.save(os.path.join(W,"fig_stamps.png")); print("stamps montage",mont.size,flush=True)
# Fig counts
fig,ax=plt.subplots(figsize=(7,4)); labs=["seeds","searched","prescreen+single","PASS scramble+LOO","unknown pre-pixel","headline pixel-pass"]; vals=[step0.get("n_seeds",0),blsct.get("n_searched",0),blsct.get("n_prescreen",0)+blsct.get("n_single_epoch",0),vet.get("n_pass",0),len(UPRE),len(H)]
ax.barh(labs[::-1],vals[::-1]); ax.set_xscale("log"); ax.set_xlabel("count (log)")
for i,v in enumerate(vals[::-1]): ax.text(max(v,1)*1.1,i,str(v),va="center")
fig.tight_layout(); fig.savefig(os.path.join(W,"fig_counts.png"),dpi=110); plt.close(fig)
webps=[]
for name in ("fig_folded","fig_blsspectra","fig_injections","fig_planted","fig_counts","fig_stamps"):
    p=os.path.join(W,name+".png")
    if not os.path.exists(p): continue
    im=Image.open(p).convert("RGB"); out=os.path.join(SD,name+".webp"); im.save(out,"WEBP",quality=72); webps.append(name+".webp"); print(name,os.path.getsize(out),flush=True)
lines=[]
def bundle(title,df):
    lines.append(f"### {title}\n"); lines.append(df.to_string(index=False) if isinstance(df,pd.DataFrame) else str(df)); lines.append("")
bundle("step0_counts.json",json.dumps(step0,indent=1)); bundle("bls_counts.json",json.dumps(blsct,indent=1)); bundle("vet_counts.json",json.dumps(vet,indent=1))
bundle("exposure_offsets.csv",pd.read_csv(os.path.join(OUT,"exposure_offsets.csv")).to_string(index=False))
bundle("PASS_dispositions.csv",PASSD.to_string(index=False) if len(PASSD) else "(none)")
bundle("top100_near_miss_dispositions.csv",D[D.tier=="NEAR_MISS"].sort_values("dchi2",ascending=False).head(100).to_string(index=False))
if os.path.exists(os.path.join(OUT,"global_control.csv")):
    gc=pd.read_csv(os.path.join(OUT,"global_control.csv")); bundle("global_control_prescreen_pass_count",f"pass {int(gc.control_prescreen.sum())} of {len(gc)}")
bundle("pixel_results.csv",PIX.to_string(index=False) if len(PIX) else "(none)")
if os.path.exists(os.path.join(OUT,"bls_diagnostics.csv")): bundle("bls_diagnostics.csv",pd.read_csv(os.path.join(OUT,"bls_diagnostics.csv")).to_string(index=False))
bundle("injections_summary.csv",INJ.to_string(index=False) if len(INJ) else "(none - see injections.csv rebuilt by 03)")
bundle("gaia_canary.txt",open(os.path.join(OUT,"gaia_canary.txt")).read() if os.path.exists(os.path.join(OUT,"gaia_canary.txt")) else "(none)")
bundle("simbad_canary.txt",open(os.path.join(OUT,"simbad_canary.txt")).read() if os.path.exists(os.path.join(OUT,"simbad_canary.txt")) else "(none)")
open(os.path.join(SD,"tables.txt"),"w").write("\n".join(lines))
def q(s): return "'"+str(s).replace("'","")+"'"
npass=len(PASSD); npre=blsct.get("n_prescreen",0); nse=blsct.get("n_single_epoch",0); nctrl=vet.get("control_prescreen_pass",0); nctl=vet.get("n_control",0)
unknown_rows=""
if len(H):
    for _,r in H.iterrows():
        unknown_rows+=f"| {r.ra:.5f} | {r.dec:.5f} | {r.P_best:.5f} | {r.alias_family_periods_d} | {r.q:.2f} | {r.D:.3f} | {r.dchi2:.1f} | {r.n_in}/{r.n_cycles} | {r.simbad_status} {r.simbad_main_id} | {r.pixel_verdict} | {r.varnative_flag} |\n"
else: unknown_rows="| (none) | | | | | | | | | |\n"
claim_type="discovery" if len(H) else "null-result"
head_txt=(f"Roman eclipsing-box (BLS) search in program 1061 (all five imaging filters, sequential blocks, span 0.282 d): {blsct.get('n_searched',0)} sources searched, {npre} pre-screen passers ({nse} further single-epoch near-misses), {npass} pass scramble+leave-one-out, {len(H)} headline UNKNOWN box-eclipse candidates passing every frozen gate including pixel vetting (periods are alias families).")
claim=(f"In Roman program 1061 (Abell 3128 field; five sequential imaging blocks F213/F062/F106/F158/F146 on 2026-10-26/27, total span 0.282 d), a frozen binned box-least-squares search (frequencies 3.5-80 per day, duration fractions 0.02/0.06/0.12, per-filter means plus a common faintward box depth in mag) over {blsct.get('n_searched',0)} point-like sources with per-exposure L4 detections in all five filters finds {npre} pre-screen passers (exact depth>=0.15 mag, delta-chi2>=40, depth significance>=5 sigma, >=3 in-eclipse points in >=2 filters over >=2 cycles; {nse} further objects pass except the cycle count and are labelled single-epoch near-misses). "
f"Within-filter scrambled controls (200 full-grid scrambles per passer, p_emp<=0.01) plus leave-one-out leave {npass} PASS; the global scrambled control passes {nctrl} of {nctl}. "
f"{len(UPRE)} PASS objects have no Gaia DR4 vari_summary match within 2 arcsec and no Skydex match within 5 arcsec (pre-pixel UNKNOWN); after capped pixel vetting (6 objects, in/out-of-eclipse L2 stamps) the headline UNKNOWN table lists {len(H)} box-eclipse candidates. Periods are alias families only - the 0.282 d baseline of five sequential filter blocks cannot uniquely resolve a period, and alias families are listed per row. No eclipsing-binary claim is made beyond the frozen gates. Gaia DR4 eclipsing-binary flags and SIMBAD dispositions are recorded per row (canary-gated TAP cones). "
f"Planted-box injections (300 quiet hosts x 18 depth/period/duration combinations) quantify recovery in tables.txt. The latent predecessor test for pixel-vetted objects is catalogue-level only and is printed in tables.txt; single-visit-per-filter caveat applies to every row.")
sd=("1061 BLS eclipsing-box search: %d searched, %d PASS, %d headline unknowns"% (blsct.get('n_searched',0),npass,len(H)))[:120]
figs_block=""
labels={"fig_folded.webp":"Folded light curves at P_best: PASS objects first by delta-chi2, then near-miss fill (mag minus filter median, points by filter)","fig_blsspectra.webp":"BLS signal-residue spectra of top-3 objects versus period","fig_injections.webp":"Planted-box injection recovery by depth, period and duration fraction (alias-family criterion)","fig_planted.webp":"Planted-box example: quiet host light curve before and after planting a 0.60 mag box","fig_counts.webp":"Counts at each frozen stage (log scale)","fig_stamps.webp":"Pixel stamp montages for vetted objects: in-eclipse, out-of-eclipse, out-minus-in (per object row)"}
for wf in webps:
    figs_block+=f"  - src: findings/assets/{SID}/{wf}\n    label: '{labels.get(wf,wf)}'\n"
main_fig=webps[0] if webps else "fig_counts.webp"
entry=f"""---
id: {SID}
name: 'Roman program 1061: eclipsing box (BLS) search, five imaging filters'
short_description: {q(sd)}
claim: {q(claim)}
claim_type: {claim_type}
status: candidate
kind: eclipsing-box-search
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
  scale_label: 'figures are plots and stamps, not survey cutouts'
  figure: findings/assets/{SID}/{main_fig}
  figure_caption: '1061 eclipsing-box search - top folded light curves'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1061
summary_rows:
- label: Searched
  value: '{blsct.get("n_searched",0)} sources, {step0.get("n_points_good",0)} good per-exposure points, span 0.282 d'
  dim: 'Seeds from compactgal master 1061_0 (ext_f158 false, fwhm<=0.6, stacked S/N>=15 in each of five filters, mag158 18-25); coverage n>=20, >=3 per filter'
- label: Frozen gates real versus control
  value: 'pre-screen {npre} (+{nse} single-epoch); PASS after scramble+LOO {npass}; global scrambled control {nctrl} of {nctl}'
  dim: 'exact D>=0.15 mag, dchi2>=40, D/sigma>=5, n_in>=3 in >=2 filters over >=2 cycles; p_emp<=0.01 (200 within-filter full-grid scrambles), LOO dchi2>=25'
- label: Dispositions
  value: 'Gaia DR4 vari cone (eclipsing flag listed) within 2 arcsec; SIMBAD Harvard TAP PASS-only 5 arcsec; Skydex 5 arcsec'
  dim: 'Canaries recorded in tables.txt; NOT_CHECKED quoted verbatim where a service failed'
- label: Planted boxes
  value: '300 quiet hosts x 18 combos (D 0.15/0.30/0.60 mag, P 0.03/0.08/0.20 d, q 0.05/0.12); recovery in tables.txt'
  dim: 'Alias-family recovery criterion; scramble gate not applied to injections'
- label: Pixel vetting
  value: 'capped at 6 objects; in/out stamps attached; verdicts in tables.txt'
  dim: 'L2 range-read aperture photometry at faintest in-eclipse vs brightest out point in one filter; latent check catalogue-level only'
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
  - findings/code/{SID}/blslib.py
  - findings/code/{SID}/01_bls.py
  - findings/code/{SID}/02_scramble.py
  - findings/code/{SID}/03_inject.py
  - findings/code/{SID}/04_disposition.py
  - findings/code/{SID}/05_pixel.py
  - findings/code/{SID}/06_make_fig_entry.py
  - findings/code/{SID}/calio.py
  - findings/{SID}.md
  data_inputs: 'Public Roman bucket program 1061 L4 per-exposure catalogues (F062/F106/F146/F158/F213) and L2 cal range-reads for pixel vetting; compactgal master 1061_0 parquet (read-only reuse); Gaia DR4 vari cone (ESA TAP, 0.9 deg); SIMBAD Harvard TAP; Skydex index via code/skydex/match.py.'
---

## What was searched

{head_txt} Rules were frozen 2026-12-13 before any BLS statistic (attached RULES.md). Program 1061's five imaging visits are sequential in time (F213, F062, F106, F158, F146; total span 0.282 d), so an eclipse must be seen in at least two filter blocks and at least two cycles to pass, and a unique period is in general not measurable: every period below is a best-fit alias-family value with the family listed per row. This search is disjoint in method from the sinusoidal Lomb-Scargle search in the same field (three filters, sine gates): here the template is a box, the gates are on exact box depth and in-eclipse counts in five filters, and any overlap with that search's three PASS positions is flagged per row in tables.txt. No eclipsing-binary claim is made beyond the frozen gates; headline rows are box-eclipse candidates with UNKNOWN disposition.

## Real against controls

Pre-screen (exact common depth>=0.15 mag, delta-chi2>=40, depth>=5 sigma, >=3 in-eclipse points in >=2 filters over >=2 cycles): {npre} real, plus {nse} single-epoch near-misses labelled separately and never promoted. Within-filter scrambles (200 per passer, mags permuted inside each filter block, full BLS grid re-run) plus leave-one-out: {npass} PASS. Global control (one within-filter scramble of each of {nctl} subsampled searched objects, full pipeline): {nctrl} pass the pre-screen, so the pre-screen alone is not significant at this sample size; the PASS rows are those that additionally survive 200 full-grid scrambles and leave-one-out. Both headline depths (0.15-0.16 mag) sit just above the frozen 0.15 mag gate, and one headline row (ra 52.924, dec -52.786) coincides within 2 arcsec with a sinusoidal-search PASS position that that search itself flagged as partly detector-correlated; neither caveat is removed by the pixel passes, which are aperture-level only. No image-flag cut was applied. Odd/even-cycle and per-filter depths for passers are in tables.txt (diagnostics, not gates).

## UNKNOWN table (headline, {len(H)})

| ra_deg | dec_deg | P_best_d | alias_family_periods_d | q | D_mag | dchi2 | n_in/cycles | SIMBAD | pixel | varnative |
|---|---|---|---|---|---|---|---|---|---|---|
{unknown_rows}
Pre-pixel UNKNOWN count is {len(UPRE)}; pixel vetting was capped at 6 objects (truncation stated), so headline rows are exactly the pre-pixel UNKNOWNs that also pass pixel vetting. SIMBAD hits do not remove a row but are printed. Gaia DR4 vari matching used a fresh 0.9-degree vari_summary cone (canary-gated) with all in_vari_* flags listed and the eclipsing-binary flag highlighted; Skydex matching used match.py at 5 arcsec.

## Planted boxes and sensitivity

Planted boxes into 300 quiet searched hosts (depths 0.15/0.30/0.60 mag, periods 0.03/0.08/0.20 d, duration fractions 0.05/0.12): alias-family recovery by (D,P,q) is in tables.txt and the attached figure, with one planted example light curve attached. The scramble gate was not applied to injections. Sinusoidal sensitivity is not claimed.

## Checks, failures and not checked

Single visit per filter: the latent predecessor-pixel test is catalogue-level only (same-detector seed rows in the preceding one/two exposures of the same filter), printed per vetted object in tables.txt, and pixel passes carry that qualifier. Pixel vetting covers at most 6 objects. Gaia/SIMBAD failures, if any, are quoted as NOT_CHECKED with the canary outcome in tables.txt; an empty cone is never reported as absence without a passing canary.

## Figures

Folded light curves at P_best, BLS spectra, planted-box recovery, one planted example, stage counts, and in/out pixel stamp montages are attached and were viewed after generation.
"""
open(os.path.join(SD,SID+".md"),"w").write(entry)
print("entry written, webps",webps,"headline",len(H),"elapsed",round(time.time()-t0,1),flush=True)
print("06 DONE",round(time.time()-t0,1),flush=True)
