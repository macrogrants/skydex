"""Build compact derived RV tables and measure field controls from the official Gaia DR4 release."""
import duckdb
import numpy as np
from pathlib import Path
import csv
from velocities import fit,blind,read,T,P,sim
def extract():
 for n,fns,out in [(4631496645276178048,['8002'],'rv'),(2400203819405184,['000'],'2400203819405184'),(2835207319109249920,['432','432b'],'2835207319109249920')]:
  names=[f+'.parquet' for f in fns]
  a=duckdb.sql(f"select source_id,transit_id,obs_time_rv,radial_velocity,radial_velocity_error,rv_validity_flag,outlier_status from read_parquet({names}) where source_id={n} order by obs_time_rv")
  a.to_csv(out+'.csv')
def controls():
 q="""with good as (select source_id,obs_time_rv t,radial_velocity y,radial_velocity_error s from '8002.parquet' where rv_validity_flag and outlier_status=0 and radial_velocity_error>0 and source_id<>4631496645276178048),
 matches as (select source_id, count(*) n, median(s) err, max(t)-min(t) span from good group by source_id having n between 38 and 48 and span>1500 and err between 3 and 10 order by abs(n-43),abs(err-6),source_id limit 1000)
 select source_id,list(t order by t),list(y order by t),list(s order by t) from good join matches using(source_id) group by source_id order by source_id"""
 rows=duckdb.sql(q).fetchall()
 with open('field.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['source','n','span_days','median_error','amplitude','explained'])
  for n,t,y,s in rows:
   t=np.array(t)+2455197.5
   b,k,ph,power,_=fit(t,np.array(y),np.array(s,dtype=float),P*(1+1.55052e-8))
   w.writerow([n,len(y),round(np.ptp(t),2),round(np.median(s),4),round(k,5),round(power,7)])
def stats():
 a=read('rv.csv');b,k,ph,power,_=fit(*a)
 assert abs(power-sim(*a,P))<1e-9
 z=np.genfromtxt('field.csv',delimiter=',',skip_header=1)
 print('field',len(z),z[:,-1].max(),sum(z[:,-1]>=power),'median target error',np.median(a[2]))
 # One in-range SB period among the five. The second at 835 days is outside the period and harmonic support.
 rng=np.random.default_rng(141226)
 fake=np.exp(rng.uniform(0,np.log(40),(10000,5)))
 x=np.array([36.0861607,1.1339769,1.9259663,9.3568116,5.104095])
 sb=5.1038035991524655
 def hits(a):
  return np.logical_or.reduce([np.abs(sb/(a*h)-1)<.01 for h in [.5,1,2]])
 print('real',hits(x),'any random period versus SB',hits(fake).any(1).sum(),'own row',hits(fake)[:,4].sum())
if __name__=='__main__':
 extract();controls();stats()
