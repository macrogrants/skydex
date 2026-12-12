import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
MB={"NGC1433":-19.06,"NGC3213":-17.728,"NGC7145":-20.037,"PGC028923":-17.594}
S=pd.concat([pd.read_csv(f"work/muse_gc/results/{n}_summary.csv") for n in ["NGC1433","NGC3213","NGC7145","PGC028923"]],ignore_index=True)
S.to_csv("work/muse_gc/results/summary_all.csv",index=False)
I=pd.read_csv("work/muse_gc/results/injection_summary.csv").set_index("target")
rows=[]
for _,r in S.iterrows():
    scale=r.expected/r.n_annulus if r.n_annulus else np.nan
    sig=np.sqrt(r.n_primary+scale**2*r.n_annulus)
    sigc=max(sig, r.offset_sd if np.isfinite(r.offset_sd) else 0)
    rec=float(I.loc[r.target,"recovery_window"]); cov=r.frac_primary
    denom=rec*cov*0.789
    n95=(max(r.excess,0)+1.645*sigc)/denom
    sn95=n95*10**(0.4*(MB[r.target]+15))
    # sensitivity (excess=0) also
    rows.append(dict(target=r.target,dist_mpc=r.dist_mpc,peak=r.peak,n_primary=int(r.n_primary),expected=float(r.expected),
      excess=float(r.excess),sigma_pois=float(sig),offset_sd=float(r.offset_sd) if np.isfinite(r.offset_sd) else np.nan,
      sigma_cons=float(sigc),recovery_window=rec,coverage_primary=float(cov),
      N_GC_2_35kpc_95pct=float(n95),SN_2_35kpc_95pct=float(sn95)))
    print(rows[-1])
L=pd.DataFrame(rows); L.to_csv("work/muse_gc/results/limits.csv",index=False)
# figure: magnitude-profile excess per target (from mag_profile 1-mag bins peak-2..peak+3 only)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig,axes=plt.subplots(2,2,figsize=(10,7))
for ax,(name,g) in zip(axes.ravel(),[("NGC1433",None),("NGC3213",None),("NGC7145",None),("PGC028923",None)]):
    P=pd.read_csv(f"work/muse_gc/results/{name}_mag_profile.csv")
    peak=float(S[S.target==name].peak.iloc[0])
    P=P[(P.mag_lo>=peak-2.01)&(P.mag_hi<=peak+3.01)]
    x=(P.mag_lo+P.mag_hi)/2-peak
    y=P.excess.values; e=np.abs(y/np.where(P.sigma.values!=0,P.sigma.values,np.nan))
    ax.errorbar(x,y,yerr=e,fmt="o",ms=5,capsize=3)
    ax.axhline(0,color="k",lw=0.8); ax.axvline(0,color="k",lw=0.6,ls="--")
    ax.set_xlabel("F158 mag - GCLF peak (mag)"); ax.set_ylabel("excess in 2-35 kpc")
    ax.set_title(name,fontsize=10)
fig.tight_layout(); fig.savefig("work/muse_gc/results/mag_profile_excess.png",dpi=110)
print("fig bytes",os.path.getsize("work/muse_gc/results/mag_profile_excess.png"))
