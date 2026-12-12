import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, pyarrow.parquet as pq, json
# Inventory only: local catalogue density in 1018 date-A (d0) reference catalogues.
# Metric (frozen in RULES.md): N30 = number of other cut sources within 30 arcsec radius;
# N2 = within 2 arcsec; nn = nearest-neighbour distance (arcsec). Computed by 2-arcsec
# grid convolution with disk kernels (30 and 2 arcsec radii) on tangent plane.
RA0,DEC0=80.5,-69.5; COSD=np.cos(np.deg2rad(DEC0)); CELL=2.0
COLS=["ra","dec","psf_flux","psf_flux_err","sharpness","x_psf","y_psf"]
rows=[]
for i in range(1,19):
    det=f"wfi{i:02d}"
    t=pq.read_table(f"work/lmc/lc/{det}_d0_ref.parquet",columns=COLS).to_pandas()
    mag=31.4-2.5*np.log10(np.clip(t.psf_flux.values,1e-9,None)); snr=t.psf_flux.values/t.psf_flux_err.values
    ok=(t.psf_flux_err.values>0)&(snr>=10)&(mag<=22.5)&(t.sharpness.values>=0.35)&(t.sharpness.values<=1.10)&np.isfinite(t.ra.values)
    xi=(t.ra.values-RA0)*COSD*3600.0; eta=(t.dec.values-DEC0)*3600.0
    sub=pd.DataFrame(dict(det=det,xi=xi[ok],eta=eta[ok],mag=mag[ok],snr=snr[ok],flux=t.psf_flux.values[ok],ferr=t.psf_flux_err.values[ok],sharp=t.sharpness.values[ok],x=t.x_psf.values[ok],y=t.y_psf.values[ok]))
    rows.append(sub); print(det,len(t),int(ok.sum()),flush=True)
d=pd.concat(rows,ignore_index=True); print("cut total",len(d),flush=True)
# grid convolution for N30 and N2 (counts of ALL cut sources in field, per-detector tiling overlaps negligible)
def disk_counts(x,y,r_arcsec):
    # grid over bounding box
    x0,x1=x.min()-r_arcsec,x.max()+r_arcsec; y0,y1=y.min()-r_arcsec,y.max()+r_arcsec
    nx=int(np.ceil((x1-x0)/CELL)); ny=int(np.ceil((y1-y0)/CELL))
    grid=np.zeros((ny,nx),dtype=np.float32)
    ix=np.clip(((x-x0)/CELL).astype(int),0,nx-1); iy=np.clip(((y-y0)/CELL).astype(int),0,ny-1)
    np.add.at(grid,(iy,ix),1.0)
    from scipy.signal import fftconvolve
    rr=int(np.ceil(r_arcsec/CELL)); yy,xx=np.mgrid[-rr:rr+1,-rr:rr+1]
    kern=((xx*CELL)**2+(yy*CELL)**2<=r_arcsec**2).astype(np.float32)
    conv=fftconvolve(grid,kern,mode="same")
    return conv[iy,ix]-1.0, grid, (x0,y0)
for r,lab in [(30.0,"N30"),(2.0,"N2")]:
    c,grid,org=disk_counts(d.xi.values,d.eta.values,r); d[lab]=c; print(lab,"median",float(np.median(c)),"p90",float(np.percentile(c,90)),flush=True)
    if lab=="N30": grid30,org30=grid,org
# nearest neighbour via KDTree in chunks (tangent plane arcsec)
from scipy.spatial import cKDTree
tree=cKDTree(np.c_[d.xi.values,d.eta.values]); dist,_=tree.query(np.c_[d.xi.values,d.eta.values],k=2,workers=1); d["nn_arcsec"]=dist[:,1]
print("nn median",float(np.median(d.nn_arcsec)),flush=True)
qs=[0,0.2,0.4,0.6,0.8,1.0]
edges=np.quantile(d.N30.values,qs); edges[0]=-1.0
d["crowd_q"]=np.clip(np.digitize(d.N30.values,edges[1:-1]),0,4)
print("N30 quintile edges (source-weighted)",edges.tolist())
print("N30 by quintile medians",[float(np.median(d.N30.values[d.crowd_q.values==q])) for q in range(5)])
print("N2>0 frac by quintile",[float(np.mean(d.N2.values[d.crowd_q.values==q]>0)) for q in range(5)])
print("nn<1.1 frac by quintile",[float(np.mean(d.nn_arcsec.values[d.crowd_q.values==q]<1.1)) for q in range(5)])
perdet=d.groupby("det").agg(n=("mag","size"),N30_med=("N30","median"),N30_p90=("N30",lambda s: float(np.percentile(s,90))),nn_med=("nn_arcsec","median"),mag_med=("mag","median"))
print(perdet.to_string())
perdet.to_csv("work/muse_crowding/per_detector_density.csv")
d.to_parquet("work/muse_crowding/d0_cut_crowding.parquet")
meta=dict(n_cut=int(len(d)),N30_edges_sourceweighted=edges.tolist(),N30_median=float(np.median(d.N30)),N2_median=float(np.median(d.N2)),nn_median=float(np.median(d.nn_arcsec)),
 quintile_N30_median=[float(np.median(d.N30.values[d.crowd_q.values==q])) for q in range(5)],
 quintile_N2gt0=[float(np.mean(d.N2.values[d.crowd_q.values==q]>0)) for q in range(5)],
 quintile_nnlt1p1=[float(np.mean(d.nn_arcsec.values[d.crowd_q.values==q]<1.1)) for q in range(5)],
 quintile_n=[int((d.crowd_q.values==q).sum()) for q in range(5)])
json.dump(meta,open("work/muse_crowding/crowding_meta.json","w"),indent=1)
# binned density map data: 10-arcsec cells, count of cut sources per cell (for figure)
xb=np.arange(d.xi.min()-10,d.xi.max()+10,10.0); yb=np.arange(d.eta.min()-10,d.eta.max()+10,10.0)
H,_,_=np.histogram2d(d.eta.values,d.xi.values,bins=[yb,xb])
np.savez("work/muse_crowding/density_map_grid.npz",H=H,x_edges=xb,y_edges=yb)
print(meta)
