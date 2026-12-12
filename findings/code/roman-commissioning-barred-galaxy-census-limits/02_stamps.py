"""Render F158 + second-filter stamps for frozen top30/field + 10 controls/field (RULES 2026-12-12).
Copied/adapted stamp machinery from muse_mergers (own photlib copy, own chain dir); second filter F106 if covering else F062.
Blind codes BF-<prog>-NN shuffled (seed 20261212); kind/rank only in targets.csv. Sheets for visual veto.
usage: 02_stamps.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, glob, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_barfrac"); import photlib as P
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from concurrent.futures import ThreadPoolExecutor
PROGS=["1049","1062","1084"]; HALF=90; MAXVIS=3
for d in ("work/muse_barfrac/stamps","work/muse_barfrac/sheets","work/muse_barfrac/chain"): os.makedirs(d,exist_ok=True)
PS=0.055/3600.0
def load_cells(prog):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob(f"work/highz/cat/{prog}/meta_*.csv"))],ignore_index=True)
    m=m.drop_duplicates("cell").set_index("cell")[["ra_ref","dec_ref","x_ref","y_ref","ra_c","dec_c"]].astype(float)
    a0,d0=np.radians(m.ra_ref),np.radians(m.dec_ref); a,d=np.radians(m.ra_c),np.radians(m.dec_c)
    cosc=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0); xi=np.degrees(np.cos(d)*np.sin(a-a0)/cosc)/PS
    fam=np.where(abs(m.x_ref.values-xi.values-2499.5)<3,"L",np.where(abs(m.x_ref.values+xi.values-2499.5)<3,"R","?")); m["family"]=fam; return m[m.family=="L"]
def sky2pix(C,cell,ra,dec):
    c=C.loc[cell]; a0,d0=np.radians(c.ra_ref),np.radians(c.dec_ref); a,d=np.radians(np.asarray(ra,float)),np.radians(np.asarray(dec,float))
    cosc=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0); xi=np.cos(d)*np.sin(a-a0)/cosc; eta=(np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a-a0))/cosc
    return float(c.x_ref-np.degrees(xi)/PS), float(c.y_ref+np.degrees(eta)/PS)
def find_cell(C,ra,dec):
    d2=((C.ra_c-ra)*np.cos(np.radians(dec)))**2+(C.dec_c-dec)**2
    for cell in d2.nsmallest(6).index:
        x,y=sky2pix(C,cell,ra,dec)
        if 100<=x<4900 and 100<=y<4900: return cell,x,y
    return None
def meta_map(prog,cells_index):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob(f"work/highz/cat/{prog}/meta_*.csv"))],ignore_index=True)
    m=m.drop_duplicates(["cell","visit","filt"]); m=m[m.cell.isin(cells_index)]
    m["ckey"]=m.key.str.replace("/L4/","/L3/",regex=False).str.replace("_cat.parquet","_coadd.asdf",regex=False)
    m["filt"]=m.filt.astype(str).str.lower(); m["visit"]=m.visit.astype(str)
    return {(r.cell,r.visit,r.filt):r for r in m.itertuples()}, m
def cut_one(args):
    key,x,y=args
    try:
        xi,yi=int(round(x)),int(round(y)); arr,ya=P.read_rows(key,yi-HALF,yi+HALF); st=np.full((2*HALF+1,2*HALF+1),np.nan,"f4")
        xa,xb=max(0,xi-HALF),min(P.NX-1,xi+HALF); st[ya-(yi-HALF):ya-(yi-HALF)+arr.shape[0],xa-(xi-HALF):xb-(xi-HALF)+1]=arr[:,xa:xb+1]; return st
    except Exception as e:
        print("cut fail",key,repr(e)[:120],flush=True); return None
def combine(cuts):
    arrs=[c-np.nanmedian(c) for c in cuts if c is not None and np.isfinite(c).mean()>0.5]
    if not arrs: return None,0
    cube=np.array(arrs); sig=np.array([1.4826*np.nanmedian(np.abs(a)) for a in arrs]); sig[sig<=0]=np.nanmedian(sig[sig>0]) if np.any(sig>0) else 1.0
    w=(1.0/sig**2)[:,None,None]*np.isfinite(cube)
    with np.errstate(invalid="ignore",divide="ignore"): out=np.nansum(cube*w,axis=0)/np.where(w.sum(axis=0)>0,w.sum(axis=0),np.nan)
    return out.astype("f4"),len(arrs)
targets=[]
for prog in PROGS:
    top=pd.read_csv(f"work/muse_barfrac/top30_{prog}.csv"); top["kind"]="top"
    ctl=pd.read_csv(f"work/muse_barfrac/controls_{prog}.csv"); ctl["kind"]="control"
    T=pd.concat([top,ctl],ignore_index=True); rng=np.random.default_rng(20261212); order=rng.permutation(len(T)); T=T.iloc[order].reset_index(drop=True)
    for i in range(len(T)): T.loc[i,"code"]=f"BF-{prog}-{i+1:02d}"
    targets.append(T)
TALL=pd.concat(targets,ignore_index=True); TALL.to_csv("work/muse_barfrac/targets.csv",index=False); print("targets",len(TALL),TALL.kind.value_counts().to_dict(),flush=True)
cells_by_prog={p:load_cells(p) for p in PROGS}; mm={p:meta_map(p,cells_by_prog[p].index) for p in PROGS}; cat_cache={}
def visits_for(prog,cell,x,y,filt):
    mmmap,raw=mm[prog]; ck=(prog,cell)
    if ck not in cat_cache:
        try: d=pd.read_parquet(f"work/highz/cat/{prog}/{cell}.parquet",columns=["x_centroid","y_centroid","visit","filt"])
        except Exception: d=pd.DataFrame(columns=["x_centroid","y_centroid","visit","filt"])
        d["visit"]=d.visit.astype(str); d["filt"]=d.filt.astype(str).str.lower(); cat_cache[ck]=d
    d=cat_cache[ck]; d=d[d.filt==filt]; out=[]
    if len(d):
        dist=np.hypot(d.x_centroid.values-x,d.y_centroid.values-y); ok=d[dist<=9.0]
        for v in sorted(ok.visit.unique()):
            m=mmmap.get((cell,str(v),filt))
            if m is not None: out.append((str(v),float(m.exptime) if pd.notna(m.exptime) else 0.0,str(m.ckey)))
    if not out:
        cand=[(str(vv),float(m2.exptime) if pd.notna(m2.exptime) else 0.0,str(m2.ckey)) for (cc,vv,ff),m2 in mmmap.items() if cc==cell and ff==filt]
        cand.sort(key=lambda t:-t[1]); out=cand[:MAXVIS]; return out[:MAXVIS]
    out.sort(key=lambda t:-t[1]); return out[:MAXVIS]
rows=[]
for t in TALL.itertuples():
    prog=t.code.split("-")[1]
    rep_ok=isinstance(t.rep_cell,str) and t.rep_cell not in ("nan","") and np.isfinite(t.rep_x)
    if rep_ok: cell,x,y=t.rep_cell,float(t.rep_x),float(t.rep_y); how="rep"
    else:
        fc=find_cell(cells_by_prog[prog],float(t.ra),float(t.dec))
        if fc is None: rows.append(dict(code=t.code,prog=prog,status="NO_CELL",nvis158=0,nvis_second=0,second_filt="")); continue
        cell,x,y=fc; how="find_cell"
    mmmap,raw=mm[prog]
    has106=any(cc==cell and ff=="f106" for (cc,vv,ff) in mmmap); second="f106" if has106 else "f062"
    jobs=[]; labels=[]
    for filt in ("f158",second):
        for v,ex,key in visits_for(prog,cell,x,y,filt): jobs.append((key,x,y)); labels.append((filt,v))
    with ThreadPoolExecutor(4) as ex: cuts=list(ex.map(cut_one,jobs))
    per={}
    for (filt,v),c in zip(labels,cuts):
        if c is not None: per.setdefault(filt,[]).append(c)
    out={}; nvis={}
    for filt,cs in per.items():
        comb,n=combine(cs)
        if comb is not None: out["s_"+filt]=comb; out["n_"+filt]=np.array(n); nvis[filt]=n
    if "s_f158" not in out: rows.append(dict(code=t.code,prog=prog,status="NO_STAMP",rep_how=how,cell=cell,nvis158=0,nvis_second=0,second_filt=second)); continue
    np.savez_compressed(f"work/muse_barfrac/stamps/{t.code}.npz",**out)
    rows.append(dict(code=t.code,prog=prog,status="OK",rep_how=how,cell=cell,x=x,y=y,nvis158=nvis.get("f158",0),nvis_second=nvis.get(second,0),second_filt=second,has_second=("s_"+second) in out))
    print(t.code,prog,how,"second",second,"n158",nvis.get("f158",0),"n2",nvis.get(second,0),flush=True)
R=pd.DataFrame(rows); R.to_csv("work/muse_barfrac/stamp_status.csv",index=False); print(R.status.value_counts().to_dict(),flush=True)
ok=R[R.status=="OK"].copy()
def show(ax,arr,title):
    sg=1.4826*np.nanmedian(np.abs(arr-np.nanmedian(arr))); ax.imshow(arr,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=10*sg,interpolation="nearest")
    ax.add_patch(plt.Circle((HALF,HALF),0.4/0.055,fill=False,color="tab:red",lw=0.8)); ax.set_title(title,fontsize=9); ax.set_xticks([]); ax.set_yticks([])
codes=ok.code.tolist(); stampmap={c:np.load(f"work/muse_barfrac/stamps/{c}.npz") for c in codes}
per_sheet=6
for si in range(0,len(codes),per_sheet):
    chunk=codes[si:si+per_sheet]; fig,axes=plt.subplots(2,6,figsize=(15,6.4))
    for j,code in enumerate(chunk):
        z=stampmap[code]; a1=axes[j//3,(j%3)*2]; a2=axes[j//3,(j%3)*2+1]; sf=ok.loc[ok.code==code,"second_filt"].iloc[0]
        show(a1,z["s_f158"],code+" F158")
        if ("s_"+sf) in z: show(a2,z["s_"+sf],code+" "+sf.upper())
        else: a2.axis("off"); a2.set_title(f"{code} {sf} none",fontsize=9)
    for ax in axes.flat[len(chunk)*2:]: ax.axis("off")
    fig.suptitle(f"muse_barfrac blind sheet {si//per_sheet+1} (9.96 arcsec, stamp frame)",fontsize=10); fig.tight_layout(); fig.savefig(f"work/muse_barfrac/sheets/sheet_{si//per_sheet+1:02d}.png",dpi=100); plt.close(fig)
print("sheets done",flush=True)
