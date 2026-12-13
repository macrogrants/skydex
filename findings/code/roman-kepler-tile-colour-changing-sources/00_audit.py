import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, glob, re, time
import pyarrow.parquet as pq
ROOT=os.getcwd()
OUT=ROOT+"/work/muse_kepcolvar"; os.makedirs(OUT+"/results",exist_ok=True)
log=[]
def say(s): print(s,flush=True); log.append(str(s))
sel=pd.read_csv(ROOT+"/work/diff1007/exposures_sel.csv")
say("sel exposures:"); say(sel.groupby(["epoch","filt"]).size().to_string())
say("sel mjd range per epoch:"); say(sel.groupby("epoch")["mjd"].agg(["min","max","count"]).to_string())
cols=["ra_psf","dec_psf","x_psf","y_psf","psf_flux","psf_flux_err","det_significance","sharpness","is_extended","nn_distance","image_flags","psf_flags","fwhm"]
def load_det():
    rows=[]
    for exp in sorted(sel.exp.unique()):
        r=sel[sel.exp==exp].iloc[0]
        files=sorted(glob.glob(ROOT+f"/work/diff1007/cat1043/{exp}_wfi*_cat.parquet"))
        say(f"{exp} epoch={int(r.epoch)} filt={r.filt} files={len(files)}")
        for f in files:
            m=re.search(r"_(wfi\d\d)_",f); det=m.group(1)
            t=pq.read_table(f,columns=cols).to_pandas()
            t["exp"]=exp; t["epoch"]=int(r.epoch); t["filt"]=r.filt; t["det"]=det; t["mjd"]=float(r.mjd)
            # exposure suffix _000N order within visit
            t["ord"]=int(exp.rsplit("_",1)[1])
            rows.append(t)
    D=pd.concat(rows,ignore_index=True)
    return D
t0=time.time(); D=load_det(); say(f"total rows {len(D)} elapsed {time.time()-t0:.1f}s")
D["mag"]=31.4-2.5*np.log10(D["psf_flux"].astype(float).values)
D["magerr"]=1.0857*D["psf_flux_err"].astype(float).values/D["psf_flux"].astype(float).values
D["sn"]=D["psf_flux"].astype(float).values/D["psf_flux_err"].astype(float).values
D["edgepx"]=np.minimum(np.minimum(D["x_psf"].values,4088-D["x_psf"].values),np.minimum(D["y_psf"].values,4088-D["y_psf"].values))
say("x_psf range "+str((float(D.x_psf.min()),float(D.x_psf.max())))+" y "+str((float(D.y_psf.min()),float(D.y_psf.max()))))
keep=(D["sn"].values>=10)&(~D["is_extended"].astype(bool).values)&(D["psf_flags"].values==0)&(D["edgepx"].values>=20)&np.isfinite(D["mag"].values)
DK=D[keep].copy()
say(f"kept rows {len(DK)} frac image_flags!=0 {float((DK.image_flags.values!=0).mean()):.4f}")
DK.to_parquet(OUT+"/results/audit_kept.parquet",index=False)
# repeat-pair scatter: consecutive ord within (epoch,filt,det), match by sky position <0.5 arcsec
from scipy.spatial import cKDTree
def unit(ra,dec):
    rar=np.radians(ra); dr=np.radians(dec)
    return np.column_stack([np.cos(dr)*np.cos(rar),np.cos(dr)*np.sin(rar),np.sin(dr)])
pairs=[]
for (ep,fi,det),g in DK.groupby(["epoch","filt","det"]):
    for o1,o2 in [(1,2),(2,3),(3,4)]:
        a=g[g.ord==o1]; b=g[g.ord==o2]
        if len(a)<10 or len(b)<10: continue
        tr=cKDTree(unit(b.ra_psf.values,b.dec_psf.values))
        dch,idx=tr.query(unit(a.ra_psf.values,a.dec_psf.values),k=1)
        sep=dch*206264.80624709636
        m=sep<0.5
        if m.sum()==0: continue
        aa=a.values[m] if False else a.iloc[np.where(m)[0]]
        bb=b.iloc[idx[m]]
        pairs.append(pd.DataFrame(dict(epoch=ep,filt=fi,mag=0.5*(aa.mag.values+bb.mag.values),
            dmag=aa.mag.values-bb.mag.values,
            err=np.sqrt(aa.magerr.values**2+bb.magerr.values**2),sep=sep[m])))
P=pd.concat(pairs,ignore_index=True) if pairs else pd.DataFrame()
say(f"repeat pairs {len(P)}")
def robust_k(x):
    x=np.asarray(x); med=np.median(x); mad=np.median(np.abs(x-med))
    return med,1.4826*mad
krows=[]
for fi,g in P.groupby("filt"):
    z=g.dmag.values/g.err.values
    med,sig=robust_k(z)
    say(f"filt {fi} n={len(g)} z med={med:.3f} robust_sigma_z={sig:.3f}")
    for lo,hi in [(17,18),(18,20),(20,22),(22,24),(24,26),(26,28)]:
        gg=g[(g.mag>=lo)&(g.mag<hi)]
        if len(gg)>=50:
            med,sig=robust_k(gg.dmag.values/gg.err.values)
            krows.append(dict(filt=fi,lo=lo,hi=hi,n=len(gg),zmed=med,k=sig))
            say(f"  {fi} mag[{lo},{hi}) n={len(gg)} k={sig:.3f} zmed={med:.3f}")
pd.DataFrame(krows).to_csv(OUT+"/results/repeat_k.csv",index=False)
P.to_parquet(OUT+"/results/repeat_pairs.parquet",index=False)
# 1087 audit (metadata only)
meta=pq.ParquetFile(ROOT+"/work/pm/kepler1087/obj.parquet").metadata
say(f"1087 obj.parquet rows={meta.num_rows} cols={meta.schema.names}")
say(sel.groupby(["epoch","filt"])["mjd"].agg(["min","max"]).to_string())
open(OUT+"/audit.txt","w").write("\n".join(log)+"\n")
say("DONE")
