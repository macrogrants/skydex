"""Rebuild the compact follow-up input from public survey tables. Run audit.py next."""
from pathlib import Path
import io, re, sys, hashlib
from urllib.parse import urlencode
import requests
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.optimize import linear_sum_assignment
OUT=Path(__file__).resolve().parent
DATA=Path(sys.argv[1]) if len(sys.argv)>1 else Path('survey_cache')
DATA.mkdir(exist_ok=True)
urls={'kwon.tsv':'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?'+urlencode({'-source':'J/ApJS/279/38','-out.max':'unlimited','-out.all':''}),
 'alfalfa.csv':'https://egg.astro.cornell.edu/alfalfa/data/a100files/a100.code12.table2.190808.csv',
 'fashi1.csv':'https://zcp521.github.io/img/Table2-FASHI_extragalactic_HI_source_catalog.csv',
 'fashi2.csv':'https://pan.cstcloud.cn/s/api/shareDownload?shareId=XfSZ82LQc4&fid=2292176801235116',
 'cross.csv':'https://pan.cstcloud.cn/s/api/shareDownload?shareId=XfSZ82LQc4&fid=2292176801235117',
 'sdss_HI_data.csv':'https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch?'+urlencode({'format':'csv','cmd':"select top 500000 ra,dec,z,zerr,plate,mjd,fiberID from SpecObj where zWarning=0 and class='GALAXY' and z between -0.015 and 0.12"})}
for a,b in [(0.0,0.02),(0.02,0.04),(0.04,0.07)]:
 for pref,sel in [('', 'targetid,mean_fiber_ra,mean_fiber_dec,z,zerr,deltachi2'),('n_','count(*) as n')]:
  sql=f"SELECT {sel} FROM desi_dr1.zpix WHERE zwarn=0 AND spectype='GALAXY' AND deltachi2>40 AND zcat_primary='t' AND mean_fiber_dec BETWEEN -16 AND 68 AND z>={a} AND z<{b}"
  urls[f'{pref}desi{a}.csv']='https://datalab.noirlab.edu/tap/sync?'+urlencode({'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','MAXREC':'1000000','QUERY':sql})
hashes=[]
for key,url in urls.items():
 p=DATA/key
 if not p.exists():
  resp=requests.get(url,timeout=240);resp.raise_for_status()
  if resp.content.lstrip().startswith(b'<'):raise ValueError(key)
  p.write_bytes(resp.content)
 hashes.append([key,hashlib.sha256(p.read_bytes()).hexdigest(),url])
pd.DataFrame(hashes,columns=['file','sha256','url']).to_csv(OUT/'sources.csv',index=False)
def unit(d):
 ra,dec=np.deg2rad(d[['ra','dec']].to_numpy()).T
 return np.c_[np.cos(ra)*np.cos(dec),np.sin(ra)*np.cos(dec),np.sin(dec)]
def chord(arcsec):return 2*np.sin(np.deg2rad(arcsec/3600)/2)
def pairs(a,b,r,dv):
 x=cKDTree(unit(a)).sparse_distance_matrix(cKDTree(unit(b)),chord(r),output_type='coo_matrix')
 dist=np.rad2deg(2*np.arcsin(x.data/2))*3600
 delta=b.cz.values[x.col]-a.cz.values[x.row]
 y=pd.DataFrame({'i':x.row,'j':x.col,'sep':dist,'dv':delta})
 return y[y.dv.abs()<=dv].sort_values(['sep','j','i'])
def assign(x,c):
 diff=[np.rad2deg(np.arccos(np.clip(unit(x)@unit(c).T,-1,1)))/5,(x.cz.values[:,None]-c.cz.values)/1500]
 for v,w in [('snr',1.2),('width',1.4),('flux',1.4)]:diff.append(np.log(x[v].values[:,None]/c[v].values)/np.log(w))
 cost=sum(h*h for h in diff)
 ii,jj=linear_sum_assignment(cost)
 assert np.array_equal(ii,np.arange(len(x)))
 return c.iloc[jj].copy(),np.max([np.abs(z[ii,jj]) for z in diff],axis=0)
k=pd.read_table(io.StringIO('\n'.join(x for x in (DATA/'kwon.tsv').read_text().splitlines() if x.startswith('AGC\t') or re.match(r'^\d{6}',x))))
a=pd.read_csv(DATA/'alfalfa.csv').rename(columns={'RAdeg_HI':'ra','DECdeg_HI':'dec','AGCNr':'agc','Vhelio':'cz','SNR':'snr','HIflux':'flux','W50':'width'})
f=pd.read_csv(DATA/'fashi2.csv').rename(columns={'fashi_id':'fid','v_opt':'cz'})
d1=pd.read_csv(DATA/'fashi1.csv',skiprows=[1])
t=pd.read_csv(DATA/'cross.csv')
assert [len(h) for h in [k,a,f,d1,t]]==[344,31502,156411,41741,28352]
assert k.AGC.is_unique and a.agc.is_unique and f.fid.is_unique
a['Q']=a.agc.map(k.set_index('AGC').Q).fillna(-1).astype(int)
assert (a.Q>=0).sum()==344 and (a.Q==0).sum()==142
assert (a.Q.ge(0)==((a.RAdeg_OC==0)&(a.DECdeg_OC==0)&a.HIcode.eq(1))).all()
c=a.loc[(a.Q==-1)&a.HIcode.eq(1)&((a.RAdeg_OC!=0)|(a.DECdeg_OC!=0))&(a.width>0)&(a.flux>0)&(a.snr>0)]
x=a.loc[a.Q==0].copy()
print('controls available',len(c))
ctrl,dist=assign(x,c)
x['pair']=ctrl['pair']=x.agc.values
x['maxdiff']=ctrl['maxdiff']=dist
m=pd.concat([x,ctrl,a[a.Q>0]]).copy()
z=pairs(a,f,180,100)
z=z.loc[~z.i.duplicated() & ~z.j.duplicated()]
assert len(z)==28438 and (z.sep<1e-6).sum()==9079
m['fid']=z.set_index('i').j.map(f.fid).astype('Int64')
m['sep']=z.set_index('i').sep
m['dv']=z.set_index('i').dv
m['t3']=m.agc.map(t.set_index('AGCNr').FASHI_ID).astype('Int64')
for key in ('W_50','W_20','S_bf','snr'):
 m['f_'+key]=m.fid.map(f.set_index('fid')[key])
m=m.reset_index(drop=True)
for name,data in [('DR1',d1),('DR2',f)]:
 h=pairs(m,data,180,300).drop_duplicates('i')
 m[name+'_relaxed']=h.set_index('i').j.map(data['ID_FASHI' if name=='DR1' else 'fid']).astype('Int64')
 m[name+'_sep']=h.set_index('i').sep
 m[name+'_dv']=h.set_index('i').dv
tree=cKDTree(unit(f));u=unit(m)
m['local']=tree.query_ball_point(u,chord(1800),return_length=True)-tree.query_ball_point(u,chord(360),return_length=True)
ra,dec=np.deg2rad(m.ra),np.deg2rad(m.dec)
east=np.c_[-np.sin(ra),np.cos(ra),np.zeros(len(m))]
north=np.cross(u,east)
theta=np.deg2rad(.25)
for j,phi in enumerate(np.arange(8)*np.pi/4):
 xyz=u*np.cos(theta)+(east*np.cos(phi)+north*np.sin(phi))*np.sin(theta)
 mm=m.copy();mm['ra']=np.rad2deg(np.arctan2(xyz[:,1],xyz[:,0]));mm['dec']=np.rad2deg(np.arcsin(xyz[:,2]))
 h=pairs(mm,f,180,100)
 m['shift'+str(j)]=m.index.isin(h.i).astype(int)
desi=[]
for av in (0.0,.02,.04):
 path=f'desi{av}.csv';dd=pd.read_csv(DATA/path)
 assert len(dd)==pd.read_csv(DATA/('n_'+path)).n.iloc[0]
 desi.append(dd)
g=pd.concat(desi,ignore_index=True).rename(columns={'mean_fiber_ra':'ra','mean_fiber_dec':'dec'})
s=pd.read_csv(DATA/'sdss_HI_data.csv',comment='#')
assert len(s)==499038
print('DESI',len(g),'SDSS',len(s))
for name,data in [('desi',g),('sdss',s)]:
 data['cz']=data.z*299792.458
 if name=='sdss':data['targetid']=data.plate.astype(str)+'-'+data.mjd.astype(str)+'-'+data.fiberID.astype(str)
 data['targetid']=data.targetid.astype(str)
 h=pairs(m,data,180,300).drop_duplicates('i').set_index('i')
 for zkey in ('targetid','z','zerr','ra','dec'):m[name+'_'+zkey]=h.j.map(data[zkey])
 for zkey in ('sep','dv'):m[name+'_'+zkey]=h[zkey]
 h=pairs(m,data,90,100).drop_duplicates('i').set_index('i')
 m[name+'_strict_id']=h.j.map(data.targetid)
# Coverage checks use neighboring sources as proxies. The catalog carries no beam-by-beam depth map.
h=pairs(m,f,3600,500)
near=h[h.sep>360].groupby('i').size()
m['local_v']=near.reindex(m.index,fill_value=0)
h=pairs(m,f,1800,1e7)
m['near_rms']=h[h.sep>360].assign(rms=f.rms_beam.values[h.loc[h.sep>360,'j']]).groupby('i').rms.median()
h=pairs(m,f,540,100)
dra=np.abs((f.ra.values[h.j]-m.ra.values[h.i]+180)%360-180)
ddec=np.abs(f.dec.values[h.j]-m.dec.values[h.i])
m['box6']=m.index.isin(h.i[(dra<=0.1)&(ddec<=0.1)]).astype(int)
m['any3']=m.index.isin(h.i[h.sep<=180]).astype(int)
m['any6']=m.index.isin(h.i[h.sep<=360]).astype(int)
m['DR2_ra']=m.fid.map(f.set_index('fid').ra)
m['DR2_dec']=m.fid.map(f.set_index('fid').dec)
# Supplementary control design. Restrict the control pool to code 1 galaxies
# with no matching spectrum, then match independently with the same distance metric.
noopt=set()
for q in g,s:
 noopt.update(pairs(c,q,180,300).i)
pool=c.iloc[~np.isin(np.arange(len(c)),list(noopt))]
print('available controls without spectral matches',len(pool))
alt,extra=assign(x,pool)
m.loc[:len(x)-1,'other_ctl']=alt.agc.values
m.loc[:len(x)-1,'other_costmax']=extra
m.loc[:len(x)-1,'other_ctl_hit']=alt.index.isin(z.i).astype(int)
m.loc[:len(x)-1,'other_snr']=alt.snr.values
m.loc[:len(x)-1,'other_width']=alt.width.values
m.loc[:len(x)-1,'other_flux']=alt.flux.values
m.loc[:len(x)-1,'other_cz']=alt.cz.values
m.loc[:len(x)-1,'other_ra']=alt.ra.values
m.loc[:len(x)-1,'other_dec']=alt.dec.values

m=m.drop(columns=['Name'])
m.to_csv(OUT/'audit_sample.csv',index=False,float_format='%.10g')
