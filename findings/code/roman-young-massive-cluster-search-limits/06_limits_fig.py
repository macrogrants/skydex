import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S=pd.read_csv("work/muse_ymclusters/results/summary_all.csv").set_index("target")
INJ=pd.read_csv("work/muse_ymclusters/results/injection.csv")
ORDER=["NGC1433","NGC3213","NGC7145","PGC028923"]
def rec_inbox(name,hl):
    t=INJ[(INJ.target==name)&(INJ.hl_pc==hl)&(INJ.frac_mag_inbox.notna())]
    return float(t.rec_inbox.iloc[0]) if len(t) else np.nan
rows=[]
for n in ORDER:
    s=S.loc[n]
    sig_p=s.sigma_tierA
    sig_cons=sig_p
    if int(s.offset_n)>=8 and np.isfinite(s.offset_sd):
        sig_off_covered=float(s.offset_sd)*float(s.f_disc)  # offset sd is for coverage-corrected (full-disc) counts; scale back to covered disc
        sig_cons=max(sig_p,sig_off_covered)
    exc=float(s.excess_tierA); n_in=float(s.n_tierA_disc)
    r5=rec_inbox(n,5.0); r3=rec_inbox(n,3.0); r10=rec_inbox(n,10.0)
    def lim(rec,cov,ex=0.0,sg=None):
        if not (rec>=0.02 and cov>0): return np.nan
        return (max(exc+ex,0)+1.645*(sg if sg else sig_cons))/(rec*cov)
    # TierB sigma/excess from excess csv (row 2 = TierB)
    EB=pd.read_csv(f"work/muse_ymclusters/results/{n}_excess.csv")
    excB=float(EB.iloc[1]["excess"]); sigB=float(EB.iloc[1]["sigma"])
    recB=float(INJ[(INJ.target==n)&(INJ.hl_pc==5.0)&(INJ.frac_mag_inbox.notna())].rec_tierB_inbox.iloc[0]) if "rec_tierB_inbox" in INJ and len(INJ[(INJ.target==n)&(INJ.hl_pc==5.0)&(INJ.frac_mag_inbox.notna())]) else np.nan
    crit_i = bool(s.nsig_tierA>=5)
    crit_ii = bool(s.nsig_brightcore>=3)
    crit_iii = bool(int(s.offset_n)>=8 and np.isfinite(s.real_corr) and s.real_corr > s.offset_mean+3*s.offset_sd)
    rows.append(dict(target=n,n_disc=n_in,n_ann=float(s.n_tierA_ann),expected=float(s.n_tierA_ann*s.n_disc/max(s.n_tierA_disc,1) if False else 0),
        excess=exc,sigma_pois=float(sig_p),sigma_cons=float(sig_cons),nsig=float(s.nsig_tierA),
        excess_bright=float(s.excess_brightcore),nsig_bright=float(s.nsig_brightcore),
        n_tierB_disc=float(s.n_tierB_disc),excess_tierB=float(s.excess_tierB),
        f_disc=float(s.f_disc),f_ann=float(s.f_ann),
        rec_hl3=r3,rec_hl5=r5,rec_hl10=r10,
        N95_covered_hl5=lim(r5,1.0),N95_extrap_hl5=lim(r5,min(float(s.f_disc),1.0)),
        N95_extrap_hl3=lim(r3,min(float(s.f_disc),1.0)),N95_extrap_hl10=lim(r10,min(float(s.f_disc),1.0)),
        rec_tierB_hl5=recB,excess_tierB2=excB,sigma_tierB=sigB,
        N95_tierB_hl5_extrap=lim(recB,min(float(s.f_disc),1.0),ex=excB-exc,sg=sigB) if np.isfinite(recB) else np.nan,
        offset_n=int(s.offset_n),offset_mean=float(s.offset_mean),offset_sd=float(s.offset_sd),real_corr=float(s.real_corr),
        crit_i=crit_i,crit_ii=crit_ii,crit_iii=crit_iii,passed_all=bool(crit_i and crit_ii and crit_iii),
        pos_known=int(s.pos_known),pos_tierA=int(s.pos_tierA),pos_tierB=int(s.pos_tierB),
        scramble_mean=float(s.scramble_mean),excess_bright_side=float(s.excess_bright_side),excess_faint_side=float(s.excess_faint_side)))
L=pd.DataFrame(rows)
# expected from annulus: recompute via excess csv
for i,n in enumerate(ORDER):
    E=pd.read_csv(f"work/muse_ymclusters/results/{n}_excess.csv")
    L.loc[L.target==n,"expected"]=float(E.iloc[0]["expected"])
L.to_csv("work/muse_ymclusters/results/limits.csv",index=False)
print(L.to_string(index=False))
# figure: radial TierA excess per bin, and disc excess summary
fig,axes=plt.subplots(1,2,figsize=(9,3.6))
for ax,n,col in zip([axes[0]]*4,ORDER,["#257de0","#f47230","#2aa56b","#8e44ad"]):
    B=pd.read_csv(f"work/muse_ymclusters/results/{n}_bins.csv")
    B=B[B.bin.isin(["1-5kpc","5-10kpc","10-20kpc","20-30kpc"])]
    x=[3,7.5,15,25][:len(B)]
    ax.errorbar(x,B.excess,yerr=B.sigma_pool,marker="o",capsize=3,label=n,color=col)
axes[0].axhline(0,color="k",lw=0.8); axes[0].set_xlabel("radius (kpc)"); axes[0].set_ylabel("Tier A excess vs 30-60 kpc annulus")
axes[0].set_title("Radial Tier-A excess (disc bins)"); axes[0].legend(fontsize=8); axes[0].grid(alpha=0.3)
x=np.arange(len(ORDER))
axes[1].bar(x,L.excess,yerr=L.sigma_pois,color=["#257de0","#f47230","#2aa56b","#8e44ad"],capsize=4)
axes[1].axhline(0,color="k"); axes[1].set_xticks(x); axes[1].set_xticklabels(ORDER,rotation=20,fontsize=8)
axes[1].set_ylabel("Tier A disc (1-20 kpc) excess"); axes[1].set_title("Disc excess vs annulus control"); axes[1].grid(alpha=0.3)
fig.tight_layout(); fig.savefig("work/muse_ymclusters/results/ymc_radial_excess.png",dpi=110,bbox_inches="tight")
print("saved limits.csv + figure", os.path.getsize("work/muse_ymclusters/results/ymc_radial_excess.png"))
