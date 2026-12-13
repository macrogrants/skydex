import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel confirmation subset (frozen): 6 brightest flagged NSS2 rows (characterized +
# point-like + no Skydex hit <2arcsec) by Roman F158-equivalent AB (fall back to
# brightest available filter). L3 coadd stamps via copied photlib range reads.
# Needed stamps only; small PNGs kept in work/, no cal images downloaded.
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_gaia4nss")
import photlib as P
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
PS=0.055/3600.0; HALF=45
os.makedirs("work/muse_gaia4nss/pixel",exist_ok=True)
os.makedirs("work/muse_gaia4nss/chain",exist_ok=True)
P.CHAIN_DIR="work/muse_gaia4nss/chain"
PRIOR={4829970416919005824,1652341813615032064,1652358929060760704}  # Skydex hits in 06

def load_cells(prog):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob(f"work/highz/cat/{prog}/meta_*.csv"))],ignore_index=True)
    m=m.drop_duplicates("cell").set_index("cell")[["ra_ref","dec_ref","x_ref","y_ref","ra_c","dec_c"]].astype(float)
    a0,d0=np.radians(m.ra_ref),np.radians(m.dec_ref); a,d=np.radians(m.ra_c),np.radians(m.dec_c)
    cosc=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
    xi=np.degrees(np.cos(d)*np.sin(a-a0)/cosc)/PS
    fam=np.where(abs(m.x_ref.values-xi.values-2499.5)<3,"L",np.where(abs(m.x_ref.values+xi.values-2499.5)<3,"R","?"))
    m["family"]=fam
    return m[m.family=="L"]
def sky2pix(C,cell,ra,dec):
    c=C.loc[cell]; a0,d0=np.radians(c.ra_ref),np.radians(c.dec_ref)
    a,d=np.radians(float(ra)),np.radians(float(dec))
    cosc=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
    xi=np.cos(d)*np.sin(a-a0)/cosc; eta=(np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a-a0))/cosc
    return float(c.x_ref-np.degrees(xi)/PS), float(c.y_ref+np.degrees(eta)/PS)
def find_cell(C,ra,dec):
    d2=((C.ra_c-ra)*np.cos(np.radians(dec)))**2+(C.dec_c-dec)**2
    for cell in d2.nsmallest(6).index:
        x,y=sky2pix(C,cell,ra,dec)
        if 100<=x<4900 and 100<=y<4900: return cell,x,y
    return None
def meta_map(prog,cells):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob(f"work/highz/cat/{prog}/meta_*.csv"))],ignore_index=True)
    m=m.drop_duplicates(["cell","visit","filt"]); m=m[m.cell.isin(cells)]
    m["ckey"]=m.key.str.replace("/L4/","/L3/",regex=False).str.replace("_cat.parquet","_coadd.asdf",regex=False)
    m["filt"]=m.filt.astype(str).str.lower(); m["visit"]=m.visit.astype(str)
    return {(r.cell,r.visit,r.filt):r for r in m.itertuples()}

M=pd.read_csv("work/muse_gaia4nss/matches_all.csv")
F=M[M.characterized&M.pointlike&(M["list"]=="NSS2")&(~M.source_id.isin(PRIOR))].copy()
F["mag_best"]=F[["mag_f158","mag_f062","mag_f106","mag_f129","mag_f184","mag_f087"]].min(axis=1)
T=F.nsmallest(6,"mag_best").copy()
T.to_csv("work/muse_gaia4nss/pixel_subset.csv",index=False)
print("pixel subset:\n",T[["field","source_id","roman_rid","mag_f158","mag_best","nep","nexp","sep_arcsec"]].to_string(),flush=True)
log=[]
for prog in ("1049","1062","1084"):
    sub=T[T["field"].astype(str)==prog]
    if len(sub)==0: continue
    C=load_cells(prog); MM=meta_map(prog,C.index)
    short="f062" if prog!="1084" else "f106"
    for r in sub.itertuples():
        fc=find_cell(C,r.roman_ra,r.roman_dec)
        if fc is None:
            log.append(dict(field=prog,source_id=int(r.source_id),status="NO_CELL")); print(prog,r.source_id,"NO_CELL",flush=True); continue
        cell,x,y=fc
        try:
            dcat=pd.read_parquet(f"work/highz/cat/{prog}/{cell}.parquet",columns=["x_centroid","y_centroid","visit","filt"])
        except Exception as e:
            log.append(dict(field=prog,source_id=int(r.source_id),status="CATFAIL")); continue
        panels=[]
        for filt in ("f158",short):
            dd=dcat[(dcat.filt.astype(str).str.lower()==filt)&(np.hypot(dcat.x_centroid-x,dcat.y_centroid-y)<12)]
            vs=sorted(dd.visit.astype(str).unique())[:2]
            for v in vs:
                mm=MM.get((cell,str(v),filt))
                if mm is None: continue
                try:
                    arr,ya=P.read_rows(str(mm.ckey),int(round(y))-HALF,int(round(y))+HALF)
                    xi0=int(round(x))-HALF; cut=arr[:,max(0,xi0):xi0+2*HALF+1]
                    panels.append((f"{filt} v{v}",cut))
                except Exception as e:
                    log.append(dict(field=prog,source_id=int(r.source_id),status=f"CUTFAIL {filt} {e!r:.60}"))
        if not panels:
            log.append(dict(field=prog,source_id=int(r.source_id),status="NO_PANEL",cell=cell)); print(prog,r.source_id,"NO_PANEL",flush=True); continue
        fig,axes=plt.subplots(1,len(panels),figsize=(3*len(panels),3.2))
        if len(panels)==1: axes=[axes]
        peakinfo=[]
        for ax,(lab,cut) in zip(axes,panels):
            med=np.nanmedian(cut); sg=1.4826*np.nanmedian(np.abs(cut-med))
            ax.imshow(cut,vmin=med-2*sg,vmax=med+40*sg,cmap="viridis",origin="lower")
            ax.plot([HALF],[HALF],"r+",ms=8,mew=1.5); ax.set_title(lab,fontsize=8); ax.set_xticks([]); ax.set_yticks([])
            iy,ix=np.unravel_index(np.nanargmax(cut),cut.shape)
            peakinfo.append("%s peak_off_px=%.1f (dx=%d dy=%d)"%(lab,np.hypot(ix-HALF,iy-HALF),ix-HALF,iy-HALF))
        fig.suptitle("sid %d field %s roman rid %d"%(r.source_id,prog,int(r.roman_rid)),fontsize=9)
        fn=f"work/muse_gaia4nss/pixel/sid{r.source_id}_{prog}.png"
        fig.tight_layout(); fig.savefig(fn,dpi=110); plt.close(fig)
        log.append(dict(field=prog,source_id=int(r.source_id),status="OK",cell=cell,n_panels=len(panels),
                        peak="; ".join(peakinfo),file=fn,nep=float(r.nep),nexp=float(r.nexp)))
        print(prog,r.source_id,"OK",peakinfo,flush=True)
pd.DataFrame(log).to_csv("work/muse_gaia4nss/pixel_log.csv",index=False)
print("DONE")
