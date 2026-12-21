"""Exploratory physical joint profile: raw Gaia AL normal points, independent Hipparcos-2 catalog position and cross-calibrated HGCA HIP proper motion ONLY (no Gaia DR2/3 or HGCA long baseline in likelihood), independent ground RV epochs. Hip2 IAD unavailable; catalog position/PM approximations and conservative floor; not posterior/confidence claim. All P profiles initialized without previous candidate orbit."""
import numpy as np,pandas as pd, json, math
from scipy.optimize import least_squares
from astrom_0730 import extract,design,kepler,jd_tdb,REF,physical_shape,lfit
rng=np.random.default_rng(730)
settings={'HD217107':('HD 217107',113421,49.7846,1.045,-13.148,.019512708*365.25),'HD63454':('HD 63454',37284,26.5,.42,33.753,2.818049),'HIP91258':('HIP 91258',91258,21.76,.97,-9.45,5.0505)}
KMS_PER_AUYR=4.740470463533349

def hipcat(name):
 row=pd.read_csv(name+'-hipcov.tsv',sep='\t',comment='#',skipinitialspace=True);r=row[pd.to_numeric(row.HIP,errors='coerce')==settings[name][1]].iloc[0];return {k:float(r[k]) for k in ['RArad','DErad','e_RArad','e_DErad','pmRA','pmDE','e_pmRA','e_pmDE','Plx','e_Plx']}

def ra_dec_offset(ra,dec,ra0,dec0):
 r,d,r0,d0=np.deg2rad([ra,dec,ra0,dec0]);D=np.cos(d)*np.cos(d0)*np.cos(r-r0)+np.sin(d)*np.sin(d0);return np.array([np.cos(d)*np.sin(r-r0),np.sin(d)*np.cos(d0)-np.cos(d)*np.sin(d0)*np.cos(r-r0)])/D*180/np.pi*3600000

def rv_data(name):
 if name=='HD63454':
  d=pd.read_csv('HD63454-rvbank-v2-errors.tsv',sep='\t',comment='#',skipinitialspace=True);d=d[d.Target.astype(str).str.strip()=='HD63454'].copy();
  for col in d.columns[1:]:d[col]=pd.to_numeric(d[col],errors='coerce')
  d=d[d.FWHMDRS.between(5,8)&(abs(d.BIS)<.2)&(d.e_DRVmlcnzp>0)&d.DRVmlcnzp.notna()].sort_values('BJD');return d.BJD.to_numpy(),d.DRVmlcnzp.to_numpy(),np.hypot(d.e_DRVmlcnzp,6.8).to_numpy()
 if name=='HIP91258':
  d=pd.read_csv(name+'-sophie-table7.csv');return d.jd_minus_2400000.to_numpy()+2400000,d.rv_km_s.to_numpy()*1000,np.hypot(d.rv_err_km_s.to_numpy()*1000,4.0)
 return np.array([]),np.array([]),np.array([])

def pred(z,P,c):
 # z = log(alpha mas), e, phase cycles parameter in rad, cos(i), omega, node. primary-star orbit positive radial velocity receding.
 loga,e,M,ci,w,Om=z;alpha=np.exp(loga);i=np.arccos(ci);tp=jd_tdb(REF)-M/(2*np.pi)*P*365.25
 ra,dec=physical_shape(c['jg'],P*365.25,e,tp,i,w,Om);p=[alpha*(c['sg']*ra+c['cg']*dec)/c['eg']]
 if c['use_hip']:
  qra,qdec=physical_shape(jd_tdb(c['hj'].reshape(-1)),P*365.25,e,tp,i,w,Om);qra=qra.reshape(2,33)[0];qdec=qdec.reshape(2,33)[1];grid=c['hgrid'];hm=np.array([qra.mean(),qdec.mean(),np.dot(grid,qra)/np.dot(grid,grid),np.dot(grid,qdec)/np.dot(grid,grid)]);p.append(alpha*(c['hw']@hm))
 if c['nrv']:
  _,_,E=kepler(c['jrv'],P*365.25,e,tp);n=2*np.pi/P;dX=-np.sin(E)*n/(1-e*np.cos(E));dY=np.sqrt(1-e*e)*np.cos(E)*n/(1-e*np.cos(E));rv=alpha/c['par']*1000*KMS_PER_AUYR*np.sin(i)*(np.sin(w)*dX+np.cos(w)*dY);p.append(rv/c['erv'])
 return np.concatenate(p)

def mass(alpha,P,par,ms):
 aref=alpha/par # AU
 # exact scalar mass ratio solving a_star^3/P²=M2³/(Ms+M2)² in solar units.
 v=aref**3/P**2;lo=0.;hi=max(ms,1.)
 while hi**3/(ms+hi)**2<v:hi*=2
 for _ in range(60):
  md=(lo+hi)/2
  if md**3/(ms+md)**2>v:hi=md
  else:lo=md
 return (lo+hi)/2/0.000954588

