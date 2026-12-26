"""Which elements, and which field? Average blue spectra of WDJ2034+2956 (three nights) against hydrogen, and hydrogen plus one more element.
Run: uv run --with numpy python check_elements.py [number of moved carbon lists, default 400]     (a few minutes)

Hydrogen: opacities of the hydrogen atom in a magnetic field (hydrogen_in_field.csv, our calculation), added up over the visible
disc of a star with a dipole field. Other elements: laboratory lines (NIST ASD), each split in three by one field, with the linear shift and
an estimated quadratic shift, -4.97e-11 (wavelength)^2 n^4 (1+m^2) B^2 angstrom for B in million gauss, n = effective quantum number.
One strength for hydrogen, one for the other element. Control: every carbon multiplet moved by a random 20 to 150 angstrom.
This is a rough model (no atmosphere). It leaves about 5 per degree of freedom, so only comparisons between line lists mean anything."""
import sys, csv, numpy as np
from check_lines import read, NIGHTS
C=np.genfromtxt('carbon_lines.csv',delimiter=',',skip_header=1); C=C[(C[:,0]>3850)&(C[:,0]<5650)]; C=np.c_[C[:,:2],C[:,3]**4,C[:,2]**4]; C=C[np.argsort(C[:,0])]   # wavelength, strength, size of the upper and of the lower state
r=[l.split(',') for l in open('hydrogen_in_field.csv')]; HW=np.array(r[0][2:],float); HB=np.array([float(x[0]) for x in r[1::2]]); PI=np.array([x[2:] for x in r[1::2]],float); SI=np.array([x[2:] for x in r[2::2]],float)
X=np.arange(4003.,5460,6.)
def hydrogen(Bp,tilt,off,A,nt=16,nf=24):
    """light removed by hydrogen, averaged over the disc; dipole of polar strength Bp seen at 'tilt', shifted along its axis by 'off' radii; also the average field"""
    mu=(np.arange(nt)+.5)/nt; f=(np.arange(nf)+.5)/nf*2*np.pi; m,f=np.meshgrid(mu,f,indexing='ij'); s=np.sqrt(1-m*m); d=np.array([np.sin(tilt),0,np.cos(tilt)]); R=np.stack([s*np.cos(f),s*np.sin(f),m],-1)-off*d
    q=np.linalg.norm(R,axis=-1); n=R/q[...,None]; B=(3*(n@d)[...,None]*n-d)/(2*q[...,None]**3)*Bp; b=np.linalg.norm(B,axis=-1); c2=((B[...,2]/b)**2).ravel()[:,None]; w=(m*(.5+.5*m)).ravel(); w/=w.sum(); b=b.ravel()
    t=np.interp(np.log(b),np.log(HB),np.arange(len(HB))); i=np.minimum(t.astype(int),len(HB)-2); t=(t-i)[:,None]; k=(PI[i]*(1-t)+PI[i+1]*t)*(1-c2)+(SI[i]*(1-t)+SI[i+1]*t)*.5*(1+c2)
    return np.interp(X,HW,w@(A*k/(1+A*k))),w@b
def triplets(L,B,A,width,parts=(1,1,1)):
    """light removed by a line list in a field B (spread of 10 per cent either way); parts: blue, middle, red"""
    l,s,u,v=L.T; o=0
    for b in B*np.array([.8,.9,1,1.1,1.2] if B else [1]):
        q=4.97e-11*l*l*b*b; k=np.zeros(len(X))
        for m,w,p in ((-1,.25,parts[0]),(0,.5,parts[1]),(1,.25,parts[2])):
            if p: k+=(s*w)@np.exp(-.5*((X-(l+m*4.6686e-7*l*l*b-q*u*(1+m*m)+q*v)[:,None])/width)**2)
        o=o+A*k/(1+A*k)
    return o/(5 if B else 1)
S=[]
for night in NIGHTS:       # average spectrum of the night in 6 angstrom steps; a smooth curve (order 13) is always free
    W,F,E=read(f'j2034_blue_{night}.csv'); sc=np.median(F[:,(W>4400)&(W<4700)],1)[:,None]; y=F/sc; e=E/sc; w=(abs(y-np.median(y,0))<6*e)/e**2; y=(y*w).sum(0)/w.sum(0); v=1/w.sum(0); i=np.digitize(W,np.r_[X-3,X[-1]+3])-1
    g=[j for j in range(len(X)) if (i==j).any()]; f=np.array([(y[i==j]/v[i==j]).sum()/(1/v[i==j]).sum() for j in g]); e=np.array([(1/v[i==j]).sum()**-.5 for j in g])
    q,_=np.linalg.qr(np.polynomial.legendre.legvander((X[g]-4730)/740,13)/e[:,None]); base=q@(q.T@(f/e)); S.append((g,base,q,f/e-base))
Y=np.concatenate([s[3] for s in S])
def ready(T): T=np.array(T).T; return np.concatenate([-(T[g]*b[:,None]-q@(q.T@(T[g]*b[:,None]))) for g,b,q,_ in S])       # templates as columns, freed of the smooth curve
def gains(P,Q):
    """gain in chi-square for every pair (column of P, column of Q), both strengths at least zero"""
    a,b=P.T@Y,Q.T@Y; pp,qq=(P*P).sum(0),(Q*Q).sum(0); pq=P.T@Q; one=np.maximum((np.maximum(a,0)**2/pp)[:,None],(np.maximum(b,0)**2/qq)[None]); D=pp[:,None]*qq-pq**2; ok=D>1e-6*pp[:,None]*qq; D=np.where(ok,D,1); x=(a[:,None]*qq-b*pq)/D; z=(b*pp[:,None]-a[:,None]*pq)/D; return np.where(ok&(x>0)&(z>0),x*a[:,None]+z*b,one)
HM=[(Bp,t,o,A) for Bp in np.arange(2,14.1,.5) for t in (0,30,60,90) for o in (0.,.2,-.2) for A in (3.,30.,300.)]
t=[hydrogen(Bp,np.radians(t),o,A*20) for Bp,t,o,A in HM]; MB=np.array([x[1] for x in t]); HP=ready([x[0] for x in t]); hg=np.maximum(HP.T@Y,0)**2/(HP*HP).sum(0)
CG=[(B,A,w) for B in (0,3,3.5,4,4.5,5,5.25,5.5,6) for A in (5,50) for w in (5.,8.)]
def fit(L): g=gains(HP,ready([triplets(L,*c) for c in CG])); i,j=np.unravel_index(g.argmax(),g.shape); return g[i,j],HM[i],MB[i],CG[j],g
def moved(rng): z=C.copy(); G=np.r_[0,np.cumsum(np.diff(C[:,0])>15)]; z[:,0]+=(rng.uniform(20,150,G.max()+1)*rng.choice([-1,1],G.max()+1))[G]; return z
if __name__=='__main__':
    print(f'{len(Y)} points, misfit without lines {Y@Y:.0f}. "gain" = how much of it a model removes')
    i=hg.argmax(); print(f'hydrogen alone: gain {hg[i]:.0f}, dipole of {HM[i][0]:g} MG at the pole seen at {HM[i][1]} degrees, average over the disc {MB[i]:.1f} MG')
    print('   by average field: '+', '.join('%.1f-%.1f MG %.0f'%(a,a+.5,hg[(MB>=a)&(MB<a+.5)].max()) for a in np.arange(2,7.5,.5) if ((MB>=a)&(MB<a+.5)).any()))
    real,h,mb,c,g=fit(C); print(f'hydrogen and carbon: gain {real:.0f}, hydrogen dipole {h[0]:g} MG at {h[1]} degrees (average {mb:.1f} MG), carbon in {c[0]:g} MG'); print('   by field of the carbon lines: '+', '.join('%g MG %.0f'%(B,max(g[:,j].max() for j,q in enumerate(CG) if q[0]==B)) for B in sorted({q[0] for q in CG})))
    # three strong carbon lines: blue, middle and red part each with its own strength, all other carbon lines together
    F=[(4760,4783),(5035,5065),(5370,5392)]; inside=np.any([(C[:,0]>a)&(C[:,0]<b) for a,b in F],0); T=[hydrogen(h[0],np.radians(h[1]),h[2],h[3]*20)[0],triplets(C[~inside],*c)]+[triplets(C[(C[:,0]>a)&(C[:,0]<b)],c[0],5,6.,p) for a,b in F for p in ((1,0,0),(0,1,0),(0,0,1))]; T=[t/t.max() for t in T]; M=ready(T); N=np.linalg.inv(M.T@M); d=N@(M.T@Y); e=np.sqrt(np.diag(N)*((Y-M@d)**2).sum()/(len(Y)-len(d)-42))
    print(f'depth of each part of the split carbon lines at {c[0]:g} MG, all free: '+'; '.join(n+' '+', '.join('%.0f A %.3f +- %.3f'%(X[T[j].argmax()],d[j],e[j]) for j in range(2+3*i,5+3*i)) for i,n in enumerate(('4773','5054','5382'))))
    lists={}
    for x in csv.reader(open('lines_other_elements.csv')):
        if x[0]!='ion': lists.setdefault(x[0],[]).append([float(v) for v in x[1:]])
    o=sorted(((fit(np.array(L))[0],k) for k,L in lists.items()),reverse=True); print(f'{len(o)} other atoms and ions in place of neutral carbon (1 = neutral, 2 = once ionised), best first: '+', '.join('%s %.0f'%(k,g) for g,k in o),flush=True)
    n=int(sys.argv[1]) if len(sys.argv)>1 else 400; rng=np.random.default_rng(3); z=np.array([fit(moved(rng))[0] for _ in range(n)]); print(f'{n} moved carbon lists: average {z.mean():.0f}, highest {z.max():.0f}; as good as the real list ({real:.0f}): {(z>=real).sum()}')
