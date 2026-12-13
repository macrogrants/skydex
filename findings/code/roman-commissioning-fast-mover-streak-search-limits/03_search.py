import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
# usage: 03_search.py <prog 1020|1084>
import sys, glob, json, numpy as np, pandas as pd
prog=sys.argv[1]; W="work/muse_streaks"
slimdir="work/movers/cat/1020" if prog=="1020" else f"{W}/cat{prog}_slim"
expfile=f"{W}/exposures_{prog}_all.csv" if prog=="1020" else f"{W}/exposures_1084_subset.csv"
EX=pd.read_csv(expfile); exps=list(EX["exp"]); filtmap=dict(zip(EX.exp,EX.filt)); expmap={e:i for i,e in enumerate(exps)}
def medsig(a):
    a=a[np.isfinite(a)]
    if len(a)<5: return np.nan,np.nan
    med=np.median(a); sig=1.4826*np.median(np.abs(a-med)); return float(med),float(sig if sig>0 else np.nan)
def shape_pass(ell,semaj,semin,fwhm,ratio,loc):
    # loc: dict arrays per row of med/sig for ell,semaj,fwhm,ratio ; returns bool array
    ok=np.ones(len(ell),bool)
    ok&=np.isfinite(ell)&np.isfinite(semaj)&np.isfinite(semin)&np.isfinite(fwhm)&np.isfinite(ratio)
    ok&=ell>=(loc["ell_med"]+np.maximum(6*np.nan_to_num(loc["ell_sig"],nan=1.0),0.25))
    ok&=semaj>=(loc["semaj_med"]+6*np.nan_to_num(loc["semaj_sig"],nan=1.0))
    ok&=semaj>=0.35
    ok&=np.where(semin>0,semaj/np.where(semin>0,semin,np.nan)>=1.8,False)
    ok&=fwhm>=(loc["fwhm_med"]+4*np.nan_to_num(loc["fwhm_sig"],nan=1.0))
    ok&=ratio>=np.maximum(1.5,loc["ratio_med"]+5*np.nan_to_num(loc["ratio_sig"],nan=1.0))
    return ok
passers=[]; counts=[]; magbin_rows=[]; scr_counts=[]
rng=np.random.default_rng(20261212)
files=sorted(glob.glob(slimdir+"/*.parquet"))
print(prog,"files",len(files),"exposures",len(exps),flush=True)
for fi,f in enumerate(files):
    b=os.path.basename(f)[:-8]; exp=b.rsplit("_",1)[0]; filt=b.rsplit("_",1)[1].upper()
    if exp not in expmap: continue
    d=pd.read_parquet(f)
    pf=d["psf_flux"].values.astype(float); pe=d["psf_flux_err"].values.astype(float)
    sn=np.where(pe>0,pf/np.where(pe>0,pe,1),np.nan)
    mag=np.where(pf>0,31.4-2.5*np.log10(np.where(pf>0,pf,np.nan)),np.nan)
    aper08=d["aper08_flux"].values.astype(float); ratio=np.where(pf>0,aper08/np.where(pf>0,pf,np.nan),np.nan)
    mag08=np.where(aper08>0,31.4-2.5*np.log10(np.where(aper08>0,aper08,np.nan)),np.nan)
    det=d["det"].values.astype(int)
    locus_mask=(~d["is_extended"].values.astype(bool))&(sn>=30)&(mag>=18)&(mag<=22)&(d["nn_distance"].values>2)
    # per-det locus, fallback pooled
    pooled={k:medsig(v[locus_mask]) for k,v in dict(ell=d["ellipticity"].values.astype(float),semaj=d["semimajor"].values.astype(float),fwhm=d["fwhm"].values.astype(float),ratio=ratio).items()}
    loc={}
    for name,arr in dict(ell=d["ellipticity"].values.astype(float),semaj=d["semimajor"].values.astype(float),fwhm=d["fwhm"].values.astype(float),ratio=ratio).items():
        med=np.full(len(d),pooled[name][0]); sig=np.full(len(d),pooled[name][1]); src=np.full(len(d),"pooled",dtype=object)
        for dv in np.unique(det):
            m=locus_mask&(det==dv)
            if m.sum()>=30:
                md,sg=medsig(arr[m]); med[det==dv]=md; sig[det==dv]=sg; src[det==dv]="det"
        loc[name+"_med"]=med; loc[name+"_sig"]=sig; loc[name+"_src"]=src
    edge=(d["x_psf"].values>=30)&(d["x_psf"].values<=4058)&(d["y_psf"].values>=30)&(d["y_psf"].values<=4058)
    basic=(pf>0)&(sn>=5)&(d["det_significance"].values>=5)&(d["nn_distance"].values>=1.5)&edge
    cand_mag=(mag>=19.0)&(mag<=28.0)&(mag08<=28.5)
    sp=shape_pass(d["ellipticity"].values.astype(float),d["semimajor"].values.astype(float),d["semiminor"].values.astype(float),d["fwhm"].values.astype(float),ratio,loc)
    mpass=basic&cand_mag&sp
    # stellar control: locus rows passing shape (bright point-like)
    stell=locus_mask&sp
    bright=(mag<19.0)&(sn>=30)&sp
    # magbin pass rates (basic rows)
    for lo,hi in [(0,19),(19,21),(21,23),(23,25),(25,28.01)]:
        mm=basic&(mag>=lo)&(mag<hi)
        magbin_rows.append(dict(prog=prog,exp=exp,detbin="all",maglo=lo,maghi=hi,n_basic=int(mm.sum()),n_shapepass=int((mm&sp).sum()),n_locus=int((mm&locus_mask).sum())))
    counts.append(dict(prog=prog,exp=exp,filt=filt,n_slim=len(d),n_locus=int(locus_mask.sum()),n_basic=int(basic.sum()),n_candmag=int((basic&cand_mag).sum()),n_pass=int(mpass.sum()),n_stellar_shapepass=int(stell.sum()),n_bright_shapepass=int(bright.sum()),locus_pooled_ell_med=pooled["ell"][0],locus_pooled_semaj_med=pooled["semaj"][0],locus_pooled_fwhm_med=pooled["fwhm"][0]))
    # scramble control (20): permute shape tuple within det x magbin among basic&cand_mag rows
    base_idx=np.where(basic&cand_mag)[0]
    if len(base_idx)>10:
        shape_cols=dict(ell=d["ellipticity"].values.astype(float),semaj=d["semimajor"].values.astype(float),semin=d["semiminor"].values.astype(float),fwhm=d["fwhm"].values.astype(float),ratio=ratio)
        mb=np.clip(((mag[base_idx]-19)//2).astype(int),0,4)
        groups={}
        for j,idx in enumerate(base_idx): groups.setdefault((int(det[idx]),int(mb[j])),[]).append(j)
        glist=[np.array(v) for v in groups.values() if len(v)>=2]
        for s in range(20):
            donor=np.arange(len(base_idx))
            for g in glist: donor[g]=g[rng.permutation(len(g))]
            di=base_idx[donor]
            sp_s=shape_pass(shape_cols["ell"][di],shape_cols["semaj"][di],shape_cols["semin"][di],shape_cols["fwhm"][di],shape_cols["ratio"][di],{k:(v[base_idx] if isinstance(v,np.ndarray) else v) for k,v in loc.items()})
            scr_counts.append(dict(prog=prog,exp=exp,seed=s+1,n_scramble_pass=int(sp_s.sum())))
    if mpass.any():
        sub=d.loc[mpass,["x_psf","y_psf","ra_psf","dec_psf","semimajor","semiminor","fwhm","ellipticity","sharpness","nn_distance","is_extended","psf_flux","aper08_flux","det","image_flags","psf_flags"]].copy()
        sub["prog"]=prog; sub["exp"]=exp; sub["filt"]=filt; sub["eidx"]=expmap[exp]
        sub["mag_psf"]=mag[mpass]; sub["mag_aper08"]=mag08[mpass]; sub["sn_psf"]=sn[mpass]; sub["aper_ratio"]=ratio[mpass]
        sub["z_ell"]=(sub["ellipticity"].values-loc["ell_med"][mpass])/loc["ell_sig"][mpass]
        sub["z_semaj"]=(sub["semimajor"].values-loc["semaj_med"][mpass])/loc["semaj_sig"][mpass]
        sub["score"]=np.nan_to_num(sub["z_ell"].values)+np.nan_to_num(sub["z_semaj"].values)
        sub["locus_src"]=loc["ell_src"][mpass]
        passers.append(sub)
    if fi%50==0: print(fi,exp,"pass",int(mpass.sum()),"cum",sum(len(p) for p in passers),flush=True)
P=pd.concat(passers,ignore_index=True) if passers else pd.DataFrame()
P.to_parquet(f"{W}/{prog}_passers.parquet",index=False)
pd.DataFrame(counts).to_csv(f"{W}/{prog}_counts.csv",index=False)
pd.DataFrame(magbin_rows).to_csv(f"{W}/{prog}_magbin.csv",index=False)
pd.DataFrame(scr_counts).to_csv(f"{W}/{prog}_scramble.csv",index=False)
print(prog,"passers",len(P),"files",len(counts))
if len(counts):
    C=pd.DataFrame(counts); print(C[["n_slim","n_locus","n_basic","n_pass","n_stellar_shapepass","n_bright_shapepass"]].sum().to_string())
