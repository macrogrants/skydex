import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="."; SRC=f"{ROOT}/work/muse_deepvar/results"; OUT=f"{ROOT}/work/muse_transits/results"
real=pd.read_csv(f"{OUT}/bls_real.csv"); vet=pd.read_csv(f"{OUT}/vet.csv")
cand=vet[vet.claim_ready==1].sort_values("snr_pow",ascending=False)
lc=pd.read_parquet(f"{SRC}/lightcurves.parquet")
off=pd.read_csv(f"{SRC}/ensemble_offsets.csv"); corr={(r.date,r.filt):(r.offset if abs(r.offset)>=0.02 else 0.0) for r in off.itertuples()}
lc["c"]=[corr.get((d,f),0.0) for d,f in zip(lc.date.values,lc.filt.values)]
lc["fluxc"]=lc.flux.values/(1+lc.c.values); lc["errc"]=lc.err.values/(1+lc.c.values)
med=lc.groupby(["rid","filt"],observed=True)["fluxc"].transform("median")
lc["y"]=lc.fluxc.values/med.values-1; lc["dy"]=lc.errc.values/med.values
jit=pd.read_csv(f"{SRC}/jitter.csv").set_index("filt")["jitter"].to_dict()
lc["dyt"]=np.sqrt(lc.dy.values**2+np.array([jit[x] for x in lc.filt.values])**2)
groups=dict(tuple(lc.groupby("rid",observed=True)))
fig,axes=plt.subplots(len(cand),2,figsize=(10,3.0*len(cand)),squeeze=False)
for i,r in enumerate(cand.itertuples()):
    b=real[real.rid==r.rid].iloc[0]; g=groups[int(r.rid)]
    ph=((g.mjd.values-float(b.transit_time))%float(b.P_best))/float(b.P_best); ph=np.where(ph>0.5,ph-1,ph)
    for ax in axes[i]:
        ax.errorbar(ph,g.y.values,yerr=g.dyt.values,fmt=".",ms=4,alpha=0.7)
        cin=((g.mjd.values-float(b.transit_time)+0.5*float(b.P_best))%float(b.P_best))-0.5*float(b.P_best)
        ax.errorbar(ph[np.abs(cin)<=0.5*float(b.duration)],g.y.values[np.abs(cin)<=0.5*float(b.duration)],yerr=g.dyt.values[np.abs(cin)<=0.5*float(b.duration)],fmt="x",color="red",ms=6)
        half=float(b.duration)/float(b.P_best)/2; ax.axvspan(-half,half,color="red",alpha=0.12)
        ax.axhline(0,color="k",lw=0.6); ax.axhline(-float(b.depth),color="r",lw=0.8)
    axes[i][0].set_xlim(-0.5,0.5); axes[i][0].set_title(f"rid {int(r.rid)} P={b.P_best:.4f}d depth={b.depth:.4f} SNR={b.snr_pow:.1f} dur={b.duration:.2f}d")
    axes[i][1].set_xlim(-3*half,3*half); axes[i][0].set_ylabel("y frac")
fig.tight_layout(); fig.savefig(f"{ROOT}/work/muse_transits/figs/folded_candidates.png",dpi=80); plt.close(fig)
print("done", len(cand))
