import os, sys, json, glob
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
W="./work/irvar"; OUT="./work/muse_orionvars"
rng=np.random.default_rng(20261212)
ix=pd.read_csv(os.path.join(OUT,"orion_exposures_index.csv"))
d=pd.read_parquet(os.path.join(W,"master","orion_det.parquet"))
d["filt"]=ix.filt.values[d.fi.values]; d["subexp"]=ix.subexp.values[d.fi.values]; d["mjd"]=ix.mjd.values[d.fi.values]
d["snr"]=d.psf_flux.values/d.psf_flux_err.values; d["mag"]=31.4-2.5*np.log10(d.psf_flux.values)
d["usable"]=(d.psf_flags.values==0)&np.isfinite(d.psf_flux.values)&(d.psf_flux.values>0)&(d.snr.values>=5)
d["sat"]=(d.image_flags.values&2)>0; d["is1028"]=False; d["file"]=ix.file.values[d.fi.values]
d["detector"]=d.file.str.extract(r"_(wfi\d+)_")[0]
print("det1083",len(d),flush=True)
master=pd.read_parquet(os.path.join(W,"master","orion_master.parquet"),columns=["cid","ra","dec","f_f106","f_f213","n_f062","n_f106","n_f146","n_f158","n_f213","sat_f062","sat_f106","sat_f146","sat_f158","sat_f213"])
cosd=np.cos(np.radians(-5.4))
def XY(ra,dec): return np.c_[(np.asarray(ra)-83.8)*cosd*3600.0,(np.asarray(dec)+5.4)*3600.0]
mtree=cKDTree(XY(master.ra.values,master.dec.values))
stars=pd.read_csv("./figures/orion_trapezium/stars.csv"); trap=[]
for _,r in stars.iterrows():
    dist,idx=mtree.query(XY([r.ra_epoch],[r.dec_epoch]),k=1); m=master.iloc[int(idx[0])]
    rec={"label":r.label,"sep_arcsec":float(dist[0]),"cid":int(m.cid)}
    for f in ["f062","f106","f146","f158","f213"]:
        rec[f"n_{f}"]=int(m[f"n_{f}"]) if pd.notna(m[f"n_{f}"]) else None
        rec[f"sat_{f}"]=float(m[f"sat_{f}"]) if pd.notna(m[f"sat_{f}"]) else None
    trap.append(rec)
print("TRAPEZIUM",json.dumps(trap),flush=True)
COLS=["ra_psf","dec_psf","x_psf","y_psf","psf_flux","psf_flux_err","image_flags","psf_flags","sharpness","psf_gof","fwhm","aper04_flux","aper_bkg_flux"]
parts=[]; n1028=0; n1028use=0; nunmatch=0
for fn in sorted(glob.glob(os.path.join(OUT,"l4_1028","*.parquet"))):
    stem=os.path.basename(fn)[:-len(".parquet")]
    t=pd.read_parquet(fn,columns=COLS)
    second=("0001002" in stem)
    t["mjd"]=pd.to_datetime("2026-10-08T20:32:52.740" if second else "2026-10-08T20:24:06.013").to_julian_date()-2400000.5
    t["fi"]=2161 if second else 2160; t["file"]=stem
    t["snr"]=t.psf_flux.values/t.psf_flux_err.values; t["mag"]=31.4-2.5*np.log10(np.where(t.psf_flux.values>0,t.psf_flux.values,np.nan))
    t["usable"]=(t.psf_flags.values==0)&np.isfinite(t.psf_flux.values)&(t.psf_flux.values>0)&(t.snr.values>=5)
    t["sat"]=(t.image_flags.values&2)>0; t["is1028"]=True; t["filt"]="f146"; t["subexp"]="1028"
    t["detector"]=t.file.str.extract(r"_(wfi\d+)_")[0]
    n1028+=len(t); n1028use+=int(t.usable.sum())
    fin=np.isfinite(t.ra_psf.values)&np.isfinite(t.dec_psf.values)
    dist=np.full(len(t),9e9); idx=np.zeros(len(t),dtype=int)
    dd2,ii2=mtree.query(XY(t.ra_psf.values[fin],t.dec_psf.values[fin]),k=1)
    dist[fin]=dd2; idx[fin]=ii2
    t["cid"]=master.cid.values[idx]; t["match_sep"]=dist
    nunmatch+=int((dist>0.3).sum())
    t=t[dist<=0.3]
    parts.append(t[["cid","fi","ra_psf","dec_psf","x_psf","y_psf","psf_flux","psf_flux_err","sharpness","psf_gof","image_flags","psf_flags","filt","subexp","mjd","snr","mag","usable","sat","is1028","file","detector"]].rename(columns={"ra_psf":"ra","dec_psf":"dec"}))
d1028=pd.concat(parts,ignore_index=True)
print("1028 rows",n1028,"usable",n1028use,"unmatched_gt0p3",nunmatch,"matched",len(d1028),flush=True)
d=d[["cid","fi","ra","dec","x_psf","y_psf","psf_flux","psf_flux_err","sharpness","psf_gof","image_flags","psf_flags","filt","subexp","mjd","snr","mag","usable","sat","is1028","file","detector"]]
dd=pd.concat([d,d1028],ignore_index=True)
u=dd[dd.usable].copy().reset_index(drop=True)
print("usable det total",len(u),flush=True)
g=u.groupby(["cid","filt"])
stats=pd.DataFrame({"n":g.size(),"medsn":g.snr.median(),"satfrac":g.sat.mean(),"has1028":g.is1028.any(),"medmag":g.mag.median(),"magmin":g.mag.min(),"magmax":g.mag.max()}).reset_index()
stats["dm_range"]=stats.magmax-stats.magmin
imin=u.groupby(["cid","filt"]).mag.idxmin(); imax=u.groupby(["cid","filt"]).mag.idxmax()
stats=stats.set_index(["cid","filt"])
stats["t_bright"]=u.mjd.values[imax.values]; stats["t_faint"]=u.mjd.values[imin.values]
stats["fi_bright"]=u.fi.values[imax.values]; stats["fi_faint"]=u.fi.values[imin.values]
stats=stats.reset_index()
qual=((stats.n>=3)|((stats.filt=="f146")&(stats.has1028)&(stats.n>=2)))&(stats.medsn>=20)&(stats.satfrac<0.5)
stats["quality"]=qual
inv=json.load(open(os.path.join(OUT,"inventory_aggs.json"))); sig=inv["sigma_pair"]
def sigma_row(f,med):
    b=sig.get(f,{}).get(str(int(np.floor(med))))
    return b["sigma_pair"] if b else np.nan
stats["sigma_pair"]=[sigma_row(f,m) for f,m in zip(stats.filt,stats.medmag)]
stats["pass"]=(stats.quality)&(stats.dm_range>=0.5)&(stats.dm_range>=6*stats.sigma_pair)
print("groups",len(stats),"quality",int(stats.quality.sum()),"pass",int(stats["pass"].sum()))
print(stats[stats.quality].groupby("filt").size().to_string())
print(stats[stats["pass"]].groupby("filt").size().to_string() if stats["pass"].any() else "NO PASSERS")
mmap=master.set_index("cid")
stats["ra"]=stats.cid.map(mmap.ra); stats["dec"]=stats.cid.map(mmap.dec)
f106=mmap.f_f106; f213=mmap.f_f213
def ab(flux): return 31.4-2.5*np.log10(flux)
stats["col_f106_f213"]=ab(stats.cid.map(f106))-ab(stats.cid.map(f213))
stats["red_subset"]=stats.col_f106_f213>=1.0
stats.to_parquet(os.path.join(OUT,"groups.parquet"),index=False)
pas=stats[stats["pass"]].copy()
pas.to_csv(os.path.join(OUT,"passers.csv"),index=False)
# controls: scrambled (flux/mag permuted within fi+magbin, quality groups fixed)
testkeys=stats[stats.quality][["cid","filt"]].copy()
keyset=set(map(tuple,testkeys.values))
ut=u[u.apply(lambda r:(r.cid,r.filt) in keyset,axis=1)] if False else u.merge(testkeys,on=["cid","filt"],how="inner")
print("tested det rows",len(ut),flush=True)
scr_counts=[]
for s in range(3):
    magv=ut.mag.values.copy(); bins=np.floor(magv).astype(int)
    frame=pd.DataFrame({"fi":ut.fi.values,"bin":bins,"idx":np.arange(len(ut))})
    for _,gg in frame.groupby(["fi","bin"]):
        ii=gg.idx.values; magv[ii]=rng.permutation(magv[ii])
    tmp=ut[["cid","filt"]].copy(); tmp["mag"]=magv; tmp["medmag"]=tmp.groupby(["cid","filt"]).mag.transform("median")
    mm=tmp.groupby(["cid","filt"]).mag.agg(["min","max"]).reset_index(); mm["dm"]=mm["max"]-mm["min"]
    mm=mm.merge(stats[stats.quality][["cid","filt","medmag","sigma_pair"]],on=["cid","filt"],suffixes=("","_q"))
    c=int(((mm.dm>=0.5)&(mm.dm>=6*mm.sigma_pair)).sum())
    scr_counts.append({"scramble":s,"pass":c,"by_filt":mm[((mm.dm>=0.5)&(mm.dm>=6*mm.sigma_pair))].groupby("filt").size().to_dict()})
    print("SCR",scr_counts[-1],flush=True)
# displaced control (+10 arcsec Dec) on quality source sample
srcs=stats[stats.quality].drop_duplicates("cid")[["cid","ra","dec"]].copy()
srcs["dra"]=srcs.ra; srcs["ddec"]=srcs.dec+10.0/3600.0
disp_pass=0; disp_by={}
for f,sub in u.groupby("filt"):
    tree=cKDTree(XY(sub.ra.values,sub.dec.values))
    dist,idx=tree.query(XY(srcs.dra.values,srcs.ddec.values),k=6)
    # per source collect indices within 0.15 arcsec
    vals=sub[["mag","snr","sat"]].values
    cnt=0
    for si in range(len(srcs)):
        sel=idx[si][dist[si]<=0.15]
        if len(sel)<3: continue
        mm=vals[sel]; mags2=mm[:,0]
        if np.median(mm[:,1])<20 or mm[:,2].mean()>=0.5: continue
        dm=mags2.max()-mags2.min(); med=np.median(mags2); sg=sigma_row(f,med)
        if np.isfinite(sg) and dm>=0.5 and dm>=6*sg: cnt+=1
    disp_by[f]=cnt; disp_pass+=cnt
    print("DISP",f,cnt,flush=True)
# injections on tested groups
inj={}
gdict={}
for (cid,filt),gg in ut.groupby(["cid","filt"]):
    gdict[(cid,filt)]=gg.mag.values
keys=list(gdict.keys()); samp=rng.choice(len(keys),size=max(1,int(0.02*len(keys))),replace=False)
sigmap={(r.cid,r.filt):r.sigma_pair for r in stats[stats.quality].itertuples()}
passmap={(r.cid,r.filt):bool(r["pass"]) for _,r in stats.iterrows()}
for amp in [-1.0,-0.5,-0.3,0.3,0.5,1.0]:
    rec=0; den=0
    for si in samp:
        k=keys[int(si)]
        if passmap.get(k,False): continue
        v=gdict[k].copy(); j=rng.integers(len(v)); v[j]+=amp
        sg=sigmap[k]
        if np.isfinite(sg) and (v.max()-v.min())>=0.5 and (v.max()-v.min())>=6*sg: rec+=1
        den+=1
    inj[str(amp)]={"recovered":rec,"denominator_nonpass_sample":den,"frac":rec/den if den else None}
    print("INJ",amp,inj[str(amp)],flush=True)
summary={"n_groups":int(len(stats)),"n_quality":int(stats.quality.sum()),"n_pass":int(stats["pass"].sum()),
 "pass_by_filt":stats[stats["pass"]].groupby("filt").size().to_dict() if stats["pass"].any() else {},
 "pass_red_subset":int(pas.red_subset.sum()) if len(pas) else 0,
 "pass_has1028":int(pas.has1028.sum()) if len(pas) else 0,
 "quality_by_filt":stats[stats.quality].groupby("filt").size().to_dict(),
 "scrambled":scr_counts,"displaced_by_filt":disp_by,"displaced_total":disp_pass,
 "injections":inj,"trapezium":trap,"n1028_rows":n1028,"n1028_usable":n1028use,"n1028_unmatched":nunmatch,"n1028_matched":int(len(d1028))}
json.dump(summary,open(os.path.join(OUT,"selection_summary.json"),"w"),indent=1)
print("SUMMARY",json.dumps(summary)[:3000])
print("DONE")
