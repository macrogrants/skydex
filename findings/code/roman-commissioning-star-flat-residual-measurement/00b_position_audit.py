import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(k,"1")
import numpy as np, pandas as pd

def load(p, is1049):
    cols=["lab","ie","det","filt","epoch","x_psf","y_psf","sn","is_extended","psf_flags","edge"]
    cols += ["mag"] if is1049 else ["psf_flux","psf_flux_err"]
    df=pd.read_parquet(p, columns=cols)
    n0=len(df)
    df=df[(df.sn>=20)&(~df.is_extended)&(df.psf_flags==0)&(df.edge>=20)&(df.x_psf>=0)&(df.x_psf<4088)&(df.y_psf>=0)&(df.y_psf<4088)]
    if not is1049:
        df=df[(df.psf_flux>0)]
        df=df.assign(mag=31.4-2.5*np.log10(df.psf_flux.astype(float)))
    print(f"\n{p} rows {n0} kept_cuts_noMag {len(df)} frac {len(df)/max(n0,1):.4f}")
    print("epochs",sorted(df.epoch.unique().tolist()),"filts",sorted(df.filt.astype(str).unique().tolist()),"ndet",df.det.nunique(),"nexp_ie",df.ie.nunique())
    # median mag per star filt pooled all epochs (for audit counts only, no offsets)
    # group spreads per prog-epoch-filt-lab
    df=df.copy()
    df["filt"]=df.filt.astype(str)
    df["xb4"]=(df.x_psf//1022).astype(int); df["yb4"]=(df.y_psf//1022).astype(int)
    df["xb8"]=(df.x_psf//511).astype(int); df["yb8"]=(df.y_psf//511).astype(int)
    df["bin4"]=df.xb4*10+df.yb4; df["bin8"]=df.xb8*10+df.yb8
    g=df.groupby(["epoch","filt","lab"],observed=True)
    stats=pd.DataFrame({
        "n":g.size(),
        "ndet":g.det.nunique(),
        "xrange":g.x_psf.max()-g.x_psf.min(),
        "yrange":g.y_psf.max()-g.y_psf.min(),
        "nbin4":g.bin4.nunique(),
        "nbin8":g.bin8.nunique(),
    }).reset_index()
    for minn in (2,3,4):
        s=stats[stats.n>=minn]
        print(f" groups n>={minn}: {len(s)}  frac_nDet>1 {(s.ndet>1).mean():.4f} frac_bin4>1 {(s.nbin4>1).mean():.4f} frac_bin8>1 {(s.nbin8>1).mean():.4f} frac_bothRange>512 {((s.xrange>512)&(s.yrange>512)).mean():.4f}")
        if len(s):
            print("  xrange quantiles", np.round(np.quantile(s.xrange,[0,.25,.5,.75,.9,.99]),1), "yrange", np.round(np.quantile(s.yrange,[0,.25,.5,.75,.9,.99]),1))
    # per epoch/filt summary n>=3
    s3=stats[stats.n>=3]
    summ=s3.groupby(["epoch","filt"]).agg(ngroups=("lab","size"),frac_det=("ndet",lambda x:(x>1).mean()),frac_bin8=("nbin8",lambda x:(x>1).mean()),med_xrange=("xrange","median"),med_yrange=("yrange","median")).reset_index()
    print(summ.to_string(index=False))
    # detections per det-bin8 per filt pooled
    c=df.groupby(["filt","det","bin8"]).size()
    print("det-bin8 cell counts per filt: median", c.groupby(level=0).median().to_dict(), "min_nonzero median?", )
    print(c.groupby(level=0).describe()[["count","mean","50%","min","max"]].to_string())
    return df,stats

for prog,p,is1049 in [(1049,"work/pm/cosmos/roman_det.parquet",True),(1062,"work/ucd/edfs1062/det.parquet",False),(1084,"work/ucd/p1084_p00/det.parquet",False)]:
    print("\n######## PROG",prog)
    load(p,is1049)
