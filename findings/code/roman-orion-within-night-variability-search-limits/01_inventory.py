import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, json, re
W="./work/irvar"; OUT="./work/muse_orionvars"
ix=pd.read_csv(os.path.join(W,"l4","orion_index.csv"))
ix=ix[ix.n>50].reset_index(drop=True)
ix["filt"]=ix["instrument.optical_element"].str.lower()
ix["subexp"]=ix.file.str.extract(r"_(\d{4})_wfi")[0]
ix["mjd"]=pd.to_datetime(ix["exposure.start_time"]).map(lambda t:t.to_julian_date()-2400000.5)
print("exposure-detectors",len(ix)); print(ix.groupby(["filt","subexp"]).size().to_string())
print("time span per filter (UTC):")
for f,g in ix.groupby("filt"):
    print(f, g["exposure.start_time"].min(), g["exposure.start_time"].max(), "n_exp_unique", g.file.str.replace(r"_wfi\d+.*","",regex=True).nunique())
ix.to_csv(os.path.join(OUT,"orion_exposures_index.csv"),index=False)
d=pd.read_parquet(os.path.join(W,"master","orion_det.parquet"))
print("det rows",len(d),"sources",d.cid.nunique())
d["filt"]=ix.filt.values[d.fi.values]; d["subexp"]=ix.subexp.values[d.fi.values]; d["mjd"]=ix.mjd.values[d.fi.values]
d["snr"]=d.psf_flux/d.psf_flux_err
usable=(d.psf_flags.values==0)&np.isfinite(d.psf_flux.values)&(d.psf_flux.values>0)&(d.snr.values>=5)
d["usable"]=usable
d["sat"]=(d.image_flags.values&2)>0
print("usable frac",usable.mean(),"sat frac among usable",d.sat.values[usable].mean())
print("OTHER_BAD_PIXEL (bit?) image_flags value counts top:", d.image_flags.value_counts().head(8).to_dict())
res={"per_filter":{},"subexp_agg":{}}
for f,g in d.groupby("filt"):
    gu=g[g.usable]
    cnt=gu.groupby("cid").size()
    medsn=gu.groupby("cid").snr.median()
    satfrac=gu.groupby("cid").sat.mean()
    ok=cnt[(cnt>=3)&(medsn>=20)&(satfrac<0.5)]
    res["per_filter"][f]={"n_usable_det":int(len(gu)),"src_n_ge2":int((cnt>=2).sum()),"src_n_ge3":int((cnt>=3).sum()),"src_pass_quality":int(len(ok))}
    print(f,res["per_filter"][f])
# subexposure aggregates (bright usable only): median sharpness/gof and pairwise dm medians
b=d[d.usable&(d.snr>=20)]
for s,g in b.groupby("subexp"):
    res["subexp_agg"][s]={"n":int(len(g)),"med_sharp":float(g.sharpness.median()),"med_gof":float(g.psf_gof.median())}
    print("subexp",s,res["subexp_agg"][s])
# pairwise dm by subexp pair within same cid+filt (aggregate medians only)
def pair_stats(g1,g2,label):
    m=g1.merge(g2,on=["cid","filt"],suffixes=("_a","_b"))
    if len(m)==0: return
    dm=-2.5*np.log10(m.psf_flux_b.values/m.psf_flux_a.values)
    mad=np.median(np.abs(dm-np.median(dm)))
    res["subexp_agg"][label]={"n_pairs":int(len(m)),"median_dm":float(np.median(dm)),"mad_dm":float(mad),"frac_abs_gt_0p5":float(np.mean(np.abs(dm)>=0.5))}
    print(label,res["subexp_agg"][label])
for fa,fb,lab in [("0001","0002","p12"),("0002","0003","p23"),("0001","0003","p13")]:
    pair_stats(b[b.subexp==fa],b[b.subexp==fb],lab)
# ensemble sigma_pair per filter/mag bin (aggregate calibration for frozen rule)
b=b.copy(); b["mag"]=-2.5*np.log10(b.psf_flux.values)+31.4
sig={}
for f,g in b.groupby("filt"):
    # per source median mag, pairwise dm pooled
    med=g.groupby("cid").mag.median(); cnt=g.groupby("cid").size()
    keep=med[cnt>=3].index
    gg=g[g.cid.isin(keep)].copy(); gg["medmag"]=gg.cid.map(med)
    dm_all=[]
    for _,h in gg.groupby("cid"):
        v=h.mag.values
        for i in range(len(v)):
            for j in range(i+1,len(v)): dm_all.append((h.medmag.values[i],v[j]-v[i]))
    dm_all=np.array(dm_all); sig[f]={}
    for lo in range(14,27):
        sel=(dm_all[:,0]>=lo)&(dm_all[:,0]<lo+1)
        if sel.sum()>=50:
            v=dm_all[sel,1]; s=1.4826*np.median(np.abs(v-np.median(v)))
            sig[f][str(lo)]={"sigma_pair":float(s),"n_pairs":int(sel.sum()),"frac_abs_ge_0p5":float(np.mean(np.abs(v)>=0.5))}
    print(f,"sigma bins",sig[f])
res["sigma_pair"]=sig
json.dump(res,open(os.path.join(OUT,"inventory_aggs.json"),"w"),indent=1)
print("DONE")
