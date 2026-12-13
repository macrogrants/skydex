import gzip,numpy as np,csv,os
from scipy.spatial import cKDTree
from pathlib import Path
def load():
 if Path('belt.npy').exists():return np.load('belt.npy'),open('names.txt').read().splitlines()
 data=[];names=[]
 with gzip.open('mpc2.gz','rt',encoding='latin1') as f:
  for l in f:
   if len(l)<200 or l[20:25]!='K2669' or l[105] not in '0123':continue
   try:
    a=float(l[92:103]);n=int(l[123:126])
    if not 1.8<a<3.5 or n<3:continue
    data.append([a,float(l[70:79]),float(l[59:68]),float(l[48:57]),float(l[37:46]),float(l[26:35]),float(l[8:13]),int(l[105]),n])
    names.append(l[166:194].strip())
   except ValueError:continue
 np.save('belt.npy',np.array(data));Path('names.txt').write_text('\n'.join(names));return np.array(data),names
def run(d,names):
 a,e,i,O,w,M,H,U,N=d.T
 ang=np.radians(np.array([O,O+w]).T)
 x=np.column_stack((np.sqrt(1.25)*np.log(a),np.sqrt(2)*e,np.sqrt(2)*np.sin(np.radians(i)),.01*np.cos(ang),.01*np.sin(ang)))
 def scan(x,name):
  pairs=cKDTree(x).query_pairs(10*np.sqrt(3.5)/29785,output_type='ndarray');j,k=pairs.T
  s=np.linalg.norm(x[j]-x[k],axis=1)*29785/np.sqrt((a[j]+a[k])/2)
  with open(name+'.csv','w',newline='') as f:
   wr=csv.writer(f);wr.writerow('d id1 id2 row1 row2 a1 a2 H1 H2 U1 U2 N1 N2 dM'.split())
   for b in np.argsort(s):
    if s[b]>10:break
    p,q=j[b],k[b];wr.writerow([round(s[b],4),names[p],names[q],p,q,a[p],a[q],H[p],H[q],U[p],U[q],N[p],N[q],(M[p]-M[q]+180)%360-180])
  print(name,len(s[s<10]),flush=True)
 print(len(a),flush=True);scan(x,'real')
 rng=np.random.default_rng(13);base=np.argsort((a*100).astype(int),kind='stable')
 for r in range(3):
  y=x.copy();ix=np.argsort((a*100).astype(int)+rng.random(len(a)));y[base,3:]=x[ix,3:];scan(y,'shuffle'+str(r))
if __name__=='__main__':run(*load())
