import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np
HALF=20; SZ=41
yy,xx=np.mgrid[-HALF:HALF+1,-HALF:HALF+1]
RR=np.hypot(xx,yy)
RING=(RR>=16)&(RR<20.5)
CORE=RR<=3.0
AP02=RR<=1.818
AP04=RR<=3.636
def clipped_mean(vals):
    vals=np.asarray(vals,float); vals=vals[np.isfinite(vals)]
    if len(vals)==0: return np.nan
    med=np.median(vals)
    for _ in range(2):
        mad=np.median(np.abs(vals-med)); sig=1.4826*mad
        if sig<=0: break
        keep=np.abs(vals-med)<3*sig
        if keep.sum()<10: break
        vals=vals[keep]; med=np.median(vals)
    return float(np.mean(vals))
def extract(data,dq,cx,cy,njy,cat_tree=None):
    """data,dq full detector image; cx,cy integer centre (detector px).
    Sky = iteratively 3-sigma-clipped MEAN of ring 16<=r<20.5 excluding
    dq!=0, non-finite, and pixels within 3 px of any successor catalogue
    source (cat_tree, scipy cKDTree of (x,y) or None). Returns
    (stamp 41x41 float64 nJy sky-subtracted, dq->NaN, valid bool)."""
    H,W=data.shape
    if cx-HALF<0 or cy-HALF<0 or cx+HALF>=W or cy+HALF>=H:
        return np.full((SZ,SZ),np.nan),False
    st=data[cy-HALF:cy+HALF+1,cx-HALF:cx+HALF+1].astype(float)*njy
    dqst=dq[cy-HALF:cy+HALF+1,cx-HALF:cx+HALF+1]
    bad=(dqst!=0)|~np.isfinite(st)
    excl=np.zeros((SZ,SZ),bool)
    if cat_tree is not None and len(cat_tree.data):
        ys,xs=np.mgrid[cy-HALF:cy+HALF+1,cx-HALF:cx+HALF+1]
        for j in cat_tree.query_ball_point([cx,cy],24.0):
            sx,sy=cat_tree.data[j]
            excl |= np.hypot(xs-sx,ys-sy)<3.0
    ringvals=st[RING&~bad&~excl]
    if len(ringvals)<100:
        return np.full((SZ,SZ),np.nan),False
    sky=clipped_mean(ringvals)
    if not np.isfinite(sky):
        return np.full((SZ,SZ),np.nan),False
    st=st-sky
    st[bad]=np.nan
    if np.isnan(st[CORE]).any(): return st,False
    if np.isnan(st).mean()>0.20: return st,False
    return st,True
def ap_sums(st):
    return float(np.nansum(st[AP02])), float(np.nansum(st[AP04]))
