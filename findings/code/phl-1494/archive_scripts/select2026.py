import pandas as pd
d=pd.read_csv('meta.csv'); d['date']=d.obsdate.str[:10]
d=d[(d.field==301)&(d.infobits==0)&d.filtercode.isin(['zg','zr'])]
old=pd.read_csv('../pixels/selected.csv'); old['season']=old.season.astype(str)
new=d[d.date>'2025-10-20'].assign(season='new')
s=pd.concat([old[d.columns.tolist()+['season']] if False else old[[c for c in d.columns]+['season']], new])
s['fn']=[f"ztf_{r.filefracday}_{r.field:06d}_{r.filtercode}_c{r.ccdid:02d}_o_q{r.qid}_sciimg.fits" for r in s.itertuples()]
s.to_csv('selected.csv',index=False)
print(s.groupby(['season','filtercode']).size()); print(new.date.min(),new.date.max())
