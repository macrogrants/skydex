import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_deepwidebin")
import photlib as P
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
PS=0.055/3600.0; HALF=45
os.makedirs("work/muse_deepwidebin/pixel",exist_ok=True); os.makedirs("work/muse_deepwidebin/chain",exist_ok=True)
P.CHAIN_DIR="work/muse_deepwidebin/chain"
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
h=pd.read_csv("work/muse_deepwidebin/headline_candidates.csv")
h["min_plx_snr"]=np.minimum(h.plx_snr1,h.plx_snr2)
top=h.sort_values("min_plx_snr",ascending=False).head(10).copy()
top.to_csv("work/muse_deepwidebin/pixel_top10.csv",index=False)
targets=[]
for _,r in top.iterrows():
    lab=f"{int(r.prog)}_{int(r.rank_in_field)}"
    targets.append(dict(pair=lab,prog=int(r.prog),who="comp1",ra=r.ra1,dec=r.dec1,sid=int(r.sid1)))
    targets.append(dict(pair=lab,prog=int(r.prog),who="comp2",ra=r.ra2,dec=r.dec2,sid=int(r.sid2)))
pool=pd.concat([pd.read_parquet(f"work/muse_deepwidebin/pool_{p}.parquet") for p in (1049,1062,1084)])
n158map={int(r.source_id):r.n158 for r in pool.itertuples()}
log=[]
for prog in (1049,1062,1084):
    sub=[t for t in targets if t["prog"]==prog]
    if not sub: continue
    C=load_cells(prog); MM=meta_map(prog,C.index)
    short="f062" if prog!="1084" else "f106"
    for t in sub:
        fc=find_cell(C,t["ra"],t["dec"])
        if fc is None: log.append(dict(pair=t["pair"],who=t["who"],prog=prog,sid=t["sid"],status="NO_CELL",peakfrac=np.nan,n158=n158map.get(t["sid"]))); continue
        cell,x,y=fc; panels=[]
        try: dcat=pd.read_parquet(f"work/highz/cat/{prog}/{cell}.parquet",columns=["x_centroid","y_centroid","visit","filt"])
        except Exception as e: log.append(dict(pair=t["pair"],who=t["who"],prog=prog,sid=t["sid"],status="CATFAIL",peakfrac=np.nan,n158=n158map.get(t["sid"]))); continue
        for filt in ("f158",short):
            dd=dcat[(dcat.filt.astype(str).str.lower()==filt)&(np.hypot(dcat.x_centroid-x,dcat.y_centroid-y)<12)]
            for v in sorted(dd.visit.astype(str).unique())[:1]:
                m=MM.get((cell,str(v),filt))
                if m is None: continue
                try:
                    arr,ya=P.read_rows(str(m.ckey),int(round(y))-HALF,int(round(y))+HALF)
                    xi0=int(round(x))-HALF; cut=arr[:,max(0,xi0):xi0+2*HALF+1]
                    if cut.shape[0]==2*HALF+1 and cut.shape[1]==2*HALF+1: panels.append((f"{filt} v{v}",cut))
                except Exception as e: pass
        if not panels: log.append(dict(pair=t["pair"],who=t["who"],prog=prog,sid=t["sid"],status="NO_PANEL",peakfrac=np.nan,n158=n158map.get(t["sid"]))); continue
        fig,axes=plt.subplots(1,len(panels),figsize=(3*len(panels),3.2))
        if len(panels)==1: axes=[axes]
        peakfrac=[]
        for ax,(lab2,cut) in zip(axes,panels):
            med=np.nanmedian(cut); sg=1.4826*np.nanmedian(np.abs(cut-med))
            ax.imshow(cut-med,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=max(12*sg,1),interpolation="nearest")
            ax.plot([cut.shape[1]//2],[cut.shape[0]//2],"+",color="red",ms=8); ax.set_title(lab2,fontsize=8); ax.set_xticks([]); ax.set_yticks([])
            c=np.nan_to_num(cut-med); pk=np.abs(c).max(); peakfrac.append(float(c[cut.shape[0]//2,cut.shape[1]//2]/pk) if pk>0 else np.nan)
        fig.suptitle(t[chr(112)+chr(97)+chr(105)+chr(114)]+chr(32)+t[chr(119)+chr(104)+chr(111)]+chr(32)+str(prog),fontsize=10)
        out="work/muse_deepwidebin/pixel/"+t[chr(112)+chr(97)+chr(105)+chr(114)]+"_"+t[chr(119)+chr(104)+chr(111)]+".png"; fig.savefig(out,dpi=110,bbox_inches="tight"); plt.close(fig)
        pf=float(np.nanmedian(peakfrac))
        log.append(dict(pair=t["pair"],who=t["who"],prog=prog,sid=t["sid"],status="OK" if pf>=0.5 else "FAIL_PEAK",peakfrac=round(pf,3),n158=n158map.get(t["sid"]),file=out))
        print(t["pair"],t["who"],log[-1]["status"],round(pf,3),flush=True)
pd.DataFrame(log).to_csv("work/muse_deepwidebin/pixel_log.csv",index=False)
print(pd.DataFrame(log).to_string(index=False)); print("DONE05")
