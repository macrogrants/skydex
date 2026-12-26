"""UVUDF F225W (never used in the paper) at the seven AstroSat galaxies: r=0.3 and 0.5 arcsec, and at the AstroSat resolution (smoothed to 1.2 arcsec FWHM, r=1.2).  Positions: JWST (JADES) and, for G6 and G8 and as a repeat for all, the centres recovered from the published picture.
Compared with the F225W flux that N242W = 27.16 mag asks for: smooth spectra, and the smallest value any spectrum allows (code/f225w_bound.py)."""
import functools; print=functools.partial(print,flush=True); import numpy as np,json,warnings,logging; warnings.filterwarnings('ignore'); logging.disable(logging.CRITICAL); from astropy.io import fits; from astropy.wcs import WCS; from astropy.table import Table; from scipy.signal import oaconvolve; from scipy.spatial import cKDTree; from scipy import ndimage as nd
P='PILOT'; rng=np.random.default_rng(12); cd=np.cos(np.radians(27.7833)); PX=.06; SEV=['G1','G3','G4','G5','G6','G7','G8']; TEN=['G%d'%i for i in range(1,11)]
CEN=json.load(open(P+'/out/centres_uvudf_px.json')); POS=json.load(open(P+'/out/pos_jades.json')); C=fits.getdata(P+'/dl/uvudf/cat.fits'); C=dict(RA=np.array(C['RA']),DEC=np.array(C['DEC'])); J=np.load(P+'/out/jades.npz')
def top(r,S=9): h=int(r)+2; q=(np.arange((2*h+1)*S)+.5)/S-.5-h; return ((q[None,:]**2+q[:,None]**2)<r*r).reshape(2*h+1,S,2*h+1,S).mean((1,3)).astype('f4')
def strips(I,k):
    h=k.shape[0]//2; O=np.empty(I.shape,'f4')
    for r in range(0,I.shape[0],600): a,b=max(r-h,0),min(r+600+h,I.shape[0]); O[r:r+600]=oaconvolve(I[a:b],k,'same')[r-a:r-a+600]
    return O
for b,claim,lim in (('f225w',27.16,{'smooth spectrum (faintest of flat, blue, steep)':27.32,'any spectrum above 2000 A obeying the paper\'s F275W and F336W':28.11}),('f275w',28.32,{}),('f336w',28.52,{})):
    p=f'{P}/dl/uvudf/hlsp_uvudf_hst_wfc3-uvis-60mas_udf-epoch3_{b}_v2.0_'; h=fits.open(p+'drz.fits')[0]; im=h.data.astype('f4'); np.nan_to_num(im,copy=False); rms=fits.open(p+'rms.fits')[0].data; w=WCS(h.header,naxis=2); w.sip=None; zp=-2.5*np.log10(h.header['PHOTFLAM'])-21.1-5*np.log10(h.header['PHOTPLAM'])+18.692
    lm=1.4*np.median(rms[::7,::7][(rms[::7,::7]>0)&(rms[::7,::7]<1)]); ok=(rms>0)&(rms<lm)&np.isfinite(rms); del rms; ok=nd.binary_erosion(ok,iterations=3); im[~ok]=0; big=nd.uniform_filter(ok.astype('f4'),41)[::9,::9]>.98; del ok
    X,Y=w.wcs_world2pix(C['RA'],C['DEC'],0); k=J['f200']>1; x2,y2=w.wcs_world2pix(J['ra'][k]-.063/3600/cd,J['dec'][k]+.262/3600,0); tr=cKDTree(np.r_[np.c_[X,Y],np.c_[x2,y2]]); yy,xx=np.where(big); xx=xx*9+rng.uniform(0,8,len(xx)); yy=yy*9+rng.uniform(0,8,len(yy)); d=tr.query(np.c_[xx,yy])[0]*PX
    jw={g:(np.array(w.wcs_world2pix(POS[g][0]-.063/3600/cd,POS[g][1]+.262/3600,0),float) if g not in('G6','G8') else np.array(CEN[g],float)) for g in TEN if (g in POS and POS[g]) or g in CEN}; rec={g:np.array(CEN[g],float) for g in CEN}
    L=SEV if b=='f225w' else [g for g in TEN if g!='G10']; print(f'\n{b}: zero point {zp:.2f}')
    for r,ee,sm in ((.3,.80 if b=='f225w' else .84 if b=='f275w' else .86,0),(.5,.88 if b!='f336w' else .92,0),(1.2,.50,1.2)):
        I=nd.gaussian_filter(im,sm/2.3548/PX) if sm else im; A=strips(I,top(r/PX)); at=lambda q:nd.map_coordinates(A,[q[:,1],q[:,0]],order=1); far=d>max(.8,0); BP=np.c_[xx,yy][far]; bl=at(BP); bt=cKDTree(BP); net=lambda q,s:at(q)-np.median(bl[bt.query(q,k=80+s)[1][:,s:]],1); B=net(BP,1); med=np.median(B); sg=1.4826*np.median(abs(B-med)); 
        if sm: ee=1-np.exp(-4*np.log(2)*(r/sm)**2)   # light of the smoothed profile inside the aperture
        for nm,Q in (('JWST places',jw),('recovered centres',rec)):
            v=net(np.array([Q[g] for g in L]),0)-med; n=len(L); bs=rng.choice(B,(50000,n)).mean(1)-med; m=v.mean(); s=bs.std(); c=sg/n**.5; q=10**(-.4*(claim-zp))*ee
            print(f'  r={r}{" smoothed to 1.2 arcsec" if sm else ""} {nm}, N={n}: {m:+.5f} +- {s:.5f} (core {c:.5f}) = {m/s:+.1f} ({m/c:+.1f}) sigma; {claim} mag would be {q/s:.1f} ({q/c:.1f}) sigma, excluded at {(q-m)/s:.1f} ({(q-m)/c:.1f}); 3-sigma limit {zp-2.5*np.log10(3*s/ee):.2f} mag; blank stacks above it {np.mean(bs>q):.3%}')
            for lab,mg in lim.items(): q=10**(-.4*(mg-zp))*ee; print(f'      {lab}: {mg} mag = {q/s:.1f} ({q/c:.1f}) sigma, excluded at {(q-m)/s:.1f} ({(q-m)/c:.1f}); blank stack + this flux falls below ours in {np.mean(bs+q<m):.3%}')
            if r==.3: print('      each (sigma):',' '.join(f'{g} {x/sg:+.1f}' for g,x in zip(L,v)))
