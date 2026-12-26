"""Do the lines of WDJ2034+2956 move to and fro with the cycle, as a companion would make them? 54 blue Keck spectra.
Run: uv run --with numpy python check_shift.py      (about 20 seconds)
Every exposure is compared with the average spectrum of its night: a smooth curve, the hydrogen change over the cycle and a shift
are fitted together. The test is repeated with a shift of 100 km/s either way put into the spectra."""
import numpy as np
from check_lines import read, times, wave, NIGHTS, P, T0
def smooth(y,h): k=np.exp(-.5*(np.arange(-3*h,3*h+1)/(h/2))**2); return np.convolve(np.pad(np.nan_to_num(y),3*h,'edge'),k/k.sum(),'valid')
def shifts(night,plant,cycle):
    W,F,E=read(f'j2034_blue_{night}.csv'); t,p=times(night)
    if plant: F=np.array([np.interp(W/(1+plant*np.sin(2*np.pi*(z-T0)*86400/cycle)/2.998e5),W,f) for f,z in zip(F,t)])
    k=(W>4010)&(W<5470); W,F,E=W[k],F[:,k],E[:,k]; sc=np.median(F,1)[:,None]; Y=F/sc; s=E/sc; w=(abs(Y-np.median(Y,0))<5*s)/s**2; m=(Y*w).sum(0)/w.sum(0); x=(W-4740)/740
    V=np.polynomial.legendre.legvander(x,13); r=m*(V@np.linalg.lstsq(V/m[:,None],np.ones(len(m)),rcond=None)[0])**-1; h=int(round(6/np.median(np.diff(W)))); g=smooth(r,h); D=-W/2.998e5*np.gradient(g,W)/g      # effect of 1 km/s
    a=np.cos(2*np.pi*p)>0; d=smooth((Y[a]*w[a]).sum(0)/w[a].sum(0)/m-(Y[~a]*w[~a]).sum(0)/w[~a].sum(0)/m,h); X0=np.c_[np.polynomial.legendre.legvander(x,5),d,D]; v=[];e=[]
    for y,q in zip(Y,w): u=np.sqrt(q)*m; X=X0*u[:,None]; N=np.linalg.inv(X.T@X); b=N@(X.T@(y/m*u)); z=(y/m*u-X@b); v.append(b[-1]); e.append(np.sqrt(N[-1,-1]*max(1,(z@z)/((q>0).sum()-8))))
    return (np.array(v),np.array(e),0),t
rng=np.random.default_rng(6)
for q in (P,2*P):
    for plant in (0,100):
        S,T=zip(*[shifts(n,plant,q) for n in NIGHTS]); ph=[((t-T0)*86400/q)%1 for t in T]; a=np.hypot(*wave(S,ph)[0]); sh=np.array([np.hypot(*wave(S,[rng.permutation(p) for p in ph])[0]) for _ in range(2000)])
        print(f'cycle of {q:.1f} s, '+('100 km/s either way put in' if plant else 'spectra as they are       ')+f': shift {a:.0f} km/s either way; shuffled orders: 95% below {np.percentile(sh,95):.0f}, as large in {(sh>=a).sum()} of 2000')
