import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import numpy as np, pandas as pd, requests, io, re
import importlib.util
spec=importlib.util.spec_from_file_location('o','code/muse_gaiadr4sso/04_orbit.py')
# cannot import (module runs self-test at import only, main guarded) - ok
o=importlib.util.module_from_spec(spec); spec.loader.exec_module(o)
sc=pd.read_csv('work/muse_gaiadr4sso/stagec_candidates.csv',dtype={'source_id':str})
sid=str(sc.source_id.iloc[0]); print('sid',sid,'tracklet',sc.tracklet.iloc[0])
EP='https://gea.esac.esa.int/tap-server/tap/sync'; UA={'User-Agent':'sky-muse_gaiadr4sso/1.0 public-data research read-only TAP'}
q=f"SELECT source_id,denomination,number_mp,h_state_vector,epoch_state_vector,n_observations FROM gaiadr4.sso_source WHERE source_id={sid}"
r=requests.post(EP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC='100',QUERY=q),headers=UA,timeout=180)
print(r.status_code); d=pd.read_csv(io.StringIO(r.text),dtype={'source_id':str}); print(d.to_string())
nums=o.parse_vec(d.h_state_vector.iloc[0]); print('nums',nums)
a=np.array(nums[:3]); b=np.array(nums[3:]); print('|first3|',np.linalg.norm(a),'|last3|',np.linalg.norm(b))
r0,v0=(b,a) if np.linalg.norm(a)<np.linalg.norm(b) else (a,b)
ep=float(d.epoch_state_vector.iloc[0]); ep_mjd=ep+55197.0 if ep<10000 else ep-2400000.5
print('epoch_state',ep,'->mjd',ep_mjd)
# obs of this source near epoch_state from a cone cache containing it
cone=pd.read_csv(f"work/muse_gaiadr4sso/queries/cone_real_{sc.tracklet.iloc[0]}.csv",dtype={'source_id':str})
obs=cone[cone.source_id==sid].copy(); obs['mjd']=obs.epoch_utc+55197.0
obs=obs.assign(dmjd=abs(obs.mjd-ep_mjd)).sort_values('dmjd')
print(obs.head(3).to_string())
t=float(obs.iloc[0].mjd)
rp,_=o.kepler_propagate(r0,v0,t-ep_mjd)
for label,vec in (('ecl->eq',o.ecl_to_eq(rp)),('no-rotation',rp)):
    geo=vec-o.earth_hel_au(t); ra,dec=o.eq_to_radec(geo)
    print(label,'pred',ra,dec,'obs',obs.iloc[0].ra,obs.iloc[0].dec,'sep_as',o.sep_as(ra,dec,obs.iloc[0].ra,obs.iloc[0].dec),'distAU',np.linalg.norm(geo))
