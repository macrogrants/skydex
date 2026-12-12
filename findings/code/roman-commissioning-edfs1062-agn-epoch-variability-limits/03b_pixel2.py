import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"
import numpy as np, pandas as pd
ROOT="."; W=ROOT+"/work/muse_agnexpoch"
sys.path.insert(0,ROOT+"/code/muse_agnexpoch")
sys.path.insert(0,ROOT+"/code")
import s3util
DEC0=-49.4; cosd=np.cos(np.radians(DEC0))
def sep_arcsec(ra1,dec1,ra2,dec2):
    return np.sqrt(((np.asarray(ra1)-np.asarray(ra2))*3600*cosd)**2+((np.asarray(dec1)-np.asarray(dec2))*3600)**2)
meta=pd.read_csv(ROOT+"/work/highz/cat/1062/meta_0.csv",usecols=["visit","filt","t_mean"],dtype={"visit":str})
meta["visit"]=meta["visit"].str.zfill(13)
vmap=meta.drop_duplicates("visit").set_index("visit")["t_mean"].to_dict()
def epoch_of(v):
    d=str(vmap.get(str(v).zfill(13),""))
    return 0 if d.startswith("2026-09-29") else (1 if d.startswith("2026-10-11") else -1)
agn=pd.read_csv(W+"/agn_targets_infield.csv")
ft=pd.read_csv(W+"/filter_tests.csv")
cells_meta=pd.read_csv(ROOT+"/work/highz/cat/1062/meta_0.csv",usecols=["cell","ra_c","dec_c"],dtype={"cell":str}).drop_duplicates("cell")
out=[]
for tid in pd.read_csv(W+"/agn_top8.csv").tid.values:
    a=agn.iloc[tid]; ra=float(a.ra_roman); dec=float(a.dec_roman)
    d2=(cells_meta.ra_c.values-ra)**2*np.cos(np.radians(dec))**2+(cells_meta.dec_c.values-dec)**2
    cell=str(cells_meta.iloc[int(np.argmin(d2))].cell)
    path=ROOT+"/work/highz/cat/1062/"+cell+".parquet"
    cols=["ra","dec","psf_flux","psf_flux_err","aper04_flux","aper04_flux_err","aper08_flux","aper08_flux_err","visit","filt"]
    D=pd.read_parquet(path,columns=cols)
    D=D[sep_arcsec(D.ra,D.dec,ra,dec)<1.0].copy()
    D["epoch"]=[epoch_of(v) for v in D.visit.astype(str)]
    D=D[D.epoch>=0]
    print("tid",tid,"cell",cell,"rows<1as",len(D),flush=True)
    passes=ft[(ft["sample"]=="agn")&(ft.tid==tid)&(ft.pass_screen==True)]
    for _,pf in passes.iterrows():
        filt=str(pf.filt); sub=D[D.filt==filt]
        def wmean_ep(col,ecol,ep):
            g=sub[sub.epoch==ep]; ok=np.isfinite(g[col])&np.isfinite(g[ecol])&(g[ecol]>0)
            g=g[ok]
            if len(g)==0: return np.nan,0
            w=1.0/g[ecol].values**2
            return float(np.sum(g[col].values*w)/np.sum(w)),len(g)
        r={}
        for ep in [0,1]:
            r[(ep,"psf")]=wmean_ep("psf_flux","psf_flux_err",ep)
            r[(ep,"a04")]=wmean_ep("aper04_flux","aper04_flux_err",ep)
            r[(ep,"a08")]=wmean_ep("aper08_flux","aper08_flux_err",ep)
        def frac(kind):
            f0=r[(0,kind)][0]; f1=r[(1,kind)][0]
            return (f1-f0)/f0 if f0 and np.isfinite(f0) and np.isfinite(f1) else np.nan
        print("APER",tid,filt,"frac_psf=%.3f frac_a04=%.3f frac_a08=%.3f n=%s"%(frac("psf"),frac("a04"),frac("a08"),str({k:v[1] for k,v in r.items()})),flush=True)
        print(sub[["visit","epoch","psf_flux","aper04_flux","aper08_flux"]].to_string(index=False),flush=True)
        out.append((tid,filt,float(pf.frac),frac("psf"),frac("a04"),frac("a08")))
O=pd.DataFrame(out,columns=["tid","filt","frac_cat","frac_psf_rows","frac_aper04","frac_aper08"])
O.to_csv(W+"/pixel_aper_proxy.csv",index=False)
print("DONE_APER",len(O),flush=True)
print("DONE_APER_ONLY")
