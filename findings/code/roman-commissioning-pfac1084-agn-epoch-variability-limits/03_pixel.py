import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="."; W=ROOT+"/work/muse_pfacagnvar"
DEC0=73.1; cosd=np.cos(np.radians(DEC0))
def xy(ra,dec): return np.column_stack([np.asarray(ra,dtype=float)*3600*cosd,np.asarray(dec,dtype=float)*3600])
def wmean(f,e):
    f=np.asarray(f,dtype=float); e=np.asarray(e,dtype=float)
    ok=np.isfinite(f)&np.isfinite(e)&(e>0); f=f[ok]; e=e[ok]
    if len(f)==0: return np.nan,np.nan,0
    w=1.0/e**2
    return float(np.sum(f*w)/np.sum(w)), float(np.sqrt(1.0/np.sum(w))), len(f)
agn=pd.read_csv(W+"/agn_targets_infield.csv")
ft=pd.read_csv(W+"/filter_tests.csv")
cand=pd.read_csv(W+"/candidates_raw.csv")
ac=cand[(cand["sample"]=="agn")&(cand.candidate==1)].sort_values("max_abs_z",ascending=False)
print("agn candidates",len(ac),flush=True)
sel=ac.head(12) if len(ac)>12 else ac
sel.to_csv(W+"/agn_top_passers.csv",index=False)
P=pd.read_parquet(W+"/points_agn.parquet")
grid=pd.read_parquet(W+"/roman_sources_grid.parquet")
gtree=cKDTree(xy(grid.ra.values,grid.dec.values))
out=[]
for tid in sel.tid.values.astype(int):
    a=agn.iloc[tid]; ra=float(a.ra_roman); dec=float(a.dec_roman)
    dd,ix=gtree.query(xy([ra],[dec]),k=2)
    nn2=float(dd[0][1]) if len(dd[0])>1 else np.nan
    Pt=P[P.tid==tid]
    passes=ft[(ft["sample"]=="agn")&(ft.tid==tid)&(ft.pass_screen==True)]
    for _,pf in passes.iterrows():
        filt=str(pf.filt); sub=Pt[Pt.filt==filt]
        r={}
        for ep in (0,1):
            g=sub[sub.epoch==ep]
            r[(ep,"psf")]=wmean(g.psf_flux.values,g.psf_flux_err.values)
            r[(ep,"a04")]=wmean(g.aper04_flux.values,g.aper04_flux_err.values)
            r[(ep,"a08")]=wmean(g.aper08_flux.values,g.aper08_flux_err.values)
        def frac(kind):
            f0=r[(0,kind)][0]; f1=r[(1,kind)][0]
            return (f1-f0)/f0 if f0 and np.isfinite(f0) and np.isfinite(f1) else np.nan
        # centroid shift between epochs (median matched row position)
        c0=sub[sub.epoch==0]; c1=sub[sub.epoch==1]
        shift=np.nan
        if len(c0) and len(c1):
            dra=(np.median(c1.row_ra.values)-np.median(c0.row_ra.values))*3600*cosd
            ddec=(np.median(c1.row_dec.values)-np.median(c0.row_dec.values))*3600
            shift=float(np.hypot(dra,ddec))
        print("APER tid",tid,filt,"frac_cat=%.3f raw_psf=%.3f a04=%.3f a08=%.3f shift=%.3f nn2=%.2f"%(pf.frac,frac("psf"),frac("a04"),frac("a08"),shift,nn2),flush=True)
        out.append((tid,filt,float(pf.frac),float(pf.z),frac("psf"),frac("a04"),frac("a08"),r[(0,"a04")][2],r[(1,"a04")][2],shift,nn2))
O=pd.DataFrame(out,columns=["tid","filt","frac_cat_renorm","z","frac_psf_raw","frac_aper04_raw","frac_aper08_raw","n0","n1","centroid_shift_arcsec","nn2_grid_arcsec"])
O.to_csv(W+"/pixel_aper_proxy.csv",index=False)
# --- dedupes for selected passers (and candidate set) ---
def load_pos(path,racol,deccol,extra=None):
    try:
        d=pd.read_csv(path)
        return d
    except Exception as e:
        print("dedupe load fail",path,e,flush=True); return None
refs=[]
d1=load_pos(ROOT+"/work/muse_agnexpoch/agn_targets_infield.csv","ra_roman","dec_roman")
if d1 is not None: refs.append(("agnexpoch1062",d1.ra_roman.values,d1.dec_roman.values))
d2=load_pos(ROOT+"/work/muse_gaiadr4agnvar/matched_pfac1084.csv","roman_ra","roman_dec")
if d2 is not None:
    d2m=d2[d2.matched==True] if "matched" in d2 else d2
    refs.append(("gaiadr4agnvar_pfac",d2m.roman_ra.values,d2m.roman_dec.values))
d3=load_pos(ROOT+"/skydex_repo/findings/code/roman-pfac-changing-sources-2026/positions.csv","ra","dec")
if d3 is not None: refs.append(("pr786_changing",d3.ra.values,d3.dec.values))
d4=load_pos(ROOT+"/skydex_repo/findings/code/roman-commissioning-variable-nuclei/variable_nuclei.csv","ra","dec")
if d4 is not None:
    d4=d4[d4.field.astype(str)=="pfac1084"] if "field" in d4 else d4
    refs.append(("pr787_varnuclei_pfac",d4.ra.values,d4.dec.values))
rows=[]
for tid in sel.tid.values.astype(int):
    a=agn.iloc[tid]; ra=float(a.ra_roman); dec=float(a.dec_roman)
    rec={"tid":tid,"ra":ra,"dec":dec}
    for name,rra,rdec in refs:
        if len(rra)==0: rec[name+"_sep"]=np.nan; continue
        tr=cKDTree(xy(np.asarray(rra,dtype=float),np.asarray(rdec,dtype=float)))
        dd,_=tr.query(xy([ra],[dec]),k=1); rec[name+"_sep"]=float(dd[0])
    rows.append(rec)
D=pd.DataFrame(rows); D.to_csv(W+"/dedupe_passers.csv",index=False)
print(D.to_string(),flush=True)
print("DONE03")
