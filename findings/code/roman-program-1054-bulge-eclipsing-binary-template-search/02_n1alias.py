import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Night-1 alias-family test for EB-template candidates (RULES frozen 2026-12-13).
For each candidate: match night-1 star (<0.5 arcsec, same field f?), alias scan
f_k = f_best + k/Dt (k=-70..70), night-1 primary depth/SNR at candidate duty,
50-permutation scramble control for p_n1. Output candidates_n1.csv."""
import sys, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eblib as E
from scipy.spatial import cKDTree
ROOT=E.ROOT; WORK=os.path.join(ROOT,"work","muse_bulgeebnative")
SEED=20261213

def unitvec(ra,dec):
    r=np.radians(ra); d=np.radians(dec)
    return np.stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)],1)

def alias_masks(mjd1,t0_ref,fbest,Dt,duty_abs):
    ks=[]; Ps=[]; Ms=[]
    for k in range(-70,71):
        fk=fbest+k/Dt
        if fk<=0: continue
        Pk=1.0/fk
        u=((mjd1-t0_ref)/Pk)%1.0
        Ms.append(u<(duty_abs/Pk)); Ps.append(Pk); ks.append(k)
    return np.array(Ps),np.array(ks),np.array(Ms)  # (nalias,), (nalias,), (nalias,T)

def scan_all(Ms,Ps,ks,r1,e1):
    ok=np.isfinite(r1)&np.isfinite(e1)&(e1>0)
    w=np.where(ok,1.0/np.where(ok,e1,1.0)**2,0.0)
    M=Ms&ok[None,:]
    inw=M@w; inn=M.sum(1).astype(np.float64)
    totw=w.sum(); totf=(w*np.where(ok,r1,0.0)).sum()
    wf=np.where(ok,w*r1,0.0)
    inwf=M@wf
    with np.errstate(all="ignore"):
        dep=np.where((inw>0)&(totw-inw>0),(totf-inwf)/np.maximum(totw-inw,1e-300)-inwf/np.maximum(inw,1e-300),np.nan)
        snr=np.where((inw>0)&(totw-inw>0)&(inn>=1),dep/np.sqrt(1.0/np.maximum(inw,1e-300)+1.0/np.maximum(totw-inw,1e-300)),-np.inf)
    j=int(np.nanargmax(snr)) if np.isfinite(snr).any() else 0
    return dict(snr=float(snr[j]),depth=float(dep[j]),P=float(Ps[j]),k=int(ks[j]),nin=int(inn[j])),snr

def main():
    C=pd.read_csv(os.path.join(WORK,"candidates.csv"),low_memory=False)
    print("candidates in:",len(C),flush=True)
    cache={}
    def getU(unit):
        # bounded cache: keep at most the 2 most recent units (one n1, one n2 in flight)
        if unit not in cache:
            if len(cache)>=2: cache.pop(next(iter(cache)))
            cache[unit]=E.load_unit(unit)
        return cache[unit]
    C=C.sort_values(["unit","star"]).reset_index(drop=True)
    rows=[]
    for _,row in C.iterrows():
        unit=str(row.unit); star=int(row.star)
        rec=dict(unit=unit,star=star)
        try:
            U2=getU(unit)
            pos2={int(s):i for i,s in enumerate(U2["selidx"])}
            gi=pos2[star]
            mjd2=U2["mjd"]; t0_ref=float(mjd2[0]+row.t0_off)  # t_day origin = first good exp; t0_off in days
            Pbest=float(row.P_best); duty_abs=float(row.duty_best*row.P_best)
            # night-1 unit name: f{field}_n1_{det}
            parts=unit.split("_"); n1unit="_".join([parts[0],"n1",parts[2]])
            try:
                U1=getU(n1unit)
            except Exception as ex1:
                rec["n1_flag"]="N1_UNUSABLE"; rec["n1_error"]=repr(ex1)[:100]; rows.append(rec); continue
            tree=cKDTree(unitvec(U1["ra"],U1["dec"]))
            dist,idx=tree.query(unitvec(np.array([row.ra]),np.array([row.dec]))[0],k=1)
            sep_arcsec=float(2*np.arcsin(min(dist/2,1))*206265)
            rec["n1_sep_arcsec"]=sep_arcsec
            if sep_arcsec>=0.5:
                rec["n1_flag"]="N1_NOMATCH"; rows.append(rec); continue
            gj=int(idx); r1=U1["f"][gj]; e1=U1["e"][gj]; mjd1=U1["mjd"]
            Dt=float(np.median(mjd2)-np.median(mjd1))
            rec["gap_d"]=Dt
            fbest=1.0/Pbest
            Ps,ks,Ms=alias_masks(mjd1,t0_ref,fbest,Dt,duty_abs)
            bb_all,_snrall=scan_all(Ms,Ps,ks,r1,e1)
            best=(bb_all["snr"],bb_all["depth"],bb_all["P"],bb_all["k"],bb_all["nin"])
            rec["n1_best_snr"]=best[0]; rec["n1_best_depth"]=best[1]; rec["n1_best_P"]=best[2]; rec["n1_best_k"]=best[3]; rec["n1_nin"]=best[4]
            # scramble control: 50 perms of r1 values
            rng=np.random.default_rng([SEED,star])
            cnt=0
            for q in range(50):
                rp=r1[rng.permutation(len(r1))]
                b2=scan_all(Ms,Ps,ks,rp,e1)[0]["snr"]
                if b2>=best[0]: cnt+=1
            rec["p_n1"]=float((1+cnt)/51.0)
            # z of in points at best alias
            Pk=best[2]; u=((mjd1-t0_ref)/Pk)%1.0; inp=u<(duty_abs/Pk)
            z1=r1/np.where(e1>0,e1,1.0)
            rec["n1_zmin_in"]=float(np.nanmin(z1[inp])) if inp.sum() and np.isfinite(z1[inp]).any() else np.nan
            depth2c=float(row.depth_claim) if np.isfinite(row.depth_claim) else float(row.exact_depth)
            if best[0]>=4 and np.isfinite(best[1]) and best[1]>=0.4*depth2c and rec["n1_zmin_in"]<=-3:
                rec["n1_flag"]="N1_ALIAS_CONSISTENT"
            elif best[0]>=3:
                rec["n1_flag"]="N1_ALIAS_WEAK"
            else:
                rec["n1_flag"]="N1_INCONSISTENT"
        except Exception as ex:
            rec["n1_flag"]="ERROR:"+repr(ex)[:120]
        rows.append(rec); print(rec,flush=True)
    N=pd.DataFrame(rows)
    M=C.merge(N,on=["unit","star"],how="left")
    M.to_csv(os.path.join(WORK,"candidates_n1.csv"),index=False)
    N.to_csv(os.path.join(WORK,"n1alias.csv"),index=False)
    lines=[f"candidates={len(C)}"]
    if len(N):
        for k,v in N.n1_flag.value_counts(dropna=False).items(): lines.append(f" {k}: {int(v)}")
    open(os.path.join(WORK,"summary02.txt"),"w").write("\n".join(lines)+"\n")
    print("\n".join(lines),flush=True)
if __name__=="__main__": main()
