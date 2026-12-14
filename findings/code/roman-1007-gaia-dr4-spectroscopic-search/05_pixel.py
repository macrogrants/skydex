import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys
sys.path.insert(0,"code")
import s3util
import numpy as np, pandas as pd
OUT="work/muse_gaiadr41007spec"
lines=["PIXEL CHECK frozen cap: 5 brightest novelty candidates by R-orphan F146 mag (truncation stated)."]
try:
    S=pd.read_csv(OUT+"/spec_catalogue_novelty.csv",dtype={"source_id":str},low_memory=False)
    P=S[S.novelty_pass==True].sort_values("orph_mag").head(5).copy()
except Exception as e:
    lines.append(f"pixel targets unavailable {e!r} -> PIXEL NOT CHECKED"); P=pd.DataFrame()
lines.append(f"pixel targets n={len(P)} of novelty {0 if P is None else len(P)} shown; total novelty in novelty_summary.txt")
PX=0.11
def measure(arr,x,y):
    xi,yi=int(round(x)),int(round(y)); R=45
    if yi-R<0 or xi-R<0 or yi+R>=arr.shape[0] or xi+R>=arr.shape[1]: return dict(growth=np.nan,centroid_off_arcsec=np.inf)
    ssub=arr[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8")
    yy,xx=np.mgrid[0:ssub.shape[0],0:ssub.shape[1]]; r=np.hypot(xx-R,yy-R)*PX
    sk=np.nanmedian(ssub[(r>1.4)&(r<2.2)]); s=ssub-sk
    def ap(rr): return float(np.nansum(s[r<=rr]))
    f02,f04=ap(0.2),ap(0.4)
    m=(r<=0.3)&(s>0)
    off=float(np.hypot(float(np.nansum(xx[m]*s[m])/np.nansum(s[m]))-R,float(np.nansum(yy[m]*s[m])/np.nansum(s[m]))-R)*PX) if m.sum()>3 and np.nansum(s[m])>0 else np.inf
    return dict(growth=(f04/f02 if f02 else np.nan),centroid_off_arcsec=off)
def wedge_toward(arr,x,y,xb,yb):
    xi,yi=int(round(x)),int(round(y)); R=20
    if yi-R<0 or xi-R<0 or yi+R>=arr.shape[0] or xi+R>=arr.shape[1]: return np.nan,np.nan
    ssub=arr[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8")
    yy,xx=np.mgrid[0:ssub.shape[0],0:ssub.shape[1]]; dx,dy=xx-R,yy-R; r=np.hypot(dx,dy); ang=np.arctan2(dy,dx); ta=np.arctan2(yb-y,xb-x)
    def wedge(a0):
        d=np.abs((ang-a0+np.pi)%(2*np.pi)-np.pi); mm=(r>=3)&(r<=15)&(d<0.35); return float(np.nanmean(ssub[mm])) if mm.any() else np.nan
    return wedge(ta),wedge(ta+np.pi)
try: DET=pd.read_parquet("work/muse_1007orphan/det_1007.parquet")
except Exception as e: DET=None; lines.append(f"det cache unavailable {e!r} -> growth-star control NOT CHECKED")
rows=[]
for _,cand in P.iterrows():
    rec=dict(source_id=str(cand.source_id),ra=float(cand.ra_prop),dec=float(cand.dec_prop),z=float(cand.z) if pd.notna(cand.z) else np.nan,orph_mag=float(cand.orph_mag),orph_nvisits=float(cand.orph_nvisits) if pd.notna(cand.orph_nvisits) else np.nan,pixel_pass=False,pixel_status="PIXEL_NOT_CHECKED")
    exp=str(cand.orph_best_exp); det=int(float(cand.orph_best_det)); x=float(cand.orph_best_x); y=float(cand.orph_best_y)
    stem=f"{exp}_wfi{det:02d}_f146"; dest=f"{OUT}/tmp_{stem}_cal.asdf"
    try:
        s3util.get(f"roman/public/1007/L2/{stem}_cal.asdf",dest)
        import asdf
        with asdf.open(dest) as af: arr=np.asarray(af["roman"]["data"]).astype("f8")
    except Exception as e:
        lines.append(f"{cand.source_id} L2 fetch fail {stem} {e!r}"); rows.append(rec); continue
    finally:
        try: os.unlink(dest)
        except Exception: pass
    mm=measure(arr,x,y); gstar=np.nan; nb=np.array([],dtype=int); wt=np.nan; wo=np.nan
    if DET is not None:
        dd=DET[(DET.exp==exp)&(DET.det==det)]
        if len(dd):
            dpx=np.hypot(dd.x.values-x,dd.y.values-y); mags=dd.mag.values.astype(float)
            for k in np.argsort(mags):
                if 200<dpx[k]<2000: gstar=measure(arr,float(dd.x.values[k]),float(dd.y.values[k]))["growth"]; break
            nb=np.where((dpx<=11)&(dpx>4.5)&(mags<float(cand.orph_mag)+2.0))[0]
            if len(nb):
                k=nb[np.argmin(mags[nb])]; wt,wo=wedge_toward(arr,x,y,float(dd.x.values[k]),float(dd.y.values[k]))
    p1=np.isfinite(gstar) and np.isfinite(mm["growth"]) and mm["centroid_off_arcsec"]<=0.30 and (0.60*gstar<=mm["growth"]<=1.30*gstar)
    p3=True
    if len(nb) and np.isfinite(wt) and np.isfinite(wo) and wt>3*max(abs(wo),1e-12) and wt>0: p3=False
    rec.update(pixel_status="MEASURED",best_exp=exp,best_det=det,growth=mm["growth"],growth_star=gstar,centroid_off_arcsec=mm["centroid_off_arcsec"],n_neighbour=int(len(nb)),wedge_toward=wt,wedge_opp=wo,pixel_pass=bool(p1 and p3 and len(nb)==0))
    rows.append(rec); lines.append(str(rec))
R=pd.DataFrame(rows,columns=["source_id","ra","dec","z","orph_mag","orph_nvisits","pixel_pass","pixel_status","best_exp","best_det","growth","growth_star","centroid_off_arcsec","n_neighbour","wedge_toward","wedge_opp"])
R.to_csv(OUT+"/pixel_verdicts.csv",index=False)
lines.append(f"pixel PASS {int((R.pixel_pass==True).sum()) if len(R) else 0}/{len(R)}")
lines.append("Latent: targets rest on multi-exposure R-orphan clusters (n_det>=3); single-visit targets (orph_nvisits==1) flagged above with latent NOT CHECKED.")
open(OUT+"/pixel_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines[-5:])); print("PIXEL_DONE")
