"""Third, simplest carbon test for WDJ2034+2956: places of the lines only, with everything near the hydrogen lines left out.
Run: uv run --with numpy python third_carbon_test.py [number of moved carbon lists, default 3000]     (about 2 minutes)

Every carbon line is split in three by one field (linear shift, and quadratic shift from the effective quantum numbers); strengths as in the laboratory,
or their square roots; no star model. Free: field, width, one strength. Every list with its groups of lines moved by 20 to 150 angstrom gets the same search.
The ranges left out and the rule (fewer than 1 in 100 moved lists as good, in the blue and in the red) were written down before the first run."""
import sys, numpy as np
from check_lines import read, NIGHTS
C=np.genfromtxt('carbon_lines.csv',delimiter=',',skip_header=1); C=C[np.argsort(C[:,0])]
FIELDS=np.arange(0,9.01,.25); SET=[(B,w,p) for B in FIELDS for w in (6.,10.) for p in (1.,.5)]; G=np.arange(3600.,8200,1.)      # field in million gauss, width, power of the strength; fine grid
def template(c,B,w,p):
    t=np.zeros(len(G)); L,s,nl,nu=c.T
    for m,f in ((-1,.25),(0,.5),(1,.25)): x=L+m*4.6686e-7*L*L*B-4.97e-11*L*L*B*B*(nu**4*(1+m*m)-nl**4); t+=((f*s**p)[:,None]*np.exp(-.5*((G-x[:,None])/w)**2)).sum(0)
    return t
def prepare(nights,X,out,order):       # drop the ranges in 'out', take off a smooth curve on every night
    k=np.all([~((X>a)&(X<b)) for a,b in out],0); S=[]
    for f,e in nights: g=k&np.isfinite(f)&np.isfinite(e); q,_=np.linalg.qr(np.polynomial.legendre.legvander((X[g]-X.mean())/np.ptp(X)*2,order)/e[g][:,None]); base=q@(q.T@(f[g]/e[g])); S.append((g,base,q,f[g]/e[g]-base))
    return S,np.concatenate([s[3] for s in S])
def strength(S,Y,X,lo,hi,B,w):         # one strength for all carbon lines at a given field and width
    c=C[(C[:,0]>lo)&(C[:,0]<hi)]; T=template(c,B,w,1)[np.round(X-G[0]).astype(int)]; P=np.concatenate([-(T[g]*b-q@(q.T@(T[g]*b))) for g,b,q,_ in S]); return P@Y/(P@P)
def test(name,S,Y,X,lo,hi,n,rng):
    c=C[(C[:,0]>lo)&(C[:,0]<hi)]; i=np.r_[0,np.cumsum(np.diff(c[:,0])>15)]; M=np.array([[template(c[i==j],*q) for j in range(i.max()+1)] for q in SET]); ix=np.round(X-G[0]).astype(int)
    def gain(shifts): T=sum(M[:,j][:,ix-int(s)] for j,s in enumerate(shifts)); P=np.concatenate([-(T[:,g]*b-(T[:,g]*b)@q@q.T) for g,b,q,_ in S],1); return np.maximum(P@Y,0)**2/np.maximum((P*P).sum(1),1e-12)
    N=i.max()+1; g=gain(np.zeros(N)); k=g.argmax(); z=np.array([gain(np.round(rng.uniform(20,150,N)*rng.choice([-1,1],N))).max() for _ in range(n)])
    print(f'{name}: {len(Y)} points, misfit {Y@Y:.0f}; carbon removes {g[k]:.0f}, best at {SET[k][0]:g} million gauss; by field: '+', '.join('%g: %.0f'%(B,max(g[j] for j,q in enumerate(SET) if q[0]==B)) for B in FIELDS[::4])+f'\n   {n} moved lists: average {z.mean():.0f}, highest {z.max():.0f}, as good {(z>=g[k]).sum()}',flush=True)
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 3000; rng=np.random.default_rng(777); X=np.arange(4165.,5461,5); D=[]
    for night in NIGHTS:
        W,F,E=read(f'j2034_blue_{night}.csv'); s=np.median(F[:,(W>4400)&(W<4700)],1)[:,None]; F=F/s; E=E/s; w=(abs(F-np.median(F,0))<6*E)/E**2; y=(F*w).sum(0)/w.sum(0); w=w.sum(0); i=np.round((W-X[0])/5).astype(int); k=(i>=0)&(i<len(X)); a=np.bincount(i[k],w[k],len(X)); D.append((np.bincount(i[k],(y*w)[k],len(X))/np.where(a>0,a,np.nan),np.where(a>0,a,np.nan)**-.5))
    blue=prepare(D,X,[(4265,4405),(4775,4935)],9)+(X,4100,5700); test('blue, without 4265-4405 and 4775-4935 (H gamma, H beta)',*blue,n,rng)
    a=np.genfromtxt('j2034_red_average.csv',delimiter=',',skip_header=1); X=a[:,0]
    red=prepare([(a[:,1],a[:,2]),(a[:,3],a[:,4])],X,[(6440,6690),(6855,6965),(7155,7345),(5870,5905)],8)+(X,5700,7700); test('red, without 6440-6690 (H alpha), sodium and the bands of the air',*red,n,rng)
    print('strength of carbon in the red over that in the blue: '+', '.join('%g million gauss, width %g: %.2f'%(B,w,strength(*red,B,w)/strength(*blue,B,w)) for B in (4.25,4.75,5.25) for w in (6.,10.)))
