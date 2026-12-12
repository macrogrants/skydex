import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, json, math
from scipy.spatial import cKDTree
OUT="work/muse_kbocolors"
COLS=["x_psf","y_psf","ra_psf","dec_psf","det","psf_flux","psf_flux_err","aper04_flux","aper04_flux_err","aper08_flux","aper08_flux_err","aper01_flux","aper01_flux_err","aper02_flux","aper02_flux_err","sharpness","image_flags","psf_flags","is_extended","nn_distance"]
def catpath(exp,filt):
    prog=exp[1:6]
    if prog=="01020": return "work/movers/cat/1020/%s_%s.parquet"%(exp,filt)
    if prog=="01049": return "work/transients/cat/1049/%s_%s.parquet"%(exp,filt)
    return None
S=pd.read_csv(OUT+"/sample.csv")
out=[]; log=[]
files={}
for (exp,filt),g in S.groupby(["exp_id","filt"]):
    fn=catpath(str(exp),str(filt))
    if fn is None or not os.path.exists(fn):
        for _,row in g.iterrows(): out.append(dict(object=row.object,tier=row.tier,visit=row.visit,exp_id=exp,filt=filt,det=row.det,match_ok=0,err="missing_cat:%s"%fn))
        log.append("%s %s missing"%(exp,filt)); continue
    cat=pd.read_parquet(fn,columns=COLS)
    files[(exp,filt)]=cat
    for _,row in g.iterrows():
        det=int(row.det) if np.isfinite(row.det) else -1
        c=cat[cat.det==det] if det>=0 and "det" in cat else cat
        res=dict(object=row.object,tier=row.tier,visit=row.visit,exp_id=exp,filt=filt,det=det,mjd=row.mjd,
                 flux_pub=row.flux_pub,ferr_pub=row.ferr_pub,rate_arcsec_h=row.rate_arcsec_h,class_label=row.class_label,ncat_det=int(len(c)))
        if len(c)==0: res.update(match_ok=0,err="empty_det"); out.append(res); continue
        if np.isfinite(row.x) and np.isfinite(row.y):
            xy=c[["x_psf","y_psf"]].values.astype(float); ok=np.isfinite(xy[:,0])&np.isfinite(xy[:,1])
            idx=np.where(ok)[0]
            if len(idx)==0: res.update(match_ok=0,err="no_xy"); out.append(res); continue
            tree=cKDTree(xy[idx]); d,j=tree.query([row.x,row.y]); gi=idx[j]; sep_px=float(d)
            if sep_px>1.5: res.update(match_ok=0,sep_px=sep_px,err="sep_gt_1p5px"); out.append(res); continue
        else:
            ra=c.ra_psf.values.astype(float); dec=c.dec_psf.values.astype(float)
            sep=np.hypot((ra-row.ra)*math.cos(math.radians(row.dec)),dec-row.dec)*3600.0
            sep=np.where(np.isfinite(sep),sep,1e18); gi=int(np.argmin(sep)); sep_px=float(sep[gi])/0.11
            if sep[gi]>1.0: res.update(match_ok=0,sep_arcsec=float(sep[gi]),err="sep_gt_1arcsec"); out.append(res); continue
        m=c.iloc[gi]
        res.update(match_ok=1,sep_px=sep_px,match_idx=int(gi),x_psf=float(m.x_psf),y_psf=float(m.y_psf),ra_psf=float(m.ra_psf),dec_psf=float(m.dec_psf))
        for nm in ("psf_flux","psf_flux_err","aper04_flux","aper04_flux_err","aper08_flux","aper08_flux_err","aper01_flux","aper01_flux_err","aper02_flux","aper02_flux_err","sharpness","nn_distance"):
            res[nm]=float(m[nm]) if nm in m and np.isfinite(m[nm]) else np.nan
        res["image_flags"]=float(m.image_flags) if "image_flags" in m else np.nan
        out.append(res)
M=pd.DataFrame(out); M.to_csv(OUT+"/measurements.csv",index=False)
summ=dict(n_sample=int(len(S)),n_rows=int(len(M)),n_match=int((M.match_ok==1).sum()),n_unmatched=int((M.match_ok!=1).sum()),
 unmatched_by_tier=M[M.match_ok!=1].groupby("tier").size().to_dict() if (M.match_ok!=1).any() else {},
 n_files=int(len(files)),programs=sorted(set(M.exp_id.astype(str).str[1:6].tolist())) if len(M) else [])
# units sanity: CT1 vs MOV-1049-A matched positions 2026-12-08 first matched rows
def sepdeg(a,b):
    import math as mm
    return mm.degrees(mm.acos(max(-1,min(1,mm.sin(mm.radians(a[1]))*mm.sin(mm.radians(b[1]))+mm.cos(mm.radians(a[1]))*mm.cos(mm.radians(b[1]))*mm.cos(mm.radians(a[0]-b[0]))))))
try:
    c1=M[(M.object=="CT1")&(M.match_ok==1)].iloc[0]; a1=M[(M.object=="MOV-1049-A")&(M.match_ok==1)].iloc[0]
    summ["units_CT1_vs_MOV1049A_deg"]=sepdeg((c1.ra_psf,c1.dec_psf),(a1.ra_psf,a1.dec_psf))
except Exception as e: summ["units_err"]=str(e)[:200]
json.dump(summ,open(OUT+"/measure_summary.json","w"),indent=1,default=str)
print(json.dumps(summ,indent=1,default=str))
print(M.groupby(["tier","match_ok"]).size())
print("unmatched reasons:"); print(M[M.match_ok!=1][["object","tier","exp_id","filt","err"]].head(30).to_string(index=False) if (M.match_ok!=1).any() else "none")
