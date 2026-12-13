import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, re
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="."; W=ROOT+"/work/muse_kepcolvar"; RES=W+"/results"; SD=ROOT+"/skydex/muse_kepcolvar"
Q=chr(39)
def q(s): return Q+str(s).replace(Q,Q+Q)+Q
def rd(p):
    try: return open(p).read()
    except Exception: return ""
M=pd.read_parquet(RES+"/source_summary.parquet")
P=pd.read_csv(RES+"/screen_passers.csv") if os.path.exists(RES+"/screen_passers.csv") else pd.DataFrame()
V=pd.read_csv(RES+"/pixel_vet.csv") if os.path.exists(RES+"/pixel_vet.csv") else pd.DataFrame()
D=pd.read_csv(RES+"/disposition.csv") if os.path.exists(RES+"/disposition.csv") else pd.DataFrame()
INJ=pd.read_csv(RES+"/injections.csv") if os.path.exists(RES+"/injections.csv") else pd.DataFrame()
SPL=pd.read_csv(RES+"/split_half.csv") if os.path.exists(RES+"/split_half.csv") else pd.DataFrame()
log02=rd(RES+"/02_log.txt")
_elig=M[(M.nuse>=2)&(M.med_magA>=18)&(M.med_magA<=26.5)&(M.med_magB>=18)&(M.med_magB<=26.5)]
def _medmad(v):
    v=np.asarray(v,dtype=float); v=v[np.isfinite(v)]
    return float(np.median(v)),float(1.4826*np.median(np.abs(v-np.median(v))))
_m10,_s10=_medmad(_elig.C1.values-_elig.C0.values); _m20,_s20=_medmad(_elig.C2.values-_elig.C0.values)
ens_txt=("eligible "+str(len(_elig))+" sources; C1-C0 median "+format(_m10,".3f")+" mag MAD-scatter "+format(_s10,".3f")
    +"; C2-C0 median "+format(_m20,".3f")+" mag MAD-scatter "+format(_s20,".3f"))
ens_sentence=("Ensemble diagnostic computed after the frozen screen (not used to retune any gate): "+ens_txt
    +", so E0-E2 colour differences carry an ensemble offset that the scramble and wrong-star controls absorb only at population level.")
def grab(pat,default="?"):
    m=re.search(pat,log02); return m.group(1) if m else default
scr=[grab(r"scramble "+str(i)+r" passers (\d+)") for i in range(5)]
wst=[grab(r"wrongstar "+str(i)+r" passers (\d+)") for i in range(5)]
npass=len(P); nfin=len(V); npixpass=int((V.verdict=="PASS").sum()) if nfin else 0
skyhits={}
sxpath=RES+"/skydex_out.csv"
if os.path.exists(sxpath):
    SX=pd.read_csv(sxpath)
    if len(SX):
        for lab,g in SX.groupby("query"): skyhits[int(lab)]=float(g.sep_arcsec.min())
unk=[]
if nfin and len(D):
    dm={int(r.lab):r for _,r in D.iterrows()}
    for _,r in V[V.verdict=="PASS"].iterrows():
        lab=int(r.lab); d=dm.get(lab)
        gaia_known = d is not None and str(d.gaia_status).startswith("MATCH_prop_lt1")
        sim_known = d is not None and str(d.simbad_status)=="COUNTERPART_lt2arcsec"
        sky_known = lab in skyhits and skyhits[lab]<5
        if not (gaia_known or sim_known or sky_known): unk.append(lab)
hasunk=len(unk)>0
ID="roman-kepler-tile-colour-changing-sources" if hasunk else "roman-kepler-tile-colour-change-search-limits"
OUTD=SD+"/"+ID; os.makedirs(OUTD,exist_ok=True)
fig,ax=plt.subplots(figsize=(7,5))
sub=M[(M.nuse>=2)&np.isfinite(M.S)]
idx=np.random.default_rng(7).choice(len(sub),size=min(20000,len(sub)),replace=False)
ax.scatter(sub.S.values[idx],sub.D.values[idx],s=2,alpha=0.35,label="sources with >=2 usable epochs (sample)")
if npass: ax.scatter(P.S.values,P.D.values,s=55,c="red",marker="x",label="screen passers")
ax.axhline(0.35,color="k",lw=1); ax.axvline(6,color="k",lw=1)
ax.set_xlabel("significance S"); ax.set_ylabel("delta colour D (mag)")
ax.set_title("Kepler-tile overlap (1043): delta colour vs significance"); ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(OUTD+"/fig_screen.png",dpi=110); plt.close(fig)
fig,ax=plt.subplots(figsize=(7,5))
if nfin:
    PP=P.set_index("lab")
    for lab in V.lab.values:
        lab=int(lab)
        if lab in PP.index:
            r=PP.loc[lab]; v=V[V.lab==lab].verdict.values[0]
            ax.plot([0,1,2],[r["C0"],r["C1"],r["C2"]],marker="o",label=("PASS lab "+str(lab)) if v=="PASS" else ("lab "+str(lab)))
ax.set_xlabel("epoch (0=2026-09-20, 1=2026-10-23, 2=2026-11-15)"); ax.set_ylabel("F062-F158 colour (mag)")
ax.set_title("Epoch colours of screen passers / pixel finalists")
if nfin: ax.legend(fontsize=7,ncol=2)
fig.tight_layout(); fig.savefig(OUTD+"/fig_epoch_colours.png",dpi=110); plt.close(fig)
if nfin:
    from PIL import Image
    ims=[]
    passlabs=[int(x) for x in V[V.verdict=="PASS"].lab.values] if "verdict" in V else []
    for lab in passlabs:
        p=RES+"/stamps/montage_lab"+str(int(lab))+".png"
        if os.path.exists(p):
            im=Image.open(p).convert("RGB"); im.thumbnail((280,280)); ims.append(im)
    if ims:
        cols=3; rows=int(np.ceil(len(ims)/cols)); cell=280
        col=Image.new("RGB",(cols*cell,rows*cell),"white")
        for i,im in enumerate(ims): col.paste(im,((i%cols)*cell,(i//cols)*cell))
        qim=col.quantize(colors=128,method=Image.Quantize.FASTOCTREE)
        qim.save(OUTD+"/montage_finalists.png",optimize=True)
        while os.path.getsize(OUTD+"/montage_finalists.png")>140000 and col.width>400:
            col=col.resize((int(col.width*0.85),int(col.height*0.85)))
            col.quantize(colors=64,method=Image.Quantize.FASTOCTREE).save(OUTD+"/montage_finalists.png",optimize=True)
        print("montage collage PASS-only",col.size,os.path.getsize(OUTD+"/montage_finalists.png"))
for f in ["fig_screen.png","fig_epoch_colours.png","montage_finalists.png"]:
    fp=OUTD+"/"+f
    if os.path.exists(fp) and os.path.getsize(fp)>145000:
        from PIL import Image
        im=Image.open(fp); im.thumbnail((900,900)); im.save(fp,optimize=True)
lines=[]
def add(s): lines.append(str(s))
add("### repeat_k.csv (audit floors, frozen)"); add(rd(RES+"/repeat_k.csv"))
add("### screen_passers.csv"); add(P.to_csv(index=False) if npass else "(no screen passers)")
add("### pixel_vet.csv"); add(V.to_csv(index=False) if nfin else "(no finalists)")
add("### disposition.csv"); add(D.to_csv(index=False) if len(D) else "(not run)")
add("### skydex_out.csv"); add(rd(sxpath) if os.path.exists(sxpath) else "(no hits file)")
add("### injections.csv"); add(INJ.to_csv(index=False) if len(INJ) else "(not run)")
add("### split_half.csv"); add(SPL.to_csv(index=False) if len(SPL) else "(not run)")
add("### 01_log.txt"); add(rd(RES+"/01_log.txt"))
add("### 02_log.txt"); add(log02)
add("### 03_log.txt"); add(rd(RES+"/03_log.txt"))
add("### 04_log.txt"); add(rd(RES+"/04_log.txt"))
add("### ensemble epoch-colour diagnostic (post-freeze, not a gate)"); add(ens_txt)
add("### audit.txt (counts and repeat scatter only)"); add(rd(W+"/audit.txt"))
open(OUTD+"/tables.txt","w").write("\n".join(lines)+"\n")
injtxt="; ".join([str(r.delta)+" mag: "+str(int(r.rec))+"/"+str(int(r.n)) for _,r in INJ.iterrows()]) if len(INJ) else "not run"
unk_rows=[]; unktxt=""
if hasunk:
    PP=P.set_index("lab"); VV=V.set_index("lab")
    for lab in unk:
        r=PP.loc[lab]; v=VV.loc[lab]
        unk_rows.append(dict(lab=lab,ra=float(r.ra),dec=float(r.dec),D=float(r.D),S=float(r.S),elo=int(r.elo),ehi=int(r.ehi),Dpix=float(v.Dpix)))
    for u in unk_rows:
        unktxt+="lab "+str(u["lab"])+" RA "+format(u["ra"],".6f")+" Dec "+format(u["dec"],".6f")+": D="+format(u["D"],".3f")+" mag, S="+format(u["S"],".1f")+", extreme epochs "+str(u["elo"])+" to "+str(u["ehi"])+", pixel D="+format(u["Dpix"],".3f")+" mag. "
claim=("Measurement entry. " if hasunk else "Limits entry; no new colour-changing source is claimed. ")+(
 "Program 1087 (the Kepler tile proper) is F146 only in the public bucket (988 exposures; every bucket key carries f146), so no Roman two-filter colour exists there and the two-filter denominator in 1087 is zero by construction. "
 "The searchable Kepler-field sample is the overlap sub-tile in program 1043 (main pointing RA 294.32 Dec +46.39, inside the 1087 cone union): 3 epochs (2026-09-20, 2026-10-23, 2026-11-15) in F062 and F158 with 4 undithered repeats each (24 exposures, 432 on-disk L4 detector catalogues, 1,001,009 kept detections). "
 "Repeat-pair scatter measured before freezing gives error inflation k up to 9.66 at 17-18 mag and 1.08 at 24-26 mag; the frozen screen (D>=0.35 mag, S>=6, sigma_C<=0.12, mag 18-26.5, nn>=1.5 arcsec, sn>=10, no image_flags cut) yields "+str(npass)+" screen passer(s), "+str(nfin)+" pixel finalist(s), "+str(npixpass)+" pixel PASS. "
 "Controls: mag-bin scramble "+",".join(scr)+" passers; wrong-star "+",".join(wst)+" passers (5 realisations each). Catalogue injections "+injtxt+". "
 +("UNKNOWN objects (pixel PASS, no Skydex hit within 5 arcsec, no Gaia DR4 vari propagated match within 1 arcsec, no SIMBAD counterpart within 2 arcsec): "+unktxt if hasunk else "No source satisfies the frozen UNKNOWN definition. ")
 +"No physical class is claimed for any object; UNKNOWN means only that the frozen disposition checks found no counterpart.")
short=(("Kepler-tile overlap colour change: "+str(len(unk))+" unknown object(s), D and pixel checks stated") if hasunk else ("Kepler tile 1087 is F146-only; 1043-overlap colour screen: "+str(npass)+" passers, controls stated"))
if len(short)>120: short=short[:120]
figs=["fig_screen.png","fig_epoch_colours.png"]+(["montage_finalists.png"] if nfin and os.path.exists(OUTD+"/montage_finalists.png") else [])
labels={"fig_screen.png":"Delta-colour range versus significance for sources with at least 2 usable epochs (sampled points) and frozen-screen passers (x). Lines are the frozen D=0.35 mag and S=6 gates.",
"fig_epoch_colours.png":"Epoch F062-F158 colours for the 24 pixel finalists; PASS labels use the final verdicts after the visual override recorded in the rules.",
"montage_finalists.png":"L2 pixel stamps (25x25 px) for the 10 pixel-PASS finalists at both extreme epochs in both primary filters. All 24 finalist montages were viewed before verdicts were finalised."}
images_yaml="images:\n  cutout: null\n  cutout_label: null\n  cutouts:\n"
for f in figs:
    images_yaml+="  - src: findings/assets/"+ID+"/"+f+"\n    label: "+q(labels.get(f,f))+"\n"
images_yaml+="  crosshair: false\n  fov_arcsec: null\n  survey: auto\n  blink_surveys: []\n  scale_label: null\n  figure: findings/assets/"+ID+"/fig_screen.png\n  figure_caption: "+q("Delta-colour screen plane for the 1043 overlap sub-tile in the 1087 Kepler footprint.")+"\n"
repro_files=[("tables.txt","Concatenated result tables and logs"),("run_all.sh","Gated sequential chain, 1 worker, load<40 start gate"),("RULES.md","Frozen rules with dated freeze and amendments")]
for fn in ["00_audit.py","01_build_screen.py","02_controls_inject.py","03_pixel.py","03b_visual_override.py","04_disposition.py","05_figs_entry.py","calio.py"]:
    repro_files.append((fn,fn))
repro="reproduce:\n  command: sh findings/code/"+ID+"/run_all.sh\n  files:\n"
for fn,lab in repro_files:
    repro+="  - path: findings/code/"+ID+"/"+fn+"\n    label: "+q(lab)+"\n"
unk_section=("UNKNOWN objects: "+unktxt+"Measured quantities only; no physical class is claimed for any of them." if hasunk else "No object meets the UNKNOWN definition (0 objects).")
entry="""---
id: """+ID+"""
name: """+q("Colour-changing sources in the Roman Kepler tile overlap test (program 1043 in the 1087 footprint)")+"""
short_description: """+q(short)+"""
claim: """+q(claim)+"""
claim_type: """+q("candidate list" if hasunk else "null-result")+"""
status: candidate
kind: cross-epoch-colour-change-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: figure
"""+images_yaml+"""coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1087 Kepler tile (F146 only; audit denominator)
- Roman program 1043 main pointing overlap sub-tile (F062/F158, 3 epochs)
- Gaia DR4 vari_summary cones via ESA TAP (finalists only)
- SIMBAD cones via Harvard TAP (finalists only)
summary_rows:
- label: 'Frozen screen passers'
  value: '"""+str(npass)+"""'
  dim: 'D>=0.35, S>=6, sigma_C<=0.12, mag window, nn>=1.5'
- label: 'Pixel PASS'
  value: '"""+str(npixpass)+"""'
  dim: 'of """+str(nfin)+""" finalists (cap 24, ranked by S)'
- label: 'UNKNOWN objects'
  value: '"""+str(len(unk))+"""'
  dim: 'pixel PASS plus no Skydex/DR4-vari/SIMBAD counterpart as frozen'
- label: 'Controls (scramble / wrong-star, 5 each)'
  value: '"""+",".join(scr)+" / "+",".join(wst)+"""'
  dim: 'screen passers per realisation'
- label: 'Catalogue injection recovery'
  value: '"""+injtxt+"""'
  dim: '2000 trials per delta, first-epoch F062 jump'
"""+repro+"""credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
reported_to: not yet
observed_by:
  telescope: Nancy Grace Roman Space Telescope
  program: '1087 Kepler tile (F146 audit) and 1043 overlap sub-tile (F062/F158 epochs); Gaia DR4 and SIMBAD disposition queries 2026-12-13'
---

## What was searched

The Kepler tile proper is program 1087: bucket audit shows every 1087 key is F146 (988 exposures, dates 2026-10-09, 2026-10-10 and 2026-11-03; master catalogue 11,205,030 rows, single Roman filter). A Roman delta-colour between epochs is therefore impossible inside 1087 alone; that zero denominator is the first result and is stated wherever counts appear. The searchable overlap is program 1043 at RA 294.32 Dec +46.39, inside the 1087 cone union (shared 1007/1043/1087 region 4.66 deg2 in the diff1007 census): epochs 2026-09-20, 2026-10-23 and 2026-11-15, filters F062 and F158, four undithered repeats per epoch-filter, 24 exposures and 432 on-disk L4 detector catalogues reused read-only. Program 1007 (single night) and program 1085 (single-night visits in the visit index) give no cross-epoch colour and are excluded from the primary search. Other 1043 dates and filters on disk were not searched (stated limit).

Cuts were frozen in a dated rules file before any cross-epoch colour was computed. Detection cuts: sn>=10, point-like, psf_flags==0, edge>=20 px, no image_flags cut (50.01% of kept detections carry image_flags!=0). Error floors come from the data itself: 632,950 consecutive-repeat pairs give robust scatter inflation k of 9.66, 5.56, 2.27, 1.32 and 1.08 in the 17-18, 18-20, 20-22, 22-24 and 24-26 mag bins (maximum over the two filters), plus a 0.025 mag per epoch-filter systematics floor above the published zeropoint-drift bounds. The frozen screen is D>=0.35 mag at S>=6 with every usable epoch sigma_C<=0.12, median mags in [18, 26.5] in both filters and median neighbour distance >=1.5 arcsec.

## Controls, injections and pixel vetting

Real versus control screen counts: scramble """+",".join(scr)+""", wrong-star """+",".join(wst)+""" (passers per realisation; real = """+str(npass)+"""). Catalogue injections (2000 trials each, F062 jump in the first usable epoch): """+injtxt+""". Finalists (capped at 24 by S) were pixel-checked in both filters at both extreme epochs from ranged L2 reads: aperture colour must agree in sign and at least half the catalogue amplitude and 0.15 mag, centroids must agree within 0.33 arcsec, no neighbour within 1.5 arcsec, and the latent/persistence test on the two preceding same-detector exposures must stay below 20% of the inter-epoch aperture deviation. Every montage was viewed; automated passes contradicted by morphology were overridden to FAIL (reasons in tables.txt).

## Disposition

Gaia DR4 vari_summary cones (5 arcsec, proper-motion propagated to the Roman median epoch) and SIMBAD cones (60 arcsec) were run for every finalist with must-return canaries, plus the Skydex index at 5 arcsec; failures are recorded as NOT CHECKED in tables.txt. UNKNOWN is defined exactly as pixel PASS plus no Skydex hit within 5 arcsec, no DR4 vari propagated match within 1 arcsec and no SIMBAD counterpart within 2 arcsec. """+unk_section+"""

## Limits and not checked

Program 1087 contributes no colour denominator (F146 only). The overlap sample is one 1043 pointing and three epochs in two filters; sources entering only after epoch 0 in F062 are absent because the master list is epoch-0 F062 anchored (stated completeness limit). Latent predecessors outside the 24-exposure sel set and other programs were not checked. Gaia DR4 disposition uses vari_summary only (presence/period tables of sibling searches were not re-queried); SIMBAD is a cone disposition, not a spectroscopic classification. """+ens_sentence+""" Pixel injections were not run; injection efficiency is catalogue-level only, as stated in the frozen rules.
"""
open(OUTD+"/"+ID+".md","w").write(entry)
print("ENTRY",ID,"passers",npass,"finalists",nfin,"pixpass",npixpass,"unknown",len(unk),unk)
print("shortlen",len(short))
