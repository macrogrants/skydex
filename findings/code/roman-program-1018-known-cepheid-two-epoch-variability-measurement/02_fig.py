import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Figures for muse_cephvar18 from 01_measure outputs (matched_*.csv, binned.csv).
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=f"{ROOT}/work/muse_cephvar18"; FIG=f"{W}/fig"; os.makedirs(FIG,exist_ok=True)
u=pd.read_csv(f"{W}/matched_CEPALL_PLUS.csv"); rr=pd.read_csv(f"{W}/matched_RRall.csv")
st=pd.read_csv(f"{W}/tier_stats.csv"); bn=pd.read_csv(f"{W}/binned.csv")
def get(sample,tier,pred,obs):
    s=st[(st["sample"]==sample)&(st.tier==tier)&(st.pred==pred)&(st.obs==obs)]
    return s.iloc[0].to_dict() if len(s) else {}
sat=u[u.tier=="SAT"]; hl=u[u.tier=="HEADLINE"]
ss=get("CEPALL_PLUS","SAT","pred_exp","dD21_psf")
rrs=get("RRall","HEADLINE","pred_exp","dD21_psf")

# FIG1 obs vs pred
fig,ax=plt.subplots(figsize=(6.2,4.4),dpi=110)
cols={"F":"#1f77b4","1O":"#2ca02c","T2":"#d62728","AF":"#9467bd","A1O":"#8c564b"}
for mode,g in sat.groupby("mode"):
    ax.scatter(g.pred_exp,g.dD21,s=42,color=cols.get(mode,"k"),label=f"SAT {mode} (n={len(g)})",edgecolors="white",linewidths=0.4,zorder=3)
if len(hl):
    ax.scatter(hl.pred_exp,hl.dD21,s=260,marker="*",color="#ff7f0e",edgecolors="k",linewidths=0.6,label="HEADLINE unsaturated",zorder=5)
    for _,r in hl.iterrows():
        ax.annotate(r["name"].replace("OGLE-LMC-",""),(r.pred_exp,r.dD21),fontsize=7,xytext=(4,4),textcoords="offset points")
x=np.array([-0.45,0.45])
ax.plot(x,x,"--",color="gray",lw=1,label="1:1 (I-band scale)")
if np.isfinite(ss.get("k_origin",np.nan)):
    ax.plot(x,ss["k_origin"]*x,"-",color="k",lw=1.6,label=f"fit k={ss['k_origin']:.2f}±{ss['k_bootse']:.2f}")
ax.axhline(0,color="gray",lw=0.7); ax.axvline(0,color="gray",lw=0.7)
ax.set_xlabel("Predicted Dmag (OGLE ephemeris sinusoid, exposure-averaged, I scale)")
ax.set_ylabel("Observed Dmag epoch B-A (F146 PSF, field-offset corrected)")
ax.set_title("Known Cepheids in 1018: observed vs predicted Dmag",fontsize=11)
ax.legend(fontsize=7.5,loc="upper left",framealpha=0.9)
txt=(f"SAT tier n={int(ss['n'])}: k={ss['k_origin']:.3f}±{ss['k_bootse']:.3f}, r={ss['pearson_r']:.3f}, "
     f"sign-agree {ss['sign_agree_abspred_gt0p10']:.2f} (n={int(ss['n_sign'])})\n"
     f"RMS obs {ss['rms_obs']:.3f} vs RMS resid {ss['rms_resid']:.3f} mag; field noise ~0.011-0.027\n"
     f"HEADLINE unsaturated n={len(hl)} of 48 common-valid (see labels)")
ax.text(0.98,0.03,txt,transform=ax.transAxes,fontsize=7.5,ha="right",va="bottom",
        bbox=dict(boxstyle="round",fc="white",ec="gray",alpha=0.9))
fig.tight_layout(); f1=f"{FIG}/obs_vs_pred.png"; fig.savefig(f1); plt.close(fig)

# FIG2 binned + controls
fig,axes=plt.subplots(1,2,figsize=(8.6,3.6),dpi=110)
ax=axes[0]
centers={"0-0.05":0.025,"0.05-0.15":0.10,"0.15-0.3":0.225,"0.3-0.5":0.40,"0.5-inf":0.55}
for (sample,tier),col,lab in [(("CEPALL_PLUS","SAT"),"#1f77b4","Cepheids SAT (n=46)"),(("RRall","HEADLINE"),"gray","RR Lyrae control (n=367)")]:
    b=bn[(bn["sample"]==sample)&(bn.tier==tier)&(bn.kind=="abs_pred_exp")]
    xs=np.array([centers[v] for v in b.bin]); ys=b.med_abs_dD21.values
    ax.plot(xs,ys,"o-",color=col,lw=1.6,ms=6,label=lab)
    for xi,yi,ni in zip(xs,ys,b.n.values):
        ax.annotate(f"n={int(ni)}",(xi,yi),fontsize=7,color=col,xytext=(2,5),textcoords="offset points")
ax.axhspan(0.008,0.020,color="orange",alpha=0.25,label="field |D21| scale (~MAD 0.011-0.027)")
ax.set_xlabel("|predicted Dmag| bin centre (I scale)"); ax.set_ylabel("median |observed D21| (mag)")
ax.set_title("Binned amplitude vs prediction"); ax.legend(fontsize=7.5)
ax2=axes[1]
try:
    v=pd.read_csv(f"{W}/vmc_matched.csv"); vs=v[v.tier=="SAT"]
    bins=[(0,0.33),(0.33,0.66),(0.66,1.01)]; xs=[]; ys=[]
    for lo,hi in bins:
        m=(vs.sfac.values>=lo)&(vs.sfac.values<hi)
        if m.sum(): xs.append((lo+hi)/2); ys.append(np.median(np.abs(vs.dD21.values[m])))
        ax2.annotate(f"n={int(m.sum())}",((lo+hi)/2,np.median(np.abs(vs.dD21.values[m])) if m.sum() else 0),fontsize=7,xytext=(2,5),textcoords="offset points")
    ax2.plot(xs,ys,"s-",color="#2ca02c",lw=1.6,ms=6,label="VMC SAT, T0-free |sin(pi dphi)| bins")
    ax2.set_xlabel("|sin(pi * delta-phase)| bin centre"); ax2.set_ylabel("median |observed D21| (mag)")
    ax2.set_title("VMC T0-free phase-separation test",fontsize=11)
    ax2.legend(fontsize=7.5)
except Exception as ex:
    ax2.text(0.5,0.5,f"VMC panel failed: {ex}",ha="center")
fig.tight_layout(); f2=f"{FIG}/binned_controls.png"; fig.savefig(f2); plt.close(fig)

from PIL import Image
for f in [f1,f2]:
    im=np.asarray(Image.open(f)); print(f, im.shape, "bytes", os.path.getsize(f), "pixel_std", float(im.std()))
print("DONE figs")
