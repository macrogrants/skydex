"""Second, separately written test of field and carbon in WDJ2034+2956. Nothing is taken from check_elements.py.
Run: uv run --with numpy,scipy python second_carbon_test.py [number of moved carbon lists, default 40]     (about 4 minutes)

Hydrogen: the atom in a magnetic field, solved here from scratch (bound states up to n = 11). Carbon: places of the split lines worked out from the
laboratory energy levels (carbon_levels.csv, NIST ASD): spin-orbit coupling, linear shift, and quadratic shift from the size of the outer electron's orbit.
Both are added up over the visible disc of a star with a central dipole field. Free: field of hydrogen, field of carbon, widths, two strengths, one speed.
No atmosphere is computed, so only comparisons between line lists mean anything.
1. average blue spectra;  2. each carbon group with its own strength;  3. the part of the blue spectrum that changes with the cycle (hydrogen only);
4. the red spectra of two nights, with carbon's field, speed and widths taken from the blue and only its strength free."""
import sys, csv, numpy as np
from math import factorial as F, sqrt
from collections import defaultdict
from scipy.special import genlaguerre, gammaln
from check_lines import read, times, NIGHTS
# ---------------------------------------------------------------- hydrogen in a field
B0,RY,NM=2.3505e9,109677.58,11; x,w=np.polynomial.legendre.leggauss(1400); u=(x+1)/2; r=600*u**1.7; W_=w/2*600*1.7*u**.7*r*r
def Rnl(n,l): z=2*r/n; return np.exp(.5*(3*np.log(2/n)+gammaln(n-l)-np.log(2*n)-gammaln(n+l+1))-z/2+l*np.log(z))*genlaguerre(n-l-1,2*l+1)(z)
Q=[(n,l) for n in range(1,NM+1) for l in range(n)]; RR=np.array([Rnl(*q) for q in Q]); R1=(RR*W_*r)@RR.T; R2=(RR*W_*r*r)@RR.T
co=lambda l,m: sqrt(((l+1)**2-m*m)/((2*l+1)*(2*l+3)))
def dip(l2,l,m,q):          # angular part of the dipole, l m -> l2 m+q
    if q==0: return co(l,m) if l2==l+1 else co(l-1,m) if l2==l-1 and l-1>=abs(m) else 0.
    k=q*m; return -sqrt((l+k+1)*(l+k+2)/((2*l+1)*(2*l+3))/2) if l2==l+1 else sqrt((l-k)*(l-k-1)/((2*l-1)*(2*l+1))/2) if l2==l-1 else 0.
def sin2(a,b,m): return 1-co(b,m)**2-(co(b-1,m)**2 if b-1>=abs(m) else 0) if a==b else -co(b,m)*co(b+1,m) if a==b+2 else -co(b-2,m)*co(b-1,m) if a==b-2 else 0.
def states(B,m):
    b=B*1e6/B0; I=[i for i,(n,l) in enumerate(Q) if l>=abs(m)]; H=np.array([[b*b/8*R2[i,j]*sin2(Q[i][1],Q[j][1],m) if abs(Q[i][1]-Q[j][1]) in (0,2) else 0. for j in I] for i in I]); H[np.diag_indices(len(I))]+=[-.5/Q[i][0]**2+b*m/2 for i in I]; return (I,)+tuple(np.linalg.eigh(H))
def hydrogen(B):
    """lines from n = 2: vacuum wavelength, q (0 = polarised along the field), strength"""
    S={m:states(B,m) for m in range(-2,3)}; o=[]
    for m in (-1,0,1):
        I,E,V=S[m]
        for k in np.argsort(abs(E+.125-B*1e6/B0*m/2))[:2 if m==0 else 1]:
            for q in (-1,0,1):
                J,E2,V2=S[m+q]; D=np.array([[R1[j,i]*dip(Q[j][1],Q[i][1],m,q) if abs(Q[j][1]-Q[i][1])==1 else 0. for i in I] for j in J]); d=V2.T@D@V[:,k]; dE=E2-E[k]; cm=2*RY*dE; ok=(cm>1e8/7200)&(cm<1e8/3700); o+=[(1e8/a,q,b*c*c) for a,b,c in zip(cm[ok],dE[ok],d[ok])]
    return np.array(o)
# ---------------------------------------------------------------- neutral carbon in a field
LIM,MUB,Q2=90820.35,46.686,4.968e-3      # ionisation limit; cm^-1 per MG; cm^-1 per MG^2 and squared Bohr radius
def cg(a,al,b,be,c,g):
    if al+be!=g or c<abs(a-b) or c>a+b or abs(al)>a or abs(be)>b or abs(g)>c: return 0.
    f=lambda z:F(int(round(z))); s=0
    for k in range(30):
        d=[k,a+b-c-k,a-al-k,b+be-k,c-b+al+k,c-a-be+k]
        if min(d)>=0: s+=(-1)**k/np.prod([float(f(z)) for z in d])
    return s*sqrt((2*c+1)*f(a+b-c)*f(a-b+c)*f(-a+b+c)/f(a+b+c+1)*f(a+al)*f(a-al)*f(b+be)*f(b-be)*f(c+g)*f(c-g))
size=lambda E,l:(lambda n:n*n/2*(5*n*n+1-3*l*(l+1)))(sqrt(109737.3/max(LIM-E,150)))                 # mean squared radius of the outer electron
def term(conf,t,Es,B):
    L='SPDFG'.index(t[1]); S=(int(t[0])-1)/2; l='spdf'.index(conf[-1]); cen=sum((2*J+1)*E for J,E in Es.items())/sum(2*J+1 for J in Es); bas=[(a,b) for a in range(-L,L+1) for b in np.arange(-S,S+1)]; H=np.zeros((len(bas),)*2)
    for J in np.arange(abs(L-S),L+S+1):
        for M in np.arange(-J,J+1): v=np.array([cg(L,a,S,b,J,M) for a,b in bas]); H+=Es.get(J,cen)*np.outer(v,v)
    for i,(a,b) in enumerate(bas): H[i,i]+=MUB*B*(a+2*b)+Q2*B*B*size(cen,l)*sum(cg(1,a-m,l,m,L,a)**2*(2*(l*l+l-1+m*m)/((2*l-1)*(2*l+3)) if l else 2/3) for m in range(-l,l+1))
    return (bas,L)+tuple(np.linalg.eigh(H))
GROUPS=defaultdict(list)
for d in csv.reader(open('carbon_levels.csv')):
    if d[0][0]=='2': GROUPS[(d[0],d[1],d[4],d[5])].append((float(d[2]) if d[1][0] in '123' and '[' not in d[1] else 0,float(d[3]),float(d[6]),float(d[7]),float(d[8])*np.exp(-float(d[3])*1.4388/13500)))
def carbon(keys,B):
    """group number, wavelength, q, strength. Terms 3s-4p and 3s-5p in full; every other line as three parts with the mean quadratic shift"""
    o=[]
    for n,k in enumerate(keys):
        v=GROUPS[k]
        if k[0].endswith('p.3s') and k[2].endswith(('.4p','.5p')) and k[1][0]==k[3][0]:
            A=term(k[0],k[1],{x[0]:x[1] for x in v},B); U=term(k[2],k[3],{x[2]:x[3] for x in v},B); t=[]
            for q in (-1,0,1): D=np.array([[cg(A[1],a,1,q,U[1],c)*(b==e) for a,b in A[0]] for c,e in U[0]]); s=(U[3].T@D@A[3])**2; t+=[(n,1e8/(U[2][i]-A[2][j]),q,s[i,j]) for i,j in zip(*np.where(s>1e-4))]
            t=np.array(t); t[:,3]*=3*sum(x[4] for x in v)/t[:,3].sum(); o+=t.tolist()
        else:
            for _,Ei,_,Ek,g in v:
                l1,l2=['spdf'.index(c[-1]) if c[-1] in 'spdf' else 1 for c in (k[0],k[2])]; s=Q2*B*B*2/3*(size(Ek,l2)-(0 if '2s.2p3' in k[0] else size(Ei,l1))); o+=[(n,1e8/(Ek-Ei+s+q*MUB*B),q,g) for q in (-1,0,1)]
    return np.array(o)
# ---------------------------------------------------------------- star, spectra, fits
BG=np.arange(1.,10.01,.15); NB=len(BG); X=np.arange(3990.,5476,5.); prof=lambda d,w,kind: np.exp(-.5*(d/w)**2) if kind=='g' else 1/(1+(d/w)**2)
def table(L,w,kind='g',X=X): return np.array([[l[m,2]@prof(X[None]-l[m,0][:,None],w,kind) for m in (l[:,1]==0,l[:,1]!=0)] for l in L])
def disc(Bp,inc,nm=10,nf=20): mu=(np.arange(nm)+.5)/nm; f=(np.arange(nf)+.5)*2*np.pi/nf; m,f=np.meshgrid(mu,f); s=np.sqrt(1-m*m); n=np.stack([s*np.cos(f),s*np.sin(f),m],-1).reshape(-1,3); d=np.array([np.sin(inc),0,np.cos(inc)]); B=Bp/2*(3*(n@d)[:,None]*n-d); b=np.linalg.norm(B,axis=1); w=n[:,2]*(.6+.4*n[:,2]); return b,(B[:,2]/b)**2,w/w.sum()
def spectrum(K,Bp,inc,A): b,c,w=disc(Bp,inc); t=np.clip((b-BG[0])/(BG[1]-BG[0]),0,NB-1.001); i=t.astype(int); t=(t-i)[:,None]; c=c[:,None]; k=A*((K[i,0]*(1-t)+K[i+1,0]*t)*.5*(1-c)+(K[i,1]*(1-t)+K[i+1,1]*t)*.25*(1+c)); return w@(k/(1+k))
mean=lambda Bp,inc:(lambda b,c,w:w@b)(*disc(Bp,inc)); shift=lambda T,v,X=X: np.array([np.interp(X/(1+v/2.998e5),X,t) for t in T])
def average(W,F,E): s=np.median(F[:,(W>4400)&(W<4700)],1)[:,None]; y=F/s; e=E/s; w=(abs(y-np.median(y,0))<6*e)/e**2; return (y*w).sum(0)/w.sum(0),1/w.sum(0)
def smooth(S,deg,X=X):
    o=[]
    for W,y,v in S: i=np.floor((W-X[0]+2.5)/5).astype(int); k=np.isfinite(y)&(v>0)&(i>=0)&(i<len(X)); a=np.bincount(i[k],1/v[k],len(X)); b=np.bincount(i[k],y[k]/v[k],len(X)); g=a>0; f=b[g]/a[g]; e=a[g]**-.5; q,_=np.linalg.qr(np.polynomial.legendre.legvander((X[g]-X.mean())/np.ptp(X)*2,deg)/e[:,None]); base=q@(q.T@(f/e)); o.append((g,base,q,f/e-base))
    return o,np.concatenate([z[3] for z in o])
proj=lambda T,S: np.concatenate([-(T[:,g]*b-(T[:,g]*b)@q@q.T) for g,b,q,_ in S],1)
def pair(P,Q,Y): a,b=P@Y,Q@Y; pp,qq=(P*P).sum(1),(Q*Q).sum(1); pq=P@Q.T; d=np.maximum(pp[:,None]*qq-pq**2,1e-9*pp[:,None]*qq+1e-30); x=(a[:,None]*qq-b*pq)/d; z=(b*pp[:,None]-a[:,None]*pq)/d; one=np.maximum((np.maximum(a,0)**2/pp)[:,None],np.maximum(b,0)**2/np.maximum(qq,1e-12)); return np.where((x>0)&(z>0),x*a[:,None]+z*b,one)
INC=np.radians([0,30,60,90]); VS=(0,50,100,150,200)
def by(m,g,lo=1.5,hi=8,st=.5): return ', '.join('%.1f-%.1f MG %.0f'%(a,a+st,g[(m>=a)&(m<a+st)].max()) for a in np.arange(lo,hi,st) if ((m>=a)&(m<a+st)).any())
if __name__=='__main__':
    NL=int(sys.argv[1]) if len(sys.argv)>1 else 40; rng=np.random.default_rng(11); HL=[hydrogen(b) for b in BG]; place=lambda k: np.mean([1e8/(x[3]-x[1]) for x in GROUPS[k]]); BL=[k for k in GROUPS if place(k)<5900]
    HP=[];HT=[]
    for w,kind in ((6,'g'),(12,'g'),(8,'l'),(16,'l')):
        K=table(HL,w,kind); K/=K[:,:,X<5000].max()
        for Bp in np.arange(2.,12.1,.5):
            for i in INC:
                for A in (.3,1,5,30): HP.append((w,kind,Bp,i,A)); HT.append(spectrum(K,Bp,i,A))
    HT=np.array(HT); HM=np.array([mean(p[2],p[3]) for p in HP]); D=[read(f'j2034_blue_{n}.csv') for n in NIGHTS]; S,Y=smooth([(d[0],)+average(*d) for d in D],11); H={v:proj(shift(HT,v),S) for v in VS}; h0=np.max([np.maximum(h@Y,0)**2/(h*h).sum(1) for h in H.values()],0)
    lists=lambda keys,mv=None: [np.c_[c[:,1]+(mv[c[:,0].astype(int)] if mv is not None else 0),c[:,2:]] for c in (carbon(keys,b) for b in BG)]
    def fit(L,full=False):
        P=[];T=[]
        for w in (5,9):
            K=table(L,w); K/=K.max()
            for Bp in np.arange(2.,12.1,.5):
                for i in INC:
                    for A in (1,8): P.append((w,Bp,i,A)); T.append(spectrum(K,Bp,i,A))
        T=np.array(T); G={v:pair(H[v],proj(shift(T,v),S),Y) for v in (VS if full else (50,100,150))}; v=max(G,key=lambda v:G[v].max()); i,j=np.unravel_index(G[v].argmax(),G[v].shape); return G[v][i,j],v,HP[i],P[j],by(np.array([mean(*p[1:3]) for p in P]),G[v].max(0))
    print(f'1. {len(Y)} points, misfit without lines {Y@Y:.0f}. "gain" = how much of it a model removes. Fields are averages over the visible disc'); print(f'   hydrogen alone: gain {h0.max():.0f}; by field: '+by(HM,h0))
    g,v,h,c,t=fit(lists(BL),True); print(f'   hydrogen and carbon: gain {g:.0f}, carbon in {mean(*c[1:3]):.1f} MG, speed {v} km/s; by field of carbon: '+t)
    z=np.array([fit(lists(BL,rng.uniform(20,150,len(BL))*rng.choice([-1,1],len(BL))))[0] for _ in range(NL)]); print(f'   {NL} carbon lists with every group of lines moved by 20 to 150 angstrom: average {z.mean():.0f}, highest {z.max():.0f}, as good {(z>=g).sum()}',flush=True)
    K=table(HL,h[0],h[1]); K/=K[:,:,X<5000].max(); f=table(lists(BL),c[0]).max(); tot=lambda k: sum(x[4] for x in GROUPS[k]); order=sorted(BL,key=lambda k:-tot(k)); one=lambda ks: spectrum(table(lists(ks),c[0])/f,c[1],c[2],1e-3)*1e3
    main=[k for k in order if k[0].endswith('p.3s') and k[2].endswith(('.4p','.5p')) and tot(k)>.2*tot(order[0])]; T=np.array([spectrum(K,*h[2:])]+[one([k]) for k in main]+[one([k for k in BL if k not in main])]); P=proj(shift(T,v),S); C=np.linalg.inv(P@P.T); q=C@(P@Y); e=np.sqrt(np.diag(C)*((Y-q@P)**2).sum()/(len(Y)-len(q)-36)); print('2. strength of each carbon group, free, over its laboratory value (group at 5054 = 1): '+'; '.join('%.0f A %.2f +- %.2f'%(place(k),a/q[1],b/q[1]) for k,a,b in zip(main,q[1:],e[1:])))
    ph=[times(n)[1] for n in NIGHTS]; Z=[]
    for d,p in zip(D,ph): k=np.cos(2*np.pi*p)>0; a,va=average(d[0],d[1][k],d[2][k]); b,vb=average(d[0],d[1][~k],d[2][~k]); Z.append((d[0],b/a,va/a**2+vb/b**2))
    for deg in (5,8,11): s,y=smooth(Z,deg); g3=np.max([np.maximum(q@y,0)**2/(q*q).sum(1) for q in (proj(shift(HT,v_),s) for v_ in VS)],0); print(f'3. faint half over bright half of the cycle, smooth curve of order {deg}: misfit {y@y:.0f} for {len(y)} points, hydrogen removes {g3.max():.0f}, field of hydrogen {HM[g3>g3.max()-4*(y@y-g3.max())/len(y)].min():.1f} to {HM[g3>g3.max()-4*(y@y-g3.max())/len(y)].max():.1f} MG (2 sigma)')
    a=np.genfromtxt('j2034_red_average.csv',delimiter=',',skip_header=1); k=~((a[:,0]>6855)&(a[:,0]<6965)|(a[:,0]>7155)&(a[:,0]<7345)); XR=a[:,0]; bad=np.where(k,1,np.nan); s,y=smooth([(XR,a[:,1]*bad,a[:,2]**2),(XR,a[:,3]*bad,a[:,4]**2)],8,XR); RD=[k for k in GROUPS if 5780<place(k)<9300]; KH=table(HL,8,'g',XR); KH/=KH.max(); hp=proj(shift(np.array([spectrum(KH,Bp,np.pi/3,A) for Bp in (2.5,4.5,6) for A in (.1,.3,1)]),v,XR),s)
    def red(mv=None,Bp=c[1]): q=proj(shift(np.array([spectrum(table(lists(RD,mv),c[0],'g',XR)/f,Bp,c[2],c[3])]),v,XR),s); return pair(hp,q,y).max()
    g4=red(); z=np.array([red(rng.uniform(20,150,len(RD))*rng.choice([-1,1],len(RD))) for _ in range(NL)]); print(f'4. red spectra, {len(y)} points, misfit {y@y:.0f}: hydrogen alone removes {(np.maximum(hp@y,0)**2/(hp*hp).sum(1)).max():.0f}, with carbon {g4:.0f}; {NL} moved lists: average {z.mean():.0f}, highest {z.max():.0f}, as good {(z>=g4).sum()}; by field of carbon: '+', '.join('%.1f MG %.0f'%(mean(b,c[2]),red(None,b)) for b in (1.5,3,4.5,6,7,8,9,10.5,12)))
