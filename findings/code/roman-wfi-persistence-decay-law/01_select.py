import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; OUT=ROOT+"/work/muse_persistence/"
rng=np.random.default_rng(20261212)
def load_exp(prog):
    if prog=="1084":
        E=pd.read_csv(ROOT+"/work/transients2/pfac1084/v2/exposures.csv")
        E=E[E.prog.astype(str)=="1084"].sort_values("mjd").reset_index(drop=True)
        E["filtl"]=E.filt.str.lower(); E["cra_f"]=E.cra; E["cdec_f"]=E.cdec; E["t0s"]=E.t0; E["date_s"]=E.date.astype(str)
    else:
        E=pd.read_csv(ROOT+"/data/index/exposures_1049.csv").sort_values("mjd_mid").reset_index(drop=True)
        E["filtl"]=E.filt.str.lower(); E["cra_f"]=E.ra_ref; E["cdec_f"]=E.dec_ref; E["t0s"]=E.start; E["date_s"]=E.start.astype(str).str.slice(0,10)
        E=E.rename(columns={"mjd_mid":"mjd"})
    dc=np.hypot(E.cra_f.diff()*np.cos(np.radians(E.cdec_f)),E.cdec_f.diff())*3600
    dtv=pd.to_datetime(E.t0s).diff().dt.total_seconds().to_numpy()/60.0
    E["dc"]=dc; E["dtprev"]=dtv
    return E
def catpath(prog,exp,filt):
    base=ROOT+("/work/transients/cat/1084" if prog=="1084" else "/work/transients/cat/1049")
    return "%s/%s_%s.parquet"%(base,exp,filt)
def loadcat(prog,exp,filt,det=None):
    f=catpath(prog,exp,filt)
    if not os.path.exists(f): return None
    cols=["det","x_psf","y_psf","ra","dec","kron_flux","psf_flux","aper02_flux","aper04_flux","aper04_flux_err","image_flags"]
    import pyarrow.parquet as pq
    have=set(pq.read_schema(f).names); t=pd.read_parquet(f,columns=[c for c in cols if c in have])
    if det is not None: t=t[t.det==det]
    return t
triples_all=[]; targets=[]
for prog,quota in [("1084",8),("1049",4)]:
    E=load_exp(prog); n=len(E)
    qual=[]
    for i in range(n-2):
        if not (E.filtl[i]==E.filtl[i+1]==E.filtl[i+2]): continue
        if abs(E.exptime[i]-E.exptime[i+1])>0.02*E.exptime[i] or abs(E.exptime[i]-E.exptime[i+2])<0: continue
        if abs(E.exptime[i]-E.exptime[i+2])>0.02*E.exptime[i]: continue
        if not (E.dc.iloc[i+1]>60 and E.dc.iloc[i+2]>60): continue
        if not (E.dtprev[i+1]<15 and E.dtprev[i+2]<15 and E.dtprev[i+1]>0 and E.dtprev[i+2]>0): continue
        qual.append(i)
    # greedy non-overlap in mjd order; 1084: earliest per (date,filter) first
    def greedy(idxs):
        sel=[]; last=-10
        for i in idxs:
            if i>=last+3: sel.append(i); last=i
            if len(sel)>=quota: break
        return sel
    if prog=="1084":
        seen=set(); firsts=[]
        for i in qual:
            k=(str(E.date_s[i]),str(E.filtl[i]))
            if k not in seen: seen.add(k); firsts.append(i)
        sel=greedy(firsts)
        if len(sel)<quota:
            rest=[i for i in qual if i not in sel]
            # continue greedily overall respecting non-overlap with sel
            last=-10; extra=[]
            for i in [x for x in qual]:
                if all(abs(i-s)>=3 for s in sel) and all(abs(i-s)>=3 for s in extra):
                    extra.append(i)
                    if len(sel)+len(extra)>=quota: break
            sel=sorted(sel+extra)[:quota]
    else:
        sel=[]; last=-10; per={}
        for i in qual:
            f=str(E.filtl[i])
            if per.get(f,0)>=2: continue
            if i>=last+3: sel.append(i); last=i; per[f]=per.get(f,0)+1
            if len(sel)>=quota: break
    print(prog,"qual triples",len(qual),"selected",sel)
    for ti,i in enumerate(sel):
        dets=list(range(1,6)) if ti%3==0 else (list(range(7,13)) if ti%3==1 else list(range(13,19)))
        lag3=None
        if i+3<n and E.filtl[i+3]==E.filtl[i] and abs(E.exptime[i+3]-E.exptime[i])<=0.02*E.exptime[i] and E.dtprev[i+3]<15:
            dcum=np.hypot((E.cra_f[i+3]-E.cra_f[i])*np.cos(np.radians(E.cdec_f[i])),E.cdec_f[i+3]-E.cdec_f[i])*3600
            if dcum>60: lag3=str(E.exp[i+3])
        tr=dict(prog=prog,triple_id="%s_t%d"%(prog,ti),pred_idx=i,pred_exp=str(E.exp[i]),succ1_exp=str(E.exp[i+1]),succ2_exp=str(E.exp[i+2]),succ3_exp=lag3,
                filt=str(E.filtl[i]),exptime=float(E.exptime[i]),date=str(E.date_s[i]),t_pred=str(E.t0s[i]),
                dt1_min=float(E.dtprev[i+1]),dt2_min=float(E.dtprev[i+1]+E.dtprev[i+2]),dc1=float(E.dc.iloc[i+1]),dc2=float(E.dc.iloc[i+2]),dets=",".join(map(str,dets)))
        triples_all.append(tr)
        pred=loadcat(prog,str(E.exp[i]),str(E.filtl[i])); s1=loadcat(prog,str(E.exp[i+1]),str(E.filtl[i+1]))
        if pred is None: print("MISSING pred cat",tr["pred_exp"]); continue
        for det in dets:
            p=pred[pred.det==det].copy()
            p=p[np.isfinite(p.x_psf)&np.isfinite(p.y_psf)&(p.kron_flux>0)]
            if not len(p): continue
            p["ab"]=31.4-2.5*np.log10(p.kron_flux)
            p=p[(p.x_psf>25)&(p.x_psf<4063)&(p.y_psf>25)&(p.y_psf<4063)]
            xy=np.c_[p.x_psf,p.y_psf]; tree=cKDTree(xy)
            # neighbour check: any other source >1% kron within 12px
            idxs=tree.query_ball_point(xy,12.0)
            kron=p.kron_flux.to_numpy()
            iso=np.ones(len(p),bool)
            for k,m in enumerate(idxs):
                for j in m:
                    if j!=k and kron[j]>0.01*kron[k]: iso[k]=False; break
            p=p[iso].reset_index(drop=True)
            if "ab" not in p: p["ab"]=31.4-2.5*np.log10(p.kron_flux)
            # successor contamination flags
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
            p["contam1"]=contam1
            bins=[(-99,15),(15,16),(16,17),(17,18),(18,19),(19,20),(20,21)]
            for lo,hi in bins:
                q=p[(p.ab>=lo)&(p.ab<hi)]
                if not len(q): continue
                q=q.iloc[rng.permutation(len(q))[:25]]
                for r in q.itertuples():
                    targets.append(dict(**tr,det=det,x=float(r.x_psf),y=float(r.y_psf),ra=float(r.ra) if "ra" in q else np.nan,dec=float(r.dec) if "dec" in q else np.nan,
                        kron=float(r.kron_flux),psf_flux=float(r.psf_flux),pred_aper02=float(r.aper02_flux),pred_aper04=float(r.aper04_flux),
                        ab=float(r.ab),sat=bool(int(r.image_flags)&2),image_flags=int(r.image_flags),contam1=bool(r.contam1),ab_bin="%s-%s"%(lo,hi)))
T=pd.DataFrame(targets); TR=pd.DataFrame(triples_all)
TR.to_csv(OUT+"triples.csv",index=False); T.to_csv(OUT+"targets.csv",index=False)
print(TR.to_string()); print("targets",len(T)); print(T.groupby(["prog","ab_bin"]).size().to_string()); print("contam1 frac",T.contam1.mean(),"sat frac",T.sat.mean())
# positive controls from pop_latent.csv (published output, read-only)
try:
    L=pd.read_csv(ROOT+"/work/transients2/p1084_x/pop_latent.csv",usecols=["kind","date","exp","prev_exp","filt","det","x","y","ra","dec","ap02","star_kron","sn","star_sat"])
    OBJ=dict(P1084_T61=(262.678560,73.111889),P1084_T63=(264.870373,72.733088),P1084_T66=(265.022474,72.898835),P1084_T67=(265.489592,73.018620))
    OBJ["P1084_T67"]=(265.489592,73.018620)
    rows=[]
    Lc=L[(L.kind=="latent")&(L.sn>=5)&(L.star_sat==True)&(L.date.astype(str)=="2026-12-01")]
    for name,(ra,dec) in OBJ.items():
        q=Lc.assign(sep=3600*np.hypot((Lc.ra-ra)*np.cos(np.radians(dec)),Lc.dec-dec))
        q=q[q.sep<0.5].sort_values("exp").head(3)
        for r in q.itertuples():
            rows.append(dict(control=name,prog="1084",pred_exp=r.prev_exp,succ_exp=r.exp,filt=r.filt,det=int(r.det),x=float(r.x),y=float(r.y),ra=float(r.ra),dec=float(r.dec),cat_ap02=float(r.ap02),star_kron=float(r.star_kron),cat_sn=float(r.sn)))
    C=pd.DataFrame(rows); C.to_csv(OUT+"controls_targets.csv",index=False); print("positive controls",len(C)); print(C.to_string())
except Exception as e:
    print("controls FAILED",repr(e))
