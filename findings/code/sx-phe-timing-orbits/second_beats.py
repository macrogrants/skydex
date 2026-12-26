"""Stars that pulsate at more than one rhythm: is the second rhythm late by the same number of seconds?

usage: python second_beats.py <ZTF csv made by get_ztf.py> <name in orbits.csv>       (needs numpy, scipy, finufft)
Extra beats (4 to 80 per day, chi-square drop above 45, at most 8) are added one by one, all on one common clock. Then the main
beat and the first extra beat each get their own free delay at the orbit period, and the rest keep the common one.
Our results for the 23 stars whose first extra beat has a drop above 150 are in second_beats.csv."""
import csv, os, sys, json
import finufft
from timing import *


def power(t, y, w, F):
    """chi-square drop of a sine plus constant on the even grid F"""
    n = len(F); df = (F[-1]-F[0])/(n-1); y = y-np.average(y, weights=w); W = w.sum()
    def ft(c, f0, d): x = 2*np.pi*d*t; return finufft.nufft1d1(np.mod(x+np.pi, 2*np.pi)-np.pi, (c*np.exp(2j*np.pi*((f0+d*(n//2))*t % 1.))).astype(complex), n, isign=1, eps=1e-7, nthreads=1)
    a = ft(w*y, F[0], df); b = ft(w, F[0], df)/W; d = ft(w, 2*F[0], 2*df)/W; C, S = b.real, b.imag; cc = W*(.5+.5*d.real-C*C); ss = W*(.5-.5*d.real-S*S); cs = W*(.5*d.imag-C*S)
    return (ss*a.real**2+cc*a.imag**2-2*cs*a.real*a.imag)/np.maximum(cc*ss-cs**2, 1e-9)


def run(path,name,period,orbit,strong=150,more=45,nmax=9):
    D=load(path); q=D[3]!='i'; D=tuple(x[q] for x in D); X,F,Z,fit=measure(D,period,orbits=orbit); G=np.arange(4,80,5e-5); beats=[list(b) for b in X.beats]; f1=beats[0][0]; first=None; d0=fit['delay']; P=fit['orbit']
    for n in range(nmax):
        S=Star(D,beats); S.orbit,S.delay=P,d0; S.tune(3); y=S.r[S.ok]*np.where(S.band[S.ok]=='g',1,1.4); w=1/(S.e[S.ok]*np.where(S.band[S.ok]=='g',1,1.4))**2; J=power(S.t[S.ok],y,w,G); far=np.ones(len(G),bool)
        for k in range(4,80): far&=abs(G-k)>.02
        for h in(1,2,3):
            for k in range(-3,4): far&=abs(G-h*f1-k*1.0027)>.03 if n==0 else True
        J=J*far; i=J.argmax()
        if n==0: first=(G[i],J[i])
        if J[i]<(strong if n==0 else more): break
        beats=S.beats+[[G[i],(1,),'star']]
    if len(beats)<2: return dict(name=name,second=first[0],strength=first[1])
    S=Star(D,beats); S.orbit,S.delay=P,d0; S.tune(3); q=S.fit(P,S.delay,free_orbit=False); S.take(q).solve(2); common=S.delay[0]
    B=[list(b) for b in S.beats]; B[0][2]='a'; B[1][2]='b'
    for b in B[2:]: b[2]='c'
    T=Star(D,B); T.orbit=P; T.e,T.ok=S.e.copy(),S.ok.copy(); g=T.groups; start=np.array([common]*len(g)); q=T.fit(P,start,free_orbit=False); T.take(q); m=len(B); C=q['cov'][m:,m:]; a,b=q['delay'][0],q['delay'][1]; Ca,Cb,Cab=C[:2,:2],C[2:4,2:4],C[:2,2:4]; u=a/np.hypot(*a); dd=b-a; V=Ca+Cb-Cab-Cab.T
    chi=lambda v:T.fit(P,free_orbit=False,hold=np.array([a,v]+[common]*(len(g)-2)))['chi2']
    return dict(name=name,orbit=P,second=T.beats[1][0],strength=first[1],nbeats=m,size1=float(np.hypot(*a)),e1=float(np.sqrt(u@Ca@u)),along=float(b@u),e_along=float(np.sqrt(u@Cb@u)),across=float(b@np.array([-u[1],u[0]])),e_across=float(np.sqrt(np.array([-u[1],u[0]])@Cb@np.array([-u[1],u[0]]))),differ=float(dd@np.linalg.pinv(V)@dd),chi_same=chi(a),chi_none=chi(0*a),chi_opposite=chi(-a))

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); o = {r['name']: r for r in csv.DictReader(open(os.path.join(here, 'orbits.csv')))}[sys.argv[2]]
    for k, v in run(sys.argv[1], o['name'], float(o['pulse_s']), float(o['orbit_d'])).items(): print(f'{k:14s} {v}')
