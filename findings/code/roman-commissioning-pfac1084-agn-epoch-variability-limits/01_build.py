import os
os.environ["OMP_NUM_THREADS"]="1"
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"
os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, glob
from scipy.spatial import cKDTree
ROOT="."
W=ROOT+"/work/muse_pfacagnvar"
os.makedirs(W,exist_ok=True)
DEC0=73.1
cosd=np.cos(np.radians(DEC0))
def xy(ra,dec):
    return np.column_stack([np.asarray(ra,dtype=float)*3600*cosd, np.asarray(dec,dtype=float)*3600])
meta=pd.concat([pd.read_csv(ROOT+"/work/highz/cat/1084/meta_%d.csv"%k, usecols=["visit","filt","t_mean","cell","ra_c","dec_c"], dtype={"visit":str,"cell":str}) for k in (0,1)],ignore_index=True)
meta["visit"]=meta["visit"].str.zfill(13)
meta["date"]=meta["t_mean"].astype(str).str[:10]
vmap=meta.drop_duplicates("visit").set_index("visit")["date"].to_dict()
def epoch_of(visit):
    d=str(vmap.get(str(visit).zfill(13),""))
    if "2026-10-01" <= d <= "2026-10-14": return 0
    if d=="2026-12-01": return 1
    return -1
cells=meta.drop_duplicates("cell")[["cell","ra_c","dec_c"]].reset_index(drop=True)
ctree=cKDTree(xy(cells.ra_c,cells.dec_c))
valid_visits=set(vmap.keys())
print("meta visits",len(valid_visits),"cells",len(cells),flush=True)
# --- grid, per-cell aggregation (RULES A1); 1084-meta visits only ---
grid_parts=[]
files=sorted(glob.glob(ROOT+"/work/highz/cat/1084/*.parquet"))
cols=["ra","dec","psf_flux","psf_flux_err","is_extended","semimajor","nn_distance","image_flags","visit","filt"]
for ci,f in enumerate(files):
    D=pd.read_parquet(f,columns=cols)
    D["visit"]=D["visit"].astype(str).str.zfill(13)
    D=D[D.visit.isin(valid_visits)]
    if len(D)==0: continue
    D["kra"]=np.round(D.ra.values*3600).astype(np.int64)
    D["kdec"]=np.round(D.dec.values*3600).astype(np.int64)
    g=D.groupby(["kra","kdec"])
    src=pd.DataFrame({"ra":g.ra.median(),"dec":g.dec.median(),"ext_sum":g.is_extended.sum(),"n":g.size(),"semi_med":g.semimajor.median(),"nn_min":g.nn_distance.min()}).reset_index()
    f158=D[D.filt=="f158"].copy()
    if len(f158):
        f158["snr"]=f158.psf_flux/f158.psf_flux_err
        gf=f158.groupby(["kra","kdec"])
        tmp=pd.DataFrame({"f158_snr_med":gf.snr.median(),"f158_flux_med":gf.psf_flux.median(),"nf158":gf.size()}).reset_index()
        src=src.merge(tmp,on=["kra","kdec"],how="left")
    grid_parts.append(src)
    if ci%100==0: print("grid file",ci,f,len(src),flush=True)
G=pd.concat(grid_parts,ignore_index=True)
def wmean_by(df,key,valw):
    df=df.copy(); df["_x"]=df[key]*df[valw]
    s=df.groupby(["kra","kdec"])["_x"].sum(); w=df.groupby(["kra","kdec"])[valw].sum()
    return (s/w).rename(key+"_w")
src=pd.DataFrame(index=pd.MultiIndex.from_frame(G[["kra","kdec"]].drop_duplicates()))
gg=G.groupby(["kra","kdec"])
src["ra"]=(gg.apply(lambda d: np.average(d.ra,weights=d.n),include_groups=False) if False else wmean_by(G,"ra","n"))
src["dec"]=wmean_by(G,"dec","n")
src["ext_frac"]=gg.ext_sum.sum()/gg.n.sum()
src["semi_med"]=wmean_by(G,"semi_med","n")
src["nn_min"]=gg.nn_min.min()
src["n"]=gg.n.sum()
src["f158_snr_med"]=wmean_by(G.dropna(subset=["f158_snr_med"]),"f158_snr_med","nf158")
src["f158_flux_med"]=wmean_by(G.dropna(subset=["f158_flux_med"]),"f158_flux_med","nf158")
src=src.reset_index()
src.to_parquet(W+"/roman_sources_grid.parquet",index=False)
print("grid sources",len(src),flush=True)
# --- AGN parent from cached PFAC fieldcats ---
cands=[]
mq=pd.read_csv(ROOT+"/work/tde/pfac1084/fieldcats/Milliquas_v8.csv", usecols=["RAJ2000","DEJ2000","Name","Type"])
for _,r in mq.iterrows(): cands.append((float(r.RAJ2000),float(r.DEJ2000),"Milliquas:"+str(r.Name),1,1,0))
aw=pd.read_csv(ROOT+"/work/tde/pfac1084/fieldcats/AllWISE.csv", usecols=["RAJ2000","DEJ2000","W1mag","W2mag","e_W1mag","e_W2mag"])
aw=aw[(aw.W1mag-aw.W2mag>=0.8)&(aw.e_W1mag<0.4)&(aw.e_W2mag<0.4)&aw.W1mag.notna()]
for _,r in aw.iterrows(): cands.append((float(r.RAJ2000),float(r.DEJ2000),"AllWISE:%.5f,%.5f"%(r.RAJ2000,r.DEJ2000),2,0,1))
C=pd.DataFrame(cands,columns=["ra","dec","name","prio","f_mq","f_wise"])
C=C[(C.ra>260)&(C.ra<268)&(C.dec>71.5)&(C.dec<74.5)].sort_values(["prio","ra","dec"]).reset_index(drop=True)
print("agn pre-dedup",len(C),"mq",int(C.f_mq.sum()),"wise",int(C.f_wise.sum()),flush=True)
pts=xy(C.ra,C.dec); tree_all=cKDTree(pts)
keep=[]; kept=set()
for i,p in enumerate(pts):
    if kept:
        hits=tree_all.query_ball_point(p,2.0)
        if any(h in kept for h in hits): continue
    keep.append(i); kept.add(i)
C=C.iloc[keep].reset_index(drop=True)
print("agn dedup2as",len(C),flush=True)
stree=cKDTree(xy(src.ra,src.dec))
d,idx=stree.query(xy(C.ra,C.dec),k=1)
ok=d<=2.0
print("agn refined ok",int(ok.sum()),flush=True)
C2=C.copy()
C2["ra_roman"]=np.where(ok,src.ra.values[idx],np.nan)
C2["dec_roman"]=np.where(ok,src.dec.values[idx],np.nan)
C2["sep_roman_arcsec"]=d
C2["in_field"]=ok
C2.to_csv(W+"/agn_targets.csv",index=False)
C2i=C2[C2.in_field].reset_index(drop=True)
C2i.to_csv(W+"/agn_targets_infield.csv",index=False)
print("agn in_field",len(C2i),flush=True)
# --- C2 deepvar stars ---
dv=pd.read_csv(ROOT+"/work/muse_deepvar/results/sample.csv",usecols=["rid","ra","dec"])
dv.to_csv(W+"/deepvar_catalogue.csv",index=False)
print("deepvar sample",len(dv),flush=True)
# --- C1 ensemble stars ---
stars=src[(src.ext_frac<=0.2)&(src.semi_med<=0.20)&(src.f158_snr_med>=20)].copy()
stars=stars[~((stars.nn_min.notna())&(stars.nn_min<=2.0))]
print("star cand pre-excl",len(stars),flush=True)
def near(ra,dec,tra,tdec,rad):
    if len(tra)==0: return np.zeros(len(ra),bool)
    tr=cKDTree(xy(tra,tdec)); dd,_=tr.query(xy(ra,dec),k=1); return dd<=rad
m1=near(stars.ra,stars.dec,C2i.ra_roman.values,C2i.dec_roman.values,2.0)
stars=stars[~m1].sort_values("f158_flux_med",ascending=False).head(5000).reset_index(drop=True)
print("stars selected",len(stars),flush=True)
stars.to_csv(W+"/ensemble_stars.csv",index=False)
# --- own-cell point matching (all samples, one read per needed cell) ---
samples={"agn":(C2i.ra_roman.values,C2i.dec_roman.values),"star":(stars.ra.values,stars.dec.values),"deepvar":(dv.ra.values,dv.dec.values)}
def own_cell(ra,dec):
    _,ix=ctree.query(xy(ra,dec),k=1); return cells.cell.values[ix]
cell_of={}; bycell={}
for name,(ra,dec) in samples.items():
    oc=own_cell(ra,dec); cell_of[name]=oc
    for i,c in enumerate(oc): bycell.setdefault(str(c),[]).append((name,i))
print("cells needed",len(bycell),flush=True)
out={name:[] for name in samples}
pcols=["ra","dec","psf_flux","psf_flux_err","aper04_flux","aper04_flux_err","aper08_flux","aper08_flux_err","image_flags","visit","filt"]
for cell in sorted(bycell):
    path=ROOT+"/work/highz/cat/1084/"+cell+".parquet"
    D=pd.read_parquet(path,columns=pcols)
    D["visit"]=D["visit"].astype(str).str.zfill(13)
    D["epoch"]=[epoch_of(v) for v in D.visit]
    D=D[D.epoch>=0]
    if len(D)==0: continue
    names_here=sorted(set(n for n,_ in bycell[cell]))
    for name in names_here:
        idxs=[i for n,i in bycell[cell] if n==name]
        ra,dec=samples[name]; tra=ra[idxs]; tdec=dec[idxs]; txy=xy(tra,tdec)
        for (visit,filt),grp in D.groupby(["visit","filt"],sort=True):
            ep=int(grp.epoch.iloc[0])
            tr=cKDTree(xy(grp.ra.values,grp.dec.values))
            dd,ix=tr.query(txy,k=1); okm=dd<1.0
            if not okm.any(): continue
            sub=grp.iloc[ix[okm]]; flux=sub.psf_flux.values; err=sub.psf_flux_err.values
            good=np.isfinite(flux)&np.isfinite(err)&(err>0)&(flux/np.where(err==0,np.nan,err)>=3)
            tids_local=np.where(okm)[0][good]
            for j,tl in enumerate(tids_local):
                r=sub.iloc[j]
                out[name].append((name,int(idxs[tl]),str(visit),str(filt),ep,float(dd[tl]),float(r.ra),float(r.dec),float(r.psf_flux),float(r.psf_flux_err),float(r.aper04_flux),float(r.aper04_flux_err),float(r.aper08_flux),float(r.aper08_flux_err),int(r.image_flags)))
Pcols=["sample","tid","visit","filt","epoch","sep_arcsec","row_ra","row_dec","psf_flux","psf_flux_err","aper04_flux","aper04_flux_err","aper08_flux","aper08_flux_err","image_flags"]
for name in samples:
    P=pd.DataFrame(out[name],columns=Pcols)
    P.to_parquet(W+"/points_"+name+".parquet",index=False)
    print(name,"points",len(P),"targets",P.tid.nunique() if len(P) else 0,flush=True)
print("DONE01")
