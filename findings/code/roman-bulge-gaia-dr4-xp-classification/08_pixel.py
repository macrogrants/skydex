import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, numpy as np, pandas as pd, pathlib
sys.path.insert(0,"code")
import s3util
OUT=pathlib.Path("work/muse_bulgegaia4xp")
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
strong=U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)&(U.xp_ok)&(U.gaia_ruwe<=1.4)].copy()
strong["pixel_group"]="strongHR_WDdiag"; strong=strong.sort_values("plxsn",ascending=False)
sub=U[U.claimed_unusual&(~U.overlap_any_prior)&(U.xp_class=="subdwarf-like")&(U.gaia_ruwe<=1.4)].copy()
sub["pixel_group"]="subdwarf_top_plxsn"; sub=sub.sort_values("plxsn",ascending=False)
P=pd.concat([strong,sub]).drop_duplicates("gaia_source_id").head(30).copy()
P.to_csv(OUT/"pixel_set.csv",index=False)
print("pixel set",len(P),P.pixel_group.value_counts().to_dict(),flush=True)
PX=0.11
def measure(arr,x,y):
    xi,yi=int(round(x)),int(round(y)); R=45
    if yi-R<0 or xi-R<0 or yi+R>=arr.shape[0] or xi+R>=arr.shape[1]: return dict(growth=np.nan,centroid_off_arcsec=np.inf,sky=np.nan,f04=np.nan)
    sub=arr[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8")
    yy,xx=np.mgrid[0:sub.shape[0],0:sub.shape[1]]; r=np.hypot(xx-R,yy-R)*PX
    sk=np.nanmedian(sub[(r>1.4)&(r<2.2)]); s=sub-sk
    def ap(rr): return float(np.nansum(s[r<=rr]))
    f02,f04=ap(0.2),ap(0.4)
    m=(r<=0.3)&(s>0)
    off=float(np.hypot(float(np.nansum(xx[m]*s[m])/np.nansum(s[m]))-R,float(np.nansum(yy[m]*s[m])/np.nansum(s[m]))-R)*PX) if m.sum()>3 and np.nansum(s[m])>0 else np.inf
    return dict(growth=(f04/f02 if f02 else np.nan),centroid_off_arcsec=off,sky=sk,f04=f04)
def wedge_toward(arr,x,y,xb,yb):
    xi,yi=int(round(x)),int(round(y)); R=20
    if yi-R<0 or xi-R<0 or yi+R>=arr.shape[0] or xi+R>=arr.shape[1]: return np.nan,np.nan
    sub=arr[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8")
    yy,xx=np.mgrid[0:sub.shape[0],0:sub.shape[1]]; dx,dy=xx-R,yy-R; r=np.hypot(dx,dy); ang=np.arctan2(dy,dx); ta=np.arctan2(yb-y,xb-x)
    def wedge(a0):
        d=np.abs((ang-a0+np.pi)%(2*np.pi)-np.pi); m=(r>=3)&(r<=15)&(d<0.35); return float(np.nanmean(sub[m])) if m.any() else np.nan
    return wedge(ta),wedge(ta+np.pi)
catfiles=sorted(glob.glob("work/bulge/cat/f213/*.npz"))
print("f213 cat files",len(catfiles),flush=True)
rows=[]
_prev=OUT/"pixel_verdicts.csv"
if _prev.exists():
    try:
        _d=pd.read_csv(_prev,dtype={"gaia_source_id":str}); rows=_d.to_dict("records")
        print(f"resume: {len(rows)} prior verdicts loaded",flush=True)
    except Exception: rows=[]
_done={str(r.get("gaia_source_id")) for r in rows}
for _,cand in P.iterrows():
    if str(cand.gaia_source_id) in _done: continue
    rec=dict(ra=cand.ra,dec=cand.dec,gaia_source_id=cand.gaia_source_id,xp_class=cand.xp_class,pixel_group=cand.pixel_group,MG_plx=cand.MG_plx,plxsn=cand.plxsn,gaia_phot_g_mean_mag=cand.gaia_phot_g_mean_mag,gaia_bp_rp=cand.gaia_bp_rp,nn_d=cand.nn_d,ref_F213=cand.ref_F213,pixel_pass=False,pixel_status="PIXEL_NOT_CHECKED")
    found=None
    for cf in catfiles:
        try: z=np.load(cf)
        except Exception: continue
        ra=z["ra_psf"].astype(float); dec=z["dec_psf"].astype(float)
        if not (np.isfinite(ra).any()): continue
        sep=np.hypot((ra-cand.ra)*np.cos(np.radians(cand.dec)),dec-cand.dec)*3600
        j=int(np.nanargmin(sep))
        if sep[j]<0.30 and 100<z["x_psf"][j]<4000 and 100<z["y_psf"][j]<4000:
            found=(cf,z,float(z["x_psf"][j]),float(z["y_psf"][j]),float(sep[j]),j); break
    if found is None:
        print(cand.ra,"no cat exposure <0.3as",flush=True); rows.append(rec); pd.DataFrame(rows).to_csv(OUT/"pixel_verdicts.csv",index=False); continue
    cf,z,x,y,sep,j=found
    stem=pathlib.Path(cf).stem  # exp_det_f213
    dest=pathlib.Path(f"work/muse_bulgegaia4xp/tmp_img/bulgegaia4xp_{stem}_cal.asdf"); dest.parent.mkdir(parents=True,exist_ok=True)
    try:
        s3util.get(f"roman/public/1054/L2/{stem}_cal.asdf",str(dest))
        import asdf
        with asdf.open(dest) as af: arr=np.asarray(af["roman"]["data"]).astype("f8")
    except Exception as e:
        print("L2 fetch fail",stem,e,flush=True); rows.append(rec); pd.DataFrame(rows).to_csv(OUT/"pixel_verdicts.csv",index=False); continue
    finally:
        try: dest.unlink()
        except Exception: pass
    mm=measure(arr,x,y)
    # stellar growth: brightest other cat row 200-2000px away in same exposure
    fl=z["aper04_flux"].astype(float); xs=z["x_psf"].astype(float); ys=z["y_psf"].astype(float)
    dpx=np.hypot(xs-x,ys-y); order=np.argsort(-np.where(np.isfinite(fl),fl,-np.inf))
    gstar=np.nan; starinfo=None
    for k in order[:50]:
        if 200<dpx[k]<2000 and k!=j:
            ms=measure(arr,xs[k],ys[k]); gstar=ms["growth"]; starinfo=(float(xs[k]),float(ys[k]),float(fl[k])); break
    rec.update(pixel_status="MEASURED",cat_file=pathlib.Path(cf).name,cat_sep_arcsec=sep,growth=mm["growth"],growth_star=gstar,centroid_off_arcsec=mm["centroid_off_arcsec"],star_x=(starinfo[0] if starinfo else np.nan),star_y=(starinfo[1] if starinfo else np.nan))
    p1=np.isfinite(gstar) and np.isfinite(mm["growth"]) and mm["centroid_off_arcsec"]<=0.30 and (0.60*gstar<=mm["growth"]<=1.30*gstar)
    # neighbour/spike: cat rows within 1.2as (11px) beyond 4.5px, brighter than cand/6.3
    nb=np.where((dpx<=11)&(dpx>4.5)&(fl>abs(fl[j])/6.3))[0]
    p3=True
    if len(nb):
        k=nb[np.argmax(fl[nb])]; wt,wo=wedge_toward(arr,x,y,xs[k],ys[k])
        if np.isfinite(wt) and np.isfinite(wo) and wt>3*max(abs(wo),1e-12) and wt>0: p3=False
    rec["nospike"]=bool(p3); rec["noneighb_faint"]=bool(len(nb)==0)
    rec["pixel_pass"]=bool(p1 and p3 and len(nb)==0)
    rows.append(rec); pd.DataFrame(rows).to_csv(OUT/"pixel_verdicts.csv",index=False); print(rec["gaia_source_id"],rec["pixel_pass"],f"g={mm['growth']:.2f}/{gstar:.2f} off={mm['centroid_off_arcsec']:.2f}",flush=True)
R=pd.DataFrame(rows); R.to_csv(OUT/"pixel_verdicts.csv",index=False)
print(R.groupby(["pixel_group","pixel_pass"]).size().to_string() if len(R) else "none",flush=True)
print("DONE08")
