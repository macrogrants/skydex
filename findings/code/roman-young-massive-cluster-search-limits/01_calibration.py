import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
TARGETS=["NGC1433","NGC3213","NGC7145","PGC028923"]
os.makedirs("work/muse_ymclusters/results",exist_ok=True)
allerr=[]
for name in TARGETS:
    M=pd.read_parquet(f"work/muse_gc/sample/{name}_matched.parquet")
    lines=[f"CALIBRATION {name} (no YMC-box counts computed here)"]
    b=M[(M.mag_158>=17.5)&(M.mag_158<=21.0)&(M.sn_158>=20)]
    lines.append(f"bright sample n={len(b)}")
    for suf in ["158","062","106","129","184"]:
        if f"fluxfrac_radius_50_{suf}" in b:
            v=b[f"fluxfrac_radius_50_{suf}"].dropna().values
            if len(v)>10:
                lines.append(f" r50_{suf}: median={np.median(v):.4f} p5={np.percentile(v,5):.4f} p16={np.percentile(v,16):.4f} p84={np.percentile(v,84):.4f} p95={np.percentile(v,95):.4f}")
            v2=b[f"ellipticity_{suf}"].dropna().values
            if len(v2)>10:
                lines.append(f" ell_{suf}: median={np.median(v2):.3f} p84={np.percentile(v2,84):.3f} p95={np.percentile(v2,95):.3f}")
            if f"is_extended_{suf}" in b and b[f"is_extended_{suf}"].notna().sum()>10:
                lines.append(f" is_extended_frac_{suf}={b[f'is_extended_{suf}'].mean():.3f}")
    # point-locus subset: r50_158 in [0.10,0.18] bright -> stellar locus stats
    p=b[(b.fluxfrac_radius_50_158>=0.08)&(b.fluxfrac_radius_50_158<=0.18)]
    if len(p)>20:
        lines.append(f" point-locus subset n={len(p)} r50_158 median={p.fluxfrac_radius_50_158.median():.4f} sd={p.fluxfrac_radius_50_158.std():.4f} r50_062 median={p.fluxfrac_radius_50_062.median():.4f} sd={p.fluxfrac_radius_50_062.std():.4f} ell158 median={p.ellipticity_158.median():.3f} p84={p.ellipticity_158.quantile(0.84):.3f}")
    for suf in ["158","062"]:
        fc=f"aper02_flux_{suf}"; ec=f"aper02_flux_err_{suf}"
        sub=M[np.isfinite(M[fc])&(M[fc]>0)&np.isfinite(M[ec])]
        bins=np.array([0,10,30,100,300,1000,3000,10000,1e9])
        for lo,hi in zip(bins[:-1],bins[1:]):
            s=sub[(sub[fc]>=lo)&(sub[fc]<hi)]
            if len(s)>20:
                allerr.append(dict(target=name,filt=suf,lo=lo,hi=hi,n=len(s),median_err=float(np.median(s[ec]))))
    txt="\n".join(lines)+"\n"; print(txt,flush=True)
    open(f"work/muse_ymclusters/results/{name}_calibration.txt","w").write(txt)
pd.DataFrame(allerr).to_csv("work/muse_ymclusters/results/err_vs_flux.csv",index=False)
print("done calibration (no YMC counts)")
