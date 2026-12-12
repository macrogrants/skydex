import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json, warnings, numpy as np, pandas as pd, matplotlib
warnings.simplefilter("ignore"); matplotlib.use("Agg")
import matplotlib.pyplot as plt
os.makedirs("work/muse_satclumps/figs",exist_ok=True)
# Fig1: counts real vs controls per field
fig,axs=plt.subplots(1,2,figsize=(11,4.2),sharey=False)
for ax,prog in zip(axs,("1049","1062")):
    s=json.load(open(f"work/muse_satclumps/results/summary_{prog}.json"))
    modes=["real","colourshuffle0","colourshuffle1","colourshuffle2","rotate180","mirrorRA","posscramble","displaced"]
    vals=[s["counts"].get(m,0) for m in modes]
    cols=["#c1272d" if m=="real" else ("#888888" if "shuffle" in m or "scramble" in m else "#257de0") for m in modes]
    ax.bar(range(len(modes)),vals,color=cols)
    ax.set_xticks(range(len(modes))); ax.set_xticklabels(["real","colshuf0","colshuf1","colshuf2","rot180","mirrorRA","posscram","displaced+1.25"],rotation=35,ha="right",fontsize=7)
    ax.set_title(f"{prog} deduped above-threshold counts\nmax S: real {s['maxima_S']['real']:.1f}, rot {s['maxima_S']['rotate180']:.1f}, mirror {s['maxima_S']['mirrorRA']:.1f}, shuffle<= {max(s['maxima_S'][f'colourshuffle{k}'] for k in range(3)):.1f}",fontsize=8)
    ax.set_ylabel("candidates")
fig.tight_layout(); fig.savefig("work/muse_satclumps/figs/counts_controls.png",dpi=110); plt.close(fig)
# Fig2: injection recovery
fig,ax=plt.subplots(figsize=(8,4.5))
for prog,col in (("1049","#257de0"),("1062","#f47230")):
    d=pd.read_csv(f"work/muse_satclumps/results/injections_{prog}.csv")
    g=d.groupby(["Rinj","Ninj"]).blind_pass.mean().reset_index()
    for R,gg in g.groupby("Rinj"):
        ax.plot(gg.Ninj,gg.blind_pass,"o-",color=col,label=f"{prog} R={R:.0f}arcsec")
ax.set_xlabel("injected members"); ax.set_ylabel("blind recovery fraction (of 10)")
ax.set_ylim(-0.03,1.03); ax.grid(alpha=0.3); ax.legend(fontsize=8)
ax.set_title("Catalogue-level injection recovery at frozen threshold (S>=7, excess>=10, N>=10)",fontsize=9)
fig.tight_layout(); fig.savefig("work/muse_satclumps/figs/injections.png",dpi=110); plt.close(fig)
print("figs done",flush=True)
