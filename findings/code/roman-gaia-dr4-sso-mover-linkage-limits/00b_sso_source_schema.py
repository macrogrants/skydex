import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import requests
EP='https://gea.esac.esa.int/tap-server/tap/sync'
UA={'User-Agent':'sky-muse_gaiadr4sso/1.0 public-data research read-only TAP'}
q="SELECT column_name,datatype,description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.sso_source' ORDER BY column_name"
open('work/muse_gaiadr4sso/queries/schema_sso_source.adql.txt','w').write(q+'\n')
r=requests.post(EP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC='500000',QUERY=q),headers=UA,timeout=180)
print(r.status_code, len(r.text))
open('work/muse_gaiadr4sso/queries/schema_sso_source.csv','w').write(r.text)
print(r.text[:3000])
