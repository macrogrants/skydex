import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
W="work/muse_lmcbe"
OUT="skydex/muse_lmcbe/roman-commissioning-lmc-be-colour-search-limits"
os.makedirs(OUT,exist_ok=True)
P=pd.read_parquet(f"{W}/parent_all.parquet")
try: K=pd.read_csv(f"{W}/passers.csv")
except Exception: K=pd.DataFrame()
try: M=pd.read_csv(f"{W}/simbad_matched.csv")
except Exception: M=pd.DataFrame()
# Fig1 colour-colour: blue colour vs IR excess proxy; locus density (hexbin subsample), box, passers, controls
fig,axes=plt.subplots(1,2,figsize=(10,4.2))
ax=axes[0]
sub=P.sample(min(30000,len(P)),random_state=1)
hb=ax.hexbin(sub.c062_158,sub.c158_213,bins=60,mincnt=3,cmap="viridis")
ax.axhline(-0.45,color="r",ls="--",lw=1); ax.axhline(-0.22,color="r",ls=":")
ax.axvline(0.0,color="r",ls="--",lw=1)
ax.set_xlabel("F062-F158 (mag)"); ax.set_ylabel("F158-F213 (mag)"); ax.set_title("Parent locus (pointing sample)")
if len(K): ax.plot(K.c062_158,K.c158_213,"r.",ms=5,label="frozen-box passers")
if len(M):
    mm=M[(M.otype.isin(["Be*","Em*"]))&(M.in1018==True)]
    ax.plot(mm.c062_158,mm.c158_213,"kx",ms=6,mew=1.2,label="known Be*/Em* matched")
ax.legend(fontsize=7); ax.set_xlim(-2,4); ax.set_ylim(-1.2,1.5)
ax=axes[1]
ax.hexbin(sub.c062_158,sub.c158_184,bins=60,mincnt=3,cmap="magma")
ax.axhline(-0.22,color="r",ls="--",lw=1); ax.axvline(0.0,color="r",ls="--",lw=1)
ax.set_xlabel("F062-F158 (mag)"); ax.set_ylabel("F158-F184 (mag)"); ax.set_title("Parent locus, F184")
if len(K): ax.plot(K.c062_158,K.c158_184,"r.",ms=5)
if len(M):
    mm=M[(M.otype.isin(["Be*","Em*"]))&(M.in1018==True)]
    ax.plot(mm.c062_158,mm.c158_184,"kx",ms=6,mew=1.2)
ax.set_xlim(-2,4); ax.set_ylim(-1.2,1.5)
fig.tight_layout(); fig.savefig(f"{OUT}/colour_colour.png",dpi=130); plt.close(fig)
# Fig2 funnel/control counts
C=pd.read_csv(f"{W}/control_counts.csv")
fig,ax=plt.subplots(figsize=(8,3.8))
labs=C.control.tolist(); vals=C.n.to_numpy(float)
cols=["red" if l=="real" else "steelblue" for l in labs]
ax.barh(labs,np.maximum(vals,0.3),color=cols); ax.set_xscale("log"); ax.set_xlabel("count (log)")
for i,v in enumerate(vals): ax.text(max(v,1)*1.15,i,f"{v:.0f}" if v>=1 else f"{v:.1f}",va="center",fontsize=8)
ax.set_title("Frozen-box counts: real vs shifted / mirror / shuffle controls")
fig.tight_layout(); fig.savefig(f"{OUT}/funnel_controls.png",dpi=130); plt.close(fig)
print("figures written to",OUT)
