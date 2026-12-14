import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; OUT=ROOT+"/work/muse_lag4mapsdeep/"
MAXLAG=9
def shift_arcsec(ra1,dec1,ra2,dec2):
    return float(np.hypot((ra2-ra1)*np.cos(np.radians(dec1)), dec2-dec1)*3600.0)
def load1049():
    E=pd.read_csv(ROOT+"/data/index/exposures_1049.csv").sort_values("mjd_mid").reset_index(drop=True)
    E["filtl"]=E.filt.astype(str).str.lower(); return E
def load1084():
    E=pd.read_csv(ROOT+"/data/index/exposures_1084.csv").sort_values("mjd_mid").reset_index(drop=True)
    # normalise columns if present
    cols={c.lower():c for c in E.columns}
    return E,cols
def load1062():
    E=pd.read_csv(ROOT+"/data/index/exposures_1062.csv").sort_values("mjd_mid").reset_index(drop=True)
    E["filtl"]=E.filt.astype(str).str.lower(); return E
rows=[]
# --- 1049/1084 triples: positions in sorted program exposure tables ---
TR=pd.read_csv(ROOT+"/work/muse_persistence/triples.csv",dtype={"prog":str})
E1049=load1049(); idx1049={str(e):i for i,e in enumerate(E1049.exp)}
E1084,cols1084=load1084(); idx1084={str(e):i for i,e in enumerate(E1084.exp)}
print("1084 cols",list(E1084.columns))
def get1084(r):
    def g(*names):
        for n in names:
            if n in E1084.columns: return r[n]
        return None
    return dict(filt=str(g("filt","FILT")).lower(),exptime=float(g("exptime")),ra=float(g("ra_ref","cra","ra")),dec=float(g("dec_ref","cdec","dec")),start=str(g("start","t0","mjd_mid")))
for r in TR.itertuples():
    prog=str(r.prog)
    if prog=="1049":
        E=E1049; idx=idx1049; p=idx.get(str(r.pred_exp))
        if p is None: continue
        pr=E.iloc[p]; pred=dict(filt=str(pr.filtl),exptime=float(pr.exptime),ra=float(pr.ra_ref),dec=float(pr.dec_ref),start=str(pr.start))
        def row_at(j):
            s=E.iloc[j]; return dict(filt=str(s.filtl),exptime=float(s.exptime),ra=float(s.ra_ref),dec=float(s.dec_ref),start=str(s.start)),str(s.exp)
    else:
        E=E1084; idx=idx1084; p=idx.get(str(r.pred_exp))
        if p is None: 
            print("1084 pred not in table",r.pred_exp); continue
        pred=get1084(E.iloc[p])
        def row_at(j):
            return get1084(E.iloc[j]),str(E.exp.iloc[j])
    for lag in range(4,MAXLAG+1):
        j=p+lag
        if j>=len(E):
            rows.append(dict(prog=prog,pair_id=str(r.triple_id),filt_pred=pred["filt"],lag=lag,succ_exp=None,ok=False,reason="beyond table pred_idx=%d"%p)); continue
        s,sexp=row_at(j)
        cum=shift_arcsec(pred["ra"],pred["dec"],s["ra"],s["dec"])
        dt=(pd.to_datetime(s["start"])-pd.to_datetime(pred["start"])).total_seconds()/60.0
        # every step gap
        gaps=[]; oksteps=True
        for k in range(p+1,j+1):
            a,_=row_at(k-1); b,_=row_at(k)
            gaps.append((pd.to_datetime(b["start"])-pd.to_datetime(a["start"])).total_seconds()/60.0)
        samef=(s["filt"]==pred["filt"]); eqx=abs(s["exptime"]-pred["exptime"])<=0.02*pred["exptime"]
        ok=bool(samef and eqx and cum>60 and 0<dt<90 and all(0<g<15 for g in gaps))
        rows.append(dict(prog=prog,pair_id=str(r.triple_id),filt_pred=pred["filt"],lag=lag,succ_exp=sexp,succ_filt=s["filt"],
            exptime_pred=pred["exptime"],exptime_succ=s["exptime"],cum_shift_arcsec=cum,dt_from_pred_min=dt,
            step_gap_max_min=max(gaps) if gaps else None,ok=ok,
            reason="" if ok else "filt=%s eqx=%s cum=%s dt=%s maxgap=%s"%(samef,eqx,cum>60,dt,max(gaps) if gaps else None)))
# --- 1062 PR1546 pairs ---
E=load1062(); idx={str(e):i for i,e in enumerate(E.exp)}
T=pd.read_csv(ROOT+"/work/muse_persistencemapsdeep/targets_all.csv",dtype={"prog":str})
pairs1062=T[T.prog=="1062"][["pair_id","filt","pred_exp","succ_exp"]].drop_duplicates()
for r in pairs1062.itertuples():
    p=idx[str(r.pred_exp)]; pr=E.iloc[p]
    for lag in range(4,MAXLAG+1):
        j=p+lag
        if j>=len(E):
            rows.append(dict(prog="1062",pair_id=str(r.pair_id),filt_pred=str(r.filt),lag=lag,succ_exp=None,ok=False,reason="beyond table")); continue
        s=E.iloc[j]
        cum=shift_arcsec(float(pr.ra_ref),float(pr.dec_ref),float(s.ra_ref),float(s.dec_ref))
        dt=(pd.to_datetime(s.start)-pd.to_datetime(pr.start)).total_seconds()/60.0
        gaps=[(pd.to_datetime(E.start.iloc[k])-pd.to_datetime(E.start.iloc[k-1])).total_seconds()/60.0 for k in range(p+1,j+1)]
        samef=(str(s.filtl)==str(pr.filtl)); eqx=abs(float(s.exptime)-float(pr.exptime))<=0.02*float(pr.exptime)
        ok=bool(samef and eqx and cum>60 and 0<dt<90 and all(0<g<15 for g in gaps))
        rows.append(dict(prog="1062",pair_id=str(r.pair_id),filt_pred=str(r.filt),lag=lag,succ_exp=str(s.exp),succ_filt=str(s.filtl),
            exptime_pred=float(pr.exptime),exptime_succ=float(s.exptime),cum_shift_arcsec=cum,dt_from_pred_min=dt,
            step_gap_max_min=max(gaps),ok=ok,
            reason="" if ok else "filt=%s eqx=%s cum=%s dt=%s maxgap=%s"%(samef,eqx,cum>60,dt,max(gaps))))
A=pd.DataFrame(rows); A.to_csv(OUT+"pair_audit.csv",index=False)
pd.set_option("display.width",250)
print(A.to_string())
print("\nSUMMARY ok by prog/lag (same-filter, eq-exptime, cum>60, dt<90min, every step gap<15min):")
print(A.groupby(["prog","lag"])["ok"].agg(["sum","count"]).to_string())
