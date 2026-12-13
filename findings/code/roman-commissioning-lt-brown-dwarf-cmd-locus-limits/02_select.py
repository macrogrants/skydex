import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
rng=np.random.default_rng(20261213)
OUT="work/muse_bdseq/results"
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
def tier(m): return np.where((m>=18)&(m<23),"A",np.where((m>=23)&(m<25),"B",np.where((m>=25)&(m<26.5),"C","out")))
FILTS=["f087","f106","f129","f158","f184"]
BOX2=(-0.80,1.30); BOX3=(-1.30,0.90); BOX4=(-1.80,0.80)
def inbox(c1,c2,c3,c4,thr=1.50):
    return (c1>=thr)&(c2>=BOX2[0])&(c2<=BOX2[1])&(c3>=BOX3[0])&(c3<=BOX3[1])&(c4>=BOX4[0])&(c4<=BOX4[1])
rows=[]; cutflow=[]; injrows=[]
anchors={
 "T7_published":dict(c1=2.36,c2=-0.02,c3=-0.51,c4=-0.94),
 "T6_published":dict(c1=2.20,c2=0.01,c3=-0.98,c4=-0.66),
 "lateL_stated":dict(c1=1.90,c2=0.90,c3=0.50,c4=0.30),
 "earlyL_boundary":dict(c1=1.55,c2=1.20,c3=0.80,c4=0.60),
}
for prog in (1062,1084):
    d=pd.read_parquet(f"{OUT}/calib_{prog}.parquet")
    m=np.isfinite(d.m_f158.values)&(d.m_f158.values>=15)&(d.m_f158.values<28)
    snmin={"f158":10,"f106":8,"f129":8,"f087":5,"f184":5}
    for f in FILTS:
        m&=np.isfinite(d[f"m_{f}"].values)&(d[f"psf_{f}"].values>0)&(d[f"sn_{f}"].values>=snmin[f])&(d[f"ndet_{f}"].values>=1)
    m&=(d.ext_f158.values<0.20)&(d.ext_f106.values<0.20)
    s=d[m].copy(); s["tier"]=tier(s.m_f158.values)
    s["C1"]=s.m_f087.values-s.m_f158.values; s["C2"]=s.m_f106.values-s.m_f158.values
    s["C3"]=s.m_f129.values-s.m_f158.values; s["C4"]=s.m_f158.values-s.m_f184.values
    if prog==1062 and "m_f062" in s: s["C062"]=s.m_f062.values-s.m_f158.values
    cutflow.append(dict(prog=prog,kind="clean",parent_rows=len(d),clean_rows=len(s),clean_A=int((s.tier=="A").sum()),clean_B=int((s.tier=="B").sum()),clean_C=int((s.tier=="C").sum()),out_tier=int((s.tier=="out").sum()),frac_flag158_nonzero=float(np.mean(s.flag_f158.values!=0)) if len(s) else np.nan,frac_bit30=float(np.mean(((s.flag_f158.values.astype(np.int64)>>30)&1)==1)) if len(s) else np.nan))
    print(prog,"parent",len(d),"clean",len(s),cutflow[-1],flush=True)
    for t in "ABC":
        st=s[s.tier==t]; real=inbox(st.C1.values,st.C2.values,st.C3.values,st.C4.values)
        ctrls={sh:int(inbox(st.C1.values,st.C2.values,st.C3.values,st.C4.values,thr=1.50+sh).sum()) for sh in (0.7,-0.7,1.4)}
        scr=[]; c1v=st.C1.values.copy()
        for i in range(20):
            p=rng.permutation(len(st)); scr.append(int(inbox(c1v[p],st.C2.values,st.C3.values,st.C4.values).sum()))
        print(f" {prog} tier{t} clean_n={len(st)} real={int(real.sum())} thr2.2={ctrls[0.7]} thr0.8={ctrls[-0.7]} thr2.9={ctrls[1.4]} scramble20_mean={np.mean(scr):.1f} std={np.std(scr):.1f}",flush=True)
        rows.append(dict(prog=prog,tier=t,clean_n=len(st),real=int(real.sum()),shift_p07=ctrls[0.7],shift_m07=ctrls[-0.7],shift_p14=ctrls[1.4],scramble_mean=float(np.mean(scr)),scramble_std=float(np.std(scr))))
    # extended gauge
    me=np.isfinite(d.m_f158.values)&(d.ext_f158.values>=0.5)
    for f in FILTS: me&=np.isfinite(d[f"m_{f}"].values)&(d[f"psf_{f}"].values>0)&(d[f"sn_{f}"].values>=snmin[f])
    e=d[me].copy(); e["tier"]=tier(e.m_f158.values)
    e["C1"]=e.m_f087.values-e.m_f158.values; e["C2"]=e.m_f106.values-e.m_f158.values; e["C3"]=e.m_f129.values-e.m_f158.values; e["C4"]=e.m_f158.values-e.m_f184.values
    for t in "ABC":
        et=e[e.tier==t]; b=inbox(et.C1.values,et.C2.values,et.C3.values,et.C4.values)
        print(f" {prog} EXTGAUGE tier{t} n={len(et)} inbox={int(b.sum())}",flush=True)
        cutflow.append(dict(prog=prog,kind="extgauge",tier=t,n=len(et),inbox=int(b.sum())))
    # passers all tiers
    b=inbox(s.C1.values,s.C2.values,s.C3.values,s.C4.values); p=s[b].copy(); p["prog"]=prog
    dd=d[np.isfinite(d.m_f158.values)].reset_index(drop=True)
    tree=cKDTree(sph(dd.ra.values,dd.dec.values))
    if len(p):
        dist,_=tree.query(sph(p.ra.values,p.dec.values),k=2); p["nn_parent_arcsec"]=dist[:,1]*206265
    else: p["nn_parent_arcsec"]=np.nan
    keep=["prog","tier","ra","dec","cell","C1","C2","C3","C4","nn_parent_arcsec"]+[c for c in p.columns if c.startswith(("m_","sn_","ext_","psf_","flag_","ndet_"))]
    if "C062" in p.columns: keep.append("C062")
    p[[c for c in keep if c in p.columns]].to_parquet(f"{OUT}/passers_{prog}.parquet",index=False)
    print(prog,"passers",len(p),p.tier.value_counts().to_dict() if len(p) else {},flush=True)
    # positive controls / gauges
    gw=pd.read_csv(f"{OUT}/gaia_controls_{prog}.csv") if os.path.exists(f"{OUT}/gaia_controls_{prog}.csv") else pd.DataFrame()
    def control_eval(sub,label):
        if not len(sub): print(f" {prog} {label} n=0"); return
        c1=sub["m_f087_roman"].values-sub["m_f158_roman"].values; c2=sub["m_f106_roman"].values-sub["m_f158_roman"].values
        c3=sub["m_f129_roman"].values-sub["m_f158_roman"].values; c4=sub["m_f158_roman"].values-sub["m_f184_roman"].values
        bb=inbox(c1,c2,c3,c4)
        clean=(sub.ext_f158_roman.values<0.2)&(np.isfinite(c1))&(sub.m_f158_roman.values>=18)&(sub.m_f158_roman.values<26.5)
        for f,snminv in snmin.items(): clean&=np.isfinite(sub[f"m_{f}_roman"].values)&(sub[f"sn_{f}_roman"].values>=snminv)
        print(f" {prog} CONTROL {label} matched={len(sub)} clean_tier={int(clean.sum())} inbox_clean={int((bb&clean).sum())}",flush=True)
        cutflow.append(dict(prog=prog,kind=label,matched=len(sub),clean_tier=int(clean.sum()),inbox_clean=int((bb&clean).sum())))
    if len(gw):
        for lab in gw["sample"].unique(): control_eval(gw[gw["sample"]==lab],lab)
    # catalogue-level injections: sigma from median parent sn in mag bin
    for mtarg in (20.0,22.0,24.0):
        sel=d[(d.m_f158>=mtarg-0.5)&(d.m_f158<mtarg+0.5)&(d.sn_f158>=10)]
        sig={}
        for f in FILTS:
            snv=sel[f"sn_{f}"].values; snv=snv[np.isfinite(snv)&(snv>0)]
            sig[f]=1.086/np.median(snv) if len(snv) else np.nan
        for name,a in anchors.items():
            n=200
            def draw(key,sigv): return a[key]+rng.normal(0,sigv,n)
            c1=draw("c1",np.hypot(sig["f087"],sig["f158"])); c2=draw("c2",np.hypot(sig["f106"],sig["f158"]))
            c3=draw("c3",np.hypot(sig["f129"],sig["f158"])); c4=draw("c4",np.hypot(sig["f158"],sig["f184"]))
            frac=float(inbox(c1,c2,c3,c4).mean())
            injrows.append(dict(prog=prog,m158=mtarg,anchor=name,frac_pass=frac,n=n,sig_f087=sig["f087"],sig_f158=sig["f158"]))
            print(f" INJECT {prog} m{mtarg} {name} frac={frac:.3f} sig087={sig["f087"]:.3f} sig158={sig["f158"]:.3f}",flush=True)
pd.DataFrame(rows).to_csv(f"{OUT}/counts_by_tier.csv",index=False)
pd.DataFrame(cutflow).to_csv(f"{OUT}/cutflow.csv",index=False)
pd.DataFrame(injrows).to_csv(f"{OUT}/injections.csv",index=False)
print("DONE02")
