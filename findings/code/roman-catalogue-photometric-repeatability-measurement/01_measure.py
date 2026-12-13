import os
os.environ.setdefault("OMP_NUM_THREADS","1")
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1")
os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd, pyarrow.parquet as pq
OUT="work/muse_photrepeat/results"
os.makedirs(OUT, exist_ok=True)
EDGES=[15,16,17,18,20,22,24,26,28]
LABELS=["15-16","16-17","17-18","18-20","20-22","22-24","24-26","26-28"]
def magbin(mag):
    i=np.digitize(mag, EDGES)-1
    out=np.full(len(mag), "", dtype=object)
    ok=(i>=0)&(i<len(LABELS))
    out[ok]=[LABELS[j] for j in i[ok]]
    return out
def robust_sigma(z):
    z=np.asarray(z,dtype=float); z=z[np.isfinite(z)]
    if len(z)<10: return np.nan
    med=np.median(z)
    return 1.4826*np.median(np.abs(z-med))
def summarize(pairs, keys):
    rows=[]
    if len(pairs)==0: return pd.DataFrame()
    for name,g in pairs.groupby(keys, observed=True, dropna=False):
        if not isinstance(name, tuple): name=(name,)
        r={k:v for k,v in zip(keys,name)}
        for col in ["z_raw","z_corr"]:
            z=g[col].values.astype(float)
            r["n_"+col]=int(np.isfinite(z).sum())
            r["med_"+col]=float(np.median(z)) if len(z) else np.nan
            r["robust_"+col]=float(robust_sigma(z))
            r["rms_"+col]=float(np.sqrt(np.mean(z*z))) if len(z) else np.nan
            r["frac_gt3_"+col]=float((np.abs(z)>3).mean()) if len(z) else np.nan
            r["frac_gt5_"+col]=float((np.abs(z)>5).mean()) if len(z) else np.nan
        r["n_pairs"]=int(len(g)); r["n_stars"]=int(g["lab"].nunique()) if "lab" in g else np.nan
        if "fe1" in g: r["med_fe"]=float(np.median((g.fe1.values.astype(float)+g.fe2.values.astype(float))/2))
        rows.append(r)
    return pd.DataFrame(rows)
lines=[]
def log(s): lines.append(str(s)); print(s, flush=True)

def measure_pandas(prog, path):
    cols=["lab","ie","det","filt","epoch","psf_flux","psf_flux_err","is_extended","psf_flags","image_flags","edge"]
    t=pq.read_table(path, columns=cols).to_pandas()
    n0=len(t)
    flux=t.psf_flux.values.astype(float); err=t.psf_flux_err.values.astype(float)
    sn=flux/np.where(err>0,err,np.nan)
    keep=np.isfinite(sn)&(sn>=10)&(flux>0)&(err>0)&(~t.is_extended.values.astype(bool))&(t.psf_flags.values==0)&(t.edge.values>=20.0)
    log("%s rows=%d kept=%d frac=%.4f imageflag_kept=%.4f" % (prog,n0,int(keep.sum()),keep.mean(),float((t.image_flags.values[keep]!=0).mean())))
    df=t.loc[keep, ["lab","ie","det","filt","epoch","psf_flags","image_flags"]].copy()
    df["flux"]=flux[keep]; df["err"]=err[keep]
    del t
    df=df.sort_values(["epoch","filt","det","lab","ie"], kind="mergesort").reset_index(drop=True)
    gkeys=["epoch","filt","det","lab"]
    grp=df.groupby(gkeys, observed=True, sort=False)
    df["group_med"]=grp["flux"].transform("median")
    df["gsize"]=grp["flux"].transform("size")
    sub=df[df.gsize>=2].copy()
    sub["logr"]=np.log10(sub.flux.values/sub.group_med.values)
    off=sub.groupby(["ie","det"], observed=True)["logr"].median()
    log("%s offsets_cells=%d median_abs_offset_mag=%.5f p90=%.5f" % (prog, len(off), float(np.median(np.abs(off.values))*2.5), float(np.quantile(np.abs(off.values),0.9)*2.5)))
    offd={(int(a),int(b)):float(v) for (a,b),v in off.items()}
    df["off"]=df.apply(lambda r: offd.get((int(r.ie),int(r.det)),0.0), axis=1) if False else [offd.get((int(a),int(b)),0.0) for a,b in zip(df.ie.values, df.det.values)]
    df["fcorr"]=df.flux.values/(10**df.off.values)
    # group chi2 (offset-corrected)
    gc=df[df.gsize>=2].copy()
    gc["w"]=1.0/gc.err.values**2; gc["wx"]=gc.w.values*gc.fcorr.values; gc["wx2"]=gc.w.values*gc.fcorr.values**2
    agg=gc.groupby(gkeys, observed=True).agg(n=("flux","size"), sw=("w","sum"), swx=("wx","sum"), swx2=("wx2","sum"), gmed=("group_med","first")).reset_index()
    agg=agg[agg.n>=2].copy()
    agg["chi2"]=agg.swx2.values-(agg.swx.values**2)/agg.sw.values
    agg["dof"]=agg.n.values-1
    agg["mag"]=31.4-2.5*np.log10(agg.gmed.values)
    agg["magbin"]=magbin(agg.mag.values); agg["prog"]=prog
    agg=agg[agg.magbin!=""]
    agg["chi2dof"]=agg.chi2.values/agg.dof.values
    chi_rows=[]
    for mb,g in agg.groupby("magbin", observed=True):
        chi_rows.append(dict(prog=prog,magbin=mb,n_groups=int(len(g)),n_stars=int(g.lab.nunique()),
            pooled_sqrt_chi2dof=float(np.sqrt(g.chi2.sum()/g.dof.sum())),
            median_chi2dof=float(np.median(g.chi2dof.values)),
            frac_chi2dof_gt2=float((g.chi2dof.values>2).mean()), frac_chi2dof_gt3=float((g.chi2dof.values>3).mean()),
            frac_chi2dof_gt5=float((g.chi2dof.values>5).mean()), sum_chi2=float(g.chi2.sum()), sum_dof=float(g.dof.sum())))
    chi=pd.DataFrame(chi_rows)
    # consecutive pairs
    gid=df.groupby(gkeys, observed=True, sort=False).ngroup().values
    same=(gid[1:]==gid[:-1])&(df.ie.values[1:]!=df.ie.values[:-1])
    idx=np.where(same)[0]
    log("%s pairs=%d" % (prog, len(idx)))
    pairs=pd.DataFrame({
        "prog":prog, "epoch":df.epoch.values[idx], "filt":df.filt.values[idx], "det":df.det.values[idx].astype(int),
        "lab":df.lab.values[idx], "ie1":df.ie.values[idx], "ie2":df.ie.values[idx+1],
        "f1":df.flux.values[idx], "f2":df.flux.values[idx+1], "e1":df.err.values[idx], "e2":df.err.values[idx+1],
        "f1c":df.fcorr.values[idx], "f2c":df.fcorr.values[idx+1],
        "gmed":df.group_med.values[idx], "mag":31.4-2.5*np.log10(df.group_med.values[idx])})
    pairs["magbin"]=magbin(pairs.mag.values)
    pairs=pairs[pairs.magbin!=""].reset_index(drop=True)
    pairs["z_raw"]=(pairs.f1.values-pairs.f2.values)/np.sqrt(pairs.e1.values**2+pairs.e2.values**2)
    pairs["z_corr"]=(pairs.f1c.values-pairs.f2c.values)/np.sqrt(pairs.e1.values**2+pairs.e2.values**2)
    pairs["fe1"]=pairs.e1.values/pairs.f1.values; pairs["fe2"]=pairs.e2.values/pairs.f2.values
    pairs["r1"]=pairs.f1c.values/pairs.gmed.values-1.0; pairs["r2"]=pairs.f2c.values/pairs.gmed.values-1.0
    return pairs, chi, float(np.median(np.abs(off.values))*2.5)

def measure_1018():
    allpairs=[]; allchi=[]
    for detname,detnum in [("wfi01",1),("wfi02",2),("wfi03",3),("wfi04",4)]:
        for d in [0,1]:
            base="work/lmc/lc/%s_d%d" % (detname,d)
            ref=pq.read_table(base+"_ref.parquet").to_pandas()
            nref=len(ref)
            ext=np.zeros(nref,bool)
            if "is_extended" in ref: ext=ref.is_extended.values.astype(bool)
            edgeok=np.ones(nref,bool)
            if "x_psf" in ref and "y_psf" in ref:
                edgeok=(ref.x_psf.values>=20)&(ref.x_psf.values<=4068)&(ref.y_psf.values>=20)&(ref.y_psf.values<=4068)
            sids=np.where((np.arange(nref)%20==0)&(~ext)&edgeok)[0]
            psf=np.load(base+"_psf.npy", mmap_mode="r")[sids,:].astype(float)
            err=np.load(base+"_err.npy", mmap_mode="r")[sids,:].astype(float)
            pflag=np.load(base+"_pflag.npy", mmap_mode="r")[sids,:]
            ok=np.isfinite(psf)&(psf>0)&(err>0)&(err<6e4)&(pflag==0)&((psf/np.where(err>0,err,np.nan))>=10)
            log("1018 %s d%d stars_sub=%d kept_det=%d frac=%.4f" % (detname,d,len(sids),int(ok.sum()),float(ok.mean())))
            psfo=np.where(ok,psf,np.nan)
            with np.errstate(all="ignore"):
                star_med=np.nanmedian(psfo,axis=1)
            cnt=ok.sum(axis=1)
            valid=np.isfinite(star_med)&(star_med>0)&(cnt>=2)
            logr=np.where(ok&(cnt>=2)[:,None], np.log10(np.where(ok,psf,1.0)/np.where(valid,star_med,1.0)[:,None]), np.nan)
            with np.errstate(all="ignore"):
                off=np.nanmedian(logr,axis=0)
            off=np.where(np.isfinite(off),off,0.0)
            log("1018 %s d%d offset_median_abs_mag=%.5f" % (detname,d,float(np.median(np.abs(off))*2.5)))
            fcorr=np.where(ok, psf/(10**off[None,:]), np.nan)
            both=ok[:,:-1]&ok[:,1:]&valid[:,None]
            ii,jj=np.where(both)
            mags=31.4-2.5*np.log10(star_med[ii])
            pairs=pd.DataFrame({"prog":"1018","epoch":d,"filt":"f146","det":detnum,"lab":sids[ii],
                "ie1":jj,"ie2":jj+1,"f1":psf[ii,jj],"f2":psf[ii,jj+1],"e1":err[ii,jj],"e2":err[ii,jj+1],
                "f1c":fcorr[ii,jj],"f2c":fcorr[ii,jj+1],"gmed":star_med[ii],"mag":mags})
            pairs["magbin"]=magbin(pairs.mag.values); pairs=pairs[pairs.magbin!=""].reset_index(drop=True)
            pairs["z_raw"]=(pairs.f1.values-pairs.f2.values)/np.sqrt(pairs.e1.values**2+pairs.e2.values**2)
            pairs["z_corr"]=(pairs.f1c.values-pairs.f2c.values)/np.sqrt(pairs.e1.values**2+pairs.e2.values**2)
            pairs["fe1"]=pairs.e1.values/pairs.f1.values; pairs["fe2"]=pairs.e2.values/pairs.f2.values
            pairs["r1"]=pairs.f1c.values/pairs.gmed.values-1.0; pairs["r2"]=pairs.f2c.values/pairs.gmed.values-1.0
            allpairs.append(pairs)
            # group chi2 per star
            w=np.where(ok,1.0/np.where(err>0,err,np.nan)**2,0.0)
            fc=np.where(ok,fcorr,0.0)
            sw=w.sum(axis=1); swx=(w*fc).sum(axis=1); swx2=(w*fc*fc).sum(axis=1)
            chi2=swx2-swx**2/np.where(sw>0,sw,np.nan); dof=cnt-1
            mchi=valid&(dof>=1)
            mvals=31.4-2.5*np.log10(star_med[mchi]); mb=magbin(mvals)
            cdf=pd.DataFrame({"prog":"1018","magbin":mb,"lab":sids[mchi],"chi2":chi2[mchi],"dof":dof[mchi]})
            cdf=cdf[cdf.magbin!=""]; cdf["chi2dof"]=cdf.chi2.values/cdf.dof.values
            for mbname,g in cdf.groupby("magbin", observed=True):
                allchi.append(dict(prog="1018",magbin=mbname,n_groups=int(len(g)),n_stars=int(g.lab.nunique()),
                    pooled_sqrt_chi2dof=float(np.sqrt(g.chi2.sum()/g.dof.sum())), median_chi2dof=float(np.median(g.chi2dof.values)),
                    frac_chi2dof_gt2=float((g.chi2dof.values>2).mean()), frac_chi2dof_gt3=float((g.chi2dof.values>3).mean()), frac_chi2dof_gt5=float((g.chi2dof.values>5).mean()), sum_chi2=float(g.chi2.sum()), sum_dof=float(g.dof.sum())))
            del psf,err,pflag,psfo,fcorr,pairs
    return pd.concat(allpairs,ignore_index=True), pd.DataFrame(allchi)

allpairs=[]; allchi=[]; offinfo=[]
for prog,path in [("1062","work/ucd/edfs1062/det.parquet"),("1084","work/ucd/p1084_p00/det.parquet")]:
    p,c,o=measure_pandas(prog,path); allpairs.append(p); allchi.append(c); offinfo.append((prog,o))
p18,c18=measure_1018(); allpairs.append(p18); allchi.append(c18)
pairs=pd.concat(allpairs,ignore_index=True)
log("TOTAL pairs=%d by_prog=%s" % (len(pairs), pairs.groupby("prog").size().to_dict()))
# tables
summarize(pairs,["prog","magbin"]).to_csv(OUT+"/pairs_by_prog_mag.csv",index=False)
summarize(pairs,["prog","filt"]).to_csv(OUT+"/pairs_by_prog_filter.csv",index=False)
summarize(pairs,["prog","det"]).to_csv(OUT+"/pairs_by_prog_det.csv",index=False)
summarize(pairs,["prog","magbin","filt"]).to_csv(OUT+"/pairs_by_prog_mag_filt.csv",index=False)
summarize(pairs,["magbin"]).to_csv(OUT+"/pairs_by_mag.csv",index=False)
summarize(pairs,["filt"]).to_csv(OUT+"/pairs_by_filter.csv",index=False)
chi=pd.concat(allchi,ignore_index=True)
# merge 1018 chi rows by magbin (sum) - recompute pooled from rows weighted approx: keep per-det rows plus pooled recomputed in summary script; here save raw rows
chi.to_csv(OUT+"/group_chi2_by_prog_mag_rawrows.csv",index=False)
# controls: coarse mag bins
def coarse(m):
    return np.where(m<17,"<17",np.where(m<20,"17-20",np.where(m<22,"20-22",np.where(m<24,"22-24",np.where(m<26,"24-26","26-28")))))
pairs["coarse"]=coarse(pairs.mag.values)
rng=np.random.default_rng(20261213)
ctrl=[]
# wrong-star scramble within prog,epoch,filt,det x 0.1mag bin
fine=np.floor(pairs.mag.values*10).astype(int)
pairs["_fine"]=fine
pairs["z_wrong"]=np.nan
for name,gidx in pairs.groupby(["prog","epoch","filt","det","_fine"], observed=True).indices.items():
    if len(gidx)<2: continue
    perm=rng.permutation(gidx)
    z=(pairs.f1c.values[gidx]-pairs.f2c.values[perm])/np.sqrt(pairs.e1.values[gidx]**2+pairs.e2.values[perm]**2)
    pairs.loc[gidx,"z_wrong"]=z
# residual scramble within prog x coarse (permute r2)
pairs["z_rscr"]=np.nan
for name,gidx in pairs.groupby(["prog","coarse"], observed=True).indices.items():
    perm=rng.permutation(gidx)
    denom=np.sqrt(pairs.fe1.values[gidx]**2+pairs.fe2.values[gidx]**2)
    pairs.loc[gidx,"z_rscr"]=(pairs.r1.values[gidx]-pairs.r2.values[perm])/denom
for (prog,co),g in pairs.groupby(["prog","coarse"], observed=True):
    for cname,col in [("wrong_star_scramble","z_wrong"),("residual_scramble","z_rscr"),("real_corr","z_corr")]:
        z=g[col].values.astype(float); z=z[np.isfinite(z)]
        ctrl.append(dict(control=cname,prog=prog,coarse=co,n=int(len(z)),robust_sigma=float(robust_sigma(z)),rms=float(np.sqrt(np.mean(z*z))) if len(z) else np.nan,frac_gt5=float((np.abs(z)>5).mean()) if len(z) else np.nan))
# split-half by lab parity, prog x magbin (primary >=17)
for (prog,mb),g in pairs[pairs.mag>=17].groupby(["prog","magbin"], observed=True):
    for half in [0,1]:
        par=((g.lab.values//20)%2) if prog=="1018" else (g.lab.values%2)
        gg=g[par==half]; z=gg.z_corr.values.astype(float)
        ctrl.append(dict(control="split_half_%d"%half,prog=prog,coarse=mb,n=int(len(z)),robust_sigma=float(robust_sigma(z)),rms=float(np.sqrt(np.mean(z*z))) if len(z) else np.nan,frac_gt5=float((np.abs(z)>5).mean()) if len(z) else np.nan))
pd.DataFrame(ctrl).to_csv(OUT+"/controls.csv",index=False)
# save a light pair subsample for summary-stage chi2 pooled recomputation? not needed; save counts
pairs.groupby(["prog","magbin"],observed=True).size().to_csv(OUT+"/pair_counts.csv")
open(OUT+"/measure_summary.txt","w").write(chr(10).join(lines)+chr(10)+"offsets_median_abs_mag="+str(offinfo)+chr(10))
print("DONE measure pairs",len(pairs))
