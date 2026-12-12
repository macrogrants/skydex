import os
os.environ["OMP_NUM_THREADS"]="1"
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"
os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, glob
from scipy.spatial import cKDTree
ROOT="."
W=ROOT+"/work/muse_agnexpoch"
os.makedirs(W,exist_ok=True)
DEC0=-49.4
cosd=np.cos(np.radians(DEC0))
def xy(ra,dec):
    return np.column_stack([np.asarray(ra,dtype=float)*3600*cosd, np.asarray(dec,dtype=float)*3600])
meta=pd.read_csv(ROOT+"/work/highz/cat/1062/meta_0.csv", usecols=["visit","filt","t_mean"], dtype={"visit":str})
meta["visit"]=meta["visit"].str.zfill(13)
vmap=meta.drop_duplicates("visit").set_index("visit")["t_mean"].to_dict()
def epoch_of(visit):
    d=str(vmap.get(str(visit).zfill(13),""))
    if d.startswith("2026-09-29"): return 0
    if d.startswith("2026-10-11"): return 1
    return -1
if os.path.exists(W+"/highz_rows.parquet"):
    R=pd.read_parquet(W+"/highz_rows.parquet")
    print("loaded cached highz",len(R),flush=True)
else:
    files=sorted(glob.glob(ROOT+"/work/highz/cat/1062/*.parquet"))
    cols=["ra","dec","psf_flux","psf_flux_err","is_extended","semimajor","nn_distance","image_flags","visit","filt"]
    R=pd.concat([pd.read_parquet(f,columns=cols) for f in files],ignore_index=True)
    R["visit"]=R["visit"].astype(str).str.zfill(13)
    R["epoch"]=[epoch_of(v) for v in R.visit]
    print("highz rows",len(R),"epochs",R.epoch.value_counts().to_dict(),flush=True)
    R.to_parquet(W+"/highz_rows.parquet",index=False)
R["kra"]=np.round(R.ra.values*3600).astype(np.int64)
R["kdec"]=np.round(R.dec.values*3600).astype(np.int64)
g=R.groupby(["kra","kdec"])
src=pd.DataFrame({"ra":g.ra.median(),"dec":g.dec.median(),"ext_frac":g.is_extended.mean(),"semi_med":g.semimajor.median(),"nn_min":g.nn_distance.min(),"n":g.size()}).reset_index()
f158=R[R.filt=="f158"].copy()
f158["snr"]=f158.psf_flux/f158.psf_flux_err
gf=f158.groupby(["kra","kdec"])
tmp=pd.DataFrame({"f158_snr_med":gf.snr.median(),"f158_flux_med":gf.psf_flux.median()}).reset_index()
src=src.merge(tmp,on=["kra","kdec"],how="left")
src.to_csv(W+"/roman_sources_grid.csv",index=False)
print("grid sources",len(src),flush=True)
cands=[]
mq=pd.read_csv(ROOT+"/work/tde/hltds1062/fieldcats/Milliquas_v8.csv", usecols=["RAJ2000","DEJ2000","Name","Type"])
for _,r in mq.iterrows(): cands.append((float(r.RAJ2000),float(r.DEJ2000),"Milliquas:"+str(r.Name),1,1,0,0))
ero=pd.read_csv(ROOT+"/work/tde/hltds1062/fieldcats/eROSITA_eRASS1_main.csv", usecols=["RARdeg","DERdeg","IAUName"])
for _,r in ero.iterrows(): cands.append((float(r.RARdeg),float(r.DERdeg),"eROSITA:"+str(r.IAUName),2,0,1,0))
aw=pd.read_csv(ROOT+"/work/tde/hltds1062/fieldcats/AllWISE.csv", usecols=["RAJ2000","DEJ2000","W1mag","W2mag","e_W1mag","e_W2mag"])
aw=aw[(aw.W1mag-aw.W2mag>=0.8)&(aw.e_W1mag<0.4)&(aw.e_W2mag<0.4)&aw.W1mag.notna()]
for _,r in aw.iterrows(): cands.append((float(r.RAJ2000),float(r.DEJ2000),"AllWISE:%.5f,%.5f"%(r.RAJ2000,r.DEJ2000),3,0,0,1))
C=pd.DataFrame(cands,columns=["ra","dec","name","prio","f_mq","f_ero","f_wise"])
C=C[(C.ra>56)&(C.ra<61)&(C.dec>-51)&(C.dec<-48)].sort_values(["prio","ra","dec"]).reset_index(drop=True)
print("agn pre-dedup",len(C),flush=True)
pts=xy(C.ra,C.dec)
tree_all=cKDTree(pts)
keep=[]; kept=set()
for i,p in enumerate(pts):
    if kept:
        hits=tree_all.query_ball_point(p,2.0)
        if any(h in kept for h in hits): continue
    keep.append(i); kept.add(i)
C=C.iloc[keep].reset_index(drop=True)
print("agn dedup2as",len(C),flush=True)
# Roman position refinement (Amendment A1)
stree=cKDTree(xy(src.ra,src.dec))
d,idx=stree.query(xy(C.ra,C.dec),k=1)
rad=np.where(C.prio.values==2,10.0,2.0)
ok=d<=rad
print("agn refined ok",int(ok.sum()),"ero_only_rad10",int(((C.prio.values==2)&ok).sum()),flush=True)
C2=C.copy()
C2["ra_roman"]=np.where(ok,src.ra.values[idx],np.nan)
C2["dec_roman"]=np.where(ok,src.dec.values[idx],np.nan)
C2["sep_roman_arcsec"]=d
C2["in_field"]=ok
C2.to_csv(W+"/agn_targets.csv",index=False)
print("agn in_field",int(ok.sum()),flush=True)
pm=pd.read_csv(ROOT+"/work/pm/edfs1062/products/edfs_candidates.csv", usecols=["name","ra_roman","dec_roman","cls"])
dw=pm[pm.cls.str.contains("dwarf",case=False)].copy().reset_index(drop=True)
print("dwarfs",len(dw),dw.cls.value_counts().to_dict(),flush=True)
dw.to_csv(W+"/dwarf_catalogue.csv",index=False)
stars=src[(src.ext_frac<=0.2)&(src.semi_med<=0.20)&(src.f158_snr_med>=20)].copy()
stars=stars[~((stars.nn_min.notna())&(stars.nn_min<=2.0))]
print("star cand pre-excl",len(stars),flush=True)
def near(ra,dec,tra,tdec,rad):
    tr=cKDTree(xy(tra,tdec)); dd,_=tr.query(xy(ra,dec),k=1); return dd<=rad
m1=near(stars.ra,stars.dec,C2.loc[C2.in_field,"ra_roman"],C2.loc[C2.in_field,"dec_roman"],2.0)
m2=near(stars.ra,stars.dec,dw.ra_roman,dw.dec_roman,2.0)
stars=stars[~(m1|m2)].sort_values("f158_flux_med",ascending=False).head(5000).reset_index(drop=True)
print("stars selected",len(stars),flush=True)
stars.to_csv(W+"/ensemble_stars.csv",index=False)
def match_all(t_ra,t_dec):
    out=[]; txy=xy(t_ra,t_dec)
    for (visit,filt),grp in R.groupby(["visit","filt"],sort=True):
        ep=int(grp.epoch.iloc[0])
        if ep<0: continue
        tr=cKDTree(xy(grp.ra.values,grp.dec.values))
        d,idx=tr.query(txy,k=1)
        okm=d<1.0
        if not okm.any(): continue
        sub=grp.iloc[idx[okm]]
        flux=sub.psf_flux.values; err=sub.psf_flux_err.values
        good=np.isfinite(flux)&np.isfinite(err)&(err>0)&(flux/err>=3)
        tids=np.where(okm)[0][good]
        for j,tid in enumerate(tids):
            r=sub.iloc[j]
            out.append((int(tid),str(visit),str(filt),ep,float(d[tid]),float(r.psf_flux),float(r.psf_flux_err),int(r.image_flags)))
    return pd.DataFrame(out,columns=["tid","visit","filt","epoch","sep_arcsec","psf_flux","psf_flux_err","image_flags"])
C2i=C2[C2.in_field].reset_index(drop=True)
C2i.to_csv(W+"/agn_targets_infield.csv",index=False)
for name,ra,dec in [("agn",C2i.ra_roman.values,C2i.dec_roman.values),("dwarf",dw.ra_roman.values,dw.dec_roman.values),("star",stars.ra.values,stars.dec.values)]:
    P=match_all(ra,dec); P.insert(1,"sample",name)
    P.to_parquet(W+"/points_"+name+".parquet",index=False)
    print(name,"points",len(P),"targets",P.tid.nunique() if len(P) else 0,flush=True)
print("DONE01")
