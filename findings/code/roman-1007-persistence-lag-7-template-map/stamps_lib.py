import numpy as np
HALF=20; SZ=41
yy,xx=np.mgrid[-HALF:HALF+1,-HALF:HALF+1]
RR=np.hypot(xx,yy)
RING=(RR>=16)&(RR<20.5)
CORE=RR<=3.0
AP02=RR<=1.818
AP04=RR<=3.636
def extract(data,dq,cx,cy,njy):
    """data,dq: full detector image. cx,cy integer centre. Returns (stamp41x41 float64 nJy sky-subtracted with dq->NaN, valid bool)."""
    H,W=data.shape
    if cx-HALF<0 or cy-HALF<0 or cx+HALF>=W or cy+HALF>=H:
        return np.full((SZ,SZ),np.nan),False
    st=data[cy-HALF:cy+HALF+1,cx-HALF:cx+HALF+1].astype(float)*njy
    dqst=dq[cy-HALF:cy+HALF+1,cx-HALF:cx+HALF+1]
    bad=(dqst!=0)|~np.isfinite(st)
    ringvals=st[RING&~bad]
    if len(ringvals)<100:
        return np.full((SZ,SZ),np.nan),False
    sky=float(np.median(ringvals))
    st=st-sky
    st[bad]=np.nan
    if np.isnan(st[CORE]).any(): return st,False
    if np.isnan(st).mean()>0.20: return st,False
    return st,True
def ap_sums(st):
    return float(np.nansum(st[AP02])), float(np.nansum(st[AP04]))
