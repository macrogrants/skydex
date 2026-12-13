from pathlib import Path
import statistics as st, csv, random, datetime as dt, math, json
D=Path(__file__).resolve().parent
random.seed(1326)
def read(p):
 lines=p.read_text().splitlines()
 keys=next(l for l in lines if l.startswith('|')).strip('| ').replace(' ','').split('|')
 for l in lines:
  if not l.strip() or l[0] in '|\\':continue
  assert len(l.split())==len(keys)
  yield dict(zip(keys,l.split()))
def select(row,b):
 j=str(b+1)
 return row['moon_masked']=='00' and row['cc_flags'][b]=='0' and row['ph_qual'][b] in 'ABC' and int(row['nb'])==1 and float(row['qi_fact'])>=.5 and int(row['qual_frame'])>=5 and float(row['saa_sep'])>=5 and float(row['w'+j+'rchi2'])<3 and 0<float(row['w'+j+'sigmpro'])<(.25,.35)[b]
def group(p,b,t):
 r=[x for x in read(p) if abs(float(x['mjd'])-t)<3 and select(x,b)]
 groups={}
 for x in r:groups.setdefault(x['scan_id'],[]).append(float(x['w%dmpro'%(b+1)]))
 return sorted((st.median(float(x['mjd']) for x in r if x['scan_id']==s),st.median(a)) for s,a in groups.items())
def med(a):return st.median(y for t,y in a)
def phase(a,p):return [((t-56869)/p)%1 for t,y in a]
def compare(a,b):
 delta=med(a)-med(b)
 boot=sorted(med(random.choices(a,k=len(a)))-med(random.choices(b,k=len(b))) for i in range(10000))
 # Match without absolute phase, using local periods as a sensitivity test only
 def test(P):
  u=phase(a,P);v=phase(b,P)
  return [round(a[i][1]-b[j][1],4) for i,x in enumerate(u) for j,y in enumerate(v) if abs((x-y+.5)%1-.5)<.05]
 print('rise',round(delta,4),'conditional bootstrap',boot[250],boot[9749],'flux ratio',10**(.4*delta),'minimum all-pair contrast',min(y for x,y in a)-max(y for x,y in b))
 for P in [.0575054,.057506,.0576]:
  m=test(P);print('phase sensitivity',P,len(m),min(m),st.median(m))
 print('halves',*[med(u)-med(v) for u,v in [(a[:len(a)//2],b[:len(b)//2]),(a[len(a)//2:],b[len(b)//2:])]])
out=[]
for band in [0,1]:
 for name in ['ASASSN-14dx','field_1','field_2']:
  path=D/('early_'+name+'.tbl')
  groups=[group(path,band,t) for t in [56679,56869,57042,57231]]
  print(name,band+1,[(len(a),round(med(a),4)) for a in groups])
  for i,a in enumerate(groups):
   for t,y in a:out.append([name,band+1,i,t,y])
  if name=='ASASSN-14dx':compare(*groups[1:3])
with (D/'scans.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['source','band','visit','mjd','mag']);w.writerows(out)
for i in range(4):
 t=st.median(x[3] for x in out if x[2]==i);print(t,dt.datetime(1858,11,17)+dt.timedelta(days=t))
