import json,csv,numpy as np,math,warnings;warnings.filterwarnings('ignore')
from concurrent.futures import ProcessPoolExecutor
from scipy.optimize import least_squares
from ana import lc
D=json.load(open('tic.json'));O=json.load(open('res.json'))
P=lambda o:'f89' in o and o['sn62']>=6 and o['sn89']>=6 and abs(o['f62']-o['f89'])<.04
C=[o for o in O if P(o) and not o['vsx']]
def gauss(M):
    y,x=np.mgrid[:9,:9];i=np.unravel_index(np.argmax(M[1:8,1:8]),(7,7))
    f=lambda p:(p[0]*np.exp(-((x-p[1])**2+(y-p[2])**2)/2/p[3]**2)+p[4]-M).ravel()
    r=least_squares(f,[M.max(),i[1]+1,i[0]+1,.9,0],bounds=([0,-1,-1,.5,-np.inf],[np.inf,9,9,1.8,np.inf]));return r.x
def go(a):
    o,s=a
    from astroquery.mast import Tesscut;from astropy.coordinates import SkyCoord;from astropy.wcs import WCS
    ra,dec=float(o['ra']),float(o['dec'])
    h=Tesscut.get_cutouts(coordinates=SkyCoord(ra,dec,unit='deg'),size=9,sector=s)[0];w=WCS(h[2].header)
    z=np.load(f"lc/{o['tic']}_{s}.npz");t,F=z['t'],z['F'].astype('f8');fr=o[f'f{s}']
    bk=np.median(np.sort(F.reshape(len(t),-1),1)[:,:30],1)
    k=bk<np.median(bk)+5*1.4826*np.median(abs(bk-np.median(bk)));t,F,bk=t[k],F[k],bk[k];F=F-bk[:,None,None]
    ph=2*np.pi*fr*t;S,C_=np.sin(ph),np.cos(ph)
    # difference out slow trend with 6h block means
    b=np.floor(t*4).astype(int);u,inv=np.unique(b,return_inverse=True);n=np.bincount(inv)
    def hp(v): return v-(np.stack([np.bincount(inv,v[:,j]) for j in range(v.shape[1])],1)/n[:,None])[inv]
    Y=hp(F.reshape(len(t),-1));X=hp(np.c_[S,C_])
    mad=1.4826*np.median(abs(Y),0);Y=np.clip(Y,-5*mad,5*mad)
    c=np.linalg.lstsq(X,Y,rcond=None)[0];tot=c[:,[r*9+q for r in(3,4,5) for q in(3,4,5)]].sum(1);uv=tot/np.hypot(*tot)
    M=(uv@c).reshape(9,9);err=float(np.std(Y-X@c,0).mean()*np.sqrt(2/len(t)))
    g=gauss(M);sky=w.pixel_to_world(g[1],g[2]);cr,cd=float(sky.ra.deg),float(sky.dec.deg)
    sep=lambda r:3600*math.hypot((r['ra']-cr)*math.cos(math.radians(cd)),r['dec']-cd)
    nb=sorted((round(sep(r),1),r['ID'],round(r['Tmag'],1)) for r in D if abs(r['dec']-cd)<.03 and sep(r)<60)[:4]
    d=sep(dict(ra=ra,dec=dec));return o['tic'],s,round(d,1),round(M.max()/err,1),round(g[3],2),nb
if __name__=='__main__':
    with ProcessPoolExecutor(6) as p:R=list(p.map(go,[(o,s) for o in C for s in(62,89)]))
    json.dump(R,open('pix.json','w'))
    T={o['tic']:float(o['T']) for o in C}
    for r in R:print(r[0],round(T[r[0]],1),r[1],'offset',r[2],'" snr',r[3],'w',r[4],r[5])
