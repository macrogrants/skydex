"""Render F158 (and F106/F062 where available) stamps for frozen top-20/field + 10 controls/field,
compute A/S/mirror sanity and inner/outer moment characterisation, write blind contact sheets.
Stamps: 181x181 px from family-L L3 coadds (up to 3 visits, catalogue detection within 0.5arcsec
in that cell/visit/filter; mergers A2 fallback), median-subtracted, inverse-variance combined.
Codes BG-<prog>-<NN> shuffled (seed 20261212); kind/rank only in targets.csv. Sequential (1 worker).
Coadd rows read by HTTP range request (own photlib copy); nothing bulky retained.
usage: 02_stamps.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_barredgalaxies")
import photlib as P
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

PROGS=["1049","1062","1084"]; HALF=90; MAXVIS=3
for d in ("stamps","sheets","chain"): os.makedirs("work/muse_barredgalaxies/"+d,exist_ok=True)
PS=0.055/3600.0
def load_cells(prog):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob("work/highz/cat/%s/meta_*.csv"%prog))],ignore_index=True)
    m=m.drop_duplicates("cell").set_index("cell")[["ra_ref","dec_ref","x_ref","y_ref","ra_c","dec_c"]].astype(float)
    a0,d0=np.radians(m.ra_ref),np.radians(m.dec_ref); a,d=np.radians(m.ra_c),np.radians(m.dec_c)
    cosc=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
    xi=np.degrees(np.cos(d)*np.sin(a-a0)/cosc)/PS
    m["family"]=np.where(abs(m.x_ref.values-xi.values-2499.5)<3,"L",np.where(abs(m.x_ref.values+xi.values-2499.5)<3,"R","?"))
    return m[m.family=="L"]
def sky2pix(C,cell,ra,dec):
    c=C.loc[cell]; a0,d0=np.radians(c.ra_ref),np.radians(c.dec_ref)
    a,d=np.radians(np.asarray(ra,float)),np.radians(np.asarray(dec,float))
    cosc=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
    xi=np.cos(d)*np.sin(a-a0)/cosc; eta=(np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a-a0))/cosc
    return float(c.x_ref-np.degrees(xi)/PS), float(c.y_ref+np.degrees(eta)/PS)
def find_cell(C,ra,dec):
    d2=((C.ra_c-ra)*np.cos(np.radians(dec)))**2+(C.dec_c-dec)**2
    for cell in d2.nsmallest(6).index:
        x,y=sky2pix(C,cell,ra,dec)
        if 100<=x<4900 and 100<=y<4900: return cell,x,y
    return None
def meta_map(prog,cells_index):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob("work/highz/cat/%s/meta_*.csv"%prog))],ignore_index=True)
    m=m.drop_duplicates(["cell","visit","filt"]); m=m[m.cell.isin(cells_index)]
    m["ckey"]=m.key.str.replace("/L4/","/L3/",regex=False).str.replace("_cat.parquet","_coadd.asdf",regex=False)
    m["filt"]=m.filt.astype(str).str.lower(); m["visit"]=m.visit.astype(str)
    return {(r.cell,r.visit,r.filt):r for r in m.itertuples()}
def cut_one(args):
    key,x,y=args
    try:
        xi,yi=int(round(x)),int(round(y)); arr,ya=P.read_rows(key,yi-HALF,yi+HALF)
        st=np.full((2*HALF+1,2*HALF+1),np.nan,"f4")
        xa,xb=max(0,xi-HALF),min(P.NX-1,xi+HALF)
        st[ya-(yi-HALF):ya-(yi-HALF)+arr.shape[0],xa-(xi-HALF):xb-(xi-HALF)+1]=arr[:,xa:xb+1]
        return st
    except Exception as e:
        print("cut fail",key,repr(e)[:100],flush=True); return None
def combine(cuts):
    arrs=[c-np.nanmedian(c) for c in cuts if c is not None and np.isfinite(c).mean()>0.5]
    if not arrs: return None,0
    cube=np.array(arrs); sig=np.array([1.4826*np.nanmedian(np.abs(a)) for a in arrs])
    sig[sig<=0]=np.nanmedian(sig[sig>0]) if np.any(sig>0) else 1.0
    w=(1.0/sig**2)[:,None,None]*np.isfinite(cube)
    with np.errstate(invalid="ignore",divide="ignore"):
        out=np.nansum(cube*w,axis=0)/np.where(w.sum(axis=0)>0,w.sum(axis=0),np.nan)
    return out.astype("f4"),len(arrs)
def pixstats(stamp):
    yy,xx=np.mgrid[0:stamp.shape[0],0:stamp.shape[1]]; r=np.hypot(xx-HALF,yy-HALF)*0.055
    bg=np.nanmedian(stamp[(r>=3.0)&(r<=4.9)]); I=np.clip(stamp-bg,0,None); I=np.where(np.isfinite(I),I,0.0)
    rot=I[::-1,::-1]; mA=r<=2.0
    A=float(np.abs(I[mA]-rot[mA]).sum()/max(I[mA].sum(),1e-30))
    pad=np.pad(I,2,mode="edge"); sm=np.zeros_like(I)
    for dy in range(5):
        for dx in range(5): sm+=pad[dy:dy+I.shape[0],dx:dx+I.shape[1]]
    sm/=25.0; mS=r<=1.0
    S=float(np.abs(I[mS]-sm[mS]).sum()/max(I[mS].sum(),1e-30))
    Im=I[:,::-1]; Am=float(np.abs(Im[mA]-Im[::-1,:][:,::-1][mA]).sum()/max(Im[mA].sum(),1e-30))
    return A,S,Am
def moments(stamp,rlo,rhi):
    """e, PA(E of N, deg 0-180), sigma_major(arcsec) from intensity-weighted 2nd moments in annulus.
    Stamp coords: rows increase north, cols increase west (E left), so E=-(col-HALF), N=(row-HALF)."""
    yy,xx=np.mgrid[0:stamp.shape[0],0:stamp.shape[1]]
    E=-(xx-HALF)*0.055; N=(yy-HALF)*0.055; r=np.hypot(E,N)
    bg=np.nanmedian(stamp[(r>=3.0)&(r<=4.9)]); I=np.clip(stamp-bg,0,None); I=np.where(np.isfinite(I),I,0.0)
    m=(r>=rlo)&(r<=rhi); w=I[m]
    if w.sum()<=0 or m.sum()<10: return np.nan,np.nan,np.nan
    e=E[m]; n=N[m]; ce=(w*e).sum()/w.sum(); cn=(w*n).sum()/w.sum()
    cxx=(w*(e-ce)**2).sum()/w.sum(); cyy=(w*(n-cn)**2).sum()/w.sum(); cxy=(w*(e-ce)*(n-cn)).sum()/w.sum()
    cov=np.array([[cxx,cxy],[cxy,cyy]]); vals,vecs=np.linalg.eigh(cov)
    lmin,lmax=max(vals[0],0),max(vals[1],0)
    v=vecs[:,1]  # (E,N) components of major axis
    pa=float(np.degrees(np.arctan2(v[0],v[1]))%180.0)
    ell=float(1-np.sqrt(lmin/lmax)) if lmax>0 else np.nan
    return ell,pa,float(np.sqrt(lmax))
def pa_diff(a,b):
    if not (np.isfinite(a) and np.isfinite(b)): return np.nan
    d=abs(a-b)%180.0; return float(min(d,180-d))

targets=[]
for prog in PROGS:
    top=pd.read_csv("work/muse_barredgalaxies/top20_%s.csv"%prog); top["kind"]="top"
    ctl=pd.read_csv("work/muse_barredgalaxies/controls_%s.csv"%prog); ctl["kind"]="control"
    T=pd.concat([top,ctl],ignore_index=True)
    rng=np.random.default_rng(20261212); T=T.iloc[rng.permutation(len(T))].reset_index(drop=True)
    for i in range(len(T)): T.loc[i,"code"]="BG-%s-%02d"%(prog,i+1)
    targets.append(T)
TALL=pd.concat(targets,ignore_index=True); TALL.to_csv("work/muse_barredgalaxies/targets.csv",index=False)
print("targets",len(TALL),TALL.kind.value_counts().to_dict(),flush=True)
cells_by_prog={p:load_cells(p) for p in PROGS}; meta_by_prog={p:meta_map(p,cells_by_prog[p].index) for p in PROGS}
cat_cache={}
def visits_for(prog,cell,x,y,filt):
    ck=(prog,cell)
    if ck not in cat_cache:
        d=pd.read_parquet("work/highz/cat/%s/%s.parquet"%(prog,cell),columns=["x_centroid","y_centroid","visit","filt"])
        d["visit"]=d.visit.astype(str); d["filt"]=d.filt.astype(str).str.lower(); cat_cache[ck]=d
    d=cat_cache[ck]; d=d[d.filt==filt]
    if len(d)==0: return []
    dist=np.hypot(d.x_centroid.values-x,d.y_centroid.values-y); ok=d[dist<=9.0]; out=[]
    for v in sorted(ok.visit.unique()):
        mm=meta_by_prog[prog].get((cell,v,filt))
        if mm is not None: out.append((str(v),float(mm.exptime) if pd.notna(mm.exptime) else 0.0,str(mm.ckey)))
    out.sort(key=lambda t:-t[1]); return out[:MAXVIS]

rows=[]
for t in TALL.itertuples():
    prog=t.code.split("-")[1]
    rep_ok=isinstance(t.rep_cell,str) and t.rep_cell not in ("nan","") and np.isfinite(t.rep_x)
    if rep_ok: cell,x,y=t.rep_cell,float(t.rep_x),float(t.rep_y); how="rep"
    else:
        fc=find_cell(cells_by_prog[prog],float(t.ra),float(t.dec))
        if fc is None: rows.append(dict(code=t.code,prog=prog,status="NO_CELL",nvis158=0)); continue
        cell,x,y=fc; how="find_cell"
    jobs=[]; labels=[]
    for filt in ("f158","f106","f062"):
        vs=visits_for(prog,cell,x,y,filt)
        if not vs:
            cand=[(str(vv),float(mm.exptime) if pd.notna(mm.exptime) else 0.0,str(mm.ckey)) for (cc,vv,ff),mm in meta_by_prog[prog].items() if cc==cell and ff==filt]
            cand.sort(key=lambda u:-u[1]); vs=cand[:MAXVIS]
        for v,ex,key in vs: jobs.append((key,x,y)); labels.append((filt,v))
    cuts=[cut_one(j) for j in jobs]  # sequential: 1 worker
    per={}
    for (filt,v),c in zip(labels,cuts):
        if c is not None: per.setdefault(filt,[]).append(c)
    out={}; nvis={}
    for filt,cs in per.items():
        comb,n=combine(cs)
        if comb is not None: out["s_"+filt]=comb; out["n_"+filt]=np.array(n); nvis[filt]=n
    # second-filter key for sheets/stats: prefer f106 else f062
    sec="f106" if "s_f106" in out else ("f062" if "s_f062" in out else None)
    if "s_f158" not in out:
        rows.append(dict(code=t.code,prog=prog,status="NO_STAMP",rep_how=how,cell=str(cell),nvis158=0)); continue
    np.savez_compressed("work/muse_barredgalaxies/stamps/%s.npz"%t.code,**out)
    A,S,Am=pixstats(out["s_f158"])
    ei,pai,sigi=moments(out["s_f158"],0.0,1.2); eo,pao,sigo=moments(out["s_f158"],1.2,2.5)
    rec=dict(e_in=ei,pa_in=pai,sig_in=sigi,e_out=eo,pa_out=pao,sig_out=sigo,pa_diff=pa_diff(pai,pao))
    if sec:
        ei2,pai2,sigi2=moments(out["s_"+sec],0.0,1.2); eo2,pao2,sigo2=moments(out["s_"+sec],1.2,2.5)
        rec.update(e_in2=ei2,pa_in2=pai2,e_out2=eo2,pa_out2=pao2,pa_diff2=pa_diff(pai2,pao2))
    rows.append(dict(code=t.code,prog=prog,status="OK",rep_how=how,cell=str(cell),x=x,y=y,
                     nvis158=nvis.get("f158",0),nvis106=nvis.get("f106",0),nvis062=nvis.get("f062",0),second_filt=sec or "",
                     A=A,S=S,A_mirror_err=abs(A-Am),ra=float(t.ra),dec=float(t.dec),**rec))
    print(t.code,prog,how,"n158",nvis.get("f158",0),"sec",sec,nvis.get(sec,0) if sec else 0,"A=%.3f e_in=%.2f e_out=%.2f dPA=%.0f"%(A,ei,eo,rec["pa_diff"]) if np.isfinite(ei) else t.code,flush=True)
R=pd.DataFrame(rows); R.to_csv("work/muse_barredgalaxies/pixstats.csv",index=False)
print(R.status.value_counts().to_dict(),flush=True)
ok=R[R.status=="OK"].copy(); ok["kind"]=ok.code.map(dict(zip(TALL.code,TALL.kind)))
print(ok.groupby(["prog","kind"])[["A","S","e_in","e_out","pa_diff"]].median().to_string(),flush=True)
print("mirror max err",ok.A_mirror_err.max(),flush=True)
stampmap={c:np.load("work/muse_barredgalaxies/stamps/%s.npz"%c) for c in ok.code}
def show(ax,arr,title):
    sg=1.4826*np.nanmedian(np.abs(arr-np.nanmedian(arr)))
    ax.imshow(arr,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=10*sg,interpolation="nearest")
    ax.add_patch(plt.Circle((HALF,HALF),0.4/0.055,fill=False,color="tab:red",lw=0.8))
    ax.set_title(title,fontsize=9); ax.set_xticks([]); ax.set_yticks([])
per_sheet=6; okcodes=ok.code.tolist()
for si in range(0,len(okcodes),per_sheet):
    chunk=okcodes[si:si+per_sheet]; fig,axes=plt.subplots(2,6,figsize=(15,6.4))
    for j,code in enumerate(chunk):
        z=stampmap[code]; a1=axes[j//3,(j%3)*2]; a2=axes[j//3,(j%3)*2+1]
        show(a1,z["s_f158"],"%s F158 (n=%d)"%(code,int(z["n_f158"])))
        if "s_f106" in z: show(a2,z["s_f106"],"F106 (n=%d)"%int(z["n_f106"]))
        elif "s_f062" in z: show(a2,z["s_f062"],"F062 (n=%d)"%int(z["n_f062"]))
        else: a2.axis("off"); a2.set_title("%s second none"%code,fontsize=9)
    for ax in axes.flat[len(chunk)*2:]: ax.axis("off")
    fig.suptitle("muse_barredgalaxies blind sheet %d (9.96 arcsec stamps, N up E left)"%(si//per_sheet+1),fontsize=10)
    fig.tight_layout(); fig.savefig("work/muse_barredgalaxies/sheets/sheet_%02d.png"%(si//per_sheet+1),dpi=100); plt.close(fig)
print("sheets done",flush=True)
