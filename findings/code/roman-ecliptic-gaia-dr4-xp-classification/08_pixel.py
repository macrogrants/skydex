import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0,"code/muse_gaiadr4eclipticxp")
from pixlib import fetch_cutout
OUT=pathlib.Path("work/muse_gaiadr4eclipticxp"); PXDIR=OUT/"pixels"; PXDIR.mkdir(exist_ok=True)
SRC="work/muse_gaiadr4ecliptic"
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
strong=U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)&(U.xp_ok)&(U.gaia_ruwe<=1.4)].copy()
strong["pixel_group"]="strongHR_WDdiag"; strong=strong.sort_values("plxsn",ascending=False)
sub=U[U.claimed_unusual&(~U.overlap_any_prior)&(U.xp_class=="subdwarf-like")&(U.gaia_ruwe<=1.4)].copy()
sub["pixel_group"]="subdwarf_top_plxsn"; sub=sub.sort_values("plxsn",ascending=False)
P=pd.concat([strong,sub]).drop_duplicates("gaia_source_id").head(30).copy()
P.to_csv(OUT/"pixel_set.csv",index=False)
print("pixel set",len(P),P.pixel_group.value_counts().to_dict() if len(P) else {},flush=True)
PX=0.11; HALF=45
def measure(arr):
    # arr is (2*HALF+1)^2 cutout centred on source
    yy,xx=np.mgrid[0:arr.shape[0],0:arr.shape[1]]; dx,dy=xx-HALF,yy-HALF; r=np.hypot(dx,dy)*PX
    sk=np.nanmedian(arr[(r>1.4)&(r<2.2)]); s=arr.astype("f8")-sk
    def ap(rr): return float(np.nansum(s[r<=rr]))
    f02,f04=ap(0.2),ap(0.4)
    m=(r<=0.3)&(s>0)
    off=float(np.hypot(float(np.nansum(xx[m]*s[m])/np.nansum(s[m]))-HALF,float(np.nansum(yy[m]*s[m])/np.nansum(s[m]))-HALF)*PX) if m.sum()>3 and np.nansum(s[m])>0 else np.inf
    return dict(growth=(f04/f02 if f02 else np.nan),centroid_off_arcsec=off,sky=float(sk),f04=f04)
def wedge_toward(arr,xb,yb):
    yy,xx=np.mgrid[0:arr.shape[0],0:arr.shape[1]]; dx,dy=xx-HALF,yy-HALF; r=np.hypot(dx,dy); ang=np.arctan2(dy,dx); ta=np.arctan2(yb-HALF,xb-HALF)
    def wedge(a0):
        d=np.abs((ang-a0+np.pi)%(2*np.pi)-np.pi); m=(r>=3)&(r<=15)&(d<0.35); return float(np.nanmean(arr[m])) if m.any() else np.nan
    return wedge(ta),wedge(ta+np.pi)
# ---- det lookups (adapted from muse_gaiadr4ecliptic 07b_pixels.py)
cache={}
def get_det(field):
    if field in cache: return cache[field]
    if field.startswith("s1020"):
        det=pd.read_parquet(f"work/ucd/{field}/det.parquet"); exps=pd.read_csv(f"work/ucd/{field}/exposures.csv"); cache[field]=(det,exps,"lab")
    elif field=="1083_303":
        det=pd.read_parquet(f"{SRC}/det303.parquet"); exps=pd.read_csv(f"{SRC}/exposures303_chosen.csv"); cache[field]=(det,exps,"rid")
    elif field=="1083_orion":
        det=pd.read_parquet("work/irvar/master/orion_det.parquet")
        z=np.load("work/irvar/master/orion_wcsfit.npz",allow_pickle=True)
        exps=pd.DataFrame(dict(fi=np.arange(len(z["fname"])),fname=z["fname"].astype(str),filt=z["filt"].astype(str),mjd=z["mjd"]))
        cache[field]=(det,exps,"cid")
    else: cache[field]=(pd.DataFrame(),pd.DataFrame(),None)
    return cache[field]
def best_det_row(field,rid):
    det,exps,labcol=get_det(field)
    if len(det)==0 or labcol is None: return None
    g=det[det[labcol]==rid]
    if len(g)==0: return None
    if "sn" in g: g=g.assign(_sn=g.sn.values)
    else: g=g.assign(_sn=(g.psf_flux.values/np.where(g.psf_flux_err.values>0,g.psf_flux_err.values,np.nan)))
    r=g.sort_values("_sn",ascending=False).iloc[0]
    return r,det,exps,labcol
def l2_key(field,r,exps):
    if field.startswith("s1020"):
        er=exps[exps.ie==int(r.ie)]
        if len(er)==0: return None,None,None
        er=er.iloc[0]; exp=str(er.exp); filt=str(er.filt).lower()
        return f"roman/public/1020/L2/{exp}_wfi{int(r.det):02d}_{filt}_cal.asdf",float(r.x_psf),float(r.y_psf)
    if field=="1083_303":
        return f"roman/public/1083/L2/{r.exp}_wfi{int(r.det):02d}_{str(r.filt).lower()}_cal.asdf",float(r.x_psf),float(r.y_psf)
    if field=="1083_orion":
        er=exps[exps.fi==int(r.fi)]
        if len(er)==0: return None,None,None
        return f"roman/public/1083/L2/{str(er.iloc[0].fname)}_cal.asdf",float(r.x_psf),float(r.y_psf)
    return None,None,None
def same_exp_rows(field,r,det,exps):
    if field.startswith("s1020"): return det[(det.ie==int(r.ie))&(det.det==int(r.det))]
    if field=="1083_303": return det[(det.exp==r.exp)&(det.det==int(r.det))]
    if field=="1083_orion": return det[det.fi==int(r.fi)]
    return det.iloc[0:0]
def latent_screen(field,rid,r,det,exps):
    try:
        cand_flux=float(r.psf_flux); xc=float(r.x_psf); yc=float(r.y_psf); est=0.0; detail=""
        if field.startswith("s1020"):
            exps_s=exps.sort_values("mjd").reset_index(drop=True); order=list(exps_s.ie.values); pos=order.index(int(r.ie)); detnum=int(r.det)
            for back,fac in [(1,1.0),(2,0.19)]:
                if pos-back<0: continue
                sub=det[(det.ie==order[pos-back])&(det.det==detnum)]
                if len(sub)==0: continue
                dd=np.hypot(sub.x_psf.values-xc,sub.y_psf.values-yc); j=np.argmin(dd)
                if dd[j]<=6.0: est+=fac*1.2e-4*float(sub.psf_flux.values[j]); detail+=f"back{back}:dist{dd[j]:.1f}px flux{float(sub.psf_flux.values[j]):.3g} "
        elif field=="1083_303":
            exps_s=exps.sort_values("mjd") if "mjd" in exps else exps; order=list(exps_s.exp.values); pos=order.index(str(r.exp)); detnum=int(r.det)
            for back,fac in [(1,1.0),(2,0.19)]:
                if pos-back<0: continue
                sub=det[(det.exp==order[pos-back])&(det.det==detnum)]
                if len(sub)==0: continue
                dd=np.hypot(sub.x_psf.values-xc,sub.y_psf.values-yc); j=np.argmin(dd)
                if dd[j]<=6.0: est+=fac*1.2e-4*float(sub.psf_flux.values[j]); detail+=f"back{back}:dist{dd[j]:.1f}px flux{float(sub.psf_flux.values[j]):.3g} "
        elif field=="1083_orion":
            er=exps[exps.fi==int(r.fi)]
            if len(er)==0: return "not checked: fi not in wcsfit"
            fname=str(er.iloc[0].fname); mjd0=float(er.iloc[0].mjd); detname=fname.split("_wfi")[1][:2]
            ex2=exps.copy(); ex2["detname"]=ex2.fname.str.split("_wfi")[1].str[:2]
            cand=ex2[(ex2.detname==detname)&(ex2.mjd<mjd0)].sort_values("mjd")
            for back,(_,erow) in enumerate(cand.tail(2).iterrows(),start=1):
                fac=1.0 if back==1 else 0.19; sub=det[det.fi==int(erow.fi)]
                if len(sub)==0: continue
                dd=np.hypot(sub.x_psf.values-xc,sub.y_psf.values-yc); j=np.argmin(dd)
                if dd[j]<=6.0: est+=fac*1.2e-4*float(sub.psf_flux.values[j]); detail+=f"back{back}mjd{mjd0-float(erow.mjd):.2f}d dist{dd[j]:.1f}px flux{float(sub.psf_flux.values[j]):.3g} "
        else: return "not checked: field not handled"
        if cand_flux>0 and est>=0.20*cand_flux: return f"LATENT-SUSPECT est{est:.3g} vs flux{cand_flux:.3g} ({detail})"
        return f"pass est{est:.3g} vs flux{cand_flux:.3g} ({detail})"
    except Exception as e:
        return f"not checked: {e!r}"
rows=[]; _prev=OUT/"pixel_verdicts.csv"
if _prev.exists():
    try: rows=pd.read_csv(_prev,dtype={"gaia_source_id":str}).to_dict("records"); print(f"resume: {len(rows)} prior verdicts",flush=True)
    except Exception: rows=[]
_done={str(r.get("gaia_source_id")) for r in rows}
for _,cand in P.iterrows():
    if str(cand.gaia_source_id) in _done: continue
    rec=dict(field=cand.field,prog=cand.prog,rid=int(cand.rid),ra=float(cand.ra),dec=float(cand.dec),gaia_source_id=str(cand.gaia_source_id),
             xp_class=cand.xp_class,pixel_group=cand.pixel_group,MG_plx=float(cand.MG_plx),plxsn=float(cand.plxsn),
             gaia_phot_g_mean_mag=float(cand.gaia_phot_g_mean_mag),gaia_bp_rp=float(cand.gaia_bp_rp),m_f158=float(cand.m_f158),nn_d=float(cand.nn_d),
             pixel_pass=False,pixel_status="PIXEL_NOT_CHECKED",latent="not checked")
    got=None
    try: got=best_det_row(str(cand.field),int(cand.rid))
    except Exception as e: rec["latent"]=f"not checked: det load {e!r}"
    if got is None:
        print(cand.gaia_source_id,"no det row",flush=True); rows.append(rec); pd.DataFrame(rows).to_csv(_prev,index=False); continue
    r,det,exps,labcol=got
    key,xc,yc=l2_key(str(cand.field),r,exps)
    rec["latent"]=latent_screen(str(cand.field),int(cand.rid),r,det,exps)
    if key is None:
        print(cand.gaia_source_id,"no L2 key",flush=True); rows.append(rec); pd.DataFrame(rows).to_csv(_prev,index=False); continue
    rec["l2_key"]=key
    try:
        cut=fetch_cutout(key,xc,yc,half=HALF); arr=cut["data"].astype("f8")
        if np.isfinite(arr).sum()<1000: raise IOError("stamp mostly non-finite")
    except Exception as e:
        rec["pixel_status"]=f"PIXEL_NOT_CHECKED fetch failed {e!r}"; rows.append(rec); pd.DataFrame(rows).to_csv(_prev,index=False); print(cand.gaia_source_id,"fetch fail",e,flush=True); continue
    mm=measure(arr)
    # control star: brightest other det row of same exposure/detector 200-2000 px away
    same=same_exp_rows(str(cand.field),r,det,exps)
    fl=same.psf_flux.values.astype(float); xs=same.x_psf.values.astype(float); ys=same.y_psf.values.astype(float)
    dpx=np.hypot(xs-xc,ys-yc); order=np.argsort(-np.where(np.isfinite(fl),fl,-np.inf))
    gstar=np.nan; starinfo=None
    for k in order[:80]:
        if 200<dpx[k]<2000:
            try:
                cut2=fetch_cutout(key,float(xs[k]),float(ys[k]),half=HALF); m2=measure(cut2["data"].astype("f8"))
                gstar=m2["growth"]; starinfo=(float(xs[k]),float(ys[k]),float(fl[k])); break
            except Exception: continue
    nb=np.where((dpx<=11)&(dpx>4.5)&(fl>abs(float(r.psf_flux))/6.3))[0]
    p3=True; wt=np.nan; wo=np.nan
    if len(nb):
        k=nb[np.argmax(fl[nb])]; wt,wo=wedge_toward(arr,HALF+float(xs[k]-xc),HALF+float(ys[k]-yc))
        if np.isfinite(wt) and np.isfinite(wo) and wt>3*max(abs(wo),1e-12) and wt>0: p3=False
    p1=np.isfinite(gstar) and np.isfinite(mm["growth"]) and mm["centroid_off_arcsec"]<=0.30 and (0.60*gstar<=mm["growth"]<=1.30*gstar)
    rec.update(pixel_status="MEASURED",growth=float(mm["growth"]),growth_star=float(gstar) if np.isfinite(gstar) else np.nan,
               centroid_off_arcsec=float(mm["centroid_off_arcsec"]),nospike=bool(p3),n_bright_neighbours=int(len(nb)),
               star_x=(starinfo[0] if starinfo else np.nan),star_y=(starinfo[1] if starinfo else np.nan))
    rec["pixel_pass"]=bool(p1 and p3 and len(nb)==0)
    # stamp png (work only, not staged)
    try:
        fig,ax=plt.subplots(figsize=(2.6,2.6)); lo,hi=np.nanpercentile(arr,[2,99.5])
        ax.imshow(arr,origin="lower",cmap="viridis",vmin=lo,vmax=hi if hi>lo else np.nanmax(arr))
        ax.plot([HALF],[HALF],"r+",ms=8); ax.set_title(f"{cand.field} rid{int(cand.rid)} off {mm['centroid_off_arcsec']:.2f}as",fontsize=7); ax.set_xticks([]); ax.set_yticks([])
        fn=PXDIR/f"stamp_{cand.field}_rid{int(cand.rid)}.png"; fig.savefig(fn,dpi=110,bbox_inches="tight"); plt.close(fig); rec["stamp"]=fn.name
    except Exception: pass
    rows.append(rec); pd.DataFrame(rows).to_csv(_prev,index=False)
    print(cand.gaia_source_id,rec["pixel_pass"],f"g={mm['growth']:.2f}/{gstar:.2f} off={mm['centroid_off_arcsec']:.2f} nb={len(nb)} latent={rec['latent'][:40]}",flush=True)
R=pd.DataFrame(rows); R.to_csv(_prev,index=False)
print(R.groupby(["pixel_group","pixel_pass"]).size().to_string() if len(R) else "none",flush=True)
print("DONE08")
