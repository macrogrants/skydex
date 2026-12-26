import numpy as np, time, sys, os
from astropy.table import Table
from sparcl.client import SparclClient
t=Table.read('raw/zenodo/desi_single_fiber_strong_lens_vac_unique.fits')
s=t[(t['DATA_RELEASE']=='DR1')&(t['LENS_PROBABILITY']>0.9)]
c=SparclClient(connect_timeout=30,read_timeout=900); time.sleep(1.6)
ids=[int(x) for x in s['TARGETID']]
if sys.argv[1]=='find':
    f=c.find(outfields=['sparcl_id','specid','redshift','survey','program','healpix','targetid','specprimary','data_release'],constraints={'targetid':ids,'data_release':['DESI-DR1']},limit=5000)
    r=[dict(x) for x in f.records]; print(len(r)); Table([{k:str(v) for k,v in x.items() if not k.startswith('_')} for x in r]).write('raw/spec/find.csv',overwrite=True)
    print(sorted(c.get_all_fields(dataset_list=['DESI-DR1']))[:200])
else:
    k=int(sys.argv[2]); q=Table.read('raw/spec/find.csv',format='csv'); u=[str(x) for x in q['sparcl_id']][k*40:(k+1)*40]
    if not u: sys.exit()
    r=c.retrieve(uuid_list=u,include=['sparcl_id','targetid','redshift','survey','program','flux','ivar','model','wavelength','mask','wave_sigma'],dataset_list=['DESI-DR1'],limit=500)
    R=r.records; w=np.array(R[0]['wavelength'],float); assert all(np.allclose(x['wavelength'],w) for x in R)
    np.savez_compressed(f'raw/spec/b{k}.npz',wave=w,targetid=np.array([int(x['targetid']) for x in R]),z=np.array([x['redshift'] for x in R]),survey=np.array([x['survey'] for x in R]),program=np.array([x['program'] for x in R]),
      flux=np.array([x['flux'] for x in R],'f4'),ivar=np.array([x['ivar'] for x in R],'f4'),model=np.array([x['model'] for x in R],'f4'),mask=np.array([x['mask'] for x in R],'i4'),ws=np.array([x['wave_sigma'] for x in R],'f4')); print(k,len(R))
