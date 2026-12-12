import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, json
OUT="work/muse_activeast"
M=pd.read_csv(f"{OUT}/measurements_cat.csv")
S=pd.read_csv(f"{OUT}/sample.csv")
L=[]
def P(s): print(s,flush=True); L.append(s)
def agg(g, which):
    col=which+"_excess"; scol=which+"_excess_sig"
    gg=g[np.isfinite(g[col])&np.isfinite(g[scol])&(g[scol]>0)]
    if len(gg)==0: return dict(n=0,mean=np.nan,sig=np.nan,z=np.nan,n2=0,n1=0,lim3=np.nan)
    w=1.0/gg[scol].values**2; mu=float(np.average(gg[col].values,weights=w)); sig=float(1/math.sqrt(w.sum())) if False else float(np.sqrt(1.0/w.sum()))
    z=gg[which+"_z"].values
    return dict(n=int(len(gg)),mean=mu,sig=sig,z=float(mu/sig) if sig>0 else np.nan,
                n2=int((z>=2).sum()),n1=int((z>=1).sum()),lim3=float(mu+3*sig),
                med=float(np.median(gg[col].values)),maxz=float(np.max(z)))
import math
rows=[]
for oid,g in M.groupby("object"):
    tier=g.tier.iloc[0] if "tier" in g else ""
    a16=agg(g,"G16"); a84=agg(g,"G84")
    # primary: G16 if >=2 exposures else G84 (documented in RULES amendment)
    prim=a16 if a16["n"]>=2 else a84; prim_name="G16" if a16["n"]>=2 else "G84"
    sn_ok = (g.aper04_sn>=3).mean() if "aper04_sn" in g else np.nan
    s1 = bool(np.isfinite(prim["mean"]) and prim["mean"]>=0.20 and prim["z"]>=5)
    s2 = bool(prim["n2"]>=2 or (prim["n2"]>=1 and prim["n1"]>=2))
    # frozen S2 literal: >=2 at >=+2sig, OR one >=5sig with second >=+1sig
    zvals=sorted(g[prim_name+"_z"].dropna().values,reverse=True) if prim_name+"_z" in g else []
    s2 = bool((len(zvals)>=2 and zvals[0]>=2 and zvals[1]>=2) or (len(zvals)>=2 and zvals[0]>=5 and zvals[1]>=1))
    s3 = bool(sn_ok>=0.5) if np.isfinite(sn_ok) else False
    rows.append(dict(object=oid,tier=tier,n_det=len(g),n_match=int((g.match_ok==1).sum()),
        n_g84only=int(g.g84_only.fillna(0).sum()) if "g84_only" in g else 0,
        prim=prim_name,prim_n=prim["n"],prim_mean=prim["mean"],prim_sig=prim["sig"],prim_z=prim["z"],prim_lim3=prim["lim3"],
        G16_mean=a16["mean"],G16_sig=a16["sig"],G16_z=a16["z"],G16_lim3=a16["lim3"],G16_n=a16["n"],
        G84_mean=a84["mean"],G84_sig=a84["sig"],G84_z=a84["z"],G84_lim3=a84["lim3"],G84_n=a84["n"],
        n_z_ge2=prim["n2"],aper04_sn_frac_ge3=float(sn_ok) if np.isfinite(sn_ok) else np.nan,
        S1=s1,S2=s2,S3=s3,screen_pass=bool(s1 and s2 and s3),
        median_psf_flux=float(np.nanmedian(g.psf_flux)) if "psf_flux" in g else np.nan,
        median_aper04=float(np.nanmedian(g.aper04)) if "aper04" in g else np.nan,
        rate_arcsec_h=float(np.nanmedian(g.rate_arcsec_h)) if "rate_arcsec_h" in g else np.nan,
        mean_ra=float(np.nanmedian(S[S.object==oid].ra)) if np.isfinite(S[S.object==oid].ra).any() else np.nan,
        mean_dec=float(np.nanmedian(S[S.object==oid].dec)) if np.isfinite(S[S.object==oid].dec).any() else np.nan))
A=pd.DataFrame(rows).sort_values("prim_z",ascending=False)
A.to_csv(f"{OUT}/object_aggregate.csv",index=False)
P(A[["object","tier","n_det","n_match","prim","prim_n","prim_mean","prim_sig","prim_z","prim_lim3","G84_mean","G84_z","screen_pass"]].to_string(index=False))
P(f"SCREEN PASSERS: {sorted(A[A.screen_pass].object.tolist())}")
# control-star false flag rates (subsample, leave-in median approx)
try:
    cz=pd.read_csv(f"{OUT}/control_z_subsample.csv")
    for w_,gg in cz.groupby("which"):
        P(f"control z {w_}: n={len(gg)} frac>=3 {(gg.z_ctrl>=3).mean():.4f} frac>=5 {(gg.z_ctrl>=5).mean():.4f} frac<=-3 {(gg.z_ctrl<=-3).mean():.4f}")
except Exception as e: P(f"control z read fail: {e}")
# matched fraction
P(f"measurements rows={len(M)} matched={int((M.match_ok==1).sum())} unmatched={int((M.match_ok!=1).sum())}")
P(f"g84_only exposures={int(M.g84_only.fillna(0).sum()) if 'g84_only' in M else 'n/a'}")
open(f"{OUT}/aggregate_summary.txt","w").write("\n".join(L)+"\n")
