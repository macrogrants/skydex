import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Deep-field finalist pixel vetting: L3 sky-cell coadd stamps (range reads via
# copied photlib, CHAIN_DIR own work dir). Criteria recorded per panel:
# centred peak fraction and peak offset from cross. PASS judged in 06 verdicts
# from these metrics + montage viewing (frozen: median peakfrac>=0.5 and
# median peak offset <=2px over panels with a detection, at least 2 panels).
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_romanredorphan")
import photlib as P
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
PS=0.055/3600.0; HALF=30
os.makedirs("work/muse_romanredorphan/pixel",exist_ok=True)
os.makedirs("work/muse_romanredorphan/chain",exist_ok=True)
P.CHAIN_DIR="work/muse_romanredorphan/chain"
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

T=pd.read_csv("work/muse_romanredorphan/finalists.csv",dtype={"fid_str":str})
T["field"]=T["field"].astype(str)
T=T[T.field.isin(["1049","1062","1084"])].copy()
print("deep finalists",len(T),flush=True)
log=[]
for prog in ("1049","1062","1084"):
    C=load_cells(prog); MM=meta_map(prog,C.index)
    sub=T[T.field==prog]
    short="f062" if prog!="1084" else "f106"
    for r in sub.itertuples():
        fc=find_cell(C,r.ra,r.dec)
        if fc is None:
            log.append(dict(fid_str=r.fid_str,field=prog,status="NO_CELL")); continue
        cell,x,y=fc
        try:
            dcat=pd.read_parquet(f"work/highz/cat/{prog}/{cell}.parquet",columns=["x_centroid","y_centroid","visit","filt"])
        except Exception as e:
            log.append(dict(fid_str=r.fid_str,field=prog,status="CATFAIL "+repr(e)[:60])); continue
        panels=[]
        for filt in ("f158",short):
            dd=dcat[(dcat.filt.astype(str).str.lower()==filt)&(np.hypot(dcat.x_centroid-x,dcat.y_centroid-y)<12)]
            vs=sorted(dd.visit.astype(str).unique())[:2]
            for v in vs:
                m=MM.get((cell,str(v),filt))
                if m is None: continue
                try:
                    arr,ya=P.read_rows(str(m.ckey),int(round(y))-HALF,int(round(y))+HALF)
                    xi0=int(round(x))-HALF; cut=arr[:,max(0,xi0):xi0+2*HALF+1]
                    panels.append((f"{filt} v{v}",cut))
                except Exception as e:
                    log.append(dict(fid_str=r.fid_str,field=prog,status=f"CUTFAIL {filt} {e!r:.60}"))
        if not panels:
            log.append(dict(fid_str=r.fid_str,field=prog,status="NO_PANEL",cell=cell)); continue
        fig,axes=plt.subplots(1,len(panels),figsize=(2.6*len(panels),2.8))
        if len(panels)==1: axes=[axes]
        peakfrac=[]; offsets=[]; snrs=[]
        for ax,(lab,cut) in zip(axes,panels):
            med=np.nanmedian(cut); sg=1.4826*np.nanmedian(np.abs(cut-med))
            ax.imshow(cut-med,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=max(12*sg,1),interpolation="nearest")
            cy,cx=cut.shape[0]//2,cut.shape[1]//2
            ax.plot([cx],[cy],"+",color="red",ms=8)
            ax.set_title(lab,fontsize=8); ax.set_xticks([]); ax.set_yticks([])
            c=np.nan_to_num(cut-med); pk=np.abs(c).max()
            peakfrac.append(float(c[cy,cx]/pk) if pk>0 else np.nan)
            py,px=np.unravel_index(np.argmax(c),c.shape)
            offsets.append(float(np.hypot(px-cx,py-cy)))
            snrs.append(float(c[py,px]/sg) if sg>0 else np.nan)
        fig.suptitle(f"{prog} {r.fid_str} F158={r.mag_f158:.2f} prim={r.prim_colour:.2f}",fontsize=9)
        out=f"work/muse_romanredorphan/pixel/{r.fid_str.replace('/','_')}.png"
        fig.savefig(out,dpi=100,bbox_inches="tight"); plt.close(fig)
        log.append(dict(fid_str=r.fid_str,field=prog,status="OK",cell=cell,npanels=len(panels),
                        peakfrac_med=float(np.nanmedian(peakfrac)),peakoff_med=float(np.nanmedian(offsets)),
                        peak_snr_med=float(np.nanmedian(snrs)),file=out))
        print(prog,r.fid_str,"OK panels",len(panels),flush=True)
L=pd.DataFrame(log)
L.to_csv("work/muse_romanredorphan/pixel_deep_log.csv",index=False)
print(L.to_string(index=False),flush=True)
print("PIXELS DEEP DONE")
