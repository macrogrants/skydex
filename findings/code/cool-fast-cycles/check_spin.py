"""J1131+2421: do its magnetic lines change in step with its light (period 3270.265 s)? A search in the spectra alone, under a minute.
  uv run --with numpy python check_spin.py
Data: 15 SDSS exposures (DR20, field 15294) of 15 minutes from 5 nights in 2021, 3900-6900 A in 20 A bins, bright night-sky lines left out. Each exposure is
divided by the star's mean spectrum (last column) and by a smooth 4th-degree curve. Wavelengths are vacuum, as SDSS gives them
(corrected for the Earth's motion, not for the star's); times are mid-exposure, barycentric (TDB). Control: J1133+2402, from the same exposures. Gain = drop in chi-square when every bin gets its own wave."""
import os,sys; os.environ['OPENBLAS_NUM_THREADS']='1'   # small matrices: one thread is faster
import numpy as np
LIGHT=3270.265
def load(star):
    d=np.loadtxt(f'{sys.path[0]}/spectra_{star}.csv',delimiter=',',skiprows=1); g=lambda k: d[:,k].reshape(15,-1)
    return (g(1)[:,0]-g(1)[:,0].mean())*86400,g(2)[0],g(3),g(4)
def flat(y,e): return y-(y/e**2).sum(0)/(1/e**2).sum(0)
def fit(t,y,e,period,waves=1):                       # one period: gain in each bin, coefficients, their errors, wave shapes
    A=np.column_stack([np.ones(15)]+[g(2*np.pi*h*t/period) for h in range(1,waves+1) for g in (np.cos,np.sin)]); y=flat(y,e)
    C=np.linalg.inv(np.einsum('ij,ik,il->jkl',1/e**2,A,A)); b=np.einsum('jkl,jl->jk',C,(y/e**2).T@A)
    return ((y**2-(y-A@b.T)**2)/e**2).sum(0),b,np.sqrt(np.einsum('jkk->jk',C)),A
def search(t,y,e,f):                                 # many frequencies, one wave, gain summed over the bins
    w=1/e**2; S=w.sum(0); y=w*flat(y,e); out=[]
    for q in np.array_split(f,len(f)//1000+1):
        c,s=np.cos(2*np.pi*np.outer(q,t)),np.sin(2*np.pi*np.outer(q,t)); a,b,p,r=c@w,s@w,c@y,s@y
        cc,ss,cs=(c*c)@w-a*a/S,(s*s)@w-b*b/S,(c*s)@w-a*b/S; out.append(((ss*p*p+cc*r*r-2*cs*p*r)/(cc*ss-cs*cs)).sum(1))
    return np.concatenate(out)
def best(name,t,y,e,n=4):                            # the n highest separate peaks, each refined on a finer grid
    G=search(t,y,e,F); u=[]; r=[]
    for k in np.argsort(-G):
        if len(u)<n and all(abs(F[k]-q)>2/span for q in u): u.append(F[k]); z=F[k]+np.linspace(-.2,.2,81)/span; g=search(t,y,e,z); r.append((g.max(),1/z[g.argmax()]))
    r.sort(reverse=True); print(f'   {name}: best {r[0][1]:.2f} s, gain {r[0][0]:.0f}; next '+', '.join(f'{p:.2f} s ({g:.0f})' for g,p in r[1:]))
t,x,y,e=load('J1131+2421'); t2,_,y2,e2=load('J1133+2402'); span=np.ptp(t); F=np.arange(1/7200,1/900,1/span/6); rng=np.random.default_rng(1)
night=np.arange(15)//3; chi=(flat(y,e)**2/e**2).sum(); chi2=(flat(y2,e2)**2/e2**2).sum(); dof=y.size-len(x)-75
print(f'1. Scatter about the mean spectrum, chi-square for {dof} degrees of freedom: J1131+2421 {chi:.0f}, control {chi2:.0f}')
print('2. Search of the spectra alone, 900 to 7200 s'); best('J1131+2421',t,y,e)
sets=[[]]+[[k] for k in range(15)]+[[3*k,3*k+1,3*k+2] for k in range(5)]    # leave out nothing, each exposure, each night
for waves in (1,2):
    P=[p0+np.arange(-.4,.4,.01) for p0 in (3270.3,3150.8)]; R=[]
    for out in sets: k=e.copy(); k[out]*=1e6; g,h=[np.array([fit(t,y,k,p,waves)[0].sum() for p in q]) for q in P]; R.append((P[0][g.argmax()],P[1][h.argmax()],g.max(),h.max()))
    r=R[0]; s=np.std([q[0] for q in R[1:16]])*14**.5; d=[q[2]-q[3] for q in R[16:]]
    print(f'   {waves} wave(s) per bin: {r[0]:.2f} +- {s:.2f} s, chi-square falls to {chi-r[2]:.0f}; runner-up, a one-day alias at {r[1]:.2f} s, only to {chi-r[3]:.0f}: worse by {r[2]-r[3]:.0f} ({min(d):.0f} to {max(d):.0f} with any one night left out)')
g,b,s,A=fit(t,y,e,LIGHT); amp=np.hypot(b[:,1],b[:,2]); print('3. The wave at the light period, middle to top; cycle counted from the mean time of the exposures')
for w in (4490,4530): k=x==w; print(f'   {w} A: {100*amp[k][0]:.1f} +- {100*s[k,1:].mean():.1f} per cent, top at {np.arctan2(b[k,2],b[k,1])[0]/2/np.pi%1:.2f} of a cycle')
print('   gain per bin (noise alone gives 2): '+', '.join(f'{lo}-{hi} A {g[(x>lo)&(x<hi)].mean():.0f}' for lo,hi in ((3900,4450),(4450,4800),(4800,5600),(5600,6900))))
X=[fit(t+rng.uniform(0,LIGHT,5)[night],y,e,LIGHT)[0].sum() for _ in range(1000)]; print(f'4. Whole nights shifted at random, gain at the light period: median {np.median(X):.0f}, highest of 1000 {max(X):.0f}; real {g.sum():.0f}')
X=[search(t+rng.uniform(0,7200,5)[night],y,e,F) for _ in range(100)]; top=np.array([q.max() for q in X]); per=np.array([1/F[q.argmax()] for q in X]); real=search(t,y,e,F).max()
print(f'   best gain at ANY period after such shifts, 100 tries: median {np.median(top):.0f}, highest {top.max():.0f}; real {real:.0f} on the same grid, reached by {(top>=real).sum()}. Best period within 1 s of the light period: {(abs(per-LIGHT)<1).sum()} of 100')
print('   So the height of the peak alone is modest evidence; its match with the light period is the test')
print(f'5. Control J1133+2402, gain at {LIGHT} s: {fit(t2,y2,e2,LIGHT)[0].sum():.0f} (noise alone gives {2*len(x)})'); best('as observed',t2,y2,e2); best('with the wave of J1131+2421 added',t2,y2+A[:,1:]@b[:,1:].T,e2)
