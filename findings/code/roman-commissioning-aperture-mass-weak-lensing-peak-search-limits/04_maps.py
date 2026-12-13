import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

SIGMAS=[60.0,120.0,240.0]
NROT=100; NROT_STAR=50; SEED=20261213

def peak_find(snr2d, kept2d, thresh):
    # local maxima (8-neigh, kept neighbours only), then NMS radius 2 cells
    ny,nx=snr2d.shape
    cand=[]
    for iy in range(ny):
        for ix in range(nx):
            if not kept2d[iy,ix]: continue
            v=snr2d[iy,ix]
            if not np.isfinite(v) or v<thresh: continue
            ok=True
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    if dx==0 and dy==0: continue
                    jy,jx=iy+dy,ix+dx
                    if 0<=jy<ny and 0<=jx<nx and kept2d[jy,jx]:
                        if np.isfinite(snr2d[jy,jx]) and snr2d[jy,jx]>=v: ok=False; break
                if not ok: break
            if ok: cand.append((v,iy,ix))
    cand.sort(reverse=True)
    kept=[]
    for v,iy,ix in cand:
        if all((iy-ky)**2+(ix-kx)**2>4 for _,ky,kx in kept): kept.append((v,iy,ix))
    return kept

def build_pairs(xs_src,ys_src,cx,cy,sigma):
    tree=cKDTree(np.column_stack([xs_src,ys_src]))
    centres=np.column_stack([cx.ravel(),cy.ravel()])
    neigh=tree.query_ball_point(centres,r=2.5*sigma)
    src=[]; gid=[]; w=[]; c2=[]; s2=[]
    for gi,idxs in enumerate(neigh):
        if not idxs: continue
        idxs=np.asarray(idxs)
        dx=xs_src[idxs]-centres[gi,0]; dy=ys_src[idxs]-centres[gi,1]
        r2=dx*dx+dy*dy
        m=r2<(2.5*sigma)**2
        if not m.any(): continue
        idxs=idxs[m]; dx=dx[m]; dy=dy[m]; r2=r2[m]
        phi=np.arctan2(dy,dx)
        src.append(idxs); gid.append(np.full(len(idxs),gi,dtype=np.int64))
        w.append(np.exp(-r2/(2*sigma*sigma))); c2.append(np.cos(2*phi)); s2.append(np.sin(2*phi))
    if src:
        return (np.concatenate(src),np.concatenate(gid),np.concatenate(w),np.concatenate(c2),np.concatenate(s2),len(neigh))
    return (np.array([],dtype=np.int64),)*1+(np.array([],dtype=np.int64),np.array([]),np.array([]),np.array([]),len(neigh))

def map_GB(pairs,e1,e2,ncell,sumw):
    src,gid,w,c2,s2,_=pairs
    se1=e1[src]; se2=e2[src]
    et=-(se1*c2+se2*s2); ex=(se1*s2-se2*c2)
    with np.errstate(all="ignore"):
        G=np.bincount(gid,weights=w*et,minlength=ncell)/np.where(sumw>0,sumw,np.nan)
        B=np.bincount(gid,weights=w*ex,minlength=ncell)/np.where(sumw>0,sumw,np.nan)
    return G,B

all_peaks=[]; count_rows=[]; plant_rows=[]; src_rows=[]
for prog in ["1049","1062","1084"]:
    M=pd.read_parquet(f"work/muse_weakpeak/results/sources_{prog}.parquet")
    prim=(M.m158.values>=20.0)&(M.m158.values<=24.0)&np.isfinite(M.m158.values)&(M.frac_ext.values>=0.5)&(M.semi_med.values>=0.20)&(M.nn_med.values>=1.0)&(M.eabs_c.values<0.9)&(M.n_det.values>=1)
    star=(M.frac_ext.values<0.5)&(M.m158.values>=17.5)&(M.m158.values<=21.5)&np.isfinite(M.m158.values)&(M.eabs_c.values<0.9)&(M.n_det.values>=1)
    P=M[prim].reset_index(drop=True); S=M[star].reset_index(drop=True)
    ra0=float(np.median(P.ra.values)); dec0deg=float(np.median(P.dec.values)); dec0=np.radians(dec0deg)
    def xy(ra,dec): return ((np.asarray(ra)-ra0)*np.cos(dec0)*3600.0,(np.asarray(dec)-dec0deg)*3600.0)
    px,py=xy(P.ra.values,P.dec.values); sx,sy=xy(S.ra.values,S.dec.values)
    pe1=P.e1c.values.astype(float); pe2=P.e2c.values.astype(float)
    se1=S.e1c.values.astype(float); se2=S.e2c.values.astype(float)
    src_rows.append(dict(prog=prog,n_sources_file=len(M),n_primary=len(P),n_star=len(S),ra0=ra0,dec0=dec0deg))
    print(prog,"primary",len(P),"star",len(S),"x range",px.min(),px.max(),"y",py.min(),py.max(),flush=True)
    rng=np.random.default_rng(SEED)
    for sigma in SIGMAS:
        xs=np.arange(px.min()+2.5*sigma,px.max()-2.5*sigma+0.5*sigma,sigma)
        ys=np.arange(py.min()+2.5*sigma,py.max()-2.5*sigma+0.5*sigma,sigma)
        if len(xs)<3 or len(ys)<3:
            print(prog,sigma,"grid too small",len(xs),len(ys),flush=True); continue
        CX,CY=np.meshgrid(xs,ys)
        pairs=build_pairs(px,py,CX,CY,sigma)
        src,gid,w,c2,s2,ncell=pairs
        sumw=np.bincount(gid,weights=w,minlength=ncell)
        sumw2=np.bincount(gid,weights=w*w,minlength=ncell)
        nraw=np.bincount(gid,minlength=ncell).astype(float)
        with np.errstate(all="ignore"): neff=np.where(sumw2>0,sumw*sumw/np.where(sumw2>0,sumw2,np.nan),0)
        kept=(neff>=30)&(nraw>=50)
        G,B=map_GB(pairs,pe1,pe2,ncell,sumw)
        Grot=np.empty((NROT,ncell)); Brot=np.empty((NROT,ncell))
        for t in range(NROT):
            dlt=rng.uniform(0,np.pi,len(P))
            cd=np.cos(2*dlt); sd=np.sin(2*dlt)
            r1=pe1*cd-pe2*sd; r2=pe1*sd+pe2*cd
            Grot[t],Brot[t]=map_GB(pairs,r1,r2,ncell,sumw)
        sigG=np.nanstd(Grot,axis=0,ddof=1); sigB=np.nanstd(Brot,axis=0,ddof=1)
        with np.errstate(all="ignore"):
            snr=G/np.where(sigG>0,sigG,np.nan); snrB=B/np.where(sigB>0,sigB,np.nan)
        kept2d=kept.reshape(CX.shape)
        snr2d=np.where(kept,snr,np.nan).reshape(CX.shape); snrB2d=np.where(kept,snrB,np.nan).reshape(CX.shape)
        peaks4=peak_find(snr2d,kept2d,4.0); peaks5=[p for p in peaks4 if p[0]>=5.0]
        bpeaks=peak_find(snrB2d,kept2d,4.0)
        # rotation false-peak counts
        rot4=[]; rot5=[]
        for t in range(NROT):
            with np.errstate(all="ignore"): tm=(Grot[t]/np.where(sigG>0,sigG,np.nan)).reshape(CX.shape)
            pk=peak_find(tm,kept2d,4.0); rot4.append(len(pk)); rot5.append(sum(1 for p in pk if p[0]>=5.0))
        # star map on same grid
        spairs=build_pairs(sx,sy,CX,CY,sigma)
        ssrc,sgid,sw,sc2,ss2,sncell=spairs
        ssumw=np.bincount(sgid,weights=sw,minlength=sncell)
        ssumw2=np.bincount(sgid,weights=sw*sw,minlength=sncell)
        snraw=np.bincount(sgid,minlength=sncell).astype(float)
        with np.errstate(all="ignore"): sneff=np.where(ssumw2>0,ssumw*ssumw/np.where(ssumw2>0,ssumw2,np.nan),0)
        skept=(sneff>=10)&(snraw>=20)
        Gs,Bs=map_GB(spairs,se1,se2,sncell,ssumw)
        srot=np.empty((NROT_STAR,sncell))
        for t in range(NROT_STAR):
            dlt=rng.uniform(0,np.pi,len(S)); cd=np.cos(2*dlt); sd=np.sin(2*dlt)
            srot[t],_=map_GB(spairs,se1*cd-se2*sd,se1*sd+se2*cd,sncell,ssumw)
        ssig=np.nanstd(srot,axis=0,ddof=1)
        with np.errstate(all="ignore"): ssnr=(Gs/np.where(ssig>0,ssig,np.nan))
        ssnr2d=np.where(skept,ssnr,np.nan).reshape(CX.shape)
        speak=peak_find(ssnr2d,skept.reshape(CX.shape),4.0)
        # planted test at sigma=120 only
        if sigma==120.0:
            dist2=(CX-0.0)**2+(CY-0.0)**2
            flat=np.nanargmin(np.where(kept2d,dist2,np.inf)); iy,ix=np.unravel_index(flat,CX.shape)
            xc,yc=float(CX[iy,ix]),float(CY[iy,ix])
            dx=px-xc; dy=py-yc; rr=np.hypot(dx,dy); m=rr<600.0
            phi=np.arctan2(dy[m],dx[m]); gg=0.05*np.exp(-rr[m]**2/(2*120.0**2)); ww=np.exp(-rr[m]**2/(2*120.0**2))
            de1=-gg*np.cos(2*phi); de2=-gg*np.sin(2*phi)
            # planted G at cell: et from e+de for sources in kernel (r<300 truncation used in map)
            mm=rr[m]<300.0
            idxs=np.where(m)[0][mm]
            e1p=pe1.copy(); e2p=pe2.copy(); e1p[idxs]+=de1[mm]; e2p[idxs]+=de2[mm]
            ddx=px[idxs]-xc; ddy=py[idxs]-yc; ph=np.arctan2(ddy,ddx)
            etp=-((e1p[idxs])*np.cos(2*ph)+(e2p[idxs])*np.sin(2*ph)); wgt=np.exp(-(ddx**2+ddy**2)/(2*sigma**2))
            Gplant=float(np.sum(wgt*etp)/np.sum(wgt)); Gorig=float(G.reshape(CX.shape)[iy,ix])
            expected_inc=float(np.sum(wgt*gg[mm])/np.sum(wgt)); meas_inc=Gplant-Gorig
            sg=float(sigG.reshape(CX.shape)[iy,ix])
            plant_rows.append(dict(prog=prog,sigma=sigma,cell_x=xc,cell_y=yc,G_orig=Gorig,G_planted=Gplant,
                expected_increment=expected_inc,measured_increment=meas_inc,
                frac_err=abs(meas_inc-expected_inc)/expected_inc if expected_inc>0 else np.nan,
                snr_orig=Gorig/sg if sg>0 else np.nan,snr_planted=Gplant/sg if sg>0 else np.nan,
                snr_increase=(Gplant-Gorig)/sg if sg>0 else np.nan))
        # record peaks catalogue (>=4)
        for v,iy,ix in peaks4:
            all_peaks.append(dict(prog=prog,sigma=sigma,R_ap=2*sigma,ix=int(ix),iy=int(iy),x_arcsec=float(CX[iy,ix]),y_arcsec=float(CY[iy,ix]),
                ra_deg=float(ra0+CX[iy,ix]/3600.0/np.cos(dec0)),dec_deg=float(dec0deg+CY[iy,ix]/3600.0),
                G=float(G.reshape(CX.shape)[iy,ix]),sigma_G=float(sigG.reshape(CX.shape)[iy,ix]),SNR_E=float(v),
                SNR_B=float(snrB2d[iy,ix]) if np.isfinite(snrB2d[iy,ix]) else np.nan,
                SNR_star=float(ssnr2d[iy,ix]) if np.isfinite(ssnr2d[iy,ix]) else np.nan,
                n_eff=float(neff.reshape(CX.shape)[iy,ix]),n_raw=float(nraw.reshape(CX.shape)[iy,ix])))
        count_rows.append(dict(prog=prog,sigma=sigma,R_ap=2*sigma,n_cells=int(len(xs)*len(ys)),n_kept=int(kept.sum()),
            n_peaks_ge4=len(peaks4),n_peaks_ge5=len(peaks5),n_Bpeaks_ge4=len(bpeaks),n_starpeaks_ge4=len(speak),
            rot_ge4_mean=float(np.mean(rot4)),rot_ge4_p95=float(np.percentile(rot4,95)),rot_ge4_max=int(np.max(rot4)),
            rot_ge5_mean=float(np.mean(rot5)),rot_ge5_p95=float(np.percentile(rot5,95)),rot_ge5_max=int(np.max(rot5)),
            max_SNR_E=float(np.nanmax(snrmax)) if False else float(np.nanmax(snr2d))))
        np.savez_compressed(f"work/muse_weakpeak/results/maps_{prog}_{int(sigma)}.npz",
            xs=xs,ys=ys,G=G.reshape(CX.shape),B=B.reshape(CX.shape),sigma_G=sigG.reshape(CX.shape),snr=snr2d,snrB=snrB2d,kept=kept2d,star_snr=ssnr2d,ra0=ra0,dec0=dec0deg)
        print(prog,sigma,"kept",int(kept.sum()),"/",ncell,"peaks4",len(peaks4),"peaks5",len(peaks5),"B4",len(bpeaks),"star4",len(speak),"rot4mean",float(np.mean(rot4)),"rot5p95",float(np.percentile(rot5,95)),flush=True)
pd.DataFrame(all_peaks).to_csv("work/muse_weakpeak/results/peaks_ge4.csv",index=False)
pd.DataFrame(count_rows).to_csv("work/muse_weakpeak/results/peak_counts.csv",index=False)
pd.DataFrame(plant_rows).to_csv("work/muse_weakpeak/results/planted.csv",index=False)
pd.DataFrame(src_rows).to_csv("work/muse_weakpeak/results/source_counts.csv",index=False)
print("DONE peaks",len(all_peaks))
print(pd.DataFrame(count_rows).to_string())
print(pd.DataFrame(plant_rows).to_string())
