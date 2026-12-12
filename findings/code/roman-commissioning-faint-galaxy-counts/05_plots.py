import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
c=pd.read_csv("work/muse_faintcounts/results/counts.csv", dtype={"prog":str})  # FIX 2026-12-12 send-back: prog parses as int64; str==int gave empty series
inj=pd.concat([pd.read_csv(f"work/muse_faintcounts/results/inject_{p}.csv", dtype={"prog":str}) for p in ["1049","1062","1084"]],ignore_index=True)
cols={"1049":"#257de0","1062":"#f47230","1084":"#2aa56b"}; labs={"1049":"COSMOS 1049","1062":"EDFS 1062","1084":"PFAC 1084"}
fig,ax=plt.subplots(2,1,figsize=(8,8),sharex=True)
for p in ["1049","1062","1084"]:
    s=c[c.prog==p]; r=s[s.reliable]; u=s[(~s.reliable)&(s.dens_corr_perdeg2_permag>0)]
    assert len(r)>0 and len(s)>0, (p,len(s),len(r))
    print("PLOTCOUNTS",p,"reliable n",len(r),"x",float(r.mag_c.min()),float(r.mag_c.max()),"y",float(r.dens_corr_perdeg2_permag.min()),float(r.dens_corr_perdeg2_permag.max()),"unrel_pos n",len(u))
    ax[0].errorbar(r.mag_c,r.dens_corr_perdeg2_permag,yerr=r.err_tot,marker="o",ms=5,lw=1.5,color=cols[p],label=labs[p]+" reliable")
    if len(u): ax[0].errorbar(u.mag_c,u.dens_corr_perdeg2_permag,yerr=u.err_tot,marker="o",ms=4,mfc="none",ecolor="#999999",color="#999999",lw=1)
    gi=inj[(inj.prog==p)&(inj.kind=="gal")]; si=inj[(inj.prog==p)&(inj.kind=="star")]
    assert len(gi)>0 and len(si)>0, (p,len(gi),len(si))
    print("PLOTINJ",p,"gal x",float(gi.mag_true.min()),float(gi.mag_true.max()),"frac",float(gi.frac.min()),float(gi.frac.max()),"star frac",float(si.frac.min()),float(si.frac.max()))
    ax[1].plot(gi.mag_true,gi.frac,"-o",color=cols[p],label=labs[p]+" galaxies")
    ax[1].plot(si.mag_true,si.frac,"--x",color=cols[p],label=labs[p]+" stars (pass rate)")
ax[0].set_xlim(19.8,27.2); ax[0].set_ylabel("Corrected counts  [deg$^{-2}$ mag$^{-1}$]"); ax[0].set_yscale("log"); ax[0].grid(True,which="both",alpha=.3); ax[0].legend(fontsize=8)
ax[0].set_title("F158 galaxy number counts (kron AB) — catalogue-level completeness corrected\nopen grey: bins failing frozen reliability rule",fontsize=10)
ax[1].set_xlim(19.8,27.2); ax[1].set_xlabel("F158 magnitude (bin centre / true injected mag)"); ax[1].set_ylabel("Fraction recovered / passing galaxy cut"); ax[1].set_ylim(-0.02,1.05); ax[1].grid(True,alpha=.3); ax[1].legend(fontsize=7,ncol=2)
fig.tight_layout(); fig.savefig("work/muse_faintcounts/figs/counts_completeness.png",dpi=120); plt.close(fig)
from PIL import Image
_im=Image.open("work/muse_faintcounts/figs/counts_completeness.png"); _im.save("work/muse_faintcounts/figs/counts_completeness.webp",quality=78); _im.close()
# size recovery diagnostic
sz=inj[inj.kind.str.startswith("gal_")]
fig,ax=plt.subplots(figsize=(8,4.5))
for p in ["1049","1062","1084"]:
    for lab,ls in [("gal_small","-"),("gal_mid","--"),("gal_large","-.")]:
        s=sz[(sz.prog==p)&(sz.kind==lab)]; assert len(s)>0,(p,lab); ax.plot(s.mag_true,s.frac,ls,marker=".",label=f"{p} {lab}")
ax.set_xlim(19.8,27.2); ax.set_xlabel("True F158 mag"); ax.set_ylabel("Recovered fraction"); ax.set_ylim(-0.02,1.05); ax.grid(True,alpha=.3); ax.legend(fontsize=6,ncol=3)
ax.set_title("Catalogue-level recovery vs template size (r50 terciles)",fontsize=10)
fig.tight_layout(); fig.savefig("work/muse_faintcounts/figs/recovery_vs_size.png",dpi=120); plt.close(fig)
_im=Image.open("work/muse_faintcounts/figs/recovery_vs_size.png"); _im.save("work/muse_faintcounts/figs/recovery_vs_size.webp",quality=78); _im.close()
print("plots done")
