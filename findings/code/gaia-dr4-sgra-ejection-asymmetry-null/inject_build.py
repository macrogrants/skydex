"""Fake ejecta from Sgr A* (and time-reversed copies = fake infall), observed with real Gaia error sets, then cut like the real sample."""
import sys, numpy as np, pandas as pd, astropy.units as u, astropy.coordinates as coord
sys.path.insert(0,'hvs_work/code')
import orbits
from galpy.orbit import Orbit
from galpy.potential.mwpotentials import McMillan17
rng=np.random.default_rng(20261218)
real=pd.read_parquet('hvs_work/data/gaia_dr4_6d_vgc300_median_orbits_McM17.parquet').reset_index(drop=True)
N=24000
vej=np.exp(rng.uniform(np.log(350),np.log(1800),N)); tfl=rng.uniform(1,100,N)
cth=rng.uniform(-1,1,N); ph=rng.uniform(0,2*np.pi,N); sth=np.sqrt(1-cth**2)
dirv=np.c_[sth*np.cos(ph),sth*np.sin(ph),cth]
x0=0.05*dirv; v0=vej[:,None]*dirv
V0=orbits.to_galpy(x0[:,0],x0[:,1],x0[:,2],v0[:,0],v0[:,1],v0[:,2])
o=Orbit(V0,ro=orbits.RO,vo=orbits.VO)
ts=np.linspace(0,100,201)*u.Myr
o.integrate(ts,McMillan17,method='dop853_c')
k=np.clip((tfl/100*200).round().astype(int),0,200)
ar=np.arange(N)
R=o.R(ts)[ar,k];vR=o.vR(ts)[ar,k];vT=o.vT(ts)[ar,k];z=o.z(ts)[ar,k];vz=o.vz(ts)[ar,k]
phi0=np.arctan2(dirv[:,1],dirv[:,0])  # azimuth at launch (astropy-like frame): final azimuth = launch azimuth - galpy phi change handled via vT sign
# reconstruct Cartesian in the astropy frame: azimuth advances opposite sign (vT>0 is clockwise in astropy)
phi_f=phi0-(o.phi(ts)[ar,k]-o.phi(ts)[ar,0])
x=R*np.cos(phi_f);y=R*np.sin(phi_f)
# velocities: radial and tangential (tangential direction clockwise = -phi_hat)
vx=vR*np.cos(phi_f)+vT*np.sin(phi_f);vy=vR*np.sin(phi_f)-vT*np.cos(phi_f)
def observe(x,y,z,vx,vy,vz,sel,tag):
    G=coord.Galactocentric(x=x*u.kpc,y=y*u.kpc,z=z*u.kpc,v_x=vx*u.km/u.s,v_y=vy*u.km/u.s,v_z=vz*u.km/u.s)
    c=G.transform_to(coord.ICRS()); d=c.distance.to_value(u.kpc)
    plx_t=1/d
    # borrow an error set from a real star with similar parallax (+-25%)
    rp=(real.parallax-real.tentative_parallax_bias).values
    idx=np.empty(len(d),int)
    order=np.argsort(rp); rps=rp[order]
    for i,p in enumerate(plx_t):
        lo=np.searchsorted(rps,p*0.75);hi=max(np.searchsorted(rps,p*1.25),lo+1)
        lo=min(lo,len(rps)-1);hi=min(hi,len(rps))
        idx[i]=order[rng.integers(lo,max(hi,lo+1))]
    e=real.iloc[idx].reset_index(drop=True)
    ep=np.hypot(e.parallax_error.values,0.025); sa,sd=e.pmra_error.values,e.pmdec_error.values
    n=len(d); C=np.zeros((n,3,3)); C[:,0,0]=ep**2;C[:,1,1]=sa**2;C[:,2,2]=sd**2
    C[:,0,1]=C[:,1,0]=e.parallax_pmra_corr*ep*sa;C[:,0,2]=C[:,2,0]=e.parallax_pmdec_corr*ep*sd;C[:,1,2]=C[:,2,1]=e.pmra_pmdec_corr*sa*sd
    L=np.linalg.cholesky(C); nz=np.einsum('nij,nj->ni',L,rng.normal(size=(n,3)))
    m=pd.DataFrame(dict(source_id=np.arange(n)+(10**12 if tag=='out' else 2*10**12),vej=vej[sel] if False else 0))
    m['ra']=c.ra.deg;m['dec']=c.dec.deg
    for col in ['parallax_error','pmra_error','pmdec_error','parallax_pmra_corr','parallax_pmdec_corr','pmra_pmdec_corr','radial_velocity_error','phot_g_mean_mag','ruwe','tentative_parallax_bias']: m[col]=e[col].values
    m['parallax']=plx_t+nz[:,0]+m.tentative_parallax_bias.values
    m['pmra']=c.pm_ra_cosdec.to_value(u.mas/u.yr)+nz[:,1];m['pmdec']=c.pm_dec.to_value(u.mas/u.yr)+nz[:,2]
    m['radial_velocity']=c.radial_velocity.to_value(u.km/u.s)+rng.normal(0,np.maximum(e.radial_velocity_error.values,0.5))
    return m
keep=[]
sel=np.arange(N)
m_out=observe(x,y,z,vx,vy,vz,sel,'out'); m_in=observe(x,y,z,-vx,-vy,-vz,sel,'in')
for m in (m_out,m_in):
    m['vej']=vej;m['tfl']=tfl
def cuts(m):
    plx=m.parallax-m.tentative_parallax_bias
    ok=(plx>0)&(plx/np.hypot(m.parallax_error,0.025)>=5)
    m=m[ok].reset_index(drop=True)
    cc=coord.SkyCoord(ra=m.ra.values*u.deg,dec=m.dec.values*u.deg,distance=(1/(m.parallax-m.tentative_parallax_bias).values)*u.kpc,pm_ra_cosdec=m.pmra.values*u.mas/u.yr,pm_dec=m.pmdec.values*u.mas/u.yr,radial_velocity=m.radial_velocity.values*u.km/u.s)
    g=cc.transform_to(coord.Galactocentric())
    for kk,v in zip(['x','y','z'],[g.x,g.y,g.z]): m[kk]=v.to_value(u.kpc)
    for kk,v in zip(['vx','vy','vz'],[g.v_x,g.v_y,g.v_z]): m[kk]=v.to_value(u.km/u.s)
    m['vgc']=np.sqrt(m.vx**2+m.vy**2+m.vz**2); m=m[m.vgc>=300].reset_index(drop=True); m['rgc']=np.sqrt(m.x**2+m.y**2+m.z**2)
    V=orbits.to_galpy(*(m[c].values for c in ['x','y','z','vx','vy','vz']))
    b=[];f=[]
    for i in range(0,len(V),2000):
        b.append(orbits.rmin(V[i:i+2000],McMillan17,sign=-1)[0]);f.append(orbits.rmin(V[i:i+2000],McMillan17,sign=+1)[0])
    m['rmin_back']=np.concatenate(b);m['rmin_fwd']=np.concatenate(f);m['tmin_back']=0.;m['tmin_fwd']=0.
    return m
mo=cuts(m_out);mi=cuts(m_in)
print('injected',N,'observable+cut: out',len(mo),'in',len(mi))
# keep a balanced 1500 each at random
mo=mo.sample(min(1500,len(mo)),random_state=1).reset_index(drop=True);mi=mi.sample(min(1500,len(mi)),random_state=2).reset_index(drop=True)
pd.concat([mo.assign(kind='out'),mi.assign(kind='in')]).to_parquet('hvs_work/data/inject_median_orbits.parquet')
print(len(mo),len(mi),'median rmin back/fwd out:',np.median(mo.rmin_back),np.median(mo.rmin_fwd),'in:',np.median(mi.rmin_back),np.median(mi.rmin_fwd))
