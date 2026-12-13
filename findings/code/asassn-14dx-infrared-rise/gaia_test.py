from pathlib import Path
import csv,statistics as st
p=Path(__file__).resolve().parent
lines=[l for l in (p/'I_355_epphot.tsv').read_text(encoding='utf8').splitlines() if l and not l.startswith('#')]
d=list(csv.DictReader([lines[0]]+lines[3:],delimiter='\t'))
assert len(d)<500 and set(x['Source'].strip() for x in d)=={'2488974302977323008'}
print('Gaia transits',len(d))
for x in d:
 if float(x['TimeG'])<2000:print(float(x['TimeG'])+55197,*[x[k] for k in ['Gmag','BPmag','RPmag','NG','noisyFlag','GrVFlag','BPrFlag','RPrFlag','BPrVFlag','RPrVFlag']])
for b in ['G','BP','RP']:
 use=[x for x in d if x[b+'rVFlag']=='0' and x.get(b+'rFlag','0')=='0' and x[b+'mag'].strip()]
 for epoch in [56869,57042]:
  t=min((float(x['TimeG'])+55197 for x in use),key=lambda t:abs(t-epoch))
  a=[float(x[b+'mag']) for x in use if abs(float(x['TimeG'])+55197-t)<.5]
  print(b,epoch,t,len(a),st.median(a))
