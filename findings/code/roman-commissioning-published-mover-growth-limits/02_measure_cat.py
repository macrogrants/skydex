import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, requests, math, json, sys
from scipy.spatial import cKDTree
B="https://stpubdata.s3.amazonaws.com/roman/public/"
UA={"User-Agent":"RomanActiveAstSearch/1.0 (public-data research)"}
OUT="work/muse_activeast"; CATF=f"{OUT}/catfull"; os.makedirs(CATF,exist_ok=True)
COLS=["x_psf","y_psf","ra_psf","dec_psf","psf_flux","psf_flux_err","aper04_flux","aper04_flux_err","aper08_flux","aper08_flux_err","aper16_flux","aper16_flux_err","sharpness","image_flags"]
def fetch_full(prog,exp,det,filt):
    fn=f"{CATF}/{exp}_wfi{int(det):02d}_{filt}_cat.parquet"
    if os.path.exists(fn): return fn,None
    url=B+f"{prog}/L4/{exp}_wfi{int(det):02d}_{filt}_cat.parquet"
    try:
        r=requests.get(url,headers=UA,timeout=300); r.raise_for_status()
        open(fn,"wb").write(r.content); return fn,None
    except Exception as e: return None,str(e)[:200]
def growth(f,fe,f04,fe04):
    if not (np.isfinite(f) and np.isfinite(f04)) or f04<=0: return np.nan,np.nan
    g=f/f04
    s=abs(g)*math.sqrt((fe/f)**2+(fe04/f04)**2) if (np.isfinite(fe) and np.isfinite(fe04) and f!=0) else np.nan
    return g,s
def process(cat, mx,my,mra,mdec,label):
    res=dict(label=label,ncat=len(cat))
    xy=cat[["x_psf","y_psf"]].values.astype(float)
    ok=np.isfinite(xy[:,0])&np.isfinite(xy[:,1])
    idx=np.where(ok)[0]
    if len(idx)<20: res.update(match_ok=0); return res,None
    tree=cKDTree(xy[idx])
    if np.isfinite(mx) and np.isfinite(my):
        d,j=tree.query([mx,my]); mi=idx[j]; sep_px=float(d)
        if sep_px>1.5: res.update(match_ok=0,sep_px=sep_px); return res,None
    else:
        ra=cat.ra_psf.values; dec=cat.dec_psf.values
        sep=np.hypot((ra-mra)*np.cos(np.radians(mdec)),dec-mdec)*3600.0
        sep=np.where(np.isfinite(sep),sep,1e9); mi=int(np.argmin(sep)); sep_px=float(sep[mi])/0.11
        if sep[mi]>1.0: res.update(match_ok=0,sep_arcsec=float(sep[mi])); return res,None
    mrow=cat.iloc[mi]
    res.update(match_ok=1,match_idx=int(mi),sep_px=sep_px,x_psf=float(mrow.x_psf),y_psf=float(mrow.y_psf),
        psf_flux=float(mrow.psf_flux),psf_flux_err=float(mrow.psf_flux_err),
        aper04=float(mrow.aper04_flux),aper04_err=float(mrow.aper04_flux_err),
        aper08=float(mrow.aper08_flux) if "aper08_flux" in cat else np.nan,
        aper16=float(mrow.aper16_flux) if "aper16_flux" in cat else np.nan)
    for nm,col,ec in [("G84","aper08_flux","aper08_flux_err"),("G16","aper16_flux","aper16_flux_err")]:
        if col not in cat: res[nm]=np.nan; res[nm+"_sig"]=np.nan; continue
        g,s=growth(float(mrow[col]),float(mrow[ec]),float(mrow.aper04_flux),float(mrow.aper04_flux_err))
        res[nm]=g; res[nm+"_sig"]=s
    res["aper04_sn"]=float(mrow.aper04_flux/mrow.aper04_flux_err) if mrow.aper04_flux_err and np.isfinite(mrow.aper04_flux_err) else np.nan
    dd,_=tree.query(xy[idx],k=2); nnd={int(idx[i]):float(dd[i,1]) for i in range(len(idx))}
    psf=cat.psf_flux.values.astype(float); a04=cat.aper04_flux.values.astype(float)
    base=np.array([i for i in idx if i!=mi and np.isfinite(psf[i]) and np.isfinite(a04[i]) and a04[i]>0 and nnd.get(int(i),0)>27])
    ctrl=None
    for fac in (2.0,3.0):
        sel=base[(psf[base]>=res["psf_flux"]/fac)&(psf[base]<=res["psf_flux"]*fac)] if res["psf_flux"]>0 else base[:0]
        if len(sel)>=10: ctrl=sel; break
    if ctrl is None or len(ctrl)<10:
        if len(base)>=1 and res["psf_flux"]>0:
            valid=base[psf[base]>0]
            order=valid[np.argsort(np.abs(np.log10(psf[valid]/res["psf_flux"])))]
            ctrl=order[:30]
        else: ctrl=base
    res["n_controls"]=int(len(ctrl) if ctrl is not None else 0)
    cout={}
    for nm,col,ec in [("G84","aper08_flux","aper08_flux_err"),("G16","aper16_flux","aper16_flux_err")]:
        if col not in cat or ctrl is None or len(ctrl)==0:
            res[nm+"_ctrl_median"]=np.nan; res[nm+"_ctrl_mad"]=np.nan; res[nm+"_excess"]=np.nan; res[nm+"_excess_sig"]=np.nan; res[nm+"_z"]=np.nan; cout[nm]=np.array([]); continue
        gs=[]; ss=[]
        for i in ctrl:
            g,s=growth(float(cat.iloc[i][col]),float(cat.iloc[i][ec]),float(a04[i]),float(cat.iloc[i].aper04_flux_err)); gs.append(g); ss.append(s)
        gs=np.array(gs); ss=np.array(ss); fin=np.isfinite(gs); gs=gs[fin]; ss=ss[fin]
        cout[nm]=gs
        if len(gs)<3: res[nm+"_ctrl_median"]=np.nan; res[nm+"_ctrl_mad"]=np.nan; res[nm+"_excess"]=np.nan; res[nm+"_excess_sig"]=np.nan; res[nm+"_z"]=np.nan; continue
        med=float(np.median(gs)); mad=float(1.4826*np.median(np.abs(gs-med)))
        floor=float(np.nanmedian(ss)) if np.isfinite(ss).any() else 0.0
        mad_eff=max(mad,floor)
        exc=res[nm]-med if np.isfinite(res[nm]) else np.nan
        sig=float(math.sqrt(mad_eff**2+(res[nm+"_sig"]**2 if np.isfinite(res[nm+"_sig"]) else 0.0)))
        res[nm+"_ctrl_median"]=med; res[nm+"_ctrl_mad"]=mad_eff; res[nm+"_excess"]=exc; res[nm+"_excess_sig"]=sig
        res[nm+"_z"]=float(exc/sig) if sig>0 and np.isfinite(exc) else np.nan
    return res,cout

L=[]
def P(s): print(s,flush=True); L.append(s)
cm=pd.read_csv("work/muse_comets/measurements.csv")
r4=cm[cm.desig.str.startswith("C/2024 R4")]
pc=[]
for r in r4.itertuples():
    fn=f"work/muse_comets/catcache/{r.exp}_wfi{int(r.det):02d}_{r.filt}_cat.parquet"
    cat=pd.read_parquet(fn,columns=COLS)
    res,cout=process(cat,float(r.x_pix),float(r.y_pix),float(r.ra_used),float(r.dec_used),r.label)
    res.update(exp=r.exp,filt=r.filt,det=int(r.det)); pc.append(res)
    P(f"R4 {r.exp} det{int(r.det)}: match={res.get('match_ok')} sep_px={res.get('sep_px',np.nan):.2f} G16={res.get('G16',np.nan):.3f} ctrl_med={res.get('G16_ctrl_median',np.nan):.3f} excess={res.get('G16_excess',np.nan):+.3f} sig={res.get('G16_excess_sig',np.nan):.3f} z={res.get('G16_z',np.nan):.1f} G84excess={res.get('G84_excess',np.nan):+.3f} z84={res.get('G84_z',np.nan):.1f} nctrl={res.get('n_controls')}")
pd.DataFrame(pc).to_csv(f"{OUT}/positive_control_r4.csv",index=False)
r4pass = any((p.get("G16_excess",-9)>=0.20 and p.get("G16_z",0)>=5) for p in pc)
P(f"R4 POSITIVE CONTROL catalogue pass (frozen >=0.20 and >=5sig in >=1 exp): {r4pass}")
S=pd.read_csv(f"{OUT}/sample.csv")
out=[]; cz_sub=[]; nfail=0
for k,row in enumerate(S.itertuples()):
    exp=str(row.exp_id); filt=str(row.filt); det=int(row.det); prog=int(exp[1:6])
    fn,err=fetch_full(prog,exp,det,filt); src="full"; g84only=0
    if fn is None:
        fn=f"work/movers/cat/1020/{exp}_{filt}.parquet" if prog==1020 else f"work/transients/cat/1049/{exp}_{filt}.parquet"
        src="cached_mosaic"; g84only=1
        if not os.path.exists(fn):
            out.append(dict(object=row.object,tier=row.tier,exp_id=exp,filt=filt,det=det,match_ok=0,err=err)); nfail+=1; continue
    try:
        cols_all=pd.read_parquet(fn,columns=None).columns.tolist()
        cat=pd.read_parquet(fn,columns=[c for c in COLS if c in cols_all])
    except Exception as e:
        out.append(dict(object=row.object,tier=row.tier,exp_id=exp,filt=filt,det=det,match_ok=0,err=str(e)[:200])); nfail+=1; continue
    if src=="cached_mosaic" and "det" in cat.columns: cat=cat[cat.det==det]
    mx=row.x if np.isfinite(row.x) else np.nan; my=row.y if np.isfinite(row.y) else np.nan
    res,cout=process(cat,mx,my,row.ra,row.dec,f"{row.object}@{exp}")
    res.update(object=row.object,tier=row.tier,exp_id=exp,filt=filt,det=det,mjd=row.mjd,flux_pub=row.flux,
               rate_arcsec_h=row.rate_arcsec_h,rateE=row.rateE_arcsec_h,rateN=row.rateN_arcsec_h,
               src=src,g84_only=g84only,download_err=err)
    out.append(res)
    if cout is not None:
        for nm in ("G16","G84"):
            gs=cout.get(nm,np.array([]))
            if len(gs)>=3 and np.isfinite(res.get(nm+"_ctrl_median",np.nan)):
                med=res[nm+"_ctrl_median"]; mad=res[nm+"_ctrl_mad"]
                for j,g in enumerate(gs):
                    if j%20==0: cz_sub.append(dict(object=row.object,exp_id=exp,which=nm,z_ctrl=float((g-med)/mad) if mad>0 else np.nan,G_ctrl=float(g)))
    if src=="full": os.remove(fn)
    if (k+1)%50==0: P(f"...{k+1}/{len(S)} done, fails={nfail}")
M=pd.DataFrame(out); M.to_csv(f"{OUT}/measurements_cat.csv",index=False)
pd.DataFrame(cz_sub).to_csv(f"{OUT}/control_z_subsample.csv",index=False)
ng84=int(M["g84_only"].fillna(0).sum()) if "g84_only" in M else 0
P(f"sample rows {len(M)} matched {int((M.match_ok==1).sum())} failed_download_or_file {nfail} g84_only {ng84}")
open(f"{OUT}/measure_cat_summary.txt","w").write("\n".join(L)+"\n")
