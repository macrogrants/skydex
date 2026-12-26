"""The second DECam measurement (columns second_* of decam.csv): brightness left at the star's place after the switch-off.
Each of several isolated field stars is taken in turn as the image of a point source. The partner is fitted with a free position, and the light at
the star's place (offset from Gaia) is a second free amplitude. The same is done at nine other angles around the partner as a control, and fake stars
of 0.8, 2, 5 and 12 microJy are planted at the star's place to see what comes back.
Needs data that are not attached: DECam cut-outs (NOIRLab Astro Data Archive), field.tsv (Pan-STARRS mean magnitudes of the field: RAJ2000, DEJ2000, gmag,
rmag, imag, zmag) and frames.csv (file, mjd, band, fwhm, fB = the partner's flux in microJy, which sets the scale).
usage: python fit_pair.py <data folder> frame1.fits frame2.fits ..."""
import sys,glob,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import shift as sh,gaussian_filter; from scipy.optimize import least_squares
T=sys.argv[1].rstrip('/')+'/'
F=pd.read_csv(T+'field.tsv',sep='\t').apply(pd.to_numeric,errors='coerce'); D=pd.read_csv(T+'frames.csv').set_index('file')
A=(77.37774440,-20.91005929); B=(77.37798058,-20.91022866); n=15
def cut(im,x,y):
    i,j=int(round(x)),int(round(y)); c=im[j-n:j+n+1,i-n:i+n+1]; return (c,x-i,y-j) if c.shape==(2*n+1,2*n+1) else None
Y,X=np.mgrid[-n:n+1,-n:n+1]
def bg(c,dx,dy): r=np.hypot(X-dx,Y-dy); return np.median(c[r>11])
res=[]
for f in sys.argv[2:]:
    h=fits.getheader(T+f); im=fits.getdata(T+f).astype(float); im=np.where(np.isfinite(im),im,np.nanmedian(im)); w=WCS(h); b=D.loc[f,'band']; col={'g':'gmag','r':'rmag','i':'imag','z':'zmag'}[b]; mjd=D.loc[f,'mjd']; dt=(mjd-57936)/365.25
    x,y=w.all_world2pix(F.RAJ2000,F.DEJ2000,0); pa=np.array(w.all_world2pix(A[0]+7.8*dt/3.6e6/.934,A[1]+.35*dt/3.6e6,0),float); pb=np.array(w.all_world2pix(B[0]+7.8*dt/3.6e6/.934,B[1]+.35*dt/3.6e6,0),float); off=pa-pb
    Q=F.assign(x=x,y=y,c=F[col]).dropna(subset=['c']); Q=Q[(Q.x>20)&(Q.y>20)&(Q.x<im.shape[1]-20)&(Q.y<im.shape[0]-20)&Q.c.between(15.3,18.9)]; P=np.c_[Q.x,Q.y]; ok=[]
    for p,c in zip(P,Q.c): d=np.hypot(*(np.c_[x,y]-p).T); ok.append((np.hypot(*(p-pb))>8) and ((d<16)&(F[col].fillna(99).values<c+4.5)).sum()==1)
    Q=Q[np.array(ok)]; Q['d']=np.hypot(Q.x-pb[0],Q.y-pb[1]); Q=Q.sort_values('d'); med=np.median(im)
    tmp=[]
    for q in Q.itertuples():
        c=cut(im,q.x,q.y); 
        if c is None or c[0].max()>med+38000: continue
        c0=c[0]-bg(*c); 
        for _ in range(8):   # centroid with gaussian weight
            if _==0: cx,cy=c[1],c[2]
            W=np.exp(-((X-cx)**2+(Y-cy)**2)/2/2.0**2)*c0; cx,cy=cx+2*((W*X).sum()/W.sum()-cx),cy+2*((W*Y).sum()/W.sum()-cy)
        if np.hypot(cx-c[1],cy-c[2])>2: continue
        s=np.hypot(X-cx,Y-cy); tmp.append((c0,cx,cy,c0[s<8].sum()))
        if len(tmp)==10: break
    c,dx,dy=cut(im,*pb); c=c-bg(c,dx,dy); use=np.hypot(X-dx,Y-dy)<7; sd=1.4826*np.median(abs(c[np.hypot(X-dx,Y-dy)>11]))
    def meas(img,tm,o,full=False):
        c0,cx,cy,fl=tm; t=c0/fl
        def m(p): 
            Mb=sh(t,(p[1]-cy,p[0]-cx),order=3,mode='nearest')[use]; Ma=sh(t,(p[1]+o[1]-cy,p[0]+o[0]-cx),order=3,mode='nearest')[use]; W=1/np.sqrt(sd**2+np.maximum(img[use],0)/4+(.01*np.maximum(img[use],0))**2); M=np.stack([Mb,Ma,np.ones(use.sum())],1)*W[:,None]; a,*_=np.linalg.lstsq(M,img[use]*W,rcond=None); return a,img[use]*W-M@a
        s=least_squares(lambda p:m(p)[1],[dx,dy],diff_step=.02).x; a,r=m(s); return a[1]/a[0],(r@r)/(use.sum()-5),a[0]
    uB=D.loc[f,'fB']; out=[]; r0=np.hypot(*off); th0=np.arctan2(off[1],off[0])
    allm=[meas(c,tm,off) for tm in tmp]; o=np.argsort([q[1] for q in allm])[:4]; best=[tmp[i] for i in o]; base=np.array([allm[i][0] for i in o])*uB
    ang=[]
    for k in range(2,11):   # 60..300 deg away
        th=th0+k*np.pi/6; ang.append(np.mean([meas(c,tm,(r0*np.cos(th),r0*np.sin(th)))[0] for tm in best])*uB)
    inj=[]
    for u in (0.8,2.,5.,12.):
        img=c.copy(); a0=np.mean([allm[i][2] for i in o]); tp=best[-1]; img+=sh(tp[0]/tp[3],(dy+off[1]-tp[2],dx+off[0]-tp[1]),order=3,mode='nearest')*a0*u/uB; inj.append(np.mean([meas(img,tm,off)[0] for tm in best[:3]])*uB-np.mean(base[:3]))
    print(f"{f:26s} {b} mjd {mjd:.2f} fwhm {D.loc[f,'fwhm']:.2f} templates {len(tmp)} chi {[round(allm[i][1],2) for i in o]} | at A {base.mean():6.2f} (templates sd {base.std(ddof=1):.2f}) uJy | other angles mean {np.mean(ang):6.2f} sd {np.std(ang,ddof=1):.2f} | planted 0.8,2,5,12 -> {np.round(inj,2)}",flush=True); res.append((b,base.mean(),np.std(ang,ddof=1),np.mean(ang)))
for b in sorted({r[0] for r in res}):
    q=np.array([r[1:] for r in res if r[0]==b]); w=1/q[:,1]**2; m=(q[:,0]*w).sum()/w.sum(); print(b,len(q),'weighted mean at A %.2f, error %.2f uJy; plain mean %.2f, scatter/sqrt(n) %.2f'%(m,1/np.sqrt(w.sum()),q[:,0].mean(),q[:,0].std(ddof=1)/np.sqrt(len(q)) if len(q)>1 else np.nan),'| mag',np.round(23.9-2.5*np.log10(m),2) if m>0 else '-','2-sigma limit',np.round(23.9-2.5*np.log10(max(m,0)+2*max(1/np.sqrt(w.sum()),q[:,0].std(ddof=1)/np.sqrt(len(q)) if len(q)>1 else 0)),2))
