import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, json, glob, io, requests, pyarrow.parquet as pq
UA={"User-Agent":"python-requests"}
A=pd.read_csv("work/muse_spin/tracklets.csv")
# CT1 x/y from work/movers candidates astrometry (read-only)
ctxy={}
for f in glob.glob("work/movers/candidates/CT1-*_astrometry.csv"):
    d=pd.read_csv(f)
    for r in d.itertuples(): ctxy[r.exp]=(r.x_psf,r.y_psf)
def getxy(r):
    if np.isfinite(r.x) and np.isfinite(r.y): return r.x,r.y
    return ctxy.get(r.exp_id,(np.nan,np.nan))

cfg=json.load(open("work/movers/stares_cfg.json"))
# 1020 stare exps by exp_id -> sorted list per stare
stare_of_exp={}
for stare,c in cfg.items():
    ex=sorted(c["exps"],key=lambda e:e["mjd"])
    for i,e in enumerate(ex): stare_of_exp[e["exp"]]=(stare,ex,i)
e1049=pd.read_csv("data/index/exposures_1049.csv").sort_values("mjd_mid").reset_index(drop=True)
e1049["filt"]=e1049.filt.str.lower()
idx1049={e:i for i,e in enumerate(e1049.exp)}

def load_cat(prog,exp,filt):
    cands=[f"work/movers/cat/{prog}/{exp}_{filt}.parquet", f"work/transients/cat/{prog}/{exp}_{filt}.parquet"]
    for f in cands:
        if os.path.exists(f):
            return pd.read_parquet(f,columns=["x_psf","y_psf","psf_flux","det"])
    url=f"https://stpubdata.s3.amazonaws.com/roman/public/{prog}/L4/{exp}_wfi%02d_{filt.upper()}_cat.parquet"
    # unknown det in url: try dets 1..18 HEAD-like GET only until 200 (at most a few)
    for det in range(1,19):
        u=f"https://stpubdata.s3.amazonaws.com/roman/public/{prog}/L4/{exp}_wfi{det:02d}_{filt.upper()}_cat.parquet"
        r=requests.get(u,headers=UA,timeout=120)
        if r.status_code==200:
            return pq.read_table(io.BytesIO(r.content)).to_pandas()
    return None

rows=[]
for r in A.itertuples():
    x,y=getxy(r)
    if not np.isfinite(x): 
        rows.append(dict(object=r.object,visit=r.visit,exp=r.exp_id,status="NOT_CHECKED_no_xy")); continue
    prog="1049" if r.exp_id.startswith("r01049") else "1020"
    # predecessor list
    if prog=="1020":
        if r.exp_id not in stare_of_exp:
            rows.append(dict(object=r.object,visit=r.visit,exp=r.exp_id,status="NOT_CHECKED_no_stare_cfg")); continue
        stare,ex,i=stare_of_exp[r.exp_id]
    else:
        if r.exp_id not in idx1049:
            rows.append(dict(object=r.object,visit=r.visit,exp=r.exp_id,status="NOT_CHECKED_no_exp_index")); continue
        i=idx1049[r.exp_id]; ex=None
    for back in (1,2):
        if prog=="1020":
            if i-back<0: continue
            p=ex[i-back]; pexp,pfilt=p["exp"],p["filt"].lower(); pmjd=p["mjd"]
            if r.mjd-pmjd>120/1440: continue
        else:
            if i-back<0: continue
            p=e1049.iloc[i-back]
            if r.mjd-p.mjd_mid>120/1440: continue
            pexp,pfilt=str(p.exp),str(p.filt).lower()
        try:
            c=load_cat(prog,pexp,pfilt)
        except Exception as e:
            rows.append(dict(object=r.object,visit=r.visit,exp=r.exp_id,prev=pexp,back=back,status="FAILED "+repr(e)[:60])); continue
        if c is None:
            rows.append(dict(object=r.object,visit=r.visit,exp=r.exp_id,prev=pexp,back=back,status="NOT_CHECKED_cat_missing")); continue
        c=c[c.det==int(r.det)]
        if len(c)==0:
            rows.append(dict(object=r.object,visit=r.visit,exp=r.exp_id,prev=pexp,back=back,status="ok_no_rows_det")); continue
        d=np.hypot(c.x_psf.values-x,c.y_psf.values-y)
        n=c[d<6]
        def abmax(df):
            return round(float(31.4-2.5*np.log10(max(df.psf_flux.max(),1e-3))),2) if len(df) else np.nan
        rows.append(dict(object=r.object,visit=r.visit,exp=r.exp_id,filt=r.filt,det=int(r.det),prev=pexp,prev_filt=pfilt,back=back,
                         n_within6=int(len(n)),brightest_ab_6=abmax(n),brightest_ab_40=abmax(c[d<40]),status="ok"))
L=pd.DataFrame(rows); L.to_csv("work/muse_spin/latent_check.csv",index=False)
summ=[]
for obj,g in L.groupby("object"):
    ok=g[g.status=="ok"]
    bright6=ok.brightest_ab_6.min() if len(ok) else np.nan
    verdict="PASS" if (len(ok)>0 and (not np.isfinite(bright6) or bright6>=18)) else ("SUSPECT" if np.isfinite(bright6) and bright6<18 else "NOT_CHECKED")
    summ.append(dict(object=obj,n_pairs=int(len(g)),n_ok=int(len(ok)),n_failed=int((g.status.str.startswith("FAILED")).sum()),
                     n_notchecked=int(g.status.str.startswith("NOT_CHECKED").sum()),
                     brightest_ab_within6=bright6,brightest_ab_within40=ok.brightest_ab_40.min() if len(ok) else np.nan,verdict=verdict))
S=pd.DataFrame(summ); S.to_csv("work/muse_spin/latent_summary.csv",index=False)
print(S.to_string(index=False))
print(L[L.brightest_ab_6<19].to_string(index=False) if (L.brightest_ab_6<19).any() else "no within-6px source brighter than AB19")
