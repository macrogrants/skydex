"""HIP 90717 prospective test. Requires NumPy and SciPy.
Run python hip13_forecast.py in the directory containing input.csv.
No observations from 2027 enter this calculation. Models apply only if
the broad- and narrow-template velocities trace a stable inner pair.

Input: 45 transits, Gaia DR4 4154933568122610944, t=JD-2455197.5 days,
grouped at gaps >2 days. Empty velocities mean single-template output.
broad,narrow: RVS double-template primary,secondary (km/s); sigma_diff
is their formal difference error including covariance. core and wing
are relative shifts in the same spectra, measured in windows out to
45 and 75-165 km/s around the Ca II triplet. See parent entry.
slit=0.1451 times projected Aa,Ab separation in mas; wide is the outer
velocity predictor in km/s (55-year visual orbit, see parent analysis).
The sign convention is broad minus narrow, positive for receding.
The nuisance terms constant, slit and wide are fitted on Gaia only.
Predictions give just the fast relative term. Constant ground-template
offsets cancel in epoch differences. The unknown outer systemic velocity
is also common to the putative inner pair and cancels in the split.
"""
from pathlib import Path
from datetime import datetime, timedelta
import argparse
import csv
import numpy as np
from scipy.optimize import least_squares

YEAR = datetime(2027,1,1)
EPOCH = datetime(2010,1,1)
REF = (YEAR-EPOCH).days
CLOCKS = ('split','linked','formal','core','shape','wing','annual')
# Windows in UTC including both end dates. Monthly control slots near 12th.
SLOTS={'May':(5,9,16),'June':(6,8,15),'July':(7,9,16),
       'August':(8,9,16),'September':(9,9,16),'October':(10,15,22),
       'November':(11,7,14)}

def write(path,rows):
    with path.open('w',newline='',encoding='utf8') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def load(path):
    with path.open() as fp:
        rows=list(csv.DictReader(fp))
    d={k:np.asarray([float(r[k] or np.nan) for r in rows]) for k in rows[0] if k!='transit_id'}
    d['split']=d['broad']-d['narrow']
    d['shape']=d['core']-d['wing']
    d['g']=d['visit'].astype(int)
    d['X']=np.c_[np.ones(len(rows)),d['slit'],d['wide']]
    assert len(set(r['transit_id'] for r in rows))==len(rows)==45
    assert np.array_equal(np.cumsum(np.r_[0,np.diff(d['t'])>2]),d['g'])
    assert np.isfinite(d['split']).sum()==23
    return d

def basis(t,p):
    """cos(nu)+e and sin(nu); epoch T is in the same units as t."""
    P,e,T=p
    m=2*np.pi*(t-T)/P
    E=m+.85*e*np.sign(np.sin(m))
    for _ in range(9): E-=(E-e*np.sin(E)-m)/(1-e*np.cos(E))
    return np.stack([(1-e*e)*np.cos(E),np.sqrt(1-e*e)*np.sin(E)],axis=-1)/(1-e*np.cos(E))[...,None]

def weights(g):
    _,ix,count=np.unique(g,return_inverse=True,return_counts=True)
    return 1/np.sqrt(count[ix])

def ls(A,y,w):
    return np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0]

def fit(t,y,X,w,initial=None,annual=False):
    """Local eccentric refinements only. The period family was selected on past data."""
    def solve(p):
        A=np.column_stack([basis(t,p),X])
        b=ls(A,y,w)
        return b,w*(y-A@b)
    def full(p):return np.r_[365.25,p] if annual else p
    if initial is None:
        starts=[[330.,.44,1725.],[337.,.4,1742.],[347.,.2,1640.],[318.,.35,1810.]]
        if annual:starts.extend([[365.25,.3,u] for u in range(1540,1911,60)])
    else:starts=[initial]
    s=slice(1 if annual else 0,None)
    bounds=([295.,.00001,1530.][s],[375.,.82,1910.][s])
    results=[least_squares(lambda z:solve(full(z))[1],p[s],bounds=bounds,
                max_nfev=150,x_scale='jac',ftol=1.e-9) for p in starts]
    best=min(results,key=lambda r:r.cost)
    p=full(best.x)
    if not best.success:raise RuntimeError(best.message)
    return p,*solve(p)

def model(d,key,omit=-1):
    """Tie both RV tracks to a common clock, estimating amplitudes separately."""
    target=key if key in ['core','shape','wing'] else 'split'
    y=d[target]
    ok=np.isfinite(y)&(d['g']!=omit)
    match=np.isfinite(d['split'])&(d['g']!=omit)
    X=d['X'][:,:0] if key=='linked' else d['X']
    def w(ix):
        return 1/d['sigma_diff'][ix] if key=='formal' else weights(d['g'][ix])
    p,b,res=fit(d['t'][ok],y[ok],X[ok],w(ok),annual=key=='annual')
    # Orient the clock by the broad template (+) vs narrow (-).
    z=b[:2]/np.linalg.norm(b[:2])
    u=basis(d['t'],p)@z
    if key=='linked':
        a=ls(u[match,None],d['split'][match],w(match))[0]
        # Joint-track amplitudes at this phase, with the difference fixed to a.
        mid=(d['broad'][match]+d['narrow'][match])/2
        k=ls(np.c_[u,d['X']][match],mid,w(match))[0]
        k1,k2=a/2+k,a/2-k
    else:
        L=np.c_[u,d['X']][match]
        k1=ls(L,d['broad'][match],w(match))[0]
        k2=-ls(L,d['narrow'][match],w(match))[0]
    sign=np.sign(k1+k2)
    k1,k2=k1*sign,k2*sign
    z=z*sign
    pred=basis(d['t'][match],p)@z*(k1+k2)
    delta=d['split'][match]-pred
    if X.shape[1]:delta-=X[match]@ls(X[match],delta,w(match))
    return dict(model=key,period=p[0],ecc=p[1],t_peri=p[2],omega_rad=np.arctan2(-z[1],z[0])%(2*np.pi),
                K_b=k1,K_n=k2,split_rms_kms=np.linalg.norm(delta*weights(d['g'][match]))/
                np.linalg.norm(weights(d['g'][match])),clock_rms=np.linalg.norm(res)/np.linalg.norm(w(ok)))

def predict(m,t):
    p=[m[k] for k in ('period','ecc','t_peri')]
    om=m['omega_rad']
    vel=basis(np.asarray(t),p)@np.array([np.cos(om),-np.sin(om)])
    return m['K_b']*vel,-m['K_n']*vel

def separation(m,t):
    b,n=predict(m,t)
    return b-n

def wild(d,tout,n):
    """Visit-level Rademacher wild bootstrap of the split model.
    Renormalise residuals with linearised leverage at the optimum.
    Conditional on this period family, assigned templates and selection.
    Not a calibrated prediction interval. No ground-measurement noise added.
    """
    ok=np.isfinite(d['split'])
    g,X,t,y=[d[k][ok] for k in ('g','X','t','split')]
    w=weights(g)
    p,b,r=fit(t,y,X,w)
    A=np.column_stack([basis(t,p),X])
    deriv=[]
    for j,h in enumerate([.001,.00001,.001]):
        dv=np.eye(3)[j]*h
        deriv.append((basis(t,p+dv)-basis(t,p-dv))@b[:2]/(2*h))
    J=np.column_stack([A,*deriv])*w[:,None]
    Q=np.linalg.qr(J,mode='reduced')[0]
    lev=np.sum(Q**2,axis=1)
    rng=np.random.default_rng(90717)
    aux,draws=[],[]
    for k in range(n):
        flip=rng.choice([-1.,1.],size=max(g)+1)[g]
        ys=A@b+flip*r/w/np.sqrt(1-lev)
        q,c,_=fit(t,ys,X,w,initial=p)
        aux.append(dict(trial=k,P=q[0],e=q[1],T=q[2],cos_coef=c[0],sin_coef=c[1]))
        draws.append(basis(tout,q)@c[:2])
    return np.array(draws),aux

def slots(t):
    return {k:(t>=(datetime(2027,m,a)-EPOCH).days)&(t<(datetime(2027,m,b)+timedelta(days=1)-EPOCH).days)
            for k,(m,a,b) in SLOTS.items()}

def main(inp,out,n=1000):
    out.mkdir(exist_ok=True,parents=True)
    data=load(inp)
    td=np.arange(365)+REF
    ms=[model(data,key) for key in CLOCKS]
    write(out/'clocks.csv',ms)
    daily={m['model']:separation(m,td) for m in ms}
    b,nar=predict(ms[0],td)
    sims,draws=wild(data,td,n)
    write(out/'resamples.csv',draws)
    q=np.quantile(sims,[.05,.5,.95],axis=0)
    write(out/'daily.csv',[dict(utc=(YEAR+timedelta(days=i)).date().isoformat(),
        **{name:round(arr[i],4) for name,arr in daily.items()},
        b_fast=round(b[i],4),n_fast=round(nar[i],4),wild05=round(q[0,i],4),
        wild50=round(q[1,i],4),wild95=round(q[2,i],4)) for i in range(len(td))])
    grid=np.arange(0.,365.,.25)+REF
    def summary(m):
        v=separation(m,grid)
        windows={k:np.mean(v[ix]) for k,ix in slots(grid).items()}
        change=windows['October']-windows['June']
        contrast=windows['October']-windows['May']
        fraction=m['K_b']/(m['K_b']+m['K_n'])
        return dict(**m,**windows,oct_minus_may=contrast,may_to_oct_b=contrast*fraction,
                    may_to_oct_n=-contrast*(1-fraction),oct_minus_june=change,
                    span_may_oct=np.ptp(list(windows.values())[:6]))
    rows=[summary(m) for m in ms]
    write(out/'windows.csv',rows)
    loo=[dict(omit=g,**summary(model(data,'split',g))) for g in np.unique(data['g'][np.isfinite(data['split'])])]
    write(out/'omit.csv',loo)
    # Sensitivity to an incorrect assignment of the physical stars in one
    # visit. Invert all double results in that group. Do not select a new
    # primary by looking at 2027 data. Other clocks and measurements stay fixed.
    swaps=[]
    for group in np.unique(data['g'][np.isfinite(data['split'])]):
        alt={k:v.copy() for k,v in data.items()}
        ix=data['g']==group
        alt['split'][ix]*=-1
        alt['broad'][ix],alt['narrow'][ix]=data['narrow'][ix],data['broad'][ix]
        swaps.append(dict(swapped=group,**summary(model(alt,'split'))))
    write(out/'swaps.csv',swaps)
    # Backtest interpolation on held-out double-template groups (split clock).
    validation=[]
    for j in np.unique(data['g'][np.isfinite(data['split'])]):
        test=(data['g']==j)&np.isfinite(data['split'])
        train=(data['g']!=j)&np.isfinite(data['split'])
        t,y,X,w=data['t'],data['split'],data['X'],weights(data['g'][train])
        result=dict(omitted=j,n=int(test.sum()))
        for name in ['no_cycle','annual','split']:
            L=X
            if name!='no_cycle':
                p,*_=fit(t[train],y[train],L[train],w,annual=name=='annual')
                L=np.c_[basis(t,p),L]
            residual=y[test]-L[test]@ls(L[train],y[train],w)
            result[name]=np.sqrt(np.mean(residual**2))
        validation.append(result)
    write(out/'validation.csv',validation)
    # All comparisons use the same draws for both epochs. Six-hour quadrature.
    vdraw=np.array([basis(grid,[r['P'],r['e'],r['T']])@np.array([r['cos_coef'],r['sin_coef']]) for r in draws])
    stats={k:vdraw[:,mask].mean(axis=1) for k,mask in slots(grid).items()}
    stats['oct_minus_may']=stats['October']-stats['May']
    stats['oct_minus_june']=stats['October']-stats['June']
    stats['span_may_oct']=np.ptp(np.stack(list(stats.values())[:6]),axis=0)
    stats['period']=np.array([r['P'] for r in draws])
    wt=[]
    for k,v in stats.items():
        wt.append(dict(metric=k,n=len(v),**dict(zip(['q05','q50','q95'],np.quantile(v,[.05,.5,.95]))),
                       loo_min=min(r[k] for r in loo),loo_max=max(r[k] for r in loo)))
    write(out/'sensitivity.csv',wt)
    for r in rows: print(r['model'],*[round(r[k],2) for k in ('period','K_b','K_n','May','October','oct_minus_may')])
    for key in ['no_cycle','annual','split']:
        print('held out',key,np.sqrt(np.mean([r[key]**2 for r in validation])))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Forecast signed spectroscopic separation, in km/s.')
    parser.add_argument('--input',type=Path,default=Path(__file__).with_name('input.csv'))
    parser.add_argument('--out',type=Path,default=Path('output'))
    parser.add_argument('--draws',type=int,default=1000)
    args=parser.parse_args()
    main(args.input,args.out,args.draws)
