import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S=pd.read_csv("work/muse_satellitehosts/results/summary_all.csv")
FB=pd.read_csv("work/muse_satellitehosts/results/offsets_fallback_summary.csv")
INJ=pd.read_csv("work/muse_satellitehosts/results/injection.csv")
rec={}
for _,r in INJ[(INJ.tier=="E")&INJ.magbin.isna()].iterrows():
    rec[r.target]=float(r.rec_inwin_frac)
rows=[]
for _,s in S.iterrows():
    name=s.target
    fb=FB[FB.target==name]
    d=dict(target=name,dist_mpc=s.dist_mpc,DM=s.DM,searched_kpc=s.searched_kpc,cov_P=s.cov_P,cov_A=s.cov_A,A_valid=int(s.A_valid),
           n_tierE_P=int(s.n_tierE_P),n_tierE_A=int(s.n_tierE_A),expected_E=s.expected_E,excess_E=s.excess_E,sigma_E=s.sigma_E,nsig_E=s.nsig_E,
           excess_bright=s.excess_bright,nsig_bright=s.nsig_bright,excess_M=s.excess_M,sigma_M=s.sigma_M,
           offset_n=int(s.offset_n),recovery_E=rec.get(name,np.nan),
           fb_offset_n=int(fb.fb_offset_n.iloc[0]) if len(fb) else 0,fb_offset_mean=float(fb.fb_offset_mean.iloc[0]) if len(fb) else np.nan,
           fb_offset_sd=float(fb.fb_offset_sd.iloc[0]) if len(fb) else np.nan,fb_real_corr=float(fb.real_corr_Q.iloc[0]) if len(fb) else np.nan,
           pr619_in_sample=int(s.pr619_in_sample) if pd.notna(s.get("pr619_in_sample",np.nan)) else 0,
           pr619_tierE=int(s.pr619_tierE) if pd.notna(s.get("pr619_tierE",np.nan)) else 0,
           pr619_r_kpc=s.pr619_r_kpc if "pr619_r_kpc" in s else np.nan)
    if int(s.A_valid)==1 and pd.notna(s.excess_E):
        sig=float(s.sigma_E)
        d["limit95_box_covered"]=float(max(float(s.excess_E),0)+1.645*sig)
        d["limit95_box_extrapolated"]=d["limit95_box_covered"]/float(s.cov_P) if s.cov_P>0 else np.nan
        rv=rec.get(name,np.nan)
        d["limit95_corr_covered"]=d["limit95_box_covered"]/rv if rv and rv>=0.02 else np.nan
    else:
        d["limit95_box_covered"]=np.nan; d["limit95_box_extrapolated"]=np.nan; d["limit95_corr_covered"]=np.nan
    rows.append(d)
L=pd.DataFrame(rows)
try:
    B=pd.read_csv("work/muse_satellitehosts/results/NGC1433_bins.csv")
    def getbin(lab,col):
        return float(B[B.bin==lab][col].iloc[0])
    n_sig=getbin("25-50kpc","n_tierE"); f_sig=getbin("25-50kpc","covfrac")
    n_ctl=getbin("50-100kpc","n_tierE"); f_ctl=getbin("50-100kpc","covfrac")
    A_sig=np.pi*(50**2-25**2)*f_sig; A_ctl=np.pi*(100**2-50**2)*f_ctl
    scale=A_sig/A_ctl; exp=n_ctl*scale; exc=n_sig-exp; sig=np.sqrt(n_sig+scale**2*n_ctl)
    lim=max(exc,0)+1.645*sig
    print(f"NGC1433 adjacent-diag 25-50 vs 50-100: n={n_sig:.0f} ctl={n_ctl:.0f} scale={scale:.3f} exp={exp:.1f} exc={exc:.1f} sig={sig:.1f} lim95cov={lim:.1f}")
    L.loc[L.target=="NGC1433","adj_excess"]=exc; L.loc[L.target=="NGC1433","adj_sigma"]=sig
    L.loc[L.target=="NGC1433","adj_lim95_covered_25_50"]=lim
    L.loc[L.target=="NGC1433","adj_n_sig"]=n_sig; L.loc[L.target=="NGC1433","adj_n_ctl"]=n_ctl
except Exception as e:
    print("adj diag failed",repr(e))
L.to_csv("work/muse_satellitehosts/results/limits.csv",index=False)
print(L.to_string())
fig,axes=plt.subplots(1,4,figsize=(14,3.6))
for ax,name in zip(axes,["NGC1433","NGC3213","NGC7145","PGC028923"]):
    B=pd.read_csv(f"work/muse_satellitehosts/results/{name}_bins.csv")
    labs=B.bin.values; exc=B.excess_E.values
    x=[]; y=[]; yerr=[]
    for i in range(len(labs)):
        if np.isfinite(exc[i]):
            x.append(i); y.append(exc[i]); yerr.append(np.sqrt(max(B.n_tierE.values[i],1)))
    ax.errorbar(x,y,yerr=yerr,fmt="o",color="#257de0",ecolor="#257de0",capsize=2)
    ax.axhline(0,color="k",lw=1)
    ax.set_xticks(range(len(labs))); ax.set_xticklabels(labs,rotation=45,fontsize=7)
    srow=S[S.target==name].iloc[0]
    ax.set_title(f"{name} TierE excess vs A\ncovP={float(srow.cov_P):.2f} searched={int(srow.searched_kpc)}kpc",fontsize=9)
    ax.grid(alpha=0.3)
axes[0].set_ylabel("Excess (bin count minus A-scaled expected)")
axes[0].text(0.05,0.05,"A uncovered:\nno valid excess",transform=axes[0].transAxes,fontsize=8)
fig.suptitle("Satellitehosts TierE extended-galaxy excess per  bins vs 175-275 kpc annulus (error bars sqrt(N_bin), indicative)")
fig.tight_layout()
fig.savefig("work/muse_satellitehosts/results/radial_excess.png",dpi=130,bbox_inches="tight")
print("saved radial_excess.png")
