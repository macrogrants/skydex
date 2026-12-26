"""Do the lines of WDJ2034+2956 change with its 428.574 s light cycle? Uses the 54 blue Keck spectra in this folder.
Run: uv run --with numpy python check_lines.py      (about 20 seconds)

Depth of a window = how far the light in it lies below a straight line through two side windows, measured in every
exposure by way of the average spectrum of its night. The windows were set from the average spectrum, not from the changes."""
import csv, numpy as np
P=428.57397                       # seconds, from Gaia DR4 and ZTF (Skydex entry warm-fast-cycles)
T0=59600.00186                    # a time of maximum light: MJD, barycentric, TDB (same data, good to about 0.015 of a cycle)
NIGHTS=['2021-07-05','2022-06-03','2022-09-24']
WINDOWS={                         # name: (window, left side, right side), angstrom, vacuum
 'H gamma':              ((4285,4375),(4170,4230),(4440,4500)),
 'H beta':               ((4800,4915),(4736,4752),(4940,4990)),
 'dip near 4770':        ((4760,4780),(4736,4754),(4786,4800)),
 'dip near 5050':        ((5040,5058),(5014,5032),(5064,5086)),
 'dip near 5380':        ((5365,5395),(5330,5358),(5400,5430)),
 'dip near 5107':        ((5093,5122),(5064,5084),(5135,5165)),
 'blank near 4600':      ((4590,4620),(4550,4580),(4630,4660)),
 'blank near 4680':      ((4655,4690),(4615,4645),(4692,4704))}
PARTS={                           # name: (expected place, (window, left side, right side))
 'C I 4773 blue':(4709,((4704,4720),(4685,4697),(4735,4752))),'C I 4773 middle':(4769,((4760,4780),(4736,4754),(4786,4800))),'C I 4773 red':(4821,((4812,4826),(4788,4800),(4838,4846))),
 'C I 5054 blue':(4981,((4973,4989),(4950,4964),(5010,5026))),'C I 5054 middle':(5049,((5040,5058),(5014,5032),(5064,5086))),'C I 5054 red':(5106,((5093,5122),(5064,5084),(5135,5165))),
 'C I 5382 blue':(5302,((5295,5311),(5265,5290),(5325,5345))),'C I 5382 middle':(5378,((5365,5395),(5330,5358),(5400,5430))),'C I 5382 red':(5444,((5436,5452),(5405,5425),(5462,5478)))}
def read(name):
    a=np.genfromtxt(name,delimiter=',',skip_header=1); n=(a.shape[1]-1)//2
    return a[:,0],a[:,1:1+n].T,a[:,1+n:].T              # wavelength, flux[exposure,row], error
def times(night,star='J2034+2956',arm='blue'):
    r=[x for x in csv.DictReader(open('frames.csv')) if (x['star'],x['night'],x['arm'])==(star,night,arm)]
    return np.array([float(x['mid_exposure_mjd_bary_tdb']) for x in r]),np.array([float(x['phase']) for x in r])
def depths(W,F,E,win,left,right):
    """depth in every exposure minus the average depth, its error, and the average depth"""
    core=(W>4400)&(W<4700); mean=np.median(F/np.median(F[:,core],1)[:,None],0); d=[];e=[]
    for f,s in zip(F,E):
        r=f/mean; s=s/mean; mid=np.median(r[(W>4000)&(W<5450)]); ok=abs(r-mid)<6*s      # drops cosmic rays
        def av(w): k=(W>=w[0])&(W<=w[1])&ok; q=1/s[k]**2; return (r[k]*q).sum()/q.sum(),1/q.sum(),W[k].mean()
        a,b,c=av(win),av(left),av(right); z=(a[2]-b[2])/(c[2]-b[2]); line=b[0]*(1-z)+c[0]*z
        d.append(1-a[0]/line); e.append(np.sqrt(a[1]+b[1]*(1-z)**2+c[1]*z*z)/line)
    m=lambda w: mean[(W>=w[0])&(W<=w[1])].mean(); z=(np.mean(win)-np.mean(left))/(np.mean(right)-np.mean(left))
    avg=1-m(win)/(m(left)*(1-z)+m(right)*z); return np.array(d)*(1-avg),np.array(e)*(1-avg),avg      # (1-avg): from "relative to the average spectrum" to true depth
def wave(sets,phases):
    """cosine and sine of one common wave, own average for every night; returns coefficients, errors, chi-square gain"""
    N=0;b=0
    for (d,e,_),p in zip(sets,phases):
        w=1/e**2; X=np.c_[np.cos(2*np.pi*p),np.sin(2*np.pi*p)]; X=X-(w[:,None]*X).sum(0)/w.sum(); y=d-(w*d).sum()/w.sum()
        N=N+(X*w[:,None]).T@X; b=b+(X*w[:,None]).T@y
    c=np.linalg.solve(N,b); return c,np.sqrt(np.diag(np.linalg.inv(N))),b@c
if __name__=='__main__':
    rng=np.random.default_rng(1); D=[read(f'j2034_blue_{n}.csv') for n in NIGHTS]; T=[times(n) for n in NIGHTS]; ph=[t[1] for t in T]
    print(sum(len(p) for p in ph),'exposures. Phase 0 = brightest. "change" = depth at light maximum minus the average depth')
    for name,w in WINDOWS.items():
        S=[depths(*d,*w) for d in D]; c,e,g=wave(S,ph); avg=np.average([s[2] for s in S],weights=[len(s[0]) for s in S])
        sh=np.array([wave(S,[rng.permutation(p) for p in ph])[0][0] for _ in range(2000)])
        nights=[wave([s],[p])[0][0] for s,p in zip(S,ph)]; late=wave([(S[1][0][12:],S[1][1][12:],0)],[ph[1][12:]])[0][0]
        print(f'{name:16s} average depth {avg:.3f}, change {c[0]:+.4f} ({100*c[0]/avg:+4.0f}% of it); shuffled orders: scatter {sh.std():.4f}, as large in {(abs(sh)>=abs(c[0])).sum()} of 2000; by night '+' '.join('%+.3f'%x for x in nights)+f'; 23 later exposures {late:+.3f}')
    # period from the lines alone: H gamma and H beta depths, own timing on every night
    f=np.linspace(1/3000,1/150,6000); tot=np.zeros(len(f))
    for w in ('H gamma','H beta'):
        for d,(t,_) in zip(D,T):
            s=depths(*d,*WINDOWS[w])
            for i,q in enumerate(f): tot[i]+=wave([s],[((t-t[0])*86400*q)%1])[2]
    k=np.argmax(tot); at=lambda p: tot[np.argmin(abs(1/f-p))]
    print(f'period from the lines alone: {1/f[k]:.1f} s (gain {tot[k]:.0f}; at the light period {at(P):.0f}, at twice the light period {at(2*P):.0f})')
    # three strong carbon lines, split by 5.25 million gauss (linear and quadratic shift): blue, middle and red part
    print('parts of the split carbon lines: depth on each night; then the change with the cycle'); K=[]
    for name,(at_,w) in PARTS.items():
        S=[depths(*d,*w) for d in D]; c,_,_=wave(S,ph); print('  %s, expected near %d: '%(name,at_)+', '.join('%.3f +- %.3f'%(s[2],(1/s[1]**2).sum()**-.5) for s in S)+'; change %+.4f'%c[0]); K.append(S)
    K=K[:2]+K[3:]; o=[[rng.permutation(p) for p in ph] for _ in range(1000)]; sh=np.array([[wave(S,q)[0][0] for q in o] for S in K]); w=1/sh.var(1); w/=w.sum(); m=w@np.array([wave(S,ph)[0][0] for S in K]); a=w@np.array([np.mean([s[2] for s in S]) for S in K]); z=w@sh
    print(f'all parts together, without the one beside H beta: change {m:+.4f} ({100*m/a:+.0f}% of the depth); shuffled orders: scatter {z.std():.4f}, as large in {(abs(z)>=abs(m)).sum()} of 1000 (windows chosen after seeing the spectrum)')
