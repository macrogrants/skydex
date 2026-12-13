import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import numpy as np
PIX=0.11
def get_stamp(arr,x,y,half=50):
    xi,yi=int(round(float(x))),int(round(float(y)))
    out=np.full((2*half+1,2*half+1),np.nan)
    x0,x1=max(xi-half,0),min(xi+half+1,arr.shape[1]); y0,y1=max(yi-half,0),min(yi+half+1,arr.shape[0])
    if x1<=x0 or y1<=y0: return out,xi,yi
    out[y0-(yi-half):y0-(yi-half)+(y1-y0), x0-(xi-half):x0-(xi-half)+(x1-x0)]=arr[y0:y1,x0:x1]
    return out,xi,yi
def measure(stamp):
    s=np.nan_to_num(np.asarray(stamp,float),nan=0.0,posinf=0.0,neginf=0.0)
    border=np.concatenate([s[0,:],s[-1,:],s[:,0],s[:,-1]])
    bkg=float(np.median(border)); sig=float(1.4826*np.median(np.abs(border-bkg)))
    if not np.isfinite(sig) or sig<=0: sig=float(np.std(border)) if np.std(border)>0 else 1.0
    w=np.where(s>bkg+3*sig,s-bkg,0.0)
    tot=w.sum(); peak=float(s.max()-bkg); sn_peak=peak/sig if sig>0 else np.nan
    if tot<=0: return dict(bkg=bkg,sig=sig,axis=np.nan,sigma_major_pix=np.nan,length4_arcsec=np.nan,pa_pix=np.nan,frac_line=np.nan,peak=peak,sn_peak=sn_peak,cx=np.nan,cy=np.nan,dx=np.nan,dy=np.nan)
    yy,xx=np.mgrid[0:s.shape[0],0:s.shape[1]]; cx0,cy0=s.shape[1]//2,s.shape[0]//2
    mx=(w*xx).sum()/tot; my=(w*yy).sum()/tot
    cxx=(w*(xx-mx)**2).sum()/tot; cyy=(w*(yy-my)**2).sum()/tot; cxy=(w*(xx-mx)*(yy-my)).sum()/tot
    cov=np.array([[cxx,cxy],[cxy,cyy]]); vals,vecs=np.linalg.eigh(cov); l2,l1=float(vals[0]),float(vals[1])
    axis=float(np.sqrt(l1/max(l2,1e-9))); smaj=float(np.sqrt(max(l1,0)))
    vec=vecs[:,1]; dx,dy=float(vec[0]),float(vec[1])
    # sample along major axis through centroid, +-3 sigma_major, 0.5 pix steps (bilinear via nearest)
    ts=np.arange(-3*smaj,3*smaj+1e-9,0.5) if smaj>0 else np.array([0.0])
    xs=mx+ts*dx; ys=my+ts*dy; vals_s=[]
    for X,Y in zip(xs,ys):
        xi,yi=int(round(X)),int(round(Y))
        vals_s.append(s[yi,xi] if 0<=xi<s.shape[1] and 0<=yi<s.shape[0] else bkg)
    frac=float(np.mean(np.array(vals_s)>bkg+3*sig)) if len(vals_s) else np.nan
    return dict(bkg=bkg,sig=sig,axis=axis,sigma_major_pix=smaj,length4_arcsec=4*smaj*PIX,pa_pix=float(np.degrees(np.arctan2(dy,dx))%180),frac_line=frac,peak=peak,sn_peak=float(sn_peak),cx=float(mx-cx0),cy=float(my-cy0),dx=dx,dy=dy,lam_min=l2)
def pixel_pass(m):
    return bool(np.isfinite(m.get("axis",np.nan)) and m["axis"]>=2.0 and m["sigma_major_pix"]>=0.30/PIX and np.isfinite(m.get("frac_line",np.nan)) and m["frac_line"]>=0.60)
