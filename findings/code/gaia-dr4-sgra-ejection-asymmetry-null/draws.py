import sys, time, numpy as np, pandas as pd
sys.path.insert(0,'hvs_work/code')
import orbits, astropy.units as u, astropy.coordinates as coord
from multiprocessing import Pool
POT=None
def init():
    global POT
    from galpy.potential.mwpotentials import McMillan17
    import os
    POT=McMillan17
    if os.environ.get('BAR'):
        from galpy.potential import DehnenBarPotential
        om,af=map(float,os.environ['BAR'].split(','))   # pattern speed km/s/kpc, force ratio
        bar=DehnenBarPotential(omegab=om/(orbits.VO/orbits.RO),rb=3.5/orbits.RO,Af=af,barphi=np.radians(25.),tform=-1000.,tsteady=1.,ro=orbits.RO,vo=orbits.VO)
        POT=list(McMillan17)+[bar]
def star_draws(row,nd,rng):
    plx0=row.parallax-row.tentative_parallax_bias
    ep=np.hypot(row.parallax_error,0.025)
    sp,sa,sd=ep,row.pmra_error,row.pmdec_error
    C=np.array([[sp**2,row.parallax_pmra_corr*sp*sa,row.parallax_pmdec_corr*sp*sd],
                [row.parallax_pmra_corr*sp*sa,sa**2,row.pmra_pmdec_corr*sa*sd],
                [row.parallax_pmdec_corr*sp*sd,row.pmra_pmdec_corr*sa*sd,sd**2]])
    z=rng.multivariate_normal([plx0,row.pmra,row.pmdec],C,size=nd)
    rv=row.radial_velocity+rng.normal(0,max(row.radial_velocity_error,0.5),nd)
    return z,rv
def work(args):
    rows,nd,seed,ck=args
    import os
    if os.path.exists(ck):
        return pd.read_parquet(ck).to_dict('records')
    rng=np.random.default_rng(seed); out=[]
    zs=[];rvs=[];ra=[];dec=[]
    for r in rows.itertuples():
        z,rv=star_draws(r,nd,rng); zs.append(z);rvs.append(rv);ra+= [r.ra]*nd;dec+=[r.dec]*nd
    zs=np.vstack(zs);rv=np.concatenate(rvs)
    ok=zs[:,0]>0.02
    d=np.where(ok,1/np.where(ok,zs[:,0],1),1e3)
    c=coord.SkyCoord(ra=np.array(ra)*u.deg,dec=np.array(dec)*u.deg,distance=d*u.kpc,pm_ra_cosdec=zs[:,1]*u.mas/u.yr,pm_dec=zs[:,2]*u.mas/u.yr,radial_velocity=rv*u.km/u.s)
    g=c.transform_to(coord.Galactocentric())
    V=orbits.to_galpy(g.x.to_value(u.kpc),g.y.to_value(u.kpc),g.z.to_value(u.kpc),g.v_x.to_value(u.km/u.s),g.v_y.to_value(u.km/u.s),g.v_z.to_value(u.km/u.s))
    b,tb=orbits.rmin(V,POT,sign=-1); f,tf=orbits.rmin(V,POT,sign=+1)
    vgc=np.sqrt(g.v_x.to_value(u.km/u.s)**2+g.v_y.to_value(u.km/u.s)**2+g.v_z.to_value(u.km/u.s)**2)
    res=[]
    for k,r in enumerate(rows.itertuples()):
        sl=slice(k*nd,(k+1)*nd); good=ok[sl]
        res.append(dict(source_id=r.source_id,
          Pb1=np.mean((b[sl]<1)&good),Pf1=np.mean((f[sl]<1)&good),Pb05=np.mean((b[sl]<0.5)&good),Pf05=np.mean((f[sl]<0.5)&good),
          rb_med=np.median(b[sl]),rf_med=np.median(f[sl]),tb_med=np.median(tb[sl]),tf_med=np.median(tf[sl]),
          vgc_med=np.median(vgc[sl]),vgc_lo=np.percentile(vgc[sl],16),vgc_hi=np.percentile(vgc[sl],84),pgood=good.mean()))
    pd.DataFrame(res).to_parquet(ck)
    return res
if __name__=='__main__':
    nd=int(sys.argv[1]); lim=float(sys.argv[2]); tag=sys.argv[3]; ids=sys.argv[4] if len(sys.argv)>4 else None
    import os; s=pd.read_parquet(os.environ.get('DRAWS_IN','hvs_work/data/gaia_dr4_6d_vgc300_median_orbits_McM17.parquet'))
    if ids: s=s[s.source_id.isin(pd.read_csv(ids).source_id)]
    else: s=s[(s.rmin_back<lim)|(s.rmin_fwd<lim)]
    print(len(s),'stars',flush=True)
    n=max(1,int(8000//nd))
    ckd=f'hvs_work/data/ck_{tag}'; os.makedirs(ckd,exist_ok=True)
    chunks=[(s.iloc[i:i+n],nd,1000+i,f'{ckd}/c{i:06d}.parquet') for i in range(0,len(s),n)]
    t0=time.time(); allres=[]
    with Pool(4,initializer=init) as p:
        for k,o in enumerate(p.imap(work,chunks)):
            allres+=o
            if k%20==0: print(k,len(chunks),round(time.time()-t0),flush=True)
    pd.DataFrame(allres).to_parquet(f'hvs_work/data/draws_{tag}.parquet'); print('done',flush=True)
