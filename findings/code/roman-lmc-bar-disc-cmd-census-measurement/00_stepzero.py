import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmcbar step-zero: DENSITY / GEOMETRY ONLY. No CMD box counted by region.
# Parent Tier P is recomputed exactly as muse_lmcrgb/muse_lmchb (read-only matched_all).
import numpy as np, pandas as pd
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcbar"; os.makedirs(W,exist_ok=True)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
df=pd.read_parquet(f"{ROOT}/work/muse_lmcrgb/matched_all.parquet",columns=["det","ra","dec","common","n1","n2","sat1","sat2","sharp","m_f158","m_f106","m_f129","sn_f106","sn_f129","sn_f158"])
common=df["common"].values.astype(bool)
valid=common&(df.n1.values>=150)&(df.n2.values>=450)
finite=np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)
sn10=(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10)
satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
parentP=valid&finite&sn10&sharpok&satok&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)
parentS=valid&finite&sn10&sharpok
p(f"matched={len(df)} common={int(common.sum())} valid={int(valid.sum())} parentP={int(parentP.sum())} parentS={int(parentS.sum())}")
sub=df[parentP].copy()
p(f"parentP ra range {sub.ra.min():.4f} {sub.ra.max():.4f} dec {sub.dec.min():.4f} {sub.dec.max():.4f}")
p(f"parentP ra q05/50/95 {np.quantile(sub.ra.values,[.05,.5,.95])} dec q {np.quantile(sub.dec.values,[.05,.5,.95])}")
centres={"C_lit_5h23m35s_-69d45m22s":(80.8958,-69.7561),"C_repo_SIMBADcone":(80.9,-69.75),"C_field_1018median":(80.3472,-69.5552)}
def xy(ra,dec,ra0,dec0):
    cosd=np.cos(np.radians(dec0)); return (ra-ra0)*cosd, dec-dec0
for nm,(ra0,dec0) in centres.items():
    x,y=xy(sub.ra.values,sub.dec.values,ra0,dec0); r=np.hypot(x,y)
    p(f"{nm} ({ra0},{dec0}): r q50={np.quantile(r,.5):.3f} q95={np.quantile(r,.95):.3f} max={r.max():.3f} frac_r_lt0.3={np.mean(r<0.3):.3f} lt0.5={np.mean(r<0.5):.3f} lt0.7={np.mean(r<0.7):.3f}")
    for rlim in (0.3,0.5,10.0):
        m=r<rlim; xx=x[m]; yy=y[m]
        if len(xx)<100: continue
        cov=np.cov(np.c_[xx,yy].T); evals,evecs=np.linalg.eigh(cov)
        lammin,lammax=evals[0],evals[-1]; qmom=float(np.sqrt(lammin/lammax)) if lammax>0 else np.nan
        vx,vy=evecs[:, -1]; pa=float(np.degrees(np.arctan2(vx,vy))%180.0)
        p(f"  moments r<{rlim}: n={len(xx)} centroid_offset=({xx.mean():+.4f},{yy.mean():+.4f})deg PA_mom={pa:.1f} q_mom={qmom:.3f} (footprint-dominated diagnostic, not a bar fit)")
x,y=xy(sub.ra.values,sub.dec.values,80.3472,-69.5552)
xb=np.arange(-0.45,0.451,0.05); yb=np.arange(-0.45,0.451,0.05)
H,_,_=np.histogram2d(x,y,bins=[xb,yb])
p(f"density grid 0.05deg about field centre: max={int(H.max())} median_nonzero={float(np.median(H[H>0])):.1f} cells_nonzero={int((H>0).sum())}/{H.size}")
ij=np.unravel_index(np.argmax(H),H.shape); p(f" densest cell x[{xb[ij[0]]:.2f},{xb[ij[0]+1]:.2f}] y[{yb[ij[1]]:.2f},{yb[ij[1]+1]:.2f}] n={int(H[ij])}")
from scipy.spatial import ConvexHull
from matplotlib.path import Path
samp=sub.iloc[::20]; P=np.c_[samp.ra.values,samp.dec.values]; hull=P[ConvexHull(P).vertices]
gx,gy=np.meshgrid(np.arange(78.0,82.51,0.01),np.arange(-71.6,-67.4,0.01)); pts=np.c_[gx.ravel(),gy.ravel()]
inside=Path(hull).contains_points(pts)
p(f"grid hull approx area deg2={float(inside.sum()*0.0001):.4f} (detector gaps inflate; labelled approx as in prior censuses)")
def ellipse_counts(ra0,dec0,pa_deg,q,a):
    xx,yy=xy(sub.ra.values,sub.dec.values,ra0,dec0)
    pa=np.radians(pa_deg); u=xx*np.sin(pa)+yy*np.cos(pa); v=xx*np.cos(pa)-yy*np.sin(pa)
    rho=np.sqrt((u/a)**2+(v/(q*a))**2); m=rho<=1.0
    gx2,gy2=xy(pts[:,0],pts[:,1],ra0,dec0); gu=gx2*np.sin(pa)+gy2*np.cos(pa); gv=gx2*np.cos(pa)-gy2*np.sin(pa); grho=np.sqrt((gu/a)**2+(gv/(q*a))**2)
    area=float(np.sum(inside&(grho<=1.0))*0.0001)
    return int(m.sum()), area
ra0,dec0=centres["C_lit_5h23m35s_-69d45m22s"]
for a in (0.25,0.35,0.50,2.46):
    for pa in (121.26,121.26+90.0):
        n,area=ellipse_counts(ra0,dec0,pa,0.54,a)
        p(f"ellipse C_lit PA={pa:.2f} q=0.54 a={a:.2f}deg: parentP n={n} hullarea={area:.4f}deg2 approx_dens={n/area if area>0 else np.nan:.0f}/deg2")
for det,g in sub.groupby("det"):
    p(f"det {det} parentP={len(g)} ra_med={g.ra.median():.3f} dec_med={g.dec.median():.3f}")
for fp in ("work/muse_lmcrgb/saturation_by_mag.csv","work/muse_lmchb/saturation_hbwindow_by_mag.csv"):
    try:
        t=pd.read_csv(f"{ROOT}/{fp}"); p(f"{fp} rows={len(t)} cols={list(t.columns)}"); p(t.head(14).to_string(index=False))
    except Exception as ex: p(f"{fp} read failed {ex!r}")
open(f"{W}/00_stepzero.log.txt","w").write(chr(10).join(L)+chr(10))
open(f"{W}/stepzero_audit.txt","w").write(chr(10).join(L)+chr(10))
print("DONE00 density/geometry only, no regional CMD box counted")
