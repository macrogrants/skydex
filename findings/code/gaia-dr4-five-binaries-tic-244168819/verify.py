"""Offline follow-up, starting from the compact, derived time series in this folder."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from astropy.timeseries import BoxLeastSquares
from kepler import model,fit,mass,xy

ROOT = Path(__file__).resolve().parent
T0, HALF = 1040.90252, 0.6212341312291235  # BJD(TDB) - 2457000, days
def load(name):
    return pd.read_csv(ROOT/(name+'.csv'),dtype={'target':str,'gaia':str,'t':str})

def dyn(x):
    return x[6]**3/(x[0]/365.25)**2

def refits(data,x,r):
    rng=np.random.default_rng(int(r.gaia))
    times=np.unique(np.concatenate([a[0] for a in data]))
    win=np.cumsum(np.diff(times,prepend=times[0])>4)
    loc=[win[np.searchsorted(times,a[0])] for a in data]
    total=int(win.max()+1)
    draws=[]
    for _ in range(240):
        count=rng.multinomial(total,np.full(total,1/total))
        args=[]
        for a,j in zip(data,loc):
            k=count[j]>0
            b=a[:,k].copy()
            b[2]/=np.sqrt(count[j][k])
            args.append(b)
        _,v=fit(args,x)
        draws.append([v[0],mass(dyn(v),r.primary)])
    print("16%, 84% at fixed primary (days, solar masses)",
          np.percentile(draws,[16,84],axis=0).round(3).tolist(),
          "period ceiling fraction",round(np.mean(np.array(draws)[:,0]>11999),3))

def orbits(boot=False):
    al,rv=load('alongscan'),load('velocity')
    for r in load('starts').itertuples():
        obs=[t.loc[t.target==r.target].iloc[:,1:].to_numpy(float).T for t in (al,rv)]
        x0=[r.period,r.ecc,r.phase,r.tilt,r.node,r.omega,r.axis]
        if np.isfinite(r.light_scale): x0.append(r.light_scale)
        cost,x=fit(obs,x0)
        result=mass(dyn(x),r.primary)
        alt=mass(dyn(x),r.other_primary)
        print(r.target, "days, e, inclination, unseen mass, alternative",
              np.round([x[0],x[1],np.degrees(x[3]),result,alt],5))
        if r.target=='244168819':
            triple=(x,r.primary/result)
            print("free photocentre scale",round(x[-1],4))
        elif r.target=='Gaia BH1':
            assert abs(x[0]-185.3)<1
        elif r.target=='Gaia NS1':
            assert abs(x[0]-730)<5
        else:
            cost2,v=fit(obs,x,free=True)
            print('free photocentre test: period, scale, cost change, masses',
                np.round([v[0],v[7],cost2-cost,mass(dyn(v),r.primary),mass(dyn(v),r.other_primary)],4))
            if boot:refits(obs,x,r)
            if r.target=='411421558':
                _,v=fit(obs,x,{0:2742.718086})
                print('At catalogue period',v[0],'mass',mass(dyn(v),r.primary))
    return triple

def tess():
    events=load('eclipses')
    fits=[]
    for (sector,k),q in events.groupby(['sector','cycle']):
        t=q.day.to_numpy()-T0-k*HALF
        y=q.dflux.to_numpy()
        if len(t)<12 or sum(t<-.035)<3 or sum(t>.035)<3 or sum(abs(t)<.02)<3:continue
        def err(x):
            base,slope,u,d,w=x
            return base+slope*t+d*np.exp(-.5*((t-u)/w)**2)-y
        a,b,u,d,w=least_squares(err,[0,0,0,.075,.018],
            bounds=([-.05,-.5,-.024,.01,.008],[.05,.5,.024,.2,.04]),
            loss='soft_l1',f_scale=.004).x
        fits.append([sector,k,T0+k*HALF+u,d,w])
    z=pd.DataFrame(fits,columns=['sector','k','mid','depth','width'])
    A=np.stack([np.ones(len(z)),z.k-z.k.min(),z.k%2-.5],axis=1)
    coeff=np.linalg.lstsq(A,z.mid.to_numpy(),rcond=None)[0]
    print("timed eclipses, linear period, rms (s)",len(z),coeff[1]*2,
          np.std(z.mid.to_numpy()-A@coeff)*86400)
    print("parity medians (%)",100*z.groupby(z.k%2).depth.median().to_numpy())
    print("depths, percent, by sector and parity")
    print((100*z.groupby(['sector', z.k%2]).depth.median()).to_string())
    return z

def center(q,x):
    j=pd.factorize(q.group)[0]
    return x-(np.bincount(j,weights=x)/np.bincount(j))[j]

def clock(q,z,x,ratio):
    # Fit only to the 3 TESS sector means. Use ATLAS to fit brightness offsets and depth.
    def delay(day):
        a,b=xy(day-900,*x[:3])[:2]
        return -499.005*x[6]*np.sin(x[3])*(a*np.sin(x[5])+b*np.cos(x[5]))
    z['offset']=(z.mid-T0-z.k*HALF)*86400
    z['delay']=delay(z.mid.to_numpy())
    sector=z.groupby('sector')[['offset','k','delay']].mean()
    t=q.day.to_numpy()
    k=np.rint((t-T0)/HALF)
    y=center(q,q.mmag.to_numpy(float))
    losses=[]
    for amp in (0.,ratio):
        c0,c1=np.polynomial.polynomial.polyfit(sector.k,sector.offset-amp*sector.delay,1)
        dt=(t-T0-k*HALF)-(c0+c1*k+amp*delay(t))/86400
        dt=(dt+HALF/2)%HALF-HALF/2
        g=center(q,np.exp(-.5*(dt/.019)**2))
        depth=(y@g)/(g@g)
        e=y-depth*g
        blocks=pd.factorize(np.floor(t/10))[0]
        se=np.linalg.norm(np.bincount(blocks,weights=e*g))/(g@g)
        print('delay factor, depth and block SE in mmag',amp,depth,se)
        losses.append(e@e)
    print('Percent decrease in squared residuals',100*(1-losses[1]/losses[0]))

def box(q):
    # Select with alternate 30-day blocks and test the unmodified box in complementary blocks.
    day=q.day.to_numpy()
    train=np.floor((day+2457000)/30).astype(int)%2==0
    a,b=day[train],day[~train]
    y=center(q[train],q.mmag.to_numpy(float)[train])
    test=q[~train]
    v=center(test,test.mmag.to_numpy(float))
    bls=BoxLeastSquares(a,-np.clip(y,-125,125))
    freq=np.arange(.1,5.,.024/np.ptp(a))
    r=bls.power(1/freq[::-1],[.04,.075,.115],oversample=6)
    # Secondary pass restricts the duty fraction of the already selected boxes.
    for tag,mask in [('wide',r.period>0),('short',r.duration<.18*r.period)]:
        j=np.argmax(np.where(mask,r.power,-np.inf))
        p=r.period[j]
        inside=abs(((b-r.transit_time[j])/p+.5)%1-.5)<r.duration[j]/(2*p)
        g=center(test,inside.astype(float))
        if g@g<1.e-10:continue
        depth=g@v/(g@g)
        blocks=pd.factorize(np.floor(b/10))[0]
        rng=np.random.default_rng(2097)
        scores=np.bincount(blocks,weights=g*v)/(g@g)
        null=rng.choice([-1.,1.],size=(3999,len(scores)))@scores
        print(tag, 'P, reserved depth mmag, nights, two-sided sign p',
              round(p,7),round(depth,3),len(np.unique(np.floor(b[inside]))),
              (1+sum(abs(null)>=abs(depth)))/4000)

def profile(q):
    # Reported ATLAS orange light curve. The group key for this plot is supplied in the file.
    t=q.day.to_numpy()
    phase=((t-T0+HALF/2)%(2*HALF))/(2*HALF)
    g=q.assign(phase=phase).groupby(np.floor(phase*80))
    folded=g.agg(phase=('phase','mean'),mmag=('mmag','median'),n=('day','size'))
    return folded.round(6)


def location():
    for sector,g in load('centroids').groupby('sector'):
        def residual(u):
            peak,x,y,wx,wy,sky=u
            return peak*np.exp(-.5*(((g.x-x)/wx)**2+((g.y-y)/wy)**2))+sky-g.value
        result=least_squares(residual,[1,0,0,.8,.8,0],loss='soft_l1',f_scale=.08,
            bounds=([0,-2,-2,.32,.32,-1],[3,2,2,1.55,1.55,1]))
        cd=g[['dx1','dx2','dy1','dy2']].iloc[0].values.reshape(2,2)
        print("sector, events, centroid offset (arcsec)",sector,g.events.iloc[0],
              round(np.linalg.norm(cd@result.x[1:3]),3))

def delay_fit(q,x,ratio,boot):
    # ATLAS-only fit of inner epoch, spacing and outer amplitude.
    t=q.day.to_numpy()
    k=np.rint((t-T0)/HALF)
    a,b=xy(t-900,*x[:3])[:2]
    light=-499.005*x[6]*np.sin(x[3])*(a*np.sin(x[5])+b*np.cos(x[5]))*ratio
    phase=(t-T0-k*HALF)*86400
    y=q.mmag.to_numpy(float)
    group=q.group.to_numpy(int)
    Z=np.eye(4)[(k%2+2*q.orange.to_numpy()).astype(int)]
    def fit_one(ix,drift=False):
        j=group[ix]
        ng=np.bincount(j).clip(1)
        def sub(v):
            return v-(np.bincount(j,weights=v)/ng)[j]
        def obj(v):
            kk=k[ix]/1000
            dt=phase[ix]-v[0]-kk*v[1]-light[ix]*v[2]
            if drift:dt-=v[3]*kk**2
            profile=np.exp(-.5*(dt/(86400*.019))**2)
            return sub(y[ix]-profile*(Z[ix]@v[-4:]))
        return least_squares(obj,[0,0,0]+([0] if drift else [])+[45,55,60,80],x_scale='jac').x[2]
    ix=np.arange(len(t))
    print('ATLAS delay amplitude relative to prediction without and with drift',
          round(fit_one(ix),3),round(fit_one(ix,True),3))
    if boot:
        groups=list(q.groupby(np.floor(t/10)).indices.values())
        rng=np.random.default_rng(674)
        values=[fit_one(np.concatenate([groups[j] for j in rng.integers(0,len(groups),len(groups))]))
                for _ in range(599)]
        print('ATLAS delay amplitude block percentiles',np.percentile(values,[2.5,50,97.5]))


if __name__=='__main__':
    x,ratio=orbits('--bootstrap' in sys.argv)
    z=tess()
    location()
    a=pd.concat([load('atlas1'),load('atlas2')],ignore_index=True)
    for name,q in a.groupby('t'):
        print(name,len(q),'ATLAS observations')
        box(q)
        if name=='244168819':
            clock(q,z,x,ratio)
            delay_fit(q,x,ratio,'--bootstrap' in sys.argv)
            print(profile(q[q.orange==1]).to_csv(index=False))

