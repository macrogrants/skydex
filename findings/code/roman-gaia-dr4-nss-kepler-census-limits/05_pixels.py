import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel confirmation (frozen subset): EXO/BH flagged rows + 6 brightest flagged NSS2.
# Route (amended implementation, see RULES A2): per-exposure L4 catalogue row gives
# detector pixel (x_psf,y_psf,det) for the obj best exposure (ie/det in obj.parquet);
# stamp from that exposure-detector L2 _cal.asdf downloaded once, rendered, deleted.
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, subprocess, os as _os, glob, sys
sys.path.insert(0,"code"); import s3util
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_kepnss4"); HALF=45
_os.makedirs(os.path.join(W,"pixel"),exist_ok=True); _os.makedirs(os.path.join(W,"l2tmp"),exist_ok=True)
M=pd.read_csv(os.path.join(W,"matches_all.csv"))
cones=pd.read_csv(os.path.join(W,"skydex_cones_flagged.csv")) if _os.path.exists(os.path.join(W,"skydex_cones_flagged.csv")) else pd.DataFrame(columns=["id"])
hit=set(cones["id"].astype(str)) if len(cones) and "id" in cones else set()
F=M[M.characterized&M.pointlike].copy(); F["flag_id"]=F["list"]+"_"+F.source_id.astype(str)
FNF=F[~F.flag_id.isin(hit)]
T=pd.concat([FNF[(FNF["list"]=="BH")|(FNF["list"]=="EXO")], FNF[FNF["list"]=="NSS2"].nsmallest(6,"mag_f146")],ignore_index=True)
T.to_csv(os.path.join(W,"pixel_subset.csv"),index=False)
print("pixel subset n=%d"%len(T),flush=True)
obj=pd.read_parquet(os.path.join(ROOT,"work/pm/kepler1087/obj.parquet"),columns=["idx","ie","det"])
obj=obj.set_index("idx")
detstats=pd.read_csv(os.path.join(ROOT,"work/pm/kepler1087/det_stats.csv"))
ie2exp=detstats.drop_duplicates("ie").set_index("ie")["exp"].to_dict()
log=[]
for r in T.itertuples():
    sid=int(r.source_id); idx=int(r.roman_idx)
    try:
        ie=int(obj.loc[idx,"ie"]); det=int(obj.loc[idx,"det"])
    except Exception as e:
        log.append(dict(list=r.list,source_id=sid,status="NO_OBJ %r"%e)); continue
    exp=ie2exp.get(ie)
    cat=f"work/pm/kepler1087/roman/{exp}_f146.parquet"
    try:
        d=pd.read_parquet(os.path.join(ROOT,cat),columns=["ra_psf","dec_psf","x_psf","y_psf","det"])
    except Exception as e:
        log.append(dict(list=r.list,source_id=sid,status="CATFAIL %r"%e,exp=exp)); print(sid,"CATFAIL",e,flush=True); continue
    d=d[(d.det==det)&np.isfinite(d.x_psf)&np.isfinite(d.y_psf)&np.isfinite(d.ra_psf)&np.isfinite(d.dec_psf)]
    dist=np.hypot((d.ra_psf.values-r.roman_ra)*np.cos(np.radians(r.roman_dec))*3600,(d.dec_psf.values-r.roman_dec)*3600)
    j=int(np.argmin(dist))
    if dist[j]>2.0:
        log.append(dict(list=r.list,source_id=sid,status="CATFAR %.2f arcsec"%dist[j],exp=exp,det=det)); print(sid,"CATFAR",dist[j],flush=True); continue
    x=float(d.x_psf.values[j]); y=float(d.y_psf.values[j])
    key=f"roman/public/1087/L2/{exp}_wfi{det:02d}_f146_cal.asdf"
    local=os.path.join(W,"l2tmp",_os.path.basename(key))
    try:
        import asdf
        s3util.get(key,local)
        with asdf.open(local) as af:
            arr=np.asarray(af["roman"]["data"],dtype=float)
        _os.remove(local)
    except Exception as e:
        if _os.path.exists(local): _os.remove(local)
        log.append(dict(list=r.list,source_id=sid,status="DLFAIL %r"%e,exp=exp,det=det)); print(sid,"DLFAIL",e,flush=True); continue
    xi,yi=int(round(x)),int(round(y))
    cut=arr[max(0,yi-HALF):yi+HALF+1, max(0,xi-HALF):xi+HALF+1]
    fig,ax=plt.subplots(figsize=(3.4,3.2))
    med=np.nanmedian(cut); sg=1.4826*np.nanmedian(np.abs(cut-med))
    ax.imshow(cut,vmin=med-2*sg,vmax=med+40*sg,cmap="viridis",origin="lower")
    ax.plot([xi-max(0,xi-HALF)],[yi-max(0,yi-HALF)],"r+",ms=8,mew=1.5)
    ax.set_title("L2 F146 sid %d"%sid,fontsize=8); ax.set_xticks([]); ax.set_yticks([])
    iy,ix=np.unravel_index(np.nanargmax(cut),cut.shape)
    off=float(np.hypot(ix-(xi-max(0,xi-HALF)),iy-(yi-max(0,yi-HALF))))
    fn=os.path.join(W,"pixel","sid%d_%s.png"%(sid,r.list))
    fig.tight_layout(); fig.savefig(fn,dpi=110); plt.close(fig)
    log.append(dict(list=r.list,source_id=sid,status="OK",exp=exp,det=det,x_psf=x,y_psf=y,
                    cat_sep_arcsec=float(dist[j]),peak_off_px=off,ndate=float(r.ndate),file="work/muse_kepnss4/pixel/"+_os.path.basename(fn)))
    print(sid,"OK off_px=%.1f exp=%s det=%d"%(off,exp,det),flush=True)
pd.DataFrame(log).to_csv(os.path.join(W,"pixel_log.csv"),index=False)
print("DONE")
