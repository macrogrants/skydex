import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
W="work/muse_clusteraz"; R=W+"/results"
real=pd.read_csv(R+"/harmonics_real.csv"); scr=pd.read_csv(R+"/controls_scramble.csv"); shi=pd.read_csv(R+"/controls_shifted.csv"); inj=pd.read_csv(R+"/injections.csv")
real["primary_centre"]=~real.cid.str.contains("parent")
real["valid"]=real["cov"]>=0.80
# empirical p scramble per row
def pscr(row):
    g=scr[(scr.prog==row.prog)&(scr.cid==row.cid)&(scr.r0==row.r0)&(scr.r1==row.r1)&(scr.m==row.m)]
    return (1+int((g.A>=row.A).sum()))/(1+len(g)) if len(g) else np.nan
real["p_scramble"]=[pscr(r) for r in real.itertuples()]
# shifted p: valid shifted (cov>=0.80, dnn>600) same prog/annulus/m (pooled over centres in prog)
def pshi(row):
    g=shi[(shi.prog==row.prog)&(shi.r0==row.r0)&(shi.r1==row.r1)&(shi.m==row.m)&(shi["cov"]>=0.80)&(shi.dnn_verified>600)]
    return (1+int((g.A>=row.A).sum()))/(1+len(g)) if len(g) else np.nan
real["p_shifted_pooledprog"]=[pshi(r) for r in real.itertuples()]
real["strong"]=(real.A>=0.15)&(real.S>=5)&(real.p_scramble<=0.05)&(real.valid)&(real.primary_centre)
real.to_csv(R+"/harmonics_with_p.csv",index=False)
print("STRONG rows:"); print(real[real.strong][["prog","cid","r0","r1","m","N","cov","A","S","phase_deg","p_scramble","p_shifted_pooledprog","sectors"]].to_string())
# candidate tier: strong in >=2 annuli same m, phases consistent; shifted p<=0.05 in at least one strong annulus
cands=[]
for (cid,m),g in real[real.strong].groupby(["cid","m"]):
    if len(g)>=2:
        ph=g.phase_deg.values; mod=360.0/m
        # circular spread modulo mod
        ang=np.radians(ph* m); spread=float(np.degrees(np.arctan2(np.std(np.sin(ang)),np.std(np.cos(ang))))/m) if len(ph)>1 else 0
        cands.append(dict(cid=cid,m=int(m),n_annuli_strong=len(g),phase_spread_deg=spread,shifted_p_min=float(g.p_shifted_pooledprog.min()),frozen_candidate=int(float(g.p_shifted_pooledprog.min())<=0.05)))
cand=pd.DataFrame(cands); cand.to_csv(R+"/candidates_tier.csv",index=False)
print("CANDIDATE tier (>=2 annuli strong):"); print(cand.to_string())
# pooled (primary centres, valid annuli only)
pool=[]
for (r0,r1,m),g in real[(real.primary_centre)&(real.valid)].groupby(["r0","r1","m"]):
    g=g[g.N>=30]
    # incoherent chi2
    chi2=float(((g.a/g.sigma)**2+(g.b/g.sigma)**2).sum()); dof=2*len(g)
    # N-weighted coherent vector mean
    w=g.N.values; am=float((g.a.values*w).sum()/w.sum()); bm=float((g.b.values*w).sum()/w.sum())
    sig_am=float(np.sqrt(2.0/w.sum())); Acoh=float(np.hypot(am,bm))
    pool.append(dict(r0=r0,r1=r1,m=int(m),ncl=len(g),Ntot=int(w.sum()),chi2=chi2,dof=dof,chi2_per_dof=chi2/dof,
                     meanA=float(g.A.mean()),medianA=float(g.A.median()),coh_a=am,coh_b=bm,coh_A=Acoh,coh_sigma=sig_am,coh_S=Acoh/sig_am,
                     maxA=float(g.A.max()),maxS=float(g.S.max())))
pool=pd.DataFrame(pool); pool.to_csv(R+"/pooled.csv",index=False); print(pool.to_string())
# pooled shifted chi2 empirical per annulus/m (8 shifted per centre; pool by matching k across centres? use per-prog pooled sets as distributions of A/S instead)
shi_v=shi[(shi["cov"]>=0.80)&(shi.dnn_verified>600)]
summ=dict(n_centres=int(real[(real.primary_centre)].cid.nunique()),
          n_strong=int(real.strong.sum()),
          n_candidate_tier=int(cand.frozen_candidate.sum()) if len(cand) else 0,n_multiannulus_strong=int(len(cand)),
          pooled=pool.to_dict("records"),
          strong_rows=real[real.strong][["prog","cid","r0","r1","m","N","A","S","phase_deg","p_scramble"]].to_dict("records"),
          inj_recovery=inj.groupby(["ninj","m"]).recovered.mean().reset_index().to_dict("records"))
json.dump(summ,open(R+"/summary.json","w"),indent=1)
# figures
prim=real[(real.primary_centre)&(real.valid)]
fig,axes=plt.subplots(1,2,figsize=(9,3.6))
for ax,m in zip(axes,[1,2]):
    g=prim[prim.m==m]; ax.scatter(g.A,g.S,s=20,color="#257de0")
    ax.axhline(5,color="k",ls="--",lw=0.8); ax.axvline(0.15,color="k",ls=":",lw=0.8)
    ax.set_xlabel(f"A{m}"); ax.set_ylabel("S=A/sigma (analytic)"); ax.set_title(f"m={m} real centre-annuli (valid cov)"); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(W+"/figs/harmonic_plane.png",dpi=110); plt.close(fig)
fig,axes=plt.subplots(3,2,figsize=(9,7),sharex=True,sharey=True)
for ax,(r0,r1) in zip(axes.flat,ANN_:= [(30,90),(90,180),(180,360)]):
    g=prim[(prim.r0==r0)&(prim.r1==r1)]
    for m,col in [(1,"#257de0"),(2,"#d62728")]:
        gg=g[g.m==m]; ax.scatter(gg.A,gg.S,s=18,color=col,label=f"m={m}")
    ax.axhline(5,color="k",ls="--",lw=0.7); ax.set_title(f"{r0}-{r1} arcsec"); ax.grid(alpha=0.3); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(W+"/figs/harmonic_by_annulus.png",dpi=110); plt.close(fig)
for name in ["harmonic_plane","harmonic_by_annulus"]:
    im=Image.open(W+f"/figs/{name}.png").convert("RGB"); im.save(W+f"/figs/{name}.webp","WEBP",quality=82)
# sector figure for strongest row if any
if real.strong.sum():
    top=real[real.strong].sort_values("S",ascending=False).iloc[0]
    sec=np.array([int(v) for v in str(top.sectors).split(";")],float)
    fig,ax=plt.subplots(figsize=(5,3.2)); ax.bar(np.arange(8)*45,sec,color="#257de0")
    ax.set_xlabel("sector centre PA from +x (deg, 45-deg bins)"); ax.set_ylabel("sources"); ax.set_title(f"{top.cid} {int(top.r0)}-{int(top.r1)} m={int(top.m)} A={top.A:.2f} S={top.S:.1f}")
    fig.tight_layout(); fig.savefig(W+"/figs/top_sector.png",dpi=110); plt.close(fig)
    im=Image.open(W+"/figs/top_sector.png").convert("RGB"); im.save(W+"/figs/top_sector.webp","WEBP",quality=82)
# tables
with open(R+"/tables.txt","w") as fh:
    for name,df in [("harmonics_with_p.csv",real),("pooled.csv",pool),("candidates_tier.csv",cand),
                    ("injections_by_ninj_m.csv",inj.groupby(["ninj","m"]).agg(rec=("recovered","mean"),medA=("A","median"),n=("recovered","size")).reset_index()),
                    ("summary.json",pd.DataFrame([summ]))]:
        fh.write(f"### {name}\n"); fh.write(df.to_csv(index=False)); fh.write("\n")
print("summary done; strong=",int(real.strong.sum()),"candidates=",len(cand))
