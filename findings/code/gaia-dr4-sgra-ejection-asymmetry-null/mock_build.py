"""No-ejection mock sky: each real star's median orbit is evolved by a random time in +-100 Myr (stationary), then observed with the star's own Gaia errors."""
import sys, numpy as np, pandas as pd, astropy.units as u, astropy.coordinates as coord
sys.path.insert(0,'hvs_work/code')
import orbits
from galpy.orbit import Orbit
from galpy.potential.mwpotentials import McMillan17
rng=np.random.default_rng(20261217)
s=pd.read_parquet('hvs_work/data/gaia_dr4_6d_vgc300_median_orbits_McM17.parquet')
s=s[(s.rmin_back<4)|(s.rmin_fwd<4)].reset_index(drop=True)
V=orbits.to_galpy(*(s[c].values for c in ['x','y','z','vx','vy','vz']))
tau=rng.uniform(-100,100,len(s))
# evolve each star by tau (grouped: integrate to +-100 on a grid and pick nearest)
ts=np.linspace(0,100,401)*u.Myr
out=np.zeros((len(s),6))
for sgn in (1,-1):
    idx=np.where(np.sign(tau)==sgn)[0]
    o=Orbit(V[idx],ro=orbits.RO,vo=orbits.VO); o.integrate(sgn*ts,McMillan17,method='dop853_c')
    k=np.clip((np.abs(tau[idx])/100*400).round().astype(int),0,400)
    R=o.R(sgn*ts)[np.arange(len(idx)),k];vR=o.vR(sgn*ts)[np.arange(len(idx)),k];vT=o.vT(sgn*ts)[np.arange(len(idx)),k]
    z=o.z(sgn*ts)[np.arange(len(idx)),k];vz=o.vz(sgn*ts)[np.arange(len(idx)),k];ph=o.phi(sgn*ts)[np.arange(len(idx)),k]
    out[idx]=np.c_[R,vR,vT,z,vz,ph]
R,vR,vT,z,vz,ph=out.T
# back to astropy Galactocentric cartesian (axisymmetric: orientation phi is free; keep each star's original azimuth)
phi0=np.arctan2(s.y.values,s.x.values)
x=R*np.cos(phi0);y=R*np.sin(phi0)
vx=vR*np.cos(phi0)+vT*np.sin(phi0);vy=vR*np.sin(phi0)-vT*np.cos(phi0)
G=coord.Galactocentric(x=x*u.kpc,y=y*u.kpc,z=z*u.kpc,v_x=vx*u.km/u.s,v_y=vy*u.km/u.s,v_z=vz*u.km/u.s)
c=G.transform_to(coord.ICRS())
d=c.distance.to_value(u.kpc)
plx_t=1/d; pmra=c.pm_ra_cosdec.to_value(u.mas/u.yr);pmde=c.pm_dec.to_value(u.mas/u.yr);rv=c.radial_velocity.to_value(u.km/u.s)
ra=c.ra.deg;dec=c.dec.deg
# noise from own errors
ep=np.hypot(s.parallax_error.values,0.025)
n=len(s)
C=np.zeros((n,3,3));sp,sa,sd=ep,s.pmra_error.values,s.pmdec_error.values
C[:,0,0]=sp**2;C[:,1,1]=sa**2;C[:,2,2]=sd**2
C[:,0,1]=C[:,1,0]=s.parallax_pmra_corr*sp*sa;C[:,0,2]=C[:,2,0]=s.parallax_pmdec_corr*sp*sd;C[:,1,2]=C[:,2,1]=s.pmra_pmdec_corr*sa*sd
L=np.linalg.cholesky(C)
e=np.einsum('nij,nj->ni',L,rng.normal(size=(n,3)))
m=s[['source_id','parallax_error','pmra_error','pmdec_error','parallax_pmra_corr','parallax_pmdec_corr','pmra_pmdec_corr','radial_velocity_error','phot_g_mean_mag','ruwe']].copy()
m['ra']=ra;m['dec']=dec
m['tentative_parallax_bias']=s.tentative_parallax_bias.values
m['parallax']=plx_t+e[:,0]+m.tentative_parallax_bias
m['pmra']=pmra+e[:,1];m['pmdec']=pmde+e[:,2]
m['radial_velocity']=rv+rng.normal(0,np.maximum(s.radial_velocity_error.values,0.5))
plx=m.parallax-m.tentative_parallax_bias
m=m[(plx/np.hypot(m.parallax_error,0.025)>=5)&(plx>0)].reset_index(drop=True)
cc=coord.SkyCoord(ra=m.ra.values*u.deg,dec=m.dec.values*u.deg,distance=(1/(m.parallax-m.tentative_parallax_bias).values)*u.kpc,pm_ra_cosdec=m.pmra.values*u.mas/u.yr,pm_dec=m.pmdec.values*u.mas/u.yr,radial_velocity=m.radial_velocity.values*u.km/u.s)
g=cc.transform_to(coord.Galactocentric())
for k,v in zip(['x','y','z'],[g.x,g.y,g.z]): m[k]=v.to_value(u.kpc)
for k,v in zip(['vx','vy','vz'],[g.v_x,g.v_y,g.v_z]): m[k]=v.to_value(u.km/u.s)
m['vgc']=np.sqrt(m.vx**2+m.vy**2+m.vz**2); m=m[m.vgc>=300].reset_index(drop=True)
m['rgc']=np.sqrt(m.x**2+m.y**2+m.z**2)
print(len(s),'->',len(m),'mock stars')
V=orbits.to_galpy(*(m[c].values for c in ['x','y','z','vx','vy','vz']))
b=[];tb=[];f=[];tf=[]
for i in range(0,len(V),2000):
    bb,tbb=orbits.rmin(V[i:i+2000],McMillan17,sign=-1);ff,tff=orbits.rmin(V[i:i+2000],McMillan17,sign=+1)
    b.append(bb);tb.append(tbb);f.append(ff);tf.append(tff)
m['rmin_back']=np.concatenate(b);m['rmin_fwd']=np.concatenate(f);m['tmin_back']=np.concatenate(tb);m['tmin_fwd']=np.concatenate(tf)
m.to_parquet('hvs_work/data/mock_noejection_median_orbits.parquet')
for lim in (0.5,1,2): print(lim,'back',(m.rmin_back<lim).sum(),'fwd',(m.rmin_fwd<lim).sum())
print('screen<2:',((m.rmin_back<2)|(m.rmin_fwd<2)).sum())
