"""spherex_photometry.py: how spherex_frames.csv was measured from SPHEREx Level 2 images (DR1 and QR3 cut-outs, PSF, wavelength and pixel-area calibration files from IRSA, which are not attached): non-negative joint fit of all 2MASS (J<15.6) stars + target over radius RR pixels, constant sky. Sources: J1133 (0), the field stars of J1133C, and the blended G13.9 neighbour ('nb')."""
import pickle,sys,re,numpy as np,pandas as pd
from astropy.io import fits; from scipy.ndimage import map_coordinates; from scipy.optimize import nnls
CAL='spx/dl/cal/'; BAD=[0,1,2,6,7,9,10,11,14,15,17,19,20,22,23,24,25,26,27,28]; MASK=sum(1<<b for b in BAD); RR=float(sys.argv[1]) if len(sys.argv)>1 else 4.6; JL=float(sys.argv[2]) if len(sys.argv)>2 else 15.6; OUT=sys.argv[3] if len(sys.argv)>3 else 'myspx'
T=[l.split() for l in open('cache/2mass_ctl173.tbl') if l[0]==' ']; tm=pd.DataFrame([dict(ra=float(t[0]),de=float(t[1]),J=float(t[4]) if t[4]!='null' else 99,H=float(t[5]) if t[5]!='null' else 99,K=float(t[6]) if t[6]!='null' else 99) for t in T]); print('2MASS stars',len(tm),'max dist arcmin',(np.hypot((tm.ra-173.31387)*np.cos(np.radians(61.43)),tm.de+61.42956).max()*60).round(1),'nearest to target'); 
cd=np.cos(np.radians(-61.42956)); tm['r0']=np.hypot((tm.ra-173.31387)*cd,tm.de+61.42956)*3600; print(tm.sort_values('r0').head(8).round(4).to_string())
_c={}
def cal(d):
    if d not in _c:
        e=fits.open(CAL+f'epsf_D{d}_spx_cal-epsf-v{2 if d==3 else 1}-2026-191.fits')[1].data; w=fits.open(CAL+f'spectral_wcs_D{d}_spx_cal-swcs-v5-2026-191.fits'); o=fits.open(CAL+f'solid_angle_pixel_map_D{d}_spx_cal-sapm-v3-2026-191.fits')[1].data
        _c.clear(); _c[d]=(np.array(e['EPSF']).reshape(-1,33,33).astype(float),np.array(e['XCENTER']),np.array(e['YCENTER']),w['CWAVE'].data.astype('f4'),w['CBAND'].data.astype('f4'),o.astype('f4'))
    return _c[d]
G=np.arange(-9,10); X,Y=np.meshgrid(G,G)
def psf(P,dx,dy): return 25*map_coordinates(P,[16+5*dy,16+5*dx],order=1,mode='constant',cval=0.)
d=pickle.load(open('spx/data/cut/J1133C_p0.pkl','rb')); S=d['S'].reset_index(drop=True); out=[]
# field star neighbour lists from 2MASS; the star itself is matched and removed
NB={}
for i,s in S.iterrows():
    a=(tm.ra-s.RA_ICRS)*cd*3600; b=(tm.de-s.DE_ICRS)*3600; r=np.hypot(a,b); k=(r<75)&(tm.J<JL); me=(r<1.6)
    NB[i]=(a[k&~me].values/3600,b[k&~me].values/3600,tm.J[k&~me].values,tm.index[k&~me].values,tm[me][['J','H','K']].iloc[0].tolist() if me.any() else [np.nan]*3)
i0=NB[0]; nbi=np.argmin(abs(np.hypot(i0[0]+2.03/3600,i0[1]+8.12/3600))); print('blended neighbour J',i0[2][nbi],'offset arcsec',i0[0][nbi]*3600,i0[1][nbi]*3600)
ONLY=set(int(v) for v in sys.argv[4].split(',')) if len(sys.argv)>4 else None; seen=set()
for r in sorted(d['rows'],key=lambda r:r['det']):
    if ONLY is not None and r['src'] not in ONLY: continue
    if (r['key'],r['src']) in seen: continue
    seen.add((r['key'],r['src'])); D=r['det']; P0,xc,yc,lamM,bwM,om=cal(D); x,y=float(r['x']),float(r['y']); im=r['im'].astype(float); bad=((r['fl']&MASK)!=0)|~np.isfinite(im)
    fx,fy=x-r['xi'],y-r['yi']; xi=np.clip(int(round(x)),0,2039); yi=np.clip(int(round(y)),0,2039); P=P0[np.argmin((xc-x)**2+(yc-y)**2)]; lam=lamM[yi,xi]; bw=bwM[yi,xi]; OM=om[yi,xi]*23.5044
    a,b,J,idx,_=NB[r['src']]; pc=np.array(r['pc']).reshape(2,2); o=np.linalg.solve(pc,np.array([a,b])); k=np.hypot(*o)<RR+2.6; R=np.hypot(X-fx,Y-fy); use=(R<RR)&~bad
    core=(abs(X-fx)<1.6)&(abs(Y-fy)<1.6); 
    if use.sum()<30 or (core&bad).sum()>1: continue
    A=[psf(P,X-fx,Y-fy)]+[psf(P,X-fx-u,Y-fy-v) for u,v in o[:,k].T]+[np.ones_like(im)]
    A=np.array([q[use] for q in A]).T; v=im[use]; sk=np.median(im[~bad]); sd=1.4826*np.median(abs(im[~bad]-sk)); sg=np.sqrt((sd*.5)**2+(.02*np.maximum(v-sk,0))**2)
    off=min(0,v.min()-1); c,_=nnls(A/sg[:,None],(v-off)/sg); 
    # reweight with the model
    m=A[:,:-1]@c[:-1]; sg=np.sqrt((sd*.4)**2+(.02*m)**2+(.004*m.max())**2); c,_=nnls(A/sg[:,None],(v-off)/sg); res=(v-off-A@c)/sg
    act=c>0; N=np.linalg.pinv((A[:,act]/sg[:,None]).T@(A[:,act]/sg[:,None])); e=np.sqrt(N[0,0]) if act[0] else np.nan
    row=dict(src=r['src'],det=D,mjd=r['mjd'],lam=lam,bw=bw,flux=c[0]*OM,err=e*OM,chi2=(res**2).mean(),nn=int(k.sum()),key=r['key'])
    if r['src']==0: j=np.flatnonzero(np.flatnonzero(k)==nbi); row['nb']=c[1+j[0]]*OM if len(j) else np.nan
    out.append(row)
o=pd.DataFrame(out); o.to_csv(f'{OUT}.csv',index=False); print(len(o)); t=o[o.src==0]; print(t.groupby('det').agg(n=('flux','size'),chi2=('chi2','median'),f=('flux','median'),nb=('nb','median')).round(2))
