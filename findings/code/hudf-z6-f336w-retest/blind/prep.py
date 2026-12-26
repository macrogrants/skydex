# prep.py [tag] exp...: sky-subtracted e-/s images, masks and pixel maps (30 mas UVUDF grid, header coordinates); tag 'inj' adds the planted sources first
import sys; sys.path.insert(0,sys.argv[1]); from lib import *
from scipy.ndimage import median_filter,zoom
tag=sys.argv[2]
def background(d,bad,n=128):
    ny,nx=d.shape; out=np.empty_like(d)
    for x0 in (0,nx//2):
        s=d[:,x0:x0+nx//2]; m=bad[:,x0:x0+nx//2]; gy=ny//n; gx=(nx//2)//n; g=np.zeros((gy,gx)); ye=np.linspace(0,ny,gy+1).astype(int); xe=np.linspace(0,nx//2,gx+1).astype(int)
        for j in range(gy):
            for i in range(gx):
                v=s[ye[j]:ye[j+1],xe[i]:xe[i+1]][~m[ye[j]:ye[j+1],xe[i]:xe[i+1]]]
                for _ in range(8):
                    a=np.median(v); sd=1.4826*np.median(np.abs(v-a)); k=np.abs(v-a)<3*sd
                    if k.all(): break
                    v=v[k]
                g[j,i]=v.mean()
        g=median_filter(g,3,mode='nearest')
        yy=np.clip((np.arange(ny)+.5)/(ny/gy)-.5,0,gy-1); xx=np.clip((np.arange(nx//2)+.5)/((nx//2)/gx)-.5,0,gx-1)
        j=np.minimum(yy.astype(int),gy-2); i=np.minimum(xx.astype(int),gx-2); fy=(yy-j)[:,None]; fx=(xx-i)[None]
        out[:,x0:x0+nx//2]=(g[j][:,i]*(1-fy)*(1-fx)+g[j+1][:,i]*fy*(1-fx)+g[j][:,i+1]*(1-fy)*fx+g[j+1][:,i+1]*fy*fx)
    return out
def pixmap(w,ny,nx,st=8):   # exact sky mapping every st pixels, bilinear in between (checked against the full mapping)
    ys=np.r_[np.arange(0,ny-1,st),ny-1].astype(float); xs=np.r_[np.arange(0,nx-1,st),nx-1].astype(float); X,Y=np.meshgrid(xs,ys); ra,dec=w.all_pix2world(X.ravel(),Y.ravel(),0); a,b=u.wcs_world2pix(ra,dec,0)
    j=np.minimum(np.arange(ny)//st,len(ys)-2); i=np.minimum(np.arange(nx)//st,len(xs)-2); fy=((np.arange(ny)-ys[j])/(ys[j+1]-ys[j]))[:,None]; fx=((np.arange(nx)-xs[i])/(xs[i+1]-xs[i]))[None]; o=np.empty((ny,nx,2),np.float32)
    for k,g in enumerate((2*a+.5,2*b+.5)):
        g=g.reshape(X.shape); o[...,k]=g[j][:,i]*(1-fy)*(1-fx)+g[j+1][:,i]*fy*(1-fx)+g[j][:,i+1]*(1-fy)*fx+g[j+1][:,i+1]*fy*fx
    return o
u=wcs60(); info={}
if tag=='inj': from inject import add_sources
for e in sys.argv[3:]:
    with fits.open(B+f'data/flc/{e}_flc.fits') as h:
        p=h[0].header; T=p['EXPTIME']; r={k:p.get(k) for k in ['EXPTIME','EXPFLAG','FGSLOCK','GYROMODE','PA_V3','DATE-OBS','TIME-OBS','EXPSTART','PHOTFLAM','FLASHLVL','FLASHCUR','SUNANGLE']}; r['PHOTPLAM']=h[1].header['PHOTPLAM']; r['ORIENT']=h[1].header['ORIENTAT']
        for c,ext in ((2,1),(1,4)):
            d=h[ext].data.astype(np.float32); dq=h[ext+2].data
            fpm=B+f'work/{e}_{c}_pm.npy'
            if not os.path.exists(fpm):
                pm=pixmap(WCS(h[ext].header,h),*d.shape)
                np.save(fpm,pm)
            if tag=='inj': d=add_sources(d,e,c,np.load(fpm,mmap_mode='r'),T,zp(r['PHOTFLAM'],r['PHOTPLAM']))
            bad=((dq&~(64|4096))!=0)|~np.isfinite(d); cr=(dq&4096)!=0; d[~np.isfinite(d)]=0
            bg=background(d,bad|cr); r[f'sky{c}']=float(np.median(bg)); r[f'noise{c}']=float(1.4826*np.median(np.abs((d-bg)[~(bad|cr)]))); r[f'bad{c}']=float(bad.mean()); r[f'cr{c}']=float(cr.mean())
            np.save(B+f'work/{e}_{c}_d{tag}.npy',((d-bg)/T).astype(np.float32))
            if tag=='': np.save(B+f'work/{e}_{c}_m.npy',(bad*1+cr*2).astype(np.uint8))
        json.dump(r,open(B+f'work/{e}{tag}.json','w')); print(e,{k:(round(v,3) if isinstance(v,float) and v>1e-9 else v) for k,v in r.items()},flush=True)
