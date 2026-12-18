import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel vet of pre-pixel unknowns (cap 30, frozen RULES). Adapted from muse_gaiadr41007xp 08_pixel.py.
import numpy as np, pandas as pd, pathlib
sys.path.insert(0,"code")
import s3util
OUT=pathlib.Path("work/muse_gaiadr41007qso")
def load(fn):
    p=OUT/fn
    if not p.exists() or p.stat().st_size<=1: return pd.DataFrame()
    try: return pd.read_csv(p,dtype={"source_id":str})
    except Exception: return pd.DataFrame()
U=load("unknowns_prepixel.csv")
print("prepixel unknowns n=%d"%len(U),flush=True)
# rank frozen: probQ desc, sep asc, G asc, sid asc (03 pool order already; re-sort to be explicit)
if len(U):
    U=U.sort_values(["classprob_dsc_combmod_quasar","roman_sep","phot_g_mean_mag","source_id"],ascending=[False,True,True,True]).reset_index(drop=True)
P=U.head(30).copy()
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
if _prev.exists() and len(P):
    try: rows=pd.read_csv(_prev,dtype={"source_id":str}).to_dict("records"); print("resume %d"%len(rows),flush=True)
    except Exception: rows=[]
_done={str(r.get("source_id")) for r in rows}
for _,cand in P.iterrows():
    if str(cand.source_id) in _done: continue
    rec=dict(source_id=str(cand.source_id),ra=float(cand.roman_ra),dec=float(cand.roman_dec),roman_rid=(float(cand.roman_rid) if "roman_rid" in cand else np.nan),
             probQ=float(cand.classprob_dsc_combmod_quasar),roman_sep=float(cand.roman_sep),ref_F146=float(cand.m_f146),
             pixel_pass=False,pixel_status="PIXEL_NOT_CHECKED")
    exp=str(cand.roman_best_exp); det=int(float(cand.roman_best_det)); x=float(cand.roman_best_x); y=float(cand.roman_best_y)
    stem="%s_wfi%02d_f146"%(exp,det)
    dest=OUT/("tmp_%s_cal.asdf"%stem)
    try:
        s3util.get("roman/public/1007/L2/%s_cal.asdf"%stem,str(dest))
        import asdf
        with asdf.open(dest) as af: arr=np.asarray(af["roman"]["data"]).astype("f8")
    except Exception as e:
        print(cand.source_id,"L2 fetch fail",stem,e,flush=True)
        rec["pixel_status"]="PIXEL_NOT_CHECKED (L2 fetch failed: %r)"%e
        rows.append(rec); pd.DataFrame(rows).to_csv(OUT/"pixel_verdicts.csv",index=False); continue
    finally:
        try: dest.unlink()
        except Exception: pass
    mm=measure(arr,x,y)
    gstar=np.nan; starinfo=None; nb=np.array([],dtype=int)
    if DET is not None:
        dd=DET[(DET.exp==exp)&(DET.det==det)]
        if len(dd):
            dpx=np.hypot(dd.x.values-x,dd.y.values-y); mags=dd.mag.values.astype(float)
            order=np.argsort(mags)
            for k in order:
                if 200<dpx[k]<2000:
                    gstar=measure(arr,float(dd.x.values[k]),float(dd.y.values[k]))["growth"]; starinfo=(float(dd.x.values[k]),float(dd.y.values[k]),float(mags[k])); break
            nb=np.where((dpx<=11)&(dpx>4.5)&(mags<float(cand.m_f146)+2.0))[0]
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
    rec["nospike"]=bool(p3)
    rec["pixel_pass"]=bool(p1 and p3 and len(nb)==0)
    rows.append(rec); pd.DataFrame(rows).to_csv(OUT/"pixel_verdicts.csv",index=False)
    print(rec["source_id"],rec["pixel_pass"],"g=%.2f/%.2f off=%.2f nb=%d"%(mm["growth"],gstar,mm["centroid_off_arcsec"],len(nb)),flush=True)
R=pd.DataFrame(rows); R.to_csv(OUT/"pixel_verdicts.csv",index=False)
print("pixel verdicts n=%d pass=%d"%(len(R),int(R.pixel_pass.sum()) if len(R) and "pixel_pass" in R else 0),flush=True)
# final unknowns = prepixel unknowns with pixel_pass (cap30); beyond cap = PIXEL-NOT-CHECKED (cap)
if len(U):
    F=U.copy()
    pmap={}
    if len(R):
        for _,r in R.iterrows(): pmap[str(r.source_id)]=(bool(r.pixel_pass),str(r.pixel_status))
    def fin(r,i):
        if i>=30: return False
        v=pmap.get(str(r.source_id)); return bool(v and v[0])
    F["_final"]=[fin(r,i) for i,(_,r) in enumerate(U.iterrows())]
    F["pixel_status"]=[(pmap.get(str(r.source_id),("","PIXEL-NOT-CHECKED (cap 30)"))[1]) for _,r in U.iterrows()]
    F["pixel_pass"]=[bool(pmap.get(str(r.source_id),(False,""))[0]) for _,r in U.iterrows()]
    fin_df=F[F._final].drop(columns=["_final"]).copy()
else:
    fin_df=pd.DataFrame()
fin_df.to_csv(OUT/"unknowns_final.csv",index=False)
print("FINAL unknowns n=%d (prepixel=%d cap30=%d)"%(len(fin_df),len(U),min(30,len(U))),flush=True)
open(OUT/"06_pixel.log.txt","w").write("prepixel unknowns=%d pixel_set=%d verdicts=%d pass=%d final=%d\n"%(len(U),len(P),len(R),int(R.pixel_pass.sum()) if len(R) and "pixel_pass" in R else 0,len(fin_df)))
print("DONE06")
