import sys, json, glob, numpy as np, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,'/workspace/exo-search/scripts')
from astropy.io import fits
from astropy.wcs import WCS
from exolib import detrend
B='/workspace/k2-search'
RA,DEC=71.67953,20.85952
J=json.load(open(B+'/results/e335_phot.json')); P=J['P']; T0=J['T0']+2454833.0
try:
    ch=np.load(B+'/results/e335_chain_gaia.npy'); P=float(np.median(ch[:,1])); T0=float(np.median(ch[:,0]))+2454833.0; sP=float(np.std(ch[:,1])); sT=float(np.std(ch[:,0]))
    print('ephemeris from MCMC (gaia mode): P %.6f +- %.6f  T0 %.4f +- %.4f'%(P,sP,T0-2454833,sT))
except Exception as ex:
    sP,sT=3e-5,0.004; print('using default ephemeris',ex)
allt=[];allf=[];alle=[];lab=[]
for fn in sorted(glob.glob('/var/tmp/k2-search-data/e335/tess/*astrocut.fits')):
    h=fits.open(fn); d=h[1].data; sec=int(h[0].header['SECTOR'])
    wc=WCS(h[2].header)
    x,y=wc.all_world2pix(RA,DEC,0)
    t=d['TIME']; fl=d['FLUX']; q=d['QUALITY']
    ny,nx=fl.shape[1:]; yy,xx=np.mgrid[:ny,:nx]; r=np.hypot(xx-x,yy-y)
    ok=np.isfinite(t)&(q==0)&np.isfinite(fl).all(axis=(1,2)); t=t[ok]; fl=fl[ok]
    if ok.sum()<200: print("S%d: skipped, %d good cadences"%(sec,ok.sum())); continue
    ap=r<=1.5; bk=r>=3.8
    bgs=np.median(fl[:,bk],axis=1); sap=(fl[:,ap]-bgs[:,None]).sum(axis=1)
    med=np.median(sap); cad=np.median(np.diff(t))
    fn_,tr=detrend(t,sap/med,0.5)
    sig=1.4826*np.median(np.abs(fn_-np.median(fn_)))
    print('S%d: target pix (%.2f,%.2f) cad %.0f s n=%d ap pix=%d median sap %.0f e/s sigma/pt %.2f%%'%(sec,x,y,cad*86400,len(t),ap.sum(),med,100*sig),flush=True)
    # clip upward outliers and extreme low
    keep=np.abs(fn_-1)<5*sig
    allt.append(t[keep]+2457000.0);allf.append(fn_[keep]);alle.append(np.full(keep.sum(),sig));lab.append(np.full(keep.sum(),sec))
t=np.concatenate(allt);f=np.concatenate(allf);e=np.concatenate(alle);L=np.concatenate(lab)
dur=0.05
dts=np.arange(-0.06,0.0601,0.005)
res={}
for sec in [None]+sorted(set(L.tolist())):
    ms=np.ones(len(t),bool) if sec is None else L==sec
    ns=range(int(np.floor((t[ms].min()-T0)/P)),int(np.ceil((t[ms].max()-T0)/P))+1)
    D=[];E=[];cnt=0
    for n in ns:
        tc=T0+n*P
        dd=[];ee=[]
        for dt in dts:
            mm=ms&(np.abs(t-(tc+dt))<dur/2); oo=ms&(np.abs(t-(tc+dt))>dur)&(np.abs(t-(tc+dt))<0.3)
            if mm.sum()<3 or oo.sum()<30: dd.append(np.nan);ee.append(np.nan);continue
            dd.append(np.mean(f[oo])-np.mean(f[mm])); ee.append(e[mm][0]*np.sqrt(1/mm.sum()+1/oo.sum()))
        if np.isfinite(dd).sum()>len(dts)//2: D.append(dd);E.append(ee);cnt+=1
    D=np.array(D);E=np.array(E); w=1/E**2
    sd_=np.nansum(D*w,axis=0)/np.nansum(w,axis=0); se=1/np.sqrt(np.nansum(w,axis=0))
    j0=len(dts)//2
    print('%s: %d predicted events with data; depth at predicted time %.0f +- %.0f ppm ; best in +-0.06 d: %.0f ppm at offset %.3f (%.1f sigma, look-elsewhere ~%d trials)'%('ALL' if sec is None else 'S%d'%sec,cnt,sd_[j0]*1e6,se[j0]*1e6,np.nanmax(sd_)*1e6,dts[np.nanargmax(sd_)],np.nanmax(sd_/se),len(dts)))
    res['ALL' if sec is None else str(sec)]=dict(n=cnt,d0=float(sd_[j0]*1e6),e0=float(se[j0]*1e6),dts=dts.tolist(),stack=(sd_*1e6).tolist(),err=(se*1e6).tolist())
print('2-sigma upper limit on depth at predicted time (ALL): %.0f ppm (K2 depth ~1000 ppm)'%(2*res['ALL']['e0']))
json.dump(res,open(B+'/results/e335_tess.json','w'))
np.save('/var/tmp/k2-search-data/e335/tess_lc.npy',np.array([t,f,e,L]))
