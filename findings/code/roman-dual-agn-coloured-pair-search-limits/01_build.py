import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, glob, json
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagn/results"
os.makedirs(OUT,exist_ok=True)
def mag(f): return 31.4-2.5*np.log10(np.where(np.asarray(f)>0,np.asarray(f),np.nan))
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra)); d=np.deg2rad(np.asarray(dec))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
# theta unit test: hand pair 10 arcsec in dec
u=unit([10.0,10.0],[20.0,20.0+10/3600.0]); th=np.rad2deg(np.arccos(np.clip(u[0]@u[1],-1,1)))*3600
print(f"UNITTEST theta hand 10as pair -> {th:.4f} arcsec",flush=True); assert abs(th-10)<0.01
# hand pair 10as in RA at dec=60 (cos scaling): dra=20as
u=unit([10.0,10.0+20/3600.0],[60.0,60.0]); th2=np.rad2deg(np.arccos(np.clip(u[0]@u[1],-1,1)))*3600
print(f"UNITTEST theta hand RA pair at dec60 -> {th2:.4f} arcsec",flush=True); assert abs(th2-10)<0.05

F=pd.read_csv(f"{BASE}/work/muse_qsolocus/results/funnel.csv",dtype={"prog":str})
def tier_of(m):
    t=np.full(len(m),"X",dtype=object); t[(m>=19)&(m<23)]="A"; t[(m>=23)&(m<25)]="B"; t[(m>=25)&(m<=26.5)]="C"; return t

meta={}
checks=[]
for prog in ["1062","1084"]:
    filts=["f062","f087","f106","f129","f158","f184"] if prog=="1062" else ["f087","f106","f129","f158","f184"]
    cols=["ra","dec","cell","x","y"]
    for f in filts:
        for p in ["psf","f2","e2","ext","ndet","flag"]:
            cols.append(f"{p}_{f}")
    frames=[]; cells=set()
    for fn in sorted(glob.glob(f"{BASE}/work/highz/master/{prog}_*.parquet")):
        import pyarrow.parquet as pq
        names=pq.read_schema(fn).names; use=[c for c in cols if c in names]
        d=pd.read_parquet(fn,columns=use); frames.append(d); cells.update(d.cell.astype(str).unique().tolist())
    M=pd.concat(frames,ignore_index=True); del frames
    print(prog,"rows",len(M),"distinct cells",len(cells),flush=True)
    meta[prog]=dict(master_rows=int(len(M)),distinct_cells=int(len(cells)),footprint_deg2_approx=float(len(cells)*0.0733**2))
    for f in filts:
        for c in [f"psf_{f}",f"f2_{f}",f"e2_{f}",f"ext_{f}",f"ndet_{f}",f"flag_{f}"]:
            if c not in M: M[c]=np.nan
        M[f"m_{f}"]=mag(M[f"psf_{f}"].values)
        M[f"sn_{f}"]=M[f"f2_{f}"].values/np.where(M[f"e2_{f}"].values>0,M[f"e2_{f}"].values,np.nan)
    M["magtier"]=tier_of(M["m_f158"].values)
    if prog=="1062":
        defs=[("1062P",["f062","f106","f129","f158","f184"],{"f158":10,"f106":8,"f062":8,"f129":5,"f184":5},
               [(-0.40,1.05),(-0.35,0.50),(-0.35,0.45)],[("f062","f158"),("f106","f158"),("f158","f184")])]
    else:
        defs=[("1084A",["f087","f106","f129","f158","f184"],{"f158":10,"f106":8,"f087":8,"f129":5,"f184":5},
               [(-0.50,0.60),(-0.35,0.50),(-0.35,0.45)],[("f087","f158"),("f106","f158"),("f158","f184")]),
              ("1084B",["f106","f129","f158","f184"],{"f158":10,"f106":8,"f129":5,"f184":5},
               [(-0.10,0.40),(-0.15,0.35),(-0.35,0.45)],[("f106","f158"),("f129","f158"),("f158","f184")])]
    for tname,req,sncuts,box,pairs in defs:
        ok=np.ones(len(M),bool)
        for f in req: ok &= np.isfinite(M[f"m_{f}"].values)&(M[f"sn_{f}"].values>=sncuts[f])
        if tname=="1084B": ok &= ~((M["sn_f087"].values>=8)&np.isfinite(M["m_f087"].values))
        point=ok&(M["ext_f158"].values<0.20)&(M["ext_f106"].values<0.50)
        ndet2=M["ndet_f158"].values>=2
        cols_c=[M[f"m_{a}"].values-M[f"m_{b}"].values for a,b in pairs]
        inbox=np.ones(len(M),bool)
        for j,(lo,hi) in enumerate(box): inbox&=(cols_c[j]>=lo)&(cols_c[j]<=hi)
        for mt in ["A","B","C"]:
            inmt=M["magtier"].values==mt
            crow=F[(F.prog==prog)&(F.tier==tname)&(F.magtier==mt)]
            exp_clean=int(crow.clean_ndet2.iloc[0]) if len(crow) else -1
            exp_real=int(crow.real.iloc[0]) if len(crow) else -1
            got_clean=int((point&ndet2&inmt).sum()); got_real=int((point&ndet2&inmt&inbox).sum())
            checks.append(dict(prog=prog,tier=tname,magtier=mt,exp_clean_ndet2=exp_clean,got_clean_ndet2=got_clean,exp_real=exp_real,got_real=got_real,match=bool(got_clean==exp_clean and got_real==exp_real)))
            print(prog,tname,mt,"clean",got_clean,"exp",exp_clean,"real",got_real,"exp",exp_real,flush=True)
        keep=["ra","dec","cell","x","y","magtier"]+[f"m_{f}" for f in filts]+[f"ext_{f}" for f in filts]+[f"ndet_{f}" for f in filts]+[f"sn_{f}" for f in filts]+["flag_f158","ndet_f158"]
        keep=list(dict.fromkeys([c for c in keep if c in M.columns]))
        for label,sel in [("clean",point&ndet2&np.isin(M["magtier"].values,["A","B","C"])),("box",point&ndet2&inbox&np.isin(M["magtier"].values,["A","B","C"]))]:
            idx=np.where(sel)[0]; P=M.iloc[idx][keep].copy(); P["tier"]=tname; P["prog"]=prog
            for j,(a,b) in enumerate(pairs): P[f"c{j+1}"]=cols_c[j][idx]
            P.to_parquet(f"{OUT}/{label}_{prog}_{tname}.parquet",index=False)
            print(prog,tname,label,len(P),flush=True)
    del M
json.dump(meta,open(f"{OUT}/footprint_meta.json","w"),indent=1)
C=pd.DataFrame(checks); C.to_csv(f"{OUT}/funnel_check.csv",index=False); print(C.to_string(),flush=True)
print("ALL_MATCH",bool(C["match"].all()),flush=True)
print("DONE01")
