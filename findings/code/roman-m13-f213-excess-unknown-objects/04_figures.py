import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT="the project root"; W=f"{ROOT}/work/muse_m13213excess"
P=pd.read_parquet(f"{W}/passers_P.parquet")
D=pd.read_csv(f"{W}/disposition_pre_skydex.csv")
ctl=pd.read_csv(f"{W}/control_counts.csv"); sh=pd.read_csv(f"{W}/shuffle_controls.csv")
fun=pd.read_csv(f"{W}/funnel_strata.csv")
# parent subsample for locus scatter (TierP-like, from startable, recomputed colours)
st=pd.read_parquet(f"{ROOT}/work/m13/results/startable.parquet",columns=["qual","date","m_f106","m_f158","m_f184","m_f213","e_f158","e_f213","e_f106","e_f184","sat_frac","r_arcmin"])
d=st[(st.date==1)&st.qual.fillna(False)]
d=d[np.isfinite(d.m_f158)&np.isfinite(d.m_f213)&np.isfinite(d.m_f106)]
d=d[(d.e_f158<0.15)&(d.e_f213<0.15)&(d.e_f106<0.15)&(d.m_f213>=18)&(d.m_f213<=25)]
rng=np.random.default_rng(7); sub=d.sample(min(20000,len(d)),random_state=7)
x=(sub.m_f106-sub.m_f158).values; y=(sub.m_f158-sub.m_f213).values
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
ax=axes[0]
ax.scatter(x,y,s=3,alpha=0.35,c="0.55",label="TierP-like parent (20k sample)")
cols={"unknown_pixel_pass":"#d7301f","artefact_pixel_fail":"#2c7fb8","known_catalogued":"#969696"}
# x for passers from P merge
Pm=P.set_index(["ra","dec"])
for verd in cols:
    sub2=D[D.verdict_pre_skydex==verd]
    xs=[]; ys=[]
    for _,r in sub2.iterrows():
        try: xs.append(float(Pm.loc[(r.ra,r.dec)].m_f106-Pm.loc[(r.ra,r.dec)].m_f158)); ys.append(float(r.y))
        except Exception: pass
    if xs: ax.scatter(xs,ys,s=90,marker="*",edgecolors="k",linewidths=0.4,c=cols[verd],label=verd)
ax.axhline(0.60,color="k",lw=1); ax.axvline(10,color="none")
ax.set_xlabel("F106-F158 (mag)"); ax.set_ylabel("F158-F213 (mag)")
ax.set_title("M13 (1055) F213-excess gate: locus and passers"); ax.set_ylim(-1.2,2.0); ax.set_xlim(-1.2,2.6)
ax.text(0.98,0.97,"horizontal line: y=+0.60 gate\njoint gate also needs F158-F184>=+0.30\nand locus residual >=+0.30 (5 sigma)",transform=ax.transAxes,ha="right",va="top",fontsize=8,bbox=dict(facecolor="w",alpha=0.8,edgecolor="none"))
ax.legend(fontsize=8,loc="lower left")
ax=axes[1]
strata=["0-2","2-5","5-8","8-15","15+","TOTAL"]
real=[float(ctl[ctl.stratum==s].n_gate.iloc[0]) for s in strata]
shuf=[float(sh[sh.stratum==s].shuffle_mean.iloc[0]) for s in strata]
shufsd=[float(sh[sh.stratum==s].shuffle_sd.iloc[0]) for s in strata]
sh15=[float(ctl[ctl.stratum==s]["shift-0.15"].iloc[0]) for s in strata]
bm=[float(ctl[ctl.stratum==s].blue_mirror.iloc[0]) for s in strata]
xx=np.arange(len(strata)); w=0.2
ax.bar(xx-1.5*w,real,w,label="real gate"); ax.bar(xx-0.5*w,shuf,w,yerr=shufsd,label="shuffle x20 mean+-sd")
ax.bar(xx+0.5*w,sh15,w,label="shifted -0.15 box"); ax.bar(xx+1.5*w,bm,w,label="blue mirror")
ax.set_yscale("log"); ax.set_xticks(xx); ax.set_xticklabels([s+"\narcmin" if s!="TOTAL" else "TOTAL" for s in strata],fontsize=8)
ax.set_ylabel("TierP count (log)"); ax.set_title("Real vs controls per radial stratum"); ax.legend(fontsize=8)
for i,v in enumerate(real): ax.text(xx[i]-1.5*w,max(v,0.4),str(int(v)),ha="center",fontsize=8)
fig.tight_layout(); fig.savefig(f"{W}/fig_locus_controls.png",dpi=130)
print("wrote fig_locus_controls.png real=",real,flush=True)
# funnel table fig as text-free bar: TierP per stratum and gate
fig2,ax=plt.subplots(figsize=(7,3.6))
frac=[float(fun[fun.stratum==s].n_gate.iloc[0])/max(float(fun[fun.stratum==s].n_tierP.iloc[0]),1)*1e4 for s in strata[:-1]]
ax.bar(strata[:-1],frac,color="#4daf4a")
ax.set_ylabel("gate passers per 10k TierP"); ax.set_xlabel("radial stratum (arcmin)")
ax.set_title("F213-excess gate rate by radial stratum (core crowding: nn gate)")
fig2.tight_layout(); fig2.savefig(f"{W}/fig_radial_rate.png",dpi=130)
print("wrote fig_radial_rate.png rates=",frac,flush=True)
