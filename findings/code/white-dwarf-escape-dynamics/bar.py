"""Illustrative rotating-bar stress test. A sampled miss is not an exclusion."""
import numpy as np
import pandas as pd
from galpy.potential import MWPotential2014,DehnenBarPotential
import orbit_audit as orb
from conservation import BASE,load
import sys
RO,VO=orb.RO,orb.VO
def law(key):
    if key=='control':
        return MWPotential2014,RO,VO
    rb=4.5/RO
    bar=DehnenBarPotential(omegab=float(key)*RO/VO,rb=rb,Af=.01/(3*rb**3),
         barphi=np.radians(25.),tform=-50.,tsteady=4.)
    return MWPotential2014+bar,RO,VO

def main(clusters):
    a=load().query('row==365').reset_index(drop=True)
    rv=orb.linear(a).rv.iat[0]
    z=pd.read_csv(BASE/'alternate.csv').query('row==365').iloc[0]
    c=pd.read_csv(clusters).query('row==365 and cut==0.8').iloc[0]
    b=a.copy()
    for k in ['ra','dec','parallax','pmra','pmdec']:
        b[k]=z['dr4_'+k]
    b['parallax']-=z.dr4_tentative_parallax_bias
    for k in ['cra','cdec','cplx','cpe','cpn','crv']:
        b[k]=c[k]
    velocities=np.unique(np.r_[np.arange(-180,180.01,.5),rv])
    results=[]
    original=orb.model
    try:
        orb.model=law
        for label,t in [('nominal',a),('DR4_members',b)]:
            y=t.loc[[0]*len(velocities)].reset_index(drop=True)
            y['rv']=velocities
            for key in ['control','35','40','45']:
                g=orb.integrate(y,key,step=.25)
                g.columns=[u.split('_',1)[1] for u in g.columns]
                i=g.dslow.idxmin()
                entry=dict(inputs=label,pattern=key,n=len(g),passes=int(g['pass'].sum()),
                    min_pc=g.d.min(),min_slow_pc=g.dslow.min(),rv=velocities[i] if np.isfinite(g.dslow.min()) else np.nan,
                    t_myr=g.tslow.loc[i],linear_min_pc=g.loc[velocities==rv,'d'].iloc[0])
                results.append(entry)
                print(entry,flush=True)
    finally:
        orb.model=original
    return pd.DataFrame(results)

if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else BASE/'clusters.csv').to_csv(
        sys.argv[2] if len(sys.argv)>2 else 'bar.csv',index=False,float_format='%.10g')
