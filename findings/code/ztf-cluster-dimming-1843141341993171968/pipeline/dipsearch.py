"""Dimming-event search on ZTF g+r light curves.  All cuts are module constants,
fixed on 2026-12-09 before any candidate light curve was inspected.

Definitions (per star, per ZTF field; g and r object IDs of one field form a pair):
  clean epoch   : catflags == 0
  nightly point : median mag of the clean epochs with the same floor(MJD)
  baseline      : median of the nightly points of that band (one object ID)
  sigma         : 1.4826 * MAD of the nightly points
  dim night     : nightly mag - baseline >= max(DEPTH, NSIG*sigma)
  r run         : maximal sequence of consecutive r nightly points that are all dim, with no
                  gap > MAXGAP days between neighbours
  event         : an r run with >= MIN_NIGHTS nights and (last-first) >= MIN_DUR days, in which
                  g has >= MIN_G nightly points inside [first-1, last+1] and >= G_FRAC of them are dim
The brightening control is the same search on the sign-flipped light curve (sign=-1).
Pre-filter (applied to archive summary statistics or the same statistics computed from all epochs):
  (max - median) >= max(DEPTH, PRE_NSIG*1.4826*MAD) in both the g and the r object of one field
  (min instead of max for the brightening control); n_good >= MIN_N_R / MIN_N_G.
"""
import numpy as np
DEPTH=0.30; NSIG=4.0; PRE_NSIG=3.0
MIN_DUR=10.0; MIN_NIGHTS=3; MAXGAP=40.0
MIN_G=2; G_FRAC=0.66
MIN_N_R=30; MIN_N_G=15          # minimum good epochs (prefilter) / nightly points (search)

def nightly(mjd,mag):
    n=np.floor(mjd).astype(np.int64)
    o=np.argsort(n,kind="stable"); n=n[o]; mag=mag[o]; mjd=mjd[o]
    u,idx=np.unique(n,return_index=True)
    mm=np.array([np.median(x) for x in np.split(mag,idx[1:])])
    tt=np.array([np.mean(x) for x in np.split(mjd,idx[1:])])
    return tt,mm

def robust(m):
    b=np.median(m); s=1.4826*np.median(np.abs(m-b)); return b,s

def prefilter_stats(mag_all):
    """(max-med, med-min, 1.4826*MAD) over all epochs, as the archive summary columns do."""
    med=np.median(mag_all); mad=np.median(np.abs(mag_all-med))
    return mag_all.max()-med, med-mag_all.min(), 1.4826*mad

def prefilter_pass(dmax,dmin,smad):
    thr=max(DEPTH,PRE_NSIG*smad)
    return dmax>=thr, dmin>=thr

def cody_M(m):
    """Cody+2014 flux-asymmetry M on nightly mags; M>0 means dip-dominated (mags fainter)."""
    if len(m)<20: return np.nan
    lo,hi=np.percentile(m,[10,90]); d=m[(m<=lo)|(m>=hi)]
    s=np.std(m)
    return (np.mean(d)-np.median(m))/s if s>0 else np.nan

def search_pair(tr,mr,tg,mg,sign=1):
    """tr,mr / tg,mg: clean-epoch MJD and mag for the r and g object of one field.
    Returns list of event dicts (possibly empty), or None if too few points."""
    if len(tr)==0 or len(tg)==0: return None
    tr,mr=nightly(tr,mr); tg,mg=nightly(tg,mg)
    if len(tr)<MIN_N_R or len(tg)<MIN_N_G: return None
    br,sr=robust(mr); bg,sg=robust(mg)
    dr=sign*(mr-br); dg=sign*(mg-bg)
    thr_r=max(DEPTH,NSIG*sr); thr_g=max(DEPTH,NSIG*sg)
    dim=dr>=thr_r
    ev=[]
    if dim.sum()<MIN_NIGHTS: return ev
    i=0; n=len(tr)
    while i<n:
        if not dim[i]: i+=1; continue
        j=i
        while j+1<n and dim[j+1] and tr[j+1]-tr[j]<=MAXGAP: j+=1
        nn=j-i+1; dur=tr[j]-tr[i]
        if nn>=MIN_NIGHTS and dur>=MIN_DUR:
            ing=(tg>=tr[i]-1)&(tg<=tr[j]+1)
            ng=int(ing.sum()); ngd=int((dg[ing]>=thr_g).sum()) if ng else 0
            if ng>=MIN_G and ngd>=G_FRAC*ng:
                ev.append(dict(t0=float(tr[i]),t1=float(tr[j]),dur=float(dur),n_r=int(nn),n_g=ng,n_g_dim=ngd,
                               depth_r_max=float(dr[i:j+1].max()),depth_r_med=float(np.median(dr[i:j+1])),
                               depth_g_max=float(dg[ing].max()),depth_g_med=float(np.median(dg[ing])),
                               pre_gap=float(tr[i]-tr[i-1]) if i>0 else np.nan,
                               post_gap=float(tr[j+1]-tr[j]) if j+1<n else np.nan,
                               sig_r=float(sr),sig_g=float(sg),base_r=float(br),base_g=float(bg),
                               nn_r=int(len(tr)),nn_g=int(len(tg)),M_r=float(cody_M(mr)),M_g=float(cody_M(mg))))
        i=j+1
    return ev
