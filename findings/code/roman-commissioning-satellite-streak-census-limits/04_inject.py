import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import sys, glob
sys.path.insert(0,"code/muse_satstreak")
import numpy as np, pandas as pd
# reuse geometry from 02 by importing functions textually (02 runs a search on import, so copy minimal geom here)
import cv2
def geom(mask):
    nlab,labels,stats,cents=cv2.connectedComponentsWithStats(mask.astype(np.uint8),connectivity=8)
    out=[]; H,Wd=mask.shape
    for lab in range(1,nlab):
        x,y,w,h,area=stats[lab]
        if area<150 or max(w,h)<80: continue
        sub=(labels[y:y+h,x:x+w]==lab); yy,xx=np.nonzero(sub)
        xf=xx.astype(float)+x; yf=yy.astype(float)+y; cx=float(xf.mean()); cy=float(yf.mean())
        if cx<60 or cy<60 or cx>Wd-61 or cy>H-61: continue
        dx=xf-cx; dy=yf-cy; cov=np.array([[float((dx*dx).mean()),float((dx*dy).mean())],[float((dx*dy).mean()),float((dy*dy).mean())]])
        vals,vecs=np.linalg.eigh(cov); lmin,lmax=float(vals[0]),float(vals[1])
        if lmax<=0: continue
        L=float(np.sqrt(12*lmax)); axis=float(np.sqrt(lmax/max(lmin,1e-9))); wmin=float(np.sqrt(max(lmin,0)))
        if L<120 or axis<4.0 or wmin>4.0: continue
        v=vecs[:,1]; out.append(dict(cx=cx,cy=cy,L=L,pa=float(np.degrees(np.arctan2(v[1],v[0]))%180)))
    return out
W="work/muse_satstreak"; rows=[]
rng=np.random.default_rng(20261212)
for cropf in sorted(glob.glob(f"{W}/crops/crop_*.npz")):
    z=np.load(cropf); data=z["data"].astype(float); bkg=float(z["bkg"]); sig=float(z["sig"])
    H,Wd=data.shape
    base_mask=(data>bkg+5*sig); base=geom(base_mask)
    for L in (150,400,800):
        for sp in (1.0,2.0):
            for amp_snr in (5,10,20):
                for pa_deg in (0,45,90,135):
                    for trial in range(3):
                        pa=np.radians(pa_deg); ux,uy=np.cos(pa),np.sin(pa); px,py=-uy,ux
                        margin=int(L/2)+30
                        if margin>=512: continue
                        cx=float(rng.integers(margin,1024-margin)); cy=float(rng.integers(margin,1024-margin))
                        img=data.copy()
                        # add streak in bbox
                        R=int(L/2+6*sp+5); x0=max(int(cx-R),0); x1=min(int(cx+R+1),Wd); y0=max(int(cy-R),0); y1=min(int(cy+R+1),H)
                        yy,xx=np.mgrid[y0:y1,x0:x1]; relx=xx-cx; rely=yy-cy
                        along=relx*ux+rely*uy; perp=relx*px+rely*py
                        prof=np.where(np.abs(along)<=L/2, amp_snr*sig*np.exp(-0.5*(perp/sp)**2),0.0)
                        img[y0:y1,x0:x1]+=prof
                        mask=(img>bkg+5*sig); cand=geom(mask)
                        rec=False
                        for c in cand:
                            dpa=abs(c["pa"]-pa_deg)%180; dpa=min(dpa,180-dpa)
                            if np.hypot(c["cx"]-cx,c["cy"]-cy)<30 and 0.4<L/c["L"]<2.5 and dpa<15:
                                # peak>=8sigma stage-A cut check approx: planted amp must be >=8 for full pass; record both
                                rec=True; break
                        rows.append(dict(crop=os.path.basename(cropf),L_pix=L,sig_perp=sp,amp_snr=amp_snr,pa_deg=pa_deg,trial=trial,recovered_geom=bool(rec),recovered_full=bool(rec and amp_snr>=8)))
df=pd.DataFrame(rows); df.to_csv(f"{W}/injections.csv",index=False)
if len(df):
    print(df.groupby(["L_pix","amp_snr"])[["recovered_geom","recovered_full"]].mean().round(3).to_string())
    print("overall geom",df.recovered_geom.mean(),"full",df.recovered_full.mean(),"n",len(df))
else: print("no crops / no trials")
