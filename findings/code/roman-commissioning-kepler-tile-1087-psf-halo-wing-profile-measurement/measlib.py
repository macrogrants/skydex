import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Shared stamp/mask helpers for muse_kephalo (copied logic from muse_psfhalo 03_measure.py).
import numpy as np
from profilelib import profile_stamp, HALF
BADQ=1|2; SATQ=2
def neighbour_mask(shape, cx, cy, src_xy, self_idx):
    mask=np.zeros(shape,bool)
    if len(src_xy)==0: return mask
    lo=np.array([cx-HALF,cy-HALF]); hi=np.array([cx+HALF,cy+HALF])
    sel=np.where((src_xy[:,0]>=lo[0]-8)&(src_xy[:,0]<=hi[0]+8)&(src_xy[:,1]>=lo[1]-8)&(src_xy[:,1]<=hi[1]+8))[0]
    for j in sel:
        if j==self_idx: continue
        sx,sy=src_xy[j]; ix,iy=int(round(sx-cx))+HALF,int(round(sy-cy))+HALF
        y0,y1=max(0,iy-8),min(shape[0],iy+9); x0,x1=max(0,ix-8),min(shape[1],ix+9)
        if y1<=y0 or x1<=x0: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]
        mask[y0:y1,x0:x1] |= (xx-ix)**2+(yy-iy)**2<=64
    return mask
def stamp_and_valid(data_njy, dq, cx, cy, src_xy, self_idx):
    ix,iy=int(round(cx)),int(round(cy))
    if ix-HALF<0 or iy-HALF<0 or ix+HALF>=data_njy.shape[1] or iy+HALF>=data_njy.shape[0]:
        return None
    stamp=data_njy[iy-HALF:iy+HALF+1,ix-HALF:ix+HALF+1].copy()
    dstamp=dq[iy-HALF:iy+HALF+1,ix-HALF:ix+HALF+1]
    sat_core=bool((((dstamp[HALF-18:HALF+19,HALF-18:HALF+19].astype(np.uint32)&SATQ)!=0)).any())
    nmask=neighbour_mask(stamp.shape,ix,iy,src_xy,self_idx)
    valid=np.isfinite(stamp)&(~nmask)&(((dstamp.astype(np.uint32)&BADQ)==0))
    return sat_core, stamp, valid
def measure_one(data_njy, dq, cx, cy, src_xy, self_idx, theta=None):
    r=stamp_and_valid(data_njy,dq,cx,cy,src_xy,self_idx)
    if r is None: return None
    sat_core,stamp,valid=r
    prof=profile_stamp(stamp,valid,theta_rot=theta)
    return sat_core,prof,stamp
