"""Validate the two-model bound against galpy, actual integrated paths and substitutions."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from galpy.potential import evaluatePotentials, evaluateRforces, evaluatezforces
from conservation import BASE, R0, V0, phi, limits, states, force_ceiling, load, test
from orbit_audit import model, integrate, linear

def crosscheck(a,y):
    rng=np.random.default_rng(451326)
    w=pd.read_csv(BASE/'witnesses.csv')
    for key in ['mw','log']:
        k=model(key)[0]
        r=rng.uniform(.1,3,4000)
        z=rng.uniform(-.5,.5,len(r))
        offset=phi(key,r*R0,z*R0)/V0**2-evaluatePotentials(k,r,z)
        F=np.hypot(evaluateRforces(k,r,z),evaluatezforces(k,r,z))
        upper=force_ceiling(key,r*R0)*R0/V0**2
        print(key,'potential span after offset, max force fraction',np.ptp(offset),np.max(F/upper))
        assert np.ptp(offset)<1e-10 and (F<=upper).all()
        # Check specific known possible approaches, never interpret a failed grid search.
        u=w[w.model==key].merge(a,on='row',validate='one_to_one')
        v=integrate(u,key,step=.0625).reindex(u.index)
        ok=v[key+'_pass'].values
        assert ok.all() and (y.set_index('row').loc[u.row,key+'_margin']<=1e-5).all()
        print(key,'test orbits',len(ok),'passed',sum(ok),'false exclusions 0')
    b=linear(a)
    assert b.linear.all()
    for original,fit,tol in [('dmin','dlin',.00051),('dv','vlin',.00051),('tesc','tlin',.007)]:
        err=abs(b[original].abs()-b[fit])
        print(original,'median, max absolute error',np.median(err),err.max())
        assert err.max()<tol

def alternatives(a,y):
    z=pd.read_csv(BASE/'alternate.csv',float_precision='round_trip')
    assert (z.row==a.row).all()
    offset=np.hypot((z.dr4_ra-a.ra)*np.cos(np.deg2rad(a.dec))*3600-a.pmra*.0015,
                    (z.dr4_dec-a.dec)*3600-a.pmdec*.0015)
    d4=a.copy()
    for k in ['ra','dec','pmra','pmdec','parallax']:
        d4[k]=z['dr4_'+k]
    d4=d4[(offset<.5)&np.isfinite(d4.pmra+d4.pmdec)&(d4.parallax>0)]
    corrected=d4.copy()
    corrected['parallax']-=z.dr4_tentative_parallax_bias
    corrected=corrected[corrected.parallax>0]
    clean=corrected[(z.loc[corrected.index,'dr4_ruwe']<1.4)&
                    (z.loc[corrected.index,'dr4_unreliable_astrometry']==False)&
                    (z.loc[corrected.index,'dr4_blended']==0)]
    def med(b):
        return b.assign(cplx=1000/z.d50.loc[b.index])
    r=y[['row','source_id','host','label','joint']].set_index('row')
    def record(k,v):
        flags=v.set_index('row').joint
        r[k]=flags.astype('Int64')
        ref=r.loc[flags.index,'joint']
        print(k,'tested, flagged, original available, retained, label 2, rows 105 and 365',
              len(v),int(flags.sum()),sum(ref),sum(ref&flags),sum((v.label==2)&v.joint),
              r.loc[105,k],r.loc[365,k])
    record('nominal',y)
    for k,b in [('median',med(a)),('dr4_raw',d4),('dr4_corr',corrected),
                ('dr4_med',med(corrected)),('dr4_clean',clean)]:
        record(k,test(b))
    for ro,vo in [(8000,220),(8300,245)]:
        record('scale_'+str(vo),test(a,ro=ro,vo=vo))
    for D,U in [(20,7),(30,10),(15,10)]:
        v=y.copy()
        st=states(a)
        v['joint']=True
        for k in ['mw','log']:
            v['joint'] &= limits(k,st,D=D,U=U).margin>1e-5
        record('pc%d_kms%d'%(D,U),v)
    return r

def star_only():
    # Exploratory repeat holding every cluster property fixed. The paper's
    # exact covariance assumptions and random numbers are unknown.
    from orbit_audit import draw
    a=load()
    t=draw(1024)
    for k in ['cplx','cpe','cpn','crv']:
        t[k]=np.tile(a[k].values,1024)
    s=linear(t).groupby('row').linear.sum()
    print('stellar errors only, reselected of 1024, rows 105 and 365',s.loc[105],s.loc[365])
    return s

if __name__=='__main__':
    a=load()
    y=test(a)
    for k in ['mw','log']:
        flag=y[k+'_margin']>1e-5
        print(k,'excluded',sum(flag),'of which label 2',sum(flag&(y.label==2)))
    crosscheck(a,y)
    r=alternatives(a,y)
    r['linear_star_only']=star_only()
    r.to_csv(sys.argv[1] if len(sys.argv)>1 else 'substitutions.csv')
