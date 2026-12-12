"""Frozen carbon-star selection (work/muse_carbonstars/RULES.md 2026-12-12 20:14 UTC)
on muse_redcompact stacked samples (read-only). EE-corrected aper02 colours.
Controls: K1 magnitude+cell-matched colour shuffle x20, K2 blue mirror.
Loose near-miss counts for sensitivity (do not create candidates).
usage: 02_select.py [prog ...]   outputs funnel_carbon.csv, candidates_carbon.csv, calib_carbon.json
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json, sys, numpy as np, pandas as pd
EE=dict(f062=0.80,f087=0.79,f106=0.78,f129=0.71,f158=0.62,f184=0.52)
FILT=["f062","f087","f106","f129","f158","f184"]
rng=np.random.default_rng(20261212)
def magerr(f,e,filt):
    fc=f.astype("f8")/EE[filt]; ec=e.astype("f8")/EE[filt]
    m=31.4-2.5*np.log10(np.where(fc>0,fc,np.nan))
    me=np.where((fc>0)&(ec>0),2.5/np.log(10)*ec/np.where(fc>0,fc,np.nan),np.nan)
    return m,me
def colours(D,swap=None):
    out={}
    for filt in FILT:
        if f"f_{filt}" not in D: continue
        f=D[f"f_{filt}"].to_numpy("f8"); e=D[f"e_{filt}"].to_numpy("f8")
        if swap is not None and filt in swap: f,e=swap[filt]
        m,me=magerr(f,e,filt)
        out[f"m_{filt}"]=m; out[f"me_{filt}"]=me
        out[f"sn_{filt}"]=np.where(e>0,f/np.where(e>0,e,1),np.nan)
    return out
def passes(D,C,prog,mirror=False,loose=False):
    n=len(D); keep=np.ones(n,bool); steps={}
    def step(name,mask):
        nonlocal keep; keep=keep & mask; steps[name]=int(keep.sum())
    def col(a,b):
        if f"m_{a}" not in C or f"m_{b}" not in C: return np.full(n,np.nan),np.full(n,np.nan)
        return C[f"m_{a}"]-C[f"m_{b}"], np.sqrt(C[f"me_{a}"]**2+C[f"me_{b}"]**2)
    sn=lambda f: C.get(f"sn_{f}",np.full(n,np.nan))
    # C0
    m=np.isfinite(sn("f158"))&(sn("f158")>=10)
    if prog!="1049": m &= np.isfinite(sn("f087"))&(sn("f087")>=5)&np.isfinite(sn("f106"))&(sn("f106")>=5)&np.isfinite(sn("f184"))&(sn("f184")>=5)
    else: m &= np.isfinite(sn("f062"))&(sn("f062")>=3)
    step("C0_detect",m)
    step("C1_mag17p5_24", (C["m_f158"]>=17.5)&(C["m_f158"]<=24.0))
    sharp=D["sharp_f158"].to_numpy("f8"); ext=D["ext_f158"].to_numpy("f8")
    r50ok=D["_r50ok"].to_numpy(bool); fwhmok=D["_fwhmok"].to_numpy(bool); psff=D["psff_f158"].to_numpy("f8")
    step("C2_point", (sharp>=0.30)&(sharp<=1.30)&(ext<0.5)&r50ok&fwhmok&np.isin(psff,[0,1]))
    step("C3_artefact", (D["nn_arcsec"].to_numpy("f8")>=1.2)&(D["brightdist_arcsec"].to_numpy("f8")>5.0))
    if prog=="1049":
        c,ce=col("f062","f158")
        if mirror: c=-c
        thr=2.0 if loose else 3.0
        step("C5_f062_f158", (c>=thr)&(c>=3*ce)&(c<=7.0))
    else:
        c87,ce87=col("f087","f158"); c106,ce106=col("f106","f158"); c184,ce184=col("f158","f184"); c129,ce129=col("f129","f158")
        if mirror: c87,c106=-c87,-c106
        t87,t106,c106max=(1.0,0.5,2.5) if loose else (1.30,0.70,2.0)
        step("C4a_f087_f158", (c87>=t87)&(c87>=3*ce87))
        step("C4b_f106_f158_window", (c106>=t106)&(c106>=3*ce106)&(c106<=c106max))
        step("C4c_f158_f184_window", (c184>=-0.50)&(c184<=0.65))
        s129=np.isfinite(sn("f129"))&(sn("f129")>=5)
        step("C4d_f129_ifmeasured", (~s129)|((c129>=0.25)&(c129>=3*ce129*0)) if not mirror else (~s129)|(c129<=0.25))
        if prog=="1062":
            c62,ce62=col("f062","f158")
            if mirror: c62=-c62
            s62=np.isfinite(sn("f062"))&(sn("f062")>=3)
            step("C4e_f062_ifmeasured", (~s62)|((c62>=2.0)&(c62>=3*ce62)))
    return keep,steps
def calib_for(D):
    cal={}
    for filt in ["f158"]:
        f=D[f"f_{filt}"].to_numpy("f8"); e=D[f"e_{filt}"].to_numpy("f8"); sn=np.where(e>0,f/np.where(e>0,e,1),np.nan); ext=D[f"ext_{filt}"].to_numpy("f8"); sel=(sn>=30)&(ext<0.5)
        cal[filt]=dict(r50=float(np.nanmedian(D[f"r50_{filt}"].to_numpy("f8")[sel])),fwhm=float(np.nanmedian(D[f"fwhm_{filt}"].to_numpy("f8")[sel])),n=int(sel.sum()))
    return cal
PROGS=sys.argv[1:] or ["1062","1084","1049"]
allcand=[]; funnel=[]; calib_all={}
for prog in PROGS:
    D=pd.read_parquet(f"work/muse_redcompact/sample_{prog}.parquet")
    cal=calib_for(D); calib_all[prog]=cal; print(prog,"sample",len(D),"calib",cal,flush=True)
    r50med=cal["f158"]["r50"]; fwhmmed=cal["f158"]["fwhm"]
    D["_r50ok"]=((D.r50_f158>=0.5*r50med)&(D.r50_f158<=1.6*r50med)).fillna(False)
    D["_fwhmok"]=((D.fwhm_f158>=0.5*fwhmmed)&(D.fwhm_f158<=1.6*fwhmmed)).fillna(False)
    C=colours(D); keep,steps=passes(D,C,prog); n0=len(D)
    print(prog,"real",steps,flush=True)
    for k,v in steps.items(): funnel.append(dict(prog=prog,control="real",step=k,n=v,n0=n0,sd=np.nan))
    kl,stepsl=passes(D,C,prog,loose=True)
    funnel.append(dict(prog=prog,control="loose_nearmiss",step=list(stepsl)[-1],n=list(stepsl.values())[-1],n0=n0,sd=np.nan))
    km,stepsm=passes(D,C,prog,mirror=True)
    for k,v in stepsm.items(): funnel.append(dict(prog=prog,control="blue_mirror",step=k,n=v,n0=n0,sd=np.nan))
    print(prog,"loose final",list(stepsl.values())[-1],"mirror final",list(stepsm.values())[-1],flush=True)
    # K1 shuffle x20 within (cell, int m158 bin)
    non158=[f for f in FILT if f!="f158" and f"f_{f}" in D]
    pool=np.isfinite(C["sn_f158"])&(C["sn_f158"]>=8)
    for f in non158: pool &= np.isfinite(D[f"f_{f}"].to_numpy("f8"))
    if prog=="1049": pool &= np.isfinite(D["f_f062"].to_numpy("f8"))
    mb=np.floor(C["m_f158"]).astype("i8")
    keys=pd.Series(list(zip(D.cell.to_numpy(),mb)))
    pool_idx=np.where(pool)[0]
    groups={}
    for idx in pool_idx: groups.setdefault((D.cell.iat[idx],int(mb[idx])),[]).append(idx)
    groups={k:np.array(v) for k,v in groups.items() if len(v)>=2}
    src_f={f:D[f"f_{f}"].to_numpy("f8").copy() for f in non158}; src_e={f:D[f"e_{f}"].to_numpy("f8").copy() for f in non158}
    shuf={k:[] for k in steps}
    for it in range(20):
        new_f={f:src_f[f].copy() for f in non158}; new_e={f:src_e[f].copy() for f in non158}
        for idx in groups.values():
            perm=rng.permutation(idx)
            for f in non158: new_f[f][idx]=src_f[f][perm]; new_e[f][idx]=src_e[f][perm]
        swap={f:(new_f[f],new_e[f]) for f in non158}
        ks,stepss=passes(D,colours(D,swap=swap),prog)
        for k in shuf: shuf[k].append(stepss.get(k,0))
    for k,arr in shuf.items(): funnel.append(dict(prog=prog,control="colour_shuffle_magmatch_x20",step=k,n=float(np.mean(arr)),n0=n0,sd=float(np.std(arr,ddof=1))))
    print(prog,"shuffle final mean",float(np.mean(shuf[list(shuf)[-1]])),flush=True)
    if keep.sum():
        sub=D[keep].copy()
        for kk in C: sub[kk]=C[kk][keep]
        def cc(a,b): return C[f"m_{a}"][keep]-C[f"m_{b}"][keep]
        for a,b,nm in [("f087","f158","c087_158"),("f106","f158","c106_158"),("f129","f158","c129_158"),("f158","f184","c158_184"),("f062","f158","c062_158")]:
            if f"m_{a}" in C and f"m_{b}" in C: sub[nm]=cc(a,b)
        allcand.append(sub)
F=pd.DataFrame(funnel); F.to_csv("work/muse_carbonstars/funnel_carbon.csv",index=False); print(F.to_string())
json.dump(calib_all,open("work/muse_carbonstars/calib_carbon.json","w"),indent=1)
cand=pd.concat(allcand,ignore_index=True) if allcand else pd.DataFrame()
cand.to_csv("work/muse_carbonstars/candidates_carbon.csv",index=False)
print("candidates",len(cand))
if len(cand):
    cols=[c for c in ["prog","cell","ra","dec","m_f158","sn_f158","m_f087","m_f106","m_f158","m_f184","c087_158","c106_158","c129_158","c158_184","c062_158","sharp_f158","r50_f158","fwhm_f158","ext_f158","nn_arcsec","brightdist_arcsec","ndet_f158","ndates_f158","ndates_f087","ndates_f106","ndates_f184","t0_f158","t1_f158"] if c in cand]
    print(cand[cols].to_string())
