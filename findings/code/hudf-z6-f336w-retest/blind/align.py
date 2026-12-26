# align.py <ref.npy on the crop grid, flux per 30 mas pixel> <out.json> <start.json or -> exp... : shift, rotation, scale of every exposure against a reference, plus extra blur
import sys; sys.path.insert(0,'WORK/blind/scripts')
from phot import *
from scipy.ndimage import spline_filter,map_coordinates
from drizzle.resample import Drizzle
ref=np.load(sys.argv[1]).astype(np.float32); out=sys.argv[2]; start=json.load(open(sys.argv[3])) if sys.argv[3]!='-' else {}
X0,Y0,NX,NY=G['x0'],G['y0'],G['nx'],G['ny']; C=cat()
s=(C['MAG_F336W']<26.3)&(C['MAG_F336W']>19)&(C['FLUX_F336W']/C['FLUXERR_F336W']>8); sx=C['X'][s]-1-X0; sy=C['Y'][s]-1-Y0; mag=C['MAG_F336W'][s]; k=(sx>30)&(sy>30)&(sx<NX-30)&(sy<NY-30); sx,sy,mag=sx[k],sy[k],mag[k]
spl=spline_filter(np.nan_to_num(ref),order=3,output=np.float32); xc,yc=X0+NX/2,Y0+NY/2
def samp(x,y): return map_coordinates(spl,[y,x],order=3,prefilter=False,mode='constant')
def single(e):
    D=Drizzle(kernel='turbo',out_shape=(NY,NX),fillval='0',disable_ctx=True)
    for c in (2,1):
        pm=np.load(B+f'work/{e}_{c}_pm.npy').astype(float); pm[...,0]-=X0; pm[...,1]-=Y0; m=np.load(B+f'work/{e}_{c}_m.npy')
        D.add_image(np.load(B+f'work/{e}_{c}_d.npy'),1.,pm,weight_map=(m==0).astype(np.float32),pixfrac=1.0,in_units='cps',iscale=RATIO**2,pixel_scale_ratio=RATIO)
    return D.out_img,D.out_wht
res={}
if os.path.exists(out): res=json.load(open(out))
star=np.zeros((NY,NX),bool)
for x,y in zip(sx,sy): star[max(0,int(y)-20):int(y)+21,max(0,int(x)-20):int(x)+21]=True
for e in sys.argv[4:]:
    if e in res: continue
    import time
    while not os.path.exists(B+f'work/{e}.json'): time.sleep(5)
    im,wt=single(e); sig=1.4826*np.median(np.abs(im[(wt>.5)][::50]))
    if e in start: t=dict(start[e])
    else:   # coarse shift: cross-correlation of clipped, 2x2 binned images
        q=lambda a:a[:NY//2*2,:NX//2*2].reshape(NY//2,2,NX//2,2).sum((1,3))
        a=np.fft.rfft2(np.clip(q(np.where(star,ref,0)),0,.05)); b=np.fft.rfft2(np.clip(q(im),-6*sig,6*sig)); cc=np.fft.irfft2(a*np.conj(b),s=(NY//2,NX//2)); L=60
        w=np.roll(np.roll(cc,L,0),L,1)[:2*L+1,:2*L+1]; j,i=np.unravel_index(w.argmax(),w.shape); t=dict(dx=2.*(i-L),dy=2.*(j-L),rot=0.,scl=0.,xc=xc,yc=yc); t['peak']=float((w.max()-np.median(w))/(1.4826*np.median(abs(w-np.median(w)))))
        del a,b,cc
    H=13; oy,ox=np.mgrid[-H:H+1,-H:H+1]
    for it in range(6):
        rows=[]
        for x,y in zip(sx,sy):
            # header-frame position of the source, then the stamp there; the model is the reference seen through the transform
            u,v=x+X0-t['xc']-t['dx'],y+Y0-t['yc']-t['dy']; hx=u+t['rot']*v-t['scl']*u+t['xc']-X0; hy=v-t['rot']*u-t['scl']*v+t['yc']-Y0
            ix,iy=int(round(hx)),int(round(hy))
            if ix<H+1 or iy<H+1 or ix>=NX-H-1 or iy>=NY-H-1: continue
            sl=(slice(iy-H,iy+H+1),slice(ix-H,ix+H+1)); d=im[sl]; w=wt[sl]>.4
            if w.mean()<.6: continue
            P=np.stack([ox+ix+X0,oy+iy+Y0],-1).astype(float); q=apply_tr(P,t); X,Y=q[...,0]-X0,q[...,1]-Y0
            m=samp(X,Y); gx=(samp(X+.5,Y)-samp(X-.5,Y)); gy=(samp(X,Y+.5)-samp(X,Y-.5)); xx=samp(X+1,Y)+samp(X-1,Y)-2*m; yy=samp(X,Y+1)+samp(X,Y-1)-2*m; xy=(samp(X+1,Y+1)+samp(X-1,Y-1)-samp(X+1,Y-1)-samp(X-1,Y+1))/4
            A=np.stack([m,np.ones_like(m),gx,gy,xx/2,yy/2,xy],-1); W=w.copy(); n4=4
            for _ in range(4):
                p,*_r=np.linalg.lstsq(A[W][:,:n4],d[W],rcond=None); r=d-A[...,:n4]@p; W=w&(np.abs(r)<4.5*np.sqrt(sig**2+(.12*np.abs(m*p[0]))**2))
            if W.sum()<200 or p[0]<=0: continue
            cv=np.linalg.inv(A[W][:,:n4].T@A[W][:,:n4])*sig**2; p7,*_r=np.linalg.lstsq(A[W],d[W],rcond=None); c7=np.linalg.inv(A[W].T@A[W])*sig**2
            # d ~ a*ref(p - delta): the coefficient of the gradient is +shift the model needs, in reference pixels
            rows.append((x,y,p[2]/p[0],p[3]/p[0],np.sqrt(cv[2,2])/p[0],np.sqrt(cv[3,3])/p[0],p[0],p7[4]/p7[0],p7[5]/p7[0],p7[6]/p7[0],np.sqrt(c7[4,4])/p7[0],np.sqrt(cv[0,0])))
        r=np.array(rows); ex=np.hypot(r[:,4],.05); ey=np.hypot(r[:,5],.05); g=(r[:,4]<.8)&(r[:,5]<.8)&(np.hypot(r[:,2],r[:,3])<6)
        U=(r[:,0]+X0-xc)/1000; V=(r[:,1]+Y0-yc)/1000; free=g.sum()>=12 and it>=1
        for _ in range(6):
            # dx = a + scl*U - rot*V, dy = b + scl*V + rot*U
            z=np.zeros(g.sum()); o=z+1; M=np.r_[np.c_[o,z,-V[g],U[g]]/ex[g][:,None],np.c_[z,o,U[g],V[g]]/ey[g][:,None]]; yv=np.r_[r[g,2]/ex[g],r[g,3]/ey[g]]
            if not free: M=M[:,:2]
            q,*_r=np.linalg.lstsq(M,yv,rcond=None); q=np.r_[q,np.zeros(4-len(q))]
            rx=r[:,2]-q[0]+q[2]*V-q[3]*U; ry=r[:,3]-q[1]-q[2]*U-q[3]*V; g2=(r[:,4]<.8)&(r[:,5]<.8)&(np.abs(rx)<np.maximum(3.5*ex,.4))&(np.abs(ry)<np.maximum(3.5*ey,.4))
            if (g2==g).all() or g2.sum()<6: break
            g=g2
        t['dx']+=q[0]; t['dy']+=q[1]; t['rot']+=q[2]/1000; t['scl']+=q[3]/1000
        if np.hypot(q[0],q[1])<.01 and it>=2: break
    w7=1/np.hypot(r[:,10],.3)**2; hi=g&(r[:,6]>.3); wm=lambda v:float(np.sum(v[hi]*w7[hi])/w7[hi].sum()); wa=1/np.hypot(r[:,11]/1,.03)**2
    t.update(n=int(g.sum()),rmsx=float(1.4826*np.median(abs(rx[g]))),rmsy=float(1.4826*np.median(abs(ry[g]))),errx=float(1/np.sqrt((1/ex[g]**2).sum())),erry=float(1/np.sqrt((1/ey[g]**2).sum())),amp=float(np.median(r[g,6])),ampw=float((r[g,6]*wa[g]).sum()/wa[g].sum()),bxx=wm(r[:,7]),byy=wm(r[:,8]),bxy=wm(r[:,9]),berr=float(1/np.sqrt(w7[hi].sum())),sig=float(sig))
    res[e]=t; json.dump(res,open(out,'w'),indent=0); print(e,{k:(round(v,5) if k in('rot','scl') else round(v,3)) for k,v in t.items() if k not in('xc','yc')},flush=True)
