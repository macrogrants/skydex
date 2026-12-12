"""Recompute fixed-phase windows from reduced aperture data. No network access required.
Inputs are BTJD, normalized flux, and the Gaia catalog record. The primary ephemeris is fixed.
Detector periods are read from the archived product headers. The primary and secondary center
fits are separate measured inputs. Phases use primary as zero. The ten-sector result is only
a sensitivity test because the medians for 75 and 80 were near zero.
"""
from pathlib import Path
import pandas as pd, numpy as np
from tempfile import TemporaryDirectory
b=Path(__file__).resolve().parent
temp=TemporaryDirectory()
dst=Path(temp.name)
p=b/'gaia.csv'
E=2459520.4579790155
H=4.385251893625139
def stats(t,z,c,p,dt):
 out=[]
 for j in range(int(np.ceil((t[0]-c)/p)),int(np.floor((t[-1]-c)/p))+1):
  ref=c+p*j
  ix=np.searchsorted(t,ref+np.array([-.3,-.15,-.075,.075,.15,.3]))
  if np.min(ix[1::2]-ix[::2])<.075/dt:continue
  slices=[slice(k,l) for k,l in zip(ix[::2],ix[1::2])]
  l,m,r=[t[v].mean() for v in slices]
  pre,mid,post=[z[v].mean(0) for v in slices]
  base=pre+(post-pre)*(m-l)/(r-l)
  out.append((j,ref,base,base-mid))
 return out

gaia=pd.read_csv(p,float_precision='round_trip').set_index('source_id')
gaia['period']=1/gaia.frequency;gaia['periodSE']=gaia.frequency_error*gaia.period**2
gaia['offset']=(gaia.derived_secondary_ecl_phase-gaia.derived_primary_ecl_phase)%1
gaia['offsetSE']=np.hypot(gaia.derived_secondary_ecl_phase_error,gaia.derived_primary_ecl_phase_error)
g=gaia.loc[2117437018871027328]
good=[14,26,40,41,53,54,74,81]
dt={14: 0.02083333395421505, 26: 0.02083333395421505, 40: 0.006944444444444444, 41: 0.006944444444444444, 53: 0.006944444444444444, 54: 0.006944444444444444, 74: 0.0023148148148148, 75: 0.0023148148148148, 80: 0.0023148148148148, 81: 0.0023148148148148}
phot=pd.concat([pd.read_csv(b/f'sector{s}.csv').assign(sec=s,dt=v) for s,v in dt.items()],ignore_index=True)
combined=pd.read_csv(b/'bands.csv')
phases={'primary':0,'opposite':.5,'catalog':g.offset,'reverse':1-g.offset}
def wide(t,z,c,p,dt):
 for j in range(int(np.ceil((t[0]-c)/p)),int(np.floor((t[-1]-c)/p))+1):
  ref=c+p*j
  ix=np.searchsorted(t,ref+np.array([-.57,-.37,-.18,.18,.37,.57]))
  if np.any(ix[1::2]-ix[::2] < np.array([.1,.18,.1])/dt):continue
  S=[slice(i,l) for i,l in zip(ix[::2],ix[1::2])]
  a,m,u=[t[s].mean() for s in S];pre,mid,post=[z[s].mean() for s in S]
  base=pre+(post-pre)*(m-a)/(u-a)
  yield j,ref,base,base-mid
def main():
 gaia.reset_index().to_csv(dst/'catalog.csv',index=False);print(gaia[['period','periodSE','offset','offsetSE']].to_string(float_format=lambda x:f'{x:.10f}'))
 rng=np.random.default_rng(123361481)
 def boot(data):
  a=np.asarray(data);return np.quantile(rng.choice(a,(20000,len(a))).mean(1),[.025,.975])
 rows=[]
 for sec,q in phot.groupby('sec'):
  for test,f in phases.items():
   for label,func in [('core',stats),('wide',wide)]:
    for j,t,base,dip in func(q.t.values,q.y.values,E-2457000+H*f,H,q.dt.iloc[0]):
     rows.append([sec,test,f,label,j,t,dip/base,sec in good])
 tab=pd.DataFrame(rows,columns='sec test phase width cycle time depth usable'.split())
 tab.to_csv(dst/'timing.csv',index=False)
 out=[]
 for name,z in [('TESS8',tab[tab.usable]),('TESS10',tab)]:
  for (width,tag),y in z.groupby(['width','test']):
   a=y.groupby('sec').depth.mean()
   out.append([name,tag,width,len(y),sum(y.depth>0),len(a),sum(a>0),y.depth.median(),a.mean(),*boot(a)])
 for band,z in combined[combined.keep].groupby('band'):
  # Establish a common baseline away from all compared phases in each season or visit.
  z=z.copy();z['group']=z.visit if band=='W1' else ((z.bjd-2451545)/365.25).astype(int)
  D={name:np.abs((z.bjd-E-H*f+H/2)%H-H/2) for name,f in phases.items()}
  control=np.min(np.array(list(D.values())),axis=0)>.21
  ref=z[control].groupby('group').flux.agg(['size','median'])
  z['loss']=1-z.flux/z.group.map(ref[ref['size']>=4]['median'])
  for tag,d in D.items():
   u=z[d<.06].dropna(subset=['loss']);a=u.groupby('visit').loss.mean()
   out.append([band,tag,'center',len(u),sum(u.loss>0),len(a),sum(a>0),u.loss.median(),a.mean(),*boot(a)])
 stat=pd.DataFrame(out,columns='sample test width n positive blocks blocksPositive median mean lower upper'.split())
 stat.to_csv(dst/'comparison.csv',index=False)
 print(stat[stat['sample']!='TESS10'].round(5).to_string(index=False))
 t=pd.read_csv(b/'centers.csv');t['res']=(t.fitcenter+2457000-E+H/2)%H/H-.5
 t.loc[t.test=='opposite','res']%=1
 tbl=t.pivot_table(index='sec',columns='test',values='res',aggfunc='median')
 tbl['delta']=tbl.opposite-tbl.primary;tbl.to_csv(dst/'phase.csv')
 print('sector medians, mean and bootstrap CI',tbl.delta.to_numpy(),tbl.delta.mean(),boot(tbl.delta))
 paired_rng=np.random.default_rng(593)
 timing=pd.read_csv(dst/'timing.csv')
 for width in ['core','wide']:
  tab=timing[(timing.width==width)&timing.usable].groupby(['sec','test']).depth.mean().unstack()
  a=tab.opposite-tab.catalog
  print('Paired difference and 95% interval',width,a.mean(),np.quantile(paired_rng.choice(a,(20000,len(a))).mean(1),[.025,.975]))
 print('Hours between secondary schedules',24*H*(g.offset-.5))
 print('Earlier W1 measurements')
 w=combined[(combined.band=='W1')&combined.keep].copy()
 delta={k:np.abs((w.bjd-E-H*f+H/2)%H-H/2) for k,f in phases.items()}
 ref=w[np.min(np.array(list(delta.values())),axis=0)>.21].groupby('visit').flux.agg(['size','median'])
 w['loss']=1-w.flux/w.visit.map(ref[ref['size']>=4]['median'])
 for k,separation in delta.items():
  losses=w[(separation<.06)&w.loss.notna()&(w.bjd<2458849.5)].groupby('visit').loss.mean()
  print(k,len(losses),sum(losses>0),losses.mean())
 assert np.isclose(tbl.delta.mean(),.49981421225932093,atol=1e-8)
 assert np.isclose(g.offset,.77145713,atol=1e-8)
 assert np.isclose(stat.query('sample=="TESS8" and test=="opposite" and width=="core"')['mean'].iloc[0],.005852529834715175)
 print('Raw flux diagnostics from all sectors')
 print(pd.read_csv(b/'absolute.csv').pivot(index='sec',columns='test',values='average'))
if __name__=='__main__':main()

if __name__=='__main__':
 z=pd.read_csv(b/'visits.csv')
 assert len(z)==z.transit.nunique()==82 and z.n.sum()==717
 offsets=pd.DataFrame({k:((z.bjd-E-H*p+H/2)%H-H/2).abs() for k,p in phases.items()})
 baseline=z.G[offsets.min(axis=1)>.21].median()
 print('Gaia G median reference',baseline,'visits in window, nearest minutes, magnitude losses')
 for k,s in offsets.items(): print(k,int(sum(s<.06)),s.min()*1440,list(z.G[s<.06]-baseline))
 assert list((offsets[['primary','opposite','catalog','reverse']]<.06).sum())==[2,0,0,3]
 assert max(offsets.primary[z.G-baseline>.04])<.087
