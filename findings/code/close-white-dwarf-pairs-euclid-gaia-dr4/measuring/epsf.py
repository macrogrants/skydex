"""Effective star image of Euclid VIS mosaics from single white dwarfs, fine grid (0.025 arcsec), mean + K variation images; one-star and two-star fits.
Functions: load(name), train(stars), fit1, fit2, plant."""
import numpy as np,glob,os
from astropy.io import fits
import scipy.sparse as sp
from scipy.sparse.linalg import lsqr
from scipy.optimize import least_squares
H=9; OS=3; RG=int(H*OS*1.42)+4; G=2*RG+1      # half width of fitted box in pixels, grid steps per pixel, grid half size
yy,xx=np.mgrid[-H:H+1,-H:H+1]; MASK=(np.hypot(xx,yy)<H+.3); PX=xx[MASK].astype(float); PY=yy[MASK].astype(float)
GAIN=3.5*2264.; FLOOR=.012          # electrons per (ADU/s) for 4 x 566 s (approximate); share of the model added as error
def load(f,big=False):
    h=[x for x in fits.open(f) if x.data is not None][0]; d=h.data.astype(float); c=np.array(d.shape)//2; r=14
    if not np.isfinite(d).all() or (d==0).mean()>.05: return None
    q=d[c[0]-r:c[0]+r+1,c[1]-r:c[1]+r+1]; yy2,xx2=np.mgrid[-r:r+1,-r:r+1]; y,x=np.unravel_index(np.argmax(np.where(np.hypot(xx2,yy2)<=8,q,-9)),q.shape); y+=c[0]-r; x+=c[1]-r
    if min(y,x)<H+3 or y>d.shape[0]-H-4 or x>d.shape[1]-H-4: return None
    Y,X=np.indices(d.shape); rr=np.hypot(Y-y,X-x); bg=d[(rr>20)]; b=np.median(bg); s=1.4826*np.median(abs(bg-b)); st=d[y-H:y+H+1,x-H:x+H+1]-b
    return dict(z=st[MASK],sky=max(s,5e-4),dy=y-c[0],dx=x-c[1],peak=st.max(),pa=0.,img=d-b,yx=(y,x))
def bspl(t):   # cubic B-spline weights at the 4 nodes around t (fraction in 0..1)
    return np.stack([(1-t)**3,3*t**3-6*t**2+4,-3*t**3+3*t**2+3*t+1,t**3],-1)/6
def idx(x0,y0,a=0.,px=PX,py=PY):   # nodes and weights so that value(pixel) = sum w * coef[node]
    ca,sa=np.cos(np.radians(a)),np.sin(np.radians(a)); dx,dy=px-x0,py-y0; u=(ca*dx+sa*dy)*OS+RG; v=(ca*dy-sa*dx)*OS+RG; iu=np.clip(np.floor(u).astype(int),1,G-3); iv=np.clip(np.floor(v).astype(int),1,G-3); wu=bspl(np.clip(u-iu,0,1)); wv=bspl(np.clip(v-iv,0,1))
    J=((iv[:,None,None]+np.arange(-1,3)[None,:,None])*G+(iu[:,None,None]+np.arange(-1,3)[None,None,:])).reshape(len(px),16); W=(wv[:,:,None]*wu[:,None,:]).reshape(len(px),16); return J,W
def ev(C,x0,y0,a=0.):   # all K+1 images of coefficient set C (K+1,G*G) at the pixels -> (npix,K+1)
    J,W=idx(x0,y0,a); return np.einsum('kpn,pn->pk',C[:,J],W)
def err(s,m): return np.sqrt(s['sky']**2+np.clip(m,0,None)/GAIN+(FLOOR*np.clip(m,0,None))**2+(FLOOR*.05*max(m.max(),0))**2)
def fit1(s,C,Sw,it=3):   # one star; weights of the variation images carry a Gaussian prior with widths Sw
    K=len(C)-1; m=np.clip(s['z'],0,None); p=np.r_[s.get('p1',np.r_[0,0,s['z'].sum(),np.zeros(K)])[:3],np.zeros(K)]
    for _ in range(it):
        e=err(s,m); f=lambda p:np.r_[(p[2]*(ev(C,p[0],p[1],s['pa'])@np.r_[1,p[3:]])-s['z'])/e,p[3:]/Sw]
        r=least_squares(f,p,x_scale=np.r_[.1,.1,abs(p[2])*.1+1e-9,Sw],method='trf',max_nfev=40); p=r.x; m=p[2]*(ev(C,p[0],p[1],s['pa'])@np.r_[1,p[3:]])
    return p,2*r.cost,m
def fit2(s,C,Sw,m0=None,starts=8):   # two stars with the same star image; returns separation (arcsec), angle, ratio, chi2
    K=len(C)-1; p1,c1,m1=fit1(s,C,Sw); e=err(s,m1); best=None; F=p1[2]
    def f(p):
        k=np.r_[1,p[6:]]; return np.r_[(p[2]*(ev(C,p[0],p[1],s['pa'])@k)+p[5]*(ev(C,p[3],p[4],s['pa'])@k)-s['z'])/e,p[6:]/Sw]
    lo=np.r_[-4,-4,0,-7,-7,0,-8*Sw]; hi=np.r_[4,4,3*F,7,7,3*F,8*Sw]
    for r0,fr in ((1.5,.4),(3.5,.15)):
        for t in np.arange(starts)*2*np.pi/starts:
            q=np.r_[p1[0]-fr*r0*np.cos(t),p1[1]-fr*r0*np.sin(t),F*(1-fr),p1[0]+(1-fr)*r0*np.cos(t),p1[1]+(1-fr)*r0*np.sin(t),F*fr,p1[3:]]
            try: r=least_squares(f,np.clip(q,lo+1e-6,hi-1e-6),bounds=(lo,hi),x_scale=np.r_[.1,.1,.1*F,.1,.1,.1*F,Sw],max_nfev=25)
            except Exception: continue
            if best is None or r.cost<best.cost: best=r
    r=least_squares(f,best.x,bounds=(lo,hi),x_scale=np.r_[.1,.1,.1*F,.1,.1,.1*F,Sw],max_nfev=80); p=r.x
    if p[5]>p[2]: p=np.r_[p[3:6],p[:3],p[6:]]
    dx,dy=p[3]-p[0],p[4]-p[1]; return dict(c1=c1,c2=2*r.cost,sep=.1*np.hypot(dx,dy),pa=np.degrees(np.arctan2(-dx,dy))%360,ratio=p[5]/p[2],p=p,p1=p1)
def smoothmat(w=1.):   # second differences on the coefficient grid
    D=sp.diags([1.,-2.,1.],[0,1,2],shape=(G-2,G)); I=sp.identity(G); return w*sp.vstack([sp.kron(I,D),sp.kron(D,I)]).tocsr()
def train(S,K=4,rounds=7,lam=.02,log=None):
    n=len(S); Sm=smoothmat(lam*np.sqrt(n)); C=None; use=np.ones(n,bool)
    for s in S:
        z=np.clip(s['z'],0,None)*(np.hypot(PX,PY)<3); s['p1']=np.r_[(z*PX).sum()/z.sum(),(z*PY).sum()/z.sum(),s['z'].sum()]
    r2=(np.add.outer((np.arange(G)-RG)**2,(np.arange(G)-RG)**2)/OS**2).ravel(); W=None
    for it in range(rounds):
        k=0 if it<3 else min(K,2*(it-2))
        if C is not None and len(C)<k+1:   # start new variation images from the leading patterns of the residuals on the coarse stamps
            new=np.random.default_rng(it).normal(size=(k+1-len(C),G*G))*C[0]*.05
            if k>=2 and len(C)==1:   # size and stretch patterns
                c0=C[0].reshape(G,G); gy,gx=np.gradient(c0); gyy,gyx=np.gradient(gy); gxy,gxx=np.gradient(gx); new=np.stack([(gxx+gyy).ravel(),(gxx-gyy).ravel(),gxy.ravel()][:k+1-len(C)])
            C=np.vstack([C,new]); W=np.c_[W,np.zeros((n,k+1-W.shape[1]))]
        if C is not None:
            Sw=np.full(len(C)-1,1e3)
            for i,s in enumerate(S): p,c,m=fit1(s,C,Sw,it=1); s['p1']=p[:3]; W[i]=np.r_[1,p[3:]]; s['chi']=c/len(PX); s['m']=m
            q=np.array([s['chi'] for s in S]); use=q<np.median(q)+5*1.4826*np.median(abs(q-np.median(q)))
            if log: print(log,'round',it,'K',len(C)-1,'chi2 per pixel median %.2f, 90%% %.2f, used %d of %d'%(np.median(q),np.quantile(q,.9),use.sum(),n),flush=True)
        else: W=np.ones((n,1))
        for inner in range(1 if len(W[0])==1 else 3):   # alternate images and weights
            rows=[];b=[]
            for i,s in enumerate(S):
                if not use[i]: continue
                J,B=idx(s['p1'][0],s['p1'][1],s['pa']); m=np.clip(s.get('m',s['z']),0,None); e=err(s,m)/s['p1'][2]; o=np.repeat(np.arange(len(PX)),16)
                M=sp.csr_matrix(((B/e[:,None]).ravel(),(o,J.ravel())),shape=(len(PX),G*G)); rows.append(sp.hstack([M*w for w in W[i]])); b.append(s['z']/s['p1'][2]/e)
            kk=W.shape[1]; A=sp.vstack(rows+[sp.kron(sp.identity(kk),Sm/np.median(e) *.02)]).tocsr(); b=np.r_[np.concatenate(b),np.zeros(kk*Sm.shape[0])]
            x=lsqr(A,b,x0=None if C is None else C.ravel(),iter_lim=150)[0]; C=x.reshape(kk,G*G)
            if kk>1:
                for i,s in enumerate(S):
                    E=ev(C,s['p1'][0],s['p1'][1],s['pa']); e=err(s,np.clip(s['m'],0,None))/s['p1'][2]; w=np.linalg.lstsq(E[:,1:]/e[:,None],(s['z']/s['p1'][2]-E[:,0])/e,rcond=None)[0]; W[i,1:]=w
                mu=np.median(W[use,1:],0); C[0]+=mu@C[1:]; W[:,1:]-=mu; U,sv,Vt=np.linalg.svd(C[1:],full_matrices=False); a=W[:,1:]@U*sv; sd=np.maximum(1.4826*np.median(abs(a[use]),0),1e-9); C[1:]=Vt*sd[:,None]; W[:,1:]=a/sd
        n0=C[0].sum()/OS**2; C=C/n0
    Sw=np.full(len(C)-1,1.5); return C,Sw
def cut(img,y,x): return img[y-H:y+H+1,x-H:x+H+1][MASK]
def plant(a,B,sep,ang,ratio,rng):   # add a second REAL star (one of B) shifted by whole pixels only; picks the B star whose sub-pixel phase gives the wanted offset best
    v=np.r_[-sep*10*np.sin(np.radians(ang)),sep*10*np.cos(np.radians(ang))]; best=[]
    for j in rng.permutation(len(B)):
        b=B[j]
        if b['name']==a['name'] or b['p1'][2]<ratio*a['p1'][2] or abs((b['pa']-a['pa']+180)%360-180)>15: continue   # same roll, or the star images are turned against each other
        d=v-(b['p1'][:2]-a['p1'][:2]); n=np.round(d).astype(int); y,x=b['yx'][0]-n[1],b['yx'][1]-n[0]
        if min(y,x)<H or y>=b['img'].shape[0]-H or x>=b['img'].shape[1]-H: continue
        best.append((np.hypot(*(d-n)),j,y,x,n))
    if not best: return None
    q,j,y,x,n=min(best,key=lambda t:t[0]); b=B[j]; g=ratio*a['p1'][2]/b['p1'][2]; t=dict(a); t['z']=a['z']+g*cut(b['img'],y,x); t['sky']=np.hypot(a['sky'],g*b['sky']); w=b['p1'][:2]+n-a['p1'][:2]; t['true']=(.1*np.hypot(*w),np.degrees(np.arctan2(-w[0],w[1]))%360,ratio)
    m=t['z'].argmax(); return t   # position start is refitted from the brightest pixel of the first star
