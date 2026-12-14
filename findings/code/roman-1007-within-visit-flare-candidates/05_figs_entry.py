import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
W="work/muse_1007flare"; OUT=W+"/results"; FIG=W+"/figs"; os.makedirs(FIG,exist_ok=True)
gate=json.load(open(OUT+"/screen_counts.json"))
bc=json.load(open(OUT+"/build_counts.json"))
pix=pd.read_csv(OUT+"/pixel_latent.csv") if os.path.exists(OUT+"/pixel_latent.csv") else pd.DataFrame()
disp=pd.read_csv(OUT+"/dispositions.csv") if os.path.exists(OUT+"/dispositions.csv") else pd.DataFrame()
inj=pd.read_csv(OUT+"/injections.csv") if os.path.exists(OUT+"/injections.csv") else pd.DataFrame()
real=pd.read_csv(OUT+"/passers_real_all.csv") if os.path.exists(OUT+"/passers_real_all.csv") else pd.DataFrame()

# merge dispositions
if len(pix) and len(disp):
    disp=disp.drop(columns=[c for c in ("pix_pass","latent") if c in disp.columns])
    P=pix.merge(disp,on=["ti","label","sid","ra","dec"],how="left")
    # fix skydex_status from raw match counts (04 parser substring bug; raw says "0 match(es)" = NO_HIT)
    import re
    def skystat(raw):
        m=re.search(r"(\d+) match\(es\)",str(raw))
        if not m: return "NOT_CHECKED"
        return "HIT" if int(m.group(1))>0 else "NO_HIT"
    P["skydex_status"]=[skystat(x) for x in P.skydex_raw] if "skydex_raw" in P else P.skydex_status
else:
    P=pix.copy()
    if len(P): P["gaia_status"]="NOT_CHECKED"; P["simbad_status"]="NOT_CHECKED"; P["skydex_status"]="NOT_CHECKED"
# UNKNOWN rows
def host_class(r):
    if str(r.get("simbad_status",""))=="HIT" and any(k in str(r.get("simbad_main_id","")) for k in []):
        pass
    otype=str(r.get("simbad_otype",""))
    if otype and any(k in otype for k in ["V*","*V","Flare","CV*","BY*"]):
        return "KNOWN_VARIABLE_HOST"
    if str(r.get("gaia_status",""))=="HIT" or str(r.get("simbad_status",""))=="HIT":
        return "HOST_KNOWN_NO_PRIOR_FLARE"
    return "HOST_UNKNOWN"
unk=pd.DataFrame()
if len(P):
    P["host_class"]=[host_class(r) for _,r in P.iterrows()]
    m=(P.label=="real_headline")&(P.pix_pass==True)&(~P.latent.isin(["FAIL","FAIL_FIRST"]))
    unk=P[m].copy()
unk.to_csv(OUT+"/unknown_table.csv",index=False)
P.to_csv(OUT+"/vetted_with_dispositions.csv",index=False)
n_unk=len(unk); n_ser=int(bc.get("series_ndet4_nodup",0)); n_head=int(gate.get("real_headline_tier",0))
eps05=float(inj[(inj.A==0.5)&(inj.get("blo",np.nan).isna())].frac.iloc[0]) if len(inj) and ((inj.A==0.5)).any() else np.nan
# figures
rs=json.load(open(OUT+"/reshuffle_counts.json")) if os.path.exists(OUT+"/reshuffle_counts.json") else {}
fig,ax=plt.subplots(figsize=(6,3.2))
labs=["real\nheadline","inverted\nheadline","residual-shuffle\nheadline"]
vals=[gate.get("real_headline_tier",0),gate.get("inverted_headline_tier",0),rs.get("reshuffle_headline",0)]
ax.bar(labs,vals,color=["#257de0","#c0552f","#888888"]); ax.set_yscale("symlog",linthresh=1); ax.set_ylabel("screen passers (symlog)")
for i,v in enumerate(vals): ax.text(i,v+max(v*0.08,0.3),str(v),ha="center",fontsize=11)
ax.set_title("1007 within-visit flare screen: real vs controls")
fig.tight_layout(); fig.savefig(FIG+"/counts.png",dpi=110); plt.close(fig)

if len(inj):
    fig,ax=plt.subplots(figsize=(6,3.2))
    main=inj[inj.get("blo",np.nan).isna()] if "blo" in inj else inj
    for A,g in main.groupby("A"):
        ax.plot(g.A,g.frac,"o-",label=f"A={A:g}")
    ax.set_xlabel("injected brightening (mag)"); ax.set_ylabel("recovery fraction"); ax.set_ylim(0,1.05)
    ax.set_title(f"Injection recovery ({int(main.n.iloc[0]) if len(main) else 0} quiet hosts per A)"); ax.legend()
    fig.tight_layout(); fig.savefig(FIG+"/injections.png",dpi=110); plt.close(fig)

if len(P):
    allp=[]
    for fn,lab in [("passers_real_all.csv","real"),("passers_inverted_all.csv","inv")]:
        fp=OUT+"/"+fn
        if os.path.exists(fp): allp.append(pd.read_csv(fp))
    MAG={}
    if allp:
        aa=pd.concat(allp)
        for _,r in aa.iterrows(): MAG[(int(r.sid),str(r.filt))]=[r.magc0,r.magc1,r.magc2,r.magc3]
    fig,axes=plt.subplots(1,len(P),figsize=(2.2*len(P),3),sharey=True)
    if len(P)==1: axes=[axes]
    for ax,(_,r) in zip(axes,P.iterrows()):
        mags=MAG.get((int(r.sid),str(r.filt)),[np.nan]*4)
        ax.plot(range(4),mags,"o-",color="#257de0")
        ax.plot([int(r.peak_k)],[mags[int(r.peak_k)]],"o",color="#c0552f",ms=11,mfc="none")
        ax.axhline(r.base_mag,color="#999999",ls="--")
        ax.invert_yaxis(); ax.set_xticks(range(4)); ax.set_xlabel("repeat (expnum order)")
        ax.set_title(f"#{int(r.ti)} {r.label}\nsid{int(r.sid)} {r.filt} pix={r.pix_pass}\nlatent={r.latent}",fontsize=8)
    axes[0].set_ylabel("magc (ensemble-corrected)")
    fig.tight_layout(); fig.savefig(FIG+"/vetted_series.png",dpi=75); plt.close(fig)

# limits
lim_frac = 3.0/(n_head*eps05) if (n_head and eps05==eps05 and eps05>0) else np.nan
# searched headline-tier series count: approximate from real_headline passers denominator stored? use searched series with baseline in range: computed in entry text from build if available
print(json.dumps(dict(n_unk=n_unk,n_searched=n_ser,real_headline=n_head,eps05=eps05),indent=1))
json.dump(dict(n_unknown=int(n_unk),eps05=float(eps05) if eps05==eps05 else None),open(OUT+"/summary05.json","w"),indent=1)
