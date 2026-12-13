import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob
import numpy as np, pandas as pd
# Primary per RULES v1+A1: per (cell,filter,visit) SNR5-10 median psf err -> mag5; median over visits.
EXPECTED={("1049","f062"):398,("1049","f158"):398,
 ("1062","f062"):351,("1062","f087"):351,("1062","f106"):351,("1062","f129"):351,("1062","f158"):351,("1062","f184"):351,
 ("1084","f087"):222,("1084","f106"):463,("1084","f129"):486,("1084","f158"):918,("1084","f184"):522}
def mag5(sig):
    return float(31.4-2.5*np.log10(5*sig)) if sig is not None and np.isfinite(sig) and sig>0 else np.nan
def recipe(fl,er):
    # returns dict sigma510,mag5_510,n510, sigma_faintQ,mag5_faintQ,n
    m=np.isfinite(fl)&np.isfinite(er)&(fl>0)&(er>0)
    fl=fl[m]; er=er[m]; n=len(fl)
    if n==0: return dict(n=0,n510=0,sig510=np.nan,mag5_510=np.nan,sigfq=np.nan,mag5_fq=np.nan)
    snr=fl/er; m510=(snr>=5)&(snr<10); n510=int(m510.sum())
    sig510=float(np.median(er[m510])) if n510>=30 else np.nan
    q=np.quantile(fl,0.25); mfq=fl<=q
    sigfq=float(np.median(er[mfq])) if mfq.sum()>=30 else np.nan
    return dict(n=n,n510=n510,sig510=sig510,mag5_510=mag5(sig510),sigfq=sigfq,mag5_fq=mag5(sigfq))
cols=["ra","dec","psf_flux","psf_flux_err","kron_flux","kron_flux_err","filt","visit"]
rows=[]; inv=[]
for prog in ["1049","1062","1084"]:
    files=sorted(glob.glob(f"work/highz/cat/{prog}/*.parquet"))
    print(prog,"files",len(files),flush=True)
    found={}
    for fi,f in enumerate(files):
        cell=f.split("/")[-1].replace(".parquet","")
        d=pd.read_parquet(f,columns=cols)
        d["filt"]=d["filt"].astype(str).str.lower()
        d["visit"]=d["visit"].astype(str)
        for filt,g in d.groupby("filt"):
            found.setdefault(filt,0); found[filt]+=1
            visits_sorted=sorted(g["visit"].unique().tolist())
            per=[]; perfq=[]; perk=[]
            for vis,gv in g.groupby("visit"):
                r=recipe(gv["psf_flux"].to_numpy(float),gv["psf_flux_err"].to_numpy(float))
                if np.isfinite(r["mag5_510"]): per.append(r["mag5_510"])
                if np.isfinite(r["mag5_fq"]): perfq.append(r["mag5_fq"])
                rk=recipe(gv["kron_flux"].to_numpy(float),gv["kron_flux_err"].to_numpy(float))
                if np.isfinite(rk["mag5_510"]): perk.append(rk["mag5_510"])
            pool=recipe(g["psf_flux"].to_numpy(float),g["psf_flux_err"].to_numpy(float))
            poolk=recipe(g["kron_flux"].to_numpy(float),g["kron_flux_err"].to_numpy(float))
            valid=g[np.isfinite(g.ra)&np.isfinite(g.dec)]
            def med_iqr(a):
                a=np.array(a,float)
                if len(a)==0: return np.nan,np.nan,np.nan
                return float(np.median(a)), float(np.quantile(a,0.75)-np.quantile(a,0.25)) if len(a)>1 else 0.0, float(np.min(a))
            m5,iqr,mn = med_iqr(per); mfq,_,_ = med_iqr(perfq); mk,_,_ = med_iqr(perk)
            rows.append(dict(prog=prog,cell=cell,filt=filt,ra_med=float(valid.ra.median()) if len(valid) else np.nan,
                dec_med=float(valid.dec.median()) if len(valid) else np.nan,
                n_rows=int(len(g)), nvisit_total=len(visits_sorted), nvisit_valid=len(per),
                mag5_psf=m5, mag5_visit_iqr=iqr, mag5_visit_min=mn,
                mag5_faintq=mfq, mag5_kron=mk,
                mag5_pool=pool["mag5_510"], sig_pool=pool["sig510"], n510_pool=pool["n510"],
                mag5_kron_pool=poolk["mag5_510"],
                visits=";".join(visits_sorted), first_visit=visits_sorted[0] if visits_sorted else ""))
        if fi%200==0: print(prog,fi,cell,flush=True)
    for (p,filt),exp in EXPECTED.items():
        if p==prog: inv.append(dict(prog=p,filt=filt,expected=exp,found_cache=found.get(filt,0),diff=found.get(filt,0)-exp))
    extra=[k for k in found if ("1049"==prog and k not in ("f062","f158")) or (prog=="1062" and k not in ("f062","f087","f106","f129","f158","f184")) or (prog=="1084" and k not in ("f087","f106","f129","f158","f184"))]
    print(prog,"found",found,"extra_filters",extra,flush=True)
    for filt in extra: inv.append(dict(prog=prog,filt=filt,expected=0,found_cache=found.get(filt,0),diff=found.get(filt,0)))
T=pd.DataFrame(rows)
T.to_csv("work/muse_depthmaps/depth_table.csv",index=False)
pd.DataFrame(inv).to_csv("work/muse_depthmaps/inventory_reconciliation.csv",index=False)
print("rows",len(T),"valid mag5",int(T.mag5_psf.notna().sum()),flush=True)
print(T.groupby(["prog","filt"]).agg(n=("mag5_psf","size"),nvalid=("mag5_psf",lambda s:s.notna().sum()),med=("mag5_psf","median")).to_string(),flush=True)
print("done",flush=True)
