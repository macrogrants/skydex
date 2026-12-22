import numpy as np, gzip, pandas as pd, re
from datetime import datetime
cols='packed H epoch M w Om inc e n a observations opp arc name last'.split()
def date(k):
 return datetime(2000+int(k[1:3])-(100 if k[0]=='J' else 0),int(k[3],36),int(k[4],36)).date()
def run():
 rows=[]
 for l in gzip.open('MPCORB.DAT.gz'):
  try:
   if float(l[92:103])<25 or float(l[70:79])>=1:continue
  except ValueError: continue
  t=l.decode('ascii','replace')
  rows.append([t[:7].strip(),float(t[8:13].strip() or 'nan'),str(date(t[20:25])),*map(float,t[26:103].split()),int(t[117:122].strip() or -1),int(t[123:126].strip() or -1),t[127:136].strip(),t[166:194].strip(),t[194:].strip()])
 df=pd.DataFrame(rows,columns=cols); df['q']=df.a*(1-df.e)
 df.to_csv('MPCORB.csv',index=False)
 print(df.shape); print(df.sort_values('q').tail(5).to_string(index=False));print(df[df.name.str.contains('HZ21')])
if __name__=='__main__':run()
