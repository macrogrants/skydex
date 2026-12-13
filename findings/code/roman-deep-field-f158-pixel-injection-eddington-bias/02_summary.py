import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, glob
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

def ab(f): return np.where(np.asarray(f)>0, 31.4-2.5*np.log10(np.where(np.asarray(f)>0,f,np.nan)), np.nan)
files=sorted(glob.glob("work/muse_eddington/results/inj_*.csv"))
assert files, "no injection files"
D=pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
D["prog"]=D.prog.astype(str)
print("total injections",len(D)); print(D.groupby(["tier","prog"]).size().to_string())
D["m_obs_t"]=ab(D.templ_flux.values); D["m_obs_a"]=ab(D.aper_flux.values)
D["dmag_t"]=D.m_obs_t-D.mag_true; D["dmag_a"]=D.m_obs_a-D.mag_true
D["fratio_t"]=D.templ_flux/D.flux_true_njy; D["fratio_a"]=D.aper_flux/D.flux_true_njy
D["clean"]=D.ctrl_snr_assigned<3

def agg(g):
    rec=g[g.rec_primary==1]
    def med(s): return float(np.nanmedian(s)) if len(s) and np.isfinite(s).any() else np.nan
    return pd.Series(dict(
        n_inj=len(g), n_rec=len(rec),
        frac=len(rec)/len(g) if len(g) else np.nan,
        frac_err=float(np.sqrt(max(len(rec)/len(g)*(1-len(rec)/len(g)),0)/len(g))) if len(g) else np.nan,
        frac_clean=float(g[g.clean].rec_primary.mean()) if g.clean.sum() else np.nan,
        n_clean=int(g.clean.sum()),
        frac_peak=float(g.rec_peak.mean()) if len(g) else np.nan,
        dmag_t_med_rec=med(rec.dmag_t.values), dmag_t_mean_rec=float(np.nanmean(rec.dmag_t.values)) if len(rec) else np.nan,
        dmag_t_p16=float(np.nanpercentile(rec.dmag_t.values,16)) if len(rec)>=3 else np.nan,
        dmag_t_p84=float(np.nanpercentile(rec.dmag_t.values,84)) if len(rec)>=3 else np.nan,
        fratio_t_med_rec=med(rec.fratio_t.values),
        dmag_t_med_all=med(g.dmag_t.values),
        dmag_a_med_rec=med(rec.dmag_a.values),
        fratio_a_med_rec=med(rec.fratio_a.values),
    ))
S=D.groupby(["tier","prog","profile","mag_true"]).apply(agg).reset_index()
S.to_csv("work/muse_eddington/results/summary_recovery_bias.csv",index=False)
print(S.to_string(index=False))

# observed-mag binned bias (recovered, point+all profiles separately)
# Amendment A2 (2026-12-12): add aperture-estimator rows (estimator column).
rows=[]
for (tier,prog),g in D.groupby(["tier","prog"]):
    r=g[g.rec_primary==1].copy()
    for est,mobs,dm,fr in [("template",r.m_obs_t.values,r.dmag_t.values,r.fratio_t.values),
                           ("aperture",r.m_obs_a.values,r.dmag_a.values,r.fratio_a.values)]:
        rr=r.copy(); rr["mobs_bin"]=np.floor(mobs*2)/2+0.25; rr["_dm"]=dm; rr["_fr"]=fr
        for (prof,mb),h in rr.groupby(["profile","mobs_bin"]):
            if len(h)>=5:
                rows.append(dict(tier=tier,prog=prog,profile=prof,estimator=est,m_obs_bin=float(mb),n=len(h),
                                 dmag_med=float(np.median(h._dm.values)),fratio_med=float(np.median(h._fr.values))))
O=pd.DataFrame(rows); O.to_csv("work/muse_eddington/results/summary_bias_obs_mag.csv",index=False)
print(O.to_string(index=False))

# controls
rows=[]
for (tier,prog,prof),g in D.groupby(["tier","prog","profile"]):
    rows.append(dict(tier=tier,prog=prog,profile=prof,n=len(g),
        ctrl_false_templ=float((g[f"ctrl_snr_{prof}"]>=5).mean()),
        ctrl_false_peak=float((g[f"ctrl_peaksnr_{prof}"]>=5).mean()),
        ctrl_flux_med=float(np.median(g[f"ctrl_flux_{prof}"])),
        ctrl_snr_med=float(np.median(g[f"ctrl_snr_{prof}"])),
        frac_ctrl_snr_ge3=float((g[f"ctrl_snr_{prof}"]>=3).mean())))
C=pd.DataFrame(rows); C.to_csv("work/muse_eddington/results/summary_control.csv",index=False)
print(C.to_string(index=False))

# figures
COLORS={"point":"#257de0","mid":"#e07b24","large":"#2ca02c"}
progs=["1049","1062","1084"]; tiers=["L2","L3"]
fig,axes=plt.subplots(2,3,figsize=(11,6.2),sharex=False,sharey=True)
for i,tier in enumerate(tiers):
    for j,prog in enumerate(progs):
        ax=axes[i,j]; s=S[(S.tier==tier)&(S.prog==str(prog))]
        assert len(s), (tier,prog)
        for prof in ["point","mid","large"]:
            h=s[s.profile==prof]
            ax.errorbar(h.mag_true,h.frac,yerr=h.frac_err,marker="o",ms=4,lw=1.4,color=COLORS[prof],label=prof)
        ax.axhline(0.5,color="k",lw=0.7,ls="--"); ax.set_ylim(-0.05,1.08)
        ax.set_title(f"{tier} prog {prog}"); ax.grid(alpha=0.3)
        if i==1: ax.set_xlabel("injected AB mag (F158)")
        if j==0: ax.set_ylabel("forced recovery (template SNR>=5)")
axes[0,2].legend(fontsize=8,title="profile")
fig.suptitle("muse_eddington: stamp forced recovery vs injected magnitude"); fig.tight_layout()
fig.savefig("work/muse_eddington/figs/recovery.png",dpi=130); plt.close(fig)

fig,axes=plt.subplots(2,3,figsize=(11,6.2),sharex=False,sharey=True)
for i,tier in enumerate(tiers):
    for j,prog in enumerate(progs):
        ax=axes[i,j]; s=S[(S.tier==tier)&(S.prog==str(prog))]
        for prof in ["point","mid","large"]:
            h=s[s.profile==prof]
            ax.plot(h.mag_true,h.dmag_t_med_rec,marker="o",ms=4,lw=1.4,color=COLORS[prof],label=prof+" recovered")
            ax.plot(h.mag_true,h.dmag_t_med_all,marker="s",ms=3,lw=1,ls="--",color=COLORS[prof],label=prof+" all")
        ax.axhline(0,color="k",lw=0.8); ax.set_title(f"{tier} prog {prog}")
        ax.grid(alpha=0.3); ax.set_ylim(-0.9,0.45)
        if i==1: ax.set_xlabel("injected AB mag")
        if j==0: ax.set_ylabel("median (m_obs - m_true), template")
axes[0,2].legend(fontsize=7)
fig.suptitle("Eddington/flux bias: recovered (solid) vs unconditional (dashed)"); fig.tight_layout()
fig.savefig("work/muse_eddington/figs/bias.png",dpi=130); plt.close(fig)

fig,axes=plt.subplots(1,3,figsize=(11,3.6),sharey=True)
for ax,prog in zip(axes,progs):
    for i,tier in enumerate(tiers):
        h=O[(O.prog==str(prog))&(O.profile=="point")&(O.tier==tier)&(O.estimator=="aperture")]
        if len(h): ax.plot(h.m_obs_bin,h.dmag_med,marker="o",ms=4,lw=1.4,label=tier)
    ax.axhline(0,color="k",lw=0.8); ax.grid(alpha=0.3); ax.set_title(f"prog {prog} point")
    ax.set_xlabel("observed AB mag bin centre"); ax.legend(fontsize=8)
axes[0].set_ylabel("median (m_obs-m_true), recovered, aperture flux")
fig.suptitle("Bias binned by observed magnitude, aperture estimator (point profile)"); fig.tight_layout()
fig.savefig("work/muse_eddington/figs/bias_obsmag.png",dpi=130); plt.close(fig)
print("figs written")
