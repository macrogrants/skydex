# Exposure selection step of the ZTF science-image check (see ztf_pixel_cutouts.py). meta.csv is the IRSA ZTF science-image metadata for the position.
import pandas as pd
d=pd.read_csv('meta.csv'); d['date']=d.obsdate.str[:10]
d=d[(d.field==301)&(d.infobits==0)&d.filtercode.isin(['zg','zr'])]
A=d[(d.date>='2024-08-01')&(d.date<='2025-02-28')].assign(season='2024')
B=d[(d.date>='2025-08-13')&(d.date<='2025-10-20')].assign(season='2025')
s=pd.concat([A,B])
print(s.groupby(['season','filtercode']).size())
sel=s[s.seeing<3.0].sort_values('seeing').groupby(['season','filtercode']).head(9)
# also with maglimit>20
sel.to_csv('selected.csv',index=False)
print(sel[['season','filtercode','date','filefracday','seeing','maglimit','moonillf']].to_string())
