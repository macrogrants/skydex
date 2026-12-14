import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; OUT=ROOT+"/work/muse_persistencemapsdeep/"
rng=np.random.default_rng(20261214)
rows=[]
# --- 1049/1084 from PR920 targets (read-only) ---
T=pd.read_csv(ROOT+"/work/muse_persistence/targets.csv",dtype={"prog":str})
T=T[~T.contam1.astype(bool)]
prim=T[(T.sat.astype(bool))&(T.ab>=16)&(T.ab<18)].copy()
prim["sample"]="primary"
null=T[(~T.sat.astype(bool))&(T.ab>=19)&(T.ab<21)].copy()
# cap null at 30 per (prog,filt,det), seeded
keep=[]
for k,g in null.groupby(["prog","filt","det"]):
    g=g.iloc[rng.permutation(len(g))[:30]]; keep.append(g)
null=pd.concat(keep) if keep else null.iloc[0:0]
null["sample"]="nullpop"
for df in (prim,null):
    for r in df.itertuples():
        rows.append(dict(prog=str(r.prog),filt=str(r.filt),det=int(r.det),x=float(r.x),y=float(r.y),
            kron=float(r.kron),ab=float(r.ab),sat=bool(r.sat),sample=str(r.sample),
            pred_exp=str(r.pred_exp),succ_exp=str(r.succ1_exp),pair_id=str(r.triple_id)))
print("PR920-derived prim",len(prim),"null(capped)",len(null))
# --- 1062 earliest separated lag-1 pair per filter ---
E=pd.read_csv(ROOT+"/data/index/exposures_1062.csv").sort_values("mjd_mid").reset_index(drop=True)
dc=np.hypot(E.ra_ref.diff()*np.cos(np.radians(E.dec_ref)),E.dec_ref.diff())*3600
dtv=pd.to_datetime(E.start).diff().dt.total_seconds().to_numpy()/60.0
E["dc"]=dc; E["dtprev"]=dtv
sel={}
last=-10
for i in range(1,len(E)):
    if i-1<last+1: continue
    f=str(E.filt[i]).lower()
    if f in sel: continue
    if str(E.filt[i])!=str(E.filt[i-1]): continue
    if abs(E.exptime[i]-E.exptime[i-1])>0.02*E.exptime[i-1]: continue
    if not (0<E.dtprev[i]<15): continue
    if not (E.dc[i]>60): continue
    sel[f]=i; last=i
print("1062 pairs (succ idx):",sel)
def loadcat(exp,filtl):
    f="%s/work/transients/cat/1062/%s_%s.parquet"%(ROOT,exp,filtl)
    if not os.path.exists(f): return None
    cols=["det","x_psf","y_psf","ra","dec","kron_flux","psf_flux","aper02_flux","aper04_flux","aper04_flux_err","image_flags"]
    import pyarrow.parquet as pq
    have=set(pq.read_schema(f).names); t=pd.read_parquet(f,columns=[c for c in cols if c in have])
    return t
n1062p=n1062n=0
for f,i in sorted(sel.items()):
    pred_exp=str(E.exp[i-1]); succ_exp=str(E.exp[i]); pair_id="1062_%s_pair0"%f
    pred=loadcat(pred_exp,f); s1=loadcat(succ_exp,f)
    if pred is None: print("MISSING 1062 pred cat",pred_exp); continue
    cand=[]
    for det in range(1,19):
        p=pred[pred.det==det].copy()
        p=p[np.isfinite(p.x_psf)&np.isfinite(p.y_psf)&(p.kron_flux>0)]
        if not len(p): continue
        p["ab"]=31.4-2.5*np.log10(p.kron_flux)
        p=p[(p.x_psf>25)&(p.x_psf<4063)&(p.y_psf>25)&(p.y_psf<4063)]
        if not len(p): continue
        xy=np.c_[p.x_psf,p.y_psf]; tree=cKDTree(xy)
        idxs=tree.query_ball_point(xy,12.0); kron=p.kron_flux.to_numpy(); iso=np.ones(len(p),bool)
        for k,m in enumerate(idxs):
            for j in m:
                if j!=k and kron[j]>0.01*kron[k]: iso[k]=False; break
        p=p[iso].reset_index(drop=True)
        contam1=np.zeros(len(p),bool)
        if s1 is not None:
            s=s1[(s1.det==det)&np.isfinite(s1.x_psf)&np.isfinite(s1.y_psf)]
            if len(s):
                st=cKDTree(np.c_[s.x_psf,s.y_psf]); d,j=st.query(np.c_[p.x_psf,p.y_psf],distance_upper_bound=2.5)
                ok=np.isfinite(d)
                if ok.any():
                    ap=s.aper04_flux.to_numpy()[np.minimum(j[ok],len(s)-1)]; er=s.aper04_flux_err.to_numpy()[np.minimum(j[ok],len(s)-1)]
                    bad=(ap>0.005*p.kron_flux.to_numpy()[ok])&(ap>10*np.maximum(er,0))
                    ii=np.nonzero(ok)[0]; contam1[ii[bad]]=True
        p["contam1"]=contam1; p["det"]=det
        cand.append(p)
    if not cand: continue
    P=pd.concat(cand)
    P=P[~P.contam1]
    bins=[(-99,15),(15,16),(16,17),(17,18),(18,19),(19,20),(20,21)]
    chosen=[]
    for det in range(1,19):
        for lo,hi in bins:
            q=P[(P.det==det)&(P.ab>=lo)&(P.ab<hi)]
            if len(q): chosen.append(q.iloc[rng.permutation(len(q))[:25]])
    C=pd.concat(chosen) if chosen else P.iloc[0:0]
    satf=(C.image_flags.astype(int)&2)!=0
    pr=C[satf&(C.ab>=16)&(C.ab<18)]; nu=C[(~satf)&(C.ab>=19)&(C.ab<21)]
    # cap null 30/(filt,det) already <=25/bin so <=50/det; cap 30
    keep=[]
    for k,g in nu.groupby(["det"]):
        keep.append(g.iloc[rng.permutation(len(g))[:30]])
    nu=pd.concat(keep) if keep else nu.iloc[0:0]
    for df,sample in ((pr,"primary"),(nu,"nullpop")):
        for r in df.itertuples():
            rows.append(dict(prog="1062",filt=f,det=int(r.det),x=float(r.x_psf),y=float(r.y_psf),
                kron=float(r.kron_flux),ab=float(r.ab),sat=bool(int(r.image_flags)&2),sample=sample,
                pred_exp=pred_exp,succ_exp=succ_exp,pair_id=pair_id))
        if sample=="primary": n1062p+=len(df)
        else: n1062n+=len(df)
    print(f,"pair",pred_exp,"->",succ_exp,"prim",len(pr),"nullpop",len(nu))
A=pd.DataFrame(rows)
A.to_csv(OUT+"targets_all.csv",index=False)
print("TOTAL",len(A)); print(A.groupby(["prog","sample"]).size().to_string())
print(A.groupby(["prog","filt","sample"]).size().to_string())
print("unique succ det-images",A.drop_duplicates(["prog","succ_exp","det"]).shape[0])
print("prim per prog-det min/max:\n",A[A[chr(115)+chr(97)+chr(109)+chr(112)+chr(108)+chr(101)]=="primary"].groupby(["prog","det"]).size().groupby("prog").agg(["min","max","count"]).to_string())
