"""Does a wave fixed with Gaia and ZTF g, r come back on schedule in data that never helped to find it?

usage: python check_schedule.py [star ...] [--clocks 2000] [--without TESS]
 1. discovery.csv (Gaia G, ZTF g and r): fits period, moment and shape (wave f, overtone 2f, and the f/2 and 3f/2 parts that make alternate cycles differ).
 2. unused*.csv and tess_<star>.csv: fits ONE number, the size of that frozen curve (1 = as large as predicted, 0 = nothing there). Period, moment and shape stay fixed.
 3. gives the same data to random clocks (frequency 0.6 to 1.6 times the real one, not close to one-day copies; random moment) and counts how many do as well.
"main" = the wave f alone; "whole" = the full curve; "odd" = the f/2 and 3f/2 parts alone.
"planned" = ATLAS, DECam and TESS pooled: the plan named these surveys, but asked each one ALONE; pooling was added later. "all" adds Pan-STARRS and ZTF i.
"rule as written" = the plan's own test: main wave, one of ATLAS, DECam, TESS alone, fewer than 1 in 1,000 random clocks as good, size 0.4 to 2 (needs --clocks 2000). sigma = size / error; the error is widened where random clocks scatter more than it.
Times: days, barycentric (TDB), counted from MJD 58600."""
import sys,os,argparse,numpy as np,pandas as pd
H=(.5,1.,1.5,2.); PART=dict(main=[1],whole=[0,1,2,3],odd=[0,2]); here=os.path.dirname(os.path.abspath(__file__))
def clock(d,f0):                                                            # discovery data -> frequency, its error, amplitudes (cos + i sin, relative brightness)
    t=d.t.values; y=-.4*np.log(10)*d.mag.values; w=.4*np.log(10)*d.err.values; O=np.eye(d['set'].nunique())[pd.factorize(d['set'])[0]]
    def go(f):
        X=np.c_[O,np.column_stack([q(2*np.pi*((h*f*t)%1)) for h in H for q in (np.cos,np.sin)])]/w[:,None]; k=np.linalg.lstsq(X,y/w,rcond=None)[0]; return ((y/w-X@k)**2).sum(),k,X
    for half,n in ((1.5e-4,61),(1e-5,21)): g=f0+np.linspace(-half,half,n); c=np.array([go(f)[0] for f in g]); f0=g[c.argmin()]
    p=np.polyfit(g-g.mean(),c,2); f=g.mean()-p[1]/2/p[0]; _,k,X=go(f); k=k[O.shape[1]:]; return f,p[0]**-.5,k[0::2]+1j*k[1::2],np.sqrt(np.diag(np.linalg.inv(X.T@X)))[O.shape[1]:]
class Data:
    def __init__(s,name,t,y,e,g,exp,f0,sector=0):
        g=pd.factorize(np.asarray(g))[0]; s.name=name; s.sector=sector; s.t=np.asarray(t,float); s.w=np.asarray(e,float)**-2; s.g=g; s.W=np.bincount(g,s.w); y=np.asarray(y,float); s.y=y-(np.bincount(g,s.w*y)/s.W)[g]; s.smear=[np.sinc(np.asarray(exp)/86400*h*f0) for h in H]
    def score(s,f,c,shift=0.):                                              # sums for the four parts; one offset per group is taken out
        z=np.exp(2j*np.pi*((.5*f*s.t-.5*shift)%1)); m=[]; p=1.
        for q in range(4): p=p*z; m.append((c[q].real*p.real+c[q].imag*p.imag)*s.smear[q])
        out=[]
        for k in PART.values(): x=sum(m[q] for q in k); out+=[(s.w*x*s.y).sum(),(s.w*x*x).sum()-(np.bincount(s.g,s.w*x)**2/s.W).sum()]
        return out
def tess(star,f0):
    p=os.path.join(here,f'tess_{star}.csv'); out=[]; T={}; R={}
    if not os.path.exists(p): return out
    for l in open(p):
        if l[0]=='#': q=l.split(); T[int(q[1])]=(int(q[3]),np.array(q[5:],float)); continue
        if l[0]=='s': continue
        sec,cad,i0,e,v=l.rstrip('\n').split(','); R.setdefault((int(sec),float(cad)),[]).extend((int(i0)+j,float(x)/1000,float(e)) for j,x in enumerate(v.split()) if x!='-')
    for (sec,cad),r in R.items(): i,y,e=np.array(r).T; n,c=T[sec]; out.append(Data('TESS',np.polynomial.chebyshev.chebval(2*i/n-1,c),y,e,np.zeros(len(i),int),cad,f0,sec))
    return out
def load(star,f0,U):
    u=U[U.star==star]; return [Data(k,d.t,d.y,d.err,d.group,d.exposure_s.values,f0) for k,d in u.groupby('set',sort=False)]+tess(star,f0)
def near(rng,f,k):
    o=[]
    while len(o)<k:
        x=rng.uniform(.6*f,1.6*f)
        if min(abs(x-f-j) for j in range(-3,4))<.06 or min(abs(x-h*f) for h in (.5,2/3,.75,1.5))<.3: continue
        o.append(x)
    return np.array(o)
def test(D,f,c,F,S):                                                        # -> per data set and part: size, error, sigma, random clocks as good
    X0=np.array([d.score(f,c) for d in D]); XR=np.array([[d.score(x,c,p) for x,p in zip(F,S)] for d in D]); names=list(dict.fromkeys(d.name for d in D)); L={'planned':[i for i,d in enumerate(D) if d.name in ('ATLAS','DECam','TESS')],'all':list(range(len(D)))}; L.update({n:[i for i,d in enumerate(D) if d.name==n] for n in names}); out=[]
    for n,I in L.items():
        for k,part in enumerate(PART):
            if not I: continue
            a,b=X0[I,2*k].sum(),X0[I,2*k+1].sum(); r=XR[I][:,:,2*k].sum(0)/np.sqrt(XR[I][:,:,2*k+1].sum(0)); m=max(1,r.std()); out.append(dict(data=n,part=part,points=sum(len(D[i].t) for i in I),size=a/b,err=m*b**-.5,sigma=a/b**.5/m,as_good=int((r>=a/b**.5).sum()),clocks=len(r),lowest=r.min()/m,highest=r.max()/m))
    return out
if __name__=='__main__':
    A=argparse.ArgumentParser(); A.add_argument('stars',nargs='*'); A.add_argument('--clocks',type=int,default=2000); A.add_argument('--without',default=''); A.add_argument('--out',default=''); a=A.parse_args()
    S=pd.read_csv(os.path.join(here,'stars.csv')).set_index('star'); V=pd.read_csv(os.path.join(here,'discovery.csv')); U=pd.concat([pd.read_csv(os.path.join(here,x)) for x in ('unused.csv','unused_atlas_1.csv','unused_atlas_2.csv')]); out=[]
    for n in a.stars or S.index:
        d=V[V.star==n]; f,ef,c,ec=clock(d,86400/S.start_period_s[n]); rng=np.random.default_rng(7); F=near(rng,f,a.clocks); P=rng.random(a.clocks)*2; D=[x for x in load(n,f,U) if x.name!=a.without]
        ph=(np.angle(c[1])/2/np.pi)%1; print(f"\n{n}: wave {86400/f:.5f} +- {86400/f**2*ef:.5f} s, half-size {100*abs(c[1]):.2f} +- {100*ec[2:4].mean():.2f} %, f/2 part {100*abs(c[0]):.2f} +- {100*ec[:2].mean():.2f} %, twice the wave {2*86400/f:.4f} s, a maximum of the wave at BJD {2458600.5+ph/f:.6f} (TDB)")
        for r in test(D,f,c,F,P): out.append(dict(star=n,wave_s=86400/f,**r)); print(f"  {r['data']:8s}{r['part']:6s} {r['points']:6d} points, size {r['size']:6.2f} +- {r['err']:.2f} = {r['sigma']:5.1f} sigma; random clocks as good {r['as_good']} of {r['clocks']}, highest {r['highest']:.1f}")
        w=[r for r in out if r['star']==n and r['part']=='main' and r['data'] in ('ATLAS','DECam','TESS')]; print('  rule as written:','not tested, needs --clocks 2000 or more' if a.clocks<2000 else 'passed in '+', '.join(p) if (p:=[r['data'] for r in w if r['as_good']/r['clocks']<.001 and .4<=r['size']<=2]) else 'not passed')
    o=pd.DataFrame(out); o=o.assign(double=S.double.reindex(o.star).values)
    for lab,q in (('whole curve, all unused data',o[(o.data=='all')&(o.part=='whole')]),('f/2 and 3f/2 part, all unused data, stars marked double',o[(o.data=='all')&(o.part=='odd')&(o.double=='yes')])):
        if len(q): w=q.err**-2; m=(w*q['size']).sum()/w.sum(); print(f"\n{lab}: {', '.join(q.star)}: size {m:.2f} +- {w.sum()**-.5:.2f} = {m*w.sum()**.5:.1f} sigma")
    if a.out: o.drop(columns='double').round(4).to_csv(a.out,index=False)
