import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
sys.path.insert(0,"code/muse_eclipticwidebin")
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, pyarrow.parquet as pq
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pixlib import fetch_cutout
W="work/muse_eclipticwidebin"; OUT=f"{W}/pixel"; os.makedirs(OUT,exist_ok=True)
trig=open(f"{W}/pixel_trigger.txt").read().strip() if os.path.exists(f"{W}/pixel_trigger.txt") else "NOT_TRIGGERED missing"
print("PIXEL TRIGGER:",trig,flush=True)
pool=pd.read_parquet(f"{W}/pool_ecliptic.parquet").set_index("source_id")
cache={}
def get_det(field):
    if field in cache: return cache[field]
    try:
        if field.startswith("s1020"):
            det=pq.read_table(f"work/ucd/{field}/det.parquet").to_pandas()
            exps=pd.read_csv(f"work/ucd/{field}/exposures.csv"); cache[field]=(det,exps,"lab")
        elif field=="1083_303":
            det=pq.read_table("work/muse_gaiadr4ecliptic/det303.parquet").to_pandas()
            exps=pd.read_csv("work/muse_gaiadr4ecliptic/exposures303_chosen.csv"); cache[field]=(det,exps,"rid")
        elif field=="1083_orion":
            det=pq.read_table("work/irvar/master/orion_det.parquet").to_pandas()
            z=np.load("work/irvar/master/orion_wcsfit.npz",allow_pickle=True)
            exps=pd.DataFrame(dict(fi=np.arange(len(z["fname"])),fname=z["fname"].astype(str),filt=z["filt"].astype(str),mjd=z["mjd"]))
            cache[field]=(det,exps,"cid")
        else: cache[field]=(pd.DataFrame(),pd.DataFrame(),None)
    except Exception as e:
        print("get_det fail",field,e,flush=True); cache[field]=(pd.DataFrame(),pd.DataFrame(),None)
    return cache[field]
def best_det_row(field,rid):
    det,exps,labcol=get_det(field)
    if len(det)==0 or labcol is None: return None
    g=det[det[labcol]==rid]
    if len(g)==0: return None
    if "sn" in g: sn=g.sn.values.astype(float)
    else: sn=g.psf_flux.values/np.where(g.psf_flux_err.values>0,g.psf_flux_err.values,np.nan)
    r=g.iloc[int(np.nanargmax(sn))]
    return r,exps
def l2_key(field,r,exps):
    if field.startswith("s1020"):
        er=exps[exps.ie==int(r.ie)]
        if len(er)==0: return None,None,None
        er=er.iloc[0]
        return f"roman/public/1020/L2/{str(er.exp)}_wfi{int(r.det):02d}_{str(er.filt).lower()}_cal.asdf",float(r.x_psf),float(r.y_psf)
    if field=="1083_303":
        return f"roman/public/1083/L2/{r.exp}_wfi{int(r.det):02d}_{str(r.filt).lower()}_cal.asdf",float(r.x_psf),float(r.y_psf)
    if field=="1083_orion":
        er=exps[exps.fi==int(r.fi)]
        if len(er)==0: return None,None,None
        return f"roman/public/1083/L2/{str(er.iloc[0].fname)}_cal.asdf",float(r.x_psf),float(r.y_psf)
    return None,None,None
h=pd.read_csv(f"{W}/headline_candidates.csv").head(10)
log=[]
if not trig.startswith("TRIGGERED"):
    for _,r in h.iterrows():
        for who,sid in (("comp1",r.sid1),("comp2",r.sid2)):
            log.append(dict(pair=f"rank{int(r['rank'])}",who=who,sid=int(sid),status="NOT_TRIGGERED",peakfrac=np.nan,note="U1 provisional count 0 at frozen dual-control gate"))
    pd.DataFrame(log).to_csv(f"{W}/pixel_log.csv",index=False)
    print("PIXEL NOT TRIGGERED (stated)"); print("DONE05"); sys.exit(0)
for _,r in h.iterrows():
    for who,sid in (("comp1",int(r.sid1)),("comp2",int(r.sid2))):
        rec=dict(pair=f"rank{int(r['rank'])}",who=who,sid=sid)
        try:
            prow=pool.loc[sid]; field=str(prow.subfield); rid=int(prow.roman_rid)
            rec.update(subfield=field,roman_rid=rid)
            got=best_det_row(field,rid)
            if got is None:
                rec.update(status="NO_PANEL",note="no det row"); log.append(rec); continue
            drow,exps=got
            key,xc,yc=l2_key(field,drow,exps)
            if key is None:
                rec.update(status="NO_PANEL",note="no L2 key"); log.append(rec); continue
            cut=fetch_cutout(key,xc,yc,half=25,want_dq=False); data=cut["data"]
            if np.isfinite(data).sum()<100:
                rec.update(status="NO_PANEL",note="stamp mostly non-finite"); log.append(rec); continue
            cen=data[20:31,20:31]; peak=np.nanmax(cen)
            thr=max(peak*0.3, np.nanmedian(data)+3*np.nanstd(data)*0.1)
            yy,xx=np.mgrid[0:data.shape[0],0:data.shape[1]]
            w=np.where((np.abs(xx-25)<=15)&(np.abs(yy-25)<=15)&(data>thr),data-thr,0.0)
            if np.nansum(w)<=0:
                rec.update(status="FAIL_PEAK",peakfrac=0.0,note="no centred excess"); log.append(rec); continue
            cx=np.nansum(w*xx)/np.nansum(w); cy=np.nansum(w*yy)/np.nansum(w)
            off=float(np.hypot(cx-25,cy-25))*0.11
            c=np.nan_to_num(data-np.nanmedian(data)); pf=float(c[25,25]/np.abs(c).max()) if np.abs(c).max()>0 else np.nan
            status="PASS" if (off<0.33 and pf>=0.5) else "FAIL_PEAK"
            rec.update(status=status,peakfrac=round(pf,3),centroid_off_arcsec=round(off,3))
            fig,ax=plt.subplots(figsize=(2.6,2.6))
            lo,hi=np.nanpercentile(data,[2,99.5])
            ax.imshow(data,origin="lower",cmap="viridis",vmin=lo,vmax=hi if hi>lo else peak)
            ax.plot([25],[25],"r+",ms=8); ax.set_title(f"{rec['pair']} {who} {field} rid{rid}",fontsize=7)
            ax.set_xticks([]); ax.set_yticks([])
            out=f"{OUT}/{rec['pair']}_{who}.png"; fig.savefig(out,dpi=100,bbox_inches="tight"); plt.close(fig)
        except Exception as e:
            rec.update(status="NO_PANEL",note=f"fetch failed {type(e).__name__}")
        log.append(rec); print(rec,flush=True)
pd.DataFrame(log).to_csv(f"{W}/pixel_log.csv",index=False)
print(pd.DataFrame(log).to_string(index=False)); print("DONE05")
