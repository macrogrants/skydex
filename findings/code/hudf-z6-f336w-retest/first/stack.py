"""GO 18004 F336W: 64 single exposures -> one stack on the 40 mas JWST-frame grid.  Ordinary processor version (numba), the same steps as native.py / gpu_stack.py.
  stack.py align i/n                shift + rotation of each exposure against the earlier mosaic (combine18004.py)            -> work/al_E.json
  stack.py single [plant] i/n       each exposure drizzled alone (cosmic rays still in)                    -> work/singles[_plant].npy
  stack.py median [plant]           median over the good visits                                            -> work/median[_plant].npy
  stack.py final [plant] i/n        cosmic rays against the median, drizzle of the clean pixels, partial sums
  stack.py sum [plant] n            adds the n parts                                                        -> out/native_{main,allvisits,half0,half1}.npz or native_plant.npz"""
import sys,os,json,time; A=sys.argv[1:]; sys.argv=['x','none']; exec(open('code/native.py').read().split("if __name__=='__main__':")[0]); from numba import njit
MODE=A[0]; pl='plant' in A; tag='_plant' if pl else ''; PART=[int(v) for v in A[-1].split('/')] if '/' in A[-1] else None; t0=time.time(); nj=njit(cache=True,fastmath=False)
GC=json.load(open(W+'/geom.json')); FOC={}
@nj
def cubic(F,c,out,o):   # focal-plane pixels -> grid, plus the exposure's own shift and rotation o=(dx,dy,th)
    for k in range(2):
        for r in range(2051*k,2051*(k+1)):
            for s in range(4096):
                u=F[0,r,s]/2048.; v=F[1,r,s]/2048.; q=[0.,0.]
                for j in range(2): a=c[2*k+j]; q[j]=a[0]+u*(a[1]+u*(a[3]+u*a[6]+v*a[7])+v*(a[4]+v*a[8]))+v*(a[2]+v*(a[5]+v*a[9]))
                X=q[0]-2350.; Y=q[1]-2350.; out[0,r,s]=q[0]+o[0]-o[2]*Y; out[1,r,s]=q[1]+o[1]+o[2]*X
def geo(e,o=None):
    g=GC[e]; i=g['focal']
    if i not in FOC: FOC.clear(); FOC[i]=np.load(f'{W}/focal_{i}.npy',mmap_mode='r')
    O=np.empty((2,4102,4096),'f4'); cubic(FOC[i],np.array(g['coef']),O,np.array([0,0,0.] if o is None else [o['dx'],o['dy'],o['th']])); return O
@nj
def cells(d,bad,n):   # clipped mean and scatter in n x n cells
    Y,X=d.shape[0]//n,d.shape[1]//n; g=np.zeros((Y,X)); s=np.zeros((Y,X)); b=np.empty(n*n)
    for i in range(Y):
        for j in range(X):
            m=0
            for r in range(i*n,(i+1)*n):
                for c in range(j*n+(r%2),(j+1)*n,2):
                    if not bad[r,c]: b[m]=d[r,c]; m+=1
            if m<50: g[i,j]=np.nan; s[i,j]=np.nan; continue
            v=np.sort(b[:m]); lo,hi=0,m
            for _ in range(6):
                md=v[(lo+hi)//2]; w=np.sort(np.abs(v[lo:hi]-md)); u=1.4826*w[len(w)//2]
                while v[lo]<md-2.5*u: lo+=1
                while v[hi-1]>md+2.5*u: hi-=1
            g[i,j]=v[lo:hi].mean(); s[i,j]=u
    return g,s
@nj
def subtract(d,g,n,t):   # bilinear sky, then to counts/s
    Y,X=g.shape
    for r in range(d.shape[0]):
        a=min(max((r-n/2+.5)/n,0.),Y-1.); i=min(int(a),Y-2); a-=i
        for c in range(d.shape[1]): b=min(max((c-n/2+.5)/n,0.),X-1.); j=min(int(b),X-2); b-=j; d[r,c]=(d[r,c]-((g[i,j]*(1-b)+g[i,j+1]*b)*(1-a)+(g[i+1,j]*(1-b)+g[i+1,j+1]*b)*a))/t
def prep(e,o=None,plants=False):
    D,B,t=load(e); O=geo(e,o)
    if plants: plant(D,e,O[0],O[1],o,t)
    sg=[]
    for k in (0,1): g,u=cells(D[k],B[k],128); g=np.where(np.isfinite(g),g,np.nanmedian(g)); g=nd.median_filter(g,3,mode='nearest'); subtract(D[k],g,128,t); sg.append(float(np.nanmedian(u))/t)
    d=np.vstack(D); del D; return d,np.vstack(B),O,sg,t
@nj
def drizzle(d,use,wt,O,a,w,S):   # a += drop overlap * wt * d, w += overlap * wt; each detector pixel is cut in S x S pieces
    N=a.shape[0]
    for k in range(2):
        for r in range(2051*k,2051*(k+1)):
            for s in range(4096):
                if not use[r,s]: continue
                x=O[0,r,s]; y=O[1,r,s]
                if x<-2 or y<-2 or x>N+1 or y>N+1: continue
                r1=r+1 if r<2051*(k+1)-1 else r-1; s1=s+1 if s<4095 else s-1; fr=r1-r; fs=s1-s; xs=(O[0,r,s1]-x)*fs; ys=(O[1,r,s1]-y)*fs; xr=(O[0,r1,s]-x)*fr; yr=(O[1,r1,s]-y)*fr; q=wt[k]/(S*S); v=d[r,s]*q
                for i in range(S):
                    u1=(i+.5)/S-.5
                    for j in range(S):
                        u2=(j+.5)/S-.5; X=int(np.floor(x+u1*xs+u2*xr+.5)); Y=int(np.floor(y+u1*ys+u2*yr+.5))
                        if 0<=X<N and 0<=Y<N: a[Y,X]+=v; w[Y,X]+=q
@nj
def bil(A,x,y):
    N=A.shape[0]; x=min(max(x,0.),N-1.001); y=min(max(y,0.),N-1.001); i=int(x); j=int(y); u=x-i; v=y-j; return (A[j,i]*(1-u)+A[j,i+1]*u)*(1-v)+(A[j+1,i]*(1-u)+A[j+1,i+1]*u)*v
@nj
def cosmic(d,bad,O,M,hi,lo,sg,t,area):   # True = clean pixel
    H=np.zeros(d.shape,np.bool_); L=np.zeros(d.shape,np.bool_); N=M.shape[0]; n=0
    for r in range(4102):
        s=sg[r//2051]
        for c in range(4096):
            x=O[0,r,c]; y=O[1,r,c]; b=bil(M,x,y)/area; X=min(max(int(x+.5),0),N-1); Y=min(max(int(y+.5),0),N-1); g=(hi[Y,X]-lo[Y,X])/area/2; q=np.sqrt(s*s+max(b,0.)/t); z=abs(d[r,c]-b); H[r,c]=z>3.5*q+.8*g; L[r,c]=z>2*q+.8*g
    ok=np.zeros(d.shape,np.bool_)
    for r in range(4102):
        k=r//2051
        for c in range(4096):
            cr=H[r,c]
            if not cr and L[r,c]:
                for i in range(max(r-1,2051*k),min(r+2,2051*(k+1))):
                    for j in range(max(c-1,0),min(c+2,4096)):
                        if H[i,j]: cr=True
            n+=cr; ok[r,c]=not(cr or bad[r,c])
    return ok,n
@nj
def pick(x,y,mask,bad):   # indices of usable detector pixels that fall on mask
    N=mask.shape[0]; m=0; I=np.empty(x.size,np.int32)
    for i in range(x.size):
        a=x.flat[i]; b=y.flat[i]
        if a>30 and b>30 and a<N-30 and b<N-30 and not bad.flat[i] and mask[int(b+.5),int(a+.5)]: I[m]=i; m+=1
    return I[:m].copy()
@nj
def corr(c,x,y,S,ax,ay):
    v=0.; N=S.shape[0]
    for i in range(c.size): v+=c[i]*S[min(max(int(y[i]+ay+.5),0),N-1),min(max(int(x[i]+ax+.5),0),N-1)]
    return v
@nj
def normal(x,y,d,s,Ms,Mx,My,near,o,cut,quad):   # normal equations of one least-squares step
    H=np.zeros((3,3)); g=np.zeros(3); n=0; chi=0.; f1=0.; f2=0.; N=Ms.shape[0]; J=np.zeros(3)
    for i in range(x.size):
        X=x[i]-2350.; Y=y[i]-2350.; a=x[i]+o[0]-o[2]*Y; b=y[i]+o[1]+o[2]*X
        if a<2 or b<2 or a>N-3 or b>N-3 or not near[int(b+.5),int(a+.5)]: continue
        if quad>=0 and (int(a>N/2)*2+int(b>N/2))!=quad: continue
        m=bil(Ms,a,b); r=d[i]-m; sn=np.sqrt(s[i]**2+(.15*m)**2)
        if abs(r)>cut*sn: continue
        J[0]=bil(Mx,a,b); J[1]=bil(My,a,b); J[2]=(J[1]*X-J[0]*Y)/1000; w=1/sn**2; n+=1; chi+=r*r*w; f1+=d[i]*m*w; f2+=m*m*w
        for p in range(3):
            g[p]+=J[p]*r*w
            for q in range(3): H[p,q]+=J[p]*J[q]*w
    return H,g,n,chi,f1/max(f2,1e-30)
def orders(): return json.load(open(W+'/align.json'))
def sets(O):
    good=[e for e in EX if e[:6] not in BADV]; allv=[e for e in EX if O[e]['quad']<.75 and O[e]['step']<.05 and .7<O[e]['flux']<1.3]; vs=sorted({e[:6] for e in good})
    return dict(plant=good) if pl else dict(main=good,allvisits=allv,half0=[e for e in good if e[:6] in vs[0::2]],half1=[e for e in good if e[:6] in vs[1::2]])
if MODE=='align':
    if not os.path.exists(W+'/ref_Ms.npy'):
        M=np.nan_to_num(np.load(P+'/out/mosaic.npz')['m']).astype('f4'); K=nd.minimum_filter(np.load(P+'/out/mosaic.npz')['k'].astype('u1'),25)>=10; S=nd.gaussian_filter(M,1.2); pk=(S==nd.maximum_filter(S,31))&(S>.006)&(S<.6)&K; Y0,X0=np.where(pk); del K,S,pk; print(len(Y0),'reference sources',flush=True)
        for q,R in (('close',9),('wide',22)):
            u=np.zeros((N,N),bool); gy,gx=np.mgrid[-R:R+1,-R:R+1]; disc=np.hypot(gx,gy)<R
            for y,x in zip(Y0,X0): u[y-R:y+R+1,x-R:x+R+1]|=disc if u[y-R:y+R+1,x-R:x+R+1].shape==disc.shape else False
            np.save(f'{W}/ref_{q}.npy',u); del u
        np.save(W+'/ref_S1.npy',nd.gaussian_filter(M,2.5)); np.save(W+'/ref_Mx.npy',nd.gaussian_filter(M,.6,order=(0,1))); np.save(W+'/ref_My.npy',nd.gaussian_filter(M,.6,order=(1,0))); np.save(W+'/ref_Ms.npy',nd.gaussian_filter(M,.6)); del M
    close,wide,S1,Mx,My,Ms=[np.load(f'{W}/ref_{q}.npy',mmap_mode='r') for q in ('close','wide','S1','Mx','My','Ms')]; print('reference ready',round(time.time()-t0),'s',flush=True)
    for i,e in enumerate(EX):
        if i%PART[1]!=PART[0] or os.path.exists(f'{W}/al_{e}.json'): continue
        d,bad,O,sg,t=prep(e); I=pick(O[0],O[1],wide,bad); x,y,dd=O[0].ravel()[I].astype('f8'),O[1].ravel()[I].astype('f8'),d.ravel()[I].astype('f8'); ss=np.where(I<2051*4096,sg[0],sg[1]); del d,bad,O; c=np.clip(dd,-3*ss,6*ss); best=(-1e9,0,0)
        for st,rg in ((2,range(-12,13)),(1,range(-2,3))):
            b0=best
            for j in rg:
                for l in rg: ax,ay=b0[1]+j*st,b0[2]+l*st; best=max(best,(corr(c,x,y,S1,ax,ay),ax,ay))
        o=np.array([best[1],best[2],0.])
        for it in range(15):
            H,g,n,chi,fl=normal(x,y,dd,ss,Ms,Mx,My,close,o,6. if it<5 else 3.5,-1); H[2,2]+=1/.3**2; g[2]-=o[2]*1000/.3**2; p=np.clip(np.linalg.solve(H,g),-2,2); o+=p*[1,1,1e-3]
        C=np.linalg.inv(H); q=[np.linalg.solve(h[0][:2,:2]+np.eye(2)*1e-6,h[1][:2]) for h in (normal(x,y,dd,ss,Ms,Mx,My,close,o,3.5,k) for k in range(4))]; r=dict(dx=o[0],dy=o[1],th=o[2],err=float(np.sqrt((C[0,0]+C[1,1])/2)),flux=float(fl),chi=float(chi/n),n=int(n),step=float(np.abs(p).max()),quad=float(np.std(q,0).mean()),start=[best[1],best[2]],noise=sg); json.dump(r,open(f'{W}/al_{e}.json','w'))
        print(e,f"shift {o[0]:+.2f} {o[1]:+.2f} grid px, rotation {np.degrees(o[2])*3600:+.0f} arcsec, formal error {r['err']*40:.1f} mas, scatter between quadrants {r['quad']*40:.0f} mas, flux scale {fl:.3f}, chi2 {r['chi']:.2f}, last step {r['step']:.4f}, start {best[1:]}",round(time.time()-t0),'s',flush=True)
    if all(os.path.exists(f'{W}/al_{e}.json') for e in EX): Z={e:json.load(open(f'{W}/al_{e}.json')) for e in EX}; json.dump(Z,open(W+'/align.json.tmp','w'),indent=0); os.replace(W+'/align.json.tmp',W+'/align.json'); print('ALIGN-COMPLETE')
elif MODE in('single','median','final'):
    O_=orders(); 
    for e in O_: O_[e]['err']=max(O_[e]['quad']/2,O_[e]['err'])
    Sx=sets(O_); todo=sorted(set(sum(Sx.values(),[]))); f=f'{W}/singles{tag}.npy'; PSF=psf_model() if pl else None; print({k:len(v) for k,v in Sx.items()},flush=True)
    if MODE=='single':
        if not os.path.exists(f):
            try: fd=os.open(f+'.lock',os.O_CREAT|os.O_EXCL); X=np.lib.format.open_memmap(f+'.new','w+','f2',(len(todo),N,N)); X.flush(); del X; os.rename(f+'.new',f)
            except FileExistsError:
                while not os.path.exists(f): time.sleep(1)
        for i,e in enumerate(todo):
            if i%PART[1]!=PART[0] or os.path.exists(f'{W}/s{tag}_{e}.ok'): continue
            d,bad,O,sg,t=prep(e,O_[e],pl); a=np.zeros((N,N),'f4'); w=np.zeros((N,N),'f4'); drizzle(d,~bad,np.ones(2),O,a,w,4); X=np.load(f,mmap_mode='r+'); X[i]=np.where(w>.3,a/np.maximum(w,1e-9)*AREA*100,np.nan); X.flush(); del X; open(f'{W}/s{tag}_{e}.ok','w').close(); print(e,'noise',np.round(sg,5),round(time.time()-t0),'s',flush=True)
    if MODE=='median':
        X=np.load(f,mmap_mode='r'); g=[i for i,e in enumerate(todo) if e in Sx['plant' if pl else 'main']]; M=np.zeros((N,N),'f4'); import bottleneck as bn
        for r in range(0,N,100): M[r:r+100]=np.nan_to_num(bn.nanmedian(np.stack([np.array(X[i,r:r+100]) for i in g]).astype('f4'),0))/100
        np.save(f'{W}/median{tag}.npy',M); print('median of',len(g),'exposures',round(time.time()-t0),'s')
    if MODE=='final':
        M=np.load(f'{W}/median{tag}.npy'); hi=nd.maximum_filter(M,3); lo=nd.minimum_filter(M,3); GR=dict(plant=Sx['plant']) if pl else dict(half0=Sx['half0'],half1=Sx['half1'],extra=[e for e in Sx['allvisits'] if e not in Sx['main']]); acc={k:np.lib.format.open_memmap(f'{W}/part_{k}_{PART[0]}.npy','w+','f4',(3,N,N)) for k in GR}
        for i,e in enumerate(todo):
            if i%PART[1]!=PART[0]: continue
            d,bad,O,sg,t=prep(e,O_[e],pl); ok,n=cosmic(d,bad,O,M,hi,lo,np.array(sg),t,AREA); 
            if not pl: np.save(f'{W}/mask_{e}.npy',np.packbits(~ok))
            a=np.zeros((N,N),'f4'); w=np.zeros((N,N),'f4'); drizzle(d,ok,1e-6/np.array(sg)**2,O,a,w,4); print(e,f'cosmic rays {n/d.size:.2%}, bad pixels {bad.mean():.2%}',round(time.time()-t0),'s',flush=True)
            for k in GR:
                if e in GR[k]: acc[k][0]+=a*AREA; acc[k][1]+=w; acc[k][2]+=w>0
        for k in acc: acc[k].flush()
elif MODE=='sum':
    n=int(A[-1]); O_=orders(); lost=[e for e in EX if e[:6] not in BADV and not (O_[e]['quad']<.75 and O_[e]['step']<.05 and .7<O_[e]['flux']<1.3)]; print('good exposures that fail the alignment test of the all-visits set:',lost)
    for k,G_ in (dict(plant=['plant']) if pl else dict(half0=['half0'],half1=['half1'],main=['half0','half1'],allvisits=['half0','half1','extra'])).items():
        s=np.zeros((3,N,N),'f4')
        for g in G_:
            for i in range(n): s+=np.load(f'{W}/part_{g}_{i}.npy',mmap_mode='r')
        np.savez(f'{T}/out/native_{k}.npz',m=np.where(s[1]>0,s[0]/np.maximum(s[1],1e-9),np.nan).astype('f4'),w=s[1],k=s[2].astype('i2')); print(k,'median number of exposures per pixel in the core',np.median(s[2][1000:3700,1000:3700]),flush=True)
print('DONE',MODE,tag,round(time.time()-t0),'s')
