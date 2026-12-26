# one star or two in the VIS mosaic? usage: s7_fit.py  -> data/fits.csv and stamps in data/stamp.npz
import sys,os,glob,numpy as np,pandas as pd,sep,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import map_coordinates,spline_filter; from scipy.optimize import least_squares
L=pd.read_csv('data/elist.csv',dtype={'name':str}); H=10; yy,xx=np.mgrid[-H:H+1,-H:H+1].astype(float)
def stamp(im,x,y,h=H): i,j=int(round(x)),int(round(y)); return im[j-h:j+h+1,i-h:i+h+1].copy(),x-i,y-j
def psf_from(im,bg,rms,tx,ty):
    ob=sep.extract(im,8*rms,minarea=5,deblend_cont=.0005); fl,_,_=sep.sum_circle(im,ob['x'],ob['y'],5.); r2,_,_=sep.sum_circle(im,ob['x'],ob['y'],1.5); con=r2/fl; pk=ob['peak']
    mag=24.5-2.5*np.log10(np.maximum(fl,1e-9)); far=np.hypot(ob['x']-tx,ob['y']-ty)>12
    iso=np.array([np.sum((np.hypot(ob['x']-a,ob['y']-b)<14))==1 for a,b in zip(ob['x'],ob['y'])],dtype=bool); inn=(ob['x']>H+3)&(ob['y']>H+3)&(ob['x']<im.shape[1]-H-4)&(ob['y']<im.shape[0]-H-4)
    c=far&iso&inn&(mag>18.3)&(mag<22.3); 
    if c.sum()<2: return None,0,None
    top=np.sort(con[c])[::-1]; ref=np.median(top[:max(2,min(5,len(top)))]); k=np.flatnonzero(c&(abs(con-ref)<.045)&(ob['a']/ob['b']<1.25)); k=k[np.argsort(mag[k])][:12]
    if len(k)<2: return None,len(k),None
    S=[]; W=[]
    for it in range(3):   # shift every star to the pixel centre, average, re-centre on the mean
        S=[];W=[]
        for a in k:
            z,dx,dy=stamp(im,ob['x'][a],ob['y'][a])
            if it==0: cx,cy=dx,dy
            else: cx,cy=C[a]
            q=map_coordinates(z,[yy+H+cy,xx+H+cx],order=3,mode='nearest'); S.append(q/fl[a]); W.append(1/max(.0004,(rms*12/fl[a])**2)**.5)
        P=np.average(S,axis=0,weights=W) if len(S)<4 else np.median(S,axis=0); P=P/P.sum(); C={}
        for a in k:
            z,dx,dy=stamp(im,ob['x'][a],ob['y'][a]); r=least_squares(lambda p:((p[2]*shift(P,p[0],p[1])+p[3]-z)/rms).ravel(),[dx,dy,fl[a],0],x_scale=[.1,.1,fl[a]*.1,rms]); C[a]=(r.x[0],r.x[1])
    return P,len(k),(ob,fl,mag,con,ref,k)
def shift(P,dx,dy): return map_coordinates(P,[yy+H-dy,xx+H-dx],order=3,mode='constant')
def fit(z,P,rms,off=None,free=False,x0=(0,0)):
    """off=None: one star; off=(dx,dy) pixels: second star there (fixed, or free start). Linear in fluxes; noise = background + 3 percent PSF error"""
    sg=np.sqrt(rms**2+(z.clip(0)*.03)**2+z.clip(0)*GAINI); m=np.hypot(xx,yy)<=9
    def lin(p):
        c=[shift(P,p[0],p[1]),np.ones_like(z)]
        if off is not None: o=(p[2],p[3]) if free else off; c.insert(1,shift(P,p[0]+o[0],p[1]+o[1]))
        A=np.array([(q/sg)[m] for q in c]).T; b=(z/sg)[m]; s=np.linalg.lstsq(A,b,rcond=None)[0]; return A@s-b,s
    p0=list(x0)+(list(off) if free else []); r=least_squares(lambda p:lin(p)[0],p0,x_scale=.1,max_nfev=60); res,s=lin(r.x); return (res**2).sum(),r.x,s
GAINI=1/(3.5*560.*3)   # counts per second to variance: gain about 3.5 e/ADU, three or four 560 s exposures
R=[];ST={};G={}
def load(f):
    n=os.path.basename(f)[:-5]; e=L[L.name==n]
    if not len(e): return None
    til,ep,mode,ra,dec=open(f[:-5]+'.txt').read().strip().split(','); ep,ra,dec=float(ep),float(ra),float(dec); e=e.iloc[0]; h=fits.open(f)[0]; im=np.ascontiguousarray(h.data.astype('<f4')); w=WCS(h.header); ps=abs(h.header['CD1_1'])*3600
    bad=~np.isfinite(im)|(im==0); im[bad]=0
    try: b=sep.Background(im,mask=bad,bw=64,bh=64); im=im-b.back(); rms=float(np.median(b.rms()[~bad]))
    except Exception as x: return dict(name=n,kind=e.kind,status='empty')
    tx,ty=[float(v) for v in w.all_world2pix(ra,dec,0)]
    if not(H+3<tx<im.shape[1]-H-4 and H+3<ty<im.shape[0]-H-4): return dict(name=n,kind=e.kind,status='edge')
    try: P,ns,_=psf_from(im,b,rms,tx,ty)
    except Exception as x: P,ns=None,0
    z,dx,dy=stamp(im,tx,ty); zb=stamp(bad,tx,ty)[0]; ST[n]=z; G[n]=(e,P,z,dx,dy,tx,ty)
    d=dict(name=n,kind=e.kind,tile=til,mode=mode,epoch=ep,npsf=ns,rms=rms,ps=ps,peak=float(z.max()),nbad=int(zb.sum()),nbadc=int(zb[H-3:H+4,H-3:H+4].sum()),status='ok')
    if d['nbad']>3: d['status']='saturated core' if d['nbadc']>0 and d['nbad']<60 else 'mosaic gap'
    return d
D0=[d for d in (load(f) for f in sorted(glob.glob('data/cut/*.fits'))) if d]; LIB=[G[d['name']][1] for d in D0 if d['name'] in G and G[d['name']][1] is not None and d.get('npsf',0)>=6][:25]; print('cut-outs',len(D0),'library PSFs',len(LIB),flush=True)
SH=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,1)
for d in D0[SH[0]::SH[1]]:
    n=d['name']
    if d['status']!='ok': R.append(d); continue
    e,P,z,dx,dy,tx,ty=G[n]; rms,ps,ep=d['rms'],d['ps'],d['epoch']; d['psf']='field'; PL=[P]
    if P is None or d['npsf']<3: d['psf']='library'; PL=LIB+([P] if P is not None else [])
    dt=ep-2017.5
    if e.kind=='pair': ox=(e.x+(e.pm2ra-e.pm1ra)*dt/1000)/-ps; oy=(e.y+(e.pm2dec-e.pm1dec)*dt/1000)/ps; ox0,oy0=e.x/-ps,e.y/ps
    else:
        t=np.random.default_rng(int(n)%2**31).uniform(0,2*np.pi); s=np.random.default_rng(int(n)%2**31+1).uniform(1.5,6.5); ox,oy=s*np.cos(t),s*np.sin(t); ox0,oy0=ox,oy
    # first guess of the primary: the pixel peak or the Gaia place, both tried, both roles
    jy,jx=np.unravel_index(np.argmax(np.where(np.hypot(xx,yy)<7,z,-1)),z.shape); st=[(dx,dy),(jx-H,jy-H),(jx-H-ox,jy-H-oy)]
    dof=(np.hypot(xx,yy)<=9).sum()
    def two(o,free=False,Q=None): return min((fit(z,Q if Q is not None else P,rms,o,free,x0=a) for a in (st[0],st[1],(jx-H-o[0],jy-H-o[1]))),key=lambda r:r[0])
    if len(PL)>1:      # no good field stars: one-star fit takes its best library image, two-star fits take theirs
        o1=[min((fit(z,Q,rms,None,x0=a) for a in st[:2]),key=lambda r:r[0]) for Q in PL]; c1,p1,s1=min(o1,key=lambda r:r[0]); P=min(PL,key=lambda Q:min(two((ox,oy),True,Q)[0],two((-oy,ox),True,Q)[0]))
    else: P=PL[0]; c1,p1,s1=min((fit(z,P,rms,None,x0=a) for a in st[:2]),key=lambda r:r[0])
    c2,p2,s2=two((ox,oy)); perp=two((-oy,ox))
    best=None
    for ss in np.arange(1.,8.1,1.):     # blind search over all offsets
        for t in np.arange(0,360,max(12,60/ss)):
            o=(ss*np.cos(np.radians(t)),ss*np.sin(np.radians(t))); q=fit(z,P,rms,o,x0=p1[:2]); 
            if q[2][1]<0 or q[2][0]<0: continue
            if best is None or q[0]<best[0]: best=(*q,o)
    if best is None: bx=(np.nan,)*2; cb=np.nan; fb=np.nan
    else:
        q=fit(z,P,rms,best[3],True,x0=best[1][:2]); cb=q[0]; bx=(q[1][2],q[1][3]); fb=q[2][1]/q[2][0]
        if fb>1 : bx=(-bx[0],-bx[1]); fb=1/fb if False else fb
    d.update(tx=tx,ty=ty,gx=-ox*ps,gy=oy*ps,g_sep=np.hypot(ox,oy)*ps,chi1=c1/dof,chi2=c2/dof,chi_perp=perp[0]/dof,f1=s2[0],f2=s2[1],ratio=s2[1]/s2[0],ratio_perp=perp[2][1]/perp[2][0],chi_blind=cb/dof,bx=-bx[0]*ps,by=bx[1]*ps,fb=fb,px=p2[0]-dx,py=p2[1]-dy)
    # distance between blind offset and Gaia offset, in arcsec (either star may be the brighter one)
    d['g0x'],d['g0y']=-ox0*ps,oy0*ps; d['miss0']=min(np.hypot(d['bx']-d['g0x'],d['by']-d['g0y']),np.hypot(d['bx']+d['g0x'],d['by']+d['g0y'])) if best is not None else np.nan
    d['miss']=min(np.hypot(d['bx']-d['gx'],d['by']-d['gy']),np.hypot(d['bx']+d['gx'],d['by']+d['gy'])) if best is not None else np.nan
    R.append(d); ST[n]=z; print(n,e.kind,{k:(round(v,3) if isinstance(v,float) else v) for k,v in d.items() if k in('npsf','g_sep','chi1','chi2','miss0','chi_blind','ratio','miss','peak','nbad')},flush=True)
pd.DataFrame(R).merge(L.drop_duplicates('name').drop(columns=['kind','ra','dec','epoch','mode','file_path','file_name','tile_index']),on='name',how='left').to_csv(f'data/fits_{SH[0]}.csv',index=False); np.savez_compressed(f'data/stamp_{SH[0]}.npz',**{('s'+k):v for k,v in ST.items()})
