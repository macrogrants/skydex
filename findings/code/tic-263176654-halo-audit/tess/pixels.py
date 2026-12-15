from measure import *
import zipfile,io
from astropy.wcs import WCS
from scipy.ndimage import shift
def extract(k):
    s=int(k[1:-4])
    with zipfile.ZipFile(k) as z:
        h=fits.open(io.BytesIO(z.read(z.namelist()[0])))
    f=h[1].data
    assert h[1].header['BJDREFI']==2457000 and h[1].header['TIMESYS']=='TDB'
    ok=(f['QUALITY']==0)&np.isfinite(f['TIME'])&np.isfinite(f['FLUX']).all(axis=(1,2))
    t=f['TIME'][ok]
    d=f['FLUX'][ok].astype(float)
    dt=(np.median(t)+2457000-2451545)/365.25-16
    g={row['source_id']:row for row in csv.DictReader(open('near.csv'))}
    def advance(id):
        row=g[id];dec=float(row['dec'])
        return [float(row['ra'])+dt*float(row['pmra'])/3.6e6/np.cos(np.deg2rad(dec)),dec+dt*float(row['pmdec'])/3.6e6]
    a,b=WCS(h[2].header).all_world2pix([advance(id) for id in ['4631496645276178048','4631495885066016128']],0)
    y,x=np.indices((9,9))
    r=np.hypot(x-a[0],y-a[1])
    bg=np.c_[np.ones(81),x.flatten()-4,y.flatten()-4]
    med=np.median(d,axis=0)
    sky=(r>=2.8)&(r<4.25)&(med<np.median(med)+15)
    im=med-(bg@np.linalg.lstsq(bg[sky.ravel()],med[sky],rcond=None)[0]).reshape(9,9)
    im[r>3]=0
    im[im<0]=0
    model=np.c_[im.ravel(),shift(im,(b-a)[::-1]).ravel(),bg]
    core=(np.maximum(abs(x-np.round(a[0])),abs(y-np.round(a[1])))<=2)
    matrix=np.linalg.pinv(model[core.ravel()])[:2]
    flux=d[:,core]@matrix.T
    # Gaussian test profile, shifted relative to same WCS and estimated target photocenter
    center=np.array([(x*im).sum(),(y*im).sum()])/im.sum()
    ratio=[]
    for pos in [center,center+b-a]:
        prf=np.exp(-.5*((x-pos[0])**2+(y-pos[1])**2)/.77**2)
        ratio.append(np.diff(-matrix@(prf[core]/prf.sum()*im.sum()))[0])
    return s,t,flux,ratio,np.linalg.norm(a-b),center-a
def run():
    pix={};rat={}
    for k in sorted(glob.glob('s[0-9]*.zip')):
        if k in ['s27.zip','s67.zip','s94.zip']: continue # no star in median image, no QLP
        s,t,flux,ratio,sep,delta=extract(k)
        pix[s]=t,flux
        rat[s]=ratio
        print(s,len(t),round(sep,3),np.round(delta,3),np.round(ratio,3))
    ph=np.r_[0,.497,.5,.4983,null()]
    all_depth=[]
    for i in range(2):
        ids,d=depths({s:(t,flux[:,i]) for s,(t,flux) in pix.items()},P,E,ph)
        all_depth.append(d)
    a,b=all_depth
    for key,mask in [('early',ids[:,0]<=55),('late',(ids[:,0]>55)&(ids[:,0]<=93)),('new',ids[:,0]>93),('all',ids[:,0]>0)]:
        print(key,'n',np.isfinite(a[mask,0]).sum())
        dif=a[mask]-b[mask]
        for lab,arr in [('target',a[mask]),('neighbor',b[mask]),('contrast',dif)]:
            score=np.nanmedian(arr,axis=0)
            print(lab,'primary,0.497,0.5,0.4983',np.round(score[:4]),'null>=primary',sum(score[4:]>=score[0]),'null scatter',round(np.nanmedian(abs(score[4:]-np.nanmedian(score[4:])))*1.4826))
        for i in range(2):
            fac=np.array([rat[s][i] for s,n in ids[mask]])[:,None]
            print('Gaussian injection',i,np.mean((-1)**i*np.nanmedian(dif[:,4:]+1500*fac,axis=0)>0))
    with open('pixels.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['sector','cycle','target_ppm','nbr_ppm','target_sec497_ppm','target_sec500_ppm'])
        for k,u,v in zip(ids,a,b):
            if np.isfinite(u[:3]).any(): w.writerow([*k,u[0],v[0],u[1],u[2]])
if __name__=='__main__':run()
