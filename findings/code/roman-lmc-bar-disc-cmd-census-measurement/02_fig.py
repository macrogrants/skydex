import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); W=os.path.join(ROOT,"work/muse_lmcbar"); FIG=os.path.join(W,"fig"); os.makedirs(FIG,exist_ok=True)
tp=pd.read_parquet(os.path.join(W,"tierP_box.parquet"))
reg=pd.read_csv(os.path.join(W,"regional_counts.csv")); bvr=pd.read_csv(os.path.join(W,"bar_vs_rot90.csv")); matched=pd.read_csv(os.path.join(W,"matched_radius_bar_rot.csv"))
print("tierP",len(tp),"G",int(tp.inG.sum()),"H",int(tp.inH.sum()),flush=True)
def ellipse_xy(pa_deg,a=0.35,q=0.54):
    t=np.linspace(0,2*np.pi,200); u=a*np.cos(t); v=q*a*np.sin(t); pa=np.radians(pa_deg)
    # u = x sinPA + y cosPA ; v = x cosPA - y sinPA  -> invert: x = u sinPA + v cosPA ; y = u cosPA - v sinPA
    return u*np.sin(pa)+v*np.cos(pa), u*np.cos(pa)-v*np.sin(pa)
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
rng=np.random.default_rng(20261212); idx=rng.choice(len(tp),min(250000,len(tp)),replace=False); s=tp.iloc[idx]
h,xe,ye,im=ax[0].hist2d(s.c106_158.values,s.m_f158.values,bins=[np.linspace(-1.2,1.6,73),np.linspace(17.8,23.2,55)],cmin=1,cmap="viridis")
ax[0].set_xlim(-1.2,1.6); ax[0].set_ylim(23.2,17.8)
ax[0].plot([0.15,0.70,0.70,0.15,0.15],[18.0,18.0,23.0,23.0,18.0],color="red",lw=1.4,label="G (lmcrgb RGB box)")
ax[0].plot([-0.65,0.15,0.15,-0.65,-0.65],[18.5,18.5,20.5,20.5,18.5],color="cyan",lw=1.4,label="H (lmchb HB box)")
ax[0].plot([0.05,0.35,0.35,0.05,0.05],[18.0,18.0,19.0,19.0,18.0],color="orange",lw=1.2,ls="--",label="RC-core slice")
ax[0].set_xlabel("F106-F158 (1006 colour, mag)"); ax[0].set_ylabel("m_F158 (1006, mag)"); ax[0].set_title("Tier P CMD (n=639434)")
ax[0].legend(fontsize=7,loc="lower left"); fig.colorbar(im,ax=ax[0],label="sources per bin (sampled)")
ax[1].hist2d(tp.x_lit.values,tp.y_lit.values,bins=[np.linspace(-0.65,0.15,65),np.linspace(-0.30,0.70,81)],cmin=1,cmap="inferno")
ax[1].set_xlabel("dx =(RA-80.8958)cos(dec) deg from C_lit"); ax[1].set_ylabel("dy = Dec+69.7561 deg")
for pa,lab,col in [(121.26,"bar PA121 a0.35","red"),(211.26,"rot+90 PA211","cyan")]:
    ex,ey=ellipse_xy(pa); ax[1].plot(ex,ey,color=col,lw=1.6,label=lab)
ax[1].plot([0],[0],marker="+",ms=14,color="white",mew=2,label="C_lit (80.896,-69.756)")
ax[1].plot([(80.3472-80.8958)*np.cos(np.radians(-69.7561))],[-69.5552+69.7561],marker="o",ms=5,color="white",label="field centre")
ax[1].set_title("Tier P sky density about C_lit (note truncated SE/E)")
ax[1].legend(fontsize=7,loc="lower left")
fig.tight_layout(); fig.savefig(os.path.join(FIG,"map_cmd_overview.png"),dpi=120); plt.close(fig)
# fractions panels
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
labels=["G\nfrac of P","H\nfrac in win","Hred\nfrac in win","RC\nfrac in win"]
barv=[float(bvr[bvr.box==b].frac_bar.iloc[0]) for b in ["G","H_inwin","Hred_inwin","RCcore_inwin"]]
rotv=[float(bvr[bvr.box==b].frac_rot.iloc[0]) for b in ["G","H_inwin","Hred_inwin","RCcore_inwin"]]
xpos=np.arange(4)
ax[0].bar(xpos-0.2,barv,width=0.4,label="R_bar a035"); ax[0].bar(xpos+0.2,rotv,width=0.4,label="R_rot90 a035")
ax[0].set_xticks(xpos); ax[0].set_xticklabels(labels,fontsize=8); ax[0].set_ylabel("fraction (Tier P denominators per box)")
ax[0].set_title("Bar vs rotated ellipse fractions\n(G:0.0147v0.0211 H:0.837v0.834 RC:0.417v0.535)")
ax[0].legend(fontsize=8); ax[0].grid(axis="y",alpha=0.3)
ann=reg[reg.region.str.startswith("circann_lit")].copy()
labs=["r<0.15","0.15-0.30","0.30-0.45","0.45-0.60","r>0.60"]; xp=np.arange(len(ann))
ax[1].errorbar(xp,ann.frac_G.values*100,yerr=ann.frac_G_err_binom.values*100,marker="o",label="G fraction (%)")
ax[1].errorbar(xp,ann.frac_RC_inwin.values*100,yerr=ann.frac_RC_err_binom.values*100,marker="s",label="RC-core fraction (%)")
ax[1].set_xticks(xp); ax[1].set_xticklabels(labs,fontsize=8); ax[1].set_xlabel("circular annulus about C_lit (deg)"); ax[1].set_ylabel("fraction (%)")
ax[1].set_title("Strong radial trends dominate slice fractions")
ax[1].legend(fontsize=8); ax[1].grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"regional_fractions.png"),dpi=120); plt.close(fig)
for f in ["map_cmd_overview.png","regional_fractions.png"]:
    fp=os.path.join(FIG,f); print(f,os.path.getsize(fp), "pixel_std", float(np.std(np.asarray(__import__('matplotlib.image',fromlist=['imread']).imread(fp)))))
print("DONE02 figs")
