"""Does the answer depend on where the circles are centred?  Three sets of centres (JWST places used on the page; MUSE catalogue places, rounded to 0.0001 degree by VizieR; the cut-out centres recovered from the published picture)
in the first reduction's 2026 image and in the 2012 mosaics.  Also: how much of a 5 arcsec cut-out at each galaxy holds data in the 2012 mosaics."""
import numpy as np, json, csv, warnings, logging, sys; warnings.filterwarnings('ignore'); logging.disable(logging.CRITICAL)
from astropy.io import fits; from astropy.wcs import WCS; from scipy.spatial import cKDTree
S='WORK/second'; P='PILOT'; U=P+'/dl/uvudf/hlsp_uvudf_hst_wfc3-uvis-60mas_udf-epoch3_%s_v2.0_%s.fits'
Z=np.load(S+'/targets.npz'); NM=json.load(open(S+'/names.json')); off=Z['off']; cd=np.cos(np.radians(-27.7833)); rng=np.random.default_rng(3); ra0,de0=53.1606,-27.7833; TEN=['G%d'%k for k in range(1,11)]
used=Z['ten']; mu={}
for l in open(S+'/dl/muse_ten.tsv'):
    c=l.split('\t'); mu[int(c[2])]=(float(c[3]),float(c[4]))
ids=[3089,837,3281,3739,7974,8138,8462,8163,6326,3930]; muse=np.array([[(mu[i][0]-ra0)*cd*3600+off[0],(mu[i][1]-de0)*3600+off[1]] for i in ids])
w0=WCS(fits.getheader(U%('f336w','drz')),naxis=2); w0.sip=None; CEN=json.load(open(P+'/out/centres_uvudf_px.json')); pic=np.full((10,2),np.nan)
for k,g in enumerate(TEN):
    if g in CEN: a,d=map(float,w0.wcs_pix2world(*CEN[g],0)); pic[k]=[(a-ra0)*cd*3600+off[0],(d-de0)*3600+off[1]]
for lab,q in (('MUSE',muse),('published picture',pic)): print(lab,'minus the place used, arcsec E, N:',' '.join(f'{g} {x:+.2f},{y:+.2f}' for g,(x,y) in zip(TEN,q-used)),'| median distance',round(float(np.nanmedian(np.hypot(*(q-used).T))),2))
sub=(np.arange(5)-2)/5
def ap(I,bad,p,r,px):
    o=np.full(len(p),np.nan); h=int(r/px)+2
    for i,(x,y) in enumerate(p):
        if not(np.isfinite(x) and 60<x<I.shape[1]-60 and 60<y<I.shape[0]-60): continue
        X,Y=int(round(x)),int(round(y)); yy,xx=np.mgrid[-h:h+1,-h:h+1]; f=sum((np.hypot(xx+X+a-x,yy+Y+b-y)<r/px) for a in sub for b in sub)/25; s=np.s_[Y-h:Y+h+1,X-h:X+h+1]
        if (f*bad[s]).sum()<=.05*f.sum(): o[i]=(f*I[s]).sum()
    return o
for flt,mag,EE,n8 in (('new',28.52,{.15:.775,.3:.86},[1,2,3,5,6,7,8,9]),('f336w',28.52,{.15:.775,.3:.86},range(9)),('f275w',28.32,{.15:.75,.3:.85},range(9))):
    if flt=='new':
        z=np.load('WORK/out/native_main.npz'); I=z['m']; W=z['w']; W=W/np.nanpercentile(W[1500:3200:4,1500:3200:4],98); px=.04; N=4700; ZP=-2.5*np.log10(1.29251105e-18)-21.1-5*np.log10(3354.57)+18.692; bad=~np.isfinite(I)|(W<.4); I=np.nan_to_num(I); topx=lambda q:np.c_[N/2-.5-q[:,0]/px,N/2-.5+q[:,1]/px]; ret={.15:1.042,.3:.995}
    else:
        h=fits.open(U%(flt,'drz'),memmap=True)[0]; hd=h.header; ZP=-2.5*np.log10(hd['PHOTFLAM'])-21.1-5*np.log10(hd['PHOTPLAM'])+18.692; w=WCS(hd,naxis=2); w.sip=None; I=np.array(h.data,'f4'); px=.06; r=np.array(fits.open(U%(flt,'rms'),memmap=True)[0].data,'f4'); bad=~np.isfinite(I)|(I==0)|~np.isfinite(r)|(r<=0)|(r>3*np.median(r[(r>0)&np.isfinite(r)][::50])); I=np.nan_to_num(I); ret={.15:1,.3:1}
        topx=lambda q:np.array(w.all_world2pix(np.nan_to_num(ra0+(q[:,0]-off[0])/3600/cd,nan=0.),np.nan_to_num(de0+(q[:,1]-off[1])/3600,nan=0.),0)).T
        for k,(x,y) in enumerate(topx(used)): X,Y=int(round(x)),int(round(y)); c=I[max(Y-42,0):Y+42,max(X-42,0):X+42]; print(f'   {flt} {TEN[k]}: {np.mean(c!=0):.0%} of a 5 arcsec cut-out holds data',end=';' if k<9 else '\n')
    B=topx(Z['xy'][slice(*NM['blank'])]); n8=list(n8)
    for r in (.3,.15):
        v=ap(I,bad,B,r,px); ok=np.isfinite(v); BB=B[ok]; v=v[ok]; T=cKDTree(BB); d=v-np.median(v[T.query(BB,k=41)[1][:,1:]],1); m0=np.median(d); s=1.4826*np.median(abs(d-m0)); D=d[abs(d-m0)<5*s]-m0; q=10**(-.4*(mag-ZP))*EE[r]*ret[r]; e=D.std()/len(n8)**.5/q; out=[]
        for lab,c in (('JWST places',used),('MUSE places',muse),('published picture',pic)):
            k=[i for i in n8 if np.isfinite(c[i,0])]; p=topx(c[k]); f=(ap(I,bad,p,r,px)-np.median(v[T.query(p,k=40)[1]],1)-m0)/q; out.append(f'{lab} (N={np.isfinite(f).sum()}) {np.nanmean(f):+.3f} +- {D.std()/np.isfinite(f).sum()**.5/q:.3f}')
        print(f'{flt} r={r}, share of the published light: '+'; '.join(out)+f'; published light = {1/e:.1f} sigma',flush=True)
print('CENTRES-DONE')
