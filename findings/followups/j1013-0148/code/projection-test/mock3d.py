from survey import *
from astropy.cosmology import Planck18
from astropy.coordinates import SkyCoord
folder=Path(sys.argv[1])
results=[];members=[];summary=[]
def record(k):
 cat=[]
 for cap in ['NGC','SGC']:
  d=fits.getdata(folder/f'mock{k}_QSO_complete_{cap}_clustering.dat.fits')
  cat.append(np.array([d[s].astype(float) for s in ('RA','DEC','Z','TARGETID')]))
 ra,dec,z,tid=np.hstack(cat)
 t,ang=triangles(ra,dec);sel=score(z[t],ang)
 # include every eligible angular triangle, including failures
 idx=np.unique(t)
 raw=np.load(folder/f'truth{k}.npy')
 take=raw[np.isin(raw['tid'],tid[idx].astype('i8'))]
 key={r['tid']:r for r in take}
 print(k,len(idx),len(key),len(raw),flush=True)
 assert len(key)==len(idx)
 tz=np.full_like(z,np.nan)
 for i in idx:
  r=key[tid[i]]
  assert abs(r['ra']-ra[i])<1e-5 and abs(r['dec']-dec[i])<1e-5
  tz[i]=r['true']
  members.append(dict(mock=k,tid=int(tid[i]),ra=ra[i],dec=dec[i],obs_z=z[i],input_rsd=r['rsd'],true_z=tz[i]))
 assert np.nanmin(tz)>.5
 xyz=SkyCoord(ra[idx],dec[idx],unit=('deg','deg','Mpc'),distance=Planck18.comoving_distance(tz[idx])).cartesian.xyz.value.T
 q=xyz[np.searchsorted(idx,t)]
 actual=np.stack([np.linalg.norm(q[:,i]-q[:,j],axis=1) for i,j in [(0,1),(0,2),(1,2)]],axis=1)/(1+tz[t].mean(axis=1)[:,None])
 vmax=dv(z[t].max(1),z[t].min(1));rp=dist(z[t],ang)
 for j,g in enumerate(t):
  results.append(dict(mock=k,ids=' '.join(str(int(tid[i])) for i in g),mean_z=z[g].mean(),max_angle=ang[j].max(),projected_max_kpc=rp[j],dv_max=vmax[j],true_min_Mpc=actual[j].min(),true_mid_Mpc=np.median(actual[j]),true_max_Mpc=actual[j].max(),target=int(sel[0][j]),base=int(sel[1][j]),angular=int(sel[2][j])))
 for name,mask in zip(['target','base','angular'],sel):
  m=actual[mask]
  summary.append(dict(mock=k,test=name,n=len(m),within1=(m.max(axis=1)<1).sum(),within2=(m.max(axis=1)<2).sum(),beyond5=(m.max(axis=1)>5).sum()))
for k in (0,1):record(k)
save('mock_members',members);save('mock_geometry',results);save('mock_summary',summary)
for r in results:
 if r['target'] or r['base'] or r['angular']:print(r['mock'],r['target'],r['base'],r['angular'],np.round([r['true_min_Mpc'],r['true_max_Mpc'],r['dv_max']],3))
