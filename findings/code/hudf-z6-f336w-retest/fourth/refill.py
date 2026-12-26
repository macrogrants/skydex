"""My own check, part C: does 'mask what is detected outside the central circle, refill with nearby sky' push up blank stacks?  Plain scipy labelling, no SExtractor, no sep. usage: refill.py f336w"""
import numpy as np, csv, json, sys, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy import ndimage as nd
P='PILOT/dl/'; f=sys.argv[1]; rng=np.random.default_rng(5); o=json.load(open('off.json'))['off']; cd=np.cos(np.radians(-27.7833))
h=fits.open(P+f'uvudf/hlsp_uvudf_hst_wfc3-uvis-60mas_udf-epoch3_{f}_v2.0_drz.fits',memmap=True)[0]; w=WCS(h.header,naxis=2); w.sip=None
mu={}
for l in open('WORK/muse_ten.tsv'): q=l.split('\t'); mu[int(q[2])]=(float(q[3]),float(q[4]))
pos=[(float(r['ra_jwst_frame'])+o[0]/3600/cd,float(r['dec_jwst_frame'])+o[1]/3600) for r in csv.DictReader(open('../positions.csv'))][:9]
Z=np.load('places.npz'); b=(Z['kind']==1); bra,bde=Z['ra'][b][:400],Z['de'][b][:400]
H=42; yy,xx=np.mgrid[-H:H+1,-H:H+1]*.06; cen=np.hypot(xx,yy)<.3; ap=np.hypot(xx,yy)<.3
def cut(ra,de):
    x,y=w.all_world2pix(ra,de,0); x,y=int(round(float(x))),int(round(float(y))); return np.array(h.data[y-H:y+H+1,x-H:x+H+1],float)
def clean(c,thr,filt,centre_too=False):
    m=np.median(c); s=1.4826*np.median(abs(c-m)); v=c-m; v=v[abs(v)<3*s]; c=c-m-v.mean(); s=v.std()
    d=nd.convolve(c,filt/filt.sum(),mode='nearest') if filt is not None else c
    L,n=nd.label(d>thr*s,np.ones((3,3))); k=np.bincount(L.ravel()); big=(k>=6); big[0]=False; M=big[L]
    if not centre_too: M=M&~cen
    ring=nd.binary_dilation(M,np.ones((3,3)),iterations=4)&~M; out=c.copy(); lab,n=nd.label(M,np.ones((3,3)))
    for i,sl in enumerate(nd.find_objects(lab),1):
        sl=tuple(slice(max(a.start-5,0),a.stop+5) for a in sl); q=lab[sl]==i; r=nd.binary_dilation(q,np.ones((3,3)),iterations=4)&~M[sl]
        pool=c[sl][r] if r.sum()>10 else c[ring]; out[sl][q]=rng.choice(pool,q.sum())
    return out,M.mean()
def snr(im):
    F=nd.convolve(im,ap[H-5:H+6,H-5:H+6]*1.,mode='nearest'); rr=np.hypot(xx,yy); ok=(rr>.6)&(abs(xx)<2.1)&(abs(yy)<2.1); b=F[ok]; b=rng.choice(b,2000); m=np.median(b); s=1.4826*np.median(abs(b-m)); return (F[H,H]-m)/s
conv=np.array([[1,2,1],[2,4,2],[1,2,1.]]); C=[cut(a,d) for a,d in pos]; B=[cut(a,d) for a,d in zip(bra,bde)]; B=[c for c in B if c.shape==(2*H+1,2*H+1) and (c==0).mean()<.01]; print(f,len(C),'galaxies',len(B),'blank places')
for thr,fl,nm in ((.8,None,'no filter'),(.8,conv,'3x3 filter'),(.5,conv,'3x3 filter'),(1.5,None,'no filter')):
    for ct in (False,True):
        g=[clean(c,thr,fl,ct) for c in C]; k=[clean(c,thr,fl,ct) for c in B]; a=np.array([q[0] for q in k]); s=np.array([snr(a[rng.choice(len(a),9,replace=False)].mean(0)) for _ in range(300)])
        print(f"{f} thr {thr} {nm}, {'centre masked too' if ct else 'centre kept'}: masked {np.mean([q[1] for q in k]):.1%} | nine galaxies {snr(np.mean([q[0] for q in g],0)):+.1f} sigma | blank stacks {s.mean():+.2f} +- {s.std():.2f}, above 3: {(s>3).mean():.0%}",flush=True)
