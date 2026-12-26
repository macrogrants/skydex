# speed against separation for well-measured white-dwarf pairs, outside the Magellanic Clouds; tests of angle and distance separately; control pairs
import numpy as np,pandas as pd
from scipy.optimize import minimize
K=4.740470446; np.seterr(all='ignore'); T=pd.read_parquet('data/speed_input.parquet')
mc=(np.hypot((T.a_ra-80.9)*np.cos(np.radians(-69.75)),T.a_dec+69.75)<9)|(np.hypot(((T.a_ra-13.2+180)%360-180)*np.cos(np.radians(-72.8)),T.a_dec+72.8)<5); T=T[~T.key.map(pd.read_csv('data/crowd.csv').set_index('key').crowd)].copy()
T['gb']=T.b_parallax/T.b_parallax_error; T['ga']=T.a_parallax/T.a_parallax_error; T['d']=1000/T.plx; T['pmtot']=np.hypot(T.a_pmra,T.a_pmdec)
t=T; good=(t.ga>5)&(t.gb>3); hp=t.hp
print('W5 outside the Clouds: tested',len(t),'plx agree',int(t.plxok.sum()),'agree',int((t.plxok&t.pmok).sum()),'reversed',int((t.plxok&t.pmrev).sum()),'| partner plx/err>3: agree',int((t.plxok&t.pmok&good).sum()),'reversed',int((t.plxok&t.pmrev&good).sum()),'| and PM>3 tol: agree',int((t.plxok&t.pmok&good&hp).sum()),'reversed',int((t.plxok&t.pmrev&good&hp).sum()))
print('of agreeing pairs: ww',int((t.plxok&t.pmok&t.ww).sum()),'wwmaybe',int((t.plxok&t.pmok&t.wwmaybe).sum()),'; reversed ww',int((t.plxok&t.pmrev&t.ww).sum()))
def nll(p,q,two):
    s,vx,vy,sx,sy,th,d=q; k=np.exp(2*p[1]); f=1/(1+np.exp(-p[2])); s0=np.exp(2*p[0])*((s/30)**(-2*p[3]) if not two else (th/.35)**(-2*p[3])*(d/100)**(-2*p[4]))
    a=s0+k*sx**2; c=s0+k*sy**2; L=np.exp(-.5*(vx**2/a+vy**2/c))/(2*np.pi*np.sqrt(a*c)); B=np.exp(-.5*(vx**2+vy**2)/3600)/(2*np.pi*3600); return -np.log((1-f)*L+f*B+1e-300).sum()
def fit(q,two): return min((minimize(nll,x0,args=(q,two),method='Nelder-Mead',options=dict(maxiter=2500,xatol=1e-3,fatol=1e-3)) for x0 in (([1,1,-3,.5]+[.5]*two),([1.5,.3,-2,.2]+[0]*two))),key=lambda r:r.fun).x
def arr(z): return tuple(z[c].to_numpy(float) for c in ('s','vx','vy','sx','sy','sep','d'))
rng=np.random.default_rng(2)
def rep(z,name):
    for two in (0,1):
        A=arr(z); x=fit(A,two); b=[]
        for _ in range(60): i=rng.integers(0,len(z),len(z)); b.append(minimize(nll,x,args=(tuple(q[i] for q in A),two),method='Nelder-Mead',options=dict(maxiter=1500,xatol=1e-3,fatol=1e-3)).x)
        e=np.std(b,axis=0); print(f"{name} n={len(z)}: "+(f"v30(2D rms)={np.exp(x[0])*1.414:.2f}+-{np.exp(x[0])*1.414*e[0]:.2f} km/s, p={x[3]:.2f}+-{e[3]:.2f}" if not two else f"   split: v ~ angle^-{x[3]:.2f}+-{e[3]:.2f} x distance^-{x[4]:.2f}+-{e[4]:.2f}")+f", error scale {np.exp(x[1]):.2f}, outliers {1/(1+np.exp(-x[2])):.3f}",flush=True)
def med(z,edges):
    for a,b in zip(edges[:-1],edges[1:]):
        q=z[(z.s>=a)&(z.s<b)]
        if len(q)<4: continue
        m=q.v.median(); bs=np.std([np.median(rng.choice(q.v.values,len(q))) for _ in range(300)]); ve=42.1*np.sqrt(1.2/q.s)
        print(f"   {a:4.0f}-{b:4.0f} au n={len(q):3d} s={q.s.median():5.0f}  median |dv| {m:5.2f}+-{bs:.2f}  noise per axis (quoted) {q.sv.median():.2f}  share above escape speed for 1.2 Msun {(q.v>ve).mean():.2f}")
E0=[5,12,20,30,45,65,100,150,250,500]
w=T[T.plxok&T.ww&(T.gb>5)&(T.ga>5)]
for lim in (.3,.6):
    z=w[w.sv<lim]; rep(z,f'WD+WD, both plx/err>5, quoted noise<{lim} km/s'); med(z,E0)
    r=(-np.log10(z.v)).values; from scipy.stats import spearmanr; print('   Spearman(v,s) =%.2f p=%.1e'%spearmanr(z.v,z.s))
z=T[T.plxok&(T.ww|T.wwmaybe)&(T.gb>5)&(T.ga>5)&(T.sv<.3)]; rep(z,'incl. partners without colour, noise<0.3'); med(z,E0)
z=T[T.plxok&~T.ww&~T.wwmaybe&(T.gb>5)&(T.ga>5)&(T.sv<.3)]; rep(z,'control: WD-like + not-WD partner (WD+MS like), noise<0.3'); med(z,E0)
z=T[~T.plxok&(T.sv<1)]; z=z.assign(v=K*np.hypot(z.a_pmra-z.b_pmra,z.a_pmdec-z.b_pmdec)/z.a_parallax); print('control: parallax disagrees, noise<1',len(z)); med(z,E0)
w.assign(noise=w.sv).sort_values('sv').to_csv('data/ww_good.csv',index=False)
