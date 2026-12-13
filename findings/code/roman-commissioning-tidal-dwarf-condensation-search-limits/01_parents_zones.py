"""Parents (PR741 clears + tidalstage highlighted), tail axes from legacy
F158 stamps (RULES section 2), REAL/rot90/offset zone candidates from the
PR741 parent catalogues (section 3 cuts), pixel cap 80. Runs before any
candidate pixel inspection. usage: 01_parents_zones.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
PX=0.055; HALF=90
def tail_axis(stamp):
    yy,xx=np.mgrid[0:stamp.shape[0],0:stamp.shape[1]]
    E=-(xx-HALF)*PX; N=(yy-HALF)*PX; r=np.hypot(E,N)
    outer=stamp[(r>=3.0)&(r<=4.9)]; outer=outer[np.isfinite(outer)]
    bg=float(np.median(outer)) if len(outer) else 0.0
    I=np.where(np.isfinite(stamp-bg), np.clip(stamp-bg,0,None), 0.0)
    m=r<=2.5
    w=I[m]; e=E[m]; n=N[m]; sw=w.sum()
    if sw<=0: return (1.0,0.0),bg,0.0
    ce=float((w*e).sum()/sw); cn=float((w*n).sum()/sw)
    de=e-ce; dn=n-cn
    mxx=float((w*de*de).sum()/sw); myy=float((w*dn*dn).sum()/sw); mxy=float((w*de*dn).sum()/sw)
    cov=np.array([[mxx,mxy],[mxy,myy]])
    vals,vecs=np.linalg.eigh(cov)
    ax=vecs[:,int(np.argmax(vals))]
    ax=ax/np.hypot(ax[0],ax[1])
    return (float(ax[0]),float(ax[1])),bg,float(np.sqrt(vals.max()/max(vals.min(),1e-30)))
clear=pd.read_csv("work/muse_mergers/clear.csv")
hl=pd.read_csv("work/muse_tidalstage/highlighted.csv")
stages=pd.read_csv("work/muse_tidalstage/stages.csv",dtype={"prog":str})
# legacy_code + m158 for clears from classifications/stages
parents=[]
for r in clear.itertuples():
    code=r.code
    s=stages[np.isclose(stages.ra,r.ra)&np.isclose(stages.dec,r.dec)]
    leg=code; m158=float(s.m158.iloc[0]) if len(s) else np.nan
    ts=str(s.ts_code.iloc[0]) if len(s) else ""
    parents.append(dict(parent_id=code,legacy_code=leg,ts_code=ts,prog=code.split("-")[1],ra=float(r.ra),dec=float(r.dec),m158=m158,source="PR741_clear"))
for r in hl.itertuples():
    parents.append(dict(parent_id=str(r.ts_code),legacy_code=str(r.legacy_code),ts_code=str(r.ts_code),prog=str(r.prog),ra=float(r.ra),dec=float(r.dec),m158=float(r.m158),source="tidalstage_highlighted_S2S3"))
P=pd.DataFrame(parents)
assert len(P)==15 and P.parent_id.is_unique, P
rows=[]
for r in P.itertuples():
    z=np.load("work/muse_mergers/stamps/%s.npz"%r.legacy_code)
    (ae,an),bg,axrat=tail_axis(z["s_f158"])
    pa=np.degrees(np.arctan2(ae,an))%180.0
    rows.append(dict(parent_id=r.parent_id,legacy_code=r.legacy_code,ts_code=r.ts_code,prog=str(r.prog),ra=r.ra,dec=r.dec,m158=r.m158,source=r.source,axis_E=ae,axis_N=an,axis_PA_deg_east_of_north_mod180=pa,axis_ratio=axrat,nvis158=int(z["n_f158"]) if "n_f158" in z else -1))
PA=pd.DataFrame(rows); PA.to_csv("work/muse_tidaldwarfs/parents.csv",index=False)
print(PA.to_string(),flush=True)
print("parents n",len(PA),PA.prog.value_counts().to_dict(),flush=True)
# candidate zones from PR741 parents (read-only)
allc=[]
for prog,pool in [(p,pd.read_parquet("work/muse_mergers/parent_%s.parquet"%p)) for p in ["1049","1062","1084"]]:
    sub=PA[PA.prog==prog]
    cosd=np.cos(np.radians(pool.dec.values))
    for par in sub.itertuples():
        E=(pool.ra.values-par.ra)*cosd*3600.0; N=(pool.dec.values-par.dec)*3600.0
        u=E*par.axis_E+N*par.axis_N; v=-E*par.axis_N+N*par.axis_E
        sep=np.hypot(E,N)
        # distance to nearest of the 15 parents (any prog pool same field only matters)
        dmin=np.full(len(pool),1e9)
        for q in PA.itertuples():
            if str(q.prog)!=prog: continue
            d=np.hypot((pool.ra.values-q.ra)*np.cos(np.radians(q.dec))*3600,(pool.dec.values-q.dec)*3600)
            dmin=np.minimum(dmin,d)
        zones=dict(real=(np.abs(u)>=2.5)&(np.abs(u)<=10.0)&(np.abs(v)<=1.5),
                   rot90=(np.abs(v)>=2.5)&(np.abs(v)<=10.0)&(np.abs(u)<=1.5),
                   offset_along=(np.abs(u)>=12.5)&(np.abs(u)<=20.0)&(np.abs(v)<=1.5))
        base=(pool.m158.values>=par.m158+0.5)&(pool.m158.values<=24.0)&(pool.semimajor.values>=0.12)&(pool.semimajor.values<=1.00)&(pool.r50.values>=0.12)&(pool.r50.values<=0.80)&(pool.ellipticity.values<=0.70)&(pool.segment_area.values<=8.0)&(pool.nn_distance.values>=0.8)&(dmin>=2.5)
        for zname,zm in zones.items():
            m=base&zm
            idx=np.where(m)[0]
            for i in idx:
                s=pool.iloc[i]
                allc.append(dict(zone=zname,parent_id=par.parent_id,legacy_code=par.legacy_code,prog=prog,parent_ra=par.ra,parent_dec=par.dec,parent_m158=par.m158,
                    ra=float(s.ra),dec=float(s.dec),E_arcsec=float(E[i]),N_arcsec=float(N[i]),u_arcsec=float(u[i]),v_arcsec=float(v[i]),sep_arcsec=float(sep[i]),
                    m158=float(s.m158),semimajor=float(s.semimajor),r50=float(s.r50),ellipticity=float(s.ellipticity),segment_area=float(s.segment_area),nn_distance=float(s.nn_distance),sn08=float(s.sn08),growth=float(s.growth),nrows=int(s.nrows),nvis=int(s.nvis),rep_cell=str(s.rep_cell) if pd.notna(s.rep_cell) else "",rep_x=float(s.rep_x) if pd.notna(s.rep_x) else np.nan,rep_y=float(s.rep_y) if pd.notna(s.rep_y) else np.nan))
            print(prog,par.parent_id,zname,len(idx),flush=True)
C=pd.DataFrame(allc); C.to_csv("work/muse_tidaldwarfs/candidates_all.csv",index=False)
# cap rule section 3
real=C[C.zone=="real"].copy()
real=real.sort_values(["parent_id","v_arcsec","m158"],key=lambda s: s.abs() if s.name=="v_arcsec" else s)
# rank by |v| then m158, greedy 1.0 arcsec sep per parent, cap 80
real_sorted=real.assign(absv=real.v_arcsec.abs()).sort_values(["absv","m158"])
kept=[]
for r in real_sorted.itertuples():
    same=[k for k in kept if k.parent_id==r.parent_id]
    if any(np.hypot((k.ra-r.ra)*np.cos(np.radians(r.dec))*3600,(k.dec-r.dec)*3600)<1.0 for k in same): continue
    kept.append(r)
inspected_ids=set()
# ids by row identity: use index in real_sorted order position
kept_keys={(k.parent_id,k.ra,k.dec) for k in kept[:80]}
def is_insp(r): return (r.zone=="real") and ((r.parent_id,r.ra,r.dec) in kept_keys)
C["pixel_inspected"]=C.apply(is_insp,axis=1)
C.to_csv("work/muse_tidaldwarfs/candidates_all.csv",index=False)
insp=C[C.pixel_inspected].copy()
insp["cand_id"]=["TD-%02d"%(i+1) for i in range(len(insp))]
insp.to_csv("work/muse_tidaldwarfs/inspected.csv",index=False)
counts=C.zone.value_counts().to_dict()
with open("work/muse_tidaldwarfs/summary_zones.txt","w") as f:
    f.write("parents 15: %s\n"%PA.prog.value_counts().to_dict())
    f.write("zone candidate counts (section-3 cuts): %s\n"%counts)
    f.write("real pre-cap n=%d; pixel-inspected (cap80, greedy 1arcsec) n=%d\n"%(len(real),len(insp)))
    for z in ["real","rot90","offset_along"]:
        sub=C[C.zone==z]
        f.write("%s by prog: %s; by parent: %s\n"%(z,sub.prog.value_counts().to_dict(),sub.parent_id.value_counts().to_dict()))
print(open("work/muse_tidaldwarfs/summary_zones.txt").read())
