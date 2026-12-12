import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
W="work/muse_filaments"; R=W+"/results"
rr=pd.read_csv(R+"/pairs_real.csv"); cc=pd.read_csv(R+"/pairs_controls.csv"); pp=pd.read_csv(R+"/pairs_profile.csv"); inj=pd.read_csv(R+"/injections.csv")
# per-pair control scatter (valid only)
rows=[]
for pid,g in cc[cc.valid].groupby("pair_id"):
    rows.append(dict(pair_id=pid,nctrl=len(g),ctrl_excess_sd=float(g.excess.std(ddof=1)),ctrl_excess_median=float(g.excess.median()),ctrl_S_sd=float(g.S.std(ddof=1)),ctrl_S_max=float(g.S.max()),ctrl_S_min=float(g.S.min())))
cs=pd.DataFrame(rows); cs.to_csv(R+"/control_stats.csv",index=False)
m=rr.merge(cs,on="pair_id",how="left")
m["excess95_empirical"]=m.excess+1.64*m.ctrl_excess_sd
m.to_csv(R+"/pairs_real_with_ctrl.csv",index=False)
# pooled empirical
emp_sig=float(np.sqrt((cs.ctrl_excess_sd**2).sum())); pooled_exc=float(rr.excess.sum()); pooled_mu=float(rr.mu.sum())
emp95=(pooled_exc+1.64*emp_sig)/pooled_mu
summ=json.load(open(R+"/summary.json")); summ.update(pooled_empirical_sigma_excess=emp_sig,pooled_exc_plus_164emp=pooled_exc+1.64*emp_sig,pooled_frac95_empirical=emp95)
json.dump(summ,open(R+"/summary.json","w"),indent=1)
print(cs.to_string()); print("pooled empirical frac95",emp95,"sigma",emp_sig)
print(inj.groupby("ninj").agg(rec=("recovered","mean"),med_exc_ninj=("exc_over_ninj","median")).to_string())
# figures
fig,axes=plt.subplots(2,2,figsize=(8,5),sharex=True,sharey=False)
for ax,pid in zip(axes.flat,rr.pair_id):
    g=pp[pp.pair_id==pid]; r=rr[rr.pair_id==pid].iloc[0]
    err=np.sqrt(g.Nb+g.mu_side/2)
    ax.errorbar(g.f0+0.04,g.excess,yerr=err,fmt="o-",color="#257de0",ms=4,lw=1)
    ax.axhline(0,color="k",lw=0.8); ax.set_title(f"{pid} {r.a.split(chr(95),2)[-1]}-{r.b} S={r.S:.1f} p={r.p_emp:.2f}",fontsize=8)
    ax.set_xlabel("fraction along pair axis"); ax.set_ylabel("masked excess (sources/bin)"); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(W+"/figs/profile_excess.png",dpi=110); plt.close(fig)
fig,axes=plt.subplots(2,2,figsize=(8,5),sharex=True)
for ax,pid in zip(axes.flat,rr.pair_id):
    g=cc[(cc.pair_id==pid)&(cc.valid)]; r=rr[rr.pair_id==pid].iloc[0]
    rng=np.random.default_rng(1); ax.scatter(g.S,rng.normal(0,0.05,len(g)),s=25,color="#888888",label="controls")
    ax.plot([r.S],[0],marker="*",ms=16,color="red",label="real axis")
    ax.axvline(5,color="k",ls="--",lw=0.8); ax.set_yticks([]); ax.set_title(f"{pid} real S={r.S:.1f} ctrl max {g.S.max():.1f} p={r.p_emp:.2f}",fontsize=9)
    ax.set_xlabel("S (strip vs sidebands, masked)"); ax.grid(alpha=0.3); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(W+"/figs/controls_S.png",dpi=110); plt.close(fig)
for name in ["profile_excess","controls_S"]:
    im=Image.open(W+f"/figs/{name}.png").convert("RGB"); im.save(W+f"/figs/{name}.webp","WEBP",quality=82)
print("figs done")
# tables.txt
with open(R+"/tables.txt","w") as fh:
    for name,df in [("pairs_real_with_ctrl.csv",m),("pairs_profile.csv",pp),("pairs_controls.csv",cc),("control_stats.csv",cs),("injections_by_ninj.csv",inj.groupby("ninj").agg(rec=("recovered","mean"),med_exc_ninj=("exc_over_ninj","median"),n=("recovered","size")).reset_index()),("injections_by_pair_ninj.csv",inj.groupby(["pair","ninj"]).recovered.mean().reset_index()),("summary.json",pd.DataFrame([summ]))]:
        fh.write(f"### {name}\n"); fh.write(df.to_csv(index=False)); fh.write("\n")
print("tables done")
