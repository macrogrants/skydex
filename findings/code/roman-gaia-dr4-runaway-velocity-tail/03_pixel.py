import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_hvsdr4")
import photlib as P
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
PS=0.055/3600.0; HALF=45
os.makedirs("work/muse_hvsdr4/pixel",exist_ok=True)
os.makedirs("work/muse_hvsdr4/chain",exist_ok=True)
P.CHAIN_DIR="work/muse_hvsdr4/chain"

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

H=pd.read_csv("work/muse_hvsdr4/tables/headline_prepixel.csv")
# reuse gaia4pm pixel PASS where identical (prog,rid) already verified there (RULES §8)
try:
    V=pd.read_csv("work/muse_gaia4pm/candidates_new.csv")
    reuse={(str(r.prog),int(r.rid)):(r.pixel_verdict,float(r.peak_off_px)) for r in V.itertuples() if str(r.pixel_verdict)=="PASS"}
except Exception as e:
    reuse={}; print("reuse load failed",e,flush=True)
print("reuse PASS available:",len(reuse),flush=True)

log=[]
for prog in ("1049","1062","1084"):
    sub=H[H.prog.astype(str)==prog]
    if len(sub)==0: continue
    C=load_cells(prog); MM=meta_map(prog,C.index)
    short="f106" if prog!="1049" else "f106"
    for r in sub.itertuples():
        rid=int(r.rid)
        if (prog,rid) in reuse:
            log.append(dict(prog=prog,rid=rid,status="OK",verdict="PASS_reused_gaia4pm",
                            peak_off_px=reuse[(prog,rid)][1],file=f"gaia4pm pixel {prog}_{rid}",note="reused gaia4pm PASS (same L3 stamps)"))
            print(prog,rid,"REUSE PASS",flush=True); continue
        fc=find_cell(C,r.ra,r.dec)
        if fc is None:
            log.append(dict(prog=prog,rid=rid,status="NO_CELL",verdict="FAIL")); continue
        cell,x,y=fc
        try:
            dcat=pd.read_parquet(f"work/highz/cat/{prog}/{cell}.parquet",columns=["x_centroid","y_centroid","visit","filt"])
        except Exception as e:
            log.append(dict(prog=prog,rid=rid,status="CATFAIL",verdict="FAIL",note=repr(e)[:80])); continue
        panels=[]
        for filt in ("f158",short):
            dd=dcat[(dcat.filt.astype(str).str.lower()==filt)&(np.hypot(dcat.x_centroid-x,dcat.y_centroid-y)<12)]
            vs=sorted(dd.visit.astype(str).unique())[:1]
            for v in vs:
                m=MM.get((cell,str(v),filt))
                if m is None: continue
                try:
                    arr,ya=P.read_rows(str(m.ckey),int(round(y))-HALF,int(round(y))+HALF)
                    xi0=int(round(x))-HALF; cut=arr[:,max(0,xi0):xi0+2*HALF+1]
                    panels.append((f"{filt} v{v}",filt,cut))
                except Exception as e:
                    log.append(dict(prog=prog,rid=rid,status=f"CUTFAIL {filt}",verdict="FAIL",note=repr(e)[:80]))
        if not panels:
            log.append(dict(prog=prog,rid=rid,status="NO_PANEL",verdict="FAIL",cell=cell)); continue
        fig,axes=plt.subplots(1,len(panels),figsize=(3*len(panels),3.2))
        if len(panels)==1: axes=[axes]
        peakinfo=[]
        for ax,(lab,filt,cut) in zip(axes,panels):
            med=np.nanmedian(cut); sg=1.4826*np.nanmedian(np.abs(cut-med))
            ax.imshow(cut-med,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=max(12*sg,1),interpolation="nearest")
            ax.plot([cut.shape[1]//2],[cut.shape[0]//2],"+",color="red",ms=8)
            ax.set_title(lab,fontsize=8); ax.set_xticks([]); ax.set_yticks([])
            c=np.nan_to_num(cut-med)
            cy,cx=cut.shape[0]//2,cut.shape[1]//2
            pk=np.unravel_index(np.argmax(c),c.shape)
            yy,xx=np.mgrid[0:c.shape[0],0:c.shape[1]]
            mask=(np.hypot(xx-pk[1],yy-pk[0])>3)&(np.hypot(xx-cx,yy-cy)<=18)
            second=float(np.max(c[mask])) if mask.any() else np.nan
            peakinfo.append(dict(filt=filt,peak_off_px=float(np.hypot(pk[1]-cx,pk[0]-cy)),
                                 second_ratio=float(second/c[pk]) if c[pk]>0 else np.nan))
        fig.suptitle(f"{prog} rid={rid} vtan={r.vtan:.0f}",fontsize=10)
        out=f"work/muse_hvsdr4/pixel/{prog}_{rid}.png"
        fig.savefig(out,dpi=110,bbox_inches="tight"); plt.close(fig)
        f158=[p for p in peakinfo if p["filt"]=="f158"]
        po=float(f158[0]["peak_off_px"]) if f158 else float(np.nanmedian([p["peak_off_px"] for p in peakinfo]))
        # operational PASS (Amendment A1): F158 peak within 3px of cross; saturated-core argmax wander noted
        verdict="PASS" if po<=3.0 else "FAIL"
        log.append(dict(prog=prog,rid=rid,status="OK",verdict=verdict,cell=cell,npanels=len(panels),
                        peak_off_px=po,
                        peak_off_med=float(np.nanmedian([p["peak_off_px"] for p in peakinfo])),
                        second_ratio=float(np.nanmedian([p["second_ratio"] for p in peakinfo])),
                        file=out))
        print(prog,rid,verdict,f"peak_off_f158={po:.2f} panels={len(panels)}",flush=True)
pd.DataFrame(log).to_csv("work/muse_hvsdr4/tables/pixel_log.csv",index=False)
print(pd.DataFrame(log).groupby("verdict").size().to_string())
