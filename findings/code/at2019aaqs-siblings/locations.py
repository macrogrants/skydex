from local import *
x=pd.read_csv(root/'extra.csv').set_index('pid')
for i in x.index:
 meta.loc[i,['event','night','field','filter']]=[1,int(x.loc[i,'mjd']),x.loc[i,'field'],x.loc[i,'filtercode'][1]]
refs=[prep(p) for p in sorted((root/'data').glob('*.fits')) if meta.loc[int(p.stem),'event']==0]
rows=[]
for p in sorted((root/'data').glob('*.other')):
 a=prep(p)
 for b in refs:
    if a['field']==b['field'] and a['filter']==b['filter']:
        row=match(a,b)
        if row:rows.append(row)
df=pd.DataFrame(rows)
df.to_csv(root/'otherpairs.csv',index=False)
for n in [2,4]:
 q=df[df.stars>=n].groupby(['night','pid'])[['stars','x','y','flux','rms','advantage']].median()
 print(n,q.round(2).to_string())
 print(q.groupby(level=0).advantage.median())
