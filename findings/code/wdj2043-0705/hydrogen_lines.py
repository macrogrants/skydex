"""Hydrogen in a uniform magnetic field: wavelengths and strengths of the lines from the n=2 states, field by field; writes hydrogen_lines.csv.
Method: B-spline radial functions times spherical harmonics, generalised eigenvalue problem for each |m| and parity; levels are numbered inside each block.
Run: uv run --with numpy,scipy python hydrogen_lines.py          (all fields, some minutes)
     uv run --with numpy,scipy python hydrogen_lines.py 300      (print the strong lines at one field, in million gauss)
Columns: field_MG; lower state; dm change of m; upper level number; wave_A vacuum wavelength; f oscillator strength of that polarisation; lower_eV energy of the lower state above the lowest of the four."""
import numpy as np, sys, time
from scipy.interpolate import BSpline
from scipy.linalg import eigh
RY=109677.5834; HA=2*RY; B0=2350.517  # MG per a.u.
K=6; NK=34; RM=130.; NL=11
br=RM*np.linspace(0,1,NK)**2.2; t=np.r_[[0]*(K),br,[RM]*(K)]; nb=len(t)-K-1
xg,wg=np.polynomial.legendre.leggauss(8); r=np.concatenate([(a+b)/2+(b-a)/2*xg for a,b in zip(br[:-1],br[1:])]); w=np.concatenate([(b-a)/2*wg for a,b in zip(br[:-1],br[1:])])
P=np.array([BSpline(t,np.eye(nb)[i],K)(r) for i in range(1,nb-1)]); D=np.array([BSpline(t,np.eye(nb)[i],K).derivative()(r) for i in range(1,nb-1)]); n=len(P)
S=(P*w)@P.T; T=.5*(D*w)@D.T; V=(P*w*(-1/r))@P.T; R1=(P*w*r)@P.T; R2=(P*w*r*r)@P.T; CF=(P*w*(.5/r**2))@P.T
c=lambda l,m: np.sqrt(max((l+1)**2-m*m,0)/((2*l+1)*(2*l+3)))   # <l+1,m|cos|l,m>
def ls(m,par): return [l for l in range(m,m+2*NL+2) if l%2==par][:NL]
def blk(m,par):
    L=ls(m,par); N=n*NL; H=np.zeros((N,N)); Q=np.zeros((N,N)); SS=np.kron(np.eye(NL),S)
    A=np.zeros((NL,NL))   # sin^2 theta
    for i,l in enumerate(L):
        A[i,i]=1-c(l,m)**2-(c(l-1,m)**2 if l>m else 0)
        if i+1<NL: A[i,i+1]=A[i+1,i]=-c(l,m)*c(l+1,m)
        H[i*n:(i+1)*n,i*n:(i+1)*n]=T+V+l*(l+1)*CF
    return H,np.kron(A,R2)/8,SS
KEYS=[(0,0),(0,1),(1,1),(1,0),(2,0)]; BL={k:blk(*k) for k in KEYS}
def ang(k1,m1,k0,m0):
    """matrix of spherical component q=m1-m0 of unit vector between Y_l1m1 and Y_l0m0, by numerical quadrature-free formulas"""
    q=m1-m0; A=np.zeros((NL,NL))
    for i,a in enumerate(ls(*k1)):
        for j,l in enumerate(ls(*k0)):
            if abs(a-l)!=1: continue
            if q==0: A[i,j]=c(min(a,l),abs(m0))
            else:
                m=q*m0  # by symmetry treat as raising
                A[i,j]=-np.sqrt((l+m+1)*(l+m+2)/(2*(2*l+1)*(2*l+3))) if a==l+1 else np.sqrt((l-m)*(l-m-1)/(2*(2*l-1)*(2*l+1)))
    return A
LOW=[('2s0',(0,0),1,0),('2p0',(0,1),0,0),('2p-1',(1,1),0,-1),('2p+1',(1,1),0,1)]
CH=[(s,q,m+q,(abs(m+q),1-k[1])) for s,(nm,k,i,m) in enumerate(LOW) for q in (-1,0,1)]
DM={(s,q):np.kron(ang(kf,mf,LOW[s][1],LOW[s][3]),R1) for s,q,mf,kf in CH}
def lines(B,nup=14):
    b=B/B0; E={k:eigh(BL[k][0]+b*b*BL[k][1],BL[k][2],subset_by_index=(0,nup-1)) for k in KEYS}; out=[]; el=[E[k][0][i]+b*m/2 for _,k,i,m in LOW]
    for s,q,mf,kf in CH:
        v=E[LOW[s][1]][1][:,LOW[s][2]]; ef,vf=E[kf]; d=vf.T@(DM[s,q]@v)
        for j in range(nup):
            eu=ef[j]+b*mf/2; de=eu-el[s]
            if de<=0 or eu>b*(abs(mf)+mf+1)/2: continue
            lam=1e8/(HA*de)
            if 3000<lam<13000: out.append((s,q,j,lam,2*de*d[j]**2,el[s]))
    return np.array(out)
if __name__=='__main__':
    NAME=[x[0] for x in LOW]
    if len(sys.argv)>1:
        x=lines(float(sys.argv[1])); x=x[(x[:,3]>3700)&(x[:,3]<9300)&(x[:,4]>.02)]
        for a in x[np.argsort(x[:,3])]: print('%-5s dm %+d level %2d  %7.1f A  f %.3f'%(NAME[int(a[0])],a[1],a[2],a[3],a[4]))
        sys.exit()
    g=np.exp(np.arange(np.log(3),np.log(1600),.01)); g=g[int(np.argmax(g>=14)):]; L=[lines(B) for B in g]; keep={tuple(r[:3]) for y in L for r in y if r[4]>.01 and 3600<r[3]<9500}
    with open('hydrogen_lines.csv','w') as o:
        o.write('field_MG,lower,dm,upper,wave_A,f,lower_eV\n')
        for B,y in list(zip(g,L))[::2]:
            for r in y:
                if tuple(r[:3]) in keep and 3300<r[3]<10500 and r[4]>.003: o.write('%.1f,%s,%d,%d,%.1f,%.4f,%.3f\n'%(B,NAME[int(r[0])],r[1],r[2],r[3],r[4],(r[5]-y[:,5].min())*27.2114))
