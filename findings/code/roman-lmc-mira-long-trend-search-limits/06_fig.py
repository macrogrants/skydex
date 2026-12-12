import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); OUT=os.path.join(ROOT,"work/muse_lmcmira"); FIG=os.path.join(OUT,"fig"); os.makedirs(FIG,exist_ok=True)
par=pd.read_parquet(os.path.join(OUT,"parent.parquet"))
try: pas=pd.read_csv(os.path.join(OUT,"passers_prepix.csv"))
except Exception: pas=pd.DataFrame()
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
rng=np.random.default_rng(1); idx=rng.choice(len(par),min(20000,len(par)),replace=False)
ax[0].scatter(par.mean1018.values[idx],par.d21.values[idx],s=2,alpha=.35)
if len(pas): ax[0].scatter(pas.mean1018,pas.d21,s=18,color="red",edgecolor="k",linewidth=.4,label="V1 passers")
ax[0].axhline(.25,color="k",ls="--",lw=.8); ax[0].axhline(-.25,color="k",ls="--",lw=.8); ax[0].axhline(0,color="gray",lw=.6)
ax[0].set_xlabel("mean 1018 F146 mag"); ax[0].set_ylabel("corrected D21 (E2-E1) mag"); ax[0].set_title("Red/bright parent: cross-epoch trend"); ax[0].legend(markerscale=2,fontsize=8)
# trend lines top 12 V1V2
ax[1]
t=np.array([61353.9264,61361.81953,61374.41738]); t=t-t[0]
top=pas[pas.V2].head(12) if len(pas) else pas
if len(top)==0:
    for _,r in par.iterrows():
        y=np.array([r.magE0,r.magE1,r.magE2]); y=y-np.nanmedian(y); ax[1].plot(t,y,color="gray",alpha=.35,lw=.7)
    top=par.head(0)
for _,r in top.iterrows():
    y=np.array([r.magE0,r.magE1,r.magE2]); y=y-np.nanmedian(y); ax[1].plot(t,y,marker="o",label="%s %d"%(r.det,int(r.sid)))
ax[1].set_xlabel("days since 1006 F146 epoch (MJD 61353.93)"); ax[1].set_ylabel("mag - median (3 epochs)")
ax[1].set_title("Top V1+V2 epoch trends (n=%d passers shown)"%len(top)); ax[1].legend(fontsize=6,markerscale=1)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"trend_overview.png"),dpi=150); plt.close(fig)
# injections
try:
    inj=pd.read_csv(os.path.join(OUT,"injections.csv"))
    fig,ax=plt.subplots(figsize=(6,4))
    for P,g in inj.groupby("P_d"):
        ax.plot(g.A_semi_mag,g.frac_V1V2,marker="o",label="P=%g d"%P)
    ax.set_xlabel("injected semi-amplitude (mag)"); ax.set_ylabel("recovered V1+V2 fraction"); ax.set_title("Epoch-mean sinusoid injections"); ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(os.path.join(FIG,"injection_recovery.png"),dpi=150); plt.close(fig)
except Exception as e: print("inj fig failed",e)
print("figs done passers",len(pas))
