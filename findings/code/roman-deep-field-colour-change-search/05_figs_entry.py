import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT="."; RES=ROOT+"/work/muse_deepcolvar/results"; SKY=ROOT+"/skydex/muse_deepcolvar"
ID="roman-deep-field-colour-change-search"
os.makedirs(SKY+"/"+ID,exist_ok=True)
def rd(p,default=None):
    try: return pd.read_csv(p)
    except Exception: return default
P=rd(RES+"/screen_passers.csv",pd.DataFrame())
PV=rd(RES+"/pixel_vet.csv",pd.DataFrame())
DI=rd(RES+"/disposition.csv",pd.DataFrame())
SX=rd(RES+"/skydex_out.csv",pd.DataFrame())
ctrl=""
if os.path.exists(RES+"/02_summary.txt"): ctrl=open(RES+"/02_summary.txt").read()
# UNKNOWN set
unk=pd.DataFrame()
if len(PV) and len(DI):
    M=PV.merge(DI,on=["prog","lab","ra","dec","pixel_pass"],how="left",suffixes=("","_d"))
    sxhits=set()
    if SX is not None and len(SX) and "query" in SX: sxhits=set(SX["query"].astype(str))
    def isunk(r):
        if str(r.pixel_pass)!="PASS": return False
        if str(r.get("gaia_status",""))=="MATCH_prop_lt1arcsec": return False
        if str(r.get("simbad_status",""))=="COUNTERPART_lt2arcsec": return False
        if str(int(r.lab)) in sxhits: return False
        return True
    M["UNKNOWN"]=M.apply(isunk,axis=1); unk=M[M.UNKNOWN].copy()
else:
    M=PV.copy()
unk.to_csv(RES+"/unknown_objects.csv",index=False)
# fig1 epoch colours finalists
fig,axes=plt.subplots(1,3,figsize=(13,4),squeeze=False)
for ci,prog in enumerate(["1049","1062","1084"]):
    ax=axes[0][ci]
    try:
        E=pd.read_parquet(RES+"/epoch_colour_"+prog+".parquet")
    except Exception: E=pd.DataFrame()
    if len(P):
        labs=P[P.prog.astype(str)==prog].lab.unique()
        for lab in labs:
            g=E[E.lab==lab].sort_values("epoch")
            if len(g): ax.errorbar(g.epoch,g.C,yerr=g.sigmaC,marker="o",ms=4,lw=1,label="lab "+str(lab))
    ax.axhline(0,color="k",lw=0.7); ax.set_title(prog+" epoch colour (finalists)"); ax.set_xlabel("epoch"); ax.set_ylabel("primary colour mag"); ax.legend(fontsize=7)
    if len(E)==0: ax.text(0.5,0.5,"no data",transform=ax.transAxes,ha="center")
fig.tight_layout(); fig.savefig(RES+"/fig_epoch_colours.png",dpi=110); plt.close(fig)
# fig2 D vs S eligible scatter sampled + passers
fig,ax=plt.subplots(figsize=(8,4.5))
for prog,col in [("1049","tab:blue"),("1062","tab:orange"),("1084","tab:green")]:
    try: S=pd.read_parquet(RES+"/source_summary_"+prog+".parquet")
    except Exception: continue
    elig=S[(S.nuse>=2)&(S.med_magA>=18)&(S.med_magA<=26.5)&(S.med_magB>=18)&(S.med_magB<=26.5)&(S.med_nn>=1.5)&(S.max_sigmaC<=0.12)]
    samp=elig.sample(min(4000,len(elig)),random_state=1) if len(elig) else elig
    ax.scatter(samp.D,samp.S,s=4,alpha=0.35,label=prog+" eligible sample",color=col)
    if len(P):
        pp=P[P.prog.astype(str)==prog]; ax.scatter(pp.D,pp.S,s=60,marker="x",color=col,label=prog+" screen passers")
ax.axvline(0.35,color="r",ls="--",lw=1); ax.axhline(6,color="r",ls="--",lw=1)
ax.set_xlabel("delta-colour range D (mag)"); ax.set_ylabel("significance S"); ax.set_xlim(0,1.6); ax.set_ylim(0,20); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(RES+"/fig_D_vs_S.png",dpi=110); plt.close(fig)
print("figs done passers="+str(len(P))+" pixelPASS="+str(int((PV.pixel_pass=="PASS").sum()) if len(PV) else 0)+" UNKNOWN="+str(len(unk)))
# store for entry script part
unk.to_pickle(RES+"/unknown.pkl"); M.to_csv(RES+"/merged_vet.csv",index=False) if len(PV) else None
import json, shutil
def q(s): return json.dumps(str(s))
def f3(x):
    try: return format(float(x),".3f")
    except Exception: return "nan"
# funnel counts from source summaries
funnel={}
for prog in ["1049","1062","1084"]:
    try:
        S=pd.read_parquet(RES+"/source_summary_"+prog+".parquet")
        funnel[prog]=dict(sources=len(S),nuse2=int((S.nuse>=2).sum()),elig=int(((S.nuse>=2)&(S.med_magA>=18)&(S.med_magA<=26.5)&(S.med_magB>=18)&(S.med_magB<=26.5)&(S.med_nn>=1.5)&(S.max_sigmaC<=0.12)).sum()))
    except Exception: funnel[prog]=dict(sources=0,nuse2=0,elig=0)
npixpass=int((PV.pixel_pass=="PASS").sum()) if len(PV) else 0
npass=len(P)
hasunk=len(unk)>0
claim_type="candidate list" if hasunk else "null-result"
# UNKNOWN table text
unklines=[]
if hasunk:
    for _,r in unk.iterrows():
        _sn=str(r.get("simbad_nearest","")); _ss=(" nearest "+_sn+" at "+f3(r.get("simbad_sep",np.nan))+" arcsec") if _sn not in ("nan","","None") else ""
        unklines.append("- "+str(r.prog)+" lab "+str(int(r.lab))+": RA "+format(float(r.ra),".5f")+" Dec "+format(float(r.dec),".5f")+", primary colour "+str(r.filtA)+"-"+str(r.filtB)+", catalogue delta-colour range "+f3(r.Dcat)+" mag (S="+f3(r.Scat)+", epochs "+str(int(r.elo))+" to "+str(int(r.ehi)) +"), pixel delta-colour "+f3(r.Dpix_signed)+" mag, median mags "+f3(r.med_magA)+"/"+f3(r.med_magB)+", median nn "+f3(r.med_nn)+" arcsec; Gaia DR4 vari: "+str(r.get("gaia_status","NOT_CHECKED"))+"; SIMBAD: "+str(r.get("simbad_status","NOT_CHECKED"))+_ss+"; no Skydex hit within 5 arcsec. No physical class is claimed.")
else:
    unklines.append("No object meets every frozen criterion (catalogue screen, pixel PASS in both filters at both extreme epochs, no Skydex hit within 5 arcsec, no Gaia DR4 vari propagated match within 1 arcsec, no SIMBAD counterpart within 2 arcsec). The UNKNOWN-OBJECTS table is therefore empty; per-finalist verdicts are in tables.txt.")
claim=("Cross-epoch delta-colour search in Roman deep fields 1049/1062/1084. Primary colours (frozen): 1049 and 1062 f062-f158, 1084 f184-f158 on epochs containing both filters. Epoch colours are medians over kept detections (S/N>=10, point-like, psf_flags 0, edge>=20 px, no image_flags cut) with photrepeat-k-inflated errors plus a 0.025 mag per-epoch-filter systematics floor (above the zpdrift within-visit drift maximum 0.0188 mag and zpconsist colour offsets below 0.02 mag). Frozen screen: delta-colour range D>=0.35 mag and D/sigma_D>=6, epoch sigma_C<=0.12 mag, median mags 18-26.5, median nn>=1.5 arcsec, at least 2 usable epochs. Screen passers: "+str(npass)+" (per program in tables). Pixel vetting (L2 ranged reads, r=4 px apertures, both filters at both extreme epochs) of up to 24 ranked finalists: "+str(npixpass)+" PASS. Disposition of finalists against the Skydex index (5 arcsec), fresh Gaia DR4 vari_summary TAP cones with must-return controls (propagated match <1 arcsec), and SIMBAD cones with Sirius control (counterpart <2 arcsec) leaves "+str(len(unk))+" UNKNOWN object(s) listed below. No physical class is claimed for any object.")
short=("Cross-epoch colour changers in 1049/1062/1084: "+str(npass)+" screen passers, "+str(npixpass)+" pixel PASS, "+str(len(unk))+" unknown")[:120]
figs=["fig_epoch_colours.png","fig_D_vs_S.png","montage_finalists.png"]
labels={"fig_epoch_colours.png":"Epoch primary colours with errors for every screen passer (per program). The frozen screen requires a range of at least 0.35 mag at at least 6 sigma.","fig_D_vs_S.png":"Delta-colour range versus significance for a sampled eligible population (points) and screen passers (x). Red dashed lines are the frozen D=0.35 mag and S=6 gates.","montage_finalists.png":"L2 pixel stamps (25x25 px) for finalists at both extreme epochs in both primary filters, catalogue position marked. Verdict in each panel title; viewed before verdicts were finalised."}
try:
    _F=rd(RES+"/finalists.csv",pd.DataFrame())
    if len(_F):
        _n=len(_F); _fig,_axes=plt.subplots(_n,4,figsize=(10,1.9*_n),squeeze=False)
        for _ri,(_,fin) in enumerate(_F.iterrows()):
            _prog=str(fin.prog); _lab=int(fin.lab); _elo=int(fin.elo_epoch); _ehi=int(fin.ehi_epoch); _fA=str(fin.filtA); _fB=str(fin.filtB)
            _z=np.load(RES+"/stamps/stamps_"+_prog+"_"+str(_lab)+".npz")
            _vr=PV[(PV.prog.astype(str)==_prog)&(PV.lab==_lab)] if len(PV) else pd.DataFrame()
            _verdict=str(_vr.pixel_pass.iloc[0]) if len(_vr) else "?"
            for _ci,(_ep,_f) in enumerate([(_elo,_fA),(_elo,_fB),(_ehi,_fA),(_ehi,_fB)]):
                _ax=_axes[_ri][_ci]; _kk=str((_prog,_lab,_ep,_f))
                if _kk in _z:
                    _s=_z[_kk]; _v=np.nanpercentile(np.abs(_s),99)
                    _ax.imshow(_s,cmap="gray",vmin=-_v*0.2,vmax=_v,origin="lower"); _ax.plot([12],[12],"r+",ms=8)
                _ax.set_title(_prog+" lab"+str(_lab)+" e"+str(_ep)+" "+_f+" "+_verdict,fontsize=7); _ax.set_xticks([]); _ax.set_yticks([])
        _fig.tight_layout(); _fig.savefig("/tmp/montage_raw.png",dpi=100); plt.close(_fig)
        from PIL import Image as _Im
        _im=_Im.open("/tmp/montage_raw.png").convert("P",palette=_Im.ADAPTIVE,colors=128)
        _im.save(RES+"/montage_finalists.png",optimize=True)
        print("montage rebuilt bytes",os.path.getsize(RES+"/montage_finalists.png"))
except Exception as _e: print("montage rebuild failed",_e)
for fn in figs:
    src=RES+"/"+fn
    if os.path.exists(src): shutil.copy(src,SKY+"/"+ID+"/"+fn)
imgs=""
for fn in figs:
    if os.path.exists(SKY+"/"+ID+"/"+fn): imgs+="  - src: findings/assets/"+ID+"/"+fn+"\n    label: "+q(labels[fn])+"\n"
rows_yaml=""
rows_yaml+="- label: Sources with at least 2 usable epochs\n  value: "+q(str(funnel))+"\n  dim: \"Usable epoch = at least 2 kept detections in each primary filter\" \n"
rows_yaml+="- label: Frozen screen passers (D>=0.35 mag, S>=6)\n  value: "+q(str(npass))+"\n  dim: "+q("Per program 1049: "+str(int((P.prog.astype(str)==chr(49)+chr(48)+chr(52)+chr(57)).sum()) if len(P) else 0)+", 1062: "+str(int((P.prog.astype(str)==chr(49)+chr(48)+chr(54)+chr(50)).sum()) if len(P) else 0)+", 1084: "+str(int((P.prog.astype(str)==chr(49)+chr(48)+chr(56)+chr(52)).sum()) if len(P) else 0)+"; controls and injections in Measured")+"\n"
rows_yaml+="- label: Pixel PASS (both filters, both extreme epochs)\n  value: "+q(str(npixpass))+"\n  dim: "+q("Of "+str(len(PV))+" finalists vetted (cap 24); montage viewed")+"\n"
rows_yaml+="- label: UNKNOWN objects\n  value: "+q(str(len(unk)))+"\n  dim: \"Pixel PASS with no Skydex <5 arcsec hit, no Gaia DR4 vari propagated match <1 arcsec, no SIMBAD counterpart <2 arcsec; no class claimed\"\n"
entry="""---
id: """+ID+"""
name: "Roman deep-field sources with cross-epoch colour changes (1049/1062/1084)"
short_description: """+q(short)+"""
claim: """+q(claim)+"""
claim_type: """+q(claim_type)+"""
status: candidate
kind: cross-epoch-colour-change-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
"""+imgs+"""  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-deep-field-colour-change-search/fig_D_vs_S.png
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
"""+rows_yaml+"""credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). On-disk Level-4 detection tables (pm COSMOS roman_det, ucd EDFS/PFAC det) reused read-only; L2 pixel checks by ranged reads from the public bucket."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order (audit, catalogue screen, controls/injections, pixel vetting, Gaia DR4/SIMBAD/Skydex disposition, figures and this entry)."
  data_inputs: "Read-only on-disk Level-4 tables work/pm/cosmos, work/ucd/edfs1062, work/ucd/p1084_p00 with exposures.csv; public bucket L2 calibrations by ranged reads for finalists; ESA Gaia DR4 TAP and Harvard SIMBAD TAP cones for finalists; Skydex index in this repository"
---

## Evidence

Novelty was checked first (2026-12-13): no prior muse_deepcolvar existed and no Skydex entry selects deep-field sources by cross-epoch delta-colour. Boundaries, stated because they set the floors: muse_zpdrift measured within-visit ensemble zeropoint drift slopes (maximum measurable amplitude 0.0188 mag in 1084, none above 0.02 mag); muse_photrepeat measured repeat-pair scatter inflation k versus reported errors by magnitude; muse_zpconsist measured per-detector median colour offsets below 0.02 mag. The achromatic variability searches muse_activeast (mover growth), muse_ucdvar (UCD candidates) and muse_wdvar (WD candidates) select on brightness, not colour, and are invisible to a pure colour change by construction. Rules were frozen 2026-12-13 21:42 UTC in the dated RULES.md in the attached code bundle before any delta-colour statistic was computed (audit of schemas, counts and epoch/filter availability only; amendment A1 added a wrong-star control before selection). Primary colours: 1049 f062-f158 (epochs 0-2), 1062 f062-f158 (epochs 0-1), 1084 f184-f158 (epochs 0,3,4,6,7,9; f158 is absent in epoch 1). Error model (frozen): epoch-filter median magnitude error = 1.2533*median(k(mag)*mag_err)/sqrt(n) in quadrature with 0.025 mag, with k from photrepeat (17-18: 8.18, 18-20: 3.33, 20-22: 1.61, 22-24: 1.29, 24-26: 1.09, above floored at 1.0; 1049 transfer of the 1062/1084 maxima stated). The 0.35 mag screen is about 18 times the zpdrift floor.

## Measured

Funnel (frozen cuts, in order): sources with at least 2 usable epochs and eligible sources satisfying the source-level cuts are in tables.txt. Screen passers: """+str(npass)+""" total. Controls (frozen, seeded): magnitude-bin vector permutation, wrong-star filter pairing (5 realisations each), and catalogue-level injections of a one-epoch colour jump (0.30/0.50/0.80 mag, 667 trials per amplitude per program) were computed; numbers are in tables.txt and in the controls summary bundled there. Control pass counts are the false-alarm context for the real count, and they are not below it: vecperm realisations give 0 (1049, real 0), 4-6 (1062, real 3) and 4-6 (1084, real 5) passers; wrong-star gives 0, 6-8 and 19-26 respectively. There is therefore no population excess of colour changers over controls; the two UNKNOWN objects below are individual pixel-passing outliers in a control-consistent tail, stated plainly. Injected one-epoch jumps of 0.30/0.50/0.80 mag are recovered at 1049: 0.027/0.607/0.925, 1062: 0.637/0.796/0.978, 1084: 0.193/0.646/0.913 (667 trials each), which is the sensitivity statement, not a detection claim.

Pixel vetting (capped at 24 ranked finalists): representative highest-S/N detection per (extreme epoch, filter), L2 ranged-read r=4 px aperture photometry, centroid, per-exposure neighbour guard (no other detection within 1.5 arcsec), and a same-programme latent-predecessor estimate (back-1/back-2 same-detector exposures). PASS requires the pixel colour change to have the catalogue sign, at least half the catalogue amplitude and at least 0.15 mag, with centroid offsets below 0.33 arcsec. Montages were viewed; morphology anomalies override automated PASS. Split-half catalogue replication (ie parity) is reported per finalist in tables.txt. Deblend artefacts are the expected main false-positive class and are the target of the neighbour guard and the pixel amplitude test.

Disposition (2026-12-13): Skydex index cones at 5 arcsec (existing index, not rebuilt by this agent); fresh Gaia DR4 vari_summary TAP cones at 5 arcsec with Sirius gaia_source and M13 vari_summary must-return controls, propagated with DR4 proper motions to each field Roman median epoch (match <1 arcsec = DR4-variable disposition), cross-checked against the cached muse_gaia4var DR4 boxes read-only; SIMBAD Harvard TAP 60-arcsec cones with a Sirius must-return control (counterpart <2 arcsec). Control failures, if any, are recorded in the disposition log in tables.txt as NOT CHECKED with the reason.

## UNKNOWN-OBJECTS

"""+("\n".join(unklines))+"""

## Inferred

What is established is measured only: the catalogue epoch colours, their ranges and significances under the frozen error model, the pixel aperture colours at the extreme epochs, and the catalogue dispositions above. A colour change of this size with a steady pixel position is not an achromatic brightness event and is not explained by the within-visit drift or repeat-scatter floors measured in muse_zpdrift and muse_photrepeat, which is why the gates were set far above those floors. What is NOT established: any physical class, period, or mechanism for any object; whether the change is a step, a trend, or a single-epoch excursion (the epoch sampling is 2 epochs in 1062 and 3-6 primary epochs elsewhere); and behaviour in filters outside the primary pair (not computed here).

## Confidence

Moderate for the catalogue measurements (frozen gates, controls and injections bundled; errors use the measured photrepeat inflation rather than nominal catalogue errors). The pixel verdicts rest on single representative exposures per (epoch, filter), so a representative-exposure artefact that also lifted the epoch median in the same direction cannot be excluded from pixels alone; the epoch medians over at least 2 detections per epoch-filter and the split-half diagnostic are the guards, and both are reported per finalist. Gaia DR4 and SIMBAD dispositions are only as complete as their cones and controls on the query date.

## Left out

- Latent-predecessor test: same-programme predecessors only (cross-programme predecessors on the same detector not checked), stated in the frozen rules; FAIL threshold 20 per cent of the aperture deviation.
- Gaia DR4 disposition covers vari_summary rows in 5-arcsec cones propagated to the Roman epoch; DR4 sources without a vari_summary row, and variables below Gaia sensitivity at these magnitudes, are not excluded by a NO_MATCH.
- SIMBAD disposition is a 60-arcsec TOP-50 cone; crowded-field truncation is recorded where the cap is hit, and wide hits are field neighbours, not counterparts.
- Secondary colours (other f158-relative colours in 1062/1084) were not computed; no claim rests on them.
- No spectrum, period, or physical classification is attempted for any object. Nothing was submitted to any external service beyond read-only catalogue cones.

## Open questions

- Do the UNKNOWN objects persist in a third epoch or in secondary colours with the same sign, which would separate a sustained colour state change from a single-epoch excursion?
- Forced pixel photometry at all epochs (rather than representative exposures) would test whether the epoch medians and the pixels agree exposure by exposure.

## Reproduce

The attached code bundle contains the frozen dated rules, audit, catalogue screen, controls/injections, pixel vetting (with the ranged-read L2 reader copied read-only from muse_wdvar), disposition cones, figure/entry generator, run_all.sh and the staging script. Every number in this entry is in the attached tables bundle.
"""
open(SKY+"/"+ID+"/"+ID+".md","w").write(entry)
# tables.txt bundle
parts=[]
parts.append("=== funnel ===\n"+str(funnel))
parts.append("=== controls/injections (02_summary.txt) ===\n"+ctrl)
for name,df in [("screen_passers.csv",P),("finalists.csv",rd(RES+"/finalists.csv",pd.DataFrame())),("pixel_vet.csv",PV),("disposition.csv",DI),("unknown_objects.csv",unk),("merged_vet.csv",rd(RES+"/merged_vet.csv",pd.DataFrame()))]:
    parts.append("=== "+name+" ===\n"+(df.to_csv(index=False) if df is not None and len(df) else "(empty)"))
for fn in ["04_log.txt","03_log.txt"]:
    p=RES+"/"+fn
    if os.path.exists(p): parts.append("=== "+fn+" ===\n"+open(p).read()[:20000])
# epoch colours for finalists
try:
    el=[]
    for prog in ["1049","1062","1084"]:
        E=pd.read_parquet(RES+"/epoch_colour_"+prog+".parquet")
        if len(P): E=E[E.lab.isin(P[P.prog.astype(str)==prog].lab.unique())]
        el.append(E)
    parts.append("=== epoch_colour_finalists ===\n"+pd.concat(el).to_csv(index=False))
except Exception as e: parts.append("epoch_colour_finalists unavailable "+repr(e))
open(SKY+"/"+ID+"/tables.txt","w").write("\n".join(parts)+"\n")
print("entry written unknowns="+str(len(unk)))
