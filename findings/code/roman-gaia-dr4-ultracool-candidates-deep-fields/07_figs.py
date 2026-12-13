import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json, glob
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_gaiadr4ucool/figs",exist_ok=True)
# Fig1 counts
ctrl=json.load(open("work/muse_gaiadr4ucool/results/controls.json"))
shuf=json.load(open("work/muse_gaiadr4ucool/results/shuffle_broad.json"))
fig,axes=plt.subplots(1,3,figsize=(11,3.6),sharey=True)
for ax,prog in zip(axes,["1049","1062","1084"]):
    real=[c for c in ctrl if c["prog"]==prog and c["kind"]=="real"][0]["n_pass"]
    shifts=[c["n_pass"] for c in ctrl if c["prog"]==prog and c["kind"] in ("E60","W60","N60","S60")]
    s=[c for c in shuf if c["prog"]==prog][0]
    labs=["real","shift mean","shuffle RR med","shuffle BP-RP med"]
    vals=[real,np.mean(shifts),s["shuffle_romanred_median"],s["shuffle_bprp_median"]]
    cols=["#2266cc","#dd8833","#999999","#bbbbbb"]
    ax.bar(labs,vals,color=cols)
    for i,v in enumerate(vals): ax.text(i,v+0.3,f"{v:.1f}" if isinstance(v,float) else str(v),ha="center",fontsize=8)
    ax.set_title(f"{prog} (real={real})"); ax.tick_params(labelsize=7); ax.set_ylim(0,max(max(vals)*1.35,3))
    for l in ax.get_xticklabels(): l.set_rotation(18)
axes[0].set_ylabel("count under frozen cuts")
fig.suptitle("Gaia DR4 colour+astrometry ultracool selection: real vs shifted-cone and broad colour-shuffle controls")
fig.tight_layout(); fig.savefig("work/muse_gaiadr4ucool/figs/fig_counts.png",dpi=150,bbox_inches="tight"); plt.close(fig)
# Fig2 colour plane per prog from matched_gaia_cuts
fig,axes=plt.subplots(1,3,figsize=(12,3.8))
for ax,prog in zip(axes,["1049","1062","1084"]):
    d=pd.read_csv(f"work/muse_gaiadr4ucool/results/matched_gaia_cuts_{prog}.csv")
    xcol="c_f062_f158" if prog!="1084" else "c_f106_f158"
    thr=3.0 if prog!="1084" else 0.9
    ax.scatter(d[xcol],d.bp_rp,s=8,alpha=0.5,color="#999999",label="Gaia-cut matched")
    red=d[d.roman_red==True]
    ax.scatter(red[xcol],red.bp_rp,s=55,facecolors="none",edgecolors="red",label=f"Roman-red pass ({len(red)})")
    ax.axvline(thr,color="red",ls="--",lw=1); ax.axhline(2.5,color="blue",ls="--",lw=1); ax.axhline(3.0,color="blue",ls=":",lw=1)
    ax.set_xlabel(xcol+" (mag)"); ax.set_title(prog); ax.set_xlim(-1,6 if prog!="1084" else 3); ax.set_ylim(2.3,6.2); ax.legend(fontsize=7)
axes[0].set_ylabel("Gaia BP-RP (mag)")
fig.suptitle("Gaia BP-RP vs Roman red colour for Gaia-cut matched pairs (red circles = frozen Roman-red passers)")
fig.tight_layout(); fig.savefig("work/muse_gaiadr4ucool/figs/fig_colour_plane.png",dpi=150,bbox_inches="tight"); plt.close(fig)
print("figs done")
