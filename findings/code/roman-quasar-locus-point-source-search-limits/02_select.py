import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, glob, json
from scipy.spatial import cKDTree
BASE="the project root"; OUT=f"{BASE}/work/muse_qsolocus/results"
os.makedirs(OUT,exist_ok=True)
def mag(f): return 31.4-2.5*np.log10(np.where(np.asarray(f)>0,np.asarray(f),np.nan))
def unit(ra,dec):
    r=np.deg2rad(ra); d=np.deg2rad(dec)
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
def tier_of(m):
    t=np.full(len(m),"X",dtype=object)
    t[(m>=19)&(m<23)]="A"; t[(m>=23)&(m<25)]="B"; t[(m>=25)&(m<=26.5)]="C"
    return t
summary={}
funnel=[]

def scramble_counts(c1,c2,c3,box):
    # box = [(lo1,hi1),(lo2,hi2),(lo3,hi3)] ; c arrays same len
    rng=np.random.default_rng(20261212); counts=[]
    C=np.column_stack([c1,c2,c3]); n=len(C)
    if n==0: return counts
    for i in range(10):
        P=np.column_stack([C[rng.permutation(n),j] for j in range(3)])
        ok=np.ones(n,bool)
        for j in range(3):
            lo,hi=box[j]; ok &= (P[:,j]>=lo)&(P[:,j]<=hi)
        counts.append(int(ok.sum()))
    return counts

# ---------- 1062 / 1084 masters ----------
for prog in ["1062","1084"]:
    filts=["f062","f087","f106","f129","f158","f184"] if prog=="1062" else ["f087","f106","f129","f158","f184"]
    cols=["ra","dec","cell","x","y"]
    for f in filts:
        for p in ["psf","f2","e2","ext","r50","fwhm","ndet","nsn5","ncov","flag"]:
            cols.append(f"{p}_{f}")
    frames=[]
    for fn in sorted(glob.glob(f"{BASE}/work/highz/master/{prog}_*.parquet")):
        import pyarrow.parquet as pq
        names=pq.read_schema(fn).names
        use=[c for c in cols if c in names]
        frames.append(pd.read_parquet(fn,columns=use))
    M=pd.concat(frames,ignore_index=True)
    print(prog,"rows",len(M),flush=True)
    for f in filts:
        if f"psf_{f}" not in M: M[f"psf_{f}"]=np.nan
        if f"e2_{f}" not in M: M[f"e2_{f}"]=np.nan
        if f"f2_{f}" not in M: M[f"f2_{f}"]=np.nan
        M[f"m_{f}"]=mag(M[f"psf_{f}"].values)
        M[f"sn_{f}"]=M[f"f2_{f}"].values/np.where(M[f"e2_{f}"].values>0,M[f"e2_{f}"].values,np.nan)
    M["magtier"]=tier_of(M["m_f158"].values)
    # tier assignment for 1084
    defs=[]
    if prog=="1062":
        defs=[("1062P",["f062","f106","f129","f158","f184"],{"f158":10,"f106":8,"f062":8,"f129":5,"f184":5},
               [(-0.40,1.05),(-0.35,0.50),(-0.35,0.45)],[("f062","f158"),("f106","f158"),("f158","f184")],"f062-f158")]
    else:
        defs=[("1084A",["f087","f106","f129","f158","f184"],{"f158":10,"f106":8,"f087":8,"f129":5,"f184":5},
               [(-0.50,0.60),(-0.35,0.50),(-0.35,0.45)],[("f087","f158"),("f106","f158"),("f158","f184")],"f087-f158"),
              ("1084B",["f106","f129","f158","f184"],{"f158":10,"f106":8,"f129":5,"f184":5},
               [(-0.10,0.40),(-0.15,0.35),(-0.35,0.45)],[("f106","f158"),("f129","f158"),("f158","f184")],"f106-f158")]
    prog_pass=[]
    for tname,req,sncuts,box,pairs,prim in defs:
        ok=np.ones(len(M),bool)
        for f in req:
            ok &= np.isfinite(M[f"m_{f}"].values)&(M[f"sn_{f}"].values>=sncuts[f])
        if tname=="1084A":
            pass
        elif tname=="1084B":
            # exclude usable-F087 sources (they belong to Tier A eligibility)
            ok &= ~((M["sn_f087"].values>=8)&np.isfinite(M["m_f087"].values))
        point = ok & (M["ext_f158"].values<0.20)&(M["ext_f106"].values<0.50)
        extg  = ok & (M["ext_f158"].values>=0.50)
        ndet2 = M["ndet_f158"].values>=2
        cols_c=[(M[f"m_{a}"].values-M[f"m_{b}"].values) for a,b in pairs]
        def inbox(shift=0.0,base=None):
            cs = cols_c if base is None else base
            o=np.ones(len(M),bool)
            for j,(lo,hi) in enumerate(box):
                s=shift if j==0 else 0.0
                o &= (cs[j]>=lo+s)&(cs[j]<=hi+s)
            return o
        real=inbox()
        for mt in ["A","B","C"]:
            inmt = M["magtier"].values==mt
            base = point & ndet2 & inmt
            row=dict(prog=prog,tier=tname,magtier=mt,master_rows=int(len(M)),
                     clean_point=int((point&inmt).sum()),clean_ndet2=int(base.sum()),
                     real=int((base&real).sum()))
            for sh in [0.7,-0.7,1.4]:
                row[f"shift{sh:+.1f}"]=int((base&inbox(sh)).sum())
            # scrambled within magtier on base subset
            idx=np.where(base)[0]
            if len(idx):
                sc=scramble_counts(cols_c[0][idx],cols_c[1][idx],cols_c[2][idx],box)
                row["scramble_mean"]=float(np.mean(sc)); row["scramble_std"]=float(np.std(sc)); row["scramble_counts"]=";".join(map(str,sc))
            else:
                row["scramble_mean"]=0.0; row["scramble_std"]=0.0; row["scramble_counts"]=""
            row["extended_gauge"]=int((extg&ndet2&inmt&real).sum())
            row["point_single_ndet"]=int((point&inmt&~ndet2&real).sum())
            funnel.append(row)
            print(row,flush=True)
        # passers (ndet>=2) all mag tiers
        sel = point & ndet2 & real & np.isin(M["magtier"].values,["A","B","C"])
        idx=np.where(sel)[0]
        keep=["ra","dec","cell","x","y","magtier"]+[f"m_{f}" for f in filts]+[f"ext_{f}" for f in filts]+[f"r50_{f}" for f in filts]+[f"fwhm_{f}" for f in filts]+[f"ndet_{f}" for f in filts]+[f"sn_{f}" for f in filts]+["flag_f158","ndet_f158"]
        keep=list(dict.fromkeys([c for c in keep if c in M.columns]))
        P=M.iloc[idx][keep].copy()
        P["tier"]=tname; P["prog"]=prog
        for j,(a,b) in enumerate(pairs): P[f"c{j+1}_{a}-{b}"]=cols_c[j][idx]
        # neighbour distance to clean point sample (all tiers, this prog)
        clean_idx=np.where(point&ndet2)[0]
        if len(P) and len(clean_idx):
            tree=cKDTree(unit(M.ra.values[clean_idx],M.dec.values[clean_idx]))
            d,_=tree.query(unit(P.ra.values,P.dec.values),k=2)
            P["nn_arcsec"]=np.rad2deg(d[:,1])*3600.0
        prog_pass.append(P)
        print(prog,tname,"passers",len(P),flush=True)
    if prog_pass:
        All=pd.concat(prog_pass,ignore_index=True)
        All.to_csv(f"{OUT}/passers_{prog}.csv",index=False)
    del M

# ---------- 1049 ----------
try:
    S=pd.read_parquet(f"{BASE}/work/muse_redcompact/sample_1049.parquet")
    EE={"f062":0.80,"f158":0.62}
    S["m_f062"]=mag(S.f_f062.values/EE["f062"]); S["m_f158"]=mag(S.f_f158.values/EE["f158"])
    S["sn_f062"]=S.f_f062.values/np.where(S.e_f062.values>0,S.e_f062.values,np.nan)
    S["sn_f158"]=S.f_f158.values/np.where(S.e_f158.values>0,S.e_f158.values,np.nan)
    S["magtier"]=tier_of(S.m_f158.values)
    S["c1"]=S.m_f062.values-S.m_f158.values
    ok=np.isfinite(S.c1.values)&(S.sn_f158.values>=8)&(S.sn_f062.values>=3)
    point=ok&(S.ext_f158.values<0.5); extg=ok&(S.ext_f158.values>=0.5)
    ndet2=S.ndet_f158.values>=2
    boxlo,boxhi=-0.40,1.05
    for mt in ["A","B","C"]:
        inmt=S.magtier.values==mt; base=point&ndet2&inmt
        row=dict(prog="1049",tier="1049S",magtier=mt,master_rows=int(len(S)),
                 clean_point=int((point&inmt).sum()),clean_ndet2=int(base.sum()),
                 real=int((base&(S.c1.values>=boxlo)&(S.c1.values<=boxhi)).sum()))
        for sh in [0.7,-0.7,1.4]:
            row[f"shift{sh:+.1f}"]=int((base&(S.c1.values>=boxlo+sh)&(S.c1.values<=boxhi+sh)).sum())
        idx=np.where(base)[0]
        if len(idx):
            rng=np.random.default_rng(20261212); sc=[]
            cc=S.c1.values[idx]
            for i in range(10):
                p=cc[rng.permutation(len(cc))]; sc.append(int(((p>=boxlo)&(p<=boxhi)).sum()))
            row["scramble_mean"]=float(np.mean(sc)); row["scramble_std"]=float(np.std(sc)); row["scramble_counts"]=";".join(map(str,sc))
        else:
            row["scramble_mean"]=0.0; row["scramble_std"]=0.0; row["scramble_counts"]=""
        row["extended_gauge"]=int((extg&ndet2&inmt&(S.c1.values>=boxlo)&(S.c1.values<=boxhi)).sum())
        row["point_single_ndet"]=int((point&inmt&~ndet2&(S.c1.values>=boxlo)&(S.c1.values<=boxhi)).sum())
        funnel.append(row); print(row,flush=True)
    sel=point&ndet2&(S.c1.values>=boxlo)&(S.c1.values<=boxhi)&np.isin(S.magtier.values,["A","B","C"])
    keep=["ra","dec","cell","x","y","magtier","m_f062","m_f158","c1","sn_f062","sn_f158","ext_f158","ext_f062","r50_f158","fwhm_f158","ndet_f158","ndet_f062","nn_arcsec","brightdist_arcsec"]
    P=S.loc[sel,[c for c in keep if c in S.columns]].copy(); P["tier"]="1049S"; P["prog"]="1049"
    P.to_csv(f"{OUT}/passers_1049.csv",index=False); print("1049 passers",len(P),flush=True)
except Exception as e:
    print("1049 FAILED",repr(e),flush=True)

F=pd.DataFrame(funnel); F.to_csv(f"{OUT}/funnel.csv",index=False); print(F.to_string(),flush=True)

# ---------- positive-control recovery ----------
rec=[]
for prog in ["1062","1084","1049"]:
    fn=f"{OUT}/positive_{prog}.csv"
    if not os.path.exists(fn): continue
    R=pd.read_csv(fn)
    if prog in ("1062","1084"):
        pre="M_"
        def get(c):
            return R[f"{pre}{c}"].values if f"{pre}{c}" in R else np.full(len(R),np.nan)
        for f in ["f062","f087","f106","f129","f158","f184"]:
            R[f"m_{f}"]=mag(get(f"psf_{f}"))
            e=get(f"e2_{f}"); R[f"sn_{f}"]=get(f"f2_{f}")/np.where(e>0,e,np.nan)
        cleanlier = (get("ext_f158")<0.20)&(get("ext_f106")<0.50)
        def trial(name,req,snc,box,pairs):
            ok=np.ones(len(R),bool)
            for f in req: ok&=np.isfinite(R[f"m_{f}"].values)&(R[f"sn_{f}"].values>=snc.get(f,5))
            okc=ok&cleanlier&(get("ndet_f158")>=2)
            inbox=np.ones(len(R),bool)
            for j,(a,b) in enumerate(pairs):
                lo,hi=box[j]; cc=R[f"m_{a}"].values-R[f"m_{b}"].values
                inbox&=(cc>=lo)&(cc<=hi)
            rec.append(dict(prog=prog,trial=name,controls=len(R),clean=int(okc.sum()),inbox=int((okc&inbox).sum()),
                            clean_frac=float(okc.mean()) if len(R) else 0, inbox_of_clean=float((okc&inbox).sum()/okc.sum()) if okc.sum() else 0))
        if prog=="1062":
            trial("1062P",["f062","f106","f129","f158","f184"],{"f158":10,"f106":8,"f062":8,"f129":5,"f184":5},
                  [(-0.40,1.05),(-0.35,0.50),(-0.35,0.45)],[("f062","f158"),("f106","f158"),("f158","f184")])
        else:
            trial("1084A",["f087","f106","f129","f158","f184"],{"f158":10,"f106":8,"f087":8,"f129":5,"f184":5},
                  [(-0.50,0.60),(-0.35,0.50),(-0.35,0.45)],[("f087","f158"),("f106","f158"),("f158","f184")])
            trial("1084B",["f106","f129","f158","f184"],{"f158":10,"f106":8,"f129":5,"f184":5},
                  [(-0.10,0.40),(-0.15,0.35),(-0.35,0.45)],[("f106","f158"),("f129","f158"),("f158","f184")])
    else:
        # 1049: columns S_f_f062 etc and cats for subsets
        def sget(c): return R[f"S_{c}"].values if f"S_{c}" in R else np.full(len(R),np.nan)
        R["m_f062"]=mag(sget("f_f062")/0.80); R["m_f158"]=mag(sget("f_f158")/0.62)
        R["sn_f062"]=sget("f_f062")/np.where(sget("e_f062")>0,sget("e_f062"),np.nan)
        R["sn_f158"]=sget("f_f158")/np.where(sget("e_f158")>0,sget("e_f158"),np.nan)
        c1=R.m_f062.values-R.m_f158.values
        ok=np.isfinite(c1)&(R.sn_f158.values>=8)&(R.sn_f062.values>=3)&(sget("ext_f158")<0.5)&(sget("ndet_f158")>=2)
        inbox=(c1>=-0.40)&(c1<=1.05)
        rec.append(dict(prog=prog,trial="1049S-all",controls=len(R),clean=int(ok.sum()),inbox=int((ok&inbox).sum()),
                        clean_frac=float(ok.mean()) if len(R) else 0, inbox_of_clean=float((ok&inbox).sum()/ok.sum()) if ok.sum() else 0))
        cats=R["cats"].fillna("").astype(str)
        for sub in ["milliquas","desi","dr16q","gaiaqso","csc21"]:
            m=cats.str.contains(sub).values
            if m.sum():
                rec.append(dict(prog=prog,trial=f"1049S-{sub}",controls=int(m.sum()),clean=int((ok&m).sum()),inbox=int((ok&inbox&m).sum()),
                                clean_frac=float((ok&m).sum()/m.sum()), inbox_of_clean=float((ok&inbox&m).sum()/max((ok&m).sum(),1))))
RC=pd.DataFrame(rec); RC.to_csv(f"{OUT}/positive_recovery.csv",index=False); print(RC.to_string(),flush=True)
print("DONE")
