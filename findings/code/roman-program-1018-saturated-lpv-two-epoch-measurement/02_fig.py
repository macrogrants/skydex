import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Figures for muse_lmcbrightvar from 01_measure outputs.
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcbrightvar"; FIG=f"{W}/fig"; os.makedirs(FIG,exist_ok=True)
def load(g):
    return pd.read_csv(f"{W}/matched_{g}.csv")
st=pd.read_csv(f"{W}/tier_stats.csv"); bn=pd.read_csv(f"{W}/binned.csv")
sf=pd.read_csv(f"{W}/satfield_control.csv"); inj=pd.read_csv(f"{W}/injections.csv")
def getg(group,tier):
    s=st[(st["group"]==group)&(st.tier==tier)]
    return s.iloc[0].to_dict() if len(s) else {}
eros=load("EROS2_LPV"); es=eros[eros.tier=="SAT"]
vsx=load("VSX_M_SR"); vs=vsx[vsx.tier=="SAT"]
rr=load("OGLE4_RRlyr"); rh=rr[rr.tier=="HEADLINE"]
field_med=float(np.median(sf[sf.bin.isin(["14-15","15-16","16-17","17-18"])].med_abs))

# FIG1: |dD21| vs sfac (EROS SAT primary, VSX SAT secondary) + binned medians
fig,axes=plt.subplots(1,2,figsize=(9.0,3.8),dpi=110)
ax=axes[0]
ax.scatter(es.sfac,np.abs(es.dD21),s=36,color="#1f77b4",edgecolors="white",linewidths=0.4,label=f"EROS2 LPV SAT (n={len(es)})",zorder=3)
if len(vs):
    ax.scatter(vs.sfac,np.abs(vs.dD21),s=70,marker="s",color="#d62728",edgecolors="white",linewidths=0.5,label=f"VSX M/SR SAT (n={len(vs)})",zorder=4)
b=bn[(bn["group"]=="EROS2_LPV")&(bn.tier=="SAT")&(bn.kind=="sfac")].sort_values("med_sfac")
ax.plot(b.med_sfac,b.med_abs_dD21,"o-",color="#1f77b4",lw=1.8,ms=7,label="EROS SAT binned median")
ax.axhline(field_med,color="gray",ls="--",lw=1.2,label=f"sat-field med|D| 14-18 = {field_med:.3f}")
ax.axhline(0.25,color="orange",ls=":",lw=1.2,label="0.25 mag")
ax.set_xlabel("sfac = |sin(pi * 12.597 d / P)|  (T0-free period scale)")
ax.set_ylabel("|observed D21| (mag, PSF, field-corrected)")
ax.set_title("Saturated LPVs: |Dmag| vs period scale",fontsize=11)
ax.legend(fontsize=7.2,loc="upper left",framealpha=0.9)
ax.set_ylim(-0.01,0.215)
st_e=getg("EROS2_LPV","SAT")
ax.text(0.98,0.62,f"EROS SAT Spearman(|D|,sfac)={st_e.get('spearman_sfac_absd',np.nan):.3f} (p={st_e.get('spearman_p',np.nan):.2f})\npermutation percentile 57 (null)",
        transform=ax.transAxes,fontsize=7.2,ha="right",va="center",bbox=dict(boxstyle="round",fc="white",ec="gray",alpha=0.92))
ax2=axes[1]
# per-group SAT med|dD21| vs saturated field bins
groups=["OGLE3_LPVall","OGLE3_Mira","OGLE3_SRV","OGLE3_OSARG_AGB","OGLE3_OSARG_RGB","EROS2_LPV","Gaia_LPV","VSX_M_SR"]
labs=["OGLE3\nLPVall","OGLE3\nMira","OGLE3\nSRV","OGLE3\nOSARG\nAGB","OGLE3\nOSARG\nRGB","EROS2\nLPV","Gaia\nLPV","VSX\nM/SR"]
ys=[]; ns=[]
for g in groups:
    d=getg(g,"SAT"); ys.append(d.get("med_abs_dD21",np.nan)); ns.append(int(d.get("n",0)))
x=np.arange(len(groups))
ax2.bar(x,ys,color="#1f77b4",alpha=0.85,edgecolor="white")
for xi,yi,ni in zip(x,ys,ns):
    ax2.annotate(f"n={ni}\n{yi:.3f}",(xi,yi),fontsize=7,ha="center",va="bottom",xytext=(0,2),textcoords="offset points")
ax2.axhline(field_med,color="gray",ls="--",lw=1.2,label=f"sat-field med|D| 14-18 = {field_med:.3f}")
ax2.axhline(0.25,color="orange",ls=":",lw=1.2,label="0.25 mag")
ax2.set_xticks(x); ax2.set_xticklabels(labs,fontsize=7.5)
ax2.set_ylabel("median |observed D21| SAT tier (mag)")
ax2.set_title("Saturated-tier median |Dmag| by catalogue group",fontsize=11)
ax2.legend(fontsize=7.5); ax2.set_ylim(0,0.30)
fig.tight_layout(); f1=f"{FIG}/frac_vs_sfac.png"; fig.savefig(f1); plt.close(fig)

# FIG2: binned sfac (EROS SAT vs RR HEADLINE) + injection recovery
fig,axes=plt.subplots(1,2,figsize=(9.0,3.8),dpi=110)
ax=axes[0]
for lab,tier,col,mark in [("EROS2_LPV","SAT","#1f77b4","o"),("OGLE4_RRlyr","HEADLINE","gray","s")]:
    b=bn[(bn["group"]==lab)&(bn.tier==tier)&(bn.kind=="sfac")].sort_values("med_sfac")
    if len(b):
        ax.plot(b.med_sfac,b.med_abs_dD21,marker=mark,color=col,lw=1.6,ms=6,label=f"{lab} {tier}")
        for xi,yi,ni in zip(b.med_sfac,b.med_abs_dD21,b.n):
            ax.annotate(f"n={int(ni)}",(xi,yi),fontsize=7,color=col,xytext=(2,4),textcoords="offset points")
ax.axhline(field_med,color="gray",ls="--",lw=1.2,label=f"sat-field med|D| = {field_med:.3f}")
ax.set_xlabel("sfac bin centre"); ax.set_ylabel("median |observed D21| (mag)")
ax.set_title("Binned |Dmag| vs period scale: LPV SAT vs RR control",fontsize=11)
ax.legend(fontsize=7.5)
ax2=axes[1]
for a,g in inj.groupby("a_semi"):
    g=g.sort_values("P_grid")
    ax2.plot(g.P_grid,g.frac_ge025,"o-",lw=1.6,ms=6,label=f"semi-amp a={a:g} mag")
ax2.axhline(0,color="gray",lw=0.7)
ax2.set_xscale("log"); ax2.set_xlabel("injected period P (d)"); ax2.set_ylabel("frac |Dobs| >= 0.25 mag")
ax2.set_title("Injection: recovery vs (P,a) on sat-field noise",fontsize=11)
ax2.legend(fontsize=7.5)
ax2.annotate("observed EROS2 SAT:\nfrac>=0.25 = 0/115",xy=(400,0.001),fontsize=7.5,ha="right",
             bbox=dict(boxstyle="round",fc="white",ec="gray",alpha=0.9))
fig.tight_layout(); f2=f"{FIG}/binned_injection.png"; fig.savefig(f2); plt.close(fig)

from PIL import Image
for f in [f1,f2]:
    im=np.asarray(Image.open(f)); print(f, im.shape, "bytes", os.path.getsize(f), "pixel_std", float(im.std()))
print("DONE figs")
