from direct import *
import csv,json
with gzip.open('extended/ga3.csv.gz','rt') as f:
 d=next(r for r in csv.DictReader(l for l in f if not l.startswith('#')) if r['source_id']=='4685853132931157248')
def ar(k):return np.array(json.loads(d[k]))
fits=[fit(i) for i in (1,2,3)]
out=[]
for band in ['g','bp','rp']:
 a=ar('g_transit_time' if band=='g' else band+'_obs_time')+5197.5-68/86400
 y=ar('g_transit_mag' if band=='g' else band+'_mag')
 k=(ar('variability_flag_'+band+'_reject')=='False')&np.isfinite(a+y)
 a,y=a[k],y[k]
 print(band,len(a),min(a),max(a))
 rows=[a,y]
 for b,c,_ in fits:
  def resid(o):
   v=X(ph(a)-np.polyval(np.r_[b,0],(a-7500)/3000)-o)@c[:-1]
   A=np.c_[np.ones(len(a)),v]
   return y-A@np.linalg.lstsq(A,y,rcond=None)[0]
  r=resid(0)
  rows.append(y-r)
  print(len(b),'rms, mad, offset minutes',np.std(r),np.median(abs(r)),minimize_scalar(lambda o:np.mean(resid(o)**2),bounds=(-.065,.065),method='bounded').x*P*1440)
 np.savetxt('extended/'+band+'.csv',np.array(rows).T,delimiter=',',header='HJDapproxMinus2450000,mag,constant,quadratic,cubic')

