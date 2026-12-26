# hydrogen comparison: joint least-squares of (cubic bandpass) x (1 + LAB/Tsys), in 10 km/s LSR bins at the trial position; star vs mirror vs blind sky
import numpy as np,glob,json,pickle,re,sys,os,warnings; warnings.filterwarnings("ignore")
from astropy.coordinates import SkyCoord,EarthLocation
from astropy.time import Time
import astropy.units as u
from astropy.utils import iers; iers.conf.auto_download=False; iers.conf.iers_degraded_accuracy="warn"
from astropy_healpix import HEALPix
C=np.load("../data/lab_cube.npy",mmap_mode="r"); H=HEALPix(nside=512,order="ring"); V=np.arange(-150,150,10.)
GB=EarthLocation.from_geodetic(-79.83983*u.deg,38.43312*u.deg,807*u.m); AP=SkyCoord(270.9594*u.deg,30.0047*u.deg)
def lab(ra,de):
    g=SkyCoord(ra*u.deg,de*u.deg).galactic; o=[]
    for l,b in zip(np.atleast_1d(g.l),np.atleast_1d(g.b)): o.append(np.asarray(C[H.cone_search_lonlat(l,b,radius=.12*u.deg)]).mean(0))
    return np.array(o)
def vcor(ra,de,mjd):
    c=SkyCoord(ra*u.deg,de*u.deg); return c.radial_velocity_correction(obstime=Time(mjd,format="mjd"),location=GB).to_value(u.km/u.s)+20*np.cos(c.separation(AP).rad)
def fit(f,s,ra,de,mjd,L=None,T0=None):
    ra=np.atleast_1d(ra);de=np.atleast_1d(de); L=lab(ra,de) if L is None else L; vc=vcor(ra,de,mjd); o=[]
    good=(abs(f-1420.4)<1.0)&(f<1421.8); d=abs(f-1420.898); good&=d>.012; s=s/np.median(s[good])
    for i in range(len(ra)):
        v=299792.458*(1-f/1420.405752)+vc[i]; k=np.floor((v+150)/10).astype(int); g=good&(k>=0)&(k<30)
        n=np.bincount(k[g],minlength=30); y=np.bincount(k[g],s[g],30)/np.maximum(n,1); x=np.bincount(k[g],(f[g]-1420.4),30)/np.maximum(n,1); w=n>=10
        P=np.stack([np.ones(30),x,x**2,x**3],1)[w]; yy=y[w]; l=L[i][w]
        if T0: # Tsys fixed
            A=P*(1+l/T0)[:,None]; c=np.linalg.lstsq(A,yy,rcond=None)[0]; r=yy-A@c; o.append((np.sqrt((r**2).mean())*T0,T0))
        else:
            A=np.c_[P,l]; c=np.linalg.lstsq(A,yy,rcond=None)[0]; r=yy-A@c; amp=c[4]/c[0]; o.append((np.sqrt((r**2).mean()),1/amp if amp>0 else np.inf))
    return np.array(o)
if __name__=="__main__":
    scan,rows=pickle.load(open("out/scan.pkl","rb")); info={r[0]:r for r in rows}; sets,full,both,part,ordi,evf=pickle.load(open("out/sets.pkl","rb"))
    role={}
    for lab_,S in(("full",full),("both",both),("part",part),("ctl",ordi)):
        for s in S:
            for j,k in enumerate(s["k"]): role[tuple(k)]=(lab_,s["name"],"ON" if j%2==0 else "OFF")
    F={}
    for p in glob.glob("hi/*.npz"): 
        z=np.load(p); k=tuple(int(x) for x in os.path.basename(p)[:-4].split("_"))+(3,); F[k]=("set A",z["f"],z["s"],float(z["t"]))
    for p in glob.glob("../cache/hi/*.npz"):
        z=np.load(p); g=re.search(r"guppi_(\d{5})_(\d{5})_",p); k=(int(g[1]),int(g[2]),3); s=z["spec"]; s=np.median(s,0) if s.ndim==2 else s; h=json.loads(str(z["hdr"]))
        if k in F: 
            a=F[k]; q=np.interp(a[1],np.sort(z["f"]),s[np.argsort(z["f"])]); print("same scan, two readers",k,"rms rel diff %.4f"%np.std(a[2]/q-np.mean(a[2]/q))); continue
        F[k]=("set B",z["f"],s,h["tstart"])
    res=[]
    for k,(src,f,s,t) in sorted(F.items()):
        if k not in info: continue
        r=info[k]; ra,de=r[4],r[5]
        if de>0: de_m=-de
        a=fit(f,s,[ra,ra],[de,-de],t); b=fit(f,s,[ra,ra],[de,-de],t,T0=21.0); l=lab([ra,ra],[de,-de]); inf=((l[0]-l[1])**2).sum()/((l**2).sum())
        res.append(dict(k=k,src=src,name=r[2],mjd=t,dec=de,hdr=r[8] if abs(de)>1 else "na",role=role.get(k,("-","","")),rs=b[0,0],rm=b[1,0],ts=a[0,1],tm=a[1,1],inf=inf))
    pickle.dump(res,open("out/hi_res.pkl","wb"))
    for h in("mirror","other","ok"):
        R=[r for r in res if r["hdr"]==h and r["dec"]<(0 if h!="ok" else 90) and r["inf"]>.1]; m=[r for r in R if r["rm"]<r["rs"]]
        print(h,"n",len(R),"prefer mirror",len(m),"Tsys at expected median %.1f"%np.median([r["tm"] if h=="mirror" else r["ts"] for r in R]))
        for r in R:
            if (r["rm"]<r["rs"])!=(h=="mirror"): print("   odd",r["name"],r["mjd"],{q:round(float(r[q]),2) for q in("dec","rs","rm","ts","tm","inf")})
    for lab_ in("full","both","part"):
        for r in res:
            if r["role"][0]==lab_: print(lab_,r["role"][1],r["role"][2],r["name"],"%.3f dec %.1f hdr %s src %s | misfit star %.2f mirror %.2f K | Tsys star %.1f mirror %.1f | inf %.2f"%(r["mjd"],r["dec"],r["hdr"],r["src"],r["rs"],r["rm"],r["ts"],r["tm"],r["inf"]))
