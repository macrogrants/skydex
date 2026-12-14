import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib
sys.path.insert(0,"code")
import s3util
OUT=pathlib.Path("work/muse_gaiadr41007xp")
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
strong=U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)&(U.xp_ok)&(U.gaia_ruwe<=1.4)].copy()
strong["pixel_group"]="strongHR_WDdiag"; strong=strong.sort_values("plxsn",ascending=False)
sub=U[U.claimed_unusual&(~U.overlap_any_prior)&(U.xp_class=="subdwarf-like")&(U.gaia_ruwe<=1.4)].copy()
sub["pixel_group"]="subdwarf_top_plxsn"; sub=sub.sort_values("plxsn",ascending=False)
P=pd.concat([strong,sub]).drop_duplicates("gaia_source_id").head(30).copy()
P.to_csv(OUT/"pixel_set.csv",index=False)
print("pixel set",len(P),P.pixel_group.value_counts().to_dict() if len(P) else {},flush=True)
PX=0.11
def measure(arr,x,y):
    xi,yi=int(round(x)),int(round(y)); R=45
    if yi-R<0 or xi-R<0 or yi+R>=arr.shape[0] or xi+R>=arr.shape[1]: return dict(growth=np.nan,centroid_off_arcsec=np.inf,sky=np.nan,f04=np.nan)
    ssub=arr[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8")
    yy,xx=np.mgrid[0:ssub.shape[0],0:ssub.shape[1]]; r=np.hypot(xx-R,yy-R)*PX
    sk=np.nanmedian(ssub[(r>1.4)&(r<2.2)]); s=ssub-sk
    def ap(rr): return float(np.nansum(s[r<=rr]))
    f02,f04=ap(0.2),ap(0.4)
    m=(r<=0.3)&(s>0)
    off=float(np.hypot(float(np.nansum(xx[m]*s[m])/np.nansum(s[m]))-R,float(np.nansum(yy[m]*s[m])/np.nansum(s[m]))-R)*PX) if m.sum()>3 and np.nansum(s[m])>0 else np.inf
    return dict(growth=(f04/f02 if f02 else np.nan),centroid_off_arcsec=off,sky=sk,f04=f04)
def wedge_toward(arr,x,y,xb,yb):
    xi,yi=int(round(x)),int(round(y)); R=20
    if yi-R<0 or xi-R<0 or yi+R>=arr.shape[0] or xi+R>=arr.shape[1]: return np.nan,np.nan
    ssub=arr[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8")
    yy,xx=np.mgrid[0:ssub.shape[0],0:ssub.shape[1]]; dx,dy=xx-R,yy-R; r=np.hypot(dx,dy); ang=np.arctan2(dy,dx); ta=np.arctan2(yb-y,xb-x)
    def wedge(a0):
        d=np.abs((ang-a0+np.pi)%(2*np.pi)-np.pi); m=(r>=3)&(r<=15)&(d<0.35); return float(np.nanmean(ssub[m])) if m.any() else np.nan
    return wedge(ta),wedge(ta+np.pi)
try:
    DET=pd.read_parquet("work/muse_1007orphan/det_1007.parquet")
    print("det cache",len(DET),flush=True)
except Exception as e:
    DET=None; print("det cache unavailable",e,flush=True)
rows=[]
_prev=OUT/"pixel_verdicts.csv"
if _prev.exists():
    try: rows=pd.read_csv(_prev,dtype={"gaia_source_id":str}).to_dict("records"); print(f"resume {len(rows)}",flush=True)
    except Exception: rows=[]
_done={str(r.get("gaia_source_id")) for r in rows}
for _,cand in P.iterrows():
    if str(cand.gaia_source_id) in _done: continue
    rec=dict(ra=float(cand.ra),dec=float(cand.dec),gaia_source_id=str(cand.gaia_source_id),xp_class=cand.xp_class,pixel_group=cand.pixel_group,MG_plx=float(cand.MG_plx),plxsn=float(cand.plxsn),gaia_phot_g_mean_mag=float(cand.gaia_phot_g_mean_mag),gaia_bp_rp=float(cand.gaia_bp_rp),nn_arcsec=float(cand.nn_arcsec),ref_F146=float(cand.mag),pixel_pass=False,pixel_status="PIXEL_NOT_CHECKED")
    exp=str(cand.best_exp); det=int(cand.best_det); x=float(cand.best_x); y=float(cand.best_y)
    stem=f"{exp}_wfi{det:02d}_f146"
    dest=OUT/f"tmp_{stem}_cal.asdf"
    try:
        s3util.get(f"roman/public/1007/L2/{stem}_cal.asdf",str(dest))
        import asdf
        with asdf.open(dest) as af: arr=np.asarray(af["roman"]["data"]).astype("f8")
    except Exception as e:
        print(cand.gaia_source_id,"L2 fetch fail",stem,e,flush=True); rows.append(rec); pd.DataFrame(rows).to_csv(OUT/"pixel_verdicts.csv",index=False); continue
    finally:
        try: dest.unlink()
        except Exception: pass
    mm=measure(arr,x,y)
    gstar=np.nan; starinfo=None; nb=[]
    if DET is not None:
        dd=DET[(DET.exp==exp)&(DET.det==det)]
        if len(dd):
            dpx=np.hypot(dd.x.values-x,dd.y.values-y); mags=dd.mag.values.astype(float)
            order=np.argsort(mags)
            for k in order:
                if 200<dpx[k]<2000:
                    gstar=measure(arr,float(dd.x.values[k]),float(dd.y.values[k]))["growth"]; starinfo=(float(dd.x.values[k]),float(dd.y.values[k]),float(mags[k])); break
            nb=np.where((dpx<=11)&(dpx>4.5)&(mags<float(cand.mag)+2.0))[0]
            rec["n_neighbour_candidates"]=int(len(nb))
            if len(nb):
                k=nb[np.argmin(mags[nb])]; rec["neighbour_mag"]=float(mags[k]); rec["neighbour_dx_px"]=float(dd.x.values[k]-x); rec["neighbour_dy_px"]=float(dd.y.values[k]-y)
                wt,wo=wedge_toward(arr,x,y,float(dd.x.values[k]),float(dd.y.values[k])); rec["wedge_toward"]=wt; rec["wedge_opp"]=wo
    rec.update(pixel_status="MEASURED",best_exp=exp,best_det=det,growth=mm["growth"],growth_star=gstar,centroid_off_arcsec=mm["centroid_off_arcsec"],star_x=(starinfo[0] if starinfo else np.nan),star_y=(starinfo[1] if starinfo else np.nan))
    p1=np.isfinite(gstar) and np.isfinite(mm["growth"]) and mm["centroid_off_arcsec"]<=0.30 and (0.60*gstar<=mm["growth"]<=1.30*gstar)
    p3=True
    if len(nb) and np.isfinite(rec.get("wedge_toward",np.nan)):
        wt=rec["wedge_toward"]; wo=rec.get("wedge_opp",np.nan)
        if np.isfinite(wt) and np.isfinite(wo) and wt>3*max(abs(wo),1e-12) and wt>0: p3=False
    rec["nospike"]=bool(p3); rec["noneighb_faint"]=bool(len(nb)==0)
    rec["pixel_pass"]=bool(p1 and p3 and len(nb)==0)
    rows.append(rec); pd.DataFrame(rows).to_csv(OUT/"pixel_verdicts.csv",index=False)
    print(rec["gaia_source_id"],rec["pixel_pass"],f"g={mm['growth']:.2f}/{gstar:.2f} off={mm['centroid_off_arcsec']:.2f} nb={len(nb)}",flush=True)
R=pd.DataFrame(rows); R.to_csv(OUT/"pixel_verdicts.csv",index=False)
print(R.groupby(["pixel_group","pixel_pass"]).size().to_string() if len(R) else "none",flush=True)
print("DONE08")
