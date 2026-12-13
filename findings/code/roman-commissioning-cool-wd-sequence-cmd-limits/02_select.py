import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
rng=np.random.default_rng(20261213)
OUT="work/muse_wdcool/results"
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
def tier(m):
    return np.where((m>=18)&(m<23),"A",np.where((m>=23)&(m<25),"B",np.where((m>=25)&(m<26.5),"C","out")))
rows=[]; cutflow=[]
for prog in (1062,1084):
    d=pd.read_parquet(f"{OUT}/calib_{prog}.parquet")
    if prog==1062:
        req=[("f062",10),("f158",10),("f106",8)]; c1f,c2f="f062","f106"; box1=(0.30,2.00); box2=(-0.60,0.40); blue1=(-2.0,0.30)
    else:
        req=[("f087",10),("f158",10)]; c1f,c2f="f087","f106"; box1=(0.30,1.30); box2=(-0.60,0.60); blue1=None
    m=np.isfinite(d.m_f158.values)&(d.m_f158.values>=15)&(d.m_f158.values<28)
    for f,snmin in req:
        m&=np.isfinite(d[f"m_{f}"].values)&(d[f"psf_{f}"].values>0)&(d[f"sn_{f}"].values>=snmin)&(d[f"ndet_{f}"].values>=1)
    m&=(d.ext_f158.values<0.20)&(d[f"ext_{c1f}"].values<0.20)
    s=d[m].copy(); s["tier"]=tier(s.m_f158.values)
    s["C1"]=s[f"m_{c1f}"].values-s.m_f158.values
    if prog==1062:
        s["C2"]=s[f"m_{c2f}"].values-s.m_f158.values
    else:
        ok=np.isfinite(s[f"m_{c2f}"].values)&(s[f"psf_{c2f}"].values>0)&(s[f"sn_{c2f}"].values>=8)
        s["C2"]=np.where(ok, s[f"m_{c2f}"].values-s.m_f158.values, np.nan)
    cutflow.append(dict(prog=prog,parent_rows=len(d),clean_rows=len(s),
        frac_flag158_nonzero=float(np.mean(s.flag_f158.values!=0)) if len(s) else np.nan,
        frac_bit30=float(np.mean(((s.flag_f158.values.astype(np.int64)>>30)&1)==1)) if len(s) else np.nan))
    print(prog,"parent",len(d),"clean",len(s),cutflow[-1],flush=True)
    def inbox(c1,c2):
        b=(c1>=box1[0])&(c1<=box1[1])
        if prog==1062: b&=np.isfinite(c2)&(c2>=box2[0])&(c2<=box2[1])
        else: b&=~np.isfinite(c2)|((c2>=box2[0])&(c2<=box2[1]))
        return b
    for t in "ABC":
        st=s[s.tier==t]
        real=inbox(st.C1.values,st.C2.values)
        ctrls={}
        for sh in (+0.7,-0.7,+1.4):
            ctrls[sh]=int(inbox(st.C1.values-sh,st.C2.values).sum())
        scr=[]; c1v=st.C1.values.copy(); c2v=st.C2.values.copy()
        for i in range(20):
            p=rng.permutation(len(st)); scr.append(int(inbox(c1v[p],c2v).sum()))
        print(f" {prog} tier{t} clean_n={len(st)} real={int(real.sum())} shift+0.7={ctrls[0.7]} shift-0.7={ctrls[-0.7]} shift+1.4={ctrls[1.4]} scramble20_mean={np.mean(scr):.1f} std={np.std(scr):.1f}",flush=True)
        rows.append(dict(prog=prog,tier=t,clean_n=len(st),real=int(real.sum()),shift_p07=ctrls[0.7],shift_m07=ctrls[-0.7],shift_p14=ctrls[1.4],scramble_mean=float(np.mean(scr)),scramble_std=float(np.std(scr))))
    # extended gauge
    me=np.isfinite(d.m_f158.values)&(d.ext_f158.values>=0.5)
    for f,snmin in req:
        me&=np.isfinite(d[f"m_{f}"].values)&(d[f"psf_{f}"].values>0)&(d[f"sn_{f}"].values>=snmin)&(d[f"ndet_{f}"].values>=1)
    e=d[me].copy(); e["tier"]=tier(e.m_f158.values); e["C1e"]=e[f"m_{c1f}"].values-e.m_f158.values
    e["C2e"]=e[f"m_{c2f}"].values-e.m_f158.values if prog==1062 else np.where(np.isfinite(e[f"m_{c2f}"].values)&(e[f"sn_{c2f}"].values>=8),e[f"m_{c2f}"].values-e.m_f158.values,np.nan)
    for t in "ABC":
        et=e[e.tier==t]; b=inbox(et.C1e.values,et.C2e.values)
        print(f" {prog} EXTGAUGE tier{t} n={len(et)} inbox={int(b.sum())}",flush=True)
        cutflow.append(dict(prog=prog,kind="extgauge",tier=t,n=len(et),inbox=int(b.sum())))
    # passers
    b=inbox(s.C1.values,s.C2.values); p=s[b].copy(); p["prog"]=prog
    dd=d[np.isfinite(d.m_f158.values)].reset_index(drop=True)
    tree=cKDTree(sph(dd.ra.values,dd.dec.values))
    if len(p):
        dist,_idx=tree.query(sph(p.ra.values,p.dec.values),k=2); p["nn_parent_arcsec"]=dist[:,1]*206265
    else: p["nn_parent_arcsec"]=np.nan
    keep=["prog","tier","ra","dec","cell","C1","C2","nn_parent_arcsec"]+[c for c in p.columns if c.startswith(("m_","sn_","ext_","psf_","flag_","ndet_"))]
    p=p[[c for c in keep if c in p.columns]].drop_duplicates(subset=["ra","dec"],keep="first") if False else p[[c for c in keep if c in p.columns]]
    p.to_parquet(f"{OUT}/passers_{prog}.parquet",index=False)
    print(prog,"passers",len(p),p.tier.value_counts().to_dict() if len(p) else {},flush=True)
    # positive controls from calib gaia file
    gw=pd.read_csv(f"{OUT}/gaia_coolwd_calib_{prog}.csv")
    def control_eval(sub,label):
        if not len(sub): print(f" {prog} {label} n=0"); return
        c1=sub[f"m_{c1f}_roman"].values-sub["m_f158_roman"].values
        c2=sub[f"m_{c2f}_roman"].values-sub["m_f158_roman"].values
        c2v=c2
        bb=inbox(c1,c2v)
        clean=(sub.ext_f158_roman.values<0.2)&(sub[f"ext_{c1f}_roman"].values<0.2)&(sub.m_f158_roman.values>=18)&(sub.m_f158_roman.values<26.5)&np.isfinite(c1)
        # wdseq blue box for boundary
        if prog==1062:
            blue=(c1>=blue1[0])&(c1<=blue1[1])&(c2<=0.10)
        else:
            f106=sub["m_f106_roman"].values-sub["m_f158_roman"].values
            blue=(f106>=-1.5)&(f106<=0.10)&np.isfinite(f106)
        print(f" {prog} CONTROL {label} matched={len(sub)} clean_tier={int(clean.sum())} inbox_cool_clean={int((bb&clean).sum())} inbox_blue_clean={int((blue&clean&np.isfinite(c1)).sum())}",flush=True)
        cutflow.append(dict(prog=prog,kind=label,matched=len(sub),clean_tier=int(clean.sum()),inbox_cool=int((bb&clean).sum()),inbox_blue=int((blue&clean).sum())))
    strict=gw[(gw.MG>13.0)&(gw.bp_rp>=0.8)&(gw.bp_rp<=2.2)]
    control_eval(strict,"strict_cool_MG13")
    loose=gw.copy()
    control_eval(loose,"loose_red_MG95_MSgauge")
    inter=gw[(gw.MG>11)&(gw.bp_rp>=0.8)&(gw.bp_rp<=2.2)]
    control_eval(inter,"inter_MG11")
pd.DataFrame(rows).to_csv(f"{OUT}/counts_by_tier.csv",index=False)
pd.DataFrame(cutflow).to_csv(f"{OUT}/cutflow.csv",index=False)
print("DONE02")
