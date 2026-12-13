from pathlib import Path
import csv,json,sys
import numpy as np
from orbit import init,fit,records,epoch,mu,sv,Rotation
def elements(state):
 v=state-sv
 R=Rotation.from_euler('X',-23.439291111,degrees=True).as_matrix()
 r,w=R@v[:3],R@v[3:]
 h=np.cross(r,w);n=np.cross([0,0,1],h);e=np.cross(w,h)/mu-r/np.linalg.norm(r)
 a=1/(2/np.linalg.norm(r)-np.dot(w,w)/mu)
 inc=np.arccos(h[2]/np.linalg.norm(h));O=np.arctan2(n[1],n[0]);p=np.arctan2(np.dot(np.cross(n,e),h)/np.linalg.norm(h),np.dot(n,e))
 return [a,np.linalg.norm(e),*np.degrees([inc,O,p])%360]
pairs=json.loads(Path('seeds.json').read_text())
def run():
 for name,(i,j,left,right) in pairs.items():
  r1=records(i);r2=records(j);r=r1+r2
  first=np.arange(len(r))<len(r1)
  for tag,mask,el in [('combined',np.ones(len(r),bool),left),('early',first,left),('late',~first,right),('sites',np.array([x[77:80] in ('F51','F52') for x in r]),left)]:
   if name=='control' and tag!='combined':continue
   fit(name+'_'+tag,r,mask,init(el))
  if name=='control':continue
  for offset in [-10,10]:
   shifted=[]
   for x in r2:
    h,m,s=map(float,x[32:44].split());sec=h*3600+m*60+s+offset/15
    rep=f'{int(sec//3600)%24:02d} {int(sec%3600//60):02d} {sec%60:06.3f}'
    shifted.append(x[:32]+rep+x[44:])
   fit(name+'_offset'+str(offset),r1+shifted,np.ones(len(r),bool),init(left))
def make():
 with open('catalog.csv','w',newline='') as f:
  out=csv.writer(f);out.writerow('label a_au e i_deg node_deg peri_deg N joint_rms_as max_as N_external external_rms_as pred_B_as pred_A_as'.split())
  for name,(i,j,left,right) in pairs.items():
   if name=='control':continue
   def res(tag,used):
    s=np.array([float(r['radial_as']) for r in csv.DictReader(open(name+'_'+tag+'.csv')) if int(r['used'])==used])
    return len(s),np.sqrt(np.mean(s**2)),max(s)
   a=res('combined',1);b=res('sites',0)
   el=elements(np.load(name+'_combined.npz')['state'])
   out.writerow([i+' / '+j,*np.round(el,9),a[0],round(a[1],5),round(a[2],5),b[0],round(b[1],5),round(res('early',0)[1],5),round(res('late',0)[1],5)])
if __name__=='__main__':run();make()
