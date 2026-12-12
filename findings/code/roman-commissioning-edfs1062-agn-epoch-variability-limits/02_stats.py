import os
os.environ["OMP_NUM_THREADS"]="1"
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"
os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.stats import norm
ROOT="."; W=ROOT+"/work/muse_agnexpoch"
rng=np.random.default_rng(20261212)
def wmean(f,e):
    f=np.asarray(f,dtype=float); e=np.asarray(e,dtype=float)
    ok=np.isfinite(f)&np.isfinite(e)&(e>0)
    f=f[ok]; e=e[ok]
    if len(f)==0: return float("nan"), float("nan")
    w=1.0/e**2
    return float(np.sum(f*w)/np.sum(w)), float(np.sqrt(1.0/np.sum(w)))
def epoch_table(sample):
    P=pd.read_parquet(W+"/points_"+sample+".parquet")
    rows=[]
    if len(P)==0: return pd.DataFrame(rows)
    P["filt"]=P["filt"].astype(str)
    for (tid,filt,ep),gp in P.groupby(["tid","filt","epoch"]):
        m,e=wmean(gp.psf_flux.values,gp.psf_flux_err.values)
        rows.append((int(tid),filt,int(ep),m,e,len(gp),float(np.median(gp.sep_arcsec))))
    T=pd.DataFrame(rows,columns=["tid","filt","epoch","flux","err","n","sep_med"])
    return T
def ratios(T):
    T=T[np.isfinite(T.flux)&np.isfinite(T.err)&(T.err>0)]
    a=T[T.epoch==0][["tid","filt","flux","err","n"]].rename(columns={"flux":"f0","err":"e0","n":"n0"})
    b=T[T.epoch==1][["tid","filt","flux","err","n"]].rename(columns={"flux":"f1","err":"e1","n":"n1"})
    D=a.merge(b,on=["tid","filt"],how="inner")
    D=D[(D.f0>0)&(D.f1>0)]
    D["ratio"]=D.f1/D.f0
    return D
samples=["star","agn","dwarf"]
Tabs={s:epoch_table(s) for s in samples}
for s in samples: Tabs[s].to_csv(W+"/epochmeans_"+s+".csv",index=False)
Ds={s:ratios(Tabs[s]) for s in samples}
# renormalisation + floor from stars only
ren={}
for filt,grp in Ds["star"].groupby("filt"):
    r=grp.ratio.values; lr=np.log(r)
    med=np.median(lr); mad=np.median(np.abs(lr-med))
    ren[filt]=(float(np.exp(med)),float(1.4826*mad),len(grp))
ren_df=pd.DataFrame([(f,v[0],v[1],v[2]) for f,v in sorted(ren.items())],columns=["filt","R","floor_logscatter","n_stars"])
ren_df.to_csv(W+"/renorm_factors.csv",index=False)
print(ren_df.to_string(),flush=True)
def apply_renorm(D,sample):
    if len(D)==0: return D
    D=D.copy(); D["sample"]=sample
    D["R"]=D.filt.map(lambda f: ren.get(f,(np.nan,np.nan,0))[0])
    D["floor"]=D.filt.map(lambda f: ren.get(f,(np.nan,np.nan,0))[1])
    D["f1n"]=D.f1/D.R
    D["e1n"]=D.e1/D.R
    D["frac"]=(D.f1n-D.f0)/D.f0
    D["err_frac_formal"]=np.sqrt((D.e1n/D.f0)**2+(D.f1n*D.e0/D.f0**2)**2)
    D["err_tot"]=np.sqrt(D.err_frac_formal**2+D.floor**2)
    D["z"]=D.frac/D.err_tot
    D["pass_screen"]=(D.frac.abs()>=0.15)&(D.z.abs()>=5)
    return D
allrows=[]
for s in samples:
    a=apply_renorm(Ds[s],s); allrows.append(a)
A=pd.concat(allrows,ignore_index=True) if allrows else pd.DataFrame()
A.to_csv(W+"/filter_tests.csv",index=False)
# per-target candidate rule
cand_rows=[]
for (sample,tid),grp in A.groupby(["sample","tid"]):
    p=grp[grp.pass_screen]
    signs=np.sign(p.frac.values) if len(p) else np.array([])
    same=len(p)>=2 and (np.all(signs>0) or np.all(signs<0))
    cand_rows.append((sample,int(tid),len(grp),int(len(p)),int(same),",".join(sorted(p.filt.astype(str).tolist())),float(grp.z.abs().max()) if len(grp) else np.nan))
C=pd.DataFrame(cand_rows,columns=["sample","tid","n_testable_filters","n_pass","candidate","pass_filters","max_abs_z"])
C.to_csv(W+"/candidates_raw.csv",index=False)
def wilson(k,n):
    if n==0: return (np.nan,np.nan,np.nan)
    p=k/n; z=1.959964; den=1+z*z/n; cen=(p+z*z/(2*n))/den; half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return p,max(0,cen-half),min(1,cen+half)
totals={}
for s in ["agn","dwarf","star"]:
    sub=C[C["sample"]==s]
    totals[s]=(int(sub.candidate.sum()),int(len(sub)),int(sum(sub.n_pass>0)))
    print(s,"candidates",totals[s],"frac",wilson(totals[s][0],totals[s][1]),"screen_any",totals[s][2],flush=True)
# per-filter screen rates
fr=A.groupby(["sample","filt"]).pass_screen.agg(["sum","count"]).reset_index()
fr.to_csv(W+"/filter_screen_rates.csv",index=False)
print(fr.to_string(),flush=True)
# scrambled epoch control for candidate-like targets (agn candidates + first star candidates for rate)
def scramble_p(sample,tid,primary_filt):
    P=pd.read_parquet(W+"/points_"+sample+".parquet")
    P=P[(P.tid==tid)&(P.filt.astype(str)==primary_filt)]
    if len(P)<2: return np.nan,0
    f=P.psf_flux.values; e=P.psf_flux_err.values; ep=P.epoch.values; n1=int((ep==1).sum()); n=len(f)
    if n1==0 or n1==n: return np.nan,0
    Rf,fl,_=ren[primary_filt]
    def frac_of(mask1):
        m1,e1=wmean(f[mask1],e[mask1]); m0,e0=wmean(f[~mask1],e[~mask1])
        if m0<=0: return np.nan
        return (m1/Rf-m0)/m0
    obs=abs(frac_of(ep==1)); cnt=0; tot=0
    for _ in range(200):
        idx=rng.permutation(n); m=np.zeros(n,bool); m[idx[:n1]]=True
        v=frac_of(m)
        if np.isfinite(v):
            tot+=1; cnt+= (abs(v)>=obs)
    return (cnt+1)/(tot+1) if tot else np.nan, tot
scr=[]
cand_targets=C[C.candidate==1]
for _,r in cand_targets.iterrows():
    g=A[(A["sample"]==r["sample"])&(A.tid==r.tid)&(A.pass_screen)]
    if len(g)==0: continue
    pf=g.loc[g.z.abs().idxmax(),"filt"]
    p,tot=scramble_p(r["sample"],int(r.tid),pf)
    scr.append((r["sample"],int(r.tid),pf,float(p),tot))
scr_df=pd.DataFrame(scr,columns=["sample","tid","primary_filt","scramble_p","n_perm"])
scr_df.to_csv(W+"/scramble_candidates.csv",index=False)
print("scramble candidates:\n",scr_df.to_string() if len(scr_df) else "none",flush=True)
# injections into star filter tests
inj=[]
S=Ds["star"]
for filt,grp in S.groupby("filt"):
    Rf,fl,nn=ren[filt]
    for factor in [1.10,0.90,1.20,0.80,1.50,0.67]:
        f1n=grp.f1.values*factor/Rf; f0=grp.f0.values
        frac=(f1n-f0)/f0
        ef=np.sqrt(((grp.e1.values*factor/Rf)/f0)**2+(f1n*grp.e0.values/f0**2)**2)
        et=np.sqrt(ef**2+fl**2); z=frac/et
        ok=(np.abs(frac)>=0.15)&(np.abs(z)>=5)
        inj.append((filt,factor,float(ok.mean()),int(ok.sum()),len(grp)))
inj_df=pd.DataFrame(inj,columns=["filt","factor_epoch1","recovery","n_pass","n"])
inj_df.to_csv(W+"/injections.csv",index=False)
print(inj_df.to_string(),flush=True)
# candidate-level injection recovery (>=2 filters same sign): apply factors per target across filters using star rows
for factor in [1.20,0.80,1.50,0.67]:
    rec=0; tot=0
    D=Ds["star"].copy()
    D["R"]=D.filt.map(lambda f: ren[f][0]); D["floor"]=D.filt.map(lambda f: ren[f][1])
    D["f1n"]=D.f1*factor/D.R; D["frac"]=(D.f1n-D.f0)/D.f0
    ef=np.sqrt(((D.e1*factor/D.R)/D.f0)**2+(D.f1n*D.e0/D.f0**2)**2)
    D["z"]=D.frac/np.sqrt(ef**2+D.floor**2)
    D["ps"]=(D.frac.abs()>=0.15)&(D.z.abs()>=5)
    for tid,grp in D.groupby("tid"):
        if len(grp)<2: continue
        tot+=1; p=grp[grp.ps]
        if len(p)>=2 and (np.all(np.sign(p.frac)>0) or np.all(np.sign(p.frac)<0)): rec+=1
    print("inj candidate-level factor",factor,"rec",rec,"/",tot,flush=True)
print("DONE02")
