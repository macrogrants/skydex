"""places for part B, all in the frame of the 2012 mosaic: 0 galaxies, 1 blanks, 2 planted, 3 known leakers, 4 faint F435W-chosen objects (detector-loss test), 5 galaxies at MUSE places"""
import numpy as np, csv, json, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from scipy.spatial import cKDTree
P='PILOT/dl/'; T='WORK/'; o=json.load(open('off.json'))['off']; cd=np.cos(np.radians(-27.7833)); rng=np.random.default_rng(101)
c=fits.open(P+'uvudf/cat.fits')[1].data; ur,ud=np.array(c['RA'],float),np.array(c['DEC'],float); m3=np.array(c['MAG_F336W'],float); mb=np.array(c['MAG_F435W'],float); fw=np.array(c['FWHM'],float)
j=fits.open(P+'jades/hlsp_jades_jwst_nircam_goods-s-deep_photometry_v2.0_catalog.fits',memmap=True); t=j['CIRC'].data; jr,jd,jf=np.array(t['RA'],float)+o[0]/3600/cd,np.array(t['DEC'],float)+o[1]/3600,np.array(t['F200W_CIRC2'],float)
pos=[(float(r['ra_jwst_frame'])+o[0]/3600/cd,float(r['dec_jwst_frame'])+o[1]/3600) for r in csv.DictReader(open('../positions.csv'))]
mu={}
for l in open(T+'muse_ten.tsv'): q=l.split('\t'); mu[int(q[2])]=(float(q[3]),float(q[4]))
mus=[mu[i] for i in (3089,837,3281,3739,7974,8138,8462,8163,6326,3930)]
near=cKDTree(np.r_[np.c_[ur*cd,ud],np.c_[jr*cd,jd][np.nan_to_num(jf,nan=9)>1]]*3600); tu=cKDTree(np.c_[ur*cd,ud]*3600)
g=np.array(pos); R0,D0=g[:,0].mean(),g[:,1].mean()
a=R0+rng.uniform(-95,95,200000)/3600/cd; b=D0+rng.uniform(-95,95,200000)/3600; k=near.query(np.c_[a*cd,b]*3600)[0]>.8; a,b=a[k][:2400],b[k][:2400]; print('blank places',k.mean(),len(a))
i=np.where((mb>26.5)&(mb<29.3)&(m3<90)&(abs(ur-R0)*cd*3600<95)&(abs(ud-D0)*3600<95))[0]; d=tu.query(np.c_[ur[i]*cd,ud[i]]*3600,k=2)[0][:,1]; i=i[d>1.]; i=rng.choice(i,min(900,len(i)),replace=False)
al=np.where((m3>21)&(m3<26.2)&(fw<25))[0]; print('alignment objects',len(al),'faint objects',len(i),'FWHM pct',np.percentile(fw,[10,50,90]))
lk=[(53.0,0)]; L=np.array([[53.167901,-27.797952]])   # HUDF-1181371 as printed in the Skydex entry
ra=np.r_[g[:,0],a[:1900],a[1900:2400],L[:,0],ur[i],[m[0] for m in mus]]; de=np.r_[g[:,1],b[:1900],b[1900:2400],L[:,1],ud[i],[m[1] for m in mus]]; kind=np.r_[np.zeros(10),np.ones(1900),np.full(500,2),[3],np.full(len(i),4),np.full(10,5)].astype(int)
np.savez('places.npz',ra=ra,de=de,kind=kind,ar=ur[al],ad=ud[al],mb=np.r_[np.zeros(2411),mb[i],np.zeros(10)],m3=np.r_[np.zeros(2411),m3[i],np.zeros(10)],uid=np.r_[np.zeros(2411),np.array(c['ID'])[i],np.zeros(10)]); print(len(ra),'places')
