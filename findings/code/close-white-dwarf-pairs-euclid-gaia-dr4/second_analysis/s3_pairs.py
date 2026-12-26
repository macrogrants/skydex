import numpy as np,pandas as pd,sys
from scipy.optimize import minimize
K=4.740470446
P=pd.read_parquet('data/pairs.parquet'); C=pd.read_parquet('data/cands.parquet',columns=['parallax','parallax_error','phot_g_mean_mag','bp_rp']); RING=pd.read_parquet('data/ring.parquet')
MC=lambda q:((np.hypot((q.a_ra-80.9)*np.cos(np.radians(-69.75)),q.a_dec+69.75)<9)|(np.hypot((q.a_ra-13.2+180)%360-180,q.a_dec+72.8)*1.<0)|(np.hypot(((q.a_ra-13.2+180)%360-180)*np.cos(np.radians(-72.8)),q.a_dec+72.8)<5))
def absg(g,plx): return g+5*np.log10(plx/100)
def wdlike(plx,e,g,c,poe=5,cut='W5'):
    m=absg(g,plx); k=(plx/e>poe)&(m>8)&(c<1.8); return k&((m>6+5*c) if cut=='W5' else (m>8.5+3.5*c))
np.seterr(all='ignore')
for poe in (3,5,10):
    for cut in ('W5','strict'): print('WD-like sources  plx/err>',poe,cut,int(wdlike(C.parallax,C.parallax_error,C.phot_g_mean_mag,C.bp_rp,poe,cut).sum()))
def prep(P,poe,cut):
    a=wdlike(P.a_parallax,P.a_parallax_error,P.a_phot_g_mean_mag,P.a_bp_rp,poe,cut); q=P[a].copy()
    q['lo']=np.minimum(q.a_source_id,q.b_source_id); q['hi']=np.maximum(q.a_source_id,q.b_source_id); q['poe']=q.a_parallax/q.a_parallax_error
    q['bothwd']=q.duplicated(['lo','hi'],keep=False); q=q.sort_values('poe',ascending=False).drop_duplicates(['lo','hi'])
    if len(q)<100000: q['key']=q.lo.astype(str)+'_'+q.hi.astype(str)
    return q
def test(q,sgn=1,nsig=3,orb=True,floor=0.):
    dp=q.a_parallax-q.b_parallax; ep=np.hypot(q.a_parallax_error,q.b_parallax_error); dx=q.a_pmra-sgn*q.b_pmra; dy=q.a_pmdec-sgn*q.b_pmdec
    ex=np.hypot(q.a_pmra_error,q.b_pmra_error); ey=np.hypot(q.a_pmdec_error,q.b_pmdec_error); chi=np.hypot(dx/ex,dy/ey)
    d=np.hypot(dx,dy); sig=np.hypot(ex,ey)/np.sqrt(2); s=q.sep/q.a_parallax*1000; vesc=42.1*np.sqrt(1.4/s); tol=nsig*sig+(vesc*q.a_parallax/K if orb else 0)+floor
    return (abs(dp)<nsig*ep), d<tol, tol, d
OUT={}
for poe in (5,3,10):
  for cut in ('W5','strict'):
    c=prep(P[(P.sep>=.15)&(P.sep<=.65)],poe,cut); r=prep(RING,poe,cut); ar=(.65**2-.15**2)/(25-4)
    t=c[c.a_parallax.notna()&c.b_parallax.notna()&c.a_pmra.notna()&c.b_pmra.notna()]
    p,m,tol,d=test(t); _,mr,_,_=test(t,-1); pt=np.hypot(t.a_pmra,t.a_pmdec); hp=pt>3*tol; good=t.b_parallax/t.b_parallax_error>3
    rt=r[r.b_parallax.notna()&r.a_pmra.notna()&r.b_pmra.notna()]; pr,mrr,_,_=test(rt)
    p1,m1,_,_=test(t,1,3,False); _,m1r,_,_=test(t,-1,3,False)
    env=(t.a_astrometry_origin==2)|(t.b_astrometry_origin==2)
    print(f"\n[{cut} plx/err>{poe}] pairs 0.15-0.65: {len(c)}; both with 5-p astrometry {len(t)} (at least one environment {int(env.sum())}); parallax agree {int(p.sum())}; PLX+PM agree {int((p&m).sum())} (env {int((p&m&env).sum())}); PM reversed {int((p&mr).sum())}")
    print(f"   pure 3 sigma, no orbital allowance: agree {int((p&m1).sum())}, reversed {int((p&m1r).sum())} | partner plx/err>3: agree {int((p&m&good).sum())}, reversed {int((p&mr&good).sum())} | PM>3 tol: tested {int(hp.sum())} agree {int((p&m&hp).sum())}, reversed {int((p&mr&hp).sum())} | PM>3tol & good: {int((p&m&hp&good).sum())} / {int((p&mr&hp&good).sum())}")
    print(f"   area-scaled from 2-5 arcsec: all neighbours {len(r)*ar:.0f}, agreeing {int((pr&mrr).sum())*ar:.1f}")
    mc=MC(t); print(f'   without the Magellanic Clouds: pairs {int((~MC(c)).sum())}, tested {int((~mc).sum())}, agree {int((p&m&~mc).sum())}, reversed {int((p&mr&~mc).sum())}; chi-square style pure 3 sigma etc above')
    if poe==5 and cut=='W5': T=t.assign(plxok=p,pmok=m,pmrev=mr,hp=hp,good=good,env=env,tol=tol,dpm=d)
T.to_parquet('data/tested_W5.parquet')
