import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, json, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from scipy.spatial import cKDTree
from scipy.signal import fftconvolve
ROOT="."; OUT="work/muse_crowdbulge"; os.makedirs(OUT,exist_ok=True)
DETS=["wfi%02d"%i for i in range(1,19)]
rows=[]; magrows=[]; allN30=[]  # source-weighted global
cell_pix=10.0  # 10 pix grid cells
for f in range(6):
    for det in DETS:
        p=f"work/bulge/lc/f{f}_n2_{det}.npz"
        d=np.load(p)
        x=d["x"].astype(np.float64); y=d["y"].astype(np.float64)
        ra=d["ra"].astype(np.float64); dec=d["dec"].astype(np.float64)
        medflux=np.nanmedian(d["psf_flux"],axis=1); medsharp=np.nanmedian(d["sharpness"],axis=1)
        ok=np.isfinite(x)&np.isfinite(y)&np.isfinite(medflux)&(medflux>0)&np.isfinite(medsharp)
        mag=np.full(len(x),np.nan); mag[ok]=31.4-2.5*np.log10(medflux[ok]*1e-9/3631.0) if False else 31.4-2.5*np.log10(np.clip(medflux[ok],1e-9,None))
        # NOTE: flux in nJy, AB mag = 31.4-2.5log10(flux_nJy) per AGENTS_COMMON
        cut=ok&(mag<=22.5)&(medsharp>=0.35)&(medsharp<=1.10)
        idx=np.where(cut)[0]
        # pixel scale from ra/dec vs x/y (deg per pix -> arcsec)
        # use cut sources, robust linear fit dec vs y,x ; scale = sqrt(det) approx, also axis scales
        A=np.c_[np.ones(len(idx)),x[idx],y[idx]]
        try:
            cra,*_=np.linalg.lstsq(A,ra[idx],rcond=None); cdec,*_=np.linalg.lstsq(A,dec[idx],rcond=None)
            scale_x=np.hypot(cra[1],cdec[1])*3600*np.cos(np.radians(np.median(dec[idx])))
            scale_y=np.hypot(cra[2],cdec[2])*3600
            scale=float(np.sqrt(scale_x*scale_y))
        except Exception:
            scale=0.11; scale_x=scale_y=scale
        # NN in pix
        tree=cKDTree(np.c_[x[idx],y[idx]])
        nn_pix,_=tree.query(np.c_[x[idx],y[idx]],k=2,workers=1)
        nn_arc=nn_pix[:,1]*scale
        # N30 via grid convolution: cell 10 pix, radius 30arcsec/scale/10 cells
        rad_cells=int(round((30.0/scale)/cell_pix))
        gx=np.clip((x[idx]/cell_pix).astype(int),0,408); gy=np.clip((y[idx]/cell_pix).astype(int),0,408)
        # detector size may be 4088 pix
        gw,gh=410,410
        grid=np.zeros((gh,gw),dtype=np.float32); np.add.at(grid,(np.clip(gy,0,gh-1),np.clip(gx,0,gw-1)),1.0)
        ky,kx=np.mgrid[-rad_cells:rad_cells+1,-rad_cells:rad_cells+1]; kern=((kx**2+ky**2)<=rad_cells**2).astype(np.float32)
        dens=fftconvolve(grid,kern,mode="same")
        n30=dens[np.clip(gy,0,gh-1),np.clip(gx,0,gw-1)]-1.0
        n2=np.asarray(tree.query_ball_point(np.c_[x[idx],y[idx]],r=2.0/scale,workers=1,return_length=True))-1
        allN30.append(n30)
        area_arcmin2=(4088*scale/60.0)**2
        q=lambda v,p: float(np.nanpercentile(v,p))
        rows.append(dict(field=f,det=det,nexp=len(d["exp"]),n_master=len(x),n_cut=len(idx),
            scale_arcsec_pix=scale,scale_x=scale_x,scale_y=scale_y,
            density_per_arcmin2=len(idx)/area_arcmin2,
            n30_med=q(n30,50),n30_p16=q(n30,16),n30_p84=q(n30,84),
            n2_med=q(n2,50),nn_med=q(nn_arc,50),nn_p16=q(nn_arc,16),nn_p84=q(nn_arc,84),
            frac_nn_lt_1pix=float(np.mean(nn_pix[:,1]<1)),frac_nn_lt_2pix=float(np.mean(nn_pix[:,1]<2)),
            frac_nn_lt_5pix=float(np.mean(nn_pix[:,1]<5)),frac_nn_lt_10pix=float(np.mean(nn_pix[:,1]<10)),
            frac_nn_lt_1arcsec=float(np.mean(nn_arc<1.0)),
            medsharp_cut=q(medsharp[idx],50),
            exp_round_med=float(np.nanmedian(d["roundness"])),exp_sharp_med=float(np.nanmedian(d["sharp"])),
            iref_exp=str(d["exp"][int(d["iref"])])))
        # magnitude bins (all master sources with finite mag, not only cut): density + confusion fractions vs nn to cut sources
        # k=2: for cut members the first neighbour is themself (distance 0); use the second. For non-cut use the first.
        _dd,_=tree.query(np.c_[x[ok],y[ok]],k=2,workers=1)
        _iscut=cut[ok]
        nn_all=np.where(_iscut,_dd[:,1],_dd[:,0])
        mag_ok=mag[ok]
        for lo,hi in [(16,18),(18,19),(19,20),(20,21),(21,22),(22,23),(23,24),(24,25),(25,27)]:
            m=(mag_ok>=lo)&(mag_ok<hi)
            if m.sum()==0: continue
            magrows.append(dict(field=f,det=det,mag_lo=lo,mag_hi=hi,n=int(m.sum()),
                frac_nncut_lt_2pix=float(np.mean(nn_all[m]<2)),frac_nncut_lt_5pix=float(np.mean(nn_all[m]<5)),
                med_nncut_arcsec=float(np.median(nn_all[m])*scale)))
        print(f"f{f} {det} cut={len(idx)} scale={scale:.4f} nnmed={q(nn_arc,50):.3f} N30med={q(n30,50):.0f}",flush=True)
rows=pd.DataFrame(rows); magrows=pd.DataFrame(magrows)
rows.to_csv(OUT+"/per_detector_density.csv",index=False)
magrows.to_csv(OUT+"/density_vs_mag.csv",index=False)
A=np.concatenate(allN30)
edges=[float(np.percentile(A,p)) for p in [0,20,40,60,80,100]]
meds=[float(np.median(A[(A>=edges[i])&(A<=edges[i+1] if i==4 else A<edges[i+1])])) for i in range(5)]
meta=dict(scale_median=float(rows.scale_arcsec_pix.median()),N30_edges_sourceweighted=edges,N30_quintile_medians=meds,
    n_cut_total=int(rows.n_cut.sum()),nn_median=float(rows.nn_med.median()),
    fields=[0,1,2,3,4,5],pixel_fields=[0,3,5],pixel_dets=["wfi01","wfi18"],
    pixel_exposures={str(f):str(np.load(f"work/bulge/lc/f{f}_n2_wfi01.npz")["exp"][int(np.load(f"work/bulge/lc/f{f}_n2_wfi01.npz")["iref"])]) for f in [0,3,5]})
json.dump(meta,open(OUT+"/crowding_meta.json","w"),indent=1)
print(json.dumps(meta,indent=1))
# per-field summary
summ=rows.groupby("field").agg(n_cut=("n_cut","sum"),dens_med=("density_per_arcmin2","median"),dens_min=("density_per_arcmin2","min"),dens_max=("density_per_arcmin2","max"),nn_med=("nn_med","median"),n30_med=("n30_med","median"),frac2=("frac_nn_lt_2pix","mean"),frac10=("frac_nn_lt_10pix","mean"),sharp=("medsharp_cut","median"),roundness=("exp_round_med","median"))
print(summ.to_string()); summ.to_csv(OUT+"/per_field_summary.csv")
print("DONE")
