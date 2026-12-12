import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
from scipy.signal import fftconvolve
from scipy.spatial import cKDTree
EXP="r0101801003001001001_0001"; B="https://stpubdata.s3.amazonaws.com/roman/public/1018/"
H={"User-Agent":"sky-search-agent (public research)"}; OUT="work/muse_crowding"
edges=np.array(json.load(open(OUT+"/crowding_meta.json"))["N30_edges_sourceweighted"][1:-1])
def get(key,dest):
    with requests.get(B+key,headers=H,timeout=900,stream=True) as r:
        r.raise_for_status()
        with open(dest,"wb") as f:
            for ch in r.iter_content(1<<20): f.write(ch)
    return dest
frames=[]
for DET in ["wfi07","wfi15","wfi01"]:
    m=pd.read_csv(OUT+"/pixel_measurements_"+DET+".csv"); pos=pd.read_csv(OUT+"/pixel_positions_"+DET+".csv")
    catd=OUT+"/tmpdir/"+EXP+"_"+DET+"_cat.parquet"; get("L4/"+EXP+"_"+DET+"_f146_cat.parquet",catd)
    cat=pd.read_parquet(catd,columns=["x_psf","y_psf","psf_flux","psf_flux_err","sharpness"]); os.remove(catd)
    ok=np.isfinite(cat.x_psf.values)&np.isfinite(cat.y_psf.values)&(cat.psf_flux_err.values>0)
    cat=cat[ok].reset_index(drop=True); mag=31.4-2.5*np.log10(np.clip(cat.psf_flux.values,1e-9,None)); snr=cat.psf_flux.values/cat.psf_flux_err.values
    cut=(snr>=10)&(mag<=22.5)&(cat.sharpness.values>=0.35)&(cat.sharpness.values<=1.10)
    xs=cat.x_psf.values[cut]; ys=cat.y_psf.values[cut]; print(DET,"cut-equivalent",int(cut.sum()),"of",len(cat),flush=True)
    cell=30/0.11/10.0; gw=int(4088/cell)+2; gh=int(4088/cell)+2
    grid=np.zeros((gh,gw),dtype=np.float32); np.add.at(grid,(np.clip((ys/cell).astype(int),0,gh-1),np.clip((xs/cell).astype(int),0,gw-1)),1.0)
    ky,kx=np.mgrid[-10:11,-10:11]; kern=((kx**2+ky**2)<=100).astype(np.float32); dens=fftconvolve(grid,kern,mode="same"); del grid
    cell2=2/0.11; gw2=int(4088/cell2)+2; gh2=int(4088/cell2)+2
    grid2=np.zeros((gh2,gw2),dtype=np.float32); np.add.at(grid2,(np.clip((ys/cell2).astype(int),0,gh2-1),np.clip((xs/cell2).astype(int),0,gw2-1)),1.0)
    r2=int(np.ceil(2/0.11/cell2)); ky2,kx2=np.mgrid[-r2:r2+1,-r2:r2+1]; kern2=((kx2**2+ky2**2)<=r2**2).astype(np.float32); dens2=fftconvolve(grid2,kern2,mode="same"); del grid2
    px=pos.x.values; py=pos.y.values
    N30c=dens[np.clip((py/cell).astype(int),0,gh-1),np.clip((px/cell).astype(int),0,gw-1)]
    N2=dens2[np.clip((py/cell2).astype(int),0,gh2-1),np.clip((px/cell2).astype(int),0,gw2-1)]
    tree=cKDTree(np.c_[xs,ys]); dd,_=tree.query(np.c_[px,py],k=1,workers=1); nn_pix=dd*0.11
    pos2=pos.copy(); pos2["det"]=DET; pos2["N30_cut"]=N30c; pos2["q_cut"]=np.clip(np.digitize(N30c,edges),0,4); pos2["N2_cut"]=N2; pos2["nn_arcsec"]=nn_pix
    # merge measurements with pos2 via x,y rounding
    m["xr"]=m.x.round(6); pos2["xr"]=pos2.x.round(6)
    mm=m.merge(pos2[["xr","det","N30_cut","q_cut","N2_cut","nn_arcsec"]],on=["xr","det"],how="left")
    print(DET,"merged",len(mm),"nan q",int(mm.q_cut.isna().sum()),"q_cut counts",np.bincount(mm.q_cut.dropna().astype(int),minlength=5).tolist(),flush=True)
    frames.append(mm)
d=pd.concat(frames,ignore_index=True); d.to_csv(OUT+"/pixel_measurements_all.csv",index=False)
def rec(df):
    return (df.snr.values>=5)&(df.offset_pix.values<=1.42)
def rec10(df):
    return (df.snr.values>=10)&(df.offset_pix.values<=1.42)
d["rec5"]=rec(d); d["rec10"]=rec10(d)
rows=[]
for (mag,q),g in d[d.kind=="real"].groupby(["mag_true","q_cut"]):
    g5=g.rec5.values; g10=g.rec10.values
    rows.append(dict(mag_true=mag,q=int(q),n=len(g),frac5=float(g5.mean()),frac5_err=float(np.sqrt(g5.mean()*(1-g5.mean())/max(len(g),1))),frac10=float(g10.mean()),med_ratio=float(np.nanmedian(g.ratio.values)),med_snr=float(np.nanmedian(g.snr.values))))
tab=pd.DataFrame(rows); tab.to_csv(OUT+"/pixel_recovery_by_mag_qcut.csv",index=False)
print(tab.to_string(index=False))
print("\nBy mag pooled:")
print(d[d.kind=="real"].groupby("mag_true").agg(n=("rec5","size"),frac5=("rec5","mean"),frac10=("rec10","mean"),med_ratio=("ratio","median")).to_string())
print("\nBy q_cut pooled (all mags):")
print(d[d.kind=="real"].groupby("q_cut").agg(n=("rec5","size"),frac5=("rec5","mean"),frac10=("rec10","mean")).to_string())
print("\nBy nn<1.1 vs >=1.1, mag 22.5:")
sub=d[(d.kind=="real")&(d.mag_true==22.5)]; print(sub.groupby(sub.nn_arcsec<1.1).agg(n=("rec5","size"),frac5=("rec5","mean"),frac10=("rec10","mean"),med_ratio=("ratio","median")).to_string())
print("\nControls:")
for kind in ["blank","inv"]:
    g=d[d.kind==kind]; print(kind,"n",len(g),"rec5(signed)",float(g.rec5.mean()),"absSNR>=5&flux<0",float(((g.snr.abs()>=5)&(g.flux_counts<0)).mean()),"rec10",float(g.rec10.mean()))
    print(g.groupby("q_cut").agg(n=("rec5","size"),frac5=("rec5","mean")).to_string())
