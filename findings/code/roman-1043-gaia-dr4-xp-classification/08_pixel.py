import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, requests, warnings
warnings.simplefilter("ignore")
sys.path.insert(0,"code/muse_gaiadr41043xp")
from gate import gate
gate("08_pixel")
OUT=pathlib.Path("work/muse_gaiadr41043xp")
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
# deepvar clusters (read-only): sid -> detections
print("loading clusters...",flush=True)
CL=pd.read_parquet("work/muse_1043deepvar/clusters.parquet",columns=["sid","exp","filt","det","x_psf","y_psf","psf_flux","snr"])
print("clusters rows",len(CL),flush=True)
B="https://stpubdata.s3.amazonaws.com/"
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
    rec=dict(ra=cand.ra,dec=cand.dec,gaia_source_id=cand.gaia_source_id,sid=int(cand.sid) if "sid" in cand else np.nan,
             xp_class=cand.xp_class,pixel_group=cand.pixel_group,MG_plx=cand.MG_plx,plxsn=cand.plxsn,
             gaia_phot_g_mean_mag=cand.gaia_phot_g_mean_mag,gaia_bp_rp=cand.gaia_bp_rp,nn_med=cand.nn_med,
             mag_f158=cand.mag_f158,pixel_pass=False,pixel_status="PIXEL_NOT_CHECKED")
    gate("L2 fetch")
    subc=CL[(CL.sid==cand.sid)&(CL.filt=="f158")&(CL.x_psf>100)&(CL.x_psf<4000)&(CL.y_psf>100)&(CL.y_psf<4000)].sort_values("snr",ascending=False)
    if len(subc)==0:
        print(cand.gaia_source_id,"no F158 clustered detection",flush=True); rows.append(rec); pd.DataFrame(rows).to_csv(OUT/"pixel_verdicts.csv",index=False); continue
    d0=subc.iloc[0]; exp=str(d0.exp); det=int(d0.det); x=float(d0.x_psf); y=float(d0.y_psf)
    key=f"roman/public/1043/L2/{exp}_wfi{det:02d}_f158_cal.asdf"
    dest=OUT/"tmp_img_cal.asdf"; dest.parent.mkdir(parents=True,exist_ok=True)
    try:
        with requests.get(B+key,headers={"User-Agent":"sky-gaiadr41043xp/1.0"},timeout=600,stream=True) as resp:
            resp.raise_for_status()
            with open(dest,"wb") as f:
                for ch in resp.iter_content(1<<20): f.write(ch)
        import asdf
        with asdf.open(dest) as af:
            node=af.tree.get("roman",af.tree)
            arr=np.asarray(node["data"] if "data" in node else node["cal"]).astype("f8")
        if arr.ndim==3: arr=arr[0] if arr.shape[0]==1 else np.nanmax(arr,axis=0)
    except Exception as e:
        print("L2 fetch fail",key,repr(e)[:160],flush=True); rows.append(rec); pd.DataFrame(rows).to_csv(OUT/"pixel_verdicts.csv",index=False); continue
    finally:
        try: dest.unlink()
        except Exception: pass
    mm=measure(arr,x,y)
    same=CL[(CL.exp==exp)&(CL.det==det)].copy()
    same["dpx"]=np.hypot(same.x_psf-x,same.y_psf-y)
    gstar=np.nan; starinfo=None
    candstar=same[(same.dpx>200)&(same.dpx<2000)].sort_values("psf_flux",ascending=False)
    for k in candstar.head(50).itertuples():
        ms=measure(arr,float(k.x_psf),float(k.y_psf)); gstar=ms["growth"]; starinfo=(float(k.x_psf),float(k.y_psf),float(k.psf_flux)); break
    rec.update(pixel_status="MEASURED",exp=exp,det=det,l2_key=key,growth=mm["growth"],growth_star=gstar,
               centroid_off_arcsec=mm["centroid_off_arcsec"],
               star_x=(starinfo[0] if starinfo else np.nan),star_y=(starinfo[1] if starinfo else np.nan))
    p1=np.isfinite(gstar) and np.isfinite(mm["growth"]) and mm["centroid_off_arcsec"]<=0.30 and (0.60*gstar<=mm["growth"]<=1.30*gstar)
    nb=same[(same.dpx<=11)&(same.dpx>4.5)&(same.psf_flux>abs(float(d0.psf_flux))/6.3)]
    p3=True
    if len(nb):
        k=nb.sort_values("psf_flux",ascending=False).iloc[0]
        wt,wo=wedge_toward(arr,x,y,float(k.x_psf),float(k.y_psf))
        if np.isfinite(wt) and np.isfinite(wo) and wt>3*max(abs(wo),1e-12) and wt>0: p3=False
    rec["nospike"]=bool(p3); rec["noneighb_faint"]=bool(len(nb)==0)
    rec["pixel_pass"]=bool(p1 and p3 and len(nb)==0)
    rows.append(rec); pd.DataFrame(rows).to_csv(OUT/"pixel_verdicts.csv",index=False)
    print(rec["gaia_source_id"],rec["pixel_pass"],f"g={mm['growth']:.2f}/{gstar:.2f} off={mm['centroid_off_arcsec']:.2f}",flush=True)
R=pd.DataFrame(rows); R.to_csv(OUT/"pixel_verdicts.csv",index=False)
print(R.groupby(["pixel_group","pixel_pass"]).size().to_string() if len(R) else "none",flush=True)
print("DONE08")
