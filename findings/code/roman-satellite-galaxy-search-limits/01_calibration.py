import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
TARGETS=["NGC1433","NGC3213","NGC7145","PGC028923"]
os.makedirs("work/muse_satellitehosts/results",exist_ok=True)
allerr=[]
for name in TARGETS:
    M=pd.read_parquet(f"work/muse_gc_outer/sample/{name}_matched.parquet")
    lines=[f"CALIBRATION {name} gc_outer matched sample (no satellite-box radial counts here)",
           f"rows={len(M)} max_sep_arcsec={M.sep_arcsec.max():.1f} (sample geometry only)"]
    b=M[(M.mag_158>=17.5)&(M.mag_158<=21.0)&(M.sn_158>=20)]
    lines.append(f"bright sample n={len(b)}")
    for suf in ["158","062"]:
        col=f"fluxfrac_radius_50_{suf}"
        v=b[col].dropna().values
        if len(v)>10:
            lines.append(f" r50_{suf}: median={np.median(v):.4f} p5={np.percentile(v,5):.4f} p16={np.percentile(v,16):.4f} p84={np.percentile(v,84):.4f} p95={np.percentile(v,95):.4f} p99={np.percentile(v,99):.4f}")
        col2=f"ellipticity_{suf}"
        v2=b[col2].dropna().values
        if len(v2)>10:
            lines.append(f" ell_{suf}: median={np.median(v2):.3f} p84={np.percentile(v2,84):.3f} p95={np.percentile(v2,95):.3f}")
        col3=f"is_extended_{suf}"
        lines.append(f" is_extended_frac_{suf}={b[col3].mean():.3f}")
    p=b[(b.fluxfrac_radius_50_158>=0.08)&(b.fluxfrac_radius_50_158<=0.18)]
    if len(p)>20:
        lines.append(f" point-locus subset n={len(p)} r50_158 median={p.fluxfrac_radius_50_158.median():.4f} sd={p.fluxfrac_radius_50_158.std():.4f} r50_062 median={p.fluxfrac_radius_50_062.median():.4f} sd={p.fluxfrac_radius_50_062.std():.4f} ell158 median={p.ellipticity_158.median():.3f} p84={p.ellipticity_158.quantile(0.84):.3f} ise158mean={p.is_extended_158.mean():.3f}")
    for lo,hi in [(0.18,0.25),(0.25,0.45),(0.45,3.0),(3.0,1e9)]:
        s=b[(b.fluxfrac_radius_50_158>lo)&(b.fluxfrac_radius_50_158<=hi)]
        lines.append(f" bright r50_158 ({lo},{hi}] n={len(s)} ise158frac={s.is_extended_158.mean() if len(s) else float('nan'):.3f}")
    for suf in ["158","062"]:
        fc=f"aper02_flux_{suf}"; ec=f"aper02_flux_err_{suf}"
        sub=M[np.isfinite(M[fc])&(M[fc]>0)&np.isfinite(M[ec])]
        bins=np.array([0,10,30,100,300,1000,3000,10000,1e9])
        for lo,hi in zip(bins[:-1],bins[1:]):
            s=sub[(sub[fc]>=lo)&(sub[fc]<hi)]
            if len(s)>20:
                allerr.append(dict(target=name,filt=suf,lo=lo,hi=hi,n=len(s),median_err=float(np.median(s[ec]))))
    txt="\n".join(lines)+"\n"; print(txt,flush=True)
    open(f"work/muse_satellitehosts/results/{name}_calibration.txt","w").write(txt)
pd.DataFrame(allerr).to_csv("work/muse_satellitehosts/results/err_vs_flux.csv",index=False)
print("done calibration (no satellite counts)")
