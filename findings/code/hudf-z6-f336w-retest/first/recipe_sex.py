"""The published stacking recipe (Saha et al. 2026, section 3) with the original SExtractor program, on the UVUDF v2.0 mosaics the paper used.
5 arcsec cutouts; SExtractor per cutout (threshold, 6 connected pixels); everything detected outside r=0.3 arcsec masked and refilled with random unmasked pixels from around it; sky = Gaussian mean of random apertures; mean stack;
centre flux in r=0.3 arcsec against 200 random apertures on the stack; repeated 50 times (new refills).
usage: recipe_sex.py f336w|f275w   -> prints one block per SExtractor setting, saves out/recipe_sex_BAND.json"""
import numpy as np,warnings,logging,json,sys,os,subprocess,shutil; warnings.filterwarnings('ignore'); logging.disable(logging.CRITICAL)
from astropy.io import fits; from astropy.wcs import WCS; from astropy.table import Table; from scipy import ndimage as nd; from multiprocessing import Pool
T='WORK'; P='PILOT'
b=sys.argv[1]; NB=int(os.environ.get('NBLANK',400)); rng=np.random.default_rng(33); n=41; yy,xx=np.mgrid[-n:n+1,-n:n+1]; rr=np.hypot(xx,yy); CEN_=rr<=5.0
def tophat(r,S=9): h=int(r)+2; q=(np.arange((2*h+1)*S)+.5)/S-.5-h; return ((q[None,:]**2+q[:,None]**2)<r*r).reshape(2*h+1,S,2*h+1,S).mean((1,3))
AP=tophat(5.); SKY=tophat(.67)   # r=0.3 arcsec; aperture of the size of the star image (FWHM 0.08 arcsec)
SH=os.environ['SEXSHARE']; TMP=f'{T}/tmp/{b}'; os.makedirs(TMP,exist_ok=True)
def sexrun(job):   # segmentation map of one cutout
    c,i,cfg=job; f=f'{TMP}/{os.getpid()}_{i}'; fits.writeto(f+'.fits',c.astype('f4'),overwrite=True); thr,filt,back=cfg
    a=[os.environ['SEX'],f+'.fits','-c',SH+'/default.sex','-PARAMETERS_NAME',T+'/code/min.param','-FILTER_NAME',f'{SH}/{filt or "default.conv"}','-FILTER','Y' if filt else 'N','-STARNNW_NAME',SH+'/default.nnw','-CATALOG_NAME',f+'.cat','-DETECT_THRESH',str(thr),'-ANALYSIS_THRESH',str(thr),'-DETECT_MINAREA','6','-BACK_SIZE',str(back),'-CHECKIMAGE_TYPE','SEGMENTATION','-CHECKIMAGE_NAME',f+'.seg','-VERBOSE_TYPE','QUIET']
    subprocess.run(a,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); s=fits.getdata(f+'.seg').astype('i4'); [os.remove(f+x) for x in ('.fits','.cat','.seg')]; return s
def refill(c,seg,centre_too,r):   # mask + refill + sky; returns cleaned cutout
    m=(seg>0) if centre_too else (seg>0)&~CEN_; free=(seg==0)&~CEN_; f=c.copy()
    for l in np.unique(seg[m]):
        k=(seg==l)&m; a=nd.binary_dilation(k,iterations=4)&free; src=c[a] if a.sum()>=8 else c[free]; f[k]=r.choice(src,k.sum())
    q=nd.convolve(f,SKY,mode='nearest')/SKY.sum(); q=q[3:-3:2,3:-3:2].ravel()
    for _ in range(3): q=q[abs(q-np.median(q))<3*q.std()]
    return f-q.mean()
OK=(rr>12)&(abs(xx)<35)&(abs(yy)<35)
def centre(st,r):
    A=nd.convolve(st,AP,mode='nearest'); q=r.choice(A[OK],200)
    for _ in range(3): q=q[abs(q-np.median(q))<3.5*q.std()]
    return A[n,n]-q.mean(),q.std()
if __name__=='__main__':
    open(T+'/code/min.param','w').write('NUMBER\n'); CEN=json.load(open(P+'/out/centres_uvudf_px.json')); C=Table.read(P+'/dl/uvudf/cat.fits'); p=f'{P}/dl/uvudf/hlsp_uvudf_hst_wfc3-uvis-60mas_udf-epoch3_{b}_v2.0_'
    h=fits.open(p+'drz.fits')[0]; im=np.nan_to_num(h.data.astype('f4')); rms=fits.open(p+'rms.fits')[0].data; w=WCS(h.header,naxis=2); w.sip=None; fl=h.header['PHOTFLAM']/1e-20; cut=lambda x,y:im[y-n:y+n+1,x-n:x+n+1].astype('f8'); Gal=[cut(*CEN[g]) for g in CEN]
    # blank places: more than 0.8 arcsec from every UVUDF source (what "devoid of known sources at the centre" says), whole cutout at normal depth
    from scipy.spatial import cKDTree; sub=rms[::7,::7]; lim=1.25*np.median(sub[(sub>0)&(sub<1)&np.isfinite(sub)]); X,Y=w.wcs_world2pix(C['RA'],C['DEC'],0); tr=cKDTree(np.c_[X,Y]); B=[]
    while len(B)<NB:
        x,y=rng.integers(60,5190,2); r=rms[y-n-9:y+n+10,x-n-9:x+n+10]
        if np.isfinite(r).all() and (r>0).all() and (r<lim).all() and tr.query([x,y])[0]>.8/.06: B.append(cut(x,y))
    del im,rms,sub
    # pure noise with the same pixel-to-pixel correlation: mean power spectrum of the blank cutouts, values beyond 3 sigma cut first
    ps=0; s0=[]
    for c in B: s=1.4826*np.median(abs(c-np.median(c))); s0.append(s); d=np.clip(c-np.median(c),-3*s,3*s); ps=ps+abs(np.fft.fft2(d))**2/NB
    s0=np.median(s0); Z=[]
    for _ in range(NB): q=np.fft.ifft2(np.fft.fft2(rng.normal(size=(83,83)))*np.sqrt(ps)/83).real; Z.append(q*s0/(1.4826*np.median(abs(q-np.median(q)))))
    CLAIM=dict(f275w=(6.92*.855,5.0),f336w=(3.74*.855,7.0))[b]; print(f'{b}: pixel noise {s0:.5f} e-/s; claim inside r=0.3: {CLAIM[0]:.2f}e-20 erg/s/cm2/A, {CLAIM[1]} sigma',flush=True); res=[]
    plain=[centre(np.mean([c-np.median(c) for c in Gal],0),rng) for _ in range(50)]; print(f'no masking: galaxies {np.mean([q[0] for q in plain])*fl:+.2f}e-20 = {np.mean([q[0]/q[1] for q in plain]):+.1f} sigma')
    with Pool(int(os.environ.get('NP',3))) as pool:
        for cfg in [(.8,'default.conv',64),(.8,None,64),(.8,None,32),(.7,None,64),(.6,None,64),(.5,'default.conv',64),(.4,'default.conv',64),(.8,'gauss_1.5_3x3.conv',64),(.5,'gauss_2.0_5x5.conv',64)]:
            S=[pool.map(sexrun,[(c,i,cfg) for i,c in enumerate(L)],chunksize=10) for L in (Gal,B,Z)]; fr=[np.mean([((s>0)&~CEN_).mean() for s in q]) for q in S]; row=dict(band=b,thr=cfg[0],filter=cfg[1],back=cfg[2],masked_gal=fr[0],masked_blank=fr[1],masked_noise=fr[2]); hit=np.array([(s>0)[CEN_].any() for s in S[1]])
            for nm,ct in (('recipe',False),('repaired',True)):
                g=np.array([centre(np.mean([refill(c,s,ct,rng) for c,s in zip(Gal,S[0])],0),rng) for _ in range(50)]); row[nm+'_gal']=(float(g[:,0].mean()*fl),float((g[:,0]/g[:,1]).mean()))
                for lab,L,q in (('blank',B,S[1]),('noise',Z,S[2])):
                    R=np.array([[refill(c,s,ct,rng) for c,s in zip(L,q)] for _ in range(3)]); sets=[('',np.arange(NB))]
                    if lab=='blank' and nm=='recipe': sets+=[('_clean_centre',np.where(~hit)[0])]
                    for sf,ids in sets:
                        if len(ids)<15: row[f'{nm}_{lab}{sf}']=None; continue
                        z=np.array([centre(np.mean(R[t%3][rng.choice(ids,9,replace=False)],0),rng) for t in range(2000)]); q2=z[:,0]/z[:,1]; row[f'{nm}_{lab}{sf}']=dict(N=len(ids),mean=float(q2.mean()),sd=float(q2.std()),gt3=float((q2>3).mean()),gt5=float((q2>5).mean()),ge_gal=float((q2>=row[nm+'_gal'][1]).mean()),ge_claim=float((q2>=CLAIM[1]).mean()),flux=float(z[:,0].mean()*fl),flux_sd=float(z[:,0].std()*fl))
            res.append(row); f=lambda d:'too few places' if d is None else f"{d['mean']:+.2f} +- {d['sd']:.2f} (N={d['N']}, >3: {d['gt3']:.1%}, >5: {d['gt5']:.1%}, >=claimed S/N {d['ge_claim']:.1%}, flux {d['flux']:+.2f}e-20)"
            print(f"\nthreshold {cfg[0]} filter {cfg[1]} mesh {cfg[2]}: masked galaxies {fr[0]:.1%} blank {fr[1]:.1%} noise {fr[2]:.1%}\n  recipe: galaxies {row['recipe_gal'][0]:+.2f}e-20 = {row['recipe_gal'][1]:+.1f} sigma | blank {f(row['recipe_blank'])} | clean centres {f(row['recipe_blank_clean_centre'])} | pure noise {f(row['recipe_noise'])}\n  repaired: galaxies {row['repaired_gal'][0]:+.2f}e-20 = {row['repaired_gal'][1]:+.1f} sigma | blank {f(row['repaired_blank'])} | pure noise {f(row['repaired_noise'])}",flush=True); json.dump(res,open(f'{T}/out/recipe_sex_{b}.json','w'),indent=0)
