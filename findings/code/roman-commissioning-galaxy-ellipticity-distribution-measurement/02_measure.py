import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy import stats as st
OUT="work/muse_galellip"
MAG_EDGES=[19.0,21.0,22.0,23.0,24.0,25.0]
MAG_LABELS=["19-21","21-22","22-23","23-24","24-25"]
SIZE_EDGES=[0.20,0.35,0.60,1.00,np.inf]
SIZE_LABELS=["0.20-0.35","0.35-0.60","0.60-1.00",">=1.00"]
def magidx(m):
    return np.digitize(m,MAG_EDGES)-1
def common(d):
    return (d.mag.values>=19.0)&(d.mag.values<25.0)&(d.sn08.values>=10)&(d.psf_flags_med.values==0)&(d.nrows.values>=3)&(d.nvis.values>=2)&np.isfinite(d.ellipticity.values)
def isgal(d):
    return common(d)&(d.ext_mean.values>0.5)&(d.semimajor.values>=0.20)&(d.r50.values>=0.15)
def isstar(d):
    return common(d)&(d.ext_mean.values<=0.2)&(d.semimajor.values<0.25)&(d.r50.values<0.20)
frames=[]
for prog in ("1049","1062","1084"):
    d=pd.read_parquet(f"{OUT}/cons_{prog}.parquet")
    d["is_gal"]=isgal(d); d["is_star"]=isstar(d)
    frames.append(d)
    print(prog, d.filt.value_counts().to_dict(), "gal", d.groupby("filt").is_gal.sum().to_dict(), "star", d.groupby("filt").is_star.sum().to_dict(),flush=True)
D=pd.concat(frames,ignore_index=True); del frames
# colour per prog,gx,gy : second mag - f158 mag
piv=D.pivot_table(index=["prog","gx","gy"],columns="filt",values="mag",aggfunc="median")
colmap={}
for prog in ("1049","1062","1084"):
    sec="f062" if prog=="1049" else "f106"
    sub=piv.loc[prog]
    if "f158" in sub and sec in sub:
        c=sub[sec]-sub["f158"]
        for k,v in c.items(): colmap[(prog,k[0],k[1])]=v
D["colour"]=[colmap.get((p,gx,gy),np.nan) for p,gx,gy in zip(D.prog.values,D.gx.values,D.gy.values)]
D["magbin"]=magidx(D.mag.values)
# star stats dict keyed (prog,filt,magbin)
star_stats={}
for (prog,filt,mb),g in D[D.is_star].groupby(["prog","filt","magbin"]):
    e=g.ellipticity.values.astype(float); e2=e*e
    star_stats[(str(prog),str(filt),int(mb))]=(float(np.mean(e2)),float(np.var(e2,ddof=1)) if len(e2)>1 else 0.0,int(len(e2)),float(np.median(e)),float(np.sqrt(np.mean(e2))))
rows_star=[]
for k,v in sorted(star_stats.items()):
    rows_star.append(dict(prog=k[0],filt=k[1],magbin=MAG_LABELS[k[2]] if 0<=k[2]<5 else str(k[2]),n_star=v[2],mean_e2_star=v[0],rms_star=v[4],median_e_star=v[3]))
pd.DataFrame(rows_star).to_csv(f"{OUT}/star_locus.csv",index=False)
def intrinsic(e_gal, strata):
    # strata: list of (prog,filt,magbin) per galaxy
    e=np.asarray(e_gal,dtype=float); e2=e*e
    mean2=float(np.mean(e2)); var_mean2=float(np.var(e2,ddof=1)/len(e2)) if len(e2)>1 else 0.0
    keys=pd.Series(list(strata)).value_counts()
    tot=len(e); sm=0.0; svar=0.0; neff_inv=0.0; nmin=10**9; missing=0
    for k,c in keys.items():
        w=c/tot
        if k not in star_stats:
            missing+=c; continue
        m2,v2,n,med,rms=star_stats[k]
        sm+=w*m2; svar+=w*w*v2/max(n,1); neff_inv+=w*w/max(n,1); nmin=min(nmin,n)
    if missing>0:
        sm=np.nan; svar=np.nan
    Dd=mean2-sm if np.isfinite(sm) else np.nan
    sd=np.sqrt(var_mean2+svar) if np.isfinite(svar) else np.nan
    rms_int=float(np.sqrt(max(0.0,Dd))) if np.isfinite(Dd) else np.nan
    if np.isfinite(Dd) and Dd>0 and rms_int>0:
        sig=sd/(2*rms_int); lo=max(0.0,rms_int-sig); hi=rms_int+sig
    elif np.isfinite(Dd):
        sig=np.nan; lo=0.0; hi=float(np.sqrt(max(0.0,Dd+1.645*sd))) if np.isfinite(sd) else np.nan
    else:
        sig=lo=hi=np.nan
    neff=float(1.0/neff_inv) if neff_inv>0 else np.nan
    return dict(mean_e2_gal=mean2,mean_e2_star=float(sm) if np.isfinite(sm) else np.nan,D=Dd,sd_D=float(sd) if np.isfinite(sd) else np.nan,
                e_rms_int=rms_int,e_rms_int_sig=float(sig) if np.isfinite(sig) else np.nan,e_rms_int_lo=float(lo),e_rms_int_hi=float(hi),
                n_star_eff=neff,n_star_min=int(nmin) if nmin<10**9 else 0,n_gal_missing_star=int(missing))
def bin_row(scope,prog,filt,dim,label,gal):
    if len(gal)==0: return None
    e=gal.ellipticity.values.astype(float)
    strata=list(zip(gal.prog.values.astype(str),gal.filt.values.astype(str),gal.magbin.values.astype(int)))
    intr=intrinsic(e,strata)
    r=dict(scope=scope,prog=prog,filt=filt,dim=dim,bin=label,n_gal=int(len(e)),
           mean_e=float(np.mean(e)),median_e=float(np.median(e)),rms_e=float(np.sqrt(np.mean(e*e))),
           p16=float(np.percentile(e,16)),p84=float(np.percentile(e,84)),p90=float(np.percentile(e,90)),
           frac_e_ge_0p3=float(np.mean(e>=0.3)),frac_e_ge_0p5=float(np.mean(e>=0.5)),frac_e_ge_0p6=float(np.mean(e>=0.6)),frac_e_ge_0p8=float(np.mean(e>=0.8)))
    r.update(intr); return r
def collect(scope,gal):
    rows=[]
    for mb in range(5):
        g=gal[gal.magbin.values==mb]
        rows.append(bin_row(scope,"pooled" if scope=="pooled" else str(g.prog.iloc[0]) if len(g) else scope,"f158","mag",MAG_LABELS[mb],g))
    for si,lab in enumerate(SIZE_LABELS):
        lo,hi=SIZE_EDGES[si],SIZE_EDGES[si+1]
        g=gal[(gal.semimajor.values>=lo)&(gal.semimajor.values<hi)]
        rows.append(bin_row(scope,"pooled" if scope=="pooled" else str(g.prog.iloc[0]) if len(g) else scope,"f158","size",lab,g))
    return [r for r in rows if r]
galP=D[(D.is_gal)&(D.filt=="f158")].copy()
rows_pool=collect("pooled",galP)
pd.DataFrame(rows_pool).to_csv(f"{OUT}/bins_pooled.csv",index=False)
rows_pf=[]
for prog,gp in galP.groupby("prog"):
    rows_pf+=collect(str(prog),gp)
    # colour terciles per field
    gc=gp[np.isfinite(gp.colour.values)]
    if len(gc)>30:
        edges=np.quantile(gc.colour.values,[0,1/3,2/3,1.0]); edges[0]-=1e-9; edges[-1]+=1e-9
        for i in range(3):
            g=gc[(gc.colour.values>edges[i])&(gc.colour.values<=edges[i+1])] if i>0 else gc[(gc.colour.values>=edges[i])&(gc.colour.values<=edges[i+1])]
            lab=f"T{i+1} [{edges[i]:.3f},{edges[i+1]:.3f}]"
            rows_pf.append(bin_row(str(prog),str(prog),"f158","colour",lab,g))
pd.DataFrame(rows_pf).to_csv(f"{OUT}/bins_perfield.csv",index=False)
# pooled colour not pooled across baselines: skip by design
# split-half gx parity, pooled primary, per mag bin
rows_sh=[]
for par in (0,1):
    gp=galP[(galP.gx.values%2)==par]
    for mb in range(5):
        g=gp[gp.magbin.values==mb]
        r=bin_row(f"gxparity{par}","pooled","f158","mag",MAG_LABELS[mb],g)
        if r: rows_sh.append(r)
pd.DataFrame(rows_sh).to_csv(f"{OUT}/split_half.csv",index=False)
# second filter per field + matched comparison
rows_sec=[]; rows_match=[]
for prog in ("1049","1062","1084"):
    sec="f062" if prog=="1049" else "f106"
    gsec=D[(D.is_gal)&(D.filt==sec)&(D.prog==prog)].copy()
    for mb in range(5):
        g=gsec[gsec.magbin.values==mb]
        if len(g)==0: continue
        r=bin_row(str(prog),str(prog),sec,"mag",MAG_LABELS[mb],g)
        if r: rows_sec.append(r)
    # matched: galaxy in both
    a=galP[galP.prog==prog][["gx","gy","ellipticity","mag","magbin"]].rename(columns={"ellipticity":"e158","mag":"m158","magbin":"mb158"})
    b=gsec[["gx","gy","ellipticity","mag"]].rename(columns={"ellipticity":"e2","mag":"m2"})
    m=a.merge(b,on=["gx","gy"],how="inner")
    de=m.e2.values-m.e158.values
    for mb in range(5):
        mm=m[m.mb158.values==mb]
        if len(mm)<10: continue
        rows_match.append(dict(prog=prog,second=sec,magbin=MAG_LABELS[mb],n_matched=int(len(mm)),
            median_e158=float(np.median(mm.e158.values)),median_e2=float(np.median(mm.e2.values)),
            median_delta_e=float(np.median(mm.e2.values-mm.e158.values)),median_abs_delta_e=float(np.median(np.abs(mm.e2.values-mm.e158.values))),
            pearson_e=float(np.corrcoef(mm.e158.values,mm.e2.values)[0,1]) if len(mm)>2 else np.nan,
            spearman_e=float(st.spearmanr(mm.e158.values,mm.e2.values).statistic) if len(mm)>2 else np.nan))
pd.DataFrame(rows_sec).to_csv(f"{OUT}/bins_secondfilter.csv",index=False)
pd.DataFrame(rows_match).to_csv(f"{OUT}/matched_secondfilter.csv",index=False)
counts=[f"galaxies pooled f158 n={len(galP)}"]
for prog,gp in galP.groupby("prog"): counts.append(f"galaxies {prog} f158 n={len(gp)} magbins={gp.magbin.value_counts().sort_index().to_dict()}")
counts.append(f"star locus rows={len(rows_star)}")
open(f"{OUT}/counts.txt","w").write("\n".join(counts)+"\n")
print("\n".join(counts),flush=True)
print(pd.DataFrame(rows_pool).to_string(index=False),flush=True)
