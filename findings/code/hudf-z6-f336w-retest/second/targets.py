"""My own target list: ten galaxies (+ 5x5 offset grid), blank places, planted places, alignment references, faint catalogue galaxies."""
import numpy as np, json, warnings; warnings.filterwarnings('ignore')
from astropy.table import Table; from scipy.spatial import cKDTree
S='WORK/second'; P='PILOT'
rng=np.random.default_rng(20261224); ra0,de0=53.1606,-27.7833; cd=np.cos(np.radians(de0))
C=Table.read(P+'/dl/uvudf/cat.fits'); print(len(C),[c for c in C.colnames if 'F336W' in c or 'F435W' in c or c in('RA','DEC','ID')][:20])
J=np.load(P+'/out/jades.npz'); ja,jd,jf=J['ra'],J['dec'],J['f200']
xy=lambda a,d:np.c_[(np.asarray(a)-ra0)*cd*3600,(np.asarray(d)-de0)*3600]
ca,cde=np.array(C['RA'],'f8'),np.array(C['DEC'],'f8')
# own frame offset UVUDF -> JADES from bright isolated pairs
cx,jx=xy(ca,cde),xy(ja,jd); br=jf>300; t=cKDTree(jx[br]); d,i=t.query(cx+np.array([.06,-.26]),distance_upper_bound=.4); ok=np.isfinite(d); off=np.median(jx[br][i[ok]]-cx[ok],0); print('UVUDF->JADES offset arcsec',off,'from',ok.sum())
cx=cx+off
m336=np.array(C['MAG_F336W'] if 'MAG_F336W' in C.colnames else C[[c for c in C.colnames if 'F336W' in c and 'MAG' in c.upper()][0]],'f8')
m435=np.array(C['MAG_F435W'] if 'MAG_F435W' in C.colnames else C[[c for c in C.colnames if 'F435W' in c and 'MAG' in c.upper()][0]],'f8')
pos=json.load(open(P+'/out/pos_jades.json')); import csv
bl={r['name']:(float(r['ra_jwst_frame']),float(r['dec_jwst_frame'])) for r in csv.DictReader(open(S+'/../blind/positions.csv'))}
ten=np.array([xy(*bl['G%d'%k])[0] for k in range(1,11)]); print('G6, G8: picture position minus MUSE (rounded) position:',ten[5]-xy(*pos['G6'])[0],ten[7]-xy(*pos['G8'])[0])
allx=np.vstack([cx,jx[jf>1]]); T=cKDTree(allx)
# blanks inside +-78 arcsec square rotated: keep generous, coverage decides later
q=rng.uniform(-90,90,(60000,2)); q=q[T.query(q)[0]>.8]; q=q[cKDTree(ten).query(q)[0]>1.5]
# thin so that apertures do not overlap (>0.75 arcsec apart)
keep=[]; tt=cKDTree(q); used=np.zeros(len(q),bool)
for k in range(len(q)):
    if used[k]: continue
    keep.append(k); used[tt.query_ball_point(q[k],.75)]=True
q=q[keep]; print(len(q),'blank places'); plant=q[:600]; blank=q[600:6600]
iso=T.query(cx,k=2)[0]
ref=np.where((m336>21)&(m336<26.0))[0]; d,i=cKDTree(jx[jf>30]).query(cx[ref]); r=jx[jf>30][i[d<.15]]; rm=m336[ref][d<.15]; print(len(r),'alignment references')
gx=cKDTree(cx); nn=gx.query(cx,k=2)[0][:,1]; fa=np.where((nn>1.0)&(m435>25)&(m435<29.5))[0]; print(len(fa),'galaxies chosen by F435W')
o=np.array([(a*.1,b*.1) for a in range(-2,3) for b in range(-2,3)]); grid=(ten[:,None]+o[None]).reshape(-1,2)
name={}; L=[('grid',grid),('blank',blank),('plant',plant),('ref',r),('faint',cx[fa])]; n=0; A=[]
for k,v in L: name[k]=(n,n+len(v)); n+=len(v); A.append(v)
A=np.vstack(A); np.savez(S+'/targets.npz',xy=A,ra=ra0+A[:,0]/3600/cd,dec=de0+A[:,1]/3600,refmag=rm,m435=m435[fa],m336=m336[fa],src=allx,ten=ten,cux=np.c_[ca,cde][fa],off=off); json.dump(name,open(S+'/names.json','w')); print(name)
