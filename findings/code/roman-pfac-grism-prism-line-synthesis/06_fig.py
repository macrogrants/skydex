import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

J=pd.read_csv("work/muse_linesynth/joint_catalog.csv")
g=J[J.group=="wave1_18"].copy()
style={"CONFIRMED-CLEAN":("C2","o"),"CONFIRMED-DISCREPANT":("C1","o"),"CONTAMINATED-LINED":("C0","s"),
       "CONTAMINATED-NOLINE":("0.55","s"),"CONTRADICTED":("C3","x"),"INDETERMINATE-MARGINAL":("C6","^"),"INDETERMINATE-NO-COVERAGE":("C6","v")}
fig,axes=plt.subplots(1,2,figsize=(10,4.2))
ax=axes[0]
ax.axhspan(0.25,4,color="0.9",zorder=0); ax.axhline(1,color="0.6",lw=1)
for r in g.itertuples():
    if pd.notna(r.ratio_p_g) and r.ratio_p_g>0:
        c,m=style.get(r.joint_verdict,("k","o"))
        ax.scatter(r.grism_lam/1000,r.ratio_p_g,c=c,marker=m,s=55)
        ax.annotate(r.cid.replace("pfac_",""),(r.grism_lam/1000,r.ratio_p_g),fontsize=6,xytext=(2,2),textcoords="offset points")
ax.set_yscale("log"); ax.set_ylim(0.003,30)
ax.set_xlabel("grism line wavelength (micron)"); ax.set_ylabel("prism/grism flux ratio")
ax.set_title("Flux ratio (band = frozen clean range 0.25-4)",fontsize=9)
ax=axes[1]
for r in g.itertuples():
    c,m=style.get(r.joint_verdict,("k","o"))
    y=r.prism_sn if pd.notna(r.prism_sn) else 0
    ax.scatter(r.grism_lam/1000,max(y,0.1),c=c,marker=m,s=55)
    ax.annotate(r.cid.replace("pfac_",""),(r.grism_lam/1000,max(y,0.1)),fontsize=6,xytext=(2,2),textcoords="offset points")
ax.axhline(5,color="0.6",lw=1); ax.set_yscale("log"); ax.set_ylim(0.09,300)
ax.set_xlabel("grism line wavelength (micron)"); ax.set_ylabel("prism peak S/N (floor 0.1 if none/negative)")
ax.set_title("Prism detection strength at expected wavelength",fontsize=9)
handles=[plt.Line2D([0],[0],marker=m,color=c,linestyle="",markersize=7,label=k) for k,(c,m) in style.items()]
axes[0].legend(handles=handles,fontsize=6,loc="lower left",framealpha=0.9)
fig.tight_layout()
fig.savefig("work/muse_linesynth/fig_joint.png",dpi=130)
print("saved work/muse_linesynth/fig_joint.png", os.path.getsize("work/muse_linesynth/fig_joint.png"))
