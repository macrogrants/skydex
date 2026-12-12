"""Parent sample + frozen bulge-proxy ranking (RULES.md, frozen 2026-12-12).
Reads cached L3-cell L4 catalogues in work/highz/cat/<prog>/ (read-only).
Consolidates repeat detections on a 0.5 arcsec grid. f158 rows give magnitude,
size, concentration ratios C01=aper01/aper08, C02=aper02/aper08, CPSF=psf/aper08.
Colour filter: 1049 f062, else f106 (median kron_flux per group).
Computes bulgeless score, concentration quartile, top-12 ranked subset and
12 matched (mag+size) concentrated controls per field (RULES.md).
usage: 01_build_parent.py <prog>
outputs: work/muse_expdisk/parent_<prog>.parquet, ranked_<prog>.csv, controls_<prog>.csv"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
prog=sys.argv[1]
COLFILT = "f062" if prog=="1049" else "f106"
os.makedirs("work/muse_expdisk", exist_ok=True)
meta=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob("work/highz/cat/%s/meta_*.csv"%prog))],ignore_index=True)
meta=meta.drop_duplicates("cell").set_index("cell")[["ra_ref","dec_ref","x_ref","y_ref","ra_c","dec_c"]].astype(float)
PS=0.055/3600.0
a0,d0=np.radians(meta.ra_ref),np.radians(meta.dec_ref); a,d=np.radians(meta.ra_c),np.radians(meta.dec_c)
cosc=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
xi=np.degrees(np.cos(d)*np.sin(a-a0)/cosc)/PS
fam={}
for cell in meta.index:
    fam[cell]="L" if abs(meta.loc[cell,"x_ref"]-xi[cell]-2499.5)<3 else ("R" if abs(meta.loc[cell,"x_ref"]+xi[cell]-2499.5)<3 else "?")
print(prog,"families",pd.Series(fam).value_counts().to_dict(),flush=True)
COLS=["ra","dec","x_centroid","y_centroid","semimajor","semiminor","ellipticity","fluxfrac_radius_50","aper01_flux","aper02_flux","aper04_flux","aper08_flux","aper08_flux_err","psf_flux","kron_flux","is_extended","psf_flags","visit","filt"]
files=sorted(glob.glob("work/highz/cat/%s/*.parquet"%prog))
print(prog,len(files),"cell files, colour filt",COLFILT,flush=True)
parts=[]; lparts=[]; cparts=[]
for f in files:
    cell=os.path.basename(f)[:-8]
    try: d=pd.read_parquet(f,columns=COLS)
    except Exception as e: print("skip",f,e,flush=True); continue
    d["filt"]=d.filt.astype(str).str.lower(); d["visit"]=d.visit.astype(str)
    d["gx"]=np.round(d.ra.values*7200).astype(np.int64); d["gy"]=np.round(d.dec.values*7200).astype(np.int64)
    dc=d[d.filt==COLFILT]
    if len(dc): cparts.append(dc[["gx","gy","kron_flux"]].copy())
    d=d[d.filt=="f158"].copy()
    if len(d)==0: continue
    d["cellfile"]=cell; d["extf"]=d.is_extended.astype(float).values
    with np.errstate(divide="ignore",invalid="ignore"):
        ok=d.aper08_flux.values>0
        d["C01"]=np.where(ok,d.aper01_flux.values/np.where(ok,d.aper08_flux.values,np.nan),np.nan)
        d["C02"]=np.where(ok,d.aper02_flux.values/np.where(ok,d.aper08_flux.values,np.nan),np.nan)
        d["CPSF"]=np.where(ok,d.psf_flux.values/np.where(ok,d.aper08_flux.values,np.nan),np.nan)
        d["sn08"]=d.aper08_flux.values/d.aper08_flux_err.values
    if fam.get(cell)=="L": lparts.append(d[["gx","gy","cellfile","x_centroid","y_centroid","visit"]].copy())
    parts.append(d)
L=pd.concat(lparts,ignore_index=True) if lparts else pd.DataFrame()
D=pd.concat(parts,ignore_index=True); del parts
print(prog,"f158 rows",len(D),"family-L rows",len(L),flush=True)
agg=dict(ra=("ra","median"),dec=("dec","median"),nrows=("ra","size"),nvis=("visit","nunique"),
 kron_flux=("kron_flux","median"),aper08_flux=("aper08_flux","median"),
 sn08=("sn08","median"),semimajor=("semimajor","median"),semiminor=("semiminor","median"),
 ellipticity=("ellipticity","median"),r50=("fluxfrac_radius_50","median"),
 C01=("C01","median"),C02=("C02","median"),CPSF=("CPSF","median"),
 extf=("extf","median"),psf_flags=("psf_flags","median"))
G=D.groupby(["gx","gy"]).agg(**agg).reset_index(); del D
print(prog,"consolidated",len(G),flush=True)
if len(L):
    rep=L.drop_duplicates(["gx","gy"],keep="first")[["gx","gy","cellfile","x_centroid","y_centroid","visit"]]
    rep=rep.rename(columns={"cellfile":"rep_cell","x_centroid":"rep_x","y_centroid":"rep_y","visit":"rep_visit"})
    G=G.merge(rep,on=["gx","gy"],how="left")
else:
    G["rep_cell"]=np.nan; G["rep_x"]=np.nan; G["rep_y"]=np.nan; G["rep_visit"]=np.nan
# colour
if cparts:
    C=pd.concat(cparts,ignore_index=True)
    cg=C.groupby(["gx","gy"]).kron_flux.median().rename("kron_col").reset_index()
    G=G.merge(cg,on=["gx","gy"],how="left")
else: G["kron_col"]=np.nan
flux=np.where(G.kron_flux.values>0,G.kron_flux.values,G.aper08_flux.values)
G["m158"]=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan)); G["flux158"]=flux
with np.errstate(divide="ignore",invalid="ignore"):
    G["colour"]=np.where((G.kron_col.values>0)&(flux>0), -2.5*np.log10(np.where(G.kron_col.values>0,G.kron_col.values,np.nan)/np.where(flux>0,flux,np.nan)), np.nan)
parent=G[(G.m158>=19.0)&(G.m158<=24.5)&(G.sn08>=10)&(G.extf>0.5)&(G.semimajor>=0.20)&(G.r50>=0.15)&(G.psf_flags==0)&(G.nrows>=3)&(G.nvis>=2)].copy()
print(prog,"parent",len(parent),flush=True)
def pct(x): return pd.Series(x).rank(pct=True,method="average").values
parent["p_nC01"]=pct(-parent.C01.values); parent["p_nC02"]=pct(-parent.C02.values)
parent["p_nCPSF"]=pct(-np.clip(parent.CPSF.values,-1,2))
parent["p_semi"]=pct(np.log10(np.clip(parent.semimajor.values,1e-3,None)))
parent["p_r50"]=pct(np.log10(np.clip(parent.r50.values,1e-3,None)))
parent["conc_sub"]=parent.p_nC01+parent.p_nC02+parent.p_nCPSF
parent["score"]=parent.conc_sub+parent.p_semi+parent.p_r50
parent["conc_quartile"]=pd.qcut(parent.conc_sub.rank(method="first"),4,labels=["Q1_conc","Q2","Q3","Q4_diffuse"]).astype(str)
parent=parent.sort_values(["score","ra","dec"],ascending=[False,True,True]).reset_index(drop=True)
parent["rank"]=np.arange(1,len(parent)+1)
def sep(ra1,dec1,ra2,dec2): return 3600*np.hypot((ra1-ra2)*np.cos(np.radians(dec1)),dec1-dec2)
idx=[]; sra=[]; sdec=[]
for i in range(len(parent)):
    r=parent.iloc[i]
    if all(sep(r.ra,r.dec,a,b)>2.0 for a,b in zip(sra,sdec)): idx.append(i); sra.append(r.ra); sdec.append(r.dec)
    if len(idx)>=12: break
top=parent.iloc[idx].copy()
print(prog,"ranked12 ranks",top["rank"].tolist(),flush=True)
# matched concentrated controls: conc_sub in top half (most concentrated p sum low?) NOTE: conc_sub high = diffuse.
# Most concentrated = lowest conc_sub. Pool = conc_sub <= median.
med=np.median(parent.conc_sub.values)
pool=parent[(parent.conc_sub<=med)].copy()
pool=pool[~pool.index.isin(top.index)]
used=set(); ctrls=[]
pra=np.array(sra); pdec=np.array(sdec)
for _,t in top.iterrows():
    cand=pool.copy()
    cand=cand[~cand.index.isin(used)]
    # >2 arcsec from all selected (top+controls so far)
    allra=list(pra)+[c.ra for c in ctrls]; alldec=list(pdec)+[c.dec for c in ctrls]
    m=np.ones(len(cand),bool)
    for a,b in zip(allra,alldec): m&=sep(cand.ra.values,cand.dec.values,a,b)>2.0
    cand=cand[m]
    if len(cand)==0: continue
    dist=((cand.m158.values-t.m158)/0.5)**2+((np.log10(cand.semimajor.values)-np.log10(t.semimajor))/0.15)**2
    j=int(np.argmin(dist)); c=cand.iloc[j]; used.add(c.name); ctrls.append(c)
controls=pd.DataFrame(ctrls)
print(prog,"controls",len(controls),flush=True)
parent.to_parquet("work/muse_expdisk/parent_%s.parquet"%prog,index=False)
top.to_csv("work/muse_expdisk/ranked_%s.csv"%prog,index=False)
controls.to_csv("work/muse_expdisk/controls_%s.csv"%prog,index=False)
summ=dict(prog=prog,cells=len(files),families=pd.Series(fam).value_counts().to_dict(),consolidated=int(len(G)),parent=int(len(parent)),colour_filt=COLFILT,n_colour=int(np.isfinite(parent.colour.values).sum()),ranked_ranks=top["rank"].astype(int).tolist(),n_controls=int(len(controls)))
print(json.dumps(summ),flush=True)
print(top[["ra","dec","m158","colour","score","conc_sub","C01","C02","semimajor","r50","ellipticity"]].to_string(index=False),flush=True)
