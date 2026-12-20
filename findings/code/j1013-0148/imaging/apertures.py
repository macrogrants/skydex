from match import read,rows,dist
from scipy.spatial import cKDTree
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.wcs import WCS
from astropy.stats import mad_std
import numpy as np, csv
from pathlib import Path
center=np.array([153.415105,-1.806748])
scale=3600*np.array([np.cos(np.radians(center[1])),1.])
def coords(data,fields):return np.array([[float(r[k]) for k in fields] for r in data])
def save(f,x):
 with open(f,'w') as o:
    w=csv.DictWriter(o,fieldnames=x[0].keys());w.writeheader();w.writerows(x)
uk=read('uk11b.csv');vh=read('vhs.tsv');ps=read('ps1.csv')
target=coords(rows,['ra','dec'])
catalogs=[(uk,['ra','dec']),(vh,['RAJ2000','DEJ2000']),(ps,['raStack','decStack'])]
pos=np.vstack([target]+[coords(*a) for a in catalogs])
rng=np.random.default_rng(13051)
grid=np.mgrid[-101:102:4,-101:102:4].reshape(2,-1).T
g=grid+rng.uniform(-.6,.6,grid.shape)
g=g[(np.linalg.norm(g,axis=1)<100)&(cKDTree((pos-center)*scale).query(g)[0]>4.)]
blank=center+g/scale
def measure(im,w,p,radii=(.75,1.,1.25)):
 x,y=w.world_to_pixel(SkyCoord(p[:,0],p[:,1],unit='deg'))
 pix=np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))*3600
 a=int(np.ceil(5/pix))+1
 iy,ix=np.mgrid[-a:a+1,-a:a+1].reshape(2,-1)
 res=[]
 for b in range(0,len(x),130):
    xb=x[b:b+130,None];yb=y[b:b+130,None]
    xx=np.rint(xb).astype(int)+ix;yy=np.rint(yb).astype(int)+iy
    dx=xx-xb;dy=yy-yb
    cut=im[yy,xx]
    d=np.hypot(dx,dy)*pix
    sky=np.nanmedian(np.where((d>3)&(d<5),cut,np.nan),axis=1)
    ok=np.hypot(ix,iy)<max(radii)/pix+1.6
    dx=dx[:,ok];dy=dy[:,ok];cut=cut[:,ok]-sky[:,None]
    dr=np.array([np.hypot(dx+ox,dy+oy)*pix for ox in np.arange(-.4,.5,.2) for oy in np.arange(-.4,.5,.2)])
    res.append(np.column_stack([np.sum(cut*(dr<r).mean(axis=0),axis=1) for r in radii]))
 return np.vstack(res)
bands=['UKY','UKJ1','UKJ2','UKH','UKK','Y','J','Ks']
def image(name):
    with np.load(name+'.npz') as t:
        w=WCS(fits.Header.fromstring(str(t['wcs'])))
        return t['im'],w
def caldata(name):
 ukband=name.startswith('UK')
 if ukband:
    cat,col=catalogs[0]
    key={'UKY':'y','UKJ1':'j_1','UKJ2':'j_2','UKH':'h','UKK':'k'}[name]+'apermag3'
    err=key+'err'
    flag='mergedclass'
    if name=='UKJ2' and sum(float(r.get(key) or -1)>0 for r in cat)<5:key='j_1apermag3';err=key+'err'
 else:cat,col=catalogs[1];key=name+'ap3';err='e_'+key;flag='Mclass'
 ok=[r for r in cat if r[key].strip() and 13.5<float(r[key])<19.5 and float(r[err])<.095 and int(r[flag]) in [-1,-2] and np.linalg.norm((coords([r],col)[0]-center)*scale)<111 and np.min(np.linalg.norm((coords([r],col)[0]-target)*scale,axis=1))>5]
 return coords(ok,col),np.array([float(r[key]) for r in ok]),key
if __name__=='__main__':
 summary=[];stds=[];cal=[]
 for name in bands:
    im,w=image(name)
    stars,mags,key=caldata(name)
    f=measure(im,w,np.vstack([target,blank,stars]))
    a=f[3:3+len(g)];med=np.median(a,axis=0);std=mad_std(a,axis=0)
    f-=med
    st=f[3+len(g):,1];good=st>0
    zero=mags[good]+2.5*np.log10(st[good]);zp=np.median(zero)
    for p,m,s in zip(stars,mags,st):cal.append(dict(band=name,ra=p[0],dec=p[1],ref=key,mag=m,counts=s,zp=m+2.5*np.log10(s) if s>0 else ''))
    print(name,'ref',key,len(stars),'ZP, MAD',round(zp,3),round(mad_std(zero),3),'scores',np.round(f[:3,1]/std[1],2),flush=True)
    stds.append(f[:3+len(g)]/std)
    for m,v in zip('ABC',f[:3]):
        ss=v/std
        summary.append(dict(band=name,member=m,count=v[1],sky_sigma=std[1],snr=ss[1],snr075=ss[0],snr125=ss[2],nstar=len(zero),zp=zp,zp_mad=mad_std(zero),vega_at_3sigma_or_more=zp-2.5*np.log10(v[1]) if ss[1]>=3 else '',vega_5sigma_depth=zp-2.5*np.log10(5*std[1])))
 save('forced.csv',summary);save('calibrators.csv',cal)
 stds=np.array(stds);stats=[]
 for label,subset in [('all',stds),('UK',stds[:5]),('VHS',stds[5:]),('JHK',stds[[1,2,3,4,6,7]]),('noJ2',stds[[0,1,3,4,5,6,7]])]:
    total=subset.mean(axis=0)
    norm=(total-np.median(total[3:],axis=0))/mad_std(total[3:],axis=0)
    print(label,len(blank),norm[:3].round(2))
    for m,v in zip('ABC',norm[:3]):stats.append(dict(stack=label,member=m,snr=v[1],snr075=v[0],snr125=v[2],nblank=len(blank),equal_or_higher=(norm[3:,1]>=v[1]).sum()))
 save('stack.csv',stats)
 np.savetxt('controls.csv',np.column_stack([blank,stds[:,3:,1].T]),delimiter=',',header='ra,dec,'+','.join(bands),comments='')
