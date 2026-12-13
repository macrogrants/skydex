import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Pixel-check Tier-2 targets (RULES frozen 2026-12-13). F158 quantitative
PASS frozen there; second filter recorded where meta exists. Stamps via
photlib range reads (needed rows only; nothing retained except montages)."""
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_voiddwarfs")
import photlib as P
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
PS=0.055/3600.0; HALF=90; MAXVIS=3
T=pd.read_csv("work/muse_voiddwarfs/tier2_targets.csv")
print("targets",len(T),flush=True)

def load_cells(prog):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob(f"work/highz/cat/{prog}/meta_*.csv"))],ignore_index=True)
    m=m.drop_duplicates("cell").set_index("cell")[["ra_ref","dec_ref","x_ref","y_ref","ra_c","dec_c"]].astype(float)
    a0,d0=np.radians(m.ra_ref),np.radians(m.dec_ref); a,d=np.radians(m.ra_c),np.radians(m.dec_c)
    cosc=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
    xi=np.degrees(np.cos(d)*np.sin(a-a0)/cosc)/PS
    fam=np.where(abs(m.x_ref.values-xi.values-2499.5)<3,"L",np.where(abs(m.x_ref.values+xi.values-2499.5)<3,"R","?"))
    m["family"]=fam; return m[m.family=="L"]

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
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob(f"work/highz/cat/{prog}/meta_*.csv"))],ignore_index=True)
    m=m.drop_duplicates(["cell","visit","filt"]); m=m[m.cell.isin(cells_index)]
    m["ckey"]=m.key.str.replace("/L4/","/L3/",regex=False).str.replace("_cat.parquet","_coadd.asdf",regex=False)
    m["filt"]=m.filt.astype(str).str.lower(); m["visit"]=m.visit.astype(str)
    return {(r.cell,r.visit,r.filt):r for r in m.itertuples()}, m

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

def apsum(stamp,r_arcsec):
    yy,xx=np.mgrid[0:stamp.shape[0],0:stamp.shape[1]]
    r=np.hypot(xx-HALF,yy-HALF)*0.055
    bg=np.nanmedian(stamp[(r>=3.0)&(r<=4.9)]); I=stamp-bg
    m=r<=r_arcsec; flux=float(np.nansum(I[m])); sums=[]
    step=max(3,int(round(2*r_arcsec/0.055))); rad=int(np.ceil(r_arcsec/0.055))
    for gy in range(rad,HALF*2-rad,step):
        for gx in range(rad,HALF*2-rad,step):
            if np.hypot(gx-HALF,gy-HALF)*0.055<2.0: continue
            patch=I[gy-rad:gy+rad+1,gx-rad:gx+rad+1]
            yy2,xx2=np.mgrid[-rad:rad+1,-rad:rad+1]
            mm=np.hypot(xx2,yy2)*0.055<=r_arcsec
            sums.append(float(np.nansum(patch[mm])))
    sums=np.array(sums); sig=1.4826*np.median(np.abs(sums-np.median(sums))) if len(sums)>5 else np.nan
    return flux,sig,len(sums)

progs=sorted(T.prog.unique()) if len(T) else []
cells_by={p:load_cells(int(p)) for p in progs}
meta_by={}; meta_df={}
for p in progs:
    meta_by[int(p)],meta_df[int(p)]=meta_map(int(p),cells_by[p].index)
cat_cache={}
def visits_for(prog,cell,x,y,filt):
    ck=(prog,cell)
    if ck not in cat_cache:
        try:
            d=pd.read_parquet(f"work/highz/cat/{prog}/{cell}.parquet",columns=["x_centroid","y_centroid","visit","filt"])
        except Exception:
            return []
        d["visit"]=d.visit.astype(str); d["filt"]=d.filt.astype(str).str.lower(); cat_cache[ck]=d
    d=cat_cache[ck]; d=d[d.filt==filt]
    if len(d)==0: return []
    dist=np.hypot(d.x_centroid.values-x,d.y_centroid.values-y); ok=d[dist<=9.0]
    out=[]
    for v in sorted(ok.visit.unique()):
        mm=meta_by[prog].get((cell,v,filt))
        if mm is not None: out.append((str(v),float(mm.exptime) if pd.notna(mm.exptime) else 0.0,str(mm.ckey)))
    out.sort(key=lambda t:-t[1]); return out[:MAXVIS]

def stamp_for(prog,cell,x,y,filt):
    vs=visits_for(prog,cell,x,y,filt)
    if not vs:
        cand=[(str(vv),float(mm.exptime) if pd.notna(mm.exptime) else 0.0,str(mm.ckey)) for (cc,vv,ff),mm in meta_by[prog].items() if cc==cell and ff==filt]
        cand.sort(key=lambda tt:-tt[1]); vs=cand[:MAXVIS]
    if not vs: return None,0,filt
    cuts=[cut_one((k,x,y)) for _,_,k in vs]
    comb,n=combine(cuts); return comb,n,filt

rows=[]; stamps={}
for t in T.itertuples():
    prog=int(t.prog)
    rep_ok=isinstance(t.rep_cell,str) and t.rep_cell not in ("nan","") and np.isfinite(t.rep_x)
    if rep_ok: cell,x,y=t.rep_cell,float(t.rep_x),float(t.rep_y); how="rep"
    else:
        fc=find_cell(cells_by[prog],float(t.ra),float(t.dec))
        if fc is None:
            rows.append(dict(tid=t.tid,prog=prog,status="NO_CELL",ra=t.ra,dec=t.dec,m158=t.m158,region_id=int(t.region_id))); continue
        cell,x,y=fc; how="find_cell"
    comb,nvis,_=stamp_for(prog,cell,x,y,"f158")
    if comb is None:
        rows.append(dict(tid=t.tid,prog=prog,status="NO_STAMP",ra=t.ra,dec=t.dec,m158=t.m158,region_id=int(t.region_id),rep_how=how,cell=cell,nvis158=0)); continue
    stamps[t.tid]=comb
    fin=float(np.isfinite(comb).mean())
    f05,s05,_=apsum(comb,0.50); f011,_,_=apsum(comb,0.11)
    snr05=f05/s05 if s05 and np.isfinite(s05) and s05>0 else np.nan
    ratio=f011/f05 if f05 else np.nan
    passed=bool(fin>=0.80 and np.isfinite(snr05) and snr05>=5 and np.isfinite(ratio) and ratio<0.70)
    # second filter: most common other filt in this cell's meta
    mdf=meta_df[prog]; others=[f for f in mdf[mdf.cell==cell].filt.unique() if str(f).lower()!="f158"]
    snr2=np.nan; filt2=""; nvis2=0
    if others:
        # prefer f062, else first sorted
        filt2="f062" if "f062" in others else sorted(others)[0]
        comb2,nvis2,_=stamp_for(prog,cell,x,y,filt2)
        if comb2 is not None:
            f2,s2,_=apsum(comb2,0.50); snr2=f2/s2 if s2 and np.isfinite(s2) and s2>0 else np.nan
    rows.append(dict(tid=t.tid,prog=prog,status="OK",ra=float(t.ra),dec=float(t.dec),m158=float(t.m158),region_id=int(t.region_id),
                     r50=float(t.r50),mu_r50=float(t.mu_r50),C1_match=float(t.C1_match) if np.isfinite(t.C1_match) else np.nan,
                     rep_how=how,cell=cell,nvis158=int(nvis),finite_frac=fin,flux_r05=f05,sig_r05=float(s05),
                     snr_r05=float(snr05),ratio_r011_r05=float(ratio),pixel_quant_pass=passed,
                     filt2=filt2,nvis2=int(nvis2),snr2_r05=float(snr2) if np.isfinite(snr2) else np.nan))
    print(t.tid,prog,"fin %.2f SNR %.1f ratio %.3f PASS %s | 2nd %s SNR %s"%(fin,snr05,ratio,passed,filt2,("%.1f"%snr2 if np.isfinite(snr2) else "NA")),flush=True)

R=pd.DataFrame(rows); R.to_csv("work/muse_voiddwarfs/pixel_quant.csv",index=False)
print(R.to_string(index=False),flush=True)
for prog in progs:
    codes=[c for c in T[T.prog==prog].tid if c in stamps]
    if not codes: continue
    ncol=5; nrow=int(np.ceil(len(codes)/ncol))
    fig,axes=plt.subplots(nrow,ncol,figsize=(15,3.0*nrow)); axes=np.atleast_2d(axes)
    for ax in axes.flat: ax.axis("off")
    for j,code in enumerate(codes):
        ax=axes[j//ncol,j%ncol]; st=stamps[code]
        sg=1.4826*np.nanmedian(np.abs(st-np.nanmedian(st)))
        ax.imshow(st,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=10*sg,interpolation="nearest")
        ax.add_patch(plt.Circle((HALF,HALF),0.5/0.055,fill=False,color="tab:red",lw=1.0))
        rr=R[R.tid==code]
        lab=f"{code} m={float(rr.m158.iloc[0]):.2f} SNR={float(rr.snr_r05.iloc[0]):.1f} pass={bool(rr.pixel_quant_pass.iloc[0])}" if len(rr) else code
        ax.set_title(lab,fontsize=9); ax.axis("on"); ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"Tier-2 void dwarf candidates {prog}: L3 F158 stamps (9.96 arcsec, red circle 0.5 arcsec)",fontsize=11)
    fig.tight_layout(); fig.savefig(f"work/muse_voiddwarfs/pixel_montage_{prog}.png",dpi=120); plt.close(fig)
    print("montage",prog,"done",flush=True)
