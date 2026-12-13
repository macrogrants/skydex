import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd, pyarrow.parquet as pq, glob
from scipy.spatial import cKDTree
def mag(f): return 31.4-2.5*np.log10(f)
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
# blackbody monochromatic AB colours (f_nu), pivots approx um
piv={"f062":0.620,"f087":0.867,"f106":1.062,"f129":1.293,"f158":1.581,"f184":1.842}
def bb_col(T):
    out={}
    def bnu(lam):
        nu=2.99792458e14/lam  # lam um -> nu THz scaled; ratio only
        # h nu / kT : nu in Hz = c/(lam*1e-6)
        nu_hz=2.99792458e8/(lam*1e-6); x=6.62607015e-34*nu_hz/(1.380649e-23*T)
        return nu_hz**3/(np.exp(x)-1.0)
    base=bnu(piv["f158"])
    for k,v in piv.items(): out[k]=-2.5*np.log10(bnu(v)/base)
    return out
print("BLACKBODY colours vs f158 (monochromatic AB, no filter integration, stated approx)")
for T in (3000,3500,4000,4500,5000,6000,8000,10000,1200):
    if T==1200: continue
    c=bb_col(T); print(f"T={T} "+" ".join(f"{k}-{c[k]:+.2f}" for k in piv if k!="f158"))
for prog, filts in [(1062,["f062","f087","f106","f129","f158","f184"]),(1084,["f087","f106","f129","f158","f184"])]:
    files=sorted(glob.glob(f"work/highz/master/{prog}_*.parquet"))
    cols=["ra","dec","cell"]+[f"{p}_{f}" for f in filts for p in ("psf","f2","e2","ext","flag","ndet","ncov","snmax","r50")]
    names=pq.ParquetFile(files[0]).schema_arrow.names; cols=[c for c in cols if c in names]
    d=pd.concat([pq.read_table(fn,columns=cols).to_pandas() for fn in files],ignore_index=True)
    for f in filts:
        d[f"m_{f}"]=mag(d[f"psf_{f}"].values); d[f"sn_{f}"]=d[f"f2_{f}"].values/d[f"e2_{f}"].values
    d.to_parquet(f"work/muse_wdcool/results/calib_{prog}.parquet",index=False)
    print(f"=== {prog} rows={len(d)} cells={d.cell.nunique()} ra {d.ra.min():.2f}-{d.ra.max():.2f} dec {d.dec.min():.2f}..{d.dec.max():.2f}",flush=True)
    # bright stellar locus by mag bin (NO colour cut)
    for lo,hi in [(18,20),(20,22),(22,24),(24,26)]:
        m=(d.m_f158>=lo)&(d.m_f158<hi)&(d.ext_f158<0.2)&(d.sn_f158>=10)
        for f in filts:
            if f!="f158": m&=np.isfinite(d[f"m_{f}"].values)&(d[f"sn_{f}"].values>=10)&(d[f"psf_{f}"].values>0)
        s=d[m]
        if len(s)<20: print(prog,lo,hi,"n",len(s)); continue
        print(f"{prog} locus m158 {lo}-{hi} n={len(s)}")
        for f in filts:
            if f=="f158": continue
            c=s[f"m_{f}"]-s.m_f158
            print(f"  {f}-f158 q01/05/25/50/75/95/99={np.round(np.quantile(c,[.01,.05,.25,.5,.75,.95,.99]),2)}")
    # Gaia subsets matched PM-propagated
    g=pd.read_csv(f"work/muse_gaiaorphans/gaia/gaia_{prog}.csv")
    g["bp_rp"]=g.phot_bp_mean_mag-g.phot_rp_mean_mag
    with np.errstate(invalid="ignore",divide="ignore"): g["MG"]=g.phot_g_mean_mag+5*np.log10(g.parallax/1000.0)+5
    g["snr_plx"]=g.parallax/g.parallax_error
    dt=10.8
    g["ra26"]=g.ra+(np.nan_to_num(g.pmra.values)*dt/3.6e6)/np.cos(np.radians(g.dec.values)); g["dec26"]=g.dec+np.nan_to_num(g.pmdec.values)*dt/3.6e6
    dd=d[np.isfinite(d.m_f158.values)].reset_index(drop=True)
    tree=cKDTree(sph(dd.ra.values,dd.dec.values))
    def matched(sub,label):
        dist,idx=tree.query(sph(sub.ra26.values,sub.dec26.values),k=1); sep=dist*206265
        m=sub[sep<2.0].copy(); r=dd.iloc[idx[sep<2.0]].reset_index(drop=True)
        out=pd.concat([m.reset_index(drop=True),r.add_suffix("_roman")],axis=1)
        print(f"{prog} {label} gaia_n={len(sub)} matched={len(m)}")
        if len(m):
            for f in filts:
                if f=="f158": continue
                c=out[f"m_{f}_roman"].values-out["m_f158_roman"].values; fin=np.isfinite(c)
                if fin.sum(): print(f"  {f}-f158 n={fin.sum()} q0/25/50/75/100={np.round(np.quantile(c[fin],[0,.25,.5,.75,1]),2)}")
            print(out[["ra26","dec26","phot_g_mean_mag","bp_rp","MG","parallax","snr_plx","m_f158_roman"]].to_string())
        return out
    cool=g[np.isfinite(g.parallax)&(g.parallax>3)&(g.snr_plx>5)&(g.phot_g_mean_mag<21)&(g.bp_rp>=0.8)&(g.MG>9.5)]
    outc=matched(cool,"GAIA_COOLWD plx>3 snr>5 G<21 BP-RP>=0.8 MG>9.5")
    outc.to_csv(f"work/muse_wdcool/results/gaia_coolwd_calib_{prog}.csv",index=False)
    redms=g[np.isfinite(g.parallax)&(g.parallax>3)&(g.snr_plx>5)&(g.phot_g_mean_mag<21)&(g.bp_rp>=0.8)&(g.MG<=9.5)]
    matched(redms,"GAIA_REDMS plx>3 snr>5 BP-RP>=0.8 MG<=9.5 (contamination gauge, colours only)")
    strictblue=g[np.isfinite(g.parallax)&(g.parallax>3)&(g.snr_plx>5)&(g.phot_g_mean_mag<21)&(g.bp_rp<0.8)&(g.MG>9.5)]
    matched(strictblue,"GAIA_BLUEWD (wdseq comparison)")
print("DONE01")
