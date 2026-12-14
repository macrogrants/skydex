import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json, time, glob
from scipy.spatial import cKDTree
W="work/muse_1007flare"; OUT=W+"/results"; os.makedirs(OUT,exist_ok=True)
t0=time.time()
def log(s): print("%.1f %s"%(time.time()-t0,s),flush=True)
en=pd.read_csv("work/diff1007/exposure_names_1007.csv")
# verify visit blocks of 4 contiguous
assert (en.groupby("visit").size()==4).all() and len(en)==544
visits=en.visit.unique().tolist()
visit_of_exp=en.visit.values; filt_of_exp=en.filt.values
pos_in_visit=np.array([int(e)-1 for e in en.expnum.astype(str).values])  # 0..3 by expnum
assert all(list(pos_in_visit[i*4:(i+1)*4])==[0,1,2,3] for i in range(136)), "exp order within visit"
COSD=np.cos(np.radians(46.39))

def process_visit(vidx, df):
    """df: all points of one visit (4 exps x 18 det). Returns series rows list."""
    rows=[]
    vname=visits[vidx]
    for det, g in df.groupby("det",sort=False):
        if len(g)==0: continue
        ra0=float(np.median(g.ra.values)); dec0=float(np.median(g.dec.values))
        X=((g.ra.values.astype(float)-ra0)*COSD*3600.0); Y=((g.dec.values.astype(float)-dec0)*3600.0)
        ix=np.floor(X/0.5).astype(np.int64); iy=np.floor(Y/0.5).astype(np.int64)
        cell=(ix+100000)*1000000+(iy+100000)
        gg=pd.DataFrame(dict(cell=cell,X=X,Y=Y))
        cs=gg.groupby("cell").agg(cx=("X","median"),cy=("Y","median")).reset_index()
        pts=cs[["cx","cy"]].values
        tree=cKDTree(pts); pairs=tree.query_pairs(0.5,output_type="ndarray")
        parent=np.arange(len(pts))
        def find(a):
            while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
            return a
        for a,b in pairs:
            ra_,rb_=find(int(a)),find(int(b))
            if ra_!=rb_: parent[rb_]=ra_
        roots=np.array([find(i) for i in range(len(pts))])
        _,inv=np.unique(roots,return_inverse=True)
        cellmap=dict(zip(cs.cell.values.tolist(),inv.tolist()))
        obj=pd.Series(cell).map(cellmap).values.astype(np.int32)
        d=g.assign(obj=obj, X=X, Y=Y, pos=pos_in_visit[g.expid.values]).copy()
        # dedup same obj+pos: keep max snr
        d=d.sort_values("snr",ascending=False,kind="stable")
        dupflag=d.duplicated(subset=["obj","pos"],keep="first")
        dups=set(zip(d.loc[dupflag,"obj"].tolist(),[int(x) for x in d.loc[dupflag,"pos"].tolist()]))
        d=d[~dupflag]
        # series medians (for offset pass) on mag
        med=d.groupby("obj").mag.transform("median")
        cnt=d.groupby("obj").mag.transform("size")
        resid=(d.mag.values-med.values)
        off={}
        for pos in range(4):
            m=(d.pos.values==pos)&(cnt.values>=3)
            off[pos]=float(np.median(resid[m])) if m.sum()>=50 else 0.0
        d["magc"]=d.mag.values-np.array([off[int(p)] for p in d.pos.values])
        # centroids + nn
        cents=d.groupby("obj").agg(cx=("X","median"),cy=("Y","median"),ra_m=("ra","median"),dec_m=("dec","median")).reset_index()
        nn=np.full(len(cents),np.nan)
        if len(cents)>1:
            tr=cKDTree(cents[["cx","cy"]].values); dist,_=tr.query(cents[["cx","cy"]].values,k=2); nn=dist[:,1]
        cents["nn"]=nn
        # vectorised pivot per obj (columns = repeat pos 0..3)
        piv={}
        for c in ("magc","snr","sharp","x","y","ext","iflag","expid"):
            piv[c]=d.pivot(index="obj",columns="pos",values=c)
            piv[c].columns=[f"{c}{int(j)}" for j in piv[c].columns]
        # expid present per pos also gives ndets; fill missing pos cols
        base=d.groupby("obj").size().rename("ndets").to_frame()
        for c in piv:
            for k in range(4):
                col=f"{c}{k}"
                if col not in piv[c].columns: piv[c][col]=np.nan
            base=base.join(piv[c][[f"{c}{k}" for k in range(4)]])
        # ext columns from bool pivot become object/float; normalise to bool with False fill
        for k in range(4):
            col=f"ext{k}"
            base[col]=base[col].fillna(False).astype(bool) if str(base[col].dtype)!="object" else base[col].apply(lambda v: bool(v) if not (isinstance(v,float) and np.isnan(v)) else False)
        base=base[base.ndets>=3].copy()
        if len(base)==0: continue
        cen=cents.set_index("obj").loc[base.index]
        base["ra"]=cen["ra_m"].values; base["dec"]=cen["dec_m"].values; base["nn_dist"]=cen["nn"].values
        dupobjs=set(o for o,_ in dups)
        base["dup"]=[o in dupobjs for o in base.index]
        base["visit"]=vname; base["vidx"]=int(vidx)
        base["filt"]=str(filt_of_exp[d.expid.values[0]]); base["det"]=int(det)
        mc=base[[f"magc{k}" for k in range(4)]].values.astype(float)
        base["mag_med_all"]=np.nanmedian(mc,axis=1)
        base["mag_range"]=np.nanmax(mc,axis=1)-np.nanmin(mc,axis=1)
        for k in range(4):
            base[f"expid{k}"]=base[f"expid{k}"].fillna(-1).astype(int)
        rows.append(base.reset_index(drop=True))
    if rows: return pd.concat(rows,ignore_index=True)
    return pd.DataFrame()

parts=sorted(glob.glob("work/muse_1007varnative/points_parts/part*.parquet"))
log("parts %d"%len(parts))
allrows=[]; cur_visit=-1; buf=[]
counts=dict(points=0, series_ge3=0)
def flush(vidx, frames):
    if not frames: return
    df=pd.concat(frames,ignore_index=True)
    rs=process_visit(vidx,df)
    if len(rs): allrows.append(rs)
    counts["series_ge3"]+=len(rs)
    log(f"visit {vidx} {visits[vidx]} points={len(df)} series_ge3cum={counts['series_ge3']}")

for pf in parts:
    d=pd.read_parquet(pf, columns=["ra","dec","t","filt","det","expid","x","y","mag","snr","sharp","fwhm","ext","iflag","pflag","wflag"])
    counts["points"]+=len(d)
    for eidx, gd in d.groupby("expid",sort=True):
        v=int(eidx)//4
        if v!=cur_visit:
            flush(cur_visit,buf); buf=[]; cur_visit=v
        buf.append(gd)
    del d
flush(cur_visit,buf)
S=pd.concat(allrows,ignore_index=True) if allrows else pd.DataFrame()
log("series_ge3 total %d points %d elapsed %.1f"%(len(S),counts["points"],time.time()-t0))
S["sid"]=np.arange(len(S),dtype=np.int64)
S.to_parquet(OUT+"/series.parquet",index=False)
searched=S[(S.ndets==4)&(~S.dup)]
den=dict(points=int(counts["points"]), series_ge3=int(len(S)), series_ndet4_nodup=int(len(searched)),
         series_ndet3=int((S.ndets==3).sum()), series_dup=int(S.dup.sum()),
         searched_by_filt=searched.groupby("filt").size().to_dict(),
         searched_baseline_lt17=int((searched.mag_med_all<17).sum()))
json.dump(den,open(OUT+"/build_counts.json","w"),indent=1,default=str)
log("DONE %s"%den)
