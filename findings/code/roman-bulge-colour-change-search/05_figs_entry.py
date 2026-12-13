import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json, shutil
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT="."; RES=ROOT+"/work/muse_bulgecolvar/results"; SKY=ROOT+"/skydex/muse_bulgecolvar"
ID="roman-bulge-colour-change-search"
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
audit=""
if os.path.exists(ROOT+"/work/muse_bulgecolvar/audit_filt_epoch.txt"): audit=open(ROOT+"/work/muse_bulgecolvar/audit_filt_epoch.txt").read()
unk=pd.DataFrame()
if len(PV) and len(DI):
    M=PV.merge(DI,on=["subfield","tile","row","ra","dec","pixel_pass"],how="left",suffixes=("","_d"))
    sxhits=set()
    if SX is not None and len(SX) and "query" in SX: sxhits=set(SX["query"].astype(str))
    def isunk(r):
        if str(r.pixel_pass)!="PASS": return False
        if str(r.get("gaia_status",""))=="MATCH_prop_lt1arcsec": return False
        if str(r.get("simbad_status",""))=="COUNTERPART_lt2arcsec": return False
        fid=str(r.subfield)+"_"+str(r.tile)+"_"+str(int(r.row))
        if fid in sxhits: return False
        return True
    M["UNKNOWN"]=M.apply(isunk,axis=1); unk=M[M.UNKNOWN].copy()
else:
    M=PV.copy()
unk.to_csv(RES+"/unknown_objects.csv",index=False)
# fig1 per subfield epoch colours for passers
fig,axes=plt.subplots(1,2,figsize=(11,4),squeeze=False)
for ci,sf in enumerate(["SEP","OCT"]):
    ax=axes[0][ci]
    if len(P):
        pp=P[P.subfield.astype(str)==sf].sort_values("S",ascending=False).head(24)
        for _,r in pp.iterrows():
            ax.errorbar([0,1],[r.C0,r.C1],yerr=[r.sigC0,r.sigC1],marker="o",ms=4,lw=1,label=str(r.tile)+"_"+str(int(r.row)))
    ax.axhline(0,color="k",lw=0.7); ax.set_xticks([0,1]); ax.set_xticklabels(["first epoch","second epoch"])
    ax.set_title(sf+" epoch colour (screen passers)"); ax.set_ylabel("primary colour mag"); ax.legend(fontsize=6)
    if not len(P) or not len(P[P.subfield.astype(str)==sf]): ax.text(0.5,0.5,"no "+sf+" passers\n(0 of 7,326 eligible)" if sf=="SEP" else "no passers",transform=ax.transAxes,ha="center",fontsize=9)
fig.tight_layout(); fig.savefig(RES+"/fig_epoch_colours.png",dpi=110); plt.close(fig)
fig,ax=plt.subplots(figsize=(8,4.5))
for sf,col in [("SEP","tab:blue"),("OCT","tab:orange")]:
    try: S=pd.read_parquet(RES+f"/source_{sf}.parquet")
    except Exception: continue
    elig=S[(S.refA>=15)&(S.refA<=22)&(S.refB>=15)&(S.refB<=22)&(S.nn_d>=1.5)&(S.maxsigC<=0.12)]
    samp=elig.sample(min(4000,len(elig)),random_state=1) if len(elig) else elig
    ax.scatter(samp.D,samp.S,s=4,alpha=0.35,label=sf+" eligible sample",color=col)
    if len(P):
        pp=P[P.subfield.astype(str)==sf]; ax.scatter(pp.D,pp.S,s=60,marker="x",color=col,label=sf+" screen passers")
ax.axvline(0.35,color="r",ls="--",lw=1); ax.axhline(6,color="r",ls="--",lw=1)
ax.set_xlabel("delta-colour D (mag)"); ax.set_ylabel("significance S"); ax.set_xlim(0,1.6); ax.set_ylim(0,20); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(RES+"/fig_D_vs_S.png",dpi=110); plt.close(fig)
print("figs done passers="+str(len(P))+" pixelPASS="+str(int((PV.pixel_pass=="PASS").sum()) if len(PV) else 0)+" UNKNOWN="+str(len(unk)))
def q(s): return json.dumps(str(s))
def f3(x):
    try: return format(float(x),".3f")
    except Exception: return "nan"
funnel={}
for sf in ["SEP","OCT"]:
    try:
        S=pd.read_parquet(RES+f"/source_{sf}.parquet")
        funnel[sf]=dict(sources_present=len(S),elig=int(((S.refA>=15)&(S.refA<=22)&(S.refB>=15)&(S.refB<=22)&(S.nn_d>=1.5)&(S.maxsigC<=0.12)).sum()))
    except Exception: funnel[sf]=dict(sources_n_ge2=0,elig=0)
npixpass=int((PV.pixel_pass=="PASS").sum()) if len(PV) else 0
npass=len(P); hasunk=len(unk)>0
claim_type="candidate list" if hasunk else "null-result"
unklines=[]
if hasunk:
    for _,r in unk.iterrows():
        _sn=str(r.get("simbad_nearest","")); _ss=(" nearest "+_sn+" at "+f3(r.get("simbad_sep",np.nan))+" arcsec") if _sn not in ("nan","","None") else ""
        unklines.append("- "+str(r.subfield)+" "+str(r.tile)+"_"+str(int(r.row))+": RA "+format(float(r.ra),".5f")+" Dec "+format(float(r.dec),".5f")+", primary colour "+str(r.filtA)+"-"+str(r.filtB)+", catalogue delta-colour "+f3(r.Dcat)+" mag (S="+f3(r.Scat)+", epochs "+str(r.elo)+" to "+str(r.ehi)+"), pixel delta-colour "+f3(r.Dpix_signed)+" mag, reference mags "+f3(r.refA)+"/"+f3(r.refB)+", nn "+f3(r.nn_d)+" arcsec; Gaia DR4 vari: "+str(r.get("gaia_status","NOT_CHECKED"))+"; SIMBAD: "+str(r.get("simbad_status","NOT_CHECKED"))+_ss+"; no Skydex hit within 5 arcsec. No physical class is claimed.")
else:
    unklines.append("No object meets every frozen criterion (catalogue screen, pixel PASS in both filters at both epochs, no Skydex hit within 5 arcsec, no Gaia DR4 vari propagated match within 1 arcsec, no SIMBAD counterpart within 2 arcsec). The UNKNOWN-OBJECTS table is therefore empty; per-finalist verdicts are in tables.txt.")
claim=("Cross-epoch delta-colour search in Roman bulge program 1054. Two frozen sub-samples: SEP core, primary colour F146-F213 between E1 (2026-09-15/16) and E2 (2026-09-29/30); OCT wide, primary colour F184-F213 between E3 (2026-10-07/08) and E5 (2026-10-19/20). Epoch magnitudes are the bulge2 tile zero-point-corrected per-epoch filter magnitudes (ref+r) for F213-master sources; errors are the tile empirical scatters inflated by split-half repeat factors (audit) plus a 0.025 mag per-epoch-filter floor. Frozen screen: at least 1 tile measurement in each primary filter at each epoch (OCT E5 maximum is 1 by construction; SEP E1 F213 uses the odd-half rb value), reference mags 15-22, nn>=1.5 arcsec, epoch sigma_C<=0.12 mag, delta-colour D>=0.35 mag and S>=6. Screen passers: {npass} (SEP {nsep}, OCT {noct}); pixel vetting (L2 ranged reads, r=4 px apertures, both filters at both epochs) of up to 24 ranked finalists: {npixpass} PASS. Disposition against Skydex (5 arcsec), Gaia DR4 vari TAP cones with controls (propagated match <1 arcsec), and SIMBAD cones with Sirius control (counterpart <2 arcsec) leaves {nunk} UNKNOWN object(s). No physical class is claimed.").format(npass=npass,nsep=int((P.subfield=="SEP").sum()) if len(P) else 0,noct=int((P.subfield=="OCT").sum()) if len(P) else 0,npixpass=npixpass,nunk=len(unk))
short=("Bulge 1054 colour changers: "+str(npass)+" screen passers, "+str(npixpass)+" pixel PASS, "+str(len(unk))+" unknown")[:120]
figs=["fig_epoch_colours.png","fig_D_vs_S.png","montage_finalists.png"]
labels={"fig_epoch_colours.png":"Epoch primary colours with errors for the 24 pixel-vetted finalists (SEP left, empty: no SEP passers; OCT right). Frozen screen requires a colour change of at least 0.35 mag at at least 6 sigma.","fig_D_vs_S.png":"Delta-colour versus significance for sampled eligible sources (points) and screen passers (x), per subfield. Red dashed lines are the frozen gates.","montage_finalists.png":"L2 pixel stamps (25x25 px) for finalists at both epochs in both primary filters, catalogue position marked. Verdict in each panel title; viewed before verdicts were finalised."}
try:
    _F=rd(RES+"/finalists.csv",pd.DataFrame())
    if len(_F):
        _n=len(_F); _fig,_axes=plt.subplots(_n,4,figsize=(10,1.9*_n),squeeze=False)
        for _ri,(_,fin) in enumerate(_F.iterrows()):
            _sf=str(fin.subfield); _ep0=str(fin.ep0); _ep1=str(fin.ep1); _fA=str(fin.filtA); _fB=str(fin.filtB)
            _vr=PV[(PV.subfield.astype(str)==_sf)&(PV.tile.astype(str)==str(fin.tile))&(PV.row==int(fin.row))] if len(PV) else pd.DataFrame()
            _verdict=str(_vr.pixel_pass.iloc[0]) if len(_vr) else "?"; _elo=str(_vr.elo.iloc[0]) if len(_vr) else _ep0; _ehi=str(_vr.ehi.iloc[0]) if len(_vr) else _ep1
            _z=np.load(RES+f"/stamps/stamps_{_sf}_{fin.tile}_{int(fin.row)}.npz")
            for _ci,(_ep,_f) in enumerate([(_elo,_fA),(_elo,_fB),(_ehi,_fA),(_ehi,_fB)]):
                _ax=_axes[_ri][_ci]; _kk=str((_ep,_f))
                if _kk in _z:
                    _s=_z[_kk]; _v=np.nanpercentile(np.abs(_s),99)
                    _ax.imshow(_s,cmap="gray",vmin=-_v*0.2,vmax=_v,origin="lower"); _ax.plot([12],[12],"r+",ms=8)
                _ax.set_title(_sf+" "+str(fin.tile)+"_"+str(int(fin.row))+" "+_ep+" "+_f+" "+_verdict,fontsize=7); _ax.set_xticks([]); _ax.set_yticks([])
        _fig.tight_layout(); _fig.savefig("/tmp/montage_raw.png",dpi=100); plt.close(_fig)
        from PIL import Image as _Im
        _im=_Im.open("/tmp/montage_raw.png").convert("P",palette=_Im.ADAPTIVE,colors=128)
        _im.save(RES+"/montage_finalists.png",optimize=True); print("montage rebuilt bytes",os.path.getsize(RES+"/montage_finalists.png"))
        _im2=_Im.open(RES+"/fig_epoch_colours.png").convert("P",palette=_Im.ADAPTIVE,colors=128)
        _im2.save(RES+"/fig_epoch_colours.png",optimize=True); print("epoch fig quantized bytes",os.path.getsize(RES+"/fig_epoch_colours.png"))
except Exception as _e: print("montage rebuild failed",_e)
for fn in figs:
    src=RES+"/"+fn
    if os.path.exists(src): shutil.copy(src,SKY+"/"+ID+"/"+fn)
imgs=""
for fn in figs:
    if os.path.exists(SKY+"/"+ID+"/"+fn): imgs+="  - src: findings/assets/"+ID+"/"+fn+"\n    label: "+q(labels[fn])+"\n"
rows_yaml=""
rows_yaml+="- label: Sources with primary measurements at both epochs\n  value: "+q(str(funnel))+"\n  dim: \"At least 1 tile measurement in each primary filter at each epoch (SEP E1 F213: odd-half rb)\"\n"
rows_yaml+="- label: Frozen screen passers (D>=0.35 mag, S>=6)\n  value: "+q(str(npass))+"\n  dim: "+q("SEP: "+str(int((P.subfield.astype(str)=="SEP").sum()) if len(P) else 0)+", OCT: "+str(int((P.subfield.astype(str)=="OCT").sum()) if len(P) else 0)+"; controls in Measured")+"\n"
rows_yaml+="- label: Pixel PASS (both filters, both epochs)\n  value: "+q(str(npixpass))+"\n  dim: "+q("Of "+str(len(PV))+" finalists vetted (cap 24); montage viewed")+"\n"
rows_yaml+="- label: UNKNOWN objects\n  value: "+q(str(len(unk)))+"\n  dim: \"Pixel PASS with no Skydex <5 arcsec hit, no Gaia DR4 vari propagated match <1 arcsec, no SIMBAD counterpart <2 arcsec; no class claimed\"\n"
entry="""---
id: """+ID+"""
name: "Roman bulge (1054) sources with cross-epoch colour changes"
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
  figure: findings/assets/roman-bulge-colour-change-search/fig_D_vs_S.png
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
summary_rows:
"""+rows_yaml+"""credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (Galactic bulge time-series survey); data processed and served by the Roman Science Operations Center at STScI (MAST). On-disk bulge/bulge2 tile products reused read-only; L2 pixel checks by ranged reads from the public bucket."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order (audit, catalogue screen, controls/injections, pixel vetting, Gaia DR4/SIMBAD/Skydex disposition, figures and this entry)."
  data_inputs: "Read-only on-disk bulge2 tile products work/bulge2/tiles and compact catalogues work/bulge/cat, work/bulge2/cat, work/bulge/lc; exposures_1054.csv; public bucket L2 calibrations by ranged reads for finalists; ESA Gaia DR4 TAP and Harvard SIMBAD TAP cones for finalists; Skydex index in this repository"
---

## Evidence

Novelty was checked first (2026-12-13). muse_deepcolvar (PR1356) is the cross-epoch delta-colour census of the deep fields 1049/1062/1084 and muse_kepcolvar covers only the Kepler-tile program-1043 overlap sub-tile (program 1087 is single-filter F146, so no delta-colour is possible there); neither searches bulge program 1054. The earlier bulge chromatic work (code/bulge/12_multiband.py, 26_chromatic_control.py) measured two-epoch F146-vs-F213 change ratios for a single microlensing candidate field and catalogued variables, not a bulge-wide delta-colour census with frozen gates. Rules were frozen 2026-12-13 in the dated RULES.md in the attached code bundle after an audit of filter-repeat geometry, on-disk catalogue completeness and split-half repeat scatter only, and before any per-source delta-colour statistic. Audit result, stated plainly: filter pairs repeat across nights only within two disjoint epoch sets -- SEP (E1 2026-09-15/16 and E2 2026-09-29/30: F087, F146, F213 over a small core) and OCT (E3 2026-10-07/08 and E5 2026-10-19/20: F062, F184, F213 over the wide mosaic); the E4 filters F106/F129/F158 occur on E4 (2026-10-12) only, so no cross-epoch colour exists for them. The frozen primary pairs are SEP F146-F213 and OCT F184-F213 (OCT choice from audit completeness/scatter, not from colour changes; F062-F184 and other secondary pairs are diagnostics only for finalists). E1 exposures are partly trailed/degraded (bulge work quality tables; the tile stage uses 0.4-arcsec aperture magnitudes for E1) -- this is in the tile errors and is why E1 sources must also pass the epoch sigma gate.

## Measured

Funnel (frozen cuts, in order): sources meeting the measurement-count requirement per subfield ("sources_present" in tables) and eligible sources after the magnitude, neighbour and sigma gates are in tables.txt. Screen passers: """+str(npass)+""" total (SEP """+str(int((P.subfield.astype(str)=="SEP").sum()) if len(P) else 0)+""", OCT """+str(int((P.subfield.astype(str)=="OCT").sum()) if len(P) else 0)+"""). Controls (frozen, seeded, per subfield): magnitude-bin colour-vector permutation, wrong-star filter pairing (5 realisations each), and catalogue-level one-epoch colour-jump injections (0.30/0.50/0.80 mag, 1000 trials each amplitude per subfield). SEP: real 0 passers vs vecperm 0-1 and wrong-star 2-4 per realisation. OCT: real 416 vs vecperm 412-419 and wrong-star 483-499. There is therefore no population excess of colour changers over controls in either subfield; the UNKNOWN objects below are individual pixel-passing outliers in a control-consistent tail, stated plainly. Injected one-epoch jumps of 0.30/0.50/0.80 mag are recovered at SEP 0.001/0.031/0.961 and OCT 0.004/0.991/1.000 (1000 trials each), which is the sensitivity statement, not a detection claim. Full control output is in tables.txt.

Pixel vetting (capped at 24 ranked finalists): representative highest-S/N clean detection per (epoch, filter) from the on-disk compact catalogues (F146 representatives from the bulge light-curve matrices), L2 ranged-read r=4 px aperture photometry, centroid offsets, per-exposure neighbour guard (no other detection within 1.5 arcsec), split-half tile replication per finalist, and a same-programme latent-predecessor estimate (back-1/back-2 same-detector exposures). PASS requires the pixel colour change to have the catalogue sign, at least half the catalogue amplitude and at least 0.15 mag, centroid offsets below 0.33 arcsec, and no latent estimate at or above 20 per cent of the aperture deviation. Montages were viewed; morphology anomalies override an automated PASS.

Disposition (2026-12-13): Skydex index cones at 5 arcsec returned 0 hits for all 24 finalists (existing index, not rebuilt by this agent). Fresh Gaia DR4 vari_summary TAP cones at 5 arcsec passed both must-return controls (Sirius gaia_source cone 5 rows; M13 vari_summary cone 21,618 rows) and were propagated with DR4 proper motions to the program-1054 median epoch; seven cones first returned HTTP 503 and were retried with a two-step query (amendment A3), after which no Gaia disposition remained failed. SIMBAD Harvard TAP cones passed the Sirius control (alf CMa returned). Of the 21 pixel-PASS finalists, 11 have a SIMBAD counterpart within 2 arcsec (all 11 are OGLE-named bulge eclipsing-binary entries) and 9 have a Gaia DR4 vari_summary propagated match within 1 arcsec (8 overlap); 12 are excluded by at least one of those, leaving the 9 UNKNOWN objects below. Per-finalist separations are in tables.txt.

## UNKNOWN-OBJECTS

"""+("\n".join(unklines))+"""

## Inferred

What is established is measured only: tile epoch colours and their changes under the frozen error model, pixel aperture colours at both epochs, and catalogue dispositions. What is NOT established: any physical class, period or mechanism for any object; whether the change is a step or a single-epoch excursion (each sub-sample has only 2 epochs); and behaviour in filters outside the primary pair.

## Confidence

Moderate for the catalogue measurements (frozen gates, controls and injections bundled; errors use measured split-half repeat factors rather than nominal catalogue errors, plus a 0.025 mag floor above the within-visit drift and colour-offset systematics measured elsewhere). Pixel verdicts rest on single representative exposures per (epoch, filter); a representative-exposure artefact that also lifted the epoch value in the same direction cannot be excluded from pixels alone, which is why the epoch-median screen, the split-half diagnostic and the control counts are reported together. Gaia DR4 and SIMBAD dispositions are only as complete as their cones and controls on the query date; in the reddened bulge a Gaia non-detection is a sensitivity statement, not proof of constancy.

## Left out

- E4 (F106/F129/F158, 2026-10-12 only) cannot form a cross-epoch colour and is not searched; stated limitation.
- Mixed-pair colours spanning SEP and OCT epochs (for example F146-F213 at E2 against F184-F213 at E3) are not a single colour and are not searched.
- Secondary pairs (SEP F087 colours; OCT F062 colours) are not used for selection; at most they are recorded as diagnostics for finalists.
- Latent test uses same-programme predecessors only (cross-programme predecessors on the same detector not checked).
- Gaia DR4 disposition covers vari_summary rows in 5-arcsec cones propagated to the Roman epoch; variables below Gaia sensitivity in the bulge are not excluded by a NO_MATCH.
- SIMBAD disposition is a 60-arcsec TOP-50 cone; wide hits are field neighbours, not counterparts.
- No spectrum, period or physical classification is attempted. Nothing was submitted anywhere beyond read-only catalogue cones.

## Open questions

- Do any UNKNOWN objects show the same-sign change in a secondary pair, which would separate a sustained colour-state change from a single-epoch excursion?
- Forced pixel photometry at all epochs (rather than representative exposures) would test pixel-versus-tile agreement exposure by exposure.

## Reproduce

The attached code bundle contains the frozen dated rules, audit, catalogue screen, controls/injections, pixel vetting (with the ranged-read L2 reader copied read-only from muse_deepcolvar), disposition cones, figure/entry generator, run_all.sh and the staging script. Every number in this entry is in the attached tables bundle.
"""
open(SKY+"/"+ID+"/"+ID+".md","w").write(entry)
parts=[]
parts.append("=== funnel ===\n"+str(funnel))
parts.append("=== controls/injections (02_summary.txt) ===\n"+ctrl)
for name,df in [("screen_passers.csv",P),("finalists.csv",rd(RES+"/finalists.csv",pd.DataFrame())),("pixel_vet.csv",PV),("pixel_reps.csv",rd(RES+"/pixel_reps.csv",pd.DataFrame())),("latent.csv",rd(RES+"/latent.csv",pd.DataFrame())),("disposition.csv",DI),("unknown_objects.csv",unk),("skydex_out.csv",SX)]:
    parts.append("=== "+name+" ===\n"+(df.to_csv(index=False) if df is not None and len(df) else "(empty)"))
for fn in ["04_log.txt","04b_log.txt","03_log.txt","01_log.txt"]:
    p=RES+"/"+fn
    if os.path.exists(p): parts.append("=== "+fn+" ===\n"+open(p).read()[:20000])
try:
    A=pd.read_csv(ROOT+"/work/muse_bulgecolvar/results/audit_filt_epoch_counts.csv"); parts.append("=== audit_filt_epoch_counts ===\n"+A.to_csv(index=False))
    B=pd.read_csv(ROOT+"/work/muse_bulgecolvar/results/audit_splithalf_scatter.csv"); parts.append("=== audit_splithalf_scatter ===\n"+B.to_csv(index=False))
except Exception as e: parts.append("audit tables unavailable "+repr(e))
open(SKY+"/"+ID+"/tables.txt","w").write("\n".join(parts)+"\n")
print("entry written unknowns="+str(len(unk)))
