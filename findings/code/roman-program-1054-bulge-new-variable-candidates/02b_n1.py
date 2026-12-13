import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Night-1 consistency diagnostic (RULES 2026-12-13): for each pass_all candidate,
position-match (<0.5 arcsec) in the corresponding n1 unit, detrend/clean identically
(code/bulge read-only), fit claiming model at candidate period (phase free) + own
coarse best. Writes n1flags.csv and candidates_n1.csv."""
import sys, importlib, numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgevarnew")
sys.path.insert(0,os.path.join(ROOT,"code","bulge"))
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
S04=importlib.import_module("04_search")
V04=importlib.import_module("04b_varindex")
RF=importlib.import_module("02_refit")
COARSE=np.exp(np.linspace(np.log(0.4),np.log(12.0),48))
def sig_n1(f,P,sel):
    lab=P["lab"]
    sig_all=1.4826*np.nanmedian(np.abs(f-np.nanmedian(f,1)[:,None]),1)
    r=np.full(f.shape,np.nan)
    for k in range(lab.max()+1):
        c=lab==k; r[:,c]=f[:,c]-np.nanmedian(f[:,c],1)[:,None]
    sig_w=1.4826*np.nanmedian(np.abs(r),1)
    ins=P["sel"][sel]
    with np.errstate(all="ignore"):
        sig_w=sig_w*np.nanmedian(sig_all[ins]/sig_w[ins])
    return np.maximum(np.minimum(sig_all,sig_w),0.7*P["medsig"][sel])
def main():
    C=pd.read_csv(os.path.join(WORK,"candidates.csv"))
    rows=[]
    cache={}
    for _,r in C.iterrows():
        unit2=str(r.unit); field=unit2[1]; det=unit2.split("_")[-1]
        unit1="f%s_n1_%s"%(field,det)
        Pcand=float(r.P1) if r.claim=="1h" else float(r.P2)
        nh=1 if r.claim=="1h" else 2
        rec=dict(unit=r.unit,star=int(r.star),n1_unit=unit1,P_cand=Pcand,nharm=nh,
                 dchi_n1_atP=np.nan,amp_n1_atP=np.nan,dchi_n1_best=np.nan,P_n1_best=np.nan,n1_sep=np.nan,n1_star=-1)
        try:
            if unit1 not in cache:
                z=np.load(os.path.join(ROOT,"work","bulge","lc",unit1+".npz"))
                P=S04.prepare(z); sel,f,nbad=V04.clean_f(z,P)
                sg=sig_n1(f.astype(np.float64),P,sel)
                cache[unit1]=(z,P,sel,f,sg)
                print("loaded",unit1,"ngood",int(P["g"].sum()),"nvis",int(P["lab"].max()+1),flush=True)
            z,P,sel,f,sg=cache[unit1]
            ra=z["ra"][sel]; dec=z["dec"][sel]
            dd=np.hypot((ra-r.ra)*np.cos(np.radians(r.dec)),dec-r.dec)*3600
            j=int(np.argmin(dd)); rec["n1_sep"]=float(dd[j]); rec["n1_star"]=int(sel[j])
            if dd[j]<=0.5:
                ff=f[j:j+1].astype(np.float64); ee=sg[j:j+1][:,None]*P["sj"][None,:]
                t=P["t"]
                fa=RF.harm_fit(t,ff,ee,np.array([Pcand]),nh)
                fb=RF.harm_fit(t,ff,ee,COARSE,nh)
                rec["dchi_n1_atP"]=float(fa["dchi"][0]); rec["amp_n1_atP"]=float(fa["amp"][0])
                rec["dchi_n1_best"]=float(fb["dchi"][0]); rec["P_n1_best"]=float(fb["P"][0])
        except Exception as e:
            rec["n1_error"]=repr(e)[:200]
        rows.append(rec)
    F=pd.DataFrame(rows)
    def flag(x):
        if not np.isfinite(x.dchi_n1_atP): return "N1_NOMATCH"
        if x.dchi_n1_atP>=30 and x.amp_n1_atP>=0.015: return "N1_CONSISTENT"
        if x.dchi_n1_atP>=10: return "N1_WEAK"
        return "N1_INCONSISTENT"
    F["n1_flag"]=F.apply(flag,axis=1)
    F.to_csv(os.path.join(WORK,"n1flags.csv"),index=False)
    M=C.merge(F,on=["unit","star"],how="left")
    M.to_csv(os.path.join(WORK,"candidates_n1.csv"),index=False)
    print(M.n1_flag.value_counts().to_dict(),flush=True)
    print("unknown only:",M[M.unknown==True].n1_flag.value_counts().to_dict(),flush=True)
if __name__=="__main__":
    main()
