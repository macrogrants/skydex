"""My own measurement on the raw GO 18004 exposures.  No resampling, no reference mosaic, no median image.
For each exposure and chip: header geometry (astropy, with distortion tables), own shift + rotation from JADES positions of F336W-bright galaxies,
plants added to the raw electrons, cosmic rays flagged from the single image alone, local sky in an annulus, sums over native pixels.
usage: extract.py i/n"""
import numpy as np, sys, os, json, warnings, time, logging; warnings.filterwarnings('ignore'); logging.disable(50)
from astropy.io import fits; from astropy.wcs import WCS; from scipy import ndimage as nd
S='WORK/second'; F=S+'/../dl/flc'
i0,n0=[int(v) for v in sys.argv[1].split('/')]; Z=np.load(S+'/targets.npz'); NM=json.load(open(S+'/names.json')); RA,DE,XY=Z['ra'],Z['dec'],Z['xy']; NP=len(RA); src=Z['src']
RAD=np.array([.15,.2,.3,.5]); PIX=.03962; SKYIN,SKYOUT=.9,2.2; H=int(2.4/PIX)
ZP=-2.5*np.log10(1.29251105e-18)-21.1-5*np.log10(3354.57)+18.692; FL=10**(-.4*(28.52-ZP))
b=open(S+'/../dl/aux/STDPSF_WFC3UV_F336W.fits','rb').read(); psf=np.frombuffer(b[2880:2880+4*56*101*101],'>f4').reshape(56,101,101).astype('f8').mean(0); g=np.arange(-50,51)/4.; rr=np.hypot(*np.meshgrid(g,g)); psf=np.where(rr<10,psf,0)
psf*=.885/(psf.sum()/16)    # 88.5 per cent of the light inside 10 pixels (0.4 arcsec)
files=sorted(f for f in os.listdir(F) if f.endswith('_flc.fits'))
cd=np.cos(np.radians(-27.7833)); ra0,de0=53.1606,-27.7833
for k,f in enumerate(files):
    e=f[:9]; out=f'{S}/ex/{e}.npz'
    if k%n0!=i0 or os.path.exists(out): continue
    t0=time.time(); h=fits.open(f'{F}/{f}',memmap=True); T=h[0].header['EXPTIME']; res=np.full((NP,4,2),np.nan,'f4'); skyv=np.full(NP,np.nan,'f4'); rows=np.full(NP,np.nan,'f4'); chipno=np.zeros(NP,'i1'); info={}
    # --- geometry of both chips and joint alignment
    px={}; dat={}; acc=[]
    for c in (1,4):
        w=WCS(h[c].header,h); x,y=w.all_world2pix(RA,DE,0,maxiter=30,tolerance=1e-3,quiet=True); u=.5/3600; x1,y1=w.all_world2pix(RA+u/cd,DE,0,quiet=True,tolerance=1e-3); x2,y2=w.all_world2pix(RA,DE+u,0,quiet=True,tolerance=1e-3)
        J=np.array([[(x1-x)/.5,(x2-x)/.5],[(y1-y)/.5,(y2-y)/.5]])   # pixels per arcsec east, north
        px[c]=(x,y,J)
    G=np.arange(-14,15)*.04; a,b0=NM['ref']; CC=np.zeros((4,29,29)); cen=np.zeros((4,2)); cnt=np.zeros(4)
    for c in (1,4):
        d=h[c].data.astype('f4'); q=h[c+2].data; bad=(q&(4|8|16|128|256|512))>0; med=np.median(d[::7,::7]); s=1.4826*np.median(abs(d[::7,::7]-med)); dat[c]=(med,s); x,y,J=px[c]
        for j in range(a,b0):
            if not(40<x[j]<4055 and 40<y[j]<2010): continue
            xi,yi=int(round(x[j])),int(round(y[j])); R=18; cut=d[yi-R:yi+R+1,xi-R:xi+R+1]-med; ok=~bad[yi-R:yi+R+1,xi-R:xi+R+1]; yy,xx=np.mgrid[-R:R+1,-R:R+1]; dx,dy=xx+xi-x[j],yy+yi-y[j]; iJ=np.linalg.inv(J[:,:,j]); E=iJ[0,0]*dx+iJ[0,1]*dy; N=iJ[1,0]*dx+iJ[1,1]*dy
            v=np.clip(cut/s,-3,6)*ok; qd=int(XY[j,0]>0)*2+int(XY[j,1]>0); kx=np.exp(-.5*((E.ravel()[:,None]-G[None])/.06)**2); ky=np.exp(-.5*((N.ravel()[:,None]-G[None])/.06)**2); m=(kx*v.ravel()[:,None]).T@ky; CC[qd]+=np.clip(m,-np.inf,60); cen[qd]+=XY[j]; cnt[qd]+=1
        del d,q,bad
    def peak(m):
        m=m-np.median(m); p=np.unravel_index(m.argmax(),m.shape); p=(min(max(p[0],1),27),min(max(p[1],1),27)); w=m[p[0]-1:p[0]+2,p[1]-1:p[1]+2]; fx=(w[2,1]-w[0,1])/(2*(2*w[1,1]-w[2,1]-w[0,1])+1e-9); fy=(w[1,2]-w[1,0])/(2*(2*w[1,1]-w[1,2]-w[1,0])+1e-9); half=(m>m.max()/2).sum()*.0016; return G[p[0]]+.04*np.clip(fx,-1,1),G[p[1]]+.04*np.clip(fy,-1,1),float(m.max()/(1.4826*np.median(abs(m-np.median(m)))+1e-9)),float(half)
    tot=peak(CC.sum(0)); Q=np.array([peak(CC[z])[:2] for z in range(4)]); cc=cen/np.maximum(cnt,1)[:,None]; w4=np.sqrt(np.maximum(cnt,1)); th=0.
    M=[];V=[]
    for z in range(4): M+=[[w4[z],0,-cc[z,1]*w4[z]],[0,w4[z],cc[z,0]*w4[z]]]; V+=[Q[z,0]*w4[z],Q[z,1]*w4[z]]
    sol=np.linalg.lstsq(np.array(M),np.array(V),rcond=None)[0]; resid=np.array([Q[z]-[sol[0]-sol[2]*cc[z,1],sol[1]+sol[2]*cc[z,0]] for z in range(4)]); info=dict(shift=[float(sol[0]),float(sol[1])],rot=float(sol[2]),all=[float(v) for v in tot],resid_mas=float(1000*np.sqrt((resid**2).mean())),n=int(cnt.sum()),t=T)
    de_=sol[0]-sol[2]*XY[:,1]; dn_=sol[1]+sol[2]*XY[:,0]   # arcsec to add to the predicted places
    rng=np.random.default_rng(1000+k)
    for c in (1,4):
        x,y,J=px[c]; x=x+J[0,0]*de_+J[0,1]*dn_; y=y+J[1,0]*de_+J[1,1]*dn_; d=h[c].data.astype('f4'); q=h[c+2].data; bad=(q&(4|8|16|128|256|512))>0; med,s=dat[c]
        a,b0=NM['plant']; jit=rng.normal(0,.01/PIX,2); yy,xx=np.mgrid[-11:12,-11:12]
        for j in range(a,b0):
            if not(15<x[j]<4080 and 15<y[j]<2035): continue
            X,Y=x[j]+jit[0],y[j]+jit[1]; xi,yi=int(round(X)),int(round(Y)); m=nd.map_coordinates(psf,[50+4*(yy+yi-Y),50+4*(xx+xi-X)],order=1,cval=0); d[yi-11:yi+12,xi-11:xi+12]+=rng.poisson(np.maximum(m,0)*FL*T)
        # cosmic rays from this image alone, relative to a coarse sky
        b8=np.where(bad,np.nan,d)[:2048,:4096].reshape(16,128,32,128).transpose(0,2,1,3).reshape(16,32,-1)[:,:,::5]; sk=np.nanmedian(b8,2); sk=nd.zoom(sk,(2051/16,4096/32),order=1,grid_mode=True,mode='nearest'); d-=sk.astype('f4'); hot=abs(d)>5*s; cr=hot|(nd.binary_dilation(hot,np.ones((3,3)))&(d>1.5*s)); good=~(cr|bad); del b8,hot,cr
        # sources out of the sky annulus
        on=(x>-70)&(x<4166)&(y>-70)&(y<2121); 
        w=WCS(h[c].header,h); far=np.ones(d.shape,bool); sx,sy=w.all_world2pix(ra0+(src[:,0]+0*src[:,0])/3600/cd,de0+src[:,1]/3600,0,quiet=True,tolerance=1e-2); y0,x0=np.mgrid[-10:11,-10:11]; disc=np.hypot(x0,y0)<=10
        for X,Y in zip(sx,sy):
            if 11<X<4084 and 11<Y<2039: xi,yi=int(round(X)),int(round(Y)); far[yi-10:yi+11,xi-10:xi+11]&=~disc
        for j in np.where(on)[0]:
            xi,yi=int(round(x[j])),int(round(y[j])); a0,a1,c0,c1=max(yi-H,0),min(yi+H+1,2051),max(xi-H,0),min(xi+H+1,4096)
            if a1-a0<20 or c1-c0<20: continue
            yy,xx=np.mgrid[a0:a1,c0:c1]; dx,dy=xx-x[j],yy-y[j]; iJ=np.linalg.inv(J[:,:,j]); R=np.hypot(iJ[0,0]*dx+iJ[0,1]*dy,iJ[1,0]*dx+iJ[1,1]*dy); D=d[a0:a1,c0:c1]; K=good[a0:a1,c0:c1]; an=(R>SKYIN)&(R<SKYOUT)&K&far[a0:a1,c0:c1]; v=D[an]
            if len(v)<800: continue
            for _ in range(4): mm=np.median(v); v=v[abs(v-mm)<3*s]
            b_=v.mean(); near=R<.6; Rn,Dn,Kn=R[near],D[near],K[near]
            for l,r in enumerate(RAD):
                f=np.clip((r-Rn)/PIX+.5,0,1); full=np.pi*(r/PIX)**2; ok=f*Kn; cc_=ok.sum()
                if (cc_>.6*full and not (np.isfinite(res[j,l,1]) and res[j,l,1]>cc_/full)): res[j,l]=((ok*(Dn-b_)).sum()/cc_*full/T,cc_/full)
            skyv[j]=b_; rows[j]=y[j] if c==1 else 2050-y[j]; chipno[j]=2 if c==1 else 1
        del d,q,bad,good,far
    np.savez(out,res=res,sky=skyv,rows=rows,chip=chipno,info=json.dumps(info)); h.close(); print(e,json.dumps(info),'positions',int(np.isfinite(res[:,2,0]).sum()),'sky e-',dat[1][0],'sd',round(dat[1][1],2),round(time.time()-t0),'s',flush=True)
print('EXTRACT-DONE')
