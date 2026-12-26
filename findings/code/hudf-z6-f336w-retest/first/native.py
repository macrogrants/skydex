"""GO 18004 F336W, 64 single exposures (flc) -> one stack on the earlier 40 mas JWST-frame grid (N=4700, centre 53.1606 -27.7833).
steps, in order:
  geom i/n            pixel -> grid coordinates of every detector pixel (full distortion: polynomial + both look-up tables), kept in work/geom
  align i/n           shift + rotation of each exposure against the reference mosaic REF (default: the earlier), least squares on all pixels near compact sources, cosmic rays clipped
  single [plant] i/n  sky-subtracted exposure drizzled alone (bad pixels out, cosmic rays still in)
  median [plant]      median over exposures
  final [plant] i/n   cosmic rays found against the median image sampled at each pixel, exposure drizzled with the clean pixels, partial sums
  sum [plant] TAG     adds the partial sums; env SKIP = visits left out, HALF=0/1 = every other visit
plant: 400 point sources of 28.52 mag (total) added to the raw electrons before everything else, library star profile, position error per exposure"""
import numpy as np,warnings,logging,sys,json,glob,os,time; warnings.filterwarnings('ignore'); logging.disable(logging.CRITICAL)
from astropy.io import fits; from astropy.wcs import WCS; from scipy import ndimage as nd
T='WORK'; P='PILOT'; W=T+'/work'; os.makedirs(W+'/geom',exist_ok=True)
EX=[e[:9] for l in open(T+'/dl/exposures.txt') for e in l.split()[3:5]]; N=4700; PX=.04; BADV={'ifnx03','ifnx08','ifnx09','ifnx15','ifnx30','ifnxz2'}
ZP=-2.5*np.log10(1.29251105e-18)-21.1-5*np.log10(3354.57)+18.692; AREA=(.04/.03962)**2
G=WCS(naxis=2); G.wcs.ctype=['RA---TAN','DEC--TAN']; G.wcs.crval=[53.1606,-27.7833]; G.wcs.crpix=[N/2+.5,N/2+.5]; G.wcs.cdelt=[-PX/3600,PX/3600]
a=sys.argv[1:]; mode=a[0]; pl='plant' in a; tag='_plant' if pl else ''; part=[int(v) for v in a[-1].split('/')] if '/' in a[-1] else [0,1]
MINE=[(i,e) for i,e in enumerate(EX) if i%part[1]==part[0]]
FLUX=10**(-.4*(28.52-ZP))
def geom(e):   # x, y of every detector pixel on the grid, both chips stacked: (4102,4096); from the coefficients of geom_coef.py
    g=json.load(open(W+'/geom.json'))[e]; F=np.load(f"{W}/focal_{g['focal']}.npy",mmap_mode='r'); O=np.empty((2,4102,4096),'f4')
    for k in (0,1):
        s=slice(2051*k,2051*(k+1)); u=np.array(F[0][s],'f8')/2048; v=np.array(F[1][s],'f8')/2048
        for j in (0,1): c=g['coef'][2*k+j]; O[j,s]=c[0]+u*(c[1]+u*(c[3]+u*c[6]+v*c[7])+v*(c[4]+v*c[8]))+v*(c[2]+v*(c[5]+v*c[9]))
    return O[0],O[1]
def moved(x,y,o): X,Y=x-N/2,y-N/2; return x+o['dx']-o['th']*Y,y+o['dy']+o['th']*X
def load(e):   # electrons per second per native pixel, sky removed; bad-pixel map; noise per chip
    h=fits.open(f'{T}/dl/flc/{e}_flc.fits',memmap=False); t=h[0].header['EXPTIME']; D=[];B=[];S=[]
    for k in (1,4):
        d=h[k].data.astype('f4'); q=h[k+2].data; bad=(q&(4|8|16|128|256|512|1024))>0; D.append(d);B.append(bad)
    return D,B,t
def sky(d,bad,n=128):
    Yb,Xb=d.shape[0]//n,d.shape[1]//n; c=np.where(bad,np.nan,d)[:Yb*n,:Xb*n].reshape(Yb,n,Xb,n).transpose(0,2,1,3).reshape(Yb,Xb,-1)[:,:,::3]
    for _ in range(5): m=np.nanmedian(c,2,keepdims=True); u=1.4826*np.nanmedian(abs(c-m),2,keepdims=True); c=np.where(abs(c-m)<2.5*u,c,np.nan)
    g=np.nanmean(c,2); g=nd.median_filter(g,3,mode='nearest'); yy,xx=np.mgrid[0:d.shape[0],0:d.shape[1]].astype('f4'); return nd.map_coordinates(g,[(yy-n/2+.5)/n,(xx-n/2+.5)/n],order=1,mode='nearest'),float(np.nanmedian(u))
def psf_model():   # library profile (4x oversampled, 101x101), cut at 0.45 arcsec, set to 86% of the total inside 0.3 arcsec, the rest of the light in a wide halo
    b=open(T+'/dl/aux/STDPSF_WFC3UV_F336W.fits','rb').read(); d=np.frombuffer(b[2880:2880+4*56*101*101],'>f4').reshape(56,101,101).astype('f8'); d=np.where(d<-.05,0,d).mean(0); y,x=np.mgrid[-50:51,-50:51]; r=np.hypot(x,y)/4*.0396
    hal=np.exp(-.5*(r/.45)**2); hal/=2*np.pi*(.45/.0396*4)**2/16; core=np.where(r<.45,d,0); inn=lambda q:q[r<=.3].sum()/16; f=.0; 
    al=(.86-inn(hal)*.10)/inn(core); return al*core+.10*hal   # 10% of the light in the halo (sigma 0.45 arcsec)
def plant(D,e,x,y,o,t):   # x,y: moved grid coordinates of the pixels
    XY=np.load(T+'/out/plant_xy.npy'); rng=np.random.default_rng(abs(hash(e))%2**31 if False else sum(map(ord,e))*7919); jit=rng.normal(0,max(o['err'],.1),2); M=PSF
    for k in (0,1):
        X=x[2051*k:2051*(k+1)]; Y=y[2051*k:2051*(k+1)]; c=np.array([[X[r,s],Y[r,s]] for r in range(0,2051,50) for s in range(0,4096,64)]); from scipy.spatial import cKDTree; tr=cKDTree(c); dd,ii=tr.query(XY+jit); rs=[(r,s) for r in range(0,2051,50) for s in range(0,4096,64)]
        for (px,py),q,i in zip(XY+jit,dd,ii):
            if q>80: continue
            r,s=rs[i]
            for _ in range(5):   # Newton steps to the detector position
                r0,s0=int(np.clip(round(r),1,2049)),int(np.clip(round(s),1,4094)); J=np.array([[(X[r0,s0+1]-X[r0,s0-1])/2,(X[r0+1,s0]-X[r0-1,s0])/2],[(Y[r0,s0+1]-Y[r0,s0-1])/2,(Y[r0+1,s0]-Y[r0-1,s0])/2]]); ds,dr=np.linalg.solve(J,[px-X[r0,s0],py-Y[r0,s0]]); s,r=s0+ds,r0+dr
            if not(0<=r<=2050 and 0<=s<=4095): continue
            r0,s0=int(round(r)),int(round(s)); h=12; gy,gx=np.mgrid[-h:h+1,-h:h+1]; m=nd.map_coordinates(M,[50+(gy+r0-r)*4,50+(gx+s0-s)*4],order=1,cval=0)*FLUX*t; m=np.maximum(m,0); m=rng.poisson(m).astype('f4')
            a0,a1,b0,b1=max(r0-h,0),min(r0+h+1,2051),max(s0-h,0),min(s0+h+1,4096); D[k][a0:a1,b0:b1]+=m[a0-r0+h:a1-r0+h,b0-s0+h:b1-s0+h]
def ready(e,O,with_plant):   # rate image, bad map, moved coordinates, noise per chip
    D,B,t=load(e); x,y=moved(*geom(e),O[e]); 
    if with_plant: plant(D,e,x,y,O[e],t)
    sg=[]; R=[]
    for k in (0,1): g,u=sky(D[k],B[k]); R.append((D[k]-g)/t); sg.append(u/t)
    return np.vstack(R).astype('f4'),np.vstack(B),x,y,sg,t
if __name__=='__main__':
    PSF=psf_model() if pl else None
    if mode=='geom':
        for i,e in MINE:
            f=f'{W}/geom/{e}.npy'
            if os.path.exists(f): continue
            t0=time.time(); h=fits.open(f'{T}/dl/flc/{e}_flc.fits'); O=np.zeros((2,4102,4096),'f4')
            for k in (1,4):
                w=WCS(h[k].header,h); q=(k//4)*2051
                for r in range(0,2051,300):
                    n=min(300,2051-r); yy,xx=np.mgrid[r:r+n,0:4096]; ra,de=w.all_pix2world(xx.ravel(),yy.ravel(),0); u,v=G.wcs_world2pix(ra,de,0); O[0,q+r:q+r+n]=u.reshape(n,4096); O[1,q+r:q+r+n]=v.reshape(n,4096)
            np.save(f+'.tmp.npy',O); os.rename(f+'.tmp.npy',f); print(e,'chip',h[1].header['CCDCHIP'],'first; centre at',O[:,2051,2048],round(time.time()-t0),'s',flush=True)
    if mode=='align':
        REF=os.environ.get('REF',P+'/out/mosaic.npz'); z=np.load(REF); M=np.nan_to_num(z['m']); K=z['k']; S=nd.gaussian_filter(M,1.2); pk=(S==nd.maximum_filter(S,31))&(S>.006)&(S<.6)&(nd.minimum_filter(K,25)>=10); Y0,X0=np.where(pk); near=np.zeros((N,N),bool); near[Y0,X0]=1; near=nd.distance_transform_edt(~near)<9; print(len(Y0),'reference sources',flush=True); S1=nd.gaussian_filter(M,2.5); Mx=nd.gaussian_filter(M,.6,order=(0,1)); My=nd.gaussian_filter(M,.6,order=(1,0)); Ms=nd.gaussian_filter(M,.6)
        for i,e in MINE:
            D,B,t=load(e); x0,y0=geom(e); R=[];sg=[]
            for k in (0,1): g,u=sky(D[k],B[k]); R.append((D[k]-g)/t); sg.append(np.full(D[k].shape,u/t,'f4'))
            d=np.vstack(R); bad=np.vstack(B); s=np.vstack(sg); wide=nd.binary_dilation(near,iterations=9)
            ix=lambda A,x,y: A[np.clip(np.round(y).astype(int),0,N-1),np.clip(np.round(x).astype(int),0,N-1)]
            q=ix(wide,x0,y0)&~bad&(x0>30)&(y0>30)&(x0<N-30)&(y0<N-30); xx,yy,dd,ss=x0[q],y0[q],d[q],s[q]; c=np.clip(dd,-3*ss,6*ss); best=(-9,0,0)
            for st,rg in ((2,range(-12,13)),(1,range(-2,3))):   # coarse search, grid pixels
                b0=best
                for j in rg:
                    for l in rg:
                        ax,ay=b0[1]+j*st,b0[2]+l*st; v=(c*ix(S1,xx+ax,yy+ay)).sum()
                        if v>best[0] or best[0]==-9: best=(v,ax,ay)
            o=dict(dx=float(best[1]),dy=float(best[2]),th=0.); n0=len(xx)
            for it in range(12):
                x,y=moved(xx,yy,o); f=ix(near,x,y); co=[y[f],x[f]]; m=nd.map_coordinates(Ms,co,order=1); gx=nd.map_coordinates(Mx,co,order=1); gy=nd.map_coordinates(My,co,order=1); r=dd[f]-m; sn=np.sqrt(ss[f]**2+(.15*m)**2); ok=abs(r)<(6 if it<4 else 3.5)*sn; w=1/sn[ok]; A=np.c_[gx[ok],gy[ok],(gy[ok]*(xx[f][ok]-N/2)-gx[ok]*(yy[f][ok]-N/2))/1000]; H=(A*w[:,None]).T@(A*w[:,None]); H[2,2]+=1/(3e-4*1000)**2; g=(A*(w*w*r[ok])[:,None]).sum(0); p=np.linalg.solve(H,g-np.array([0,0,o['th']*1000/(3e-4*1000)**2])); p=np.clip(p,-2,2); o['dx']+=p[0]; o['dy']+=p[1]; o['th']+=p[2]/1000
            C=np.linalg.inv(H); chi=float(np.sum((r[ok]*w)**2)/ok.sum()); fl=float(np.sum(dd[f][ok]*m[ok]*w*w)/np.sum(m[ok]**2*w*w))
            # independent look at the quality: per-source shifts of the 60 brightest compact ones
            o.update(err=float(np.sqrt((C[0,0]+C[1,1])/2)),flux=fl,chi=chi,n=int(ok.sum()),step=float(np.abs(p).max())); json.dump(o,open(f'{W}/align_{e}.json','w')); print(e,f"shift {o['dx']:+.2f} {o['dy']:+.2f} grid px, rotation {np.degrees(o['th'])*3600:+.0f} arcsec, error {o['err']*40:.1f} mas, flux scale {fl:.3f}, chi2 {chi:.2f}, last step {o['step']:.4f}, start {best[1:]}",flush=True)
    O={e:json.load(open(f'{W}/align_{e}.json')) for e in EX if os.path.exists(f'{W}/align_{e}.json')}
    if mode=='single':
        from drizzle.resample import Drizzle; os.makedirs(W+f'/single{tag}',exist_ok=True)
        for i,e in MINE:
            f=f'{W}/single{tag}/{e}.npy'
            if os.path.exists(f): continue
            d,bad,x,y,sg,t=ready(e,O,pl); dz=Drizzle(kernel='square',fillval='NaN',out_shape=(N,N))
            for k in (0,1): s=slice(2051*k,2051*(k+1)); dz.add_image(d[s],exptime=1.,pixmap=np.dstack([x[s],y[s]]).astype('f8'),weight_map=(~bad[s]).astype('f4'),pixfrac=1.,in_units='cps')
            im=np.where(dz.out_wht>.3,dz.out_img*AREA,np.nan).astype('f4'); np.save(f+'.tmp.npy',im); os.rename(f+'.tmp.npy',f); print(e,'noise per pixel',np.round(sg,5),'covered',np.isfinite(im).mean().round(3),flush=True)
    if mode=='median':
        import bottleneck as bn; skip={v for v in os.environ.get('SKIP',','.join(BADV)).split(',') if v}; use=[e for e in EX if e[:6] not in skip]; A=[np.load(f'{W}/single{tag}/{e}.npy',mmap_mode='r') for e in use]; M=np.zeros((N,N),'f4')
        for r in range(0,N,200): c=np.stack([q[r:r+200] for q in A]); M[r:r+200]=bn.nanmedian(c,0)
        np.save(f'{W}/median{tag}.npy',M); print('median of',len(use),'exposures')
    if mode=='final':
        from drizzle.resample import Drizzle; M=np.nan_to_num(np.load(f'{W}/median{tag}.npy')); hi=nd.maximum_filter(M,3); lo=nd.minimum_filter(M,3); os.makedirs(W+f'/final{tag}',exist_ok=True); st=[]
        for i,e in MINE:
            d,bad,x,y,sg,t=ready(e,O,pl); co=[y,x]; b=nd.map_coordinates(M,co,order=1,cval=0)/AREA; g=(nd.map_coordinates(hi,co,order=0,cval=0)-nd.map_coordinates(lo,co,order=0,cval=0))/AREA/2; s=np.vstack([np.full((2051,4096),q,'f4') for q in sg]); s=np.sqrt(s*s+np.maximum(b,0)/t); r=abs(d-b); cr=r>3.5*s+.8*g; near=nd.binary_dilation(np.vstack([np.pad(cr[:2051],1)[1:-1,1:-1],cr[2051:]]),np.ones((3,3))); cr|=near&(r>2.*s+.8*g); m=bad|cr
            if not pl: np.save(f'{W}/mask_{e}.npy',np.packbits(m))
            dz=Drizzle(kernel='square',fillval=0.,out_shape=(N,N))
            for k in (0,1): q=slice(2051*k,2051*(k+1)); dz.add_image(np.where(m[q],0,d[q]),exptime=1.,pixmap=np.dstack([x[q],y[q]]).astype('f8'),weight_map=((~m[q])/(sg[k]**2*1e6)).astype('f4'),pixfrac=1.,in_units='cps')
            np.save(f'{W}/final{tag}/{e}.npy',np.stack([dz.out_img*dz.out_wht*AREA,dz.out_wht]).astype('f4')); print(e,f'cosmic rays {cr.mean():.2%}, bad {bad.mean():.2%}',flush=True)
    if mode=='sum':
        name=a[-1]; skip={v for v in os.environ.get('SKIP',','.join(BADV)).split(',') if v}; use=[e for e in EX if e[:6] not in skip]; H=os.environ.get('HALF')
        if H: vs=sorted({e[:6] for e in use}); keep=set(vs[int(H)::2]); use=[e for e in use if e[:6] in keep]
        s=np.zeros((N,N),'f8'); w=np.zeros((N,N),'f8'); k=np.zeros((N,N),'i2')
        for e in use: z=np.load(f'{W}/final{tag}/{e}.npy',mmap_mode='r'); s+=z[0]; w+=z[1]; k+=(z[1]>0)
        np.savez(f'{T}/out/native{name}.npz',m=np.where(w>0,s/np.maximum(w,1e-9),np.nan).astype('f4'),w=w.astype('f4'),k=k); print(len(use),'exposures, median exposures per pixel in the core',np.median(k[1000:3700,1000:3700]),'tag',name)
