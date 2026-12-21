"""Holdout Gaia RVS, not used in ground+AL fits. Explicit validity, clipping and noise sensitivities."""
import numpy as np,pandas as pd,json
from toi4201_joint_1100 import linev,old,rv_setup,jd_tdb,REF
D=pd.read_csv('checks-1100/TOI4201-rvs.csv',dtype={'source_id':str,'transit_id':str});assert set(D.source_id)=={'2997312063605005056'} and D.transit_id.nunique()==len(D)
m=D.rv_validity_flag & D.radial_velocity.notna() & D.radial_velocity_error.gt(0);G=D[m].copy();med=np.median(G.radial_velocity);mad=1.4826*np.median(abs(G.radial_velocity-med));assert mad>0
out=[]
for k,scale in [(8,1),(3,1),(8,2)]:
 g=G[abs(G.radial_velocity-med)<=k*mad].copy();jd=jd_tdb(g.obs_time_rv.to_numpy()+2455197.5);tt=(jd-jd_tdb(REF))/365.25;yy=g.radial_velocity.to_numpy()*1000;ee=g.radial_velocity_error.to_numpy()*1000*scale;ph=2*np.pi*(jd-2450000-9205.25532)/3.5819194;h=np.c_[np.cos(ph),np.sin(ph),np.cos(2*ph),np.sin(2*ph)];A=np.ones((len(g),1))/ee[:,None]
 # Independent offset fit by direct design, check weighted-average identity.
 def chi(v):
  z=(yy-v)/ee;b=np.linalg.lstsq(A,z,rcond=None)[0];rr=z-A@b;w=1/ee**2;assert abs(rr@rr-np.sum(w*(yy-v-np.dot(w,yy-v)/w.sum())**2))<1e-10;return float(rr@rr)
 t,y,l,night,W,B0=rv_setup(['HIRES','SPIROU','NEID','PFS'],1);tr=(t+2450000-jd_tdb(REF))/365.25;B=W@B0;beta=np.linalg.lstsq(B,W@y,rcond=None)[0];rec=dict(kmad=k,noise_scale=scale,n_raw=len(D),n_valid=int(m.sum()),n_used=len(g),error_kms=[float(ee.min()/1000),float(np.median(ee)/1000),float(ee.max()/1000)],chi_offset=chi(0),chi_inner_only=chi(h@beta[-4:]),rows=[])
 for f in old[0]['fits']:
  a,mass,z=f['a'],f['m'],f['z'];pv=linev(tr,a,mass,z);b=np.linalg.lstsq(B,W@(y-pv),rcond=None)[0];rec['rows'].append(dict(a=a,m=mass,chi=chi(h@b[-4:]+linev(tt,a,mass,z))))
 out.append(rec);print(k,scale,'n',len(g),'offset',rec['chi_offset'],'inner',rec['chi_inner_only'],'joint range',min(r['chi'] for r in rec['rows']),max(r['chi'] for r in rec['rows']))
prior=json.load(open('checks-1100/toi4201-rvs-holdout.json'));assert abs(prior['chi_offset']-out[0]['chi_offset'])<1e-8 and abs(prior['chi_inner_only']-out[0]['chi_inner_only'])<1e-8
assert all(abs(a['chi']-b['chi'])<1e-8 for a,b in zip(prior['rows'],out[0]['rows']))
json.dump(out,open('checks-1130/toi4201-rvs-sensitivity.json','w'),indent=2)
